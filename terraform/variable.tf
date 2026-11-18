variable "application_secret_arn" {
  description = "ARN of the application signing secrets in Secrets Manager"
  type        = string
  default     = "arn:aws:secretsmanager:ap-south-1:628270103512:secret:/zero-touch/dev/app-secrets-U9BVsF"
}