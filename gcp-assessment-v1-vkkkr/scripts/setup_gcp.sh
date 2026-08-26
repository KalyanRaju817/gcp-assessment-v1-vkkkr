#!/bin/bash

set -e

PROJECT_ID="${PROJECT_ID:-$(gcloud config get-value project)}"
REGION="${REGION:-us-central1}"
BUCKET_NAME="${BUCKET_NAME:-${PROJECT_ID}-data-20260823}"

echo "Using project: $PROJECT_ID"
echo "Using region: $REGION"
echo "Using bucket: $BUCKET_NAME"

gcloud config set project "$PROJECT_ID"

echo "Enabling required APIs..."

gcloud services enable \
  storage.googleapis.com \
  pubsub.googleapis.com \
  bigquery.googleapis.com \
  dataform.googleapis.com \
  aiplatform.googleapis.com

echo "Creating GCS bucket if required..."

gcloud storage buckets create \
  "gs://${BUCKET_NAME}" \
  --location="$REGION" \
  2>/dev/null || echo "Bucket already exists."

echo "Creating Pub/Sub topic if required..."

gcloud pubsub topics create rag-document-events \
  2>/dev/null || echo "Topic already exists."

echo "Creating Pub/Sub subscription if required..."

gcloud pubsub subscriptions create rag-document-events-sub \
  --topic=rag-document-events \
  2>/dev/null || echo "Subscription already exists."

echo "Creating BigQuery dataset if required..."

bq --location="$REGION" mk \
  --dataset \
  "${PROJECT_ID}:aura" \
  2>/dev/null || echo "Dataset already exists."

echo ""
echo "GCP setup completed."
echo ""
echo "Project: $PROJECT_ID"
echo "Region: $REGION"
echo "Bucket: gs://$BUCKET_NAME"
echo "Pub/Sub topic: rag-document-events"
echo "Pub/Sub subscription: rag-document-events-sub"
echo "BigQuery dataset: aura"
