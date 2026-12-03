"""Read-only look at the GramGPT account marketplace and proxy shop.

    export GRAMGPT_API_KEY=ggk_live_...
    python shop.py stock            # accounts on sale: count and price range per country
    python shop.py stock US
    python shop.py proxies          # proxy countries and periods
    python shop.py quote DE 30      # IPv4 proxy price for 30 days in Germany

Nothing here buys anything. Buying is in the docs (marketplace/orders,
proxies/shop/buy) and charges your balance — read them before you automate it:
https://gramgpt.io/api/v1/docs/
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

KEY = os.environ.get("GRAMGPT_API_KEY") or sys.exit("set GRAMGPT_API_KEY=ggk_live_...")


def call(method, path, query=None):
    url = "https://gramgpt.io/api/v1" + path + ("?" + urllib.parse.urlencode(query) if query else "")
    req = urllib.request.Request(url, method=method, headers={"Authorization": f"Bearer {KEY}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return json.load(e)


cmd, rest = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("", [])
if cmd == "stock":
    res = call("GET", "/marketplace/stock/", {"geo": rest[0]} if rest else None)
elif cmd == "proxies":
    res = call("GET", "/proxies/shop/catalog/", {"kind": "ipv4"})
elif cmd == "quote" and len(rest) == 2:
    res = call("GET", "/proxies/shop/quote/", {"kind": "ipv4", "geo": rest[0], "days": rest[1]})
else:
    sys.exit(__doc__)
print(json.dumps(res, ensure_ascii=False, indent=2))
