# containerlab

Terraform configuration for a Debian VM in Google Cloud, with a public IP and
SSH access.

## Prerequisites

- A Google Cloud project with billing enabled and permissions to enable APIs,
  create a storage bucket, and manage Compute Engine resources.
- Google Cloud CLI, Terraform, and an SSH key pair.
- Authenticate the CLI with `gcloud auth login` and Terraform with
  `gcloud auth application-default login`.


### Created on 17.12.2026

The garage project: `oa184-2026-11-18-dz8bc-1` 
The state bucket: `gs://oa184-2026-11-18-dz8bc-1-terraform-state`

## Set up

The bootstrap script enables the required APIs and creates a private,
versioned bucket named `<project-id>-terraform-state`. Bucket names are
globally unique; creation fails if the name is already in use. The optional
second argument sets the bucket location (default: `europe-west1`).

```sh
export PROJECT_ID="your-project-id"
./bootstrap-state.sh "$PROJECT_ID"

terraform init -backend-config="bucket=${PROJECT_ID}-terraform-state"
export TF_VAR_project_id="$PROJECT_ID"
export TF_VAR_ssh_username="your-linux-username"
export TF_VAR_ssh_public_key="$(cat ~/.ssh/id_ed25519.pub)"
terraform apply
```

The VM defaults to `europe-west1-b`; override `region` and `zone` together
using Terraform variables if needed. Connect using the output IP:

```sh
ssh -i ~/.ssh/id_ed25519 "${TF_VAR_ssh_username}@$(terraform output -raw public_ip)"
```

SSH port 22 is open to the public internet. Restrict `ssh_source_ranges` if
you know the IP ranges from which you will connect. Access to the state bucket
should also be restricted: Terraform state may contain sensitive information.

Run `terraform destroy` with the same variables to remove the VM and network.
The state bucket is managed separately and must be deleted manually when no
longer needed, including its object versions.
