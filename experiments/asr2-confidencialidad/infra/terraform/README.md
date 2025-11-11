# Terraform – Experimento ASR2

Este módulo aprovisiona toda la infraestructura necesaria para el experimento de confidencialidad (ASR2) en AWS:

- RDS PostgreSQL con parameter group y exportación de logs
- RDS Proxy con autenticación IAM
- Secrets Manager para credenciales del master user
- Security Groups segmentados (`logic`, `proxy`, `db`, `attacker`)
- Instancias EC2 (logic-instance, attacker-instance) con el repositorio clonado
- CloudWatch Log Group, filtros de métricas, alarmas y SNS

## Requisitos

- Terraform ≥ 1.6
- AWS CLI configurado (credenciales con permisos RDS, EC2, IAM, CloudWatch, SNS)
- VPC y subredes privadas existentes (para RDS, logic-instance y attacker-instance)
- AMIs disponibles para las instancias (por ejemplo, Ubuntu 22.04 LTS)

## Variables principales

| Variable | Descripción |
|----------|-------------|
| `aws_region` | Región AWS (ej. `us-east-1`). |
| `vpc_id` | ID de la VPC donde se desplegarán los recursos. |
| `db_subnet_ids` | Subredes privadas para RDS y Proxy. |
| `logic_subnet_id` | Subred (privada) para `logic-instance`. |
| `attacker_subnet_id` | Subred (puede ser pública/privada) para `attacker-instance`. |
| `logic_ami_id`, `attacker_ami_id` | AMI para las instancias EC2. |
| `repo_url` | URL del repositorio (por defecto el actual). |
| `alert_email` | (Opcional) correo para suscribir a SNS. |

Consulta `variables.tf` para ver todos los parámetros y valores por defecto.

## Ejemplo de variables (`terraform.tfvars`)

```hcl
aws_region           = "us-east-1"
vpc_id               = "vpc-0abc123456789"
db_subnet_ids        = ["subnet-0aa111", "subnet-0bb222"]
logic_subnet_id      = "subnet-0cc333"
attacker_subnet_id   = "subnet-0dd444"
logic_ami_id         = "ami-0123456789abcdef0"
attacker_ami_id      = "ami-0123456789abcdef0"
repo_url             = "https://github.com/<tu-org>/WMSWebApp.git"
alert_email          = "seguridad@example.com"
default_tags = {
  Project = "WMS-ASR2"
  Owner   = "Equipo Seguridad"
}
```

## Pasos

```bash
cd experiments/asr2-confidencialidad/infra/terraform
# (Opcional) Instalar Terraform con tfenv:
# ./install_terraform.sh
terraform init
terraform plan -out=tfplan
terraform apply tfplan
```

Una vez aplicado:
- Revisa el output para obtener el endpoint del Proxy (`db_proxy_endpoint`) y de la instancia (`db_endpoint`).
- Verifica la suscripción al SNS (correo enviará confirmación).
- Desde la `attacker-instance`, exporta variables (`DB_HOST`, `DB_USER`, etc.) y ejecuta `./runner.sh`.

## Limpieza

```bash
terraform destroy
```

Si `db_skip_final_snapshot = false`, Terraform solicitará un nombre de snapshot antes de destruir.

> **Nota:** El user data de las instancias instala dependencias y clona este repositorio en `/opt/WMSWebApp`. Ajusta el script si utilizas otro repositorio o requieres configuraciones adicionales.

