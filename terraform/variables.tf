variable "project_id" {}
variable "environment" { default = "prod" }
variable "region" { default = "us-central1" }
variable "service_name" { default = "trader-bot" }
variable "binance_api_key" { 
    sensitive = true
    default = ""
    }
variable "binance_secret_key" { 
    sensitive = true
    default = ""
}
variable "image" {}