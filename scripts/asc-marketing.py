#!/usr/bin/env python3
"""App Store marketing tools for Raf Avcısı (App Store Connect API).

  asc-marketing.py <key.p8> durum     prints events, custom pages, experiments, promoted purchases,
                                      offer codes and featuring nominations
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asc_lib as A

A.init(sys.argv[1]); cmd = sys.argv[2] if len(sys.argv) > 2 else "durum"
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

if cmd == "durum": durum()
elif cmd == "etkinlik": etkinlik()
else: raise SystemExit(f"bilinmeyen komut {cmd}")
