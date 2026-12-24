#!/usr/bin/env python3
"""App Store marketing tools for Raf Avcısı (App Store Connect API).

  asc-marketing.py <key.p8> durum     prints events, custom pages, experiments, promoted purchases,
                                      offer codes and featuring nominations
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asc_lib as A

A.init(sys.argv[1]); cmd = sys.argv[2] if len(sys.argv) > 2 else "durum"
if "-" in cmd:  # workflow input pazarlama-kod-para → cmd "kod", flag --para
    cmd, *_fl = cmd.split("-"); sys.argv += ["--" + f for f in _fl]
APP = A.app_id()

def durum():
    for v in A.get_all(f"/v1/apps/{APP}/appStoreVersions?filter[platform]=IOS&limit=5")[:5]:
        print("sürüm", v["attributes"]["versionString"], v["attributes"]["appStoreState"], v["id"])
    for e in A.get_all(f"/v1/apps/{APP}/appEvents"):
        print("etkinlik", json.dumps(e["attributes"], ensure_ascii=False), e["id"])
        for l in A.get_all(f"/v1/appEvents/{e['id']}/localizations"):
            print("  dil", json.dumps(l["attributes"], ensure_ascii=False))
    for p in A.get_all(f"/v1/apps/{APP}/appCustomProductPages"):
        print("özel sayfa", p["attributes"]["name"], p["attributes"].get("visible"), p["attributes"].get("url"), p["id"])
    for x in A.get_all(f"/v1/apps/{APP}/appStoreVersionExperimentsV2"):
        print("deney", x["attributes"].get("name"), x["attributes"].get("state"), x["id"])
    for p in A.get_all(f"/v1/apps/{APP}/promotedPurchases"):
        r = A.api("GET", f"/v1/promotedPurchases/{p['id']}?include=inAppPurchaseV2")
        print("tanıtılan", p["attributes"], [i["attributes"].get("productId") for i in r.get("included", [])], p["id"])
    for i in A.get_all(f"/v1/apps/{APP}/inAppPurchasesV2?limit=50"):
        print("satın alma", i["attributes"]["productId"], i["attributes"]["state"], i["id"])
        try:
            for o in A.get_all(f"/v2/inAppPurchases/{i['id']}/offerCodes"):
                print("  teklif kodu", o["attributes"], o["id"])
                for c in A.get_all(f"/v1/inAppPurchaseOfferCodes/{o['id']}/oneTimeUseCodes"): print("    tek kullanımlık", c["attributes"])
                for c in A.get_all(f"/v1/inAppPurchaseOfferCodes/{o['id']}/customCodes"): print("    özel kod", c["attributes"])
        except SystemExit as e: print("  teklif kodu okunamadı", str(e)[:200])
    try:
        for n in A.get_all(f"/v1/nominations?filter[state]=SUBMITTED&limit=50"):
            print("öne çıkarma", n["attributes"].get("name"), n["attributes"].get("state"), n["id"])
    except SystemExit as e: print("öne çıkarma okunamadı", str(e)[:900])
    for i in A.get_all(f"/v1/apps/{APP}/inAppPurchasesV2?limit=50"):
        try:
            im = A.api("GET", f"/v2/inAppPurchases/{i['id']}/images")
            print("satın alma görseli", i["attributes"]["productId"], [x["attributes"].get("state") for x in im.get("data", [])])
        except SystemExit as e: print("görsel okunamadı", str(e)[:200])
    for s in A.get_all(f"/v1/reviewSubmissions?filter[app]={APP}&limit=10")[:8]:
        print("inceleme", s["attributes"].get("state"), s["attributes"].get("submittedDate"), s["id"])
    # territories (for events)
    

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOC7 = {"tr": "tr", "en-US": "en", "de-DE": "de", "es-ES": "es", "fr-FR": "fr", "pt-BR": "pt", "ru": "ru"}

# ---------- in-app events ----------
VR_TXT = {  # name ≤30, short ≤50, long ≤120
 "tr": ("Zafer Yolu Hafta Sonu", "Reyon kazan, 10 basamağı çık, sandıkları aç",
        "Hafta sonu her kazandığın reyon bir basamak. 3 can, her bayrakta şanslı sandık, zirvede kupa. Reyon 6'dan sonra."),
 "en-US": ("Victory Road Weekend", "Win aisles, climb 10 steps, open lucky chests",
        "All weekend, every aisle you win is one step. 3 lives, a lucky chest at each flag, a trophy at the top. From aisle 6."),
 "de-DE": ("Siegesweg-Wochenende", "Gänge gewinnen, 10 Stufen, Glückstruhen öffnen",
        "Am Wochenende ist jeder gewonnene Gang eine Stufe. 3 Leben, Glückstruhe an jeder Flagge, oben ein Pokal. Ab Gang 6."),
 "es-ES": ("Camino de la victoria", "Gana pasillos, sube 10 escalones, abre cofres",
        "El fin de semana, cada pasillo ganado es un escalón. 3 vidas, un cofre en cada bandera y un trofeo. Desde el pasillo 6."),
 "fr-FR": ("Route de la victoire", "Gagne des rayons et grimpe les 10 marches",
        "Ce week-end, chaque rayon gagné est une marche. 3 vies, un coffre à chaque drapeau, un trophée au bout. Dès le rayon 6."),
 "pt-BR": ("Caminho da vitória", "Vença corredores, suba 10 degraus, abra baús",
        "No fim de semana, cada corredor vencido é um degrau. 3 vidas, baú da sorte em cada bandeira e troféu. Do corredor 6."),
 "ru": ("Путь к победе", "Выигрывай отделы, пройди 10 ступеней",
        "Все выходные каждый выигранный отдел — ступень. 3 жизни, счастливый сундук на флажках, кубок в конце. С отдела 6."),
}
LG_TXT = {
 "tr": ("Haftalık Lig", "Her hafta 20 oyuncu, ilk 5 üst lige çıkar",
        "Reyon ve günün listesiyle puan topla. Bronzdan Elmas lige yüksel, haftanın ilk 3'ü para ve joker kazanır."),
 "en-US": ("Weekly League", "20 players a week, the top 5 move up",
        "Score points in aisles and the daily list. Climb from Bronze to Diamond; the week's top 3 win coins and power-ups."),
 "de-DE": ("Wochenliga", "Jede Woche 20 Spieler, die besten 5 steigen auf",
        "Sammle Punkte in Gängen und der Tagesliste. Steig von Bronze bis Diamant auf; die Top 3 gewinnen Münzen und Joker."),
 "es-ES": ("Liga semanal", "20 jugadores por semana, los 5 mejores suben",
        "Suma puntos en pasillos y la lista del día. Sube de Bronce a Diamante; los 3 mejores ganan monedas y comodines."),
 "fr-FR": ("Ligue de la semaine", "20 joueurs par semaine, les 5 premiers montent",
        "Marque des points dans les rayons et la liste du jour. Monte du Bronze au Diamant ; le top 3 gagne pièces et bonus."),
 "pt-BR": ("Liga semanal", "20 jogadores por semana, os 5 primeiros sobem",
        "Some pontos nos corredores e na lista do dia. Suba do Bronze ao Diamante; os 3 melhores ganham moedas e bônus."),
 "ru": ("Недельная лига", "20 игроков в неделю, лучшие 5 поднимаются",
        "Набирай очки в отделах и списке дня. Поднимайся от Бронзы до Алмаза; тройка лидеров получает монеты и бонусы."),
}
EVENTS = [  # (reference name, badge, text, image key, deep link, purpose, schedule)
 ("Zafer Yolu 25-27 Ara 2026", "CHALLENGE", VR_TXT, "vr", "rafavcisi://open?etkinlik=zafer", "KEEP_ACTIVE_USERS_INFORMED",
  ("2026-12-23T09:00:00Z", "2026-12-25T06:00:00Z", "2026-12-27T20:59:00Z")),
 ("Zafer Yolu 1-3 Oca 2027", "CHALLENGE", VR_TXT, "vr", "rafavcisi://open?etkinlik=zafer", "KEEP_ACTIVE_USERS_INFORMED",
  ("2026-12-28T09:00:00Z", "2027-01-01T06:00:00Z", "2027-01-03T20:59:00Z")),
 ("Zafer Yolu 8-10 Oca 2027", "CHALLENGE", VR_TXT, "vr", "rafavcisi://open?etkinlik=zafer", "BRING_BACK_LAPSED_USERS",
  ("2027-01-04T09:00:00Z", "2027-01-08T06:00:00Z", "2027-01-10T20:59:00Z")),
 ("Zafer Yolu 15-17 Oca 2027", "CHALLENGE", VR_TXT, "vr", "rafavcisi://open?etkinlik=zafer", "BRING_BACK_LAPSED_USERS",
  ("2027-01-11T09:00:00Z", "2027-01-15T06:00:00Z", "2027-01-17T20:59:00Z")),
 ("Haftalik Lig Ocak 2027", "COMPETITION", LG_TXT, "lg", "rafavcisi://open?etkinlik=lig", "APPROPRIATE_FOR_ALL_USERS",
  ("2026-12-24T09:00:00Z", "2026-12-28T06:00:00Z", "2027-01-24T20:59:00Z")),
]
for _, _, txt, *_r in EVENTS:
    for loc, (n, sd, ld) in txt.items():
        assert len(n) <= 30 and len(sd) <= 50 and len(ld) <= 120, (loc, n, len(n), len(sd), len(ld))

def submit_items(items, label):
    """items: list of (relationship name, resource type, id). One review submission for them."""
    subs = A.get_all(f"/v1/reviewSubmissions?filter[app]={APP}&filter[state]=READY_FOR_REVIEW&filter[platform]=IOS")
    sub = subs[0] if subs else A.create("reviewSubmissions", {"platform": "IOS"}, {"app": A.rel("apps", APP)})
    for relname, kind, id_ in items:
        try:
            A.api("POST", "/v1/reviewSubmissionItems", {"data": {"type": "reviewSubmissionItems",
                  "relationships": {"reviewSubmission": A.rel("reviewSubmissions", sub["id"]), relname: A.rel(kind, id_)}}}, soft=True)
            print("  incelemeye eklendi", kind, id_)
        except A.ApiError as e:
            print("  eklenemedi", kind, id_, e.code, e.msg[:400])
    try:
        A.api("PATCH", f"/v1/reviewSubmissions/{sub['id']}", {"data": {"type": "reviewSubmissions", "id": sub["id"], "attributes": {"submitted": True}}}, soft=True)
        print(label, "incelemeye gönderildi", sub["id"])
    except A.ApiError as e:
        print("::warning::", label, "gönderilemedi", e.code, e.msg[:600])

def etkinlik():
    have = {e["attributes"]["referenceName"]: e for e in A.get_all(f"/v1/apps/{APP}/appEvents")}
    terr = None
    for e in have.values():
        ts = e["attributes"].get("territorySchedules") or []
        if ts: terr = ts[0]["territories"]; break
    if not terr: raise SystemExit("::error::bölge listesi alınamadı")
    to_submit = []
    for ref, badge, txt, img, link, purpose, (pub, start, end) in EVENTS:
        if ref in have:
            ev = have[ref]; print("etkinlik var", ref, ev["attributes"].get("eventState"))
            if ev["attributes"].get("eventState") not in ("DRAFT", "REJECTED"): continue
        else:
            ev = A.create("appEvents", {"referenceName": ref, "badge": badge, "deepLink": link, "purchaseRequirement": "NO_COST_ASSOCIATED",
                "primaryLocale": "tr", "priority": "HIGH", "purpose": purpose,
                "territorySchedules": [{"territories": terr, "publishStart": pub, "eventStart": start, "eventEnd": end}]},
                {"app": A.rel("apps", APP)})
            print("etkinlik oluşturuldu", ref, ev["id"])
        locs = {l["attributes"]["locale"]: l for l in A.get_all(f"/v1/appEvents/{ev['id']}/localizations")}
        for loc, (n, sd, ld) in txt.items():
            l = locs.get(loc)
            if l:
                A.api("PATCH", f"/v1/appEventLocalizations/{l['id']}", {"data": {"type": "appEventLocalizations", "id": l["id"],
                      "attributes": {"name": n, "shortDescription": sd, "longDescription": ld}}})
            else:
                l = A.create("appEventLocalizations", {"locale": loc, "name": n, "shortDescription": sd, "longDescription": ld},
                             {"appEvent": A.rel("appEvents", ev["id"])})
            shots = []
            for sh in A.get_all(f"/v1/appEventLocalizations/{l['id']}/appEventScreenshots"):
                st = (sh["attributes"].get("assetDeliveryState") or {}).get("state")
                if st in ("AWAITING_UPLOAD", "FAILED"): A.api("DELETE", f"/v1/appEventScreenshots/{sh['id']}")
                else: shots.append(sh)
            got = {s["attributes"]["appEventAssetType"] for s in shots}
            for kind, asset in (("card", "EVENT_CARD"), ("detail", "EVENT_DETAILS_PAGE")):
                if asset in got: continue
                f = os.path.join(ROOT, "store", "etkinlik", LOC7[loc], f"{img}-{kind}.jpg"); data = open(f, "rb").read()
                A.upload("appEventScreenshots", {"fileName": os.path.basename(f), "fileSize": len(data), "appEventAssetType": asset},
                         {"appEventLocalization": A.rel("appEventLocalizations", l["id"])}, data, checksum=False)
            print("  dil", loc, "tamam")
        to_submit.append(("appEvent", "appEvents", ev["id"]))
    if to_submit and "--gonderme" not in sys.argv: submit_items(to_submit, "etkinlikler")

# ---------- custom product pages + product page optimization (screenshot order) ----------
SHOT = lambda lang, name: os.path.join(ROOT, "store", "screenshots", lang, "ios", name + ".png")
ORDER = {
 "cook":   ["3-cook", "1-play", "4-market", "2-belt", "5-map", "6-menu"],
 "market": ["4-market", "1-play", "3-cook", "2-belt", "5-map", "6-menu"],
 "puzzle": ["2-belt", "1-play", "5-map", "3-cook", "4-market", "6-menu"],
}
KW = {
 "cook": r"yemek|tarif|mutfak|cook|recipe|kitchen|koch|rezept|küche|cocin|receta|cuisin|recette|cozinh|receita|кух|рецепт|готов",
 "market": r"market|bakkal|süper|store|shop|grocer|супер|магаз|supermar|laden|tienda|loja|magasin|einkauf|compra|course|покуп",
 "puzzle": r"bulmaca|eşle|üçlü|puzzle|match|sort|rätsel|rompe|casse|quebra|головолом|ряд|сорт|triple|3",
}
PROMO = {
 "cook": {
  "tr": "Yemek tarifi modunda malzemeleri doğra, karıştır, ocakta pişir! Menemenden pizzaya 15 tarif ve market rafları seni bekliyor.",
  "en-US": "Chop, stir and cook in Recipe mode! From menemen to pizza, 15 recipes and a whole supermarket of shelves to sort.",
  "de-DE": "Schneiden, rühren, kochen im Rezeptmodus! Von Menemen bis Pizza: 15 Rezepte und ein ganzer Supermarkt voller Regale.",
  "es-ES": "¡Corta, mezcla y cocina en el modo Recetas! De menemen a pizza: 15 recetas y un súper lleno de estantes por ordenar.",
  "fr-FR": "Coupe, mélange et cuisine en mode Recettes ! Du menemen à la pizza : 15 recettes et tout un supermarché à ranger.",
  "pt-BR": "Corte, misture e cozinhe no modo Receitas! Do menemen à pizza: 15 receitas e um mercado inteiro de prateleiras.",
  "ru": "Режь, мешай и готовь в режиме рецептов! От менемена до пиццы: 15 рецептов и целый супермаркет полок.",
 },
 "market": {
  "tr": "Kendi marketini kur! Müşteriler gelsin, hasılat birikirken tezgâhlarını yükselt, siparişleri teslim et, rafları düzenle.",
  "en-US": "Build your own store! Customers walk in, earnings pile up while you upgrade stalls, deliver orders and sort the shelves.",
  "de-DE": "Bau deinen eigenen Laden! Kunden kommen, Einnahmen wachsen, du verbesserst Stände, lieferst Bestellungen, sortierst Regale.",
  "es-ES": "¡Monta tu propio súper! Llegan clientes, crecen las ganancias, mejoras puestos, entregas pedidos y ordenas estantes.",
  "fr-FR": "Monte ton propre magasin ! Les clients arrivent, la recette grimpe, tu améliores tes stands et ranges les rayons.",
  "pt-BR": "Monte seu próprio mercado! Clientes chegam, os ganhos crescem, você melhora as bancas, entrega pedidos e arruma prateleiras.",
  "ru": "Построй свой магазин! Приходят покупатели, растёт выручка, улучшай прилавки, выполняй заказы и расставляй полки.",
 },
 "puzzle": {
  "tr": "Aynı üç ürünü yan yana diz, rafı temizle! Kayan bant, donmuş raflar, zafer yolu ve haftalık lig: her reyon yeni bir bulmaca.",
  "en-US": "Line up three of a kind and clear the shelf! Conveyor belts, frozen shelves, victory road and a weekly league: every aisle is new.",
  "de-DE": "Drei Gleiche nebeneinander, Regal leer! Förderbänder, gefrorene Regale, Siegesweg und Wochenliga: jeder Gang ist neu.",
  "es-ES": "¡Junta tres iguales y vacía el estante! Cintas, estantes congelados, camino de la victoria y liga semanal: cada pasillo es nuevo.",
  "fr-FR": "Aligne trois produits identiques et vide le rayon ! Tapis roulants, rayons gelés, route de la victoire et ligue de la semaine.",
  "pt-BR": "Junte três iguais e limpe a prateleira! Esteiras, prateleiras congeladas, caminho da vitória e liga semanal: tudo novo.",
  "ru": "Собери три одинаковых и очисти полку! Ленты, замёрзшие полки, путь к победе и недельная лига: каждый отдел новый.",
 },
}
for v in PROMO.values():
    for loc, t in v.items(): assert len(t) <= 170, (loc, len(t))
PAGES = [("Yemek tarifi", "cook"), ("Marketini kur", "market"), ("Apple Ads bulmaca", "puzzle")]

def fill_shots(loc_rel, loc_id, lang, order):
    """loc_rel: appCustomProductPageLocalization | appStoreVersionExperimentTreatmentLocalization"""
    path = {"appCustomProductPageLocalization": "appCustomProductPageLocalizations",
            "appStoreVersionExperimentTreatmentLocalization": "appStoreVersionExperimentTreatmentLocalizations"}[loc_rel]
    sets = A.get_all(f"/v1/{path}/{loc_id}/appScreenshotSets")
    st = next((x for x in sets if x["attributes"]["screenshotDisplayType"] == "APP_IPHONE_67"), None) or \
        A.create("appScreenshotSets", {"screenshotDisplayType": "APP_IPHONE_67"}, {loc_rel: A.rel(path, loc_id)})
    for old in A.get_all(f"/v1/appScreenshotSets/{st['id']}/appScreenshots"): A.api("DELETE", f"/v1/appScreenshots/{old['id']}")
    for name in order:
        f = SHOT(lang, name); data = open(f, "rb").read()
        A.upload("appScreenshots", {"fileName": name + ".png", "fileSize": len(data)}, {"appScreenshotSet": A.rel("appScreenshotSets", st["id"])}, data)

def link_keywords(loc_id, loc, theme):
    import re
    try:
        kws = A.get_all(f"/v1/apps/{APP}/searchKeywords?filter[platform]=IOS&filter[locale]={loc}&limit=200")
        pick = [k for k in kws if re.search(KW[theme], k["id"], re.I)][:10]
        if pick:
            A.api("POST", f"/v1/appCustomProductPageLocalizations/{loc_id}/relationships/searchKeywords",
                  {"data": [{"type": "appKeywords", "id": k["id"]} for k in pick]}, soft=True)
        print("   anahtar kelimeler", loc, [k["id"] for k in pick])
    except (A.ApiError, SystemExit) as e:
        print("   anahtar kelime bağlanamadı", loc, str(e)[:300])

def sayfa():
    have = {p["attributes"]["name"]: p for p in A.get_all(f"/v1/apps/{APP}/appCustomProductPages")}
    items = []
    for name, theme in PAGES:
        pg = have.get(name)
        if not pg:
            pg = A.api("POST", "/v1/appCustomProductPages", {"data": {"type": "appCustomProductPages", "attributes": {"name": name},
                "relationships": {"app": A.rel("apps", APP), "appCustomProductPageVersions": {"data": [{"type": "appCustomProductPageVersions", "id": "${v1}"}]}}},
                "included": [{"type": "appCustomProductPageVersions", "id": "${v1}", "relationships": {
                    "appCustomProductPageLocalizations": {"data": [{"type": "appCustomProductPageLocalizations", "id": "${l1}"}]}}},
                    {"type": "appCustomProductPageLocalizations", "id": "${l1}", "attributes": {"locale": "tr", "promotionalText": PROMO[theme]["tr"]}}]})["data"]
            print("özel sayfa oluşturuldu", name, pg["id"])
        vers = A.get_all(f"/v1/appCustomProductPages/{pg['id']}/appCustomProductPageVersions")
        ver = next((v for v in vers if v["attributes"].get("state") in ("PREPARE_FOR_SUBMISSION", "REJECTED", "READY_FOR_REVIEW")), None)
        if not ver:
            print("özel sayfa", name, "düzenlenebilir sürüm yok:", [v["attributes"].get("state") for v in vers]); continue
        locs = {l["attributes"]["locale"]: l for l in A.get_all(f"/v1/appCustomProductPageVersions/{ver['id']}/appCustomProductPageLocalizations")}
        for loc, lang in LOC7.items():
            l = locs.get(loc) or A.create("appCustomProductPageLocalizations", {"locale": loc, "promotionalText": PROMO[theme][loc]},
                                          {"appCustomProductPageVersion": A.rel("appCustomProductPageVersions", ver["id"])})
            A.api("PATCH", f"/v1/appCustomProductPageLocalizations/{l['id']}", {"data": {"type": "appCustomProductPageLocalizations", "id": l["id"],
                  "attributes": {"promotionalText": PROMO[theme][loc]}}})
            fill_shots("appCustomProductPageLocalization", l["id"], lang, ORDER[theme])
            link_keywords(l["id"], loc, theme)
            print("  ", name, loc, "tamam")
        if ver["attributes"].get("state") != "READY_FOR_REVIEW": items.append(("appCustomProductPageVersion", "appCustomProductPageVersions", ver["id"]))
    if items and "--gonderme" not in sys.argv: submit_items(items, "özel sayfalar")
    for p in A.get_all(f"/v1/apps/{APP}/appCustomProductPages"): print("sayfa", p["attributes"]["name"], p["attributes"].get("url"))

def deney():
    name = "Ilk ekran testi Ara 2026"
    xs = [x for x in A.get_all(f"/v1/apps/{APP}/appStoreVersionExperimentsV2") if x["attributes"].get("name") == name]
    x = xs[0] if xs else A.api("POST", "/v2/appStoreVersionExperiments", {"data": {"type": "appStoreVersionExperiments",
            "attributes": {"name": name, "platform": "IOS", "trafficProportion": 60}, "relationships": {"app": A.rel("apps", APP)}}})["data"]
    st = x["attributes"].get("state"); print("deney", name, st, x["id"])
    if "--baslat" in sys.argv:
        A.api("PATCH", f"/v2/appStoreVersionExperiments/{x['id']}", {"data": {"type": "appStoreVersionExperiments", "id": x["id"], "attributes": {"started": True}}})
        print("deney başlatıldı"); return
    if st not in (None, "PREPARE_FOR_SUBMISSION", "REJECTED"): return
    trs = {t["attributes"]["name"]: t for t in A.get_all(f"/v2/appStoreVersionExperiments/{x['id']}/appStoreVersionExperimentTreatments")}
    for tname, theme in (("Yemek tarifi onde", "cook"), ("Market onde", "market")):
        t = trs.get(tname) or A.create("appStoreVersionExperimentTreatments", {"name": tname},
                                        {"appStoreVersionExperimentV2": A.rel("appStoreVersionExperiments", x["id"])})
        locs = {l["attributes"]["locale"]: l for l in A.get_all(f"/v1/appStoreVersionExperimentTreatments/{t['id']}/appStoreVersionExperimentTreatmentLocalizations")}
        for loc, lang in LOC7.items():
            l = locs.get(loc) or A.create("appStoreVersionExperimentTreatmentLocalizations", {"locale": loc},
                                          {"appStoreVersionExperimentTreatment": A.rel("appStoreVersionExperimentTreatments", t["id"])})
            fill_shots("appStoreVersionExperimentTreatmentLocalization", l["id"], lang, ORDER[theme])
        print("  seçenek", tname, "tamam")
    if "--gonderme" not in sys.argv: submit_items([("appStoreVersionExperimentV2", "appStoreVersionExperiments", x["id"])], "sayfa testi")

# ---------- promoted in-app purchases ----------
def tanitim():
    iaps = {i["attributes"]["productId"]: i for i in A.get_all(f"/v1/apps/{APP}/inAppPurchasesV2?limit=50")}
    have = {}
    for p in A.get_all(f"/v1/apps/{APP}/promotedPurchases"):
        r = A.api("GET", f"/v1/promotedPurchases/{p['id']}?include=inAppPurchaseV2")
        for i in r.get("included", []): have[i["attributes"]["productId"]] = p
    for pid in ("baslangic_paketi", "para_3500"):
        iap = iaps[pid]
        imgs = A.api("GET", f"/v2/inAppPurchases/{iap['id']}/images").get("data", [])
        if not imgs:
            f = os.path.join(ROOT, "store", "tanitim", pid + ".png"); data = open(f, "rb").read()
            A.upload("inAppPurchaseImages", {"fileName": pid + ".png", "fileSize": len(data)}, {"inAppPurchase": A.rel("inAppPurchases", iap["id"])}, data)
            print("tanıtım görseli yüklendi", pid)
        if pid not in have:
            p = A.create("promotedPurchases", {"visibleForAllUsers": True, "enabled": True},
                         {"app": A.rel("apps", APP), "inAppPurchaseV2": A.rel("inAppPurchases", iap["id"])})
            have[pid] = p; print("tanıtılan satın alma eklendi", pid, p["id"])
    order = [have[k]["id"] for k in ("premium", "baslangic_paketi", "para_3500") if k in have]
    try:
        A.api("PATCH", f"/v1/apps/{APP}/relationships/promotedPurchases", {"data": [{"type": "promotedPurchases", "id": i} for i in order]}, soft=True)
        print("sıra:", "premium, baslangic_paketi, para_3500")
    except A.ApiError as e: print("sıra ayarlanamadı", e.code, e.msg[:300])
    for p in A.get_all(f"/v1/apps/{APP}/promotedPurchases"): print("tanıtılan", p["attributes"])

# ---------- offer codes (promo codes for in-app purchases) ----------
def kod():
    iaps = {i["attributes"]["productId"]: i for i in A.get_all(f"/v1/apps/{APP}/inAppPurchasesV2?limit=50")}
    prem = iaps["premium"]
    for pid in ("premium", "para_1200"):
        for o in A.get_all(f"/v2/inAppPurchases/{iaps[pid]['id']}/offerCodes"):
            for c in A.get_all(f"/v1/inAppPurchaseOfferCodes/{o['id']}/oneTimeUseCodes"):
                try: csv = A.api("GET", f"/v1/inAppPurchaseOfferCodeOneTimeUseCodes/{c['id']}/values", raw=True, accept="text/csv", soft=True).decode()
                except A.ApiError as e: print("kodlar henüz hazır değil", pid, e.code); continue
                print(f"=====KODLAR {pid} {o['attributes']['name']} {c['attributes'].get('expirationDate')}=====")
                print(csv.strip()); print("=====SON=====")
    if "--para" not in sys.argv: return
    coin = iaps["para_1200"]
    name = "Hediye 1200 para"
    ex = [o for o in A.get_all(f"/v2/inAppPurchases/{coin['id']}/offerCodes") if o["attributes"]["name"] == name]
    if ex:
        if not A.get_all(f"/v1/inAppPurchaseOfferCodes/{ex[0]['id']}/oneTimeUseCodes"):
            c = A.create("inAppPurchaseOfferCodeOneTimeUseCodes", {"numberOfCodes": 500, "expirationDate": "2027-03-31"},
                         {"offerCode": A.rel("inAppPurchaseOfferCodes", ex[0]["id"])})
            print("500 tek kullanımlık para kodu istendi", c["id"])
        else: print("para kodu zaten var")
        return
    # free in every territory: mirror the Premium code's free price points (id = base64 {"s": iap, "t": territory, "p": "10000"})
    import base64
    def b64d(x): return json.loads(base64.urlsafe_b64decode(x + "=" * (-len(x) % 4)))
    def b64e(o): return base64.urlsafe_b64encode(json.dumps(o, separators=(",", ":")).encode()).decode().rstrip("=")
    po = A.get_all(f"/v2/inAppPurchases/{prem['id']}/offerCodes")[0]
    prices = A.get_all(f"/v1/inAppPurchaseOfferCodes/{po['id']}/prices?include=territory,pricePoint&limit=200")
    inc, refs = [], []
    for k, pr in enumerate(prices):
        t = pr["relationships"]["territory"]["data"]["id"]; pp = b64d(pr["relationships"]["pricePoint"]["data"]["id"])
        pp["s"] = coin["id"]; lid = "${p%d}" % k
        refs.append({"type": "inAppPurchaseOfferPrices", "id": lid})
        inc.append({"type": "inAppPurchaseOfferPrices", "id": lid, "relationships": {"territory": A.rel("territories", t),
                    "pricePoint": A.rel("inAppPurchasePricePoints", b64e(pp))}})
    print("ücretsiz fiyat", len(inc), "bölge, örnek", b64d(prices[0]["relationships"]["pricePoint"]["data"]["id"]))
    oc = A.api("POST", "/v1/inAppPurchaseOfferCodes", {"data": {"type": "inAppPurchaseOfferCodes",
        "attributes": {"name": name, "customerEligibilities": ["NON_SPENDER", "ACTIVE_SPENDER", "CHURNED_SPENDER"]},
        "relationships": {"inAppPurchase": A.rel("inAppPurchases", coin["id"]), "prices": {"data": refs}}}, "included": inc})["data"]
    print("para teklif kodu oluşturuldu", oc["id"])
    c = A.create("inAppPurchaseOfferCodeOneTimeUseCodes", {"numberOfCodes": 500, "expirationDate": "2027-03-31"},
                 {"offerCode": A.rel("inAppPurchaseOfferCodes", oc["id"])})
    print("500 tek kullanımlık para kodu istendi", c["id"], c["attributes"])

# ---------- featuring nomination ----------
NOM_NAME = "Raf Avcisi 2.5 - living market, weekly league, victory road"
NOM_DESC = ("Shelf Hunter (Raf Avcısı) is a cosy grocery sorting puzzle from a solo developer, the game companion of the PickyList "
 "shopping list app. Version 2.5 turns the game into a living supermarket: walking customers, earnings while you are away, "
 "orders to deliver and stall upgrades. Players also get a Weekly League (20 players, Bronze to Diamond), a Victory Road "
 "every weekend with lucky chests, a Recipe mode where you chop, stir and cook 15 dishes, and a Kitchen unpacking mode. "
 "No text-heavy screens: the whole game is played with icons, so it works for every age and in 12 languages. "
 "In-app events for the winter season, Victory Road weekends and the Weekly League run through January.")
NOM_NOTES = "Free to play, rewarded ads optional, Premium removes ad prompts. Solo indie developer from Türkiye. Game Center leaderboards."
def aday():
    try:
        have = [n for st in ("DRAFT", "SUBMITTED") for n in A.get_all(f"/v1/nominations?filter[state]={st}&limit=50")]
    except SystemExit as e: have = []; print("liste okunamadı", str(e)[:300])
    for n in have: print("öne çıkarma başvurusu", n["attributes"].get("name"), n["attributes"].get("state"))
    if any(n["attributes"].get("name") == NOM_NAME for n in have): return
    evs = [e for e in A.get_all(f"/v1/apps/{APP}/appEvents") if e["attributes"].get("eventState") not in ("ARCHIVED", "PAST")]
    rels = {"relatedApps": {"data": [{"type": "apps", "id": APP}]}}
    if evs: rels["inAppEvents"] = {"data": [{"type": "appEvents", "id": e["id"]} for e in evs]}
    try:
        n = A.api("POST", "/v1/nominations", {"data": {"type": "nominations", "attributes": {
            "name": NOM_NAME, "type": "APP_ENHANCEMENTS", "description": NOM_DESC, "notes": NOM_NOTES, "submitted": True,
            "publishStartDate": "2026-12-28T00:00:00Z", "deviceFamilies": ["IPHONE"],
            "locales": ["tr", "en-US", "de-DE", "es-ES", "fr-FR", "pt-BR", "ru"], "hasInAppEvents": bool(evs),
            "launchInSelectMarketsFirst": False, "preOrderEnabled": False}, "relationships": rels}}, soft=True)["data"]
        print("öne çıkarma başvurusu gönderildi", n["id"], n["attributes"].get("state"))
    except A.ApiError as e: print("::warning::başvuru gönderilemedi", e.code, e.msg[:900])

def birlestir():
    """Apple allows 2 submissions in flight per platform. Take the product pages out of their own
    submission (cancel it) and put them into the app version's submission, then send that."""
    import time
    allsubs = A.get_all(f"/v1/reviewSubmissions?filter[app]={APP}&filter[platform]=IOS&limit=50")
    for s_ in allsubs: print("paket", s_["id"], s_["attributes"].get("state"))
    vsub = None; pages = []
    for s_ in allsubs:
        st = s_["attributes"].get("state")
        if st not in ("READY_FOR_REVIEW", "WAITING_FOR_REVIEW", "UNRESOLVED_ISSUES"): continue
        its = A.api("GET", f"/v1/reviewSubmissions/{s_['id']}/items?include=appStoreVersion,appCustomProductPageVersion").get("data", [])
        rels = [it.get("relationships", {}) for it in its]
        if st == "READY_FOR_REVIEW" and any((r.get("appStoreVersion") or {}).get("data") for r in rels): vsub = s_
        cpp = [(r.get("appCustomProductPageVersion") or {}).get("data") for r in rels]
        if st == "WAITING_FOR_REVIEW" and cpp and all(cpp):
            pages += [c["id"] for c in cpp]
            A.api("PATCH", f"/v1/reviewSubmissions/{s_['id']}", {"data": {"type": "reviewSubmissions", "id": s_["id"], "attributes": {"canceled": True}}})
            print("özel sayfa paketi geri çekildi", s_["id"], len(cpp))
            for _ in range(40):
                st2 = A.api("GET", f"/v1/reviewSubmissions/{s_['id']}")["data"]["attributes"].get("state")
                if st2 not in ("CANCELING", "WAITING_FOR_REVIEW"): break
                time.sleep(15)
            print("  durumu", st2)
    if not vsub: raise SystemExit("sürüm paketi yok")
    for pid in pages:
        try:
            A.api("POST", "/v1/reviewSubmissionItems", {"data": {"type": "reviewSubmissionItems",
                  "relationships": {"reviewSubmission": A.rel("reviewSubmissions", vsub["id"]), "appCustomProductPageVersion": A.rel("appCustomProductPageVersions", pid)}}}, soft=True)
            print("  sürüm paketine eklendi", pid)
        except A.ApiError as e: print("  eklenemedi", pid, e.code, e.msg[:600])
    try:
        r = A.api("PATCH", f"/v1/reviewSubmissions/{vsub['id']}", {"data": {"type": "reviewSubmissions", "id": vsub["id"], "attributes": {"submitted": True}}}, soft=True)
        print("GÖNDERİLDİ", vsub["id"], r["data"]["attributes"].get("state"))
    except A.ApiError as e:
        print("::warning::gönderilemedi", e.code, e.msg[:1500]); raise SystemExit(1)

def paketler():
    """Lists the in-flight review submissions and what each one holds."""
    for s_ in A.get_all(f"/v1/reviewSubmissions?filter[app]={APP}&filter[platform]=IOS&limit=50"):
        st = s_["attributes"].get("state")
        if st in ("COMPLETE", "CANCELING"): continue
        print("paket", s_["id"], st, s_["attributes"].get("submittedDate"))
        for it in A.api("GET", f"/v1/reviewSubmissions/{s_['id']}/items?limit=50").get("data", []):
            rel = {k: (v.get("data") or {}).get("id") for k, v in it.get("relationships", {}).items() if isinstance(v, dict) and v.get("data")}
            print("   öğe", it["id"], it["attributes"].get("state"), rel)

def testi_cek():
    """Apple allows 2 submissions in flight per platform. Cancel the product page test's own
    submission (only one that holds nothing but an experiment), then send the app version's submission.
    The test is sent again once a slot is free (pazarlama-deney)."""
    import time, base64
    vsub = None
    for s_ in A.get_all(f"/v1/reviewSubmissions?filter[app]={APP}&filter[platform]=IOS&limit=50"):
        st = s_["attributes"].get("state")
        its = A.api("GET", f"/v1/reviewSubmissions/{s_['id']}/items?limit=50").get("data", []) if st in ("READY_FOR_REVIEW", "WAITING_FOR_REVIEW") else []
        kinds = set()
        for it in its:
            try: kinds.add(base64.b64decode(it["id"] + "==").decode().split("|")[1])
            except Exception: kinds.add("?")
        if st == "READY_FOR_REVIEW" and kinds == {"6"}: vsub = s_
        if st == "WAITING_FOR_REVIEW" and kinds == {"4"}:
            A.api("PATCH", f"/v1/reviewSubmissions/{s_['id']}", {"data": {"type": "reviewSubmissions", "id": s_["id"], "attributes": {"canceled": True}}})
            print("sayfa testi paketi geri çekildi", s_["id"])
            for _ in range(40):
                st2 = A.api("GET", f"/v1/reviewSubmissions/{s_['id']}")["data"]["attributes"].get("state")
                if st2 not in ("CANCELING", "WAITING_FOR_REVIEW"): break
                time.sleep(15)
            print("  durumu", st2)
    if not vsub: raise SystemExit("sürüm paketi yok")
    try:
        r = A.api("PATCH", f"/v1/reviewSubmissions/{vsub['id']}", {"data": {"type": "reviewSubmissions", "id": vsub["id"], "attributes": {"submitted": True}}}, soft=True)
        print("GÖNDERİLDİ", vsub["id"], r["data"]["attributes"].get("state"))
    except A.ApiError as e:
        print("::warning::gönderilemedi", e.code, e.msg[:1500]); raise SystemExit(1)

if cmd == "durum": durum()
elif cmd == "testi_cek": testi_cek()
elif cmd == "paketler": paketler()
elif cmd == "birlestir": birlestir()
elif cmd == "etkinlik": etkinlik()
elif cmd == "sayfa": sayfa()
elif cmd == "deney": deney()
elif cmd == "tanitim": tanitim()
elif cmd == "kod": kod()
elif cmd == "aday": aday()
else: raise SystemExit(f"bilinmeyen komut {cmd}")
