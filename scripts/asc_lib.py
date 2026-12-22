"""Shared App Store Connect API helpers (JWT from the key file in argv, env ASC_KEY_ID / ASC_ISSUER_ID)."""
import hashlib, json, os, time, urllib.error, urllib.request
import jwt

BUNDLE = "com.listeal.rafavcisi"
BASE = "https://api.appstoreconnect.apple.com"
_KEY = None

def init(key_path):
    global _KEY
    _KEY = open(key_path).read()

def token():
    now = int(time.time())
    return jwt.encode({"iss": os.environ["ASC_ISSUER_ID"], "iat": now, "exp": now + 1100, "aud": "appstoreconnect-v1"},
                      _KEY, algorithm="ES256", headers={"kid": os.environ["ASC_KEY_ID"], "typ": "JWT"})

class ApiError(Exception):
    def __init__(self, code, msg): super().__init__(f"{code} {msg}"); self.code = code; self.msg = msg

def api(method, path, body=None, soft=False, raw=False, accept=None):
    req = urllib.request.Request(BASE + path if path.startswith("/") else path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers=dict({"Authorization": "Bearer " + token(), "Content-Type": "application/json"}, **({"Accept": accept} if accept else {})))
    try:
        with urllib.request.urlopen(req) as r:
            t = r.read()
            if raw: return t
            return json.loads(t) if t else {}
    except urllib.error.HTTPError as e:
        msg = e.read().decode()
        if soft: raise ApiError(e.code, msg)
        raise SystemExit(f"::error::{method} {path} → {e.code}\n{msg}")

def get_all(path):
    out = []
    while path:
        r = api("GET", path); out += r.get("data", [])
        nxt = r.get("links", {}).get("next"); path = nxt.replace(BASE, "") if nxt else None
    return out

def rel(kind, id_):
    return {"data": {"type": kind, "id": id_}}

def create(kind, attrs, rels=None, included=None):
    body = {"data": {"type": kind, "attributes": attrs}}
    if rels: body["data"]["relationships"] = rels
    if included: body["included"] = included
    return api("POST", f"/v1/{kind}", body)["data"]

def upload(kind, attrs, rels, data, checksum=True):
    """Reserve + upload + commit an asset (screenshots, event images, IAP images)."""
    r = create(kind, attrs, rels)
    for op in r["attributes"]["uploadOperations"]:
        urllib.request.urlopen(urllib.request.Request(op["url"], method=op["method"], data=data[op["offset"]:op["offset"] + op["length"]],
                               headers={h["name"]: h["value"] for h in op["requestHeaders"]})).read()
    return api("PATCH", f"/v1/{kind}/{r['id']}", {"data": {"type": kind, "id": r["id"],
               "attributes": dict({"uploaded": True}, **({"sourceFileChecksum": hashlib.md5(data).hexdigest()} if checksum else {}))}})["data"]

def app_id():
    return api("GET", f"/v1/apps?filter[bundleId]={BUNDLE}")["data"][0]["id"]
