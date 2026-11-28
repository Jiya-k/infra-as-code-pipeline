variable "application_secret_arn" {
  description = "Environment-specific ARN of application signing secrets in Secrets Manager"
  type        = string
}

variable "vpc_cidr" {
  description = "VPC CIDR for the selected environment"
  type        = string
}

variable "subnet_cidrs" {
  description = "Subnet CIDRs for the selected environment"
  type        = map(string)
}