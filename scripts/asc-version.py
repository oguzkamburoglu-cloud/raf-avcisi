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
 "tr": "• Reyon 31'den sonra yeni dünyalar, daha kısa ve temposu değişen reyonlar\n• Oyun artık 21 dilde\n• Yeni joker ikonları ve yazısız, ikonlu bölüm kartları\n• Hata düzeltmeleri ve iyileştirmeler",
 "en": "• New worlds after Aisle 31, with shorter aisles and changing pace\n• The game now speaks 21 languages\n• New booster icons and icon-only level cards\n• Bug fixes and improvements",
 "de": "• Neue Welten ab Gang 31, mit kürzeren Gängen und wechselndem Tempo\n• Das Spiel gibt es jetzt in 21 Sprachen\n• Neue Booster-Symbole und Levelkarten nur mit Symbolen\n• Fehlerbehebungen und Verbesserungen",
 "es": "• Nuevos mundos a partir del pasillo 31, con pasillos más cortos y ritmo cambiante\n• El juego ya está en 21 idiomas\n• Nuevos iconos de potenciadores y tarjetas de nivel solo con iconos\n• Correcciones y mejoras",
 "fr": "• De nouveaux mondes après le rayon 31, avec des rayons plus courts et un rythme variable\n• Le jeu est maintenant disponible en 21 langues\n• Nouvelles icônes de bonus et cartes de niveau en icônes\n• Corrections et améliorations",
 "pt": "• Novos mundos depois do corredor 31, com corredores mais curtos e ritmo variado\n• O jogo agora tem 21 idiomas\n• Novos ícones de reforços e cartões de fase só com ícones\n• Correções e melhorias",
 "ru": "• Новые миры после 31-го ряда: ряды короче, темп меняется\n• Игра теперь на 21 языке\n• Новые значки бустеров и карточки уровней из одних значков\n• Исправления и улучшения",
 "it": "• Nuovi mondi dopo la corsia 31, con corsie più brevi e ritmo variabile\n• Il gioco ora parla 21 lingue\n• Nuove icone dei potenziamenti e schede livello solo con icone\n• Correzioni e miglioramenti",
 "ja": "• 31番通路以降に新しいワールド。通路は短く、テンポに変化\n• ゲームが21言語に対応\n• 新しいブースターアイコンと、アイコンだけのステージカード\n• 不具合の修正と改善",
 "ko": "• 31번 통로 이후 새로운 월드, 더 짧은 통로와 변화하는 템포\n• 이제 21개 언어 지원\n• 새 부스터 아이콘과 아이콘만 있는 레벨 카드\n• 버그 수정 및 개선",
 "zh-Hans": "• 第 31 条货道之后开启新世界，货道更短、节奏多变\n• 游戏现已支持 21 种语言\n• 全新道具图标，关卡卡片只用图标\n• 问题修复和改进",
 "zh-Hant": "• 第 31 條貨道之後開啟新世界，貨道更短、節奏多變\n• 遊戲現已支援 21 種語言\n• 全新道具圖示，關卡卡片只用圖示\n• 問題修復和改進"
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
