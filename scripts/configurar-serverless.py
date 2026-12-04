import json
import subprocess
import time

REGION = "us-east-1"
API = "y7taf2ppp4"
QUEUE = "arn:aws:sqs:us-east-1:257513036260:recetaya-reservas"
PROXY = "arn:aws:lambda:us-east-1:257513036260:function:recetaya-api-proxy"

def aws(*args):
    result = subprocess.run(
        ["aws", *args, "--region", REGION, "--output", "json", "--no-cli-pager"],
        capture_output=True, text=True
    )
    if result.returncode:
        raise SystemExit(result.stderr)
    return json.loads(result.stdout) if result.stdout.strip() else {}

for name, memory, timeout in [
    ("recetaya-reserva", 512, 60),
    ("recetaya-api-proxy", 128, 30)
]:
    config = aws("lambda", "get-function-configuration",
                 "--function-name", name)

    if config["MemorySize"] != memory or config["Timeout"] != timeout:
        aws("lambda", "update-function-configuration",
            "--function-name", name,
            "--memory-size", str(memory),
            "--timeout", str(timeout))
        aws("lambda", "wait", "function-updated",
            "--function-name", name)

    print("Lambda configurada:", name)

integration = aws("apigatewayv2", "get-integration",
                  "--api-id", API, "--integration-id", "3lsii5b")

if integration["IntegrationType"] != "AWS_PROXY":
    raise SystemExit("Tipo de integracion inesperado")

if (integration["IntegrationUri"] != PROXY
        or integration["PayloadFormatVersion"] != "2.0"
        or integration["TimeoutInMillis"] != 30000):
    aws("apigatewayv2", "update-integration",
        "--api-id", API,
        "--integration-id", "3lsii5b",
        "--integration-uri", PROXY,
        "--payload-format-version", "2.0",
        "--timeout-in-millis", "30000")

route = aws("apigatewayv2", "get-route",
            "--api-id", API, "--route-id", "uagndo1")

if route["Target"] != "integrations/3lsii5b":
    aws("apigatewayv2", "update-route",
        "--api-id", API, "--route-id", "uagndo1",
        "--target", "integrations/3lsii5b")

stage = aws("apigatewayv2", "get-stage",
            "--api-id", API, "--stage-name", "$default")

if not stage["AutoDeploy"]:
    aws("apigatewayv2", "update-stage",
        "--api-id", API, "--stage-name", "$default",
        "--auto-deploy")

print("API Gateway configurado correctamente")

mappings = aws("lambda", "list-event-source-mappings",
               "--function-name", "recetaya-reserva",
               "--event-source-arn", QUEUE)["EventSourceMappings"]

if len(mappings) > 1:
    raise SystemExit("Asociaciones duplicadas")

if not mappings:
    mapping = aws("lambda", "create-event-source-mapping",
                  "--function-name", "recetaya-reserva",
                  "--event-source-arn", QUEUE,
                  "--batch-size", "1", "--enabled")
else:
    mapping = mappings[0]
    if mapping["State"] != "Enabled" or mapping["BatchSize"] != 1:
        mapping = aws("lambda", "update-event-source-mapping",
                      "--uuid", mapping["UUID"],
                      "--batch-size", "1", "--enabled")

for _ in range(30):
    current = aws("lambda", "get-event-source-mapping",
                  "--uuid", mapping["UUID"])
    if current["State"] == "Enabled":
        print("Trigger SQS habilitado correctamente")
        break
    time.sleep(5)
else:
    raise SystemExit("No se confirmo la habilitacion del trigger")

print("Configuracion serverless finalizada")
