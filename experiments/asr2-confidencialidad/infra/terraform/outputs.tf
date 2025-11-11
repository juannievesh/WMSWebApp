output "db_endpoint" {
  description = "Endpoint of the RDS PostgreSQL instance."
  value       = aws_db_instance.this.address
}

output "db_proxy_endpoint" {
  description = "Endpoint of the RDS Proxy."
  value       = aws_db_proxy.this.endpoint
}

output "sns_topic_arn" {
  description = "SNS topic ARN for security alerts."
  value       = aws_sns_topic.alerts.arn
}

output "logic_instance_id" {
  description = "ID of the logic EC2 instance."
  value       = aws_instance.logic.id
}

output "attacker_instance_id" {
  description = "ID of the attacker EC2 instance."
  value       = aws_instance.attacker.id
}

output "logic_instance_private_ip" {
  description = "Private IP of logic EC2."
  value       = aws_instance.logic.private_ip
}

output "attacker_instance_private_ip" {
  description = "Private IP of attacker EC2."
  value       = aws_instance.attacker.private_ip
}

output "cloudwatch_log_group" {
  description = "CloudWatch Log Group capturing PostgreSQL events."
  value       = aws_cloudwatch_log_group.rds_postgresql.name
}

