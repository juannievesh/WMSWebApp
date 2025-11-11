terraform {
  required_version = ">= 1.6.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# -----------------------------------------------------------------------------
# Networking - Security Groups
# -----------------------------------------------------------------------------

resource "aws_security_group" "logic" {
  name        = "${var.name_prefix}-logic-sg"
  description = "Allow outbound PostgreSQL traffic to the RDS proxy"
  vpc_id      = var.vpc_id

  egress {
    description = "Allow PostgreSQL to proxy"
    from_port   = 5432
    to_port     = 5432
    protocol    = "tcp"
    security_groups = [
      aws_security_group.proxy.id
    ]
  }

  tags = merge(var.default_tags, { Name = "${var.name_prefix}-logic-sg" })
}

resource "aws_security_group" "proxy" {
  name        = "${var.name_prefix}-proxy-sg"
  description = "Accept PostgreSQL traffic from logic instances"
  vpc_id      = var.vpc_id

  ingress {
    description = "PostgreSQL from logic instances"
    from_port   = 5432
    to_port     = 5432
    protocol    = "tcp"
    security_groups = [
      aws_security_group.logic.id
    ]
  }

  egress {
    description = "Allow outbound to DB"
    from_port   = 5432
    to_port     = 5432
    protocol    = "tcp"
    security_groups = [
      aws_security_group.db.id
    ]
  }

  tags = merge(var.default_tags, { Name = "${var.name_prefix}-proxy-sg" })
}

resource "aws_security_group" "db" {
  name        = "${var.name_prefix}-db-sg"
  description = "Allow proxy access to RDS instance"
  vpc_id      = var.vpc_id

  ingress {
    description = "PostgreSQL from proxy"
    from_port   = 5432
    to_port     = 5432
    protocol    = "tcp"
    security_groups = [
      aws_security_group.proxy.id
    ]
  }

  egress {
    description = "default outbound"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(var.default_tags, { Name = "${var.name_prefix}-db-sg" })
}

resource "aws_security_group" "attacker" {
  name        = "${var.name_prefix}-attacker-sg"
  description = "Attacker instance without DB access"
  vpc_id      = var.vpc_id

  egress {
    description = "Deny outbound to proxy/db by omission"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = merge(var.default_tags, { Name = "${var.name_prefix}-attacker-sg" })
}

# -----------------------------------------------------------------------------
# Secrets & Parameter Group
# -----------------------------------------------------------------------------

resource "random_password" "db_master" {
  length  = 18
  special = true
}

resource "aws_secretsmanager_secret" "db_master" {
  name = "${var.name_prefix}/db/master"
  tags = var.default_tags
}

resource "aws_secretsmanager_secret_version" "db_master" {
  secret_id     = aws_secretsmanager_secret.db_master.id
  secret_string = jsonencode({
    username = var.db_master_username
    password = coalesce(var.db_master_password, random_password.db_master.result)
  })
}

resource "aws_db_subnet_group" "this" {
  name       = "${var.name_prefix}-db-subnets"
  subnet_ids = var.db_subnet_ids
  tags       = var.default_tags
}

resource "aws_db_parameter_group" "this" {
  name        = "${var.name_prefix}-pg"
  family      = var.db_parameter_family
  description = "Parameter group for ASR2 experiment"

  parameter {
    name  = "log_connections"
    value = "1"
  }
  parameter {
    name  = "log_disconnections"
    value = "1"
  }
  parameter {
    name  = "log_line_prefix"
    value = "%m [%p] user=%u db=%d app=%a client=%h"
  }
  parameter {
    name  = "shared_preload_libraries"
    value = "pgaudit"
    apply_method = "pending-reboot"
  }
  parameter {
    name  = "pgaudit.log"
    value = "all"
  }
  parameter {
    name  = "pgaudit.log_parameter"
    value = "on"
  }

  tags = var.default_tags
}

# -----------------------------------------------------------------------------
# RDS Instance
# -----------------------------------------------------------------------------

resource "aws_db_instance" "this" {
  identifier                 = "${var.name_prefix}-db"
  engine                     = "postgres"
  engine_version             = var.db_engine_version
  instance_class             = var.db_instance_class
  allocated_storage          = var.db_allocated_storage
  max_allocated_storage      = var.db_max_allocated_storage
  db_subnet_group_name       = aws_db_subnet_group.this.name
  vpc_security_group_ids     = [aws_security_group.db.id]
  username                   = var.db_master_username
  password                   = coalesce(var.db_master_password, random_password.db_master.result)
  multi_az                   = var.db_multi_az
  publicly_accessible        = false
  storage_encrypted          = true
  backup_retention_period    = var.db_backup_retention
  apply_immediately          = true
  parameter_group_name       = aws_db_parameter_group.this.name
  skip_final_snapshot        = var.db_skip_final_snapshot
  enabled_cloudwatch_logs_exports = ["postgresql"]

  tags = var.default_tags
}

# -----------------------------------------------------------------------------
# RDS Proxy with IAM auth
# -----------------------------------------------------------------------------

resource "aws_iam_role" "rds_proxy" {
  name = "${var.name_prefix}-rds-proxy-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "sts:AssumeRole"
      Effect = "Allow"
      Principal = {
        Service = "rds.amazonaws.com"
      }
    }]
  })

  tags = var.default_tags
}

resource "aws_iam_role_policy_attachment" "rds_proxy_secrets" {
  role       = aws_iam_role.rds_proxy.name
  policy_arn = "arn:aws:iam::aws:policy/SecretsManagerReadWrite"
}

resource "aws_db_proxy" "this" {
  name                   = "${var.name_prefix}-proxy"
  debug_logging          = false
  engine_family          = "POSTGRESQL"
  idle_client_timeout    = 1800
  require_tls            = true
  role_arn               = aws_iam_role.rds_proxy.arn
  vpc_security_group_ids = [aws_security_group.proxy.id]
  vpc_subnet_ids         = var.db_subnet_ids

  auth {
    auth_scheme = "SECRETS"
    iam_auth    = "REQUIRED"
    secret_arn  = aws_secretsmanager_secret.db_master.arn
  }

  tags = var.default_tags
}

resource "aws_db_proxy_default_target_group" "this" {
  db_proxy_name = aws_db_proxy.this.name

  connection_pool_config {
    max_connections_percent      = 90
    max_idle_connections_percent = 50
    connection_borrow_timeout    = 120
  }
}

resource "aws_db_proxy_target" "this" {
  db_proxy_name            = aws_db_proxy.this.name
  target_group_name        = aws_db_proxy_default_target_group.this.name
  db_instance_identifier   = aws_db_instance.this.id
}

# -----------------------------------------------------------------------------
# CloudWatch Logs / Metrics / SNS
# -----------------------------------------------------------------------------

resource "aws_cloudwatch_log_group" "rds_postgresql" {
  name              = "/aws/rds/instance/${aws_db_instance.this.id}/postgresql"
  retention_in_days = var.log_retention_days
  tags              = var.default_tags
}

resource "aws_sns_topic" "alerts" {
  name = "${var.name_prefix}-security-alerts"
  tags = var.default_tags
}

resource "aws_sns_topic_subscription" "email" {
  count = var.alert_email == "" ? 0 : 1

  topic_arn = aws_sns_topic.alerts.arn
  protocol  = "email"
  endpoint  = var.alert_email
}

resource "aws_cloudwatch_log_metric_filter" "auth_failed" {
  name           = "${var.name_prefix}-metric-auth-failed"
  log_group_name = aws_cloudwatch_log_group.rds_postgresql.name
  pattern        = "\"password authentication failed\""

  metric_transformation {
    name      = "${var.name_prefix}-auth-failed-count"
    namespace = var.metric_namespace
    value     = "1"
  }
}

resource "aws_cloudwatch_log_metric_filter" "no_pg_hba" {
  name           = "${var.name_prefix}-metric-no-pg-hba"
  log_group_name = aws_cloudwatch_log_group.rds_postgresql.name
  pattern        = "\"no pg_hba.conf entry\""

  metric_transformation {
    name      = "${var.name_prefix}-no-pg-hba-count"
    namespace = var.metric_namespace
    value     = "1"
  }
}

resource "aws_cloudwatch_metric_alarm" "auth_failed" {
  alarm_name          = "${var.name_prefix}-auth-failed-alarm"
  comparison_operator = "GreaterThanOrEqualToThreshold"
  evaluation_periods  = 1
  metric_name         = aws_cloudwatch_log_metric_filter.auth_failed.metric_transformation[0].name
  namespace           = var.metric_namespace
  period              = 60
  statistic           = "Sum"
  threshold           = 1
  alarm_description   = "Triggers when password authentication failures occur"
  alarm_actions       = [aws_sns_topic.alerts.arn]
}

resource "aws_cloudwatch_metric_alarm" "no_pg_hba" {
  alarm_name          = "${var.name_prefix}-no-pg-hba-alarm"
  comparison_operator = "GreaterThanOrEqualToThreshold"
  evaluation_periods  = 1
  metric_name         = aws_cloudwatch_log_metric_filter.no_pg_hba.metric_transformation[0].name
  namespace           = var.metric_namespace
  period              = 60
  statistic           = "Sum"
  threshold           = 1
  alarm_description   = "Triggers when attempts from unauthorized networks are detected"
  alarm_actions       = [aws_sns_topic.alerts.arn]
}

# -----------------------------------------------------------------------------
# IAM role for logic EC2 instance
# -----------------------------------------------------------------------------

resource "aws_iam_role" "logic_instance" {
  name = "${var.name_prefix}-logic-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "sts:AssumeRole"
      Effect = "Allow"
      Principal = {
        Service = "ec2.amazonaws.com"
      }
    }]
  })

  tags = var.default_tags
}

resource "aws_iam_role_policy_attachment" "logic_ssm" {
  role       = aws_iam_role.logic_instance.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_role_policy" "logic_rds_connect" {
  name = "${var.name_prefix}-logic-rds-connect"
  role = aws_iam_role.logic_instance.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "ConnectToProxy"
        Effect = "Allow"
        Action = [
          "rds-db:connect"
        ]
        Resource = [
          "arn:aws:rds-db:${var.aws_region}:${data.aws_caller_identity.current.account_id}:dbuser:*/*"
        ]
      },
      {
        Sid    = "ReadSecret"
        Effect = "Allow"
        Action = [
          "secretsmanager:GetSecretValue"
        ]
        Resource = [
          aws_secretsmanager_secret.db_master.arn
        ]
      }
    ]
  })
}

resource "aws_iam_instance_profile" "logic" {
  name = "${var.name_prefix}-logic-profile"
  role = aws_iam_role.logic_instance.name
}

data "aws_caller_identity" "current" {}

# -----------------------------------------------------------------------------
# EC2 Instances (logic + attacker)
# -----------------------------------------------------------------------------

locals {
  base_user_data = <<-EOT
              #!/usr/bin/env bash
              set -euo pipefail
              sudo apt-get update -y
              sudo apt-get install -y git python3 python3-pip jq
              if [ ! -d "/opt/WMSWebApp" ]; then
                sudo git clone ${var.repo_url} /opt/WMSWebApp
              fi
              sudo chown -R ubuntu:ubuntu /opt/WMSWebApp || true
              cd /opt/WMSWebApp
              python3 -m pip install --upgrade pip
              pip3 install -r requirements.txt
            EOT

  attacker_extra_user_data = <<-EOT
              cd /opt/WMSWebApp/experiments/asr2-confidencialidad/scripts
              chmod +x runner.sh
            EOT
}

resource "aws_instance" "logic" {
  ami                         = var.logic_ami_id
  instance_type               = var.logic_instance_type
  subnet_id                   = var.logic_subnet_id
  vpc_security_group_ids      = [aws_security_group.logic.id]
  key_name                    = var.ec2_key_name
  iam_instance_profile        = aws_iam_instance_profile.logic.name
  associate_public_ip_address = false

  user_data = base64encode(local.base_user_data)

  tags = merge(var.default_tags, { Name = "${var.name_prefix}-logic" })
}

resource "aws_instance" "attacker" {
  ami                    = var.attacker_ami_id
  instance_type          = var.attacker_instance_type
  subnet_id              = var.attacker_subnet_id
  vpc_security_group_ids = [aws_security_group.attacker.id]
  key_name               = var.ec2_key_name

  user_data = base64encode(join("\n", [local.base_user_data, local.attacker_extra_user_data]))

  tags = merge(var.default_tags, { Name = "${var.name_prefix}-attacker" })
}


