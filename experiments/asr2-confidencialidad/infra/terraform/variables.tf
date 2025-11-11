variable "aws_region" {
  description = "AWS region to deploy the experiment infrastructure."
  type        = string
}

variable "name_prefix" {
  description = "Prefix applied to resource names."
  type        = string
  default     = "asr2"
}

variable "vpc_id" {
  description = "VPC ID where resources will be created."
  type        = string
}

variable "db_subnet_ids" {
  description = "Private subnet IDs for the RDS instance and proxy."
  type        = list(string)
}

variable "logic_subnet_id" {
  description = "Subnet ID for the logic EC2 instance."
  type        = string
}

variable "attacker_subnet_id" {
  description = "Subnet ID for the attacker EC2 instance."
  type        = string
}

variable "db_parameter_family" {
  description = "Parameter group family (e.g. postgres16)."
  type        = string
  default     = "postgres16"
}

variable "db_engine_version" {
  description = "PostgreSQL engine version."
  type        = string
  default     = "16.3"
}

variable "db_instance_class" {
  description = "Instance class for RDS."
  type        = string
  default     = "db.t3.medium"
}

variable "db_allocated_storage" {
  description = "Allocated storage in GiB."
  type        = number
  default     = 20
}

variable "db_max_allocated_storage" {
  description = "Max auto scaling storage in GiB."
  type        = number
  default     = 100
}

variable "db_backup_retention" {
  description = "Backup retention in days."
  type        = number
  default     = 7
}

variable "db_multi_az" {
  description = "Whether to enable Multi-AZ."
  type        = bool
  default     = false
}

variable "db_skip_final_snapshot" {
  description = "Skip final snapshot on destroy."
  type        = bool
  default     = true
}

variable "db_master_username" {
  description = "Master username for the RDS instance."
  type        = string
  default     = "masteruser"
}

variable "db_master_password" {
  description = "Optional master password (auto generated if empty)."
  type        = string
  default     = null
  sensitive   = true
}

variable "alert_email" {
  description = "Email address to subscribe to SNS alarms (leave blank to skip)."
  type        = string
  default     = ""
}

variable "metric_namespace" {
  description = "Namespace for CloudWatch custom metrics."
  type        = string
  default     = "ASR2Security"
}

variable "log_retention_days" {
  description = "Retention days for CloudWatch Log Group."
  type        = number
  default     = 14
}

variable "logic_ami_id" {
  description = "AMI ID for the logic EC2 instance."
  type        = string
}

variable "attacker_ami_id" {
  description = "AMI ID for the attacker EC2 instance."
  type        = string
}

variable "logic_instance_type" {
  description = "Instance type for logic EC2."
  type        = string
  default     = "t3.micro"
}

variable "attacker_instance_type" {
  description = "Instance type for attacker EC2."
  type        = string
  default     = "t3.micro"
}

variable "ec2_key_name" {
  description = "Key pair name for SSH access (optional if using SSM)."
  type        = string
  default     = null
}

variable "repo_url" {
  description = "Git repository URL to clone in the EC2 instances."
  type        = string
  default     = "https://github.com/<tu-org>/WMSWebApp.git"
}

variable "default_tags" {
  description = "Default tags applied to resources."
  type        = map(string)
  default     = {}
}

