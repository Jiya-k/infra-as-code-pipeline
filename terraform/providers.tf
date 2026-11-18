terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region  = "ap-south-1"
  profile = "capstone3"

  default_tags {
    tags = {
      Project     = "Zero-Touch-Deployments"
      Environment = terraform.workspace
      ManagedBy   = "Terraform"
    }
  }
}
