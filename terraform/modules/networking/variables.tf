variable "project_name" {
  description = "Name used to identify project resources"
  type        = string
  default     = "zero-touch"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
}

variable "vpc_cidr" {
  description = "CIDR block for the VPC"
  type        = string
  default     = "10.0.0.0/16"
}