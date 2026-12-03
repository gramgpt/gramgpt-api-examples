"""Fails if an example calls a path the live API spec does not have.

    python check_endpoints.py
"""

import json
import pathlib
import re
import sys
import urllib.request

SPEC = "https://gramgpt.io/api/v1/openapi.json?format=json"
CALL = re.compile(r'(?:\$API|/api/v1|call\("(?:GET|POST)", f?")(/[\w{}<>/.-]+/)')


def norm(path):  # /tasks/<task_id>/ and /tasks/{id}/ → /tasks/{}/
    return re.sub(r"[{<][^}>]*[}>]", "{}", path)


req = urllib.request.Request(SPEC, headers={"Accept": "application/json"})
spec = {norm(p.removeprefix("/api/v1")) for p in json.load(urllib.request.urlopen(req))["paths"]}

used = {}
for f in pathlib.Path(__file__).parent.rglob("*"):
    if f.suffix in {".py", ".sh"} and f.name != pathlib.Path(__file__).name:
        for p in CALL.findall(f.read_text()):
            if p != "/docs/":  # link to the docs page, not an API call
                used.setdefault(norm(p), f.name)

missing = {p: f for p, f in used.items() if p not in spec}
print(f"{len(used)} paths checked")
for p, f in missing.items():
    print(f"MISSING {p}  (in {f})")
sys.exit(1 if missing else 0)
