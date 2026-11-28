terraform {
  required_version = ">= 1.10.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}
data "aws_availability_zones" "available" {
  state = "available"
}

locals {
  availability_zones = slice(
    data.aws_availability_zones.available.names,
    0,
    2
  )

  subnets = {
    public_1 = {
      cidr = var.subnet_cidrs["public_1"]
      az   = local.availability_zones[0]
      type = "public"
    }

    public_2 = {
      cidr = var.subnet_cidrs["public_2"]
      az   = local.availability_zones[1]
      type = "public"
    }

    app_1 = {
      cidr = var.subnet_cidrs["app_1"]
      az   = local.availability_zones[0]
      type = "app"
    }

    app_2 = {
      cidr = var.subnet_cidrs["app_2"]
      az   = local.availability_zones[1]
      type = "app"
    }

    db_1 = {
      cidr = var.subnet_cidrs["db_1"]
      az   = local.availability_zones[0]
      type = "db"
    }

    db_2 = {
      cidr = var.subnet_cidrs["db_2"]
      az   = local.availability_zones[1]
      type = "db"
    }
  }
}

resource "aws_vpc" "main" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name = "${var.project_name}-${var.environment}-vpc"
  }
}

resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id

  tags = {
    Name = "${var.project_name}-${var.environment}-igw"
  }
}

resource "aws_subnet" "main" {
  for_each = local.subnets

  vpc_id                  = aws_vpc.main.id
  cidr_block              = each.value.cidr
  availability_zone       = each.value.az
  map_public_ip_on_launch = each.value.type == "public"

  tags = {
    Name = "${var.project_name}-${var.environment}-${each.key}"
    Tier = each.value.type
  }
}

resource "aws_eip" "nat" {
  domain = "vpc"

  tags = {
    Name = "${var.project_name}-${var.environment}-nat-eip"
  }

  depends_on = [aws_internet_gateway.main]
}

resource "aws_nat_gateway" "main" {
  allocation_id = aws_eip.nat.id
  subnet_id     = aws_subnet.main["public_1"].id

  tags = {
    Name = "${var.project_name}-${var.environment}-nat"
  }

  depends_on = [aws_internet_gateway.main]
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.main.id
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-public-rt"
  }
}

resource "aws_route_table" "app" {
  vpc_id = aws_vpc.main.id

  route {
    cidr_block     = "0.0.0.0/0"
    nat_gateway_id = aws_nat_gateway.main.id
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-app-rt"
  }
}

resource "aws_route_table" "database" {
  vpc_id = aws_vpc.main.id

  tags = {
    Name = "${var.project_name}-${var.environment}-database-rt"
  }
}

resource "aws_route_table_association" "public" {
  for_each = {
    public_1 = aws_subnet.main["public_1"].id
    public_2 = aws_subnet.main["public_2"].id
  }

  subnet_id      = each.value
  route_table_id = aws_route_table.public.id
}

resource "aws_route_table_association" "app" {
  for_each = {
    app_1 = aws_subnet.main["app_1"].id
    app_2 = aws_subnet.main["app_2"].id
  }

  subnet_id      = each.value
  route_table_id = aws_route_table.app.id
}

resource "aws_route_table_association" "database" {
  for_each = {
    db_1 = aws_subnet.main["db_1"].id
    db_2 = aws_subnet.main["db_2"].id
  }

  subnet_id      = each.value
  route_table_id = aws_route_table.database.id
}
