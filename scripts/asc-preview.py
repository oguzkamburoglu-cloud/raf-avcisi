#!/usr/bin/env python3
"""Uploads the App Store app preview videos (store/onizleme/<lang>.mp4, 886x1920, 15-30 s) to the
iPhone 6.9" preview set (IPHONE_67) of every localization of the editable version. A locale without its
own video gets en.mp4. Existing previews in the set are replaced. argv[1] = key file."""
import hashlib, json, os, sys, time, urllib.request, urllib.error, pathlib
import jwt
KEY = open(sys.argv[1]).read()
DIR = pathlib.Path(__file__).resolve().parent.parent / "store" / "onizleme"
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
        raise SystemExit(f"::error::{method} {path} → {err.code}\n{err.read().decode()[:3000]}")
def get_all(path):
    out = []
    while path:
        r = api("GET", path); out += r.get("data", [])
        nxt = r.get("links", {}).get("next"); path = nxt.replace("https://api.appstoreconnect.apple.com", "") if nxt else None
    return out
def video(loc):
    for name in (loc, loc.split("-")[0], "en"):
        f = DIR / f"{name}.mp4"
        if f.exists(): return f
app_id = api("GET", "/v1/apps?filter[bundleId]=com.listeal.rafavcisi")["data"][0]["id"]
vers = get_all(f"/v1/apps/{app_id}/appStoreVersions?filter[platform]=IOS")
ver = next((v for v in vers if v["attributes"]["appStoreState"] in ("PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED", "METADATA_REJECTED")), None)
if not ver:
    print("::warning::Düzenlenebilir sürüm yok (" + ", ".join(f"{v['attributes']['versionString']}={v['attributes']['appStoreState']}" for v in vers[:4]) +
          "). Önizleme videosu yalnızca hazırlanan sürüme eklenebilir; önce yeni sürümü aç."); sys.exit(0)
print("sürüm", ver["attributes"]["versionString"], ver["attributes"]["appStoreState"])
for l in get_all(f"/v1/appStoreVersions/{ver['id']}/appStoreVersionLocalizations"):
    loc = l["attributes"]["locale"]; f = video(loc)
    if not f: continue
    sets = get_all(f"/v1/appStoreVersionLocalizations/{l['id']}/appPreviewSets")
    st = next((s for s in sets if s["attributes"]["previewType"] == "IPHONE_67"), None) or \
        api("POST", "/v1/appPreviewSets", {"data": {"type": "appPreviewSets", "attributes": {"previewType": "IPHONE_67"},
            "relationships": {"appStoreVersionLocalization": {"data": {"type": "appStoreVersionLocalizations", "id": l["id"]}}}}})["data"]
    for old in get_all(f"/v1/appPreviewSets/{st['id']}/appPreviews"): api("DELETE", f"/v1/appPreviews/{old['id']}")
    data = f.read_bytes()
    r = api("POST", "/v1/appPreviews", {"data": {"type": "appPreviews",
            "attributes": {"fileName": f"raf-avcisi-{f.stem}.mp4", "fileSize": len(data), "mimeType": "video/mp4", "previewFrameTimeCode": "00:00:05:00"},
            "relationships": {"appPreviewSet": {"data": {"type": "appPreviewSets", "id": st["id"]}}}}})["data"]
    for op in r["attributes"]["uploadOperations"]:
        urllib.request.urlopen(urllib.request.Request(op["url"], method=op["method"], data=data[op["offset"]:op["offset"] + op["length"]],
                               headers={h["name"]: h["value"] for h in op["requestHeaders"]})).read()
    api("PATCH", f"/v1/appPreviews/{r['id']}", {"data": {"type": "appPreviews", "id": r["id"],
        "attributes": {"uploaded": True, "sourceFileChecksum": hashlib.md5(data).hexdigest()}}})
    print("önizleme", loc, f.name, len(data) // 1024, "KB yüklendi (Apple işlemesi 24 saate kadar sürebilir)")
print("bitti")
