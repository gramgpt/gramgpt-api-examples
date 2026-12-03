"""Control running GramGPT tasks, standard library only.

    export GRAMGPT_API_KEY=ggk_live_...
    python task_control.py list                          # active tasks
    python task_control.py status  <task_id>
    python task_control.py pause   <task_id>             # DM / group broadcasts only
    python task_control.py resume  <task_id>
    python task_control.py add     <task_id> @user1 @user2
    python task_control.py update  <task_id> '{"min_delay_seconds": 90}'
    python task_control.py cancel  <task_id>
    python task_control.py prompts                       # your AI prompts → ai_prompt_id

Live changes (pause, resume, add, update) work on running spam_pm and
group_spammer tasks; other modules answer 409 not_supported.
"""

import json
import os
import sys
import urllib.error
import urllib.request
import uuid

KEY = os.environ.get("GRAMGPT_API_KEY") or sys.exit("set GRAMGPT_API_KEY=ggk_live_...")


def call(method, path, body=None):
    headers = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}
    if method == "POST":
        headers["Idempotency-Key"] = str(uuid.uuid4())
    req = urllib.request.Request("https://gramgpt.io/api/v1" + path, method=method, headers=headers,
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return json.load(e)


cmd, rest = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("", [])
if cmd == "list":
    for t in call("GET", "/tasks/?active=true")["results"]:
        print(t["id"], t["script_name"], t["status"], t["tags"])
elif cmd == "prompts":
    for p in call("GET", "/prompts/")["results"]:
        print(p["id"], p["module_name"], p["name"])
elif cmd == "status":
    print(json.dumps(call("GET", f"/tasks/{rest[0]}/"), ensure_ascii=False, indent=2))
elif cmd == "pause":
    print(call("POST", "/tools/pause_task/", {"task_id": rest[0]}))
elif cmd == "resume":
    print(call("POST", "/tools/resume_task/", {"task_id": rest[0]}))
elif cmd == "add":
    print(call("POST", "/tools/add_targets/", {"task_id": rest[0], "targets": rest[1:]}))
elif cmd == "update":
    print(call("POST", "/tools/update_task/", {"task_id": rest[0], "config": json.loads(rest[1])}))
elif cmd == "cancel":
    print(call("POST", "/tools/cancel_task/", {"task_id": rest[0]}))
else:
    sys.exit(__doc__)
