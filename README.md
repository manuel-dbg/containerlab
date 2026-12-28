# containerlab

Terraform configuration for a Debian VM in the Google Cloud.
This is intended to be run from your google garage cloud workstation.
It creates a VM in a project that you provide. You need to create that 
project in the developer portal of the google garage.

## Prerequisites

You will need:

- A Google Cloud project with billing enabled and permissions to enable APIs.
- The Google Cloud CLI and Terraform installed as well as an SSH key pair. 

### Authenticate

Authenticating the CLI with and terraform require two calls through the gcloud
cli.

* `gcloud auth login` Authenticates your gcloud cli. 
* `gcloud auth application-default login` Authenticates terraform.

### Enable API's

The project needs additional apis enabled. I have created the `bootstrap.sh`
that does that. Please run it to bootstrap a project. Provide the project id
as its only argument.  `./bootstrap.sh PROJECT_ID`.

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


### Machine Types

Some more machine types

| Machine Type  | vCPUs    | Memory |
| ------------- | -------- |------- |
| e2-micro      | 2 shared | 1 GB   |
| e2-small      | 2 shared | 2 GB   |
| e2-medium     | 2 shared | 4 GB   |
| e2-standard-2 | 2        | 8 GB   |
| e2-standard-4 | 4        | 16 GB  |


## Destroy

Run `terraform destroy` with the same variables to remove the VM and network.
The state bucket is managed separately and must be deleted manually when no
longer needed, including its object versions.


## Containerlab Web App

Once you have set up the lab VM you will want to set up the Webapp.
Find more docs here: <https://github.com/srl-labs/containerlab-app>

Start the Webapp in a container. There are a few environment variables that you
might want to set (see below). 

```bash
docker run -d --name containerlab-app \
  --restart unless-stopped \
  --network host \
  --env WEB_TLS_ENABLE='false' \
  --env WEB_TLS_AUTO_CERT='false' \
  ghcr.io/srl-labs/containerlab-web:latest
```

 Remove the container again with
 ```bash
 docker stop containerlab-app
 docker rm containerlab-app
 ```
