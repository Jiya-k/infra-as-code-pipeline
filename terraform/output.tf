output "vpc_id" {
  description = "VPC ID"
  value       = module.networking.vpc_id
}

output "public_subnet_ids" {
  description = "Public subnet IDs"
  value       = module.networking.public_subnet_ids
}

output "app_subnet_ids" {
  description = "Private application subnet IDs"
  value       = module.networking.app_subnet_ids
}

output "database_subnet_ids" {
  description = "Private database subnet IDs"
  value       = module.networking.database_subnet_ids
}

output "nat_gateway_id" {
  description = "NAT Gateway ID"
  value       = module.networking.nat_gateway_id
}

output "alb_security_group_id" {
  value = module.security.alb_security_group_id
}

output "frontend_security_group_id" {
  value = module.security.frontend_security_group_id
}

output "backend_security_group_id" {
  value = module.security.backend_security_group_id
}

output "database_security_group_id" {
  value = module.security.database_security_group_id
}

output "ecs_execution_role_arn" {
  value = module.security.ecs_execution_role_arn
}

output "ecs_task_role_arn" {
  value = module.security.ecs_task_role_arn
}

output "frontend_repository_url" {
  value = module.compute.frontend_repository_url
}

output "backend_repository_url" {
  value = module.compute.backend_repository_url
}

output "ecs_cluster_name" {
  value = module.compute.ecs_cluster_name
}

output "ecs_cluster_arn" {
  value = module.compute.ecs_cluster_arn
}

output "frontend_log_group_name" {
  value = module.monitoring.frontend_log_group_name
}

output "backend_log_group_name" {
  value = module.monitoring.backend_log_group_name
}