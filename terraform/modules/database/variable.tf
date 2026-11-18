variable "environment" {
  type = string
}

variable "database_subnet_ids" {
  type = list(string)
}

variable "database_security_group_id" {
  type = string
}

variable "database_name" {
  type    = string
  default = "zero_touch"
}

variable "master_username" {
  type    = string
  default = "zero_touch_admin"
}

variable "instance_class" {
  type    = string
  default = "db.t3.micro"
}
