#!/bin/bash

# Export environment variables
export TF_VAR_project_id="cripto-trader-475201"
export TF_VAR_environment="prd"
export TF_VAR_region="southamerica-east1"
export TF_VAR_service_name="trader-bot"
export TF_VAR_image="${TF_VAR_region}-docker.pkg.dev/${TF_VAR_project_id}/versions/${TF_VAR_service_name}:latest"
export GOOGLE_APPLICATION_CREDENTIALS="/home/leo/keys/cripto-trader-475201-dbd7c441010a.json"

cd terraform

# Initialize Terraform
terraform init -backend-config="bucket=${TF_VAR_project_id}-tfstate" -backend-config="prefix=${TF_VAR_service_name}/${TF_VAR_environment}" -reconfigure 



# Build Docker image
if [ "$1" == "build" ]; then
  docker build -t gcr.io/${TF_VAR_project_id}/${TF_VAR_service_name}:${TF_VAR_environment} .
  docker push gcr.io/${TF_VAR_project_id}/${TF_VAR_service_name}:${TF_VAR_environment}
fi

# Apply the Terraform configuration
if [ "$1" == "apply" ]; then
  terraform apply -auto-approve
fi

# Destroy the Terraform configuration
if [ "$1" == "destroy" ]; then
  terraform destroy -auto-approve "$2"
fi

# Unlock the Terraform state
if [ "$1" == "unlock" ]; then
  terraform force-unlock -force "$2"
fi