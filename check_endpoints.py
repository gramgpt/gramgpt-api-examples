"""Fails if an example drifts from the live API spec.

    python check_endpoints.py

1. Every REST path called in the .py/.sh examples exists in the spec.
2. Every payload in python/modules.py matches its tool's request schema:
   required fields present, no unknown top-level fields, enum values valid.
"""

import json
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).parent
SPEC = "https://gramgpt.io/api/v1/openapi.json?format=json"
CALL = re.compile(r'(?:\$API|/api/v1|call\("(?:GET|POST)", f?")(/[\w{}<>/.-]+/)')


def norm(path):  # /tasks/<task_id>/ and /tasks/{id}/ → /tasks/{}/
    return re.sub(r"[{<][^}>]*[}>]", "{}", path)


req = urllib.request.Request(SPEC, headers={"Accept": "application/json"})
spec = json.load(urllib.request.urlopen(req))
schemas = spec["components"]["schemas"]
paths = {norm(p.removeprefix("/api/v1")) for p in spec["paths"]}
errors = []

used = {}
for f in ROOT.rglob("*"):
    if f.suffix in {".py", ".sh"} and f.name != pathlib.Path(__file__).name:
        for p in CALL.findall(f.read_text()):
            # /docs/ is a link, not a call; /tools/{tool}/ is checked per tool below
            if p != "/docs/" and norm(p) != "/tools/{}/":
                used.setdefault(norm(p), f.name)
errors += [f"path {p} not in spec (in {f})" for p, f in used.items() if p not in paths]


def resolve(s):
    while isinstance(s, dict) and "$ref" in s:
        s = schemas[s["$ref"].split("/")[-1]]
    return s


sys.path.insert(0, str(ROOT / "python"))
from modules import EXAMPLES  # noqa: E402

for name, (tool, payload, _) in EXAMPLES.items():
    op = spec["paths"].get(f"/api/v1/tools/{tool}/", {}).get("post")
    if not op:
        errors.append(f"{name}: tool {tool} not in spec")
        continue
    body = resolve(op["requestBody"]["content"]["application/json"]["schema"])
    props = body.get("properties", {})
    sent = {**payload, "account_ids": [1]}
    errors += [f"{name}: missing required {k}" for k in body.get("required", []) if k not in sent]
    errors += [f"{name}: unknown field {k}" for k in sent if k not in props]
    for k, v in sent.items():
        enum = resolve(props.get(k, {})).get("enum")
        if enum and v not in enum:
            errors.append(f"{name}: {k}={v!r} not in {enum}")

print(f"{len(used)} paths, {len(EXAMPLES)} module payloads checked")
for e in errors:
    print("FAIL", e)
sys.exit(1 if errors else 0)
