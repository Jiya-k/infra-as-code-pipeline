terraform {
  required_version = ">= 1.10.0"

  backend "s3" {
    bucket         = "capstone3-terraform-state-628270103512"
    key            = "capstone3/terraform.tfstate"
    region         = "ap-south-1"
    profile        = "capstone3"
    encrypt        = true
    dynamodb_table = "capstone3-terraform-locks"
    use_lockfile   = true
  }
}
