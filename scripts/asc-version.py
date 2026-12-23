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
 "tr": "• Picky takıldığında ipucu veriyor ve marketinde sana yardım ediyor\n• Mutfak bölümleri daha zorlu: daha çok açık dolap, sıradaki dolapları gör, 5 yuvalı sepet\n• Hata düzeltmeleri ve iyileştirmeler",
 "en": "• Picky gives you tips when you're stuck and helps out in your market\n• Kitchen levels are more challenging: more open cupboards, a peek at the next ones, a 5-slot basket\n• Bug fixes and improvements",
 "de": "• Picky gibt dir Tipps, wenn du feststeckst, und hilft in deinem Markt\n• Küchenlevel sind kniffliger: mehr offene Schränke, Vorschau auf die nächsten, Korb mit 5 Plätzen\n• Fehlerbehebungen und Verbesserungen",
 "es": "• Picky te da pistas cuando te atascas y te ayuda en tu súper\n• Los niveles de cocina son más desafiantes: más armarios abiertos, vista de los siguientes y cesta de 5 huecos\n• Correcciones y mejoras",
 "fr": "• Picky te donne des astuces quand tu bloques et t'aide dans ton magasin\n• Les niveaux cuisine sont plus corsés : plus de placards ouverts, aperçu des suivants, panier à 5 places\n• Corrections et améliorations",
 "pt": "• Picky dá dicas quando você trava e ajuda no seu mercado\n• As fases de cozinha estão mais desafiadoras: mais armários abertos, prévia dos próximos e cesta de 5 espaços\n• Correções e melhorias",
 "ru": "• Пики подсказывает, когда вы застряли, и помогает в вашем магазине\n• Уровни кухни стали сложнее: больше открытых шкафов, видны следующие, корзина на 5 мест\n• Исправления и улучшения",
 "it": "• Picky ti dà suggerimenti quando sei bloccato e ti aiuta nel tuo market\n• I livelli cucina sono più impegnativi: più armadietti aperti, anteprima dei prossimi, cestino da 5 posti\n• Correzioni e miglioramenti",
 "ja": "• 行き詰まったらPickyがヒントをくれて、お店でも手伝ってくれます\n• キッチンステージがより手ごたえアップ：開いた戸棚が増え、次の戸棚が見え、カゴは5枠に\n• 不具合の修正と改善",
 "ko": "• 막히면 Picky가 힌트를 주고 마켓에서도 도와줘요\n• 주방 레벨이 더 도전적으로: 열린 찬장 증가, 다음 찬장 미리 보기, 5칸 바구니\n• 버그 수정 및 개선",
 "zh-Hans": "• 卡关时 Picky 会给你提示，还会在你的超市里帮忙\n• 厨房关卡更有挑战：更多打开的橱柜、可预览接下来的橱柜、5 格篮子\n• 问题修复和改进",
 "zh-Hant": "• 卡關時 Picky 會給你提示，還會在你的超市裡幫忙\n• 廚房關卡更有挑戰：更多打開的櫥櫃、可預覽接下來的櫥櫃、5 格籃子\n• 問題修復和改進"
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
