variable "vpc_id" {
  description = "VPC ID where security groups will be created"
  type        = string
}

variable "environment" {
  description = "Deployment environment"
  type        = string
}

variable "backend_port" {
  description = "Port used by the Flask backend container"
  type        = number
  default     = 5000
}