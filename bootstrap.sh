#!/bin/sh
# This script enables the compute api in the given project.
# 
# Usage: 
#   bootstrap.sh PROJECTID
#

project_id=$1
#bucket="gs://${project_id}-terraform-state"
gcloud services enable compute.googleapis.com storage.googleapis.com --project="${project_id}"
echo "Done bootstrapping: ${project_id}"
