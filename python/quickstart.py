"""GramGPT REST API from Python, standard library only.

    export GRAMGPT_API_KEY=ggk_live_...
    python quickstart.py               # lists accounts, dry-runs warming on the first two
    python quickstart.py --launch      # launches for real and waits for the task to end

Docs: https://gramgpt.io/api/v1/docs/
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

API = "https://gramgpt.io/api/v1"
KEY = os.environ.get("GRAMGPT_API_KEY") or sys.exit("set GRAMGPT_API_KEY=ggk_live_...")
FINAL = {"completed", "failed", "cancelled", "timeout"}


def call(method, path, body=None, idem=None):
    headers = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}
    if method == "POST":
        idem = idem or str(uuid.uuid4())  # same key on retry → the tool never runs twice
        headers["Idempotency-Key"] = idem
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 429:  # 100 requests/min per key; the server says how long to wait
            time.sleep(int(e.headers.get("Retry-After", "5")))
            return call(method, path, body, idem)
        # Errors come in the same envelope: ok=false, error_code, recovery_hint.
        return json.load(e)


me = call("GET", "/me/")
print("me:", json.dumps(me, ensure_ascii=False)[:300])

accounts = call("GET", "/accounts/")["results"]
print(f"{len(accounts)} accounts on this page")
ids = [a["id"] for a in accounts[:2]]
if not ids:
    sys.exit("no accounts yet — add some in the panel or via /tools/import_accounts/")

launch = "--launch" in sys.argv
res = call("POST", "/tools/launch_warming/", {
    "account_ids": ids,
    "duration_minutes": 60,
    "dry_run": not launch,       # dry run: checks config, accounts and proxies, starts nothing
    "skip_unavailable": True,    # busy or broken accounts come back in output.skipped
    "tags": ["api-example"],
})
print(json.dumps(res, ensure_ascii=False, indent=2))
if not (launch and res.get("ok")):
    sys.exit(0)

task_id = res["output"]["task_id"]
while True:  # or register a webhook and wait for task.completed — see webhook_receiver.py
    status = call("GET", f"/tasks/{task_id}/")["output"]["status"]
    print("status:", status)
    if status in FINAL:
        break
    time.sleep(30)
print(json.dumps(call("GET", f"/tasks/{task_id}/results/"), ensure_ascii=False, indent=2)[:2000])
