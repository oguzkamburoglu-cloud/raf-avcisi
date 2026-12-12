#!/usr/bin/env python3
"""Age Rating: sets the "Advertising" content descriptor to Yes (the game shows rewarded AdMob ads)
on the App Info being edited, and prints the declaration and the resulting age rating.
Fix for App Review 2.3.6 (30 Nov 2026). argv[1] = key file."""
import json, os, sys, time, urllib.request, urllib.error
import jwt
KEY = open(sys.argv[1]).read()
def token():
    now = int(time.time())
    return jwt.encode({"iss": os.environ["ASC_ISSUER_ID"], "iat": now, "exp": now + 1100, "aud": "appstoreconnect-v1"},
                      KEY, algorithm="ES256", headers={"kid": os.environ["ASC_KEY_ID"], "typ": "JWT"})
def api(method, path, body=None):
    req = urllib.request.Request("https://api.appstoreconnect.apple.com" + path, method=method,
        data=json.dumps(body).encode() if body else None, headers={"Authorization": "Bearer " + token(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as r:
            t = r.read(); return json.loads(t) if t else {}
    except urllib.error.HTTPError as e:
        raise SystemExit(f"::error::{method} {path} → {e.code}: {e.read().decode()[:4000]}")

app = api("GET", "/v1/apps?filter[bundleId]=com.listeal.rafavcisi")["data"][0]["id"]
infos = api("GET", f"/v1/apps/{app}/appInfos")["data"]
for i in infos: print("appInfo", i["id"], i["attributes"].get("state"), i["attributes"].get("appStoreState"), "yaş:", i["attributes"].get("appStoreAgeRating"))
live = ("READY_FOR_DISTRIBUTION", "READY_FOR_SALE", "REPLACED_WITH_NEW_INFO")
edit = [i for i in infos if i["attributes"].get("state") not in live and i["attributes"].get("appStoreState") not in live] or infos
for info in edit:
    d = api("GET", f"/v1/appInfos/{info['id']}/ageRatingDeclaration")["data"]
    print("ÖNCE", info["id"], json.dumps(d["attributes"], ensure_ascii=False))
    if d["attributes"].get("advertising") is True:
        print("advertising zaten Yes"); continue
    r = api("PATCH", f"/v1/ageRatingDeclarations/{d['id']}", {"data": {"type": "ageRatingDeclarations", "id": d["id"], "attributes": {"advertising": True}}})
    print("SONRA", json.dumps(r["data"]["attributes"], ensure_ascii=False))
for i in api("GET", f"/v1/apps/{app}/appInfos")["data"]: print("appInfo", i["id"], i["attributes"].get("state"), "yaş:", i["attributes"].get("appStoreAgeRating"))
for s in api("GET", f"/v1/reviewSubmissions?filter[app]={app}&filter[platform]=IOS")["data"]: print("inceleme", s["id"], s["attributes"].get("state"), s["attributes"].get("submittedDate"))
