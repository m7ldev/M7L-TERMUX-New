package com.termux.app;

import android.annotation.SuppressLint;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.os.Handler;
import android.os.Looper;
import android.text.InputType;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputMethodManager;
import android.webkit.CookieManager;
import android.webkit.PermissionRequest;
import android.webkit.URLUtil;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebStorage;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.PopupMenu;
import android.widget.ProgressBar;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;
import androidx.webkit.ProxyConfig;
import androidx.webkit.ProxyController;
import androidx.webkit.WebViewCompat;
import androidx.webkit.WebViewFeature;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.InetSocketAddress;
import java.net.Proxy;
import java.net.URL;
import java.net.URLEncoder;
import java.util.Collections;

/**
 * M7L Tor Browser: a private browser whose traffic always goes through Tor.
 *  - WebView proxy override -> local proxy (127.0.0.1:8118) -> Tor. If Tor stops, pages fail (no direct fallback).
 *  - WebRTC disabled (prevents IP leaks over UDP), geolocation/camera/mic denied, third-party cookies off.
 *  - Everything (cookies, cache, history, storage) is wiped when the browser closes.
 *  - .onion sites work. Downloads are fetched through Tor too.
 */
public class M7LBrowserActivity extends AppCompatActivity {

    private static final int BG = Color.parseColor("#0E1218");
    private static final int BAR = Color.parseColor("#121720");
    private static final int CARD = Color.parseColor("#1F2632");
    private static final int STROKE = Color.parseColor("#2A3140");
    private static final int TEXT = Color.parseColor("#F2F4F8");
    private static final int SUB = Color.parseColor("#8A93A6");
    private static final int PURPLE = Color.parseColor("#8B5CF6");
    private static final int GREEN = Color.parseColor("#22C55E");
    private static final int RED = Color.parseColor("#E53945");

    /** Same User-Agent as the official Tor Browser, so this browser blends in with other Tor users. */
    private static final String TOR_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:128.0) Gecko/20100101 Firefox/128.0";
    private static final String HOME = "m7l:home";
    private static final String NO_WEBRTC =
        "(function(){try{['RTCPeerConnection','webkitRTCPeerConnection','mozRTCPeerConnection','RTCDataChannel','RTCSessionDescription','RTCIceCandidate']" +
        ".forEach(function(k){try{Object.defineProperty(window,k,{value:undefined,writable:false,configurable:false});}catch(e){window[k]=undefined;}});" +
        "if(navigator.mediaDevices){navigator.mediaDevices.getUserMedia=function(){return Promise.reject(new Error('blocked'));};}" +
        "}catch(e){}})();";

    private final Handler ui = new Handler(Looper.getMainLooper());
    private WebView web;
    private EditText address;
    private ProgressBar loadBar;
    private TextView torChip;
    private FrameLayout overlay;
    private TextView overlayText;
    private ProgressBar overlayBar;
    private boolean proxyReady = false;
    private String pendingUrl = HOME;
    private boolean jsOn = true;

    // ------------------------------------------------------------------ lifecycle

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (getSupportActionBar() != null) getSupportActionBar().hide();
        getWindow().setStatusBarColor(BAR);
        getWindow().setNavigationBarColor(BG);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(BG);
        root.addView(buildTopBar());

        loadBar = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        loadBar.setMax(100);
        loadBar.setProgressTintList(android.content.res.ColorStateList.valueOf(PURPLE));
        root.addView(loadBar, new LinearLayout.LayoutParams(-1, dp(3)));

        FrameLayout body = new FrameLayout(this);
        web = new WebView(this);
        setupWebView();
        body.addView(web, new FrameLayout.LayoutParams(-1, -1));
        body.addView(buildOverlay(), new FrameLayout.LayoutParams(-1, -1));
        root.addView(body, new LinearLayout.LayoutParams(-1, 0, 1f));
        setContentView(root);

        Uri data = getIntent() != null ? getIntent().getData() : null;
        if (data != null) pendingUrl = data.toString();

        if (!WebViewFeature.isFeatureSupported(WebViewFeature.PROXY_OVERRIDE)) {
            showOverlay(t("Your Android System WebView is too old to route through Tor.\nUpdate \"Android System WebView\" from Google Play, then try again.",
                "نسخة Android System WebView قديمة ولا تدعم Tor.\nحدّث \"Android System WebView\" من Google Play وجرّب مرة ثانية."), false);
            return;
        }
        ensureTor();
    }

    @Override
    protected void onDestroy() {
        wipeEverything();
        if (WebViewFeature.isFeatureSupported(WebViewFeature.PROXY_OVERRIDE)) {
            try { ProxyController.getInstance().clearProxyOverride(Runnable::run, () -> {}); } catch (Exception ignored) {}
        }
        super.onDestroy();
    }

    @Override
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        if (keyCode == KeyEvent.KEYCODE_BACK && web != null && web.canGoBack()) { web.goBack(); return true; }
        return super.onKeyDown(keyCode, event);
    }

    // ------------------------------------------------------------------ Tor connection

    private void ensureTor() {
        String st = M7LPrivacyService.state;
        if (!"on".equals(st) && !"starting".equals(st) && !"installing".equals(st)) {
            // Start Tor for the terminal/browser (no VPN needed for the browser)
            Intent i = new Intent(this, M7LPrivacyService.class).setAction(M7LPrivacyService.ACTION_START)
                .putExtra(M7LPrivacyService.EXTRA_VPN, false)
                .putExtra(M7LPrivacyService.EXTRA_COUNTRY, getSharedPreferences("m7l_prefs", MODE_PRIVATE).getString("tor_country", ""));
            M7LPrivacyService.state = "starting";
            M7LPrivacyService.progress = 1;
            M7LPrivacyService.message = t("Starting Tor…", "جاري تشغيل Tor…");
            if (Build.VERSION.SDK_INT >= 26) startForegroundService(i); else startService(i);
        }
        waitForTor();
    }

    private void waitForTor() {
        String st = M7LPrivacyService.state;
        if ("on".equals(st)) {
            applyProxy();
            return;
        }
        if ("error".equals(st) || "off".equals(st)) {
            showOverlay("✖ " + (M7LPrivacyService.message.isEmpty() ? t("Tor is not running", "Tor غير شغّال") : M7LPrivacyService.message)
                + "\n\n" + t("Tap to try again", "اضغط للمحاولة مرة ثانية"), false);
            overlay.setOnClickListener(v -> { overlay.setOnClickListener(null); ensureTor(); });
            return;
        }
        showOverlay("🧅 " + M7LPrivacyService.message, true);
        overlayBar.setProgress(M7LPrivacyService.progress);
        ui.postDelayed(this::waitForTor, 400);
    }

    private void applyProxy() {
        ProxyConfig cfg = new ProxyConfig.Builder()
            .addProxyRule("127.0.0.1:" + M7LPrivacyService.HTTP_PORT)
            .build();                                   // no bypass rules: everything goes through Tor
        ProxyController.getInstance().setProxyOverride(cfg, Runnable::run, () -> ui.post(() -> {
            proxyReady = true;
            hideOverlay();
            updateTorChip();
            go(pendingUrl);
        }));
    }

    // ------------------------------------------------------------------ WebView

    @SuppressLint("SetJavaScriptEnabled")
    private void setupWebView() {
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(jsOn);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(false);
        s.setGeolocationEnabled(false);
        s.setSaveFormData(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setSupportMultipleWindows(false);
        s.setJavaScriptCanOpenWindowsAutomatically(false);
        s.setMediaPlaybackRequiresUserGesture(true);
        s.setUserAgentString(TOR_UA);
        s.setBuiltInZoomControls(true);
        s.setDisplayZoomControls(false);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        if (Build.VERSION.SDK_INT >= 26) s.setSafeBrowsingEnabled(false);   // Safe Browsing would contact Google directly
        web.setBackgroundColor(BG);

        CookieManager cm = CookieManager.getInstance();
        cm.setAcceptCookie(true);
        cm.setAcceptThirdPartyCookies(web, false);

        if (WebViewFeature.isFeatureSupported(WebViewFeature.DOCUMENT_START_SCRIPT)) {
            WebViewCompat.addDocumentStartJavaScript(web, NO_WEBRTC, Collections.singleton("*"));
        }

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest req) {
                String u = req.getUrl().toString();
                String sc = req.getUrl().getScheme();
                if ("http".equals(sc) || "https".equals(sc)) return false;
                toast(t("Blocked link outside the browser: ", "تم حظر رابط خارج المتصفح: ") + sc);
                return true;    // intent:, market:, tel: etc. would leave Tor
            }

            @Override
            public void onPageStarted(WebView v, String url, Bitmap favicon) {
                v.evaluateJavascript(NO_WEBRTC, null);
                if (!url.startsWith("data:") && !url.startsWith("about:")) address.setText(url);
                updateTorChip();
            }

            @Override
            public void onPageFinished(WebView v, String url) {
                v.evaluateJavascript(NO_WEBRTC, null);
                loadBar.setVisibility(View.INVISIBLE);
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onProgressChanged(WebView v, int p) {
                loadBar.setVisibility(p < 100 ? View.VISIBLE : View.INVISIBLE);
                loadBar.setProgress(p);
            }

            @Override
            public void onPermissionRequest(PermissionRequest request) {
                request.deny();     // camera / microphone / etc.
            }
        });
        web.setDownloadListener((url, ua, contentDisposition, mime, length) -> downloadThroughTor(url, contentDisposition, mime));
    }

    private void go(String input) {
        if (!proxyReady) { pendingUrl = input; return; }
        String u = input.trim();
        if (u.isEmpty() || HOME.equals(u)) { showHome(); return; }
        if (!u.contains("://")) {
            boolean looksLikeHost = !u.contains(" ") && u.contains(".");
            u = looksLikeHost ? (u.endsWith(".onion") || u.contains(".onion/") ? "http://" : "https://") + u
                : "https://html.duckduckgo.com/html/?q=" + enc(u);
        }
        web.loadUrl(u);
    }

    private void showHome() {
        address.setText("");
        String q = "https://html.duckduckgo.com/html/";
        String html = "<!doctype html><html><head><meta name=viewport content='width=device-width,initial-scale=1'>" +
            "<style>body{background:#0E1218;color:#F2F4F8;font-family:sans-serif;margin:0;padding:28px 18px;text-align:center}" +
            "h1{font-size:30px;letter-spacing:4px;margin:18px 0 4px;background:linear-gradient(90deg,#E53945,#8B5CF6,#22E3D2);-webkit-background-clip:text;color:transparent}" +
            ".s{color:#8A93A6;font-size:13px;margin-bottom:22px}" +
            "form{display:flex;gap:8px;margin:0 auto 22px;max-width:520px}" +
            "input{flex:1;padding:14px 16px;border-radius:24px;border:1px solid #2A3140;background:#181D26;color:#fff;font-size:16px}" +
            "button{padding:0 18px;border:0;border-radius:24px;background:linear-gradient(90deg,#8B5CF6,#E53945);color:#fff;font-weight:bold}" +
            ".g{display:grid;grid-template-columns:1fr 1fr;gap:10px;max-width:520px;margin:auto}" +
            "a{display:block;padding:14px;border-radius:16px;background:#181D26;border:1px solid #2A3140;color:#F2F4F8;text-decoration:none;font-size:14px}" +
            "a small{display:block;color:#8A93A6;font-size:11px;margin-top:4px}.b{margin-top:24px;color:#22C55E;font-size:13px}</style></head><body>" +
            "<div style='font-size:52px'>🧅</div><h1>M7L TOR</h1><div class=s>Private browsing through the Tor network</div>" +
            "<form action='" + q + "' method=get><input name=q placeholder='Search privately…' autofocus><button>Go</button></form>" +
            "<div class=g>" +
            "<a href='https://check.torproject.org/'>✔ Check Tor<small>Am I using Tor?</small></a>" +
            "<a href='https://duckduckgogg42xjoc72x3sjasowoarfbgcmvfimaftt6twagswzczad.onion/'>🦆 DuckDuckGo .onion<small>Search inside Tor</small></a>" +
            "<a href='https://html.duckduckgo.com/html/'>🔍 DuckDuckGo<small>Private search</small></a>" +
            "<a href='https://www.wikipedia.org/'>📚 Wikipedia<small>Free encyclopedia</small></a>" +
            "<a href='https://www.bbcweb3hytmzhn5d532owbu6oqadra5z3ar726vq5kgwwn6aucdccrad.onion/'>📰 BBC .onion<small>News over Tor</small></a>" +
            "<a href='https://api.ipify.org/'>🌐 My IP<small>What sites see</small></a>" +
            "</div><div class=b>🛡 WebRTC blocked • no 3rd-party cookies • wiped on exit</div></body></html>";
        web.loadDataWithBaseURL("https://m7l.home/", html, "text/html", "UTF-8", null);
    }

    // ------------------------------------------------------------------ UI

    private View buildTopBar() {
        LinearLayout bar = new LinearLayout(this);
        bar.setOrientation(LinearLayout.HORIZONTAL);
        bar.setGravity(Gravity.CENTER_VERTICAL);
        bar.setBackgroundColor(BAR);
        bar.setPadding(dp(6), dp(8), dp(6), dp(8));

        bar.addView(iconBtn("✕", v -> finish()));
        bar.addView(iconBtn("‹", v -> { if (web.canGoBack()) web.goBack(); }));
        bar.addView(iconBtn("⌂", v -> go(HOME)));

        address = new EditText(this);
        address.setHint(t("Search or type a URL / .onion", "ابحث أو اكتب رابط / .onion"));
        address.setHintTextColor(SUB);
        address.setTextColor(TEXT);
        address.setTextSize(14);
        address.setSingleLine(true);
        address.setSelectAllOnFocus(true);
        address.setInputType(InputType.TYPE_TEXT_VARIATION_URI | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        address.setImeOptions(EditorInfo.IME_ACTION_GO);
        address.setPadding(dp(14), dp(8), dp(14), dp(8));
        address.setBackground(round(CARD, dp(18), STROKE));
        address.setOnEditorActionListener((v, a, e) -> {
            go(address.getText().toString());
            ((InputMethodManager) getSystemService(INPUT_METHOD_SERVICE)).hideSoftInputFromWindow(address.getWindowToken(), 0);
            web.requestFocus();
            return true;
        });
        LinearLayout.LayoutParams alp = new LinearLayout.LayoutParams(0, -2, 1f);
        alp.leftMargin = dp(4);
        alp.rightMargin = dp(4);
        bar.addView(address, alp);

        torChip = new TextView(this);
        torChip.setText("🧅");
        torChip.setTextSize(16);
        torChip.setGravity(Gravity.CENTER);
        torChip.setPadding(dp(8), dp(6), dp(8), dp(6));
        torChip.setOnClickListener(this::showMenu);
        bar.addView(torChip);
        bar.addView(iconBtn("⋮", this::showMenu));
        return bar;
    }

    private void showMenu(View anchor) {
        PopupMenu m = new PopupMenu(this, anchor);
        m.getMenu().add(0, 1, 0, "🔄 " + t("New identity (new IP)", "هوية جديدة (IP جديد)"));
        m.getMenu().add(0, 2, 0, "⟳ " + t("Reload", "تحديث الصفحة"));
        m.getMenu().add(0, 3, 0, (jsOn ? "🚫 " + t("Turn JavaScript OFF (safer)", "إيقاف JavaScript (أأمن)") : "✅ " + t("Turn JavaScript ON", "تشغيل JavaScript")));
        m.getMenu().add(0, 4, 0, "🧹 " + t("Clear all data now", "مسح كل البيانات الآن"));
        m.getMenu().add(0, 5, 0, "ℹ " + t("Tor IP: ", "IP الـ Tor: ") + (M7LPrivacyService.torIp.isEmpty() ? "…" : M7LPrivacyService.torIp)
            + (M7LPrivacyService.torCountry.isEmpty() ? "" : " • " + M7LPrivacyService.torCountry));
        m.setOnMenuItemClickListener(item -> {
            switch (item.getItemId()) {
                case 1:
                    startService(new Intent(this, M7LPrivacyService.class).setAction(M7LPrivacyService.ACTION_NEWNYM));
                    wipeEverything();
                    toast(t("New identity — cookies cleared, reloading…", "هوية جديدة — تم مسح الكوكيز، جاري التحديث…"));
                    ui.postDelayed(() -> web.reload(), 3500);
                    break;
                case 2: web.reload(); break;
                case 3:
                    jsOn = !jsOn;
                    web.getSettings().setJavaScriptEnabled(jsOn);
                    web.reload();
                    toast(jsOn ? "JavaScript ON" : "JavaScript OFF");
                    break;
                case 4: wipeEverything(); toast(t("All browsing data cleared", "تم مسح كل بيانات التصفح")); go(HOME); break;
            }
            return true;
        });
        m.show();
    }

    private void updateTorChip() {
        boolean on = "on".equals(M7LPrivacyService.state);
        torChip.setBackground(round(on ? Color.parseColor("#1B2A22") : Color.parseColor("#2A1A1E"), dp(14), on ? GREEN : RED));
    }

    private View buildOverlay() {
        overlay = new FrameLayout(this);
        overlay.setBackgroundColor(BG);
        overlay.setClickable(true);
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setGravity(Gravity.CENTER);
        box.setPadding(dp(30), dp(30), dp(30), dp(30));
        TextView onion = new TextView(this);
        onion.setText("🧅");
        onion.setTextSize(56);
        onion.setGravity(Gravity.CENTER);
        box.addView(onion);
        overlayText = new TextView(this);
        overlayText.setTextColor(TEXT);
        overlayText.setTextSize(15);
        overlayText.setGravity(Gravity.CENTER);
        overlayText.setPadding(0, dp(16), 0, dp(16));
        box.addView(overlayText);
        overlayBar = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        overlayBar.setMax(100);
        overlayBar.setProgressTintList(android.content.res.ColorStateList.valueOf(PURPLE));
        box.addView(overlayBar, new LinearLayout.LayoutParams(dp(220), dp(8)));
        overlay.addView(box, new FrameLayout.LayoutParams(-1, -1, Gravity.CENTER));
        return overlay;
    }

    private void showOverlay(String text, boolean progress) {
        overlay.setVisibility(View.VISIBLE);
        overlayText.setText(text);
        overlayBar.setVisibility(progress ? View.VISIBLE : View.GONE);
    }

    private void hideOverlay() {
        overlay.animate().alpha(0f).setDuration(250).withEndAction(() -> { overlay.setVisibility(View.GONE); overlay.setAlpha(1f); }).start();
    }

    private TextView iconBtn(String s, View.OnClickListener l) {
        TextView b = new TextView(this);
        b.setText(s);
        b.setTextSize(20);
        b.setTextColor(TEXT);
        b.setTypeface(Typeface.DEFAULT_BOLD);
        b.setGravity(Gravity.CENTER);
        b.setPadding(dp(10), dp(4), dp(10), dp(4));
        b.setOnClickListener(l);
        return b;
    }

    // ------------------------------------------------------------------ privacy helpers

    private void wipeEverything() {
        try {
            CookieManager.getInstance().removeAllCookies(null);
            CookieManager.getInstance().flush();
            WebStorage.getInstance().deleteAllData();
            if (web != null) {
                web.clearCache(true);
                web.clearHistory();
                web.clearFormData();
            }
        } catch (Exception ignored) {}
    }

    /** Downloads go through Tor as well (Android's DownloadManager would use the real IP). */
    private void downloadThroughTor(String url, String contentDisposition, String mime) {
        String name = URLUtil.guessFileName(url, contentDisposition, mime);
        toast("⬇ " + name);
        new Thread(() -> {
            try {
                File dir = new File(M7LFx.SAVE_ROOT, "Browser");
                if (!(dir.isDirectory() || dir.mkdirs()) || !dir.canWrite()) dir = new File(getFilesDir().getParentFile(), "files/home/M7L TERMUX");
                dir.mkdirs();
                File out = new File(dir, name);
                Proxy p = new Proxy(Proxy.Type.HTTP, new InetSocketAddress("127.0.0.1", M7LPrivacyService.HTTP_PORT));
                HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection(p);
                c.setRequestProperty("User-Agent", TOR_UA);
                String ck = CookieManager.getInstance().getCookie(url);
                if (ck != null) c.setRequestProperty("Cookie", ck);
                c.setConnectTimeout(30000);
                c.setReadTimeout(60000);
                long total = c.getContentLength(), done = 0, last = 0;
                try (InputStream in = c.getInputStream(); FileOutputStream o = new FileOutputStream(out)) {
                    byte[] b = new byte[32768];
                    int n;
                    while ((n = in.read(b)) != -1) {
                        o.write(b, 0, n);
                        done += n;
                        if (total > 0 && System.currentTimeMillis() - last > 1500) {
                            last = System.currentTimeMillis();
                            final int pct = (int) (done * 100 / total);
                            ui.post(() -> toast("⬇ " + name + "  " + pct + "%"));
                        }
                    }
                }
                final String path = out.getAbsolutePath();
                ui.post(() -> toast("✔ " + t("Saved: ", "تم الحفظ: ") + path));
            } catch (Exception e) {
                ui.post(() -> toast("✖ " + t("Download failed: ", "فشل التنزيل: ") + e.getMessage()));
            }
        }).start();
    }

    // ------------------------------------------------------------------ small helpers

    private static String enc(String s) {
        try { return URLEncoder.encode(s, "UTF-8"); } catch (Exception e) { return s; }
    }

    private GradientDrawable round(int color, int radius, int stroke) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(radius);
        d.setStroke(dp(1.2f), stroke);
        return d;
    }

    private int dp(float v) { return (int) (v * getResources().getDisplayMetrics().density + 0.5f); }

    private void toast(String s) { Toast.makeText(this, s, Toast.LENGTH_SHORT).show(); }

    private String t(String en, String ar) {
        return "ar".equals(getSharedPreferences("m7l_prefs", MODE_PRIVATE).getString("lang", "en")) ? ar : en;
    }
}
