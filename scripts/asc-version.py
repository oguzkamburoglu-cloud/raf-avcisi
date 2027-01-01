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
 "tr": "• Reyonlar artık türüne göre: manav, kasap, kahvaltılık, temizlik ve daha fazlası, arada bir karışık reyon\n• Marketini kur bölümü gerçek bir süpermarket gibi, yürüyen müşterilerle\n• Daha dengeli güçler ve jokerler: reyonlar daha uzun ve keyifli\n• Geri al, Büyüteç ve Maket bıçağı kalktı; eldekiler başka jokerlere dönüştü\n• Reklam izleyerek sepete yer aç (6 yuvaya kadar), ödüllü reklamlar düzeltildi\n• Seri kalkanı: serini kaybetme\n• Hata düzeltmeleri ve iyileştirmeler",
 "en": "• Aisles now follow a category: produce, butcher, breakfast, cleaning and more, with a mixed aisle now and then\n• Build your market looks like a real supermarket, with walking shoppers\n• Better balanced powers and boosters: aisles last longer and feel better\n• Undo, Magnifier and Box cutter are retired; the ones you had became other boosters\n• Watch an ad to add basket slots (up to 6); rewarded ads fixed\n• Streak shield: keep your winning streak\n• Bug fixes and improvements",
 "de": "• Gänge sind jetzt nach Kategorie sortiert: Obst und Gemüse, Metzgerei, Frühstück, Putzmittel und mehr, ab und zu ein gemischter Gang\n• Baue deinen Markt sieht aus wie ein echter Supermarkt, mit Kunden, die herumlaufen\n• Besser abgestimmte Kräfte und Booster: Gänge dauern länger und machen mehr Spaß\n• Rückgängig, Lupe und Cutter entfallen; deine vorhandenen wurden in andere Booster umgewandelt\n• Sieh dir Werbung an, um Korbplätze freizuschalten (bis zu 6); Belohnungswerbung repariert\n• Serienschutz: behalte deine Siegesserie\n• Fehlerbehebungen und Verbesserungen",
 "es": "• Ahora los pasillos van por categoría: frutas y verduras, carnicería, desayuno, limpieza y más, con algún pasillo mixto\n• Construye tu súper parece un supermercado real, con clientes que caminan\n• Poderes y potenciadores mejor equilibrados: los pasillos duran más y se disfrutan más\n• Deshacer, Lupa y Cúter se retiran; los que tenías se convirtieron en otros potenciadores\n• Mira un anuncio para añadir huecos a la cesta (hasta 6); anuncios con recompensa corregidos\n• Escudo de racha: no pierdas tu racha\n• Correcciones y mejoras",
 "fr": "• Les rayons suivent désormais une catégorie : fruits et légumes, boucherie, petit-déjeuner, entretien et plus, avec parfois un rayon mélangé\n• Construis ton magasin ressemble à un vrai supermarché, avec des clients qui se promènent\n• Pouvoirs et bonus mieux équilibrés : les rayons durent plus longtemps et sont plus agréables\n• Annuler, Loupe et Cutter disparaissent ; ceux que tu avais sont devenus d'autres bonus\n• Regarde une pub pour ajouter des places au panier (jusqu'à 6) ; pubs récompensées corrigées\n• Bouclier de série : garde ta série de victoires\n• Corrections et améliorations",
 "pt": "• Agora os corredores seguem uma categoria: hortifrúti, açougue, café da manhã, limpeza e mais, com um corredor misto de vez em quando\n• Monte seu mercado parece um supermercado de verdade, com clientes andando\n• Poderes e reforços mais equilibrados: os corredores duram mais e são mais divertidos\n• Desfazer, Lupa e Estilete foram retirados; os que você tinha viraram outros reforços\n• Assista a um anúncio para abrir espaços na cesta (até 6); anúncios premiados corrigidos\n• Escudo de sequência: não perca sua sequência\n• Correções e melhorias",
 "ru": "• Ряды теперь по категориям: овощи и фрукты, мясной отдел, завтрак, бытовая химия и другие, иногда смешанный ряд\n• «Построй свой магазин» выглядит как настоящий супермаркет с гуляющими покупателями\n• Силы и бустеры лучше сбалансированы: ряды длятся дольше и интереснее\n• Отмена, Лупа и Нож убраны; имевшиеся превратились в другие бустеры\n• Посмотрите рекламу, чтобы добавить места в корзину (до 6); исправлена реклама с наградой\n• Щит серии: не теряйте серию побед\n• Исправления и улучшения",
 "it": "• Ora le corsie seguono una categoria: frutta e verdura, macelleria, colazione, pulizia e altro, con qualche corsia mista\n• Costruisci il tuo market sembra un vero supermercato, con clienti che passeggiano\n• Poteri e potenziamenti più equilibrati: le corsie durano di più e sono più divertenti\n• Annulla, Lente e Taglierino sono stati ritirati; quelli che avevi sono diventati altri potenziamenti\n• Guarda una pubblicità per aggiungere posti al cestino (fino a 6); pubblicità con premio corrette\n• Scudo della serie: non perdere la tua serie\n• Correzioni e miglioramenti",
 "ja": "• 売り場がジャンル別に：青果、精肉、朝食、掃除用品など。ときどきミックス売り場も\n• お店づくりが本物のスーパーのように。歩き回るお客さんも\n• パワーとブースターのバランスを調整：売り場をもっと長く楽しめます\n• 元に戻す・虫めがね・カッターは終了。持っていた分は他のブースターに交換されました\n• 広告を見てカゴの枠を追加（最大6）。リワード広告を修正\n• 連勝シールド：連勝を守れます\n• 不具合の修正と改善",
 "ko": "• 이제 코너가 종류별로: 청과, 정육, 아침 식사, 청소용품 등, 가끔 섞인 코너도\n• 마트 꾸미기가 진짜 슈퍼마켓처럼, 걸어 다니는 손님과 함께\n• 파워와 부스터 균형 조정: 코너를 더 오래, 더 재미있게\n• 되돌리기, 돋보기, 커터칼은 종료되고 가지고 있던 것은 다른 부스터로 바뀌었어요\n• 광고를 보고 장바구니 칸 추가(최대 6칸), 보상형 광고 수정\n• 연승 방패: 연승을 지켜요\n• 버그 수정 및 개선",
 "zh-Hans": "• 货道现在按类别排列：果蔬、肉类、早餐、清洁用品等，偶尔出现混合货道\n• 打造你的超市看起来像真正的超市，还有来回走动的顾客\n• 能力和道具更平衡：货道更耐玩\n• 撤销、放大镜和美工刀已下线，已有的换成了其他道具\n• 看广告增加购物篮格子（最多6格），修复奖励广告\n• 连胜护盾：保住你的连胜\n• 问题修复和改进",
 "zh-Hant": "• 貨道現在按類別排列：蔬果、肉品、早餐、清潔用品等，偶爾出現混合貨道\n• 打造你的超市看起來像真正的超市，還有來回走動的顧客\n• 能力和道具更平衡：貨道更耐玩\n• 復原、放大鏡和美工刀已下線，已有的換成了其他道具\n• 看廣告增加購物籃格子（最多6格），修復獎勵廣告\n• 連勝護盾：保住你的連勝\n• 問題修復和改進"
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
