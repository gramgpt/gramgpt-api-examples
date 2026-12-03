#!/usr/bin/env bash
# GramGPT REST API from the shell: who am I, my accounts, a dry-run launch, task status.
# Docs: https://gramgpt.io/api/v1/docs/
#   export GRAMGPT_API_KEY=ggk_live_...   (Settings → API keys in the panel)
set -euo pipefail
: "${GRAMGPT_API_KEY:?set GRAMGPT_API_KEY=ggk_live_...}"
API=https://gramgpt.io/api/v1
AUTH="Authorization: Bearer $GRAMGPT_API_KEY"

# Profile, balance, key scope and limits.
curl -s "$API/me/" -H "$AUTH"; echo

# Your Telegram accounts (paginated: count / next / results).
curl -s "$API/accounts/" -H "$AUTH"; echo

# Every tool you can call, with its input schema.
curl -s "$API/tools/" -H "$AUTH" | head -c 2000; echo

# Warming on accounts 101 and 102 — dry_run only checks config, accounts and proxies.
# Drop "dry_run" to launch for real. Idempotency-Key makes a retry safe.
curl -s -X POST "$API/tools/launch_warming/" \
  -H "$AUTH" -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{"account_ids": [101, 102], "duration_minutes": 60, "dry_run": true}'; echo

# A real launch answers {"ok": true, "output": {"task_id": "...", "status": "queued"}}.
# Status of a task:
#   curl -s "$API/tasks/<task_id>/" -H "$AUTH"
# Its log lines:
#   curl -s "$API/tasks/<task_id>/logs/" -H "$AUTH"
