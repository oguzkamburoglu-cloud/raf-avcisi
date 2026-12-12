#!/usr/bin/env python3
"""Replaces the build of the version waiting for App Review with a newer one, then resubmits.
argv[1] = key file, argv[2] = build number (CFBundleVersion). Cancels the open review submission,
waits for the new build to finish processing, attaches it, then runs asc-submit.py."""
import json, os, subprocess, sys, time, urllib.request, urllib.error
import jwt
KEY = open(sys.argv[1]).read(); BUILD = sys.argv[2]
def token():
    now = int(time.time())
    return jwt.encode({"iss": os.environ["ASC_ISSUER_ID"], "iat": now, "exp": now + 1100, "aud": "appstoreconnect-v1"},
                      KEY, algorithm="ES256", headers={"kid": os.environ["ASC_KEY_ID"], "typ": "JWT"})
def api(method, path, body=None, soft=False):
    req = urllib.request.Request("https://api.appstoreconnect.apple.com" + path, method=method,
        data=json.dumps(body).encode() if body else None, headers={"Authorization": "Bearer " + token(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as r:
            t = r.read(); return json.loads(t) if t else {}
    except urllib.error.HTTPError as e:
        msg = e.read().decode()
        if soft: print(f"  ! {method} {path.split('?')[0]} {e.code}: {msg[:400]}"); return None
        raise SystemExit(f"::error::{method} {path} → {e.code}: {msg[:3000]}")

app_id = api("GET", "/v1/apps?filter[bundleId]=com.listeal.rafavcisi")["data"][0]["id"]
# 1) wait for the new build
for i in range(80):
    bs = api("GET", f"/v1/builds?filter[app]={app_id}&filter[version]={BUILD}&limit=5")["data"]
    st = bs[0]["attributes"]["processingState"] if bs else "YOK"
    print("derleme", BUILD, st, flush=True)
    if st == "VALID": break
    if st in ("FAILED", "INVALID"): raise SystemExit("::error::derleme işlenemedi")
    time.sleep(30)
else: raise SystemExit("::error::derleme zamanında hazır olmadı")
build = bs[0]
if build["attributes"].get("usesNonExemptEncryption") is None:
    api("PATCH", f"/v1/builds/{build['id']}", {"data": {"type": "builds", "id": build["id"], "attributes": {"usesNonExemptEncryption": False}}}, soft=True)
# 2) cancel the open review submission
for s in api("GET", f"/v1/reviewSubmissions?filter[app]={app_id}&filter[platform]=IOS&limit=20")["data"]:
    if s["attributes"]["state"] in ("WAITING_FOR_REVIEW", "IN_REVIEW", "UNRESOLVED_ISSUES"):
        print("iptal:", s["id"], s["attributes"]["state"])
        api("PATCH", f"/v1/reviewSubmissions/{s['id']}", {"data": {"type": "reviewSubmissions", "id": s["id"], "attributes": {"canceled": True}}})
# 3) wait for the version to become editable, attach the build
OK = ("PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED", "METADATA_REJECTED")
for i in range(40):
    vs = api("GET", f"/v1/apps/{app_id}/appStoreVersions?filter[platform]=IOS&limit=5")["data"]
    ver = next((v for v in vs if v["attributes"]["appStoreState"] in OK), None)
    print("sürümler:", [(v["attributes"]["versionString"], v["attributes"]["appStoreState"]) for v in vs[:3]], flush=True)
    if ver: break
    time.sleep(15)
else: raise SystemExit("::error::sürüm düzenlenebilir hale gelmedi")
api("PATCH", f"/v1/appStoreVersions/{ver['id']}/relationships/build", {"data": {"type": "builds", "id": build["id"]}})
print("sürüm", ver["attributes"]["versionString"], "← derleme", BUILD)
time.sleep(10)
# 4) resubmit (version + any IAP that is ready)
for i in range(4):
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "asc-submit.py"), sys.argv[1]])
    if r.returncode == 0: break
    print("yeniden deneniyor…"); time.sleep(60)
else: raise SystemExit("::error::yeniden gönderilemedi")
