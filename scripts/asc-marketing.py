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
        print("etkinlik", e["attributes"]["referenceName"], e["attributes"].get("eventState"), e["id"])
    for p in A.get_all(f"/v1/apps/{APP}/appCustomProductPages"):
        print("özel sayfa", p["attributes"]["name"], p["attributes"].get("visible"), p["attributes"].get("url"), p["id"])
    for x in A.get_all(f"/v1/apps/{APP}/appStoreVersionExperimentsV2"):
        print("deney", x["attributes"].get("name"), x["attributes"].get("state"), x["id"])
    for p in A.get_all(f"/v1/apps/{APP}/promotedPurchases"):
        print("tanıtılan", p["attributes"], p["id"])
    for i in A.get_all(f"/v1/apps/{APP}/inAppPurchasesV2?limit=50"):
        print("satın alma", i["attributes"]["productId"], i["attributes"]["state"], i["id"])
        try:
            for o in A.get_all(f"/v2/inAppPurchases/{i['id']}/offerCodes"):
                print("  teklif kodu", o["attributes"], o["id"])
        except SystemExit as e: print("  teklif kodu okunamadı", str(e)[:200])
    try:
        for n in A.get_all(f"/v1/nominations?filter[relatedApps]={APP}&filter[state]=DRAFT,SUBMITTED,ARCHIVED"):
            print("öne çıkarma", n["attributes"].get("name"), n["attributes"].get("state"), n["id"])
    except SystemExit as e: print("öne çıkarma okunamadı", str(e)[:300])
    for s in A.get_all(f"/v1/reviewSubmissions?filter[app]={APP}&limit=10")[:8]:
        print("inceleme", s["attributes"].get("state"), s["attributes"].get("submittedDate"), s["id"])
    # territories (for events)
    

if cmd == "durum": durum()
else: raise SystemExit(f"bilinmeyen komut {cmd}")
