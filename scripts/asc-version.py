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
 "tr": "• Yeni bölüm: Mutfağı yerleştir! Alışverişten sonra eve dön, poşetlerdeki ürünleri buzdolabına, kilere ve dolaplara yerleştir. Süre yok, sepeti taşırma!\n• Reyon 5'ten ve her patron reyondan sonra yeni bir mutfak açılır\n• Küçük iyileştirmeler",
 "en": "• New: Unpack the kitchen! Come home from shopping and put the groceries away in the fridge, pantry and cupboards. No timer, just don't overfill the basket!\n• A new kitchen opens after aisle 5 and after every boss aisle\n• Small improvements",
 "de": "• Neu: Küche einräumen! Komm vom Einkauf nach Hause und räume die Einkäufe in Kühlschrank, Vorratsschrank und Schränke. Ohne Zeitlimit, nur der Korb darf nicht überlaufen!\n• Nach Gang 5 und jedem Boss-Gang öffnet sich eine neue Küche\n• Kleine Verbesserungen",
 "es": "• Nuevo: ¡Ordena la cocina! Vuelve de la compra y guarda los productos en la nevera, la despensa y los armarios. Sin tiempo, ¡solo no llenes la cesta!\n• Se abre una cocina nueva tras el pasillo 5 y cada pasillo jefe\n• Pequeñas mejoras",
 "fr": "• Nouveau : Range la cuisine ! Rentre des courses et range les produits dans le frigo, le garde-manger et les placards. Sans chrono, mais ne remplis pas trop le panier !\n• Une nouvelle cuisine s'ouvre après le rayon 5 et chaque rayon boss\n• Petites améliorations",
 "pt": "• Novo: Arrume a cozinha! Volte das compras e guarde os produtos na geladeira, na despensa e nos armários. Sem tempo, só não encha a cesta!\n• Uma nova cozinha abre após o corredor 5 e cada corredor chefe\n• Pequenas melhorias",
 "ru": "• Новинка: Разложи на кухне! Вернись из магазина и разложи покупки в холодильник, кладовку и шкафы. Без таймера, главное — не переполни корзину!\n• Новая кухня открывается после ряда 5 и каждого ряда-босса\n• Небольшие улучшения",
 "it": "• Novità: Sistema la cucina! Torna dalla spesa e metti i prodotti in frigo, dispensa e armadietti. Niente timer, basta non riempire troppo il cestino!\n• Una nuova cucina si apre dopo la corsia 5 e ogni corsia boss\n• Piccoli miglioramenti",
 "ja": "• 新モード「キッチンを片づけ」！買い物から帰って、食材を冷蔵庫や食品棚にしまおう。時間制限なし、カゴをあふれさせないで！\n• 通路5とボス通路のあとに新しいキッチンが開きます\n• 細かな改善",
 "ko": "• 새 모드: 주방 정리! 장을 보고 돌아와 식료품을 냉장고, 팬트리, 찬장에 정리하세요. 시간 제한 없이, 바구니만 넘치지 않게!\n• 통로 5와 보스 통로 뒤에 새 주방이 열립니다\n• 작은 개선",
 "zh-Hans": "• 新玩法：整理厨房！购物回家，把食品放进冰箱、储藏柜和橱柜。不限时，只要别让篮子装满！\n• 第5通道和每个首领通道之后开启新厨房\n• 细节改进",
 "zh-Hant": "• 新玩法：整理廚房！購物回家，把食品放進冰箱、儲藏櫃和櫥櫃。不限時，只要別讓籃子裝滿！\n• 第5通道和每個首領通道之後開啟新廚房\n• 細節改進",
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
