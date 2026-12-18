# containerlab

Terraform configuration for a Debian VM in the Google Cloud. 

## Prerequisites

- Have a Google Cloud project with billing enabled and permissions to enable APIs.
- Have Google Cloud CLI and Terraform as well as an SSH key pair. 


**Authenticae**

First authenticate the CLI with `gcloud auth login` and Terraform with 
`gcloud auth application-default login`. 


**Enable API's**

The project needs certain apis enabled (and possibly other things bootstrapped).
For this i have created the `bootstrap.sh`. Please run it to bootstrap a project.
Provide the project id as its only argument.  `./bootstrap.sh PROJECT_ID`.

## Initialize Terraform and deploy

This terraform code requires some variables (see `variables.tf`).
Provide them through `terraform.tfvars` file in the root of this
repository. Then initialize with `terraform init`. 

Once you have initiailized terraform you can deploy it with the usual 
`terraform plan` followed by a `terraform apply`. 

The VM defaults to `europe-west1-b`; override `region` and `zone` together
using Terraform variables if needed. Connect using the output IP:

SSH port 22 is open to the public internet. Restrict `ssh_source_ranges` if
you know the IP ranges from which you will connect. Access to the state bucket
should also be restricted: Terraform state may contain sensitive information.

Run `terraform destroy` with the same variables to remove the VM and network.
The state bucket is managed separately and must be deleted manually when no
longer needed, including its object versions.
