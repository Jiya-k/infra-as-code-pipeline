module "networking" {
  source = "./modules/networking"

  project_name = "zero-touch"
  environment  = terraform.workspace
  vpc_cidr     = var.vpc_cidr
  subnet_cidrs = var.subnet_cidrs
}

module "security" {
  source = "./modules/security"

  vpc_id       = module.networking.vpc_id
  environment  = terraform.workspace
  backend_port = 5000
}

module "compute" {
  source = "./modules/compute"

  project_name = "zero-touch"
  environment  = terraform.workspace

  # Container image tags
  frontend_image = "v1"
  backend_image  = "v4"

  # Network and security
  app_subnet_ids             = module.networking.app_subnet_ids
  frontend_security_group_id = module.security.frontend_security_group_id
  backend_security_group_id  = module.security.backend_security_group_id

  # IAM
  execution_role_arn = module.security.ecs_execution_role_arn
  task_role_arn      = module.security.ecs_task_role_arn

  # Load balancer
  frontend_target_group_arn = module.load_balancer.frontend_target_group_arn
  backend_target_group_arn  = module.load_balancer.backend_target_group_arn

  # CloudWatch
  frontend_log_group = module.monitoring.frontend_log_group_name
  backend_log_group  = module.monitoring.backend_log_group_name

  # Database
  database_secret_arn = module.database.db_secret_arn
  database_name       = module.database.db_name
  database_host       = module.database.db_address
  database_port       = module.database.db_port

  # Application secret
  application_secret_arn = var.application_secret_arn

  frontend_origin = "http://${module.load_balancer.alb_dns_name}"

  aws_region = "ap-south-1"
}

module "monitoring" {
  source       = "./modules/monitoring"
  project_name = "zero-touch"
  environment  = terraform.workspace
}


module "load_balancer" {
  source = "./modules/load_balancer"

  environment           = terraform.workspace
  vpc_id                = module.networking.vpc_id
  public_subnet_ids     = module.networking.public_subnet_ids
  alb_security_group_id = module.security.alb_security_group_id
}


module "database" {
  source = "./modules/database"

  environment                = terraform.workspace
  database_subnet_ids        = module.networking.database_subnet_ids
  database_security_group_id = module.security.database_security_group_id

  database_name   = "zero_touch"
  master_username = "zero_touch_admin"
  instance_class  = "db.t3.micro"
}


resource "aws_iam_role_policy" "ecs_read_database_secret" {
  name = "Capstone3-Read-Secrets-${terraform.workspace}"

  role = "Capstone3-ECS-Execution-${terraform.workspace}"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "secretsmanager:GetSecretValue"
        ]
        Resource = [
          module.database.db_secret_arn,
          var.application_secret_arn
        ]
      }
    ]
  })
}
