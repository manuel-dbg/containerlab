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

The VM defaults to `europe-west3-b`; override `region` and `zone` together
using Terraform variables if needed. Connect using the output IP:

SSH port 22 is open to the public internet. Restrict `ssh_source_ranges` if
you know the IP ranges from which you will connect. Access to the state bucket
should also be restricted: Terraform state may contain sensitive information.

## VM provisioning

The GCE startup script runs as root at every boot. On the first successful
run, `userdata.sh` updates and upgrades Debian packages and installs nginx
from Debian's package repository. It records success in
`/var/lib/containerlab/provisioned`; if provisioning fails, it retries at the
next boot. The separate `every-boot.sh` hook runs at every boot, even if
first-time provisioning fails. Add recurring startup commands there.

Startup output is appended to `/var/log/containerlab-startup.log` and is also
available in the GCE startup service journal and serial console. For example:

```sh
sudo cat /var/log/containerlab-startup.log
sudo journalctl -u google-startup-scripts.service
```

Changing either script and applying Terraform updates the instance metadata,
but does not run the scripts immediately. Reboot the VM to run the updated
every-boot script. The first-time script remains skipped after it succeeds;
to deliberately run it again, remove `/var/lib/containerlab/provisioned` and
reboot. This reruns the package upgrade as well as nginx installation.

TCP ports 80 and 443 are open to public IPv4 traffic. nginx serves HTTP on
port 80 by default; opening port 443 does not configure HTTPS or provide a TLS
certificate.

Run `terraform destroy` with the same variables to remove the VM and network.
The state bucket is managed separately and must be deleted manually when no
longer needed, including its object versions.
