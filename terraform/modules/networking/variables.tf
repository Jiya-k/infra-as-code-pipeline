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

variable "subnet_cidrs" {
  description = "CIDR blocks for public, application, and database subnets"
  type        = map(string)

  validation {
    condition = alltrue([
      for key in [
        "public_1",
        "public_2",
        "app_1",
        "app_2",
        "db_1",
        "db_2"
      ] : contains(keys(var.subnet_cidrs), key)
    ])
    error_message = "All six subnet CIDRs must be provided."
  }
}