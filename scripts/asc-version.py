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
 "tr": "• Yeni: Can sistemi! 5 kalbin var, reyonu kaybedince biri kırılır, her 20 dakikada biri dolar\n• Son şans: süre bitince ya da raflar tıkanınca boş raf veya ek süreyle devam et\n• Günlük görevlerin hepsini bitir, sandığı aç: para ve sınırsız can\n• Günlük hediyede her gün market parası, 7. gün 1 saat sınırsız can",
 "en": "• New: Lives! You have 5 hearts; losing an aisle breaks one, and one refills every 20 minutes\n• Last chance: when time runs out or the shelves jam, keep going with extra time or an empty shelf\n• Finish all daily missions to open a chest: coins and unlimited lives\n• The daily gift now pays coins every day, plus 1 hour of unlimited lives on day 7",
 "de": "• Neu: Leben! Du hast 5 Herzen; verlierst du einen Gang, zerbricht eins, alle 20 Minuten kommt eins zurück\n• Letzte Chance: Ist die Zeit um oder sind die Regale voll, mach mit Extrazeit oder einem leeren Regal weiter\n• Schaffe alle Tagesaufgaben und öffne die Truhe: Münzen und unbegrenzte Leben\n• Das Tagesgeschenk gibt jeden Tag Münzen, am 7. Tag 1 Stunde unbegrenzte Leben",
 "es": "• Nuevo: ¡Vidas! Tienes 5 corazones; perder un pasillo rompe uno y cada 20 minutos recuperas uno\n• Última oportunidad: si se acaba el tiempo o se atascan los estantes, sigue con tiempo extra o un estante vacío\n• Completa todas las misiones del día y abre el cofre: monedas y vidas ilimitadas\n• El regalo diario da monedas cada día y 1 hora de vidas ilimitadas el día 7",
 "fr": "• Nouveau : des vies ! Tu as 5 cœurs ; perdre un rayon en brise un, et un revient toutes les 20 minutes\n• Dernière chance : quand le temps est écoulé ou que les étagères sont bloquées, continue avec du temps en plus ou une étagère vide\n• Termine toutes les missions du jour et ouvre le coffre : pièces et vies illimitées\n• Le cadeau du jour donne des pièces chaque jour et 1 heure de vies illimitées le 7e jour",
 "pt": "• Novo: Vidas! Você tem 5 corações; perder um corredor quebra um, e um volta a cada 20 minutos\n• Última chance: quando o tempo acaba ou as prateleiras travam, continue com tempo extra ou uma prateleira vazia\n• Conclua todas as missões do dia e abra o baú: moedas e vidas ilimitadas\n• O presente diário dá moedas todo dia e 1 hora de vidas ilimitadas no 7º dia",
 "ru": "• Новинка: жизни! У тебя 5 сердец; проигрыш ряда разбивает одно, каждые 20 минут одно восстанавливается\n• Последний шанс: когда время вышло или полки забиты, продолжай с дополнительным временем или пустой полкой\n• Выполни все задания дня и открой сундук: монеты и бесконечные жизни\n• Ежедневный подарок даёт монеты каждый день, а на 7-й день 1 час бесконечных жизней",
 "it": "• Novità: le vite! Hai 5 cuori; perdere una corsia ne rompe uno e ne torna uno ogni 20 minuti\n• Ultima occasione: quando il tempo finisce o gli scaffali si bloccano, continua con tempo extra o uno scaffale vuoto\n• Completa tutte le missioni del giorno e apri il forziere: monete e vite illimitate\n• Il regalo giornaliero dà monete ogni giorno e 1 ora di vite illimitate il 7° giorno",
 "ja": "• 新機能：ライフ！ハートは5つ。通路に失敗すると1つ割れ、20分ごとに1つ回復します\n• ラストチャンス：時間切れや棚が詰まったら、追加時間や空の棚で続行\n• 今日のミッションをすべて達成して宝箱を開けよう：コインとライフ無制限\n• デイリーギフトで毎日コイン、7日目はライフ無制限1時間",
 "ko": "• 새 기능: 생명! 하트 5개, 통로에서 지면 하나가 깨지고 20분마다 하나가 다시 찹니다\n• 마지막 기회: 시간이 끝나거나 선반이 막히면 추가 시간이나 빈 선반으로 계속하세요\n• 오늘의 미션을 모두 끝내고 상자를 여세요: 코인과 무제한 생명\n• 매일 선물로 매일 코인, 7일째에는 1시간 무제한 생명",
 "zh-Hans": "• 新功能：生命！你有5颗心，通道失败会碎一颗，每20分钟恢复一颗\n• 最后机会：时间用完或货架卡住时，可用额外时间或空货架继续\n• 完成所有每日任务，打开宝箱：金币和无限生命\n• 每日礼物每天送金币，第7天送1小时无限生命",
 "zh-Hant": "• 新功能：生命！你有5顆心，通道失敗會碎一顆，每20分鐘恢復一顆\n• 最後機會：時間用完或貨架卡住時，可用額外時間或空貨架繼續\n• 完成所有每日任務，打開寶箱：金幣和無限生命\n• 每日禮物每天送金幣，第7天送1小時無限生命",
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
