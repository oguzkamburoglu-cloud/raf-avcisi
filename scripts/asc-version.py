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
 "tr": "• Yemek tarifi modu: malzemeleri topla, doğra, karıştır, pişir!\n• Ahşap dolaplar, sürükle-bırak, renk ve dev reyonlar\n• Sepet serisi: üst üste kazan, sonraki reyona jokerle başla\n• Reyon yarışı: 48 saatte bir 4 müşteriye karşı yarış, ilk 3 ödül alır\n• Her reyon artık aynı tahtayla gelir, kazanınca sıradaki market parçasına ilerle\n• Kumbara ve yeni ana ekran",
 "en": "• Recipe mode: gather, chop, stir and cook!\n• Wooden cabinets, drag and drop, colour and giant aisles\n• Basket streak: win in a row and start the next aisle with boosters\n• Aisle race: race 4 shoppers every 48 hours, the top 3 win prizes\n• Every aisle now has a fixed board; each win moves you toward your next market piece\n• Piggy bank and a new home screen",
 "de": "• Rezeptmodus: sammeln, schneiden, rühren und kochen!\n• Holzschränke, Ziehen und Ablegen, Farb- und Riesengänge\n• Korb-Serie: gewinne in Folge und starte den nächsten Gang mit Jokern\n• Gangrennen: alle 48 Stunden gegen 4 Kunden, die ersten 3 gewinnen Preise\n• Jeder Gang hat jetzt ein festes Spielfeld; jeder Sieg bringt dich deinem nächsten Marktteil näher\n• Sparschwein und neuer Startbildschirm",
 "es": "• Modo recetas: reúne, corta, mezcla y cocina\n• Armarios de madera, arrastrar y soltar, pasillos de colores y gigantes\n• Racha de cesta: gana seguido y empieza el siguiente pasillo con comodines\n• Carrera de pasillos: compite con 4 compradores cada 48 horas, los 3 primeros ganan premios\n• Cada pasillo tiene ahora un tablero fijo; cada victoria te acerca a la siguiente pieza de tu tienda\n• Hucha y nueva pantalla de inicio",
 "fr": "• Mode recettes : rassemble, coupe, mélange et cuisine !\n• Armoires en bois, glisser-déposer, rayons de couleur et géants\n• Série de paniers : gagne d'affilée et commence le rayon suivant avec des bonus\n• Course des rayons : affronte 4 clients toutes les 48 heures, les 3 premiers gagnent des prix\n• Chaque rayon a désormais un plateau fixe ; chaque victoire te rapproche de la prochaine pièce de ton magasin\n• Tirelire et nouvel écran d'accueil",
 "pt": "• Modo receitas: junte, corte, misture e cozinhe!\n• Armários de madeira, arrastar e soltar, corredores coloridos e gigantes\n• Sequência de cestas: vença seguidas e comece o próximo corredor com bônus\n• Corrida dos corredores: dispute com 4 clientes a cada 48 horas, os 3 primeiros ganham prêmios\n• Cada corredor agora tem um tabuleiro fixo; cada vitória aproxima a próxima peça do seu mercado\n• Cofrinho e nova tela inicial",
 "ru": "• Режим рецептов: собирай, режь, мешай и готовь!\n• Деревянные шкафы, перетаскивание, цветные и гигантские ряды\n• Серия корзин: побеждай подряд и начинай следующий ряд с бонусами\n• Гонка рядов: каждые 48 часов соревнуйся с 4 покупателями, первые 3 получают призы\n• У каждого ряда теперь постоянное поле; каждая победа приближает следующую часть твоего магазина\n• Копилка и новый главный экран",
 "it": "• Modalità ricette: raccogli, taglia, mescola e cucina!\n• Armadi di legno, trascina e rilascia, corsie colorate e giganti\n• Serie di cestini: vinci di fila e inizia la corsia successiva con i bonus\n• Gara delle corsie: sfida 4 clienti ogni 48 ore, i primi 3 vincono premi\n• Ogni corsia ora ha un tabellone fisso; ogni vittoria ti avvicina al prossimo pezzo del tuo negozio\n• Salvadanaio e nuova schermata iniziale",
 "ja": "• レシピモード：集めて、切って、混ぜて、料理しよう！\n• 木の棚、ドラッグ＆ドロップ、カラー通路と巨大通路\n• バスケット連勝：連勝すると次の通路をアイテム付きでスタート\n• 通路レース：48時間ごとに4人の買い物客と競争、上位3人に賞品\n• 各通路の盤面が固定に。勝つたびに次のお店パーツへ前進\n• 貯金箱と新しいホーム画面",
 "ko": "• 레시피 모드: 모으고, 썰고, 섞고, 요리하세요!\n• 나무 선반, 드래그 앤 드롭, 컬러 통로와 대형 통로\n• 장바구니 연승: 연속으로 이기면 다음 통로를 아이템과 함께 시작\n• 통로 레이스: 48시간마다 4명의 손님과 경쟁, 상위 3명에게 상품\n• 이제 각 통로의 판이 고정되며, 이길 때마다 다음 가게 부품에 가까워져요\n• 돼지 저금통과 새 홈 화면",
 "zh-Hans": "• 食谱模式：收集、切菜、搅拌、烹饪！\n• 木制货柜、拖放操作、彩色与巨型货架通道\n• 购物篮连胜：连续获胜，下一关自带道具开局\n• 货架赛跑：每48小时与4位顾客比赛，前3名获奖\n• 每个通道现在都是固定棋盘；每次获胜都离下一个店铺部件更近\n• 存钱罐和全新主界面",
 "zh-Hant": "• 食譜模式：收集、切菜、攪拌、烹飪！\n• 木製貨櫃、拖放操作、彩色與巨型貨架走道\n• 購物籃連勝：連續獲勝，下一關自帶道具開局\n• 貨架賽跑：每48小時與4位顧客比賽，前3名獲獎\n• 每個走道現在都是固定盤面；每次獲勝都離下一個店鋪部件更近\n• 存錢筒和全新主畫面",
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
