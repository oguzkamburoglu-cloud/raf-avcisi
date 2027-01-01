/* Raf Avcısı - native bridge (Capacitor). The game itself stays plain web code;
   this file only adds what the store apps need. In a normal browser it does nothing. */
(function () {
  var C = window.Capacitor;
  var isNative = !!(C && C.isNativePlatform && C.isNativePlatform());
  var ua = navigator.userAgent;
  if ((isNative && C.getPlatform() === "ios") || (!isNative && /iPhone|iPad|iPod/.test(ua))) {
    document.documentElement.classList.add("ios");
  }
  // Android: lighter rendering (index.html "v62: Android lite rendering"), in the app and in Android browsers
  if ((isNative && C.getPlatform() === "android") || (!isNative && /Android/.test(ua))) {
    document.documentElement.classList.add("android");
  }
  if (!isNative) return;
  var P = C.Plugins || {};
  var platform = C.getPlatform();
  // Amazon Appstore build (scripts/amazon-prep.mjs sets RAF_STORE): Amazon IAP instead of Google Play
  // Billing, no Play Games, and no links to Google Play (Amazon does not allow them).
  var amazon = window.RAF_STORE === "amazon";
  // PickyList's Amazon Appstore page; empty = the PickyList store links are hidden in the Amazon build
  var PICKYLIST_AMAZON_URL = "";
  if (amazon) {
    var css = document.createElement("style");
    css.textContent = "#boardCard .lbnote{display:none!important}" +
      (PICKYLIST_AMAZON_URL ? "" : ".plband,.plcta,.applink{display:none!important}");
    document.head.appendChild(css);
  }

  window.RAF_NATIVE = {
    platform: platform,
    store: amazon ? "amazon" : (platform === "ios" ? "appstore" : "play"),
    // kind is the game's vibration pattern: 25 = shelf cleared, 40 = wrong move,
    // [30,40,30] = level won, 120 = time up (or the names clear/bad/win/lose)
    haptic: function (kind) {
      if (!P.Haptics) return;
      if (kind === "clear" || kind === 25) P.Haptics.impact({ style: "MEDIUM" });
      else if (kind === "win" || Array.isArray(kind)) P.Haptics.notification({ type: "SUCCESS" });
      else if (kind === "bad" || kind === 40) P.Haptics.notification({ type: "WARNING" });
      else if (kind === "lose" || kind === 120) P.Haptics.notification({ type: "ERROR" });
      else P.Haptics.impact({ style: "LIGHT" });
    }
  };

  // Leaderboards: Game Center on iOS, Google Play Games on Android (plugins/game-services).
  // ready() turns true once the platform says it can be used; the game then shows the
  // world ranking buttons, otherwise only the player's own records.
  var G = P.RafGameServices;
  if (G) {
    var gReady = platform === "ios", gAuth = false;
    var signIn = function (interactive) {
      return G.signIn({ interactive: !!interactive })
        .then(function (r) {
          gAuth = !!(r && r.authenticated);
          if (gAuth && window.rafAchSync) window.rafAchSync();
          if (gAuth && cloud) cloud.sync();
          return gAuth;
        })
        .catch(function () { return false; });
    };
    // Cloud save (Android, Play Games Saved Games): the game's progress (every raf_* key in
    // localStorage, except the ones below that belong to this install) is kept in one snapshot
    // so it follows the player to a new phone. After sign-in the cloud copy is read first:
    // - nothing there, or it is the copy this install wrote last: this install's progress is uploaded;
    // - it came from another install and differs: the player picks which one to keep (no text,
    //   only icons, aisle and score), so nothing is lost without asking.
    // Nothing is uploaded until that check is done; after it, on every trip to the background.
    var cloud = (platform === "android" && !amazon && G.cloudSave) ? (function () {
      var SKIP = { raf_ach_sent: 1, raf_ad_err: 1, raf_inter_n: 1, raf_iap_seen: 1, raf_premium: 1, raf_cs_t: 1, raf_cs_id: 1 };
      var checked = false, busy = false;
      function ls(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
      function lsPut(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
      function num(k, d) { var v = parseInt(ls(k), 10); return isNaN(v) ? d : v; }
      var me = ls("raf_cs_id");
      if (!me) { me = Date.now().toString(36) + Math.random().toString(36).slice(2, 8); lsPut("raf_cs_id", me); }
      function keys() {
        var out = [];
        try { for (var i = 0; i < localStorage.length; i++) { var k = localStorage.key(i); if (k && k.indexOf("raf_") === 0 && !SKIP[k]) out.push(k); } } catch (e) {}
        return out;
      }
      function local() {
        var d = {};
        keys().forEach(function (k) { d[k] = ls(k); });
        return { v: 1, t: Date.now(), id: me, lv: num("raf_level", 1), sc: num("raf_score", 0), d: d };
      }
      function upload() {
        if (!checked) return Promise.resolve(false);
        var c = local();
        return G.cloudSave({ data: JSON.stringify(c), desc: "🛒 " + c.lv + " · ⭐ " + c.sc })
          .then(function (r) { if (r && r.saved) lsPut("raf_cs_t", String(c.t)); return !!(r && r.saved); })
          .catch(function () { return false; });
      }
      function apply(c) {
        keys().forEach(function (k) { try { localStorage.removeItem(k); } catch (e) {} });
        Object.keys(c.d || {}).forEach(function (k) { if (k.indexOf("raf_") === 0 && !SKIP[k] && c.d[k] != null) lsPut(k, c.d[k]); });
        lsPut("raf_cs_t", String(c.t));
        location.reload();
      }
      function ask(c, l) {
        return new Promise(function (resolve) {
          var css = document.createElement("style");
          css.textContent = "#rafCloud{position:fixed;inset:0;z-index:99999;background:rgba(20,30,25,.72);display:flex;align-items:center;justify-content:center;padding:20px;font-family:inherit}" +
            "#rafCloud .cc{background:#FBF5EC;border-radius:24px;padding:22px 18px;max-width:360px;width:100%;text-align:center;box-shadow:0 12px 40px rgba(0,0,0,.35)}" +
            "#rafCloud .ct{font-size:44px;line-height:1.1;margin-bottom:14px}" +
            "#rafCloud .row{display:flex;gap:12px}" +
            "#rafCloud button{flex:1;border:0;border-radius:18px;padding:16px 8px;background:#fff;box-shadow:0 4px 0 #1F9D55,0 6px 14px rgba(0,0,0,.12);font:inherit;font-weight:800;font-size:20px;color:#173B2A;cursor:pointer}" +
            "#rafCloud button b{display:block;font-size:46px;line-height:1.15;margin-bottom:6px}" +
            "#rafCloud .cv{display:block;margin-top:4px;white-space:nowrap}";
          var box = document.createElement("div");
          box.id = "rafCloud";
          box.innerHTML = "<div class=cc><div class=ct>☁️ ⇄ 📱</div><div class=row>" +
            "<button id=rafCloudC><b>☁️</b><div class=cv>🛒 " + c.lv + "</div><div class=cv>⭐ " + c.sc + "</div></button>" +
            "<button id=rafCloudL><b>📱</b><div class=cv>🛒 " + l.lv + "</div><div class=cv>⭐ " + l.sc + "</div></button></div></div>";
          document.head.appendChild(css);
          document.body.appendChild(box);
          function pick(which) { box.remove(); css.remove(); resolve(which); }
          document.getElementById("rafCloudC").onclick = function () { pick("cloud"); };
          document.getElementById("rafCloudL").onclick = function () { pick("local"); };
        });
      }
      function sync() {
        if (checked || busy) return;
        busy = true;
        G.cloudLoad().then(function (r) {
          if (!r || !r.ok) { busy = false; return; }
          var c = null;
          if (r.found && r.data) { try { c = JSON.parse(r.data); } catch (e) { c = null; } }
          var l = local();
          checked = true;
          busy = false;
          if (!c || !c.d || String(c.t) === ls("raf_cs_t") || c.id === me) return upload();
          if (c.lv === l.lv && c.sc === l.sc) { lsPut("raf_cs_t", String(c.t)); return upload(); }
          return ask(c, l).then(function (which) {
            if (which === "cloud") apply(c); else upload();
          });
        }).catch(function () { busy = false; });
      }
      if (P.App) P.App.addListener("pause", function () { upload(); });
      return { sync: sync, upload: upload };
    })() : null;
    window.RAF_CLOUD = cloud;

    window.RAF_GAMES = {
      platform: platform,
      ready: function () { return gReady; },
      submit: function (board, score) {
        if (!gReady || !gAuth) return;
        G.submitScore({ leaderboard: board, score: Math.round(score) }).catch(function () {});
      },
      // Play Games achievements (Android only). Each key is sent once per install;
      // the Play Games SDK queues it while offline.
      unlock: platform === "android" ? function (key) {
        if (!gReady || !gAuth) return;
        var sent = {};
        try { sent = JSON.parse(localStorage.getItem("raf_ach_sent") || "{}") || {}; } catch (e) {}
        if (sent[key]) return;
        G.unlock({ achievement: key }).then(function (r) {
          if (!r || !r.sent) return;
          sent[key] = 1;
          try { localStorage.setItem("raf_ach_sent", JSON.stringify(sent)); } catch (e) {}
        }).catch(function () {});
      } : null,
      // Play Games Game Stats (Android): event + properties as declared in Play Console
      // (store/play-games/game-stats/). upload = send the buffered events now (end of an aisle).
      stat: platform === "android" ? function (name, props, upload) {
        if (!gReady || !gAuth || !G.gameEvent) return;
        G.gameEvent({ name: name, props: props || {}, upload: !!upload }).catch(function () {});
      } : null,
      achShow: platform === "android" ? function () {
        (gAuth ? Promise.resolve(true) : signIn(true)).then(function (ok) {
          if (ok) G.showAchievements().catch(function () {});
        });
      } : null,
      show: function (board) {
        if (!gReady) return;
        (gAuth ? Promise.resolve(true) : signIn(true)).then(function (ok) {
          if (ok) G.showLeaderboard({ leaderboard: board }).catch(function () {});
        });
      }
    };
    // Store rating sheet (App Store / Google Play in-app review). The game decides when to ask
    // (src/index.html, reviewMaybe); the OS decides whether the sheet really shows.
    // Not in the Amazon build: Amazon has no in-app review sheet.
    if (!amazon) {
      window.RAF_REVIEW = {
        ask: function () { return G.requestReview().catch(function () {}); }
      };
    }
    G.available().then(function (r) {
      gReady = !!(r && r.available);
      if (gReady) setTimeout(function () { signIn(false); }, 1500);
    }).catch(function () { gReady = false; });
  }

  // v19: local reminders (at most one a day: daily wheel tomorrow 19:00, aisle reminder in 3 days).
  // The game asks for permission after the third aisle and reschedules each time it goes to the background.
  var LN = P.LocalNotifications;
  if (LN) {
    window.RAF_NOTIFY = {
      ask: function () { return LN.requestPermissions().catch(function () {}); },
      clear: function () { return LN.cancel({ notifications: [{ id: 1 }, { id: 2 }] }).catch(function () {}); },
      schedule: function (list) {
        LN.checkPermissions().then(function (p) {
          if (!p || p.display !== "granted") return;
          return window.RAF_NOTIFY.clear().then(function () {
            return LN.schedule({ notifications: list.map(function (n) {
              return { id: n.id, title: n.title, body: n.body, schedule: { at: new Date(n.at), allowWhileIdle: false }, smallIcon: "ic_stat_notify", iconColor: "#1F9D55" };
            }) });
          });
        }).catch(function () {});
      }
    };
  }

  // v19: analytics bridge. Events go to Firebase Analytics once its plugin and config files are in the app;
  // until then the game only counts them on the device.
  var FA = P.FirebaseAnalytics;
  if (FA) {
    window.RAF_ANALYTICS = {
      log: function (name, params) { FA.logEvent({ name: name, params: params || {} }).catch(function () {}); }
    };
  }

  // Status bar: dark icons on the cream/white game background
  if (P.StatusBar) {
    try { P.StatusBar.setStyle({ style: "LIGHT" }); } catch (e) {}
  }

  // Store links (PickyList on Google Play / App Store) open outside the game.
  // Navigating to an external https URL makes Capacitor hand it to the OS,
  // which opens the Play Store / App Store app.
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href^='http']");
    if (!a) return;
    e.preventDefault();
    var href = a.href;
    if (amazon && /play\.google\.com|apps\.apple\.com/.test(href)) {
      if (!PICKYLIST_AMAZON_URL) return;
      href = PICKYLIST_AMAZON_URL;
    }
    window.location.href = href;
  }, true);

  // PickyList opens the game with:  rafavcisi://oyun?from=pickylist&list=Domates,Kıyma
  // The game reads ?from= / ?list= on start, so reload the page with that query.
  function applyLink(url) {
    if (!url) return;
    try {
      var q = url.indexOf("?") >= 0 ? url.slice(url.indexOf("?")) : "";
      var h = url.indexOf("#") >= 0 ? url.slice(url.indexOf("#")) : "";
      if (q.indexOf("#") >= 0) q = q.slice(0, q.indexOf("#"));
      if (!q && !h) return;
      if (location.search === q && location.hash === h) return;
      location.replace(location.pathname + q + h);
    } catch (e) {}
  }
  if (P.App) {
    // app to background / foreground: pause the game and its music
    P.App.addListener("pause", function () { window.RAF_ONPAUSE && window.RAF_ONPAUSE(); });
    P.App.addListener("resume", function () { window.RAF_ONRESUME && window.RAF_ONRESUME(); });
    P.App.addListener("appUrlOpen", function (ev) { applyLink(ev && ev.url); });
    if (!location.search && !location.hash) {
      P.App.getLaunchUrl().then(function (r) { applyLink(r && r.url); }).catch(function () {});
    }
  }

  /* ---------- Shop: rewarded ads (AdMob) and in-app purchases ----------
     The game calls window.RAF_SHOP; without it (in a browser) the shop is hidden.
     AD_UNITS are Google's public TEST ids until the real AdMob ids are filled in
     (see MAGAZA_REHBERI.md, "Reklam ve satın alma"). Test ads earn nothing. */
  var AD_UNITS = {
    android: "ca-app-pub-2461120295843731/2415832110",
    ios: "ca-app-pub-2461120295843731/4129415219"
  };
  var ADS_TEST = AD_UNITS[platform].indexOf("3940256099942544") >= 0;
  // v49: banner (menus only, never during play) and interstitial (between levels, rarely)
  var BANNER_UNITS = {
    android: "ca-app-pub-2461120295843731/4168212113",
    ios: "ca-app-pub-2461120295843731/4040540402"
  };
  var INTER_UNITS = {
    android: "ca-app-pub-2461120295843731/1745549550",
    ios: "ca-app-pub-2461120295843731/7732052609"
  };
  // Product ids: create the same ids in Play Console and App Store Connect
  var PRODUCT_IDS = { pack: "yardim_paketi_5", premium: "premium", starter: "baslangic_paketi", coins1: "para_1200", coins2: "para_3500", piggy: "kumbara" };

  var AdMob = P.AdMob, IAP = amazon ? P.AmazonIap : P.NativePurchases;
  var adReady = false, adLoading = false, canAds = false, privacyReq = false;
  var prices = {}, offers = {}, sale = {};
  function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  var premium = lsGet("raf_premium") === "1";

  // v32: an ad that is not loaded yet no longer makes the button do nothing. The tap starts loading
  // and waits up to AD_WAIT ms with a small spinner; a consent error no longer blocks ads for good.
  var AD_WAIT = 9000, adWaiters = [], adStarted = false;
  function adSettled(ok) {
    var w = adWaiters; adWaiters = [];
    w.forEach(function (f) { f(ok); });
  }
  function loadAd() {
    if (!AdMob || !canAds || adReady || adLoading) return;
    adLoading = true;
    AdMob.prepareRewardVideoAd({ adId: AD_UNITS[platform], isTesting: ADS_TEST, immersiveMode: platform === "android" })
      .then(function () { adReady = true; adLoadedAt = Date.now(); lsSet("raf_ad_err", ""); })
      .catch(function (e) {
        adReady = false;
        // keep the reason (e.g. code 1 = no ad to show) so it can be read from the settings screen
        lsSet("raf_ad_err", String((e && (e.code || e.message)) || "?"));
        setTimeout(loadAd, 30000);
      })
      .then(function () { adLoading = false; adSettled(adReady); });
  }
  function initAds() {
    if (adStarted) return Promise.resolve();
    adStarted = true; canAds = true;
    return AdMob.initialize({ initializeForTesting: ADS_TEST })
      .then(function () { loadAd(); loadInter(); syncBanner(); })
      .catch(function () { adStarted = false; });
  }
  function startAds() {
    if (!AdMob) return;
    AdMob.requestConsentInfo()
      .then(function (info) {
        if (info.isConsentFormAvailable && info.status === "REQUIRED") {
          return AdMob.showConsentForm().catch(function () { return info; });
        }
        return info;
      })
      .then(function (info) {
        privacyReq = info.privacyOptionsRequirementStatus === "REQUIRED";
        if (info.canRequestAds) return initAds();
      })
      // consent info could not be read (offline, no privacy message set up): still start the SDK;
      // outside the EEA/UK no consent is needed, inside it Google serves limited ads only
      .catch(function () { return initAds(); });
  }
  function waitForAd() {
    return new Promise(function (resolve) {
      if (adReady) { resolve(true); return; }
      if (!AdMob || !canAds) { if (AdMob && !adStarted) startAds(); }
      var spin = document.createElement("div");
      spin.setAttribute("aria-hidden", "true");
      spin.style.cssText = "position:fixed;inset:0;z-index:99;display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,.25);font-size:44px";
      spin.innerHTML = '<span style="background:#fff;border-radius:22px;padding:14px 18px;box-shadow:0 6px 18px rgba(0,0,0,.2)">🎬 <span style="display:inline-block;animation:rafspin 1s linear infinite">⏳</span></span><style>@keyframes rafspin{to{transform:rotate(360deg)}}</style>';
      document.body.appendChild(spin);
      var done = false;
      function fin(ok) { if (done) return; done = true; spin.remove(); resolve(ok); }
      adWaiters.push(fin);
      setTimeout(function () { fin(adReady); }, AD_WAIT);
      loadAd();
    });
  }
  // v63: the reward can reach the page after "dismissed" (iOS delivers it when the ad closes, some
  // Android networks a moment later), so a closed ad waits briefly for it and the resolved show() call
  // counts as the reward too. An ad that cannot be shown (expired, lost) is loaded again and shown
  // once more instead of telling the player that no ad is ready.
  // A player who sat through the ad (25 s or more) gets the reward even when the close button did not
  // report it (back gesture on some Android phones closes the ad without a reward event).
  var REWARD_GRACE = 1500, AD_MAX_AGE = 50 * 60 * 1000, AD_WATCHED = 25000, adLoadedAt = 0;
  function showRewarded() {
    return new Promise(function (resolve) {
      if (premium) { resolve(true); return; }
      if (!AdMob) { resolve(false); return; }
      if (adReady && adLoadedAt && Date.now() - adLoadedAt > AD_MAX_AGE) adReady = false;
      var tries = 0;
      function attempt() {
        waitForAd().then(function (ready) {
          if (!ready) { faLog("ad_fail", { why: "not_ready", err: lsGet("raf_ad_err") || "" }); resolve(false); return; }
          var got = false, done = false, shown = false, shownAt = 0, hs = [];
          function finish(ok, retry) {
            if (done) return; done = true;
            hs.forEach(function (h) { Promise.resolve(h).then(function (x) { x && x.remove(); }); });
            adReady = false; lastFullAd = Date.now();
            if (retry && !shown && tries < 1) { tries++; loadAd(); attempt(); return; }
            loadAd();
            if (window.RAF_ONRESUME) window.RAF_ONRESUME();
            faLog(ok ? "ad_reward_ok" : "ad_fail", { why: ok ? "" : shown ? "no_reward" : "show" });
            resolve(ok);
          }
          function rewarded() { got = true; if (closed) finish(true); }
          var closed = false;
          hs.push(AdMob.addListener("onRewardedVideoAdShowed", function () { shown = true; shownAt = Date.now(); }));
          hs.push(AdMob.addListener("onRewardedVideoAdReward", rewarded));
          hs.push(AdMob.addListener("onRewardedVideoAdDismissed", function () {
            shown = true; closed = true;
            if (got) finish(true);
            else setTimeout(function () { finish(got || (shownAt > 0 && Date.now() - shownAt - REWARD_GRACE >= AD_WATCHED)); }, REWARD_GRACE);
          }));
          hs.push(AdMob.addListener("onRewardedVideoAdFailedToShow", function () { finish(false, true); }));
          AdMob.showRewardVideoAd()
            .then(function (r) { if (r) rewarded(); })
            .catch(function () { finish(got, true); });
        });
      }
      attempt();
    });
  }

  /* ---------- v49: banner on menu screens ----------
     Shown only while a menu overlay (start, map, missions, league, market, recipes, race) is open,
     hidden as soon as a level is on screen, so it never sits next to the shelves. The overlays get
     a bottom inset of the banner's height so no button lies under the ad. */
  var MENU_OVS = ["ovStart", "ovMap", "ovMis", "ovBoard", "ovMkt", "ovCook", "ovRace"];
  var bnCreated = false, bnVisible = false, bnBusy = false, bnH = 0;
  function bnCss(h) {
    bnH = h || 0;
    var b = document.body; if (!b) return;
    if (!document.getElementById("rafbnStyle")) {
      var st = document.createElement("style"); st.id = "rafbnStyle";
      st.textContent = "body.rafbn .ov{bottom:var(--rafbn)!important}" +
        "#rafbnBg{position:fixed;left:0;right:0;bottom:0;height:var(--rafbn);background:#FBF5EC;z-index:60;display:none;pointer-events:none}" +
        "body.rafbn #rafbnBg{display:block}";
      document.head.appendChild(st);
      var bg = document.createElement("div"); bg.id = "rafbnBg"; bg.setAttribute("aria-hidden", "true"); b.appendChild(bg);
    }
    b.style.setProperty("--rafbn", "calc(" + bnH + "px + env(safe-area-inset-bottom, 0px))");
    b.classList.toggle("rafbn", bnH > 0 && bnVisible);
  }
  function menuOpen() {
    for (var i = 0; i < MENU_OVS.length; i++) { var e = document.getElementById(MENU_OVS[i]); if (e && !e.hidden) return true; }
    return false;
  }
  function syncBanner() {
    if (!AdMob || !canAds || !adStarted || bnBusy) return;
    var want = !premium && menuOpen();
    if (want === bnVisible) return;
    bnBusy = true; bnVisible = want;
    var p;
    if (!want) { document.body && document.body.classList.remove("rafbn"); p = AdMob.hideBanner(); }
    else if (bnCreated) p = AdMob.resumeBanner().catch(function () { bnCreated = false; return showBn(); });
    else p = showBn();
    Promise.resolve(p).catch(function () {}).then(function () { bnBusy = false; syncBanner(); });
  }
  function showBn() {
    bnCreated = true;
    return AdMob.showBanner({ adId: BANNER_UNITS[platform], adSize: "ADAPTIVE_BANNER", position: "BOTTOM_CENTER", margin: 0, isTesting: ADS_TEST })
      .catch(function () { bnCreated = false; });
  }
  if (AdMob) {
    AdMob.addListener("bannerAdSizeChanged", function (sz) { if (sz && sz.height > 0) bnCss(sz.height); else if (!bnVisible) bnCss(bnH); else bnCss(0); });
    AdMob.addListener("bannerAdFailedToLoad", function () { bnCreated = false; bnCss(0); });
    var watchOvs = function () {
      var mo = new MutationObserver(function () { syncBanner(); });
      MENU_OVS.forEach(function (id) { var e = document.getElementById(id); if (e) mo.observe(e, { attributes: true, attributeFilter: ["hidden"] }); });
      syncBanner();
    };
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", watchOvs); else watchOvs();
  }

  /* ---------- v49: interstitial between levels ----------
     Only when a finished level is followed by a new one, from Reyon 6 on, after every 3rd finished
     game, at most once every 3 minutes, never in the first 2 minutes of a session and never within
     90 s of any other full-screen ad (rewarded or interstitial). Premium: never. */
  var interReady = false, interLoading = false, lastFullAd = 0, appStart = Date.now();
  var INTER_EVERY = 3, INTER_GAP = 180000, INTER_AFTER_AD = 90000, INTER_FIRST = 120000;
  var gamesSince = parseInt(lsGet("raf_inter_n") || "0", 10) || 0, lastCountedS = null;
  function loadInter() {
    if (!AdMob || !canAds || premium || interReady || interLoading) return;
    interLoading = true;
    AdMob.prepareInterstitial({ adId: INTER_UNITS[platform], isTesting: ADS_TEST })
      .then(function () { interReady = true; })
      .catch(function () { interReady = false; setTimeout(loadInter, 60000); })
      .then(function () { interLoading = false; });
  }
  function interDue() {
    var now = Date.now();
    return !premium && AdMob && canAds && interReady && gamesSince >= INTER_EVERY &&
      now - appStart >= INTER_FIRST && now - lastFullAd >= Math.max(INTER_GAP, INTER_AFTER_AD);
  }
  function showInter() {
    return new Promise(function (resolve) {
      var done = false, hs = [];
      function fin() {
        if (done) return; done = true;
        hs.forEach(function (h) { Promise.resolve(h).then(function (x) { x && x.remove(); }); });
        interReady = false; lastFullAd = Date.now(); gamesSince = 0; lsSet("raf_inter_n", "0");
        if (window.RAF_ONRESUME) window.RAF_ONRESUME();
        setTimeout(loadInter, 1000);
        resolve();
      }
      hs.push(AdMob.addListener("interstitialAdDismissed", fin));
      hs.push(AdMob.addListener("interstitialAdFailedToShow", fin));
      if (window.RAF_ONPAUSE) window.RAF_ONPAUSE();
      AdMob.showInterstitial().catch(fin);
      setTimeout(fin, 120000); // never leave the game stuck
    });
  }
  // called by the game at the start of newGame (src/index.html, patch 7 of import-web.py)
  window.RAF_BEFORE_NEW = function (st, l, mode, go) {
    // count each finished game once (the lives screen can start the same level twice)
    if (!st || !st.over || !st.mode || st === lastCountedS) return false;
    lastCountedS = st; gamesSince++; lsSet("raf_inter_n", String(gamesSince));
    var lvl = mode === "level" ? (+l || 0) : 99;
    if (lvl < 6 || !interDue()) return false;
    showInter().then(go);
    return true;
  };

  function setPremium() {
    premium = true; lsSet("raf_premium", "1");
    if (AdMob && bnCreated) { AdMob.removeBanner().catch(function () {}); bnCreated = false; bnVisible = false; bnCss(0); }
  }
  function loadProducts() {
    if (!IAP) return;
    IAP.getProducts({ productIdentifiers: Object.keys(PRODUCT_IDS).map(function (k) { return PRODUCT_IDS[k]; }), productType: "inapp" })
      .then(function (r) {
        // Google Play returns one entry per offer of a product: the regular price, plus any active
        // discounted offer (e.g. a holiday sale set up in Play Console or with the Play API). The
        // cheapest one is shown and bought; its full price is kept to show it struck through.
        var best = {};
        (r.products || []).forEach(function (p) {
          var k = kindOf(p.identifier);
          if (!k || !p.priceString) return;
          if (!best[k] || (typeof p.price === "number" && p.price < best[k].price)) best[k] = p;
        });
        Object.keys(best).forEach(function (k) {
          var p = best[k];
          prices[k] = p.priceString;
          offers[k] = p.offerToken || "";
          var full = p.fullPrice, pct = p.discountDisplayInfo && p.discountDisplayInfo.percentageDiscount;
          if (typeof full === "number" && full > p.price) {
            var was;
            try { was = new Intl.NumberFormat(navigator.language || "en", { style: "currency", currency: p.currencyCode }).format(full); }
            catch (e) { was = (p.currencySymbol || "") + full.toFixed(2); }
            sale[k] = { was: was, pct: pct || Math.round((1 - p.price / full) * 100) };
          } else delete sale[k];
        });
        faLog("iap_products", { n: Object.keys(best).length });
      })
      .catch(function (e) { faLog("iap_products", { n: 0, err: errText(e) }); });
  }
  // v57: purchase funnel in Firebase Analytics (start, cancel, fail with the store's message), so a
  // broken store is visible in the data instead of looking like nobody tried to buy.
  function faLog(name, params) { try { if (window.RAF_ANALYTICS) window.RAF_ANALYTICS.log(name, params || {}); } catch (e) {} }
  function errText(e) { var m = (e && (e.message || e.code || e.errorMessage)) || String(e || ""); return String(m).slice(0, 90); }
  function checkPremium() {
    if (!IAP) return Promise.resolve();
    return IAP.getPurchases({ productType: "inapp" })
      .then(function (r) {
        (r.purchases || []).forEach(function (t) { if (t.productIdentifier === PRODUCT_IDS.premium) setPremium(); });
      })
      .catch(function () {});
  }
  // Purchases made outside the shop button: Google Play Points rewards, promo codes, a purchase
  // that finished after the app closed. Google requires that these are found without a restart
  // and that the player is told about them. They are checked at start, on every return to the app
  // and when the shop opens; the game hands out the item (RAF_SHOP.onGrant), then the purchase is
  // consumed (packs, coins) or acknowledged (Premium) so Google does not refund it.
  var buying = false, sweeping = false, grantFn = null, pendingGrants = [];
  function kindOf(id) {
    var k = null;
    Object.keys(PRODUCT_IDS).forEach(function (x) { if (PRODUCT_IDS[x] === id) k = x; });
    return k;
  }
  function flushGrants() {
    if (!grantFn) return;
    while (pendingGrants.length) {
      var g = pendingGrants.shift();
      try { grantFn(g.kind); } catch (e) {}
      g.done();
    }
  }
  function sweepPurchases() {
    if (!IAP || amazon || platform !== "android" || buying || sweeping) return Promise.resolve();
    sweeping = true;
    return IAP.getPurchases({ productType: "inapp" })
      .then(function (r) {
        var jobs = [];
        (r.purchases || []).forEach(function (t) {
          var kind = kindOf(t.productIdentifier);
          if (!kind || t.purchaseState !== "1" || !t.purchaseToken) return;
          if (kind === "premium") {
            setPremium();
            // not acknowledged yet = bought outside the shop; the game's Premium bonus is given only once
            if (!t.isAcknowledged) {
              jobs.push(IAP.acknowledgePurchase({ purchaseToken: t.purchaseToken }).catch(function () {}));
              pendingGrants.push({ kind: kind, done: function () {} });
            }
            return;
          }
          // a consumable that is still owned was never handed out (the shop consumes right away)
          jobs.push(new Promise(function (resolve) {
            var qty = Math.max(1, t.quantity || 1);
            for (var i = 0; i < qty; i++) pendingGrants.push({ kind: kind, done: i < qty - 1 ? function () {} : function () {
              IAP.consumePurchase({ purchaseToken: t.purchaseToken }).catch(function () {}).then(resolve);
            } });
          }));
        });
        flushGrants();
        return Promise.all(jobs);
      })
      .catch(function () {})
      .then(function () { sweeping = false; });
  }
  if (P.App) P.App.addListener("resume", function () { setTimeout(sweepPurchases, 600); });

  // iOS: purchases that start outside the shop button are App Store offer codes, purchases promoted on the
  // App Store page (AppDelegate buys them and leaves them unfinished) and Ask to Buy approvals.
  // 1) unfinished transactions are handed out, then finished;
  // 2) every transaction id the game has already handled is kept, so a transaction that the plugin finished
  //    on its own (offer code redeemed while the game was closed) is still found in the history
  //    (SKIncludeConsumableInAppPurchaseHistory keeps consumables there on iOS 18+).
  //    The first run of this version only records the history, so old purchases are not given twice.
  var iosSweeping = false;
  function iosKnown() { try { return JSON.parse(lsGet("raf_iap_seen") || "[]"); } catch (e) { return []; } }
  function iosRemember(id) {
    if (!id) return;
    var k = iosKnown(); if (k.indexOf(String(id)) >= 0) return;
    k.push(String(id)); if (k.length > 400) k = k.slice(-400);
    lsSet("raf_iap_seen", JSON.stringify(k));
  }
  function iosGrant(t) {
    var kind = kindOf(t.productIdentifier);
    if (!kind || t.revocationDate || iosKnown().indexOf(String(t.transactionId)) >= 0) return false;
    iosRemember(t.transactionId);
    if (kind === "premium") setPremium();
    pendingGrants.push({ kind: kind, done: function () {} });
    return true;
  }
  function iosSweep() {
    if (!IAP || platform !== "ios" || buying || iosSweeping) return Promise.resolve();
    iosSweeping = true;
    var p1 = IAP.getUnfinishedTransactions ? IAP.getUnfinishedTransactions().then(function (r) {
      return Promise.all((r.transactions || []).map(function (t) {
        if (!kindOf(t.productIdentifier)) return null;
        iosGrant(t);
        return IAP.finishTransaction({ transactionId: String(t.transactionId) }).catch(function () {});
      }));
    }).catch(function () {}) : Promise.resolve();
    return p1.then(function () { return IAP.getPurchases({ productType: "inapp" }); })
      .then(function (r) {
        var list = r.purchases || [];
        if (lsGet("raf_iap_seeded") !== "1") {
          list.forEach(function (t) { iosRemember(t.transactionId); });
          lsSet("raf_iap_seeded", "1");
        } else list.forEach(iosGrant);
        flushGrants();
      })
      .catch(function () {})
      .then(function () { iosSweeping = false; });
  }
  if (IAP && platform === "ios") {
    if (IAP.addListener) IAP.addListener("transactionUpdated", function () { setTimeout(iosSweep, 300); });
    window.addEventListener("rafStorePurchase", function () { setTimeout(iosSweep, 300); });
    if (P.App) P.App.addListener("resume", function () { setTimeout(iosSweep, 700); });
  }

  function buy(kind) {
    if (!IAP || !PRODUCT_IDS[kind]) return Promise.resolve(false);
    buying = true;
    faLog("purchase_start", { id: kind, price: prices[kind] || "" });
    return IAP.purchaseProduct({
      productIdentifier: PRODUCT_IDS[kind], productType: "inapp", quantity: 1,
      offerToken: (!amazon && platform === "android" && offers[kind]) || undefined,   // the discounted offer, if one is on
      isConsumable: kind !== "premium"   // packs and coins can be bought again; Premium is bought once
    })
      .then(function (t) {
        if (platform === "ios" && t && t.transactionId) iosRemember(t.transactionId);
        if (kind === "premium") setPremium(); return true;
      })
      .catch(function (e) {
        var m = errText(e);
        faLog(/cancel/i.test(m) ? "purchase_cancel" : "purchase_fail", { id: kind, err: m });
        return false;
      })
      .then(function (ok) { buying = false; return ok; });
  }

  window.RAF_SHOP = {
    premium: function () { return premium; },
    price: function (kind) { return prices[kind] || ""; },
    // a Google Play discounted offer on this product: { was: "₺89,99", pct: 30 } or null
    sale: function (kind) { return sale[kind] || null; },
    rewarded: showRewarded,
    buy: buy,
    restore: function () { return (IAP ? IAP.restorePurchases().catch(function () {}) : Promise.resolve()).then(checkPremium); },
    privacyRequired: function () { return privacyReq; },
    privacyForm: function () { if (AdMob) AdMob.showPrivacyOptionsForm().catch(function () {}); },
    adError: function () { return lsGet("raf_ad_err") || ""; },
    // the game registers how to hand out an item bought outside the shop (Play Points, promo code)
    onGrant: function (fn) { grantFn = fn; flushGrants(); },
    sweep: function () { return platform === "ios" ? iosSweep() : sweepPurchases(); },
    // App Store offer codes (Premium, coin packs): Apple's own code sheet, iOS only
    redeem: IAP && !amazon && platform === "ios" && IAP.presentOfferCodeRedeemSheet ? function () {
      return IAP.presentOfferCodeRedeemSheet().catch(function () {}).then(function () { setTimeout(iosSweep, 1500); });
    } : null
  };
  startAds();
  loadProducts();
  checkPremium();
  sweepPurchases();
  iosSweep();

  // Hide the native splash once the first frame is drawn
  window.addEventListener("load", function () {
    // the splash background is the intro's sky gradient, so a slow fade hands over smoothly
    if (P.SplashScreen) setTimeout(function () { P.SplashScreen.hide({ fadeOutDuration: 450 }); }, 150);
  });
})();
