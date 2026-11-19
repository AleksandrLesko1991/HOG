#!/usr/bin/env python3
"""CJ Dropshipping API 2.0 helper. Stdlib only.
Usage:
  CJ_API_KEY=... python3 cj.py search "led lamp" [--page 1]
  CJ_API_KEY=... python3 cj.py stock <pid>
  CJ_API_KEY=... python3 cj.py product <pid>
Output: JSON on stdout. Token cached in $CJ_TOKEN_CACHE (default ./.cj_token.json, gitignored).
Endpoint paths follow https://developers.cjdropshipping.com/en/api/api2/ -- verify params there if a call fails.
"""
import json, os, sys, time, urllib.parse, urllib.request

BASE = "https://developers.cjdropshipping.com/api2.0/v1"
CACHE = os.environ.get("CJ_TOKEN_CACHE", ".cj_token.json")


def _req(method, path, params=None, body=None, token=None):
    url = BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(url, data=data, method=method)
    r.add_header("Content-Type", "application/json")
    if token:
        r.add_header("CJ-Access-Token", token)
    with urllib.request.urlopen(r, timeout=30) as resp:
        out = json.load(resp)
    if not out.get("result", True) and out.get("code") not in (200, None):
        raise RuntimeError(f"CJ error {out.get('code')}: {out.get('message')}")
    return out.get("data")


def token():
    try:
        c = json.load(open(CACHE))
        if c["expires"] > time.time() + 3600:
            return c["accessToken"]
    except Exception:
        pass
    key = os.environ["CJ_API_KEY"]
    d = _req("POST", "/authentication/getAccessToken", body={"apiKey": key})
    # token lives ~15 days; CJ rate-limits this endpoint (1 call / 5 min) so always cache
    json.dump({"accessToken": d["accessToken"], "expires": time.time() + 14 * 86400}, open(CACHE, "w"))
    os.chmod(CACHE, 0o600)
    return d["accessToken"]


def search(keyword, page=1, size=20):
    return _req("GET", "/product/list", {"productNameEn": keyword, "pageNum": page, "pageSize": size}, token=token())


def product(pid):
    return _req("GET", "/product/query", {"pid": pid}, token=token())


def stock(pid):
    """Per-warehouse stock. Each row has countryCode (CN/US/DE/...) and quantity fields."""
    return _req("GET", "/product/stock/getInventoryByPid", {"pid": pid}, token=token())


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "search":
        page = int(sys.argv[sys.argv.index("--page") + 1]) if "--page" in sys.argv else 1
        print(json.dumps(search(sys.argv[2], page), ensure_ascii=False))
    elif cmd == "stock":
        print(json.dumps(stock(sys.argv[2]), ensure_ascii=False))
    elif cmd == "product":
        print(json.dumps(product(sys.argv[2]), ensure_ascii=False))
    else:
        sys.exit(__doc__)
