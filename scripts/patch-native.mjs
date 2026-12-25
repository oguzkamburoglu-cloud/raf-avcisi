// Small fixes to third-party native plugin code, applied after every `npm install` / `npm ci`
// (package.json "postinstall"). Each patch is an exact text replacement; if the plugin code
// changed so the text is no longer there (plugin update), the install fails loudly instead of
// shipping without the fix. Already-patched files are left alone.
//
// 1. @capacitor-community/admob: MobileAds.initialize() ran on the Android main thread.
//    Google: "call initialize() on a background thread ... to avoid ANRs". It now runs on its
//    own thread; only the banner-parent check that follows stays on the main thread.
import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");

const PATCHES = [
  {
    file: "node_modules/@capacitor-community/admob/android/src/main/java/com/getcapacitor/community/admob/AdMob.java",
    mark: "raf-avcisi patch: MobileAds.initialize off the main thread",
    edits: [
      {
        from: `        Runnable initOnMain = () -> {
            try {
                MobileAds.initialize(
                    getContext(),
                    new OnInitializationCompleteListener() {
                        @Override
                        public void onInitializationComplete(InitializationStatus initializationStatus) {}
                    }
                );
                // Resolve`,
        to: `        // raf-avcisi patch: MobileAds.initialize off the main thread (Google: avoids ANRs).
        final android.content.Context appContext = getContext().getApplicationContext();
        Runnable initOnMain = () -> {
            try {
                // Resolve`,
      },
      {
        from: `        Activity activity = getActivity();
        if (activity != null) {
            activity.runOnUiThread(initOnMain);
        } else {
            new Handler(Looper.getMainLooper()).post(initOnMain);
        }
    }

    @PluginMethod
    public void requestTrackingAuthorization(`,
        to: `        new Thread(() -> {
            try {
                MobileAds.initialize(
                    appContext,
                    new OnInitializationCompleteListener() {
                        @Override
                        public void onInitializationComplete(InitializationStatus initializationStatus) {}
                    }
                );
            } catch (Exception ex) {
                call.reject(ex.getLocalizedMessage(), ex);
                return;
            }
            Activity activity = getActivity();
            if (activity != null) {
                activity.runOnUiThread(initOnMain);
            } else {
                new Handler(Looper.getMainLooper()).post(initOnMain);
            }
        }, "raf-admob-init").start();
    }

    @PluginMethod
    public void requestTrackingAuthorization(`,
      },
    ],
  },
];

let failed = false;
for (const p of PATCHES) {
  const path = join(root, p.file);
  if (!existsSync(path)) {
    console.error(`[patch-native] missing ${p.file}`);
    failed = true;
    continue;
  }
  let text = readFileSync(path, "utf8");
  if (text.includes(p.mark)) {
    console.log(`[patch-native] already patched: ${p.file}`);
    continue;
  }
  for (const e of p.edits) {
    const n = text.split(e.from).length - 1;
    if (n !== 1) {
      console.error(`[patch-native] ${p.file}: expected text found ${n} times (plugin changed?)`);
      failed = true;
      break;
    }
    text = text.replace(e.from, e.to);
  }
  if (!failed) {
    writeFileSync(path, text);
    console.log(`[patch-native] patched ${p.file}`);
  }
}
if (failed) process.exit(1);
