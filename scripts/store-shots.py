#!/usr/bin/env python3
"""Replaces ONLY the store screenshots (texts, icons and feature graphics are left alone).

  store-shots.py asc <key.p8>   App Store: the iPhone 6.9" set (APP_IPHONE_67) of the editable version
                                (PREPARE_FOR_SUBMISSION / rejected). The live version's screenshots are
                                locked by Apple, so there must be a new version open in App Store Connect.
  store-shots.py play           Google Play: phoneScreenshots of all 7 listings (env PLAY_KEY = service
                                account key file); the change is committed right away.
  store-shots.py check          only checks that every file exists.

Files: store/screenshots/<lang>/{ios,android}/<SHOTS>.png (made by design/shots.cjs)."""
import hashlib, json, os, pathlib, sys, time, urllib.error, urllib.request
ROOT = pathlib.Path(__file__).resolve().parent.parent; STORE = ROOT / "store"
SHOTS = ["1-play", "2-belt", "3-cook", "4-market", "5-map", "6-menu"]
ASC_LOC = {"tr": "tr", "en-US": "en", "de-DE": "de", "es-ES": "es", "fr-FR": "fr", "pt-BR": "pt", "ru": "ru"}
PLAY_LOC = {"tr-TR": "tr", "en-US": "en", "de-DE": "de", "es-ES": "es", "fr-FR": "fr", "pt-BR": "pt", "ru-RU": "ru"}
files = lambda lang, dev: [STORE / "screenshots" / lang / dev / f"{s}.png" for s in SHOTS]
for lang in ASC_LOC.values():
    for dev in ("ios", "android"):
        for f in files(lang, dev): assert f.exists(), f
mode = sys.argv[1] if len(sys.argv) > 1 else "check"
if mode == "check": print("tamam:", len(SHOTS), "görüntü x 7 dil x 2 mağaza"); sys.exit(0)

if mode == "play":
    sys.path.insert(0, str(pathlib.Path(__file__).parent)); import play_api as p
    e = p.call("POST", "/edits", {})["id"]
    for loc, lang in PLAY_LOC.items():
        p.call("DELETE", f"/edits/{e}/listings/{loc}/phoneScreenshots")
        for f in files(lang, "android"):
            p.call("POST", f"{p.U}/edits/{e}/listings/{loc}/phoneScreenshots?uploadType=media", raw=f.read_bytes(), ct="image/png")
        print("Play", loc, len(SHOTS), "görüntü")
    r = p.call("POST", f"/edits/{e}:commit", soft=True) or p.call("POST", f"/edits/{e}:commit?changesNotSentForReview=true", soft=True) or {}
    print("kaydedildi", r.get("id")); sys.exit(0)

if mode != "asc": sys.exit("kullanım: store-shots.py asc <key.p8> | play | check")
import jwt
KEY = open(sys.argv[2]).read()
def token():
    now = int(time.time())
    return jwt.encode({"iss": os.environ["ASC_ISSUER_ID"], "iat": now, "exp": now + 1100, "aud": "appstoreconnect-v1"},
                      KEY, algorithm="ES256", headers={"kid": os.environ["ASC_KEY_ID"], "typ": "JWT"})
def api(method, path, body=None):
    req = urllib.request.Request("https://api.appstoreconnect.apple.com" + path, method=method,
                                 data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": "Bearer " + token(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as r:
            t = r.read(); return json.loads(t) if t else {}
    except urllib.error.HTTPError as err:
        raise SystemExit(f"::error::{method} {path} → {err.code}\n{err.read().decode()}")
def get_all(path):
    out = []
    while path:
        r = api("GET", path); out += r.get("data", [])
        nxt = r.get("links", {}).get("next"); path = nxt.replace("https://api.appstoreconnect.apple.com", "") if nxt else None
    return out
app_id = api("GET", "/v1/apps?filter[bundleId]=com.listeal.rafavcisi")["data"][0]["id"]
vers = get_all(f"/v1/apps/{app_id}/appStoreVersions?filter[platform]=IOS")
ver = next((v for v in vers if v["attributes"]["appStoreState"] in ("PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED", "METADATA_REJECTED")), None)
if not ver:
    print("::warning::Düzenlenebilir sürüm yok (" + ", ".join(f"{v['attributes']['versionString']}={v['attributes']['appStoreState']}" for v in vers[:4]) +
          "). Yayındaki sürümün görüntüleri değişmez; önce yeni sürümü aç."); sys.exit(0)
print("sürüm", ver["attributes"]["versionString"], ver["attributes"]["appStoreState"])
for l in get_all(f"/v1/appStoreVersions/{ver['id']}/appStoreVersionLocalizations"):
    loc = l["attributes"]["locale"]
    if loc not in ASC_LOC: continue
    sets = get_all(f"/v1/appStoreVersionLocalizations/{l['id']}/appScreenshotSets")
    st = next((s for s in sets if s["attributes"]["screenshotDisplayType"] == "APP_IPHONE_67"), None) or \
        api("POST", "/v1/appScreenshotSets", {"data": {"type": "appScreenshotSets", "attributes": {"screenshotDisplayType": "APP_IPHONE_67"},
            "relationships": {"appStoreVersionLocalization": {"data": {"type": "appStoreVersionLocalizations", "id": l["id"]}}}}})["data"]
    for old in get_all(f"/v1/appScreenshotSets/{st['id']}/appScreenshots"): api("DELETE", f"/v1/appScreenshots/{old['id']}")
    for f in files(ASC_LOC[loc], "ios"):
        img = f.read_bytes()
        r = api("POST", "/v1/appScreenshots", {"data": {"type": "appScreenshots", "attributes": {"fileName": f.name, "fileSize": len(img)},
                "relationships": {"appScreenshotSet": {"data": {"type": "appScreenshotSets", "id": st["id"]}}}}})["data"]
        for op in r["attributes"]["uploadOperations"]:
            urllib.request.urlopen(urllib.request.Request(op["url"], method=op["method"], data=img[op["offset"]:op["offset"] + op["length"]],
                                   headers={h["name"]: h["value"] for h in op["requestHeaders"]})).read()
        api("PATCH", f"/v1/appScreenshots/{r['id']}", {"data": {"type": "appScreenshots", "id": r["id"],
            "attributes": {"uploaded": True, "sourceFileChecksum": hashlib.md5(img).hexdigest()}}})
    print("App Store", loc, len(SHOTS), "görüntü")
print("bitti")
