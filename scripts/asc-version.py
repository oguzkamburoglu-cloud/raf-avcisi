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
 "tr": "• Yaşayan market: marketin tek sahnede canlandı, müşteriler gezip alışveriş yapıyor\n• Hasılat: sen yokken de kasan dolar, gel ve topla\n• Siparişler: müşterilerin isteklerini teslim et, para ve yıldız kazan\n• Tezgâhlarını yükselt, market puanı topla, sandıkları aç\n• Yılbaşı ikonu ve birçok iyileştirme",
 "en": "• Living market: your store comes alive in one scene, with shoppers walking around and buying\n• Earnings: your till fills up even while you are away, come back and collect\n• Orders: deliver what customers ask for and earn coins and stars\n• Upgrade your stalls, collect market points and open chests\n• New Year icon and many improvements",
 "de": "• Lebendiger Markt: Dein Laden erwacht in einer Szene zum Leben, Kunden laufen herum und kaufen ein\n• Einnahmen: Deine Kasse füllt sich auch, wenn du weg bist, komm zurück und kassiere\n• Bestellungen: Liefere, was die Kunden wünschen, und verdiene Münzen und Sterne\n• Verbessere deine Stände, sammle Marktpunkte und öffne Truhen\n• Neujahrs-Icon und viele Verbesserungen",
 "es": "• Mercado vivo: tu tienda cobra vida en una sola escena, con clientes que pasean y compran\n• Ganancias: tu caja se llena incluso cuando no estás, vuelve y recógelas\n• Pedidos: entrega lo que piden los clientes y gana monedas y estrellas\n• Mejora tus puestos, reúne puntos de mercado y abre cofres\n• Icono de Año Nuevo y muchas mejoras",
 "fr": "• Marché vivant : ton magasin s'anime en une seule scène, avec des clients qui se promènent et achètent\n• Recettes : ta caisse se remplit même quand tu es absent, reviens et encaisse\n• Commandes : livre ce que demandent les clients et gagne des pièces et des étoiles\n• Améliore tes étals, collecte des points de marché et ouvre des coffres\n• Icône du Nouvel An et de nombreuses améliorations",
 "pt": "• Mercado vivo: sua loja ganha vida em uma só cena, com clientes passeando e comprando\n• Faturamento: seu caixa enche mesmo quando você não está, volte e recolha\n• Pedidos: entregue o que os clientes pedem e ganhe moedas e estrelas\n• Melhore suas bancas, junte pontos de mercado e abra baús\n• Ícone de Ano Novo e muitas melhorias",
 "ru": "• Живой магазин: твой магазин оживает в одной сцене, покупатели ходят и делают покупки\n• Выручка: касса пополняется, даже когда тебя нет, возвращайся и забирай\n• Заказы: выполняй просьбы покупателей и получай монеты и звёзды\n• Улучшай прилавки, копи очки магазина и открывай сундуки\n• Новогодняя иконка и множество улучшений",
 "it": "• Mercato vivo: il tuo negozio prende vita in un'unica scena, con clienti che passeggiano e comprano\n• Incassi: la cassa si riempie anche quando non ci sei, torna e raccogli\n• Ordini: consegna ciò che chiedono i clienti e guadagna monete e stelle\n• Migliora i tuoi banchi, raccogli punti mercato e apri forzieri\n• Icona di Capodanno e tanti miglioramenti",
 "ja": "• 生きたマーケット：お店がひとつのシーンでにぎわい、お客さんが歩き回って買い物します\n• 売上：留守中もレジにお金がたまるので、戻って回収しよう\n• 注文：お客さんの注文を届けてコインとスターをゲット\n• 売り場をアップグレードし、マーケットポイントを集めて宝箱を開けよう\n• お正月アイコンと多くの改善",
 "ko": "• 살아 있는 마켓: 가게가 한 장면에서 살아나고 손님들이 돌아다니며 쇼핑해요\n• 수익: 자리를 비운 동안에도 계산대가 채워져요, 돌아와서 받으세요\n• 주문: 손님이 원하는 것을 배달하고 코인과 별을 받으세요\n• 진열대를 업그레이드하고 마켓 포인트를 모아 상자를 여세요\n• 새해 아이콘과 다양한 개선",
 "zh-Hans": "• 鲜活市场：你的商店在一个场景中热闹起来，顾客四处走动购物\n• 营业收入：即使你不在，收银台也会进账，回来领取吧\n• 订单：送出顾客想要的商品，赚取金币和星星\n• 升级摊位，收集市场积分，打开宝箱\n• 新年图标及多项改进",
 "zh-Hant": "• 鮮活市場：你的商店在一個場景中熱鬧起來，顧客四處走動購物\n• 營業收入：即使你不在，收銀台也會進帳，回來領取吧\n• 訂單：送出顧客想要的商品，賺取金幣和星星\n• 升級攤位，收集市場積分，打開寶箱\n• 新年圖示及多項改進",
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
