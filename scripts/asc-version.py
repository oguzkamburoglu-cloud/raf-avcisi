#!/usr/bin/env python3
"""Opens a new App Store version (if none is being prepared) and fills "What's New" in every language.
argv[1] = key file, argv[2] = version string (e.g. 1.7)."""
import json, os, sys, time, urllib.request, urllib.error
import jwt
KEY = open(sys.argv[1]).read(); VS = sys.argv[2]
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
        if soft: print("  !", method, path.split("?")[0], e.code, msg[:400]); return None
        raise SystemExit(f"::error::{method} {path} → {e.code}\n{msg[:3000]}")

NEW = {
 "tr": "• Ekranda takılı kalan ürün hatası düzeltildi\n• Küçük iyileştirmeler",
 "en": "• Fixed a product that could get stuck on screen\n• Small improvements",
 "de": "• Fehler behoben: Ein Produkt konnte auf dem Bildschirm hängen bleiben\n• Kleine Verbesserungen",
 "es": "• Corregido un producto que podía quedarse atascado en pantalla\n• Pequeñas mejoras",
 "fr": "• Correction d'un produit qui pouvait rester bloqué à l'écran\n• Petites améliorations",
 "pt": "• Corrigido um produto que podia ficar preso na tela\n• Pequenas melhorias",
 "ru": "• Исправлен товар, который мог застрять на экране\n• Небольшие улучшения",
 "it": "• Corretto un prodotto che poteva rimanere bloccato sullo schermo\n• Piccoli miglioramenti",
 "ja": "• 商品が画面に残ったままになる不具合を修正\n• 細かな改善",
 "ko": "• 상품이 화면에 멈춰 있는 문제를 수정했습니다\n• 작은 개선",
 "zh-Hans": "• 修复了商品可能卡在屏幕上的问题\n• 细节改进",
 "zh-Hant": "• 修正商品可能卡在畫面上的問題\n• 細節改進",
}
def pick(loc):
    if loc in NEW: return NEW[loc]
    if loc.startswith("zh"): return NEW["zh-Hant" if ("Hant" in loc or loc in ("zh-TW", "zh-HK")) else "zh-Hans"]
    return NEW.get(loc.split("-")[0], NEW["en"])

app_id = api("GET", "/v1/apps?filter[bundleId]=com.listeal.rafavcisi")["data"][0]["id"]
vers = api("GET", f"/v1/apps/{app_id}/appStoreVersions?filter[platform]=IOS&limit=50")["data"]
ver = next((v for v in vers if v["attributes"]["appStoreState"] in ("PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED", "METADATA_REJECTED")), None)
if ver and ver["attributes"]["versionString"] != VS:
    api("PATCH", f"/v1/appStoreVersions/{ver['id']}", {"data": {"type": "appStoreVersions", "id": ver["id"], "attributes": {"versionString": VS}}})
    print("hazırlanan sürüm", ver["attributes"]["versionString"], "→", VS)
if not ver:
    ver = api("POST", "/v1/appStoreVersions", {"data": {"type": "appStoreVersions",
        "attributes": {"platform": "IOS", "versionString": VS, "releaseType": "AFTER_APPROVAL"},
        "relationships": {"app": {"data": {"type": "apps", "id": app_id}}}}})["data"]
    print("yeni sürüm açıldı:", VS)
for l in api("GET", f"/v1/appStoreVersions/{ver['id']}/appStoreVersionLocalizations?limit=50")["data"]:
    loc = l["attributes"]["locale"]
    r = api("PATCH", f"/v1/appStoreVersionLocalizations/{l['id']}", {"data": {"type": "appStoreVersionLocalizations", "id": l["id"],
            "attributes": {"whatsNew": pick(loc)}}}, soft=True)
    print("yenilikler", loc, "tamam" if r else "sorunlu")
