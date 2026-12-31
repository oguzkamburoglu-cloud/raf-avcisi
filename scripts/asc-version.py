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
 "tr": "• Yeni market güçleri: 💳 Kart ürünü tarar, 🏷️ İndirim etiketi çevresini temizler, 🛍️ Alışveriş poşeti bir renk ailesini toplar\n• Güçleri birleştir, zincirleme patlamalar yap\n• Yeni engel: 🫧 Streç film ve Kampanya festivali dünyası\n• Yeni rozetler ve yenilenen joker ikonları\n• Hata düzeltmeleri ve iyileştirmeler",
 "en": "• New market powers: 💳 Card scans an item, 🏷️ Sale tag clears around it, 🛍️ Shopping bag grabs a whole color family\n• Combine powers for chain reactions\n• New obstacle: 🫧 Stretch wrap, plus the Campaign Festival world\n• New badges and refreshed booster icons\n• Bug fixes and improvements",
 "de": "• Neue Markt-Kräfte: 💳 Karte scannt einen Artikel, 🏷️ Rabattetikett räumt die Umgebung, 🛍️ Einkaufstüte holt eine ganze Farbfamilie\n• Kräfte kombinieren für Kettenreaktionen\n• Neues Hindernis: 🫧 Stretchfolie und die Welt „Aktionsfestival“\n• Neue Abzeichen und neue Booster-Symbole\n• Fehlerbehebungen und Verbesserungen",
 "es": "• Nuevos poderes del súper: 💳 la Tarjeta escanea un producto, 🏷️ la Etiqueta de oferta limpia alrededor, 🛍️ la Bolsa se lleva toda una familia de color\n• Combina poderes para reacciones en cadena\n• Nuevo obstáculo: 🫧 film estirable y el mundo Festival de ofertas\n• Nuevas insignias e iconos de potenciadores renovados\n• Correcciones y mejoras",
 "fr": "• Nouveaux pouvoirs du magasin : 💳 la Carte scanne un article, 🏷️ l'Étiquette promo dégage les alentours, 🛍️ le Sac prend toute une famille de couleur\n• Combinez les pouvoirs pour des réactions en chaîne\n• Nouvel obstacle : 🫧 film étirable, et le monde Festival des promos\n• Nouveaux badges et icônes de bonus revues\n• Corrections et améliorations",
 "pt": "• Novos poderes do mercado: 💳 o Cartão escaneia um item, 🏷️ a Etiqueta de desconto limpa ao redor, 🛍️ a Sacola leva uma família de cor inteira\n• Combine poderes para reações em cadeia\n• Novo obstáculo: 🫧 filme plástico e o mundo Festival de ofertas\n• Novas insígnias e ícones de reforços renovados\n• Correções e melhorias",
 "ru": "• Новые силы магазина: 💳 Карта сканирует товар, 🏷️ Ценник со скидкой расчищает всё вокруг, 🛍️ Пакет забирает целое семейство цвета\n• Объединяйте силы для цепных реакций\n• Новое препятствие: 🫧 стрейч-плёнка и мир «Фестиваль скидок»\n• Новые значки и обновлённые иконки бустеров\n• Исправления и улучшения",
 "it": "• Nuovi poteri del market: 💳 la Carta scansiona un prodotto, 🏷️ l'Etichetta sconto libera i dintorni, 🛍️ la Borsa prende un'intera famiglia di colore\n• Combina i poteri per reazioni a catena\n• Nuovo ostacolo: 🫧 pellicola estensibile e il mondo Festival degli sconti\n• Nuovi badge e icone dei potenziamenti rinnovate\n• Correzioni e miglioramenti",
 "ja": "• 新しいお店パワー：💳 カードで商品をスキャン、🏷️ 値引きシールで周りを一掃、🛍️ 買い物袋で同じ色の仲間をまとめてゲット\n• パワーを組み合わせて連鎖\n• 新しいおじゃま：🫧 ストレッチフィルムと「キャンペーン祭り」ワールド\n• 新しいバッジとブースターアイコン\n• 不具合の修正と改善",
 "ko": "• 새로운 마트 파워: 💳 카드가 상품을 스캔, 🏷️ 할인 스티커가 주변을 정리, 🛍️ 쇼핑백이 같은 색 계열을 한꺼번에\n• 파워를 합쳐 연쇄 반응\n• 새 장애물: 🫧 랩 포장과 ‘캠페인 축제’ 월드\n• 새 배지와 새로워진 부스터 아이콘\n• 버그 수정 및 개선",
 "zh-Hans": "• 全新超市能力：💳 银行卡扫描商品，🏷️ 折扣贴清理周围，🛍️ 购物袋收走整个颜色家族\n• 组合能力，引发连锁反应\n• 新障碍：🫧 保鲜膜，以及“促销节”世界\n• 新徽章和焕新的道具图标\n• 问题修复和改进",
 "zh-Hant": "• 全新超市能力：💳 信用卡掃描商品，🏷️ 折扣貼清理周圍，🛍️ 購物袋收走整個顏色家族\n• 組合能力，引發連鎖反應\n• 新障礙：🫧 保鮮膜，以及「促銷節」世界\n• 新徽章和煥新的道具圖示\n• 問題修復和改進"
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
