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
 "tr": "• Kod kullan: App Store hediye kodlarını dükkândan kullan\n• App Store sayfasındaki paketler artık doğrudan oyunda\n• Etkinlik kartları Zafer Yolu ve Haftalık Lig'i doğrudan açar\n• Hata düzeltmeleri ve iyileştirmeler",
 "en": "• Redeem code: use App Store gift codes right from the shop\n• Packs from the App Store page now go straight into the game\n• Event cards open Victory Road and the Weekly League directly\n• Bug fixes and improvements",
 "de": "• Code einlösen: App-Store-Geschenkcodes direkt im Shop nutzen\n• Pakete von der App-Store-Seite landen jetzt direkt im Spiel\n• Event-Karten öffnen Siegesweg und Wochenliga direkt\n• Fehlerbehebungen und Verbesserungen",
 "es": "• Canjear código: usa códigos regalo de la App Store desde la tienda\n• Los packs de la página de la App Store llegan directo al juego\n• Las tarjetas de eventos abren el Camino de la victoria y la Liga semanal\n• Correcciones y mejoras",
 "fr": "• Utiliser un code : utilise les codes cadeaux App Store depuis la boutique\n• Les packs de la page App Store arrivent directement dans le jeu\n• Les cartes d'événement ouvrent la Route de la victoire et la Ligue de la semaine\n• Corrections et améliorations",
 "pt": "• Resgatar código: use códigos-presente da App Store direto na loja\n• Pacotes da página da App Store agora vão direto para o jogo\n• Os cartões de evento abrem o Caminho da vitória e a Liga semanal\n• Correções e melhorias",
 "ru": "• Активировать код: подарочные коды App Store прямо в магазине игры\n• Наборы со страницы App Store теперь сразу попадают в игру\n• Карточки событий сразу открывают Путь к победе и Недельную лигу\n• Исправления и улучшения",
 "it": "• Riscatta codice: usa i codici regalo dell'App Store dal negozio\n• I pacchetti della pagina App Store arrivano subito nel gioco\n• Le schede evento aprono direttamente Strada della vittoria e Lega settimanale\n• Correzioni e miglioramenti",
 "ja": "• コードを使う：ショップからApp Storeのギフトコードを利用\n• App Storeページのパックがそのままゲームに届きます\n• イベントカードから勝利ロードと週間リーグを直接開けます\n• 不具合の修正と改善",
 "ko": "• 코드 사용: 상점에서 App Store 기프트 코드를 바로 사용\n• App Store 페이지의 패키지가 바로 게임에 들어와요\n• 이벤트 카드에서 승리의 길과 주간 리그를 바로 열어요\n• 버그 수정 및 개선",
 "zh-Hans": "• 兑换代码：在商店中直接使用 App Store 礼品代码\n• App Store 页面上的礼包现在直接进入游戏\n• 活动卡片可直接打开胜利之路和每周联赛\n• 问题修复和改进",
 "zh-Hant": "• 兌換代碼：在商店中直接使用 App Store 禮品代碼\n• App Store 頁面上的禮包現在直接進入遊戲\n• 活動卡片可直接打開勝利之路和每週聯賽\n• 問題修復和改進"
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
