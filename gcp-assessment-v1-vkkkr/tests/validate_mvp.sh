#!/bin/bash

set -e

BASE_URL="${BASE_URL:-http://localhost:8080}"

echo "=== Health Check ==="
curl -f "$BASE_URL/health"

echo
echo
echo "=== RAG Test ==="
curl -f -X POST "$BASE_URL/ask" \
  -H "Content-Type: application/json" \
  -d '{"question":"How long do customers have to request a refund?"}'

echo
echo
echo "=== Analytics Test ==="
curl -f "$BASE_URL/analytics/refunds"

echo
echo
echo "=== MVP validation completed successfully ==="
