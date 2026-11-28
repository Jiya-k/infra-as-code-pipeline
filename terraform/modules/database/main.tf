terraform {
  required_version = ">= 1.10.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}
resource "aws_db_subnet_group" "main" {
  name        = "zero-touch-${var.environment}-db-subnets"
  description = "Private database subnets for Zero-Touch Deployments"
  subnet_ids  = var.database_subnet_ids

  tags = {
    Name        = "zero-touch-${var.environment}-db-subnets"
    Environment = var.environment
    Project     = "Zero-Touch-Deployments"
  }
}

resource "aws_db_instance" "main" {
  identifier = "zero-touch-${var.environment}-postgres"

  engine         = "postgres"
  engine_version = "16"

  instance_class        = var.instance_class
  allocated_storage     = 20
  max_allocated_storage = 50
  storage_type          = "gp3"
  storage_encrypted     = true

  db_name  = var.database_name
  username = var.master_username

  manage_master_user_password = true

  db_subnet_group_name   = aws_db_subnet_group.main.name
  vpc_security_group_ids = [var.database_security_group_id]
  publicly_accessible    = false

  multi_az                   = false
  backup_retention_period    = 1
  auto_minor_version_upgrade = true

  skip_final_snapshot = true
  deletion_protection = false

  enabled_cloudwatch_logs_exports = ["postgresql"]

  tags = {
    Name        = "zero-touch-${var.environment}-postgres"
    Environment = var.environment
    Project     = "Zero-Touch-Deployments"
  }
}
