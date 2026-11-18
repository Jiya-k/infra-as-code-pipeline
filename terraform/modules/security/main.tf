resource "aws_security_group" "alb" {
  name        = "zero-touch-${var.environment}-alb-sg"
  description = "Allow web traffic to the Application Load Balancer"
  vpc_id      = var.vpc_id

  ingress {
    description = "HTTP traffic"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "HTTPS traffic"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "zero-touch-${var.environment}-alb-sg"
  }
}

resource "aws_security_group" "frontend" {
  name        = "zero-touch-${var.environment}-frontend-sg"
  description = "Allow frontend traffic only from ALB"
  vpc_id      = var.vpc_id

  ingress {
    description     = "React frontend traffic from ALB"
    from_port       = 80
    to_port         = 80
    protocol        = "tcp"
    security_groups = [aws_security_group.alb.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "zero-touch-${var.environment}-frontend-sg"
  }
}

resource "aws_security_group" "backend" {
  name        = "zero-touch-${var.environment}-backend-sg"
  description = "Allow Flask API traffic only from ALB"
  vpc_id      = var.vpc_id

  ingress {
    description     = "Flask API traffic from ALB"
    from_port       = var.backend_port
    to_port         = var.backend_port
    protocol        = "tcp"
    security_groups = [aws_security_group.alb.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "zero-touch-${var.environment}-backend-sg"
  }
}

resource "aws_security_group" "database" {
  name        = "zero-touch-${var.environment}-database-sg"
  description = "Allow PostgreSQL only from Flask backend"
  vpc_id      = var.vpc_id

  ingress {
    description     = "PostgreSQL from backend ECS tasks"
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.backend.id]
  }

  tags = {
    Name = "zero-touch-${var.environment}-database-sg"
  }
}

data "aws_iam_policy_document" "ecs_tasks_assume_role" {
  statement {
    effect = "Allow"

    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["ecs-tasks.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "ecs_execution" {
  name               = "Capstone3-ECS-Execution-${var.environment}"
  assume_role_policy = data.aws_iam_policy_document.ecs_tasks_assume_role.json

  tags = {
    Project     = "Zero-Touch-Deployments"
    Environment = var.environment
  }
}

resource "aws_iam_role_policy_attachment" "ecs_execution" {
  role       = aws_iam_role.ecs_execution.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}

resource "aws_iam_role" "ecs_task" {
  name               = "Capstone3-ECS-Task-${var.environment}"
  assume_role_policy = data.aws_iam_policy_document.ecs_tasks_assume_role.json

  tags = {
    Project     = "Zero-Touch-Deployments"
    Environment = var.environment
  }
}