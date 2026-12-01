#!/usr/bin/env python3
"""Replaces the iPhone 6.9" screenshots of the version being prepared in all 7 languages with
store/screenshots/<lang>/ios/ (App Review 2.3.7, 1 Dec 2026: no sale/% badges in screenshots).
Prints any other screenshot or preview sets so they can be checked. argv[1] = key file."""
import hashlib, json, os, pathlib, sys, time, urllib.request, urllib.error
import jwt
ROOT = pathlib.Path(__file__).resolve().parent.parent
LOCALES = {"tr": "tr", "en-US": "en", "de-DE": "de", "es-ES": "es", "fr-FR": "fr", "pt-BR": "pt", "ru": "ru"}
SHOTS = ["1-start", "2-play", "3-level", "4-win", "5-bonus"]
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
        raise SystemExit(f"::error::{method} {path} → {e.code}: {e.read().decode()[:3000]}")

app = api("GET", "/v1/apps?filter[bundleId]=com.listeal.rafavcisi")["data"][0]["id"]
ver = next(v for v in api("GET", f"/v1/apps/{app}/appStoreVersions?filter[platform]=IOS")["data"]
           if v["attributes"]["appStoreState"] in ("PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED", "METADATA_REJECTED"))
print("sürüm", ver["attributes"]["versionString"], ver["attributes"]["appStoreState"])
for l in api("GET", f"/v1/appStoreVersions/{ver['id']}/appStoreVersionLocalizations?limit=50")["data"]:
    loc, lid = l["attributes"]["locale"], l["id"]
    sets = api("GET", f"/v1/appStoreVersionLocalizations/{lid}/appScreenshotSets?limit=50")["data"]
    for s in sets: print(" ", loc, "set", s["attributes"]["screenshotDisplayType"])
    for p in api("GET", f"/v1/appStoreVersionLocalizations/{lid}/appPreviewSets?limit=50")["data"]: print(" ", loc, "önizleme", p["attributes"]["previewType"])
    if loc not in LOCALES: print("  ! bu dilin görüntüleri yok, dokunulmadı"); continue
    st = next((s for s in sets if s["attributes"]["screenshotDisplayType"] == "APP_IPHONE_67"), None)
    if not st:
        st = api("POST", "/v1/appScreenshotSets", {"data": {"type": "appScreenshotSets", "attributes": {"screenshotDisplayType": "APP_IPHONE_67"},
                 "relationships": {"appStoreVersionLocalization": {"data": {"type": "appStoreVersionLocalizations", "id": lid}}}}})["data"]
    for e in api("GET", f"/v1/appScreenshotSets/{st['id']}/appScreenshots?limit=50")["data"]:
        api("DELETE", f"/v1/appScreenshots/{e['id']}")
    ids = []
    for s in SHOTS:
        img = (ROOT / "store/screenshots" / LOCALES[loc] / "ios" / f"{s}.png").read_bytes()
        r = api("POST", "/v1/appScreenshots", {"data": {"type": "appScreenshots", "attributes": {"fileName": f"{s}.png", "fileSize": len(img)},
                "relationships": {"appScreenshotSet": {"data": {"type": "appScreenshotSets", "id": st["id"]}}}}})["data"]
        for op in r["attributes"]["uploadOperations"]:
            urllib.request.urlopen(urllib.request.Request(op["url"], method=op["method"], data=img[op["offset"]:op["offset"] + op["length"]],
                                   headers={h["name"]: h["value"] for h in op["requestHeaders"]})).read()
        api("PATCH", f"/v1/appScreenshots/{r['id']}", {"data": {"type": "appScreenshots", "id": r["id"],
            "attributes": {"uploaded": True, "sourceFileChecksum": hashlib.md5(img).hexdigest()}}})
        ids.append(r["id"])
    print(" ", loc, "5 yeni ekran görüntüsü yüklendi")
time.sleep(20)
for l in api("GET", f"/v1/appStoreVersions/{ver['id']}/appStoreVersionLocalizations?limit=50")["data"]:
    for s in api("GET", f"/v1/appStoreVersionLocalizations/{l['id']}/appScreenshotSets?limit=50")["data"]:
        sh = api("GET", f"/v1/appScreenshotSets/{s['id']}/appScreenshots?limit=50")["data"]
        print("kontrol", l["attributes"]["locale"], s["attributes"]["screenshotDisplayType"], [(x["attributes"]["fileName"], (x["attributes"].get("assetDeliveryState") or {}).get("state")) for x in sh])
