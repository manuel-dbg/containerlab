variable "project_id" {
  description = "Google Cloud project ID."
  type        = string
}

variable "region" {
  description = "Region for the VM subnet."
  type        = string
  default     = "europe-west3"
}

variable "zone" {
  description = "Zone for the VM; must be in the chosen region."
  type        = string
  default     = "europe-west3-b"
}

variable "ssh_username" {
  description = "Linux username for SSH access."
  type        = string
}

variable "ssh_public_key" {
  description = "SSH public key for the VM."
  type        = string
}

variable "ssh_source_ranges" {
  description = "IPv4 CIDR ranges allowed to connect over SSH."
  type        = list(string)
  default     = ["0.0.0.0/0"]
}
