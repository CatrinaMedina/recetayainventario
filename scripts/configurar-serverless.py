
# Configuracion automatizada de red - EFT

VPC = "vpc-0ae16fef78905bb0d"
SG_EC2 = "sg-0169d9a1608fddbe0"
SG_RESERVA = "sg-0a71ac7c95cdcea9b"
SG_PROXY = "sg-0f6e61e35fe74f640"

grupos = aws(
    "ec2", "describe-security-groups",
    "--group-ids", SG_EC2, SG_RESERVA, SG_PROXY
)["SecurityGroups"]

if len(grupos) != 3 or any(
    grupo["VpcId"] != VPC for grupo in grupos
):
    raise SystemExit("Configuracion VPC inesperada")

reglas = [
    ("tcp", 2377, SG_EC2, "Administracion Swarm"),
    ("tcp", 7946, SG_EC2, "Comunicacion Swarm TCP"),
    ("udp", 7946, SG_EC2, "Comunicacion Swarm UDP"),
    ("udp", 4789, SG_EC2, "Red Overlay Swarm"),
    ("tcp", 8080, SG_PROXY, "API Gateway privado"),
    ("tcp", 8082, SG_RESERVA, "Recetas Lambda"),
    ("tcp", 8083, SG_RESERVA, "Inventario Lambda")
]

for protocolo, puerto, origen, descripcion in reglas:

    existentes = aws(
        "ec2", "describe-security-group-rules",
        "--filters", "Name=group-id,Values=" + SG_EC2
    )["SecurityGroupRules"]

    encontrada = any(
        not regla["IsEgress"]
        and regla["IpProtocol"] == protocolo
        and regla.get("FromPort") == puerto
        and regla.get("ToPort") == puerto
        and regla.get("ReferencedGroupInfo", {}).get(
            "GroupId"
        ) == origen
        for regla in existentes
    )

    if encontrada:
        print("Regla existente:", descripcion)
    else:
        permiso = [{
            "IpProtocol": protocolo,
            "FromPort": puerto,
            "ToPort": puerto,
            "UserIdGroupPairs": [{
                "GroupId": origen,
                "Description": descripcion
            }]
        }]

        aws(
            "ec2", "authorize-security-group-ingress",
            "--group-id", SG_EC2,
            "--ip-permissions", json.dumps(permiso)
        )

        print("Regla creada:", descripcion)

print("Configuracion de red AWS verificada correctamente")
