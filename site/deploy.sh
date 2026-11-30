#!/bin/bash
# Rebuild and redeploy the stocks-watch worker (stocks.wardenlog.org).
# Uses the deploy token at ~/.config/cf-api-token (Workers Scripts edit, no DNS rights).
# F-16 gate: the full test suites run after the build and BEFORE the deploy;
# any failure refuses the deploy (set -e aborts before the PUT).
set -euo pipefail
cd "$(dirname "$0")"
python3 build.py
echo "deploy gate: running node suites"
node --test test_worker.mjs test_ingest.mjs test_page.mjs
echo "deploy gate: running python suites"
python3 -m unittest test_freshness test_build_freshness test_watch test_pipeline_shapes
echo "deploy gate: all suites passed, deploying"
TOKEN=$(cat ~/.config/cf-api-token)
curl -fsS -X PUT "https://api.cloudflare.com/client/v4/accounts/<cloudflare-account-id>/workers/scripts/stocks-watch" \
  -H "Authorization: Bearer $TOKEN" \
  -F "metadata=@metadata.json;type=application/json" \
  -F "worker.js=@dist/worker.js;type=application/javascript+module" \
  | python3 -c "import json,sys; d=json.load(sys.stdin); print('deployed:', d['result']['id'], d['result'].get('deployment_id',''))"
curl -fsS "https://stocks.wardenlog.org/api/health"
echo
