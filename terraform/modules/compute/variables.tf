variable "project_name" {
  description = "Project resource name prefix"
  type        = string
  default     = "zero-touch"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
}

variable "frontend_image" {
  description = "Frontend container image"
  type        = string
}

variable "backend_image" {
  description = "Backend container image"
  type        = string
}

variable "frontend_security_group_id" {
  type = string
}

variable "backend_security_group_id" {
  type = string
}

variable "app_subnet_ids" {
  type = list(string)
}

variable "execution_role_arn" {
  type = string
}

variable "task_role_arn" {
  type = string
}

variable "frontend_target_group_arn" {
  type = string
}

variable "backend_target_group_arn" {
  type = string
}

variable "frontend_log_group" {
  type = string
}

variable "backend_log_group" {
  type = string
}

variable "aws_region" {
  type    = string
  default = "ap-south-1"
}

variable "database_secret_arn" {
  type = string
}

variable "database_name" {
  type    = string
  default = "zero_touch"
}

variable "database_host" {
  type = string
}

variable "database_port" {
  type    = number
  default = 5432
}

variable "application_secret_arn" {
  description = "ARN of the application signing secrets in Secrets Manager"
  type        = string
}

variable "frontend_origin" {
  description = "Public frontend origin used for backend CORS"
  type        = string
}