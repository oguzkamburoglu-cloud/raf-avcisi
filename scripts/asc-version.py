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
 "tr": "• Yeni: Haftalık lig! 20 kişilik grubunda yarış, ilk 5'e gir, Bronzdan Elmas lige yüksel\n• Ülke sıralaması: kendi bayrağınla oynayanları ayrıca gör, hafta sonunda ödülünü al\n• Düşen ürünler molası: 15, 25, 35... reyonlardan sonra 60 saniyelik eğlenceli mini oyun\n• Picky geldi: sepetin yanındaki sevimli dostun kombolarda sevinir, zor anlarda heyecanlanır",
 "en": "• New: Weekly league! Compete in a group of 20, reach the top 5 and climb from Bronze to Diamond\n• Country ranking: see the players with your flag and collect your prize at the end of the week\n• Falling products break: a fun 60-second mini game after aisles 15, 25, 35...\n• Meet Picky: your cute buddy next to the basket cheers your combos and gets nervous in tight spots",
 "de": "• Neu: Wochenliga! Tritt in einer Gruppe von 20 an, schaffe die Top 5 und steige von Bronze bis Diamant auf\n• Länderrangliste: Sieh die Spieler mit deiner Flagge und hol dir am Wochenende deine Belohnung\n• Pause mit fallenden Produkten: ein lustiges 60-Sekunden-Minispiel nach den Gängen 15, 25, 35...\n• Das ist Picky: Dein süßer Freund neben dem Korb jubelt bei Kombos und fiebert in knappen Momenten mit",
 "es": "• Nuevo: ¡Liga semanal! Compite en un grupo de 20, entra en el top 5 y sube de Bronce a Diamante\n• Clasificación por país: mira a los jugadores con tu bandera y recoge tu premio al final de la semana\n• Pausa de productos que caen: un divertido minijuego de 60 segundos tras los pasillos 15, 25, 35...\n• Conoce a Picky: tu adorable amigo junto a la cesta celebra tus combos y se pone nervioso en los apuros",
 "fr": "• Nouveau : la ligue de la semaine ! Affronte un groupe de 20, entre dans le top 5 et monte du Bronze au Diamant\n• Classement par pays : vois les joueurs de ton drapeau et récupère ta récompense en fin de semaine\n• Pause produits qui tombent : un mini-jeu amusant de 60 secondes après les rayons 15, 25, 35...\n• Voici Picky : ton adorable compagnon près du panier applaudit tes combos et stresse dans les moments serrés",
 "pt": "• Novo: Liga semanal! Dispute em um grupo de 20, fique no top 5 e suba do Bronze ao Diamante\n• Ranking por país: veja os jogadores com a sua bandeira e pegue seu prêmio no fim da semana\n• Pausa de produtos caindo: um minijogo divertido de 60 segundos após os corredores 15, 25, 35...\n• Conheça o Picky: seu amiguinho ao lado da cesta comemora seus combos e fica nervoso nos apertos",
 "ru": "• Новинка: недельная лига! Соревнуйся в группе из 20 игроков, войди в топ-5 и поднимись от бронзы до алмаза\n• Рейтинг по странам: смотри игроков со своим флагом и забирай награду в конце недели\n• Перерыв с падающими товарами: весёлая 60-секундная мини-игра после рядов 15, 25, 35...\n• Знакомься, Пикки: милый друг рядом с корзиной радуется комбо и волнуется в напряжённые моменты",
 "it": "• Novità: lega settimanale! Sfida un gruppo di 20, entra nei primi 5 e sali da Bronzo a Diamante\n• Classifica per paese: guarda i giocatori con la tua bandiera e ritira il premio a fine settimana\n• Pausa prodotti che cadono: un divertente minigioco di 60 secondi dopo le corsie 15, 25, 35...\n• Ecco Picky: il tuo simpatico amico accanto al cestino festeggia le combo e si agita nei momenti difficili",
 "ja": "• 新機能：週間リーグ！20人のグループで競い、トップ5に入ってブロンズからダイヤまで昇格しよう\n• 国別ランキング：同じ国旗のプレイヤーをチェックして、週の終わりに報酬をゲット\n• 落ちてくる商品の休憩：通路15、25、35…のあとに60秒の楽しいミニゲーム\n• ピッキー登場：カゴの横のかわいい相棒がコンボで喜び、ピンチではドキドキします",
 "ko": "• 새 기능: 주간 리그! 20명 그룹에서 경쟁해 상위 5위에 들고 브론즈에서 다이아몬드까지 승급하세요\n• 국가별 순위: 같은 국기의 플레이어를 확인하고 주말에 보상을 받으세요\n• 떨어지는 상품 휴식: 통로 15, 25, 35… 뒤에 즐거운 60초 미니게임\n• 피키 등장: 장바구니 옆 귀여운 친구가 콤보에 기뻐하고 아슬아슬할 때 긴장해요",
 "zh-Hans": "• 新功能：每周联赛！在20人小组中竞争，进入前5名，从青铜一路升到钻石\n• 国家排名：查看与你同一国旗的玩家，周末领取奖励\n• 掉落商品休息时间：在第15、25、35…通道之后玩60秒的趣味小游戏\n• 认识Picky：购物篮旁的可爱伙伴会为你的连击欢呼，紧张时刻也会跟着着急",
 "zh-Hant": "• 新功能：每週聯賽！在20人小組中競爭，進入前5名，從青銅一路升到鑽石\n• 國家排名：查看與你同一國旗的玩家，週末領取獎勵\n• 掉落商品休息時間：在第15、25、35…通道之後玩60秒的趣味小遊戲\n• 認識Picky：購物籃旁的可愛夥伴會為你的連擊歡呼，緊張時刻也會跟著著急",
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
