"""Minimal GramGPT webhook receiver, standard library only.

Register it (the response carries the signing secret, shown once):

    curl -s -X POST https://gramgpt.io/api/v1/webhooks/ \
      -H "Authorization: Bearer $GRAMGPT_API_KEY" -H "Content-Type: application/json" \
      -d '{"url": "https://your-host.example/gramgpt"}'

Then run:  GRAMGPT_WEBHOOK_SECRET=... python webhook_receiver.py
Events: task.completed, dm.received, keyword.matched — https://gramgpt.io/api/v1/docs/
"""

import hashlib
import hmac
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

SECRET = os.environ["GRAMGPT_WEBHOOK_SECRET"].encode()
seen = set()  # dedupe on event_id: a redelivery carries the same id


def is_valid(raw_body: bytes, signature: str) -> bool:
    expected = "sha256=" + hmac.new(SECRET, raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


class Hook(BaseHTTPRequestHandler):
    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if not is_valid(raw, self.headers.get("X-GramGPT-Signature", "")):
            self.send_response(401)
            self.end_headers()
            return
        self.send_response(200)  # answer 2xx fast, work after
        self.end_headers()
        event = json.loads(raw)
        if event["event_id"] in seen:
            return
        seen.add(event["event_id"])
        if event["event"] == "task.completed":
            print("task", event["task_id"], event["script_name"], "→", event["status"])
        elif event["event"] == "dm.received":
            print("DM to account", event["account_id"], "from", event["peer"], ":", event["text"])
        elif event["event"] == "keyword.matched":
            print(event["matched_keywords"], "in", event["message_link"])


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8080))), Hook).serve_forever()
