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
 "tr": "• Yeni: Son dakika! Son 20 saniyede puanlar 2 kat, az ürün kaldıysa 10 saniye uzatma\n• Şanslı sandık: 3 dokunuşla aç, her dokunuşta bronzdan elmasa yükselebilir\n• Hafta sonu Zafer yolu: 10 basamak, 3 can, bayraklarda sandık\n• Parlayan yeni ödüller ve yazar kasa şeklinde patron sandığı",
 "en": "• New: Last minute! Points double in the final 20 seconds, plus 10 seconds of overtime when only a few products are left\n• Lucky chest: open it with 3 taps; each tap can upgrade it from bronze up to diamond\n• Weekend Victory Road: 10 steps, 3 lives, chests at every flag\n• Shiny new rewards and a cash-register boss chest",
 "de": "• Neu: Letzte Minute! In den letzten 20 Sekunden doppelte Punkte, und 10 Sekunden Verlängerung, wenn nur noch wenige Produkte übrig sind\n• Glückstruhe: Mit 3 Tipps öffnen, jeder Tipp kann sie von Bronze bis Diamant aufwerten\n• Siegesweg am Wochenende: 10 Schritte, 3 Leben, Truhen an jeder Flagge\n• Glänzende neue Belohnungen und eine Registrierkassen-Bosstruhe",
 "es": "• Nuevo: ¡Último minuto! Puntos dobles en los últimos 20 segundos y 10 segundos de prórroga si quedan pocos productos\n• Cofre de la suerte: ábrelo con 3 toques; cada toque puede subirlo de bronce a diamante\n• Camino de la victoria el fin de semana: 10 pasos, 3 vidas y cofres en cada bandera\n• Nuevas recompensas brillantes y un cofre de jefe en forma de caja registradora",
 "fr": "• Nouveau : dernière minute ! Points doublés pendant les 20 dernières secondes, et 10 secondes de prolongation s'il reste peu de produits\n• Coffre chanceux : ouvre-le en 3 touches ; chaque touche peut le faire passer du bronze au diamant\n• Route de la victoire le week-end : 10 étapes, 3 vies, un coffre à chaque drapeau\n• De nouvelles récompenses brillantes et un coffre de boss en forme de caisse enregistreuse",
 "pt": "• Novo: Último minuto! Pontos em dobro nos 20 segundos finais e 10 segundos de prorrogação quando restam poucos produtos\n• Baú da sorte: abra com 3 toques; cada toque pode subir do bronze ao diamante\n• Caminho da vitória no fim de semana: 10 passos, 3 vidas e baús em cada bandeira\n• Novas recompensas brilhantes e um baú de chefe em forma de caixa registradora",
 "ru": "• Новинка: последняя минута! В последние 20 секунд очки удваиваются, а если осталось мало товаров, дают 10 секунд овертайма\n• Счастливый сундук: открой тремя касаниями, каждое может улучшить его от бронзы до алмаза\n• Путь к победе по выходным: 10 шагов, 3 жизни, сундуки на каждом флажке\n• Новые блестящие награды и сундук босса в виде кассы",
 "it": "• Novità: ultimo minuto! Punti doppi negli ultimi 20 secondi e 10 secondi di supplementare se restano pochi prodotti\n• Forziere fortunato: aprilo con 3 tocchi, ogni tocco può farlo salire da bronzo a diamante\n• Strada della vittoria nel weekend: 10 passi, 3 vite, forzieri a ogni bandiera\n• Nuove ricompense brillanti e un forziere del boss a forma di registratore di cassa",
 "ja": "• 新機能：ラストミニット！最後の20秒は得点2倍、商品が残りわずかなら10秒の延長\n• ラッキー宝箱：3回タップで開封、タップごとにブロンズからダイヤまでランクアップのチャンス\n• 週末の勝利ロード：10マス、ライフ3つ、旗ごとに宝箱\n• キラキラの新しいごほうびと、レジ型のボス宝箱",
 "ko": "• 새 기능: 마지막 1분! 마지막 20초 동안 점수 2배, 상품이 조금만 남으면 10초 연장\n• 행운 상자: 3번 탭해서 열고, 탭할 때마다 브론즈에서 다이아몬드까지 올라갈 수 있어요\n• 주말 승리의 길: 10칸, 생명 3개, 깃발마다 상자\n• 반짝이는 새 보상과 금전등록기 모양의 보스 상자",
 "zh-Hans": "• 新功能：最后一分钟！最后20秒得分翻倍，商品所剩无几时加时10秒\n• 幸运宝箱：点3下打开，每次点击都可能从青铜升级到钻石\n• 周末胜利之路：10步、3条生命，每面旗帜都有宝箱\n• 闪亮的新奖励和收银机造型的首领宝箱",
 "zh-Hant": "• 新功能：最後一分鐘！最後20秒得分加倍，商品所剩無幾時加時10秒\n• 幸運寶箱：點3下打開，每次點擊都可能從青銅升級到鑽石\n• 週末勝利之路：10步、3條生命，每面旗幟都有寶箱\n• 閃亮的新獎勵和收銀機造型的首領寶箱",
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
