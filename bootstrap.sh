#!/bin/sh

project_id=$1
#bucket="gs://${project_id}-terraform-state"
gcloud services enable compute.googleapis.com storage.googleapis.com --project="${project_id}"
echo "Done bootstrapping: ${project_id}"
