#!/usr/bin/env bash
# Return Zero REST API cURL Examples

TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
BASE_URL="https://api.example.com"

# 1. Fetch first page of items (limit 20)
curl -s -X GET "${BASE_URL}/v1/items?limit=20" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Accept: application/json"

# 2. Fetch subsequent page using opaque cursor
CURSOR="eyJjcmVhdGVkX2F0IjoxNzI1OTE4NzAwLCJpZCI6Iml0ZW0tMTAyIn0="
curl -s -X GET "${BASE_URL}/v1/items?cursor=${CURSOR}&limit=20" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Accept: application/json"

# 3. Fetch single item detail
curl -s -X GET "${BASE_URL}/v1/items/item-101" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Accept: application/json"

# 4. Perform idempotent action (LIKE) with client-minted UUID
ACTION_ID=$(uuidgen 2>/dev/null || echo "c8b67b14-8f23-4d76-9c44-b4a1b023f46a")
curl -s -X POST "${BASE_URL}/v1/items/item-101/actions" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Idempotency-Key: ${ACTION_ID}" \
  -H "Content-Type: application/json" \
  -d "{\"action_id\": \"${ACTION_ID}\", \"kind\": \"LIKE\"}"
