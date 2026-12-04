#!/usr/bin/env bash
set -euo pipefail
: "${AWS_REGION:?}" "${S3_BUCKET:?}" "${MANAGER:?}" "${WORKER:?}"
run_remote() {
  local node="$1" command="$2" params id status='' result
  params=$(jq -cn --arg cmd "$command" '{commands:[$cmd],executionTimeout:["600"]}')
  id=$(aws ssm send-command --instance-ids "$node" --document-name AWS-RunShellScript --parameters "$params" --query Command.CommandId --output text) || return 1
  echo "SSM: $id / $node"
  for i in $(seq 1 130); do
    status=$(aws ssm get-command-invocation --command-id "$id" --instance-id "$node" --query Status --output text 2>/dev/null || true)
    case "$status" in Success|Failed|Cancelled|TimedOut) break;; esac
    sleep 5
  done
  result=$(aws ssm get-command-invocation --command-id "$id" --instance-id "$node" --output json) || return 1
  jq -r '.StandardOutputContent, .StandardErrorContent' <<< "$result"
  [[ "$status" == Success ]]
}
for svc in eureka usuarios recetas dispensacion apigateway; do
  case "$svc" in
    eureka) node="$WORKER"; port=8761; route=/eureka/apps; expected=200;;
    usuarios) node="$WORKER"; port=8081; route=/usuarios; expected=200;;
    recetas) node="$MANAGER"; port=8082; route=/recetas; expected=200;;
    dispensacion) node="$WORKER"; port=8084; route=/dispensaciones; expected=200;;
    apigateway) node="$WORKER"; port=8080; route=/inventario/stock; expected=401;;
  esac
  dir="artifacts/service-$svc"
  sha=$(cat "$dir/source-sha.txt")
  [[ "$sha" =~ ^[a-f0-9]{40}$ ]]
  image="recetaya-$svc:ci-${sha:0:12}-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}"
  prefix="s3://$S3_BUCKET/services/$svc/$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"
  echo "===== $svc / $sha ====="
  aws s3 cp "$dir/" "$prefix/" --recursive --only-show-errors
  build=$(cat <<'REMOTE'
set -euo pipefail
svc="$1"; image="$2"; prefix="$3"; sha="$4"; region="$5"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/target"
aws s3 cp "$prefix/app.jar" "$work/target/recetaya$svc-0.0.1-SNAPSHOT.jar" --region "$region"
aws s3 cp "$prefix/Dockerfile" "$work/Dockerfile" --region "$region"
docker build --pull=false --label "org.opencontainers.image.revision=$sha" -t "$image" "$work"
test "$(docker image inspect "$image" --format '{{.Config.User}}')" = '10001:10001'
echo "Imagen construida y usuario no root verificado: $image"
REMOTE
)
  printf -v cmd 'bash -s -- %q %q %q %q %q <<\x27REMOTE\x27\n%s\nREMOTE' "$svc" "$image" "$prefix" "$sha" "$AWS_REGION" "$build"
  run_remote "$node" "$cmd"
  service="recetaya_$svc"
  run_remote "$MANAGER" "set -e; docker service update --detach=false --no-resolve-image --update-order stop-first --update-failure-action rollback --image '$image' '$service'; test \"\$(docker service inspect '$service' --format '{{.Spec.TaskTemplate.ContainerSpec.Image}}')\" = '$image'"
  verify=$(cat <<'REMOTE'
set -euo pipefail
service="$1"; image="$2"; port="$3"; route="$4"; expected="$5"
expected_id=$(docker image inspect "$image" --format '{{.Id}}')
for i in $(seq 1 40); do
  cid=$(docker ps -q --filter "label=com.docker.swarm.service.name=$service" | head -n 1)
  if [[ -n "$cid" ]]; then
    actual_id=$(docker inspect "$cid" --format '{{.Image}}' 2>/dev/null || true)
    pid=$(docker inspect "$cid" --format '{{.State.Pid}}' 2>/dev/null || true)
    if [[ "$actual_id" == "$expected_id" && "$pid" =~ ^[1-9][0-9]*$ ]]; then
      http=$(nsenter --target "$pid" --net curl --noproxy '*' -s --max-time 5 -o /dev/null -w '%{http_code}' "http://127.0.0.1:$port$route" || true)
      if [[ "$http" == "$expected" ]]; then
        echo "Verificado: $service / $image / HTTP $http"
        exit 0
      fi
    fi
  fi
  sleep 3
done
echo "No se pudo verificar $service" >&2
exit 1
REMOTE
)
  printf -v cmd 'bash -s -- %q %q %q %q %q <<\x27REMOTE\x27\n%s\nREMOTE' "$service" "$image" "$port" "$route" "$expected" "$verify"
  if ! run_remote "$node" "$cmd"; then
    echo "Verificacion fallida. Restaurando version anterior de $service" >&2
    run_remote "$MANAGER" "docker service rollback --detach=false '$service'"
    exit 1
  fi
done
run_remote "$MANAGER" 'docker service ls'
