output "vpc_id" {
  description = "ID of the VPC"
  value       = aws_vpc.main.id
}

output "public_subnet_ids" {
  description = "IDs of public subnets"
  value = [
    aws_subnet.main["public_1"].id,
    aws_subnet.main["public_2"].id
  ]
}

output "app_subnet_ids" {
  description = "IDs of private application subnets"
  value = [
    aws_subnet.main["app_1"].id,
    aws_subnet.main["app_2"].id
  ]
}

output "database_subnet_ids" {
  description = "IDs of private database subnets"
  value = [
    aws_subnet.main["db_1"].id,
    aws_subnet.main["db_2"].id
  ]
}

output "availability_zones" {
  description = "Availability zones used by the VPC"
  value       = local.availability_zones
}

output "nat_gateway_id" {
  description = "ID of the NAT Gateway"
  value       = aws_nat_gateway.main.id
}