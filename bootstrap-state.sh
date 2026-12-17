#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 || $# -gt 2 || -z ${1:-} ]]; then
  echo "Usage: $0 PROJECT_ID [BUCKET_LOCATION]" >&2
  exit 1
fi

project_id=$1
location=${2:-europe-west1}
bucket="gs://${project_id}-terraform-state"

gcloud services enable compute.googleapis.com storage.googleapis.com --project="$project_id"
gcloud storage buckets create "$bucket" --project="$project_id" --location="$location" \
  --uniform-bucket-level-access --public-access-prevention
gcloud storage buckets update "$bucket" --project="$project_id" --versioning

echo "State bucket created: $bucket"
