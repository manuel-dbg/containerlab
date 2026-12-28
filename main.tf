terraform {
  required_version = ">= 1.3.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = ">= 5.0, < 8.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
  zone    = var.zone
}

resource "google_compute_network" "vm" {
  name                    = "containerlab"
  auto_create_subnetworks = false
}

resource "google_compute_subnetwork" "vm" {
  name          = "containerlab"
  region        = var.region
  network       = google_compute_network.vm.id
  ip_cidr_range = "10.0.0.0/24"
}

resource "google_compute_firewall" "ssh" {
  name    = "containerlab-ssh"
  network = google_compute_network.vm.id

  allow {
    protocol = "tcp"
    ports    = ["22"]
  }

  source_ranges = var.ssh_source_ranges
  target_tags   = ["containerlab-ssh"]
}

resource "google_compute_firewall" "web" {
  name    = "containerlab-web"
  network = google_compute_network.vm.id

  allow {
    protocol = "tcp"
    ports    = ["80", "443", "3001"]
  }

  source_ranges = ["0.0.0.0/0"]
  target_tags   = ["containerlab-web"]
}

resource "google_compute_instance" "vm" {
  name                      = "containerlab"
  machine_type              = "e2-standard-2"
  allow_stopping_for_update = true # Required to allow tf to stop instance during change
  zone                      = var.zone
  tags                      = ["containerlab-ssh", "containerlab-web"]

  boot_disk {
    initialize_params {
      image = "debian-cloud/debian-12"
    }
  }

  network_interface {
    subnetwork = google_compute_subnetwork.vm.id

    access_config {}
  }

  metadata = {
    ssh-keys = "${var.ssh_username}:${trimspace(var.ssh_public_key)}"
    startup-script = templatefile("${path.module}/startup.sh.tftpl", {
      first_boot_script = file("${path.module}/userdata.sh")
      every_boot_script = file("${path.module}/every-boot.sh")
    })
  }
}

output "public_ip" {
  value = google_compute_instance.vm.network_interface[0].access_config[0].nat_ip
}
