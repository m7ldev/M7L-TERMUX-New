package com.termux.app;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.AlertDialog;
import android.app.Dialog;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.ContentValues;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Matrix;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.media.MediaScannerConnection;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.os.Handler;
import android.os.Looper;
import android.os.Message;
import android.print.PrintAttributes;
import android.print.PrintManager;
import android.provider.MediaStore;
import android.provider.OpenableColumns;
import android.text.InputType;
import android.util.Base64;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.webkit.CookieManager;
import android.webkit.URLUtil;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.HorizontalScrollView;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;
import androidx.webkit.WebSettingsCompat;
import androidx.webkit.WebViewFeature;

import com.termux.shared.termux.TermuxConstants;
import com.termux.shared.termux.shell.command.environment.TermuxShellEnvironment;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * M7L reverse image search (OSINT → Website OSINT).
 *
 *  Photo:    gallery • camera • image link • share from any app • crop a part
 *  Search:   Google Lens / Bing / Yandex / TinEye, each in its own tab, or all at once; oldest copy first (TinEye)
 *  Analyse:  details & EXIF • GPS on the map • read text in the photo (Tesseract, Arabic + English)
 *  Results:  long-press any image → details, link, page, download, favourite, search with it • download all
 *  Keep:     history • favourites • report (PDF / text) • save a copy without EXIF
 */
public class M7LImageSearchActivity extends AppCompatActivity {

    // ------------------------------------------------------------------ look (same palette as the tools pages)
    private static final int BG = Color.parseColor("#03070A");
    private static final int BAR = Color.parseColor("#07110E");
    private static final int CARD = Color.parseColor("#0A1613");
    private static final int CARD2 = Color.parseColor("#0F201B");
    private static final int STROKE = Color.parseColor("#1D3A31");
    private static final int TEXT = Color.parseColor("#D4FFEE");
    private static final int SUB = Color.parseColor("#5FA88A");
    private static final int AMBER = Color.parseColor("#FFB300");
    private static final int CYAN = Color.parseColor("#00E5FF");
    private static final int GREEN = Color.parseColor("#00FF9C");
    private static final int RED = Color.parseColor("#FF2E4D");
    private static final int PURPLE = Color.parseColor("#B46CFF");
    private static final int BLUE = Color.parseColor("#4D9CFF");

    private static final int REQ_PICK = 7101, REQ_CAMERA = 7103;
    private static final int REQ_PERM_SAVE = 7102, REQ_PERM_CAMERA = 7104;
    private static final String SAVE_DIR = "Images";
    private static final int HISTORY_MAX = 30;

    /** id, label, manual upload page */
    private static final String[][] ENGINES = {
        {"google", "Google Lens", "https://images.google.com/"},
        {"bing", "Bing", "https://www.bing.com/visualsearch"},
        {"yandex", "Yandex", "https://yandex.com/images/"},
        {"tineye", "TinEye", "https://tineye.com/"},
    };

    /**
     * Gives the results pages the app's look: page background transparent (the falling-code effect shows through),
     * grey cards → the app's card colour. Works on dark pages and on light pages shown darkened. Re-applied as results load.
     */
    private static final String THEME_JS =
        "(function(){try{if(window.__m7lDark)return;window.__m7lDark=1;" +
        "var BG='transparent',CARD='rgba(10, 22, 19, 0.82)';" +
        "var st=document.createElement('style');st.textContent=':root{color-scheme:dark}';(document.head||document.documentElement).appendChild(st);" +
        "function fix(el){try{if(el.__m7l)return;var c=getComputedStyle(el).backgroundColor;if(!c)return;" +
        "var m=c.match(/[\\d.]+/g);if(!m||m.length<3)return;if(m.length>3&&+m[3]<0.5)return;" +
        "var r=+m[0],g=+m[1],b=+m[2];if(Math.max(r,g,b)-Math.min(r,g,b)>28)return;var sum=r+g+b;" +
        "var to=null;if(sum<=110||sum>=735)to=BG;else if(sum<=230||sum>=560)to=CARD;" +
        "if(to){el.style.setProperty('background-color',to,'important');el.__m7l=1;}}catch(e){}}" +
        "function walk(root){if(!root||root.nodeType!==1)return;fix(root);var all=root.getElementsByTagName('*');" +
        "for(var i=0;i<all.length;i++){var t=all[i].tagName;if(t==='IMG'||t==='SVG'||t==='VIDEO'||t==='CANVAS'||t==='PATH')continue;fix(all[i]);}}" +
        "var d=document.documentElement;d.style.setProperty('background-color',BG,'important');" +
        "if(document.body)document.body.style.setProperty('background-color',BG,'important');" +
        "walk(document.body);var q=[],tm=0;" +
        "new MutationObserver(function(ms){for(var i=0;i<ms.length;i++)for(var j=0;j<ms[i].addedNodes.length;j++)q.push(ms[i].addedNodes[j]);" +
        "if(!tm)tm=setTimeout(function(){tm=0;var w=q;q=[];for(var k=0;k<w.length;k++)walk(w[k]);},250);})" +
        ".observe(document.documentElement,{childList:true,subtree:true});}catch(e){}})();";

    /** Every image on the page that is at least 120×120. */
    private static final String ALL_IMAGES_JS =
        "(function(){var s={},o=[];var im=document.images;for(var i=0;i<im.length;i++){var e=im[i];var u=e.currentSrc||e.src;" +
        "if(!u||s[u])continue;if((e.naturalWidth||0)<120||(e.naturalHeight||0)<120)continue;s[u]=1;o.push(u);}return o;})()";

    private boolean ar;
    private final Handler ui = new Handler(Looper.getMainLooper());
    private final ExecutorService io = Executors.newSingleThreadExecutor();
    private final ExecutorService net = Executors.newFixedThreadPool(4);

    // views
    private FrameLayout body;
    private ProgressBar bar;
    private TextView empty, info, title;
    private ImageView thumb;
    private LinearLayout chips;
    private TextView mapPill;
    private final Map<String, WebView> webs = new HashMap<>();
    private String engine = "google";

    // current photo
    private int session;
    private Uri imgUri;                    // handed to a page's own upload button
    private byte[] imgOriginal, imgUpload; // original file / upright JPEG ≤2000px
    private String imgName = "image.jpg", imgMime = "image/jpeg";
    private int imgW, imgH;
    private final List<String[]> exif = new ArrayList<>();
    private double imgLat, imgLon;
    private boolean hasGps;
    private String historyId;

    // per engine for the current photo
    private final Map<String, String> resultUrl = new HashMap<>();
    private final Map<String, String> state = new HashMap<>(); // "busy" | "ok" | "fail"
    private String tineyeHash;

    private ValueCallback<Uri[]> chooserCb;
    private Uri cameraUri;
    private Runnable afterWritePermission;
    private WebView printWeb;

    // ------------------------------------------------------------------ lifecycle

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        try {
            getWindow().setStatusBarColor(BAR);
            getWindow().setNavigationBarColor(BG);
        } catch (Exception ignored) {}
        ar = readLang();
        setContentView(M7LFx.wrap(this, buildUi()));   // same falling-code + scan-line effect as the other pages
        showWeb(null);
        handleShare(getIntent());
    }

    @Override
    protected void onNewIntent(Intent i) {
        super.onNewIntent(i);
        handleShare(i);
    }

    /** "Share → M7L image search" from the gallery, WhatsApp, Telegram… */
    private void handleShare(Intent i) {
        if (i == null || !Intent.ACTION_SEND.equals(i.getAction())) return;
        Uri u = null;
        try { u = i.getParcelableExtra(Intent.EXTRA_STREAM); } catch (Exception ignored) {}
        if (u != null) { loadPicked(u, true); return; }
        String txt = i.getStringExtra(Intent.EXTRA_TEXT);
        if (txt != null && txt.trim().startsWith("http")) searchWithUrl(txt.trim());
    }

    @Override
    protected void onDestroy() {
        io.shutdownNow();
        net.shutdownNow();
        for (WebView w : webs.values()) { try { w.destroy(); } catch (Exception ignored) {} }
        super.onDestroy();
    }

    @Override
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        WebView w = webs.get(engine);
        if (keyCode == KeyEvent.KEYCODE_BACK && w != null && w.getVisibility() == View.VISIBLE && w.canGoBack()) {
            w.goBack();
            return true;
        }
        return super.onKeyDown(keyCode, event);
    }

    private boolean readLang() {
        try {
            File f = new File(TermuxConstants.TERMUX_HOME_DIR_PATH + "/.m7l/lang");
            if (f.exists()) {
                InputStream in = new FileInputStream(f);
                String s = new String(readAll(in, 64), "UTF-8");
                in.close();
                return s.trim().toLowerCase(Locale.ROOT).startsWith("ar");
            }
        } catch (Exception ignored) {}
        try {
            return "ar".equals(getSharedPreferences("m7l_prefs", MODE_PRIVATE).getString("lang", ""))
                || Locale.getDefault().getLanguage().startsWith("ar");
        } catch (Exception e) { return false; }
    }

    private String t(String en, String a) { return ar ? a : en; }

    // ------------------------------------------------------------------ UI

    private View buildUi() {
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(Color.TRANSPARENT);

        // top bar
        LinearLayout top = new LinearLayout(this);
        top.setOrientation(LinearLayout.HORIZONTAL);
        top.setGravity(Gravity.CENTER_VERTICAL);
        top.setBackgroundColor(BAR);
        top.setPadding(dp(6), dp(8), dp(6), dp(8));
        TextView back = label("←", 22, TEXT, true);
        back.setPadding(dp(10), 0, dp(10), 0);
        back.setOnClickListener(v -> finish());
        top.addView(back);
        LinearLayout tt = new LinearLayout(this);
        tt.setOrientation(LinearLayout.VERTICAL);
        title = label(t("Reverse image search", "البحث العكسي بالصور"), 16, TEXT, true);
        title.setSingleLine(true);
        tt.addView(title);
        top.addView(tt, new LinearLayout.LayoutParams(0, -2, 1f));
        TextView hist = label("🕘", 19, TEXT, false);
        hist.setPadding(dp(10), 0, dp(6), 0);
        hist.setOnClickListener(v -> showHistory());
        top.addView(hist);
        TextView fav = label("⭐", 19, TEXT, false);
        fav.setPadding(dp(6), 0, dp(6), 0);
        fav.setOnClickListener(v -> showFavorites());
        top.addView(fav);
        TextView more = label("⋮", 22, TEXT, true);
        more.setPadding(dp(10), 0, dp(10), 0);
        more.setOnClickListener(v -> pageMenu());
        top.addView(more);
        root.addView(top);

        // photo card
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.HORIZONTAL);
        card.setGravity(Gravity.CENTER_VERTICAL);
        card.setPadding(dp(10), dp(10), dp(10), dp(10));
        card.setBackground(round(CARD, dp(12), STROKE));
        thumb = new ImageView(this);
        thumb.setScaleType(ImageView.ScaleType.CENTER_CROP);
        thumb.setBackground(round(CARD2, dp(8), STROKE));
        thumb.setOnClickListener(v -> { if (imgOriginal != null) showPickedDetails(); else pickSource(); });
        card.addView(thumb, new LinearLayout.LayoutParams(dp(56), dp(56)));
        info = label(t("No photo selected", "ما اخترت صورة"), 12.5f, SUB, false);
        info.setPadding(dp(10), 0, dp(8), 0);
        info.setMaxLines(3);
        info.setOnClickListener(v -> { if (imgOriginal != null) showPickedDetails(); else pickSource(); });
        card.addView(info, new LinearLayout.LayoutParams(0, -2, 1f));
        LinearLayout btns = new LinearLayout(this);
        btns.setOrientation(LinearLayout.VERTICAL);
        TextView pickBtn = pill("📷  " + t("Pick photo", "اختر صورة"), AMBER);
        pickBtn.setOnClickListener(v -> pickSource());
        btns.addView(pickBtn);
        TextView detBtn = pill("ℹ  " + t("Details", "التفاصيل"), CYAN);
        detBtn.setOnClickListener(v -> { if (need()) showPickedDetails(); });
        LinearLayout.LayoutParams dl = new LinearLayout.LayoutParams(-1, -2);
        dl.topMargin = dp(6);
        btns.addView(detBtn, dl);
        card.addView(btns);
        LinearLayout.LayoutParams cl = new LinearLayout.LayoutParams(-1, -2);
        cl.setMargins(dp(10), dp(10), dp(10), dp(4));
        root.addView(card, cl);

        // tools row
        LinearLayout tools = new LinearLayout(this);
        tools.setOrientation(LinearLayout.HORIZONTAL);
        tools.setPadding(dp(8), dp(4), dp(8), dp(2));
        tools.addView(toolPill("✂ " + t("Crop", "قص"), PURPLE, () -> { if (need()) cropDialog(); }));
        tools.addView(toolPill("🕰 " + t("Oldest copy", "أقدم ظهور"), BLUE, () -> { if (need()) oldestFirst(); }));
        mapPill = toolPill("📍 " + t("Map", "الخريطة"), GREEN, () -> { if (need()) openMap(); });
        tools.addView(mapPill);
        tools.addView(toolPill("🔤 " + t("Read text", "قراءة النص"), CYAN, () -> { if (need()) ocr(); }));
        tools.addView(toolPill("🧹 " + t("Remove EXIF", "إزالة EXIF"), AMBER, () -> { if (need()) cleanExif(); }));
        tools.addView(toolPill("📄 " + t("Report", "تقرير"), TEXT, () -> { if (need()) report(); }));
        root.addView(hscroll(tools));

        // engines row
        chips = new LinearLayout(this);
        chips.setOrientation(LinearLayout.HORIZONTAL);
        chips.setPadding(dp(8), dp(4), dp(8), dp(6));
        root.addView(hscroll(chips));
        renderChips();

        bar = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        bar.setMax(100);
        bar.setVisibility(View.GONE);
        try { bar.setProgressTintList(android.content.res.ColorStateList.valueOf(AMBER)); } catch (Exception ignored) {}
        root.addView(bar, new LinearLayout.LayoutParams(-1, dp(3)));

        body = new FrameLayout(this);
        empty = label("", 14, SUB, false);
        empty.setGravity(Gravity.CENTER);
        empty.setPadding(dp(28), dp(28), dp(28), dp(28));
        empty.setText(t("🖼\n\nPick a photo (gallery, camera or a link) — or share one to this app from any other app.\n\n" +
                "Then choose an engine, or ALL to search everywhere at once.\n\n" +
                "Long-press any image in the results for its link, details, page and download.",
            "🖼\n\nاختر صورة من المعرض أو الكاميرا أو برابط، أو شاركها لهذا التطبيق من أي تطبيق ثاني.\n\n" +
                "بعدها اختر محرك البحث، أو «الكل» عشان تبحث في كل المحركات مرة وحدة.\n\n" +
                "اضغط مطولاً على أي صورة في النتائج عشان تشوف رابطها وتفاصيلها وصفحتها وتنزّلها."));
        empty.setOnClickListener(v -> pickSource());
        body.addView(empty, new FrameLayout.LayoutParams(-1, -1));
        root.addView(body, new LinearLayout.LayoutParams(-1, 0, 1f));
        return root;
    }

    private HorizontalScrollView hscroll(View v) {
        HorizontalScrollView hs = new HorizontalScrollView(this);
        hs.setHorizontalScrollBarEnabled(false);
        hs.addView(v);
        return hs;
    }

    private TextView toolPill(String s, int color, Runnable r) {
        TextView v = label(s, 12.5f, color, true);
        v.setPadding(dp(12), dp(6), dp(12), dp(6));
        v.setBackground(round(CARD, dp(16), STROKE));
        v.setOnClickListener(x -> r.run());
        LinearLayout.LayoutParams l = new LinearLayout.LayoutParams(-2, -2);
        l.setMargins(dp(3), 0, dp(3), 0);
        v.setLayoutParams(l);
        return v;
    }

    private void renderChips() {
        chips.removeAllViews();
        boolean allOn = "all".equals(engine);
        TextView all = chip("⚡ " + t("ALL", "الكل"), allOn, GREEN);
        all.setOnClickListener(v -> { if (imgUpload == null) { pickSource(); return; } searchAll(); });
        chips.addView(all);
        for (String[] e : ENGINES) {
            String st = state.get(e[0]);
            String mark = "busy".equals(st) ? "  …" : "ok".equals(st) ? "  ✓" : "fail".equals(st) ? "  ✗" : "";
            TextView c = chip(e[1] + mark, e[0].equals(engine), AMBER);
            c.setOnClickListener(v -> selectEngine(e[0]));
            chips.addView(c);
        }
    }

    private TextView chip(String s, boolean on, int accent) {
        TextView c = label(s, 13, on ? BG : TEXT, true);
        c.setPadding(dp(14), dp(7), dp(14), dp(7));
        c.setBackground(round(on ? accent : CARD, dp(18), on ? accent : STROKE));
        LinearLayout.LayoutParams l = new LinearLayout.LayoutParams(-2, -2);
        l.setMargins(dp(3), 0, dp(3), 0);
        c.setLayoutParams(l);
        return c;
    }

    private void selectEngine(String id) {
        engine = id;
        title.setText(engineLabel(id));
        renderChips();
        if (imgUpload == null) { pickSource(); return; }
        showWeb(id);
        if (!resultUrl.containsKey(id) && !"busy".equals(state.get(id))) searchEngine(id);
    }

    private void showWeb(String id) {
        boolean any = id != null && webs.containsKey(id);
        empty.setVisibility(any ? View.GONE : View.VISIBLE);
        for (Map.Entry<String, WebView> e : webs.entrySet())
            e.getValue().setVisibility(e.getKey().equals(id) ? View.VISIBLE : View.INVISIBLE);
    }

    private boolean need() {
        if (imgUpload != null) return true;
        toast(t("Pick a photo first", "اختر صورة أول"));
        pickSource();
        return false;
    }

    // ------------------------------------------------------------------ WebViews (one per engine = tabs)

    private WebView web(String id) {
        WebView w = webs.get(id);
        if (w != null) return w;
        w = newWeb();
        webs.put(id, w);
        body.addView(w, 0, new FrameLayout.LayoutParams(-1, -1));
        return w;
    }

    private WebView current() { return webs.get(engine); }

    @SuppressLint("SetJavaScriptEnabled")
    private WebView newWeb() {
        WebView w = new WebView(this);
        WebSettings s = w.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        s.setBuiltInZoomControls(true);
        s.setDisplayZoomControls(false);
        s.setSupportMultipleWindows(false);
        s.setJavaScriptCanOpenWindowsAutomatically(false);
        s.setAllowFileAccess(false);
        s.setGeolocationEnabled(false);
        s.setMediaPlaybackRequiresUserGesture(true);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_COMPATIBILITY_MODE);
        try { CookieManager.getInstance().setAcceptCookie(true); CookieManager.getInstance().setAcceptThirdPartyCookies(w, true); } catch (Exception ignored) {}
        w.setBackgroundColor(Color.TRANSPARENT);
        try {
            if (WebViewFeature.isFeatureSupported(WebViewFeature.FORCE_DARK))
                WebSettingsCompat.setForceDark(s, WebSettingsCompat.FORCE_DARK_ON);
            if (WebViewFeature.isFeatureSupported(WebViewFeature.FORCE_DARK_STRATEGY))
                WebSettingsCompat.setForceDarkStrategy(s, WebSettingsCompat.DARK_STRATEGY_PREFER_WEB_THEME_OVER_USER_AGENT_DARKENING);
        } catch (Throwable ignored) {}

        w.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                String u = r.getUrl().toString();
                if (u.startsWith("http://") || u.startsWith("https://")) return false;
                try {
                    Intent i = u.startsWith("intent:") ? Intent.parseUri(u, Intent.URI_INTENT_SCHEME) : new Intent(Intent.ACTION_VIEW, Uri.parse(u));
                    String fb = i.getStringExtra("browser_fallback_url");
                    if (fb != null && fb.startsWith("http")) { v.loadUrl(fb); return true; }
                    startActivity(i);
                } catch (Exception ignored) {}
                return true;
            }
            @Override public void onPageCommitVisible(WebView v, String url) { v.evaluateJavascript(THEME_JS, null); }
            @Override public void onPageFinished(WebView v, String url) {
                if (v == current()) bar.setVisibility(View.GONE);
                v.evaluateJavascript(THEME_JS, null);
            }
        });
        w.setWebChromeClient(new WebChromeClient() {
            @Override public void onProgressChanged(WebView v, int p) {
                if (v != current()) return;
                bar.setVisibility(p >= 100 ? View.GONE : View.VISIBLE);
                bar.setProgress(p);
            }
            @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams params) {
                if (imgUri != null) { cb.onReceiveValue(new Uri[]{imgUri}); return true; }
                chooserCb = cb;
                pickGallery();
                return true;
            }
        });
        w.setDownloadListener((url, ua, cd, mime, len) -> downloadUrl(url, URLUtil.guessFileName(url, cd, mime), null));
        final WebView fw = w;
        w.setOnLongClickListener(v -> {
            WebView.HitTestResult h = fw.getHitTestResult();
            if (h == null) return false;
            int type = h.getType();
            String extra = h.getExtra();
            if (type == WebView.HitTestResult.IMAGE_TYPE) { imageMenu(fw, extra, null); return true; }
            if (type == WebView.HitTestResult.SRC_IMAGE_ANCHOR_TYPE) {
                Message m = new Handler(Looper.getMainLooper(), msg -> {
                    String href = msg.getData().getString("url");
                    String src = msg.getData().getString("src");
                    imageMenu(fw, src != null && !src.isEmpty() ? src : extra, href);
                    return true;
                }).obtainMessage();
                fw.requestFocusNodeHref(m);
                return true;
            }
            if (type == WebView.HitTestResult.SRC_ANCHOR_TYPE && extra != null) { linkMenu(fw, extra); return true; }
            return false;
        });
        return w;
    }

    // ------------------------------------------------------------------ getting a photo

    private void pickSource() {
        String[] items = {
            "🖼  " + t("From gallery / files", "من المعرض أو الملفات"),
            "📸  " + t("Take a photo with the camera", "التقاط صورة بالكاميرا"),
            "🔗  " + t("From an image link", "من رابط صورة"),
            "🕘  " + t("From history", "من السجل"),
        };
        new M7LFx.Dlg(this).setTitle(t("Pick a photo", "اختر صورة")).setItems(items, (d, w) -> {
            if (w == 0) pickGallery();
            else if (w == 1) camera();
            else if (w == 2) urlDialog();
            else showHistory();
        }).show();
    }

    private void pickGallery() {
        Intent i = new Intent(Intent.ACTION_GET_CONTENT);
        i.setType("image/*");
        i.addCategory(Intent.CATEGORY_OPENABLE);
        try {
            startActivityForResult(Intent.createChooser(i, t("Pick a photo", "اختر صورة")), REQ_PICK);
        } catch (Exception e) {
            try { startActivityForResult(new Intent(Intent.ACTION_PICK, MediaStore.Images.Media.EXTERNAL_CONTENT_URI), REQ_PICK); }
            catch (Exception e2) { toast(t("No gallery app found", "ما في تطبيق معرض صور")); cancelChooser(); }
        }
    }

    private void cancelChooser() {
        if (chooserCb != null) { chooserCb.onReceiveValue(null); chooserCb = null; }
    }

    private void camera() {
        if (Build.VERSION.SDK_INT < 29 && checkSelfPermission(Manifest.permission.WRITE_EXTERNAL_STORAGE) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{Manifest.permission.WRITE_EXTERNAL_STORAGE}, REQ_PERM_CAMERA);
            return;
        }
        try {
            ContentValues v = new ContentValues();
            v.put(MediaStore.MediaColumns.DISPLAY_NAME, "M7L_cam_" + stamp() + ".jpg");
            v.put(MediaStore.MediaColumns.MIME_TYPE, "image/jpeg");
            if (Build.VERSION.SDK_INT >= 29) v.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + "/M7L TERMUX/Camera");
            cameraUri = getContentResolver().insert(Build.VERSION.SDK_INT >= 29 ? MediaStore.Downloads.EXTERNAL_CONTENT_URI : MediaStore.Images.Media.EXTERNAL_CONTENT_URI, v);   // Images only allows DCIM / Pictures
            Intent i = new Intent(MediaStore.ACTION_IMAGE_CAPTURE);
            i.putExtra(MediaStore.EXTRA_OUTPUT, cameraUri);
            i.addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION | Intent.FLAG_GRANT_READ_URI_PERMISSION);
            startActivityForResult(i, REQ_CAMERA);
        } catch (Exception e) {
            toast(t("No camera app found", "ما في تطبيق كاميرا"));
        }
    }

    private void urlDialog() {
        EditText et = new EditText(this);
        et.setHint("https://…/image.jpg");
        et.setSingleLine(true);
        et.setInputType(InputType.TYPE_TEXT_VARIATION_URI);
        et.setTextColor(TEXT);
        et.setHintTextColor(SUB);
        try {
            ClipboardManager cm = (ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
            if (cm.hasPrimaryClip()) {
                CharSequence c = cm.getPrimaryClip().getItemAt(0).getText();
                if (c != null && c.toString().trim().startsWith("http")) et.setText(c.toString().trim());
            }
        } catch (Exception ignored) {}
        FrameLayout f = new FrameLayout(this);
        f.setPadding(dp(20), dp(8), dp(20), 0);
        f.addView(et);
        new M7LFx.Dlg(this).setTitle(t("Search by image link", "البحث برابط صورة")).setView(f)
            .setPositiveButton(t("Search", "ابحث"), (d, w) -> {
                String u = et.getText().toString().trim();
                if (u.startsWith("http")) searchWithUrl(u); else toast(t("Enter a link that starts with http", "اكتب رابط يبدأ بـ http"));
            })
            .setNegativeButton(t("Cancel", "إلغاء"), null).show();
    }

    @Override
    protected void onActivityResult(int req, int res, Intent data) {
        super.onActivityResult(req, res, data);
        if (req == REQ_PICK) {
            Uri u = res == RESULT_OK && data != null ? data.getData() : null;
            if (chooserCb != null) {
                ValueCallback<Uri[]> cb = chooserCb;
                chooserCb = null;
                cb.onReceiveValue(u == null ? null : new Uri[]{u});
            }
            if (u != null) loadPicked(u, true);
        } else if (req == REQ_CAMERA) {
            Uri u = cameraUri;
            cameraUri = null;
            if (u == null) return;
            if (res == RESULT_OK) loadPicked(u, true);
            else { try { getContentResolver().delete(u, null, null); } catch (Exception ignored) {} }
        }
    }

    private void loadPicked(Uri u, boolean thenSearch) {
        info.setText(t("Reading photo…", "جاري قراءة الصورة…"));
        io.execute(() -> {
            try {
                InputStream in = getContentResolver().openInputStream(u);
                if (in == null) throw new Exception("open failed");
                byte[] bytes = readAll(in, 60 * 1024 * 1024);
                in.close();
                setImage(u, bytes, queryName(u), getContentResolver().getType(u), true);
                ui.post(() -> { photoChanged(); if (thenSearch) searchDefault(); });
            } catch (Exception e) {
                ui.post(() -> { info.setText(t("Could not read this photo", "ما قدرت أقرأ الصورة")); toast(String.valueOf(e.getMessage())); });
            }
        });
    }

    private void searchWithUrl(String src) {
        toast(t("Getting the image…", "جاري جلب الصورة…"));
        WebView cw = current();
        final String ref = cw != null ? cw.getUrl() : null;
        io.execute(() -> {
            try {
                Fetched f = fetch(src, ref, 30 * 1024 * 1024);
                String n = src.startsWith("data:") ? "image." + ext(f.mime, src) : URLUtil.guessFileName(src, f.disposition, f.mime);
                if (n == null || !n.contains(".")) n = "image." + ext(f.mime, src);
                setImage(null, f.bytes, n, f.mime, true);
                ui.post(() -> { photoChanged(); searchDefault(); });
            } catch (Exception e) {
                ui.post(() -> toast(t("Could not get this image: ", "ما قدرت أجيب الصورة: ") + e.getMessage()));
            }
        });
    }

    /**
     * Background thread. Keeps the original, prepares an upright JPEG ≤2000px for uploading,
     * reads EXIF (date, camera, GPS…), and records the photo in the history.
     */
    private void setImage(Uri u, byte[] bytes, String name, String mime, boolean addHistory) throws Exception {
        BitmapFactory.Options o = new BitmapFactory.Options();
        o.inJustDecodeBounds = true;
        BitmapFactory.decodeByteArray(bytes, 0, bytes.length, o);
        if (o.outWidth <= 0) throw new Exception(t("Not an image", "الملف مو صورة"));
        if (mime == null || mime.isEmpty() || !mime.startsWith("image/")) mime = o.outMimeType != null ? o.outMimeType : "image/jpeg";
        int deg = orientation(bytes);
        boolean webSafe = mime.equals("image/jpeg") || mime.equals("image/png") || mime.equals("image/webp");
        byte[] up = bytes;
        if (deg != 0 || !webSafe || Math.max(o.outWidth, o.outHeight) > 2000 || bytes.length > 4 * 1024 * 1024) {
            Bitmap bm = decodeOriented(bytes, 2000);
            if (bm != null) { up = jpeg(bm, 90); bm.recycle(); }
        }
        List<String[]> ex = readExif(bytes);
        double[] gps = readGps(bytes);

        File cur = new File(getCacheDir(), "m7l_current.jpg");
        try (FileOutputStream fo = new FileOutputStream(cur)) { fo.write(up); }

        session++;
        imgUri = u != null ? u : Uri.fromFile(cur);
        imgOriginal = bytes;
        imgUpload = up;
        imgName = name != null && !name.isEmpty() ? name : "image.jpg";
        imgMime = mime;
        boolean swap = deg == 90 || deg == 270;
        imgW = swap ? o.outHeight : o.outWidth;
        imgH = swap ? o.outWidth : o.outHeight;
        exif.clear();
        exif.addAll(ex);
        hasGps = gps != null;
        if (hasGps) { imgLat = gps[0]; imgLon = gps[1]; }
        resultUrl.clear();
        state.clear();
        tineyeHash = null;
        historyId = addHistory ? historyAdd() : historyId;
    }

    /** UI thread, after setImage. */
    private void photoChanged() {
        if (imgOriginal == null) return;
        try {
            Bitmap tb = decodeOriented(imgUpload, 240);
            if (tb != null) thumb.setImageBitmap(tb);
        } catch (Exception ignored) {}
        info.setText(imgName + "\n" + imgW + " × " + imgH + "  •  " + human(imgOriginal.length) + "  •  " + shortMime(imgMime)
            + (hasGps ? "  •  📍GPS" : ""));
        info.setTextColor(TEXT);
        mapPill.setAlpha(hasGps ? 1f : 0.45f);
        for (WebView w : webs.values()) w.loadUrl("about:blank");
        renderChips();
    }

    private String queryName(Uri u) {
        try (Cursor c = getContentResolver().query(u, new String[]{OpenableColumns.DISPLAY_NAME}, null, null, null)) {
            if (c != null && c.moveToFirst()) return c.getString(0);
        } catch (Exception ignored) {}
        String p = u.getLastPathSegment();
        return p != null ? p : "image.jpg";
    }

    // ------------------------------------------------------------------ searching

    private static String engineLabel(String id) {
        if ("all".equals(id)) return "ALL";
        for (String[] e : ENGINES) if (e[0].equals(id)) return e[1];
        return id;
    }

    private static String enginePage(String id) {
        for (String[] e : ENGINES) if (e[0].equals(id)) return e[2];
        return ENGINES[0][2];
    }

    private void searchDefault() {
        if ("all".equals(engine)) searchAll();
        else { showWeb(engine); searchEngine(engine); }
    }

    private void searchAll() {
        engine = "all";
        for (String[] e : ENGINES) searchEngine(e[0]);
        engine = ENGINES[0][0];
        title.setText(t("All engines", "كل المحركات"));
        showWeb(engine);
        renderChips();
        toast(t("Searching all 4 engines — switch between them with the tabs", "جاري البحث في الـ 4 محركات، وتنقّل بينها من الأزرار"));
    }

    private void searchEngine(String id) {
        if (imgUpload == null) { pickSource(); return; }
        WebView w = web(id);
        state.put(id, "busy");
        renderChips();
        if (id.equals(engine)) { showWeb(id); bar.setVisibility(View.VISIBLE); bar.setProgress(15); title.setText(engineLabel(id)); }
        final int s = session;
        final byte[] data = imgUpload;
        final String ua = WebSettings.getDefaultUserAgent(this);
        net.execute(() -> {
            String url = null;
            try {
                switch (id) {
                    case "google": url = uploadGoogle(data, ua); break;
                    case "bing": url = uploadBing(data, ua); break;
                    case "yandex": url = uploadYandex(data, ua); break;
                    case "tineye": url = uploadTinEye(data, ua, false); break;
                }
            } catch (Exception ignored) {}
            final String result = url;
            ui.post(() -> {
                if (s != session || isFinishing()) return;
                if (result != null) {
                    state.put(id, "ok");
                    resultUrl.put(id, result);
                    w.loadUrl(result);
                    historyUpdate();
                } else {
                    // the engine's own upload page; the photo goes to its file picker automatically
                    state.put(id, "fail");
                    w.loadUrl(enginePage(id));
                    if (id.equals(engine)) toast(engineLabel(id) + ": " + t("tap the camera / upload button on the page — your photo is attached automatically",
                        "اضغط زر الكاميرا أو الرفع في الصفحة، والصورة بتنضاف تلقائياً"));
                }
                renderChips();
            });
        });
    }

    /** TinEye sorted by first-seen date: where the photo appeared first. */
    private void oldestFirst() {
        engine = "tineye";
        title.setText(t("TinEye • oldest first", "TinEye • الأقدم أولاً"));
        renderChips();
        WebView w = web("tineye");
        showWeb("tineye");
        if (tineyeHash != null) { w.loadUrl(tineyeUrl(tineyeHash, true)); return; }
        state.put("tineye", "busy");
        renderChips();
        bar.setVisibility(View.VISIBLE);
        final int s = session;
        final byte[] data = imgUpload;
        final String ua = WebSettings.getDefaultUserAgent(this);
        net.execute(() -> {
            String url = null;
            try { url = uploadTinEye(data, ua, true); } catch (Exception ignored) {}
            final String r = url;
            ui.post(() -> {
                if (s != session) return;
                state.put("tineye", r != null ? "ok" : "fail");
                if (r != null) { resultUrl.put("tineye", r); w.loadUrl(r); historyUpdate(); }
                else { w.loadUrl(enginePage("tineye")); toast(t("TinEye upload failed — use the upload button on the page, then sort by Oldest",
                    "فشل الرفع لـ TinEye، استخدم زر الرفع في الصفحة وبعدها رتّب حسب الأقدم")); }
                renderChips();
            });
        });
        toast(t("TinEye shows where this photo appeared first", "TinEye يوريك وين ظهرت الصورة أول مرة"));
    }

    private static String tineyeUrl(String hash, boolean oldest) {
        return "https://tineye.com/search/" + hash + (oldest ? "?sort=crawl_date&order=asc" : "?sort=score&order=desc");
    }

    private String uploadGoogle(byte[] img, String ua) throws Exception {
        String u = "https://lens.google.com/v3/upload?hl=" + (ar ? "ar" : "en") + "&re=df&st=" + System.currentTimeMillis() + "&ep=gsbubb";
        Resp r = multipart(u, "encoded_image", "image.jpg", "image/jpeg", img, null, ua, "https://lens.google.com/");
        if (r.location != null) return absolute(u, r.location);
        if (r.code == 200 && r.finalUrl != null && r.finalUrl.contains("lens.google.com/search")) return r.finalUrl;
        return null;
    }

    private String uploadBing(byte[] img, String ua) throws Exception {
        String u = "https://www.bing.com/images/search?view=detailv2&iss=sbiupload&FORM=SBIHMP";
        String[][] extra = {{"imageBin", Base64.encodeToString(img, Base64.NO_WRAP)}};
        Resp r = multipart(u, null, null, null, null, extra, ua, "https://www.bing.com/visualsearch");
        if (r.location != null && (r.location.contains("insightsToken") || r.location.contains("/images/search"))) return absolute(u, r.location);
        return null;
    }

    private String uploadYandex(byte[] img, String ua) throws Exception {
        String req = java.net.URLEncoder.encode("{\"blocks\":[{\"block\":\"b-page_type_search-by-image__link\"}]}", "UTF-8");
        String u = "https://yandex.com/images/search?rpt=imageview&format=json&request=" + req;
        Resp r = multipart(u, "upfile", "image.jpg", "image/jpeg", img, null, ua, "https://yandex.com/images/");
        if (r.body == null) return null;
        JSONArray blocks = new JSONObject(r.body).optJSONArray("blocks");
        if (blocks == null || blocks.length() == 0) return null;
        JSONObject p = blocks.optJSONObject(0).optJSONObject("params");
        String q = p != null ? p.optString("url", "") : "";
        return q.isEmpty() ? null : "https://yandex.com/images/search?" + q;
    }

    private String uploadTinEye(byte[] img, String ua, boolean oldest) throws Exception {
        String u = "https://tineye.com/api/v1/result_json/?sort=" + (oldest ? "crawl_date&order=asc" : "score&order=desc");
        Resp r = multipart(u, "image", "image.jpg", "image/jpeg", img, null, ua, "https://tineye.com/");
        if (r.body == null) return null;
        String h = new JSONObject(r.body).optString("query_hash", "");
        if (h.isEmpty()) return null;
        tineyeHash = h;
        return tineyeUrl(h, oldest);
    }

    private static final class Resp { int code; String location, body, finalUrl; }

    private Resp multipart(String url, String field, String fileName, String mime, byte[] data, String[][] extra, String ua, String referer) throws Exception {
        String boundary = "----M7L" + Long.toHexString(System.nanoTime());
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setInstanceFollowRedirects(false);
        c.setConnectTimeout(20000);
        c.setReadTimeout(45000);
        c.setDoOutput(true);
        c.setRequestMethod("POST");
        c.setRequestProperty("User-Agent", ua);
        c.setRequestProperty("Accept", "text/html,application/json,*/*");
        c.setRequestProperty("Accept-Language", ar ? "ar,en;q=0.8" : "en-US,en;q=0.9");
        if (referer != null) c.setRequestProperty("Referer", referer);
        String ck = cookiesFor(url);
        if (ck != null) c.setRequestProperty("Cookie", ck);
        c.setRequestProperty("Content-Type", "multipart/form-data; boundary=" + boundary);
        try (OutputStream o = c.getOutputStream()) {
            if (extra != null) for (String[] kv : extra) {
                o.write(("--" + boundary + "\r\nContent-Disposition: form-data; name=\"" + kv[0] + "\"\r\n\r\n").getBytes("UTF-8"));
                o.write(kv[1].getBytes("UTF-8"));
                o.write("\r\n".getBytes("UTF-8"));
            }
            if (field != null && data != null) {
                o.write(("--" + boundary + "\r\nContent-Disposition: form-data; name=\"" + field + "\"; filename=\"" + fileName + "\"\r\n" +
                    "Content-Type: " + mime + "\r\n\r\n").getBytes("UTF-8"));
                o.write(data);
                o.write("\r\n".getBytes("UTF-8"));
            }
            o.write(("--" + boundary + "--\r\n").getBytes("UTF-8"));
        }
        Resp r = new Resp();
        r.code = c.getResponseCode();
        r.location = c.getHeaderField("Location");
        r.finalUrl = c.getURL().toString();
        storeCookies(url, c);
        if (r.location == null) {
            InputStream in = r.code >= 400 ? c.getErrorStream() : c.getInputStream();
            if (in != null) { r.body = new String(readAll(in, 4 * 1024 * 1024), "UTF-8"); in.close(); }
        }
        c.disconnect();
        return r;
    }

    private String cookiesFor(String url) {
        try { return CookieManager.getInstance().getCookie(url); } catch (Exception e) { return null; }
    }

    private void storeCookies(String url, HttpURLConnection c) {
        try {
            List<String> set = c.getHeaderFields().get("Set-Cookie");
            if (set == null) return;
            CookieManager cm = CookieManager.getInstance();
            for (String s : set) cm.setCookie(url, s);
        } catch (Exception ignored) {}
    }

    private static String absolute(String base, String loc) {
        try { return new URL(new URL(base), loc).toString(); } catch (Exception e) { return loc; }
    }

    // ------------------------------------------------------------------ menus

    private void pageMenu() {
        WebView w = current();
        String cur = w != null ? w.getUrl() : null;
        boolean page = cur != null && cur.startsWith("http");
        List<String> labels = new ArrayList<>();
        List<Runnable> acts = new ArrayList<>();
        labels.add("📷  " + t("Pick another photo", "اختيار صورة ثانية")); acts.add(this::pickSource);
        labels.add("🕘  " + t("History", "السجل")); acts.add(this::showHistory);
        labels.add("⭐  " + t("Favourites", "المفضلة")); acts.add(this::showFavorites);
        if (page) {
            labels.add("⬇  " + t("Download all images on this page", "تنزيل كل صور هذه الصفحة")); acts.add(this::downloadAll);
            labels.add("🔄  " + t("Reload", "إعادة تحميل")); acts.add(w::reload);
            labels.add("🔗  " + t("Copy page link", "نسخ رابط الصفحة")); acts.add(() -> copyLink(cur));
            labels.add("🌐  " + t("Open page in another browser", "فتح الصفحة في متصفح آخر")); acts.add(() -> openExternal(cur));
        }
        labels.add("📂  " + t("Where files are saved", "مكان حفظ الملفات")); acts.add(() ->
            toast("Download/M7L TERMUX/" + SAVE_DIR));
        new M7LFx.Dlg(this).setTitle(t("Options", "خيارات"))
            .setItems(labels.toArray(new String[0]), (d, i) -> acts.get(i).run()).show();
    }

    private void linkMenu(WebView w, String link) {
        String[] items = {
            "🌐  " + t("Open link", "فتح الرابط"),
            "🔗  " + t("Copy link", "نسخ الرابط"),
            "⭐  " + t("Add to favourites", "إضافة للمفضلة"),
            "↗  " + t("Open in another browser", "فتح في متصفح آخر"),
        };
        new M7LFx.Dlg(this).setTitle(shorten(link, 80)).setItems(items, (d, i) -> {
            if (i == 0) w.loadUrl(link);
            else if (i == 1) copyLink(link);
            else if (i == 2) favAdd(null, link, w.getTitle());
            else openExternal(link);
        }).show();
    }

    private void imageMenu(WebView w, String src, String pageLink) {
        if (src == null || src.isEmpty()) { if (pageLink != null) linkMenu(w, pageLink); return; }
        boolean hasPage = pageLink != null && !pageLink.isEmpty() && !pageLink.equals(src);
        boolean data = src.startsWith("data:");
        List<String> labels = new ArrayList<>();
        List<Runnable> acts = new ArrayList<>();
        labels.add("ℹ  " + t("Image details & links", "تفاصيل الصورة والروابط")); acts.add(() -> imageDetails(w, src, pageLink));
        labels.add("⬇  " + t("Download image", "تنزيل الصورة")); acts.add(() -> downloadUrl(src, null, w.getUrl()));
        if (hasPage) { labels.add("🌐  " + t("Open the page of this image", "فتح صفحة الصورة")); acts.add(() -> w.loadUrl(pageLink)); }
        if (!data) { labels.add("🔗  " + t("Copy image link", "نسخ رابط الصورة")); acts.add(() -> copyLink(src)); }
        if (hasPage) { labels.add("🔗  " + t("Copy page link", "نسخ رابط الصفحة")); acts.add(() -> copyLink(pageLink)); }
        labels.add("⭐  " + t("Add to favourites", "إضافة للمفضلة")); acts.add(() -> favAdd(src, pageLink, w.getTitle()));
        labels.add("🔁  " + t("Search with this image", "ابحث بهذه الصورة")); acts.add(() -> searchWithUrl(src));
        if (!data) { labels.add("🖼  " + t("Open image only", "فتح الصورة لحالها")); acts.add(() -> w.loadUrl(src)); }
        new M7LFx.Dlg(this).setTitle(t("Image", "صورة"))
            .setItems(labels.toArray(new String[0]), (d, i) -> acts.get(i).run()).show();
    }

    // ------------------------------------------------------------------ details

    private List<String[]> pickedRows() {
        List<String[]> rows = new ArrayList<>();
        rows.add(new String[]{t("Name", "الاسم"), imgName});
        rows.add(new String[]{t("Type", "النوع"), imgMime});
        rows.add(new String[]{t("File size", "حجم الملف"), human(imgOriginal.length)});
        rows.add(new String[]{t("Dimensions", "الأبعاد"), imgW + " × " + imgH + " px"});
        rows.add(new String[]{t("Megapixels", "ميغابكسل"), String.format(Locale.US, "%.1f MP", imgW * (double) imgH / 1e6)});
        rows.addAll(exif);
        rows.add(new String[]{t("GPS location", "موقع GPS"), hasGps ? String.format(Locale.US, "%.6f, %.6f", imgLat, imgLon)
            : t("none in this photo", "ما في موقع داخل الصورة")});
        return rows;
    }

    private String rowsText(List<String[]> rows) {
        StringBuilder sb = new StringBuilder();
        for (String[] r : rows) if (r[1] != null && !r[1].trim().isEmpty()) sb.append(r[0]).append(": ").append(r[1].trim()).append("\n");
        return sb.toString().trim();
    }

    private void showPickedDetails() {
        LinearLayout box = vbox();
        for (String[] r : pickedRows()) if (r[1] != null && !r[1].trim().isEmpty()) box.addView(detailRow(r[0], r[1], false));
        final String txt = rowsText(pickedRows());
        M7LFx.Dlg d = new M7LFx.Dlg(this);
        d.setTitle(t("Photo details", "تفاصيل الصورة")).setView(scrollOf(box))
            .setPositiveButton(t("Copy", "نسخ"), (x, w) -> copyText(txt))
            .setNegativeButton(t("Close", "إغلاق"), null);
        if (hasGps) d.setNeutralButton("📍 " + t("Map", "الخريطة"), (x, w) -> openMap());
        d.show();
    }

    private void imageDetails(WebView w, String src, String pageLink) {
        toast(t("Reading image details…", "جاري قراءة تفاصيل الصورة…"));
        final String ref = w.getUrl();
        io.execute(() -> {
            List<String[]> rows = new ArrayList<>();   // {label, value, "link"?}
            String err = null;
            boolean hasPage = pageLink != null && !pageLink.isEmpty() && !pageLink.equals(src);
            if (!src.startsWith("data:")) {
                rows.add(new String[]{t("Image link", "رابط الصورة"), src, "link"});
                rows.add(new String[]{t("Website", "الموقع"), Uri.parse(src).getHost(), null});
            } else {
                rows.add(new String[]{t("Image link", "رابط الصورة"), t("embedded in the page (no separate link)", "مضمّنة في الصفحة (ما لها رابط منفصل)"), null});
            }
            if (hasPage) {
                rows.add(new String[]{t("Page link", "رابط الصفحة"), pageLink, "link"});
                rows.add(new String[]{t("Page website", "موقع الصفحة"), Uri.parse(pageLink).getHost(), null});
            }
            try {
                Fetched f = fetch(src, ref, 15 * 1024 * 1024);
                BitmapFactory.Options o = new BitmapFactory.Options();
                o.inJustDecodeBounds = true;
                BitmapFactory.decodeByteArray(f.bytes, 0, f.bytes.length, o);
                rows.add(new String[]{t("Type", "النوع"), f.mime != null ? f.mime : o.outMimeType, null});
                rows.add(new String[]{t("File size", "حجم الملف"), human(f.bytes.length), null});
                if (o.outWidth > 0) rows.add(new String[]{t("Dimensions", "الأبعاد"), o.outWidth + " × " + o.outHeight + " px", null});
                rows.add(new String[]{t("Last modified", "آخر تعديل"), f.lastModified, null});
                rows.add(new String[]{t("Server", "السيرفر"), f.server, null});
            } catch (Exception e) {
                err = t("Could not read more details: ", "ما قدرت أقرأ تفاصيل أكثر: ") + e.getMessage();
            }
            final String error = err;
            ui.post(() -> {
                if (isFinishing()) return;
                LinearLayout box = vbox();
                for (String[] r : rows) {
                    if (r[1] == null || r[1].trim().isEmpty()) continue;
                    box.addView(detailRow(r[0], r[1], r[2] != null));
                }
                if (error != null) box.addView(label(error, 12, RED, false));
                new M7LFx.Dlg(this).setTitle(t("Image details", "تفاصيل الصورة")).setView(scrollOf(box))
                    .setPositiveButton(t("Download", "تنزيل"), (d, x) -> downloadUrl(src, null, ref))
                    .setNeutralButton("⭐", (d, x) -> favAdd(src, pageLink, w.getTitle()))
                    .setNegativeButton(t("Close", "إغلاق"), null).show();
            });
        });
    }

    /** One detail line; links get their own copy button that copies only that link. */
    private View detailRow(String k, String v, boolean link) {
        LinearLayout r = new LinearLayout(this);
        r.setOrientation(LinearLayout.VERTICAL);
        r.setPadding(0, dp(6), 0, dp(6));
        r.addView(label(k, 11.5f, SUB, true));
        if (!link) {
            TextView tv = label(v, 13.5f, TEXT, false);
            tv.setTextIsSelectable(true);
            r.addView(tv);
            return r;
        }
        LinearLayout h = new LinearLayout(this);
        h.setOrientation(LinearLayout.HORIZONTAL);
        h.setGravity(Gravity.CENTER_VERTICAL);
        TextView tv = label(v, 12.5f, CYAN, false);
        tv.setMaxLines(3);
        tv.setEllipsize(android.text.TextUtils.TruncateAt.END);
        tv.setOnClickListener(x -> copyLink(v));
        h.addView(tv, new LinearLayout.LayoutParams(0, -2, 1f));
        TextView cp = pill("📋 " + t("Copy", "نسخ"), AMBER);
        cp.setOnClickListener(x -> copyLink(v));
        LinearLayout.LayoutParams l = new LinearLayout.LayoutParams(-2, -2);
        l.leftMargin = dp(8);
        h.addView(cp, l);
        r.addView(h);
        return r;
    }

    // ------------------------------------------------------------------ EXIF, GPS, orientation

    private static int orientation(byte[] b) {
        if (Build.VERSION.SDK_INT < 24) return 0;
        try {
            android.media.ExifInterface ex = new android.media.ExifInterface(new ByteArrayInputStream(b));
            switch (ex.getAttributeInt(android.media.ExifInterface.TAG_ORIENTATION, android.media.ExifInterface.ORIENTATION_NORMAL)) {
                case android.media.ExifInterface.ORIENTATION_ROTATE_90: return 90;
                case android.media.ExifInterface.ORIENTATION_ROTATE_180: return 180;
                case android.media.ExifInterface.ORIENTATION_ROTATE_270: return 270;
            }
        } catch (Exception ignored) {}
        return 0;
    }

    private List<String[]> readExif(byte[] b) {
        List<String[]> out = new ArrayList<>();
        if (Build.VERSION.SDK_INT < 24) return out;
        try {
            android.media.ExifInterface ex = new android.media.ExifInterface(new ByteArrayInputStream(b));
            String date = ex.getAttribute(android.media.ExifInterface.TAG_DATETIME_ORIGINAL);
            if (date == null) date = ex.getAttribute(android.media.ExifInterface.TAG_DATETIME);
            out.add(new String[]{t("Date taken", "تاريخ الالتقاط"), date});
            out.add(new String[]{t("Camera", "الكاميرا"), join(ex.getAttribute(android.media.ExifInterface.TAG_MAKE), ex.getAttribute(android.media.ExifInterface.TAG_MODEL))});
            out.add(new String[]{t("Software", "البرنامج"), ex.getAttribute(android.media.ExifInterface.TAG_SOFTWARE)});
            out.add(new String[]{t("Exposure", "التعريض"), ex.getAttribute(android.media.ExifInterface.TAG_EXPOSURE_TIME)});
            out.add(new String[]{"ISO", ex.getAttribute(android.media.ExifInterface.TAG_ISO_SPEED_RATINGS)});
            out.add(new String[]{t("Focal length", "البعد البؤري"), ex.getAttribute(android.media.ExifInterface.TAG_FOCAL_LENGTH)});
            out.add(new String[]{t("Altitude", "الارتفاع"), ex.getAttribute(android.media.ExifInterface.TAG_GPS_ALTITUDE)});
        } catch (Exception ignored) {}
        return out;
    }

    private static double[] readGps(byte[] b) {
        if (Build.VERSION.SDK_INT < 24) return null;
        try {
            android.media.ExifInterface ex = new android.media.ExifInterface(new ByteArrayInputStream(b));
            float[] ll = new float[2];
            if (ex.getLatLong(ll) && !(ll[0] == 0 && ll[1] == 0)) return new double[]{ll[0], ll[1]};
        } catch (Exception ignored) {}
        return null;
    }

    /** Decodes, scales to ≤max px and turns the picture upright. */
    private static Bitmap decodeOriented(byte[] bytes, int max) {
        BitmapFactory.Options o = new BitmapFactory.Options();
        o.inJustDecodeBounds = true;
        BitmapFactory.decodeByteArray(bytes, 0, bytes.length, o);
        int big = Math.max(o.outWidth, o.outHeight);
        int sample = 1;
        while (big / (sample * 2) >= max) sample *= 2;
        BitmapFactory.Options d = new BitmapFactory.Options();
        d.inSampleSize = sample;
        Bitmap bm = BitmapFactory.decodeByteArray(bytes, 0, bytes.length, d);
        if (bm == null) return null;
        int deg = orientation(bytes);
        int m2 = Math.max(bm.getWidth(), bm.getHeight());
        float k = m2 > max ? (float) max / m2 : 1f;
        if (deg == 0 && k == 1f) return bm;
        Matrix mx = new Matrix();
        if (k != 1f) mx.postScale(k, k);
        if (deg != 0) mx.postRotate(deg);
        Bitmap out = Bitmap.createBitmap(bm, 0, 0, bm.getWidth(), bm.getHeight(), mx, true);
        if (out != bm) bm.recycle();
        return out;
    }

    private static byte[] jpeg(Bitmap bm, int q) {
        ByteArrayOutputStream bo = new ByteArrayOutputStream();
        bm.compress(Bitmap.CompressFormat.JPEG, q, bo);
        return bo.toByteArray();
    }

    private void openMap() {
        if (!hasGps) { toast(t("This photo has no GPS location", "هذي الصورة ما فيها موقع GPS")); return; }
        String ll = String.format(Locale.US, "%.6f,%.6f", imgLat, imgLon);
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("geo:" + ll + "?q=" + ll + "(" + Uri.encode(imgName) + ")")));
        } catch (Exception e) {
            WebView w = web(engine);
            showWeb(engine);
            w.loadUrl("https://www.google.com/maps?q=" + ll);
        }
    }

    /** Saves a copy with every EXIF tag removed (location, device, date…). */
    private void cleanExif() {
        ensureWrite(() -> io.execute(() -> {
            try {
                Bitmap bm = decodeOriented(imgOriginal, 4096);
                if (bm == null) throw new Exception("decode");
                byte[] clean = jpeg(bm, 95);
                bm.recycle();
                String base = imgName.contains(".") ? imgName.substring(0, imgName.lastIndexOf('.')) : imgName;
                String where = saveNow(clean, "clean_" + base + ".jpg", "image/jpeg");
                ui.post(() -> new M7LFx.Dlg(this).setTitle("🧹 " + t("Saved without EXIF", "انحفظت بدون EXIF"))
                    .setMessage(t("Location, device, date and all other hidden info were removed.\n\n", "انحذف الموقع والجهاز والتاريخ وكل المعلومات المخفية.\n\n") + where)
                    .setPositiveButton("OK", null).show());
            } catch (Throwable e) {
                ui.post(() -> toast(t("Could not save: ", "ما قدرت أحفظ: ") + e.getMessage()));
            }
        }));
    }

    // ------------------------------------------------------------------ crop

    private void cropDialog() {
        Bitmap bm = decodeOriented(imgOriginal, 1600);
        if (bm == null) { toast(t("Could not open the photo", "ما قدرت أفتح الصورة")); return; }
        Dialog d = new Dialog(this, android.R.style.Theme_Black_NoTitleBar_Fullscreen);
        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        col.setBackgroundColor(BG);
        TextView hint = label(t("Drag the corners or move the box over the part you want to search", "اسحب الزوايا أو حرّك المربع على الجزء اللي تبي تبحث عنه"), 13, SUB, false);
        hint.setGravity(Gravity.CENTER);
        hint.setPadding(dp(16), dp(14), dp(16), dp(8));
        col.addView(hint);
        CropView cv = new CropView(this, bm);
        col.addView(cv, new LinearLayout.LayoutParams(-1, 0, 1f));
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setPadding(dp(12), dp(10), dp(12), dp(14));
        TextView cancel = pill(t("Cancel", "إلغاء"), SUB);
        cancel.setOnClickListener(v -> d.dismiss());
        TextView ok = pill("✂  " + t("Search this part", "ابحث عن هذا الجزء"), AMBER);
        ok.setOnClickListener(v -> {
            Bitmap part = cv.cropped();
            d.dismiss();
            if (part == null) return;
            byte[] b = jpeg(part, 92);
            part.recycle();
            String base = imgName.contains(".") ? imgName.substring(0, imgName.lastIndexOf('.')) : imgName;
            io.execute(() -> {
                try {
                    setImage(null, b, "crop_" + base + ".jpg", "image/jpeg", true);
                    ui.post(() -> { photoChanged(); searchDefault(); });
                } catch (Exception e) { ui.post(() -> toast(String.valueOf(e.getMessage()))); }
            });
        });
        LinearLayout.LayoutParams l1 = new LinearLayout.LayoutParams(0, -2, 1f);
        l1.rightMargin = dp(8);
        row.addView(cancel, l1);
        row.addView(ok, new LinearLayout.LayoutParams(0, -2, 2f));
        col.addView(row);
        d.setContentView(col);
        d.setOnDismissListener(x -> cv.release());
        d.show();
    }

    /** Picture with a movable / resizable selection box. */
    private final class CropView extends View {
        private Bitmap bm;
        private final RectF img = new RectF(), sel = new RectF();
        private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
        private int mode; // 0 none, 1 move, 2..5 corners
        private float lx, ly;

        CropView(Context c, Bitmap b) { super(c); bm = b; }

        void release() { if (bm != null) { bm.recycle(); bm = null; } }

        @Override protected void onSizeChanged(int w, int h, int ow, int oh) {
            if (bm == null) return;
            float pad = dp(16);
            float k = Math.min((w - 2 * pad) / bm.getWidth(), (h - 2 * pad) / bm.getHeight());
            float iw = bm.getWidth() * k, ih = bm.getHeight() * k;
            img.set((w - iw) / 2, (h - ih) / 2, (w + iw) / 2, (h + ih) / 2);
            sel.set(img);
            sel.inset(img.width() * 0.12f, img.height() * 0.12f);
        }

        @Override protected void onDraw(Canvas c) {
            if (bm == null) return;
            c.drawBitmap(bm, null, img, null);
            p.setStyle(Paint.Style.FILL);
            p.setColor(Color.argb(160, 0, 0, 0));
            c.drawRect(img.left, img.top, img.right, sel.top, p);
            c.drawRect(img.left, sel.bottom, img.right, img.bottom, p);
            c.drawRect(img.left, sel.top, sel.left, sel.bottom, p);
            c.drawRect(sel.right, sel.top, img.right, sel.bottom, p);
            p.setStyle(Paint.Style.STROKE);
            p.setStrokeWidth(dp(1));
            p.setColor(Color.argb(110, 255, 255, 255));
            for (int i = 1; i < 3; i++) {
                float x = sel.left + sel.width() * i / 3f, y = sel.top + sel.height() * i / 3f;
                c.drawLine(x, sel.top, x, sel.bottom, p);
                c.drawLine(sel.left, y, sel.right, y, p);
            }
            p.setColor(AMBER);
            p.setStrokeWidth(dp(2));
            c.drawRect(sel, p);
            p.setStyle(Paint.Style.FILL);
            float r = dp(7);
            c.drawCircle(sel.left, sel.top, r, p);
            c.drawCircle(sel.right, sel.top, r, p);
            c.drawCircle(sel.left, sel.bottom, r, p);
            c.drawCircle(sel.right, sel.bottom, r, p);
        }

        @SuppressLint("ClickableViewAccessibility")
        @Override public boolean onTouchEvent(MotionEvent e) {
            float x = e.getX(), y = e.getY(), hit = dp(30), min = dp(40);
            switch (e.getActionMasked()) {
                case MotionEvent.ACTION_DOWN:
                    mode = 0;
                    if (near(x, y, sel.left, sel.top, hit)) mode = 2;
                    else if (near(x, y, sel.right, sel.top, hit)) mode = 3;
                    else if (near(x, y, sel.left, sel.bottom, hit)) mode = 4;
                    else if (near(x, y, sel.right, sel.bottom, hit)) mode = 5;
                    else if (sel.contains(x, y)) mode = 1;
                    lx = x; ly = y;
                    return true;
                case MotionEvent.ACTION_MOVE:
                    float dx = x - lx, dy = y - ly;
                    lx = x; ly = y;
                    if (mode == 1) {
                        dx = Math.max(img.left - sel.left, Math.min(img.right - sel.right, dx));
                        dy = Math.max(img.top - sel.top, Math.min(img.bottom - sel.bottom, dy));
                        sel.offset(dx, dy);
                    } else if (mode >= 2) {
                        if (mode == 2 || mode == 4) sel.left = clamp(x, img.left, sel.right - min);
                        if (mode == 3 || mode == 5) sel.right = clamp(x, sel.left + min, img.right);
                        if (mode == 2 || mode == 3) sel.top = clamp(y, img.top, sel.bottom - min);
                        if (mode == 4 || mode == 5) sel.bottom = clamp(y, sel.top + min, img.bottom);
                    }
                    invalidate();
                    return true;
            }
            return true;
        }

        private boolean near(float x, float y, float px, float py, float r) { return Math.abs(x - px) < r && Math.abs(y - py) < r; }

        private float clamp(float v, float lo, float hi) { return Math.max(lo, Math.min(hi, v)); }

        Bitmap cropped() {
            if (bm == null || img.width() <= 0) return null;
            float k = bm.getWidth() / img.width();
            int l = Math.max(0, Math.round((sel.left - img.left) * k));
            int tp = Math.max(0, Math.round((sel.top - img.top) * k));
            int w = Math.min(bm.getWidth() - l, Math.round(sel.width() * k));
            int h = Math.min(bm.getHeight() - tp, Math.round(sel.height() * k));
            if (w < 8 || h < 8) return null;
            return Bitmap.createBitmap(bm, l, tp, w, h);
        }
    }

    // ------------------------------------------------------------------ read text (Tesseract in the terminal)

    private static String prefix() { return TermuxConstants.TERMUX_PREFIX_DIR_PATH; }

    private void ocr() {
        if (!new File(TermuxConstants.TERMUX_BIN_PREFIX_DIR_PATH + "/bash").exists()) {
            toast(t("Open the terminal once to finish setting it up, then try again", "افتح الطرفية مرة وحدة عشان يكمل تجهيزها، وبعدها جرّب"));
            return;
        }
        boolean have = new File(TermuxConstants.TERMUX_BIN_PREFIX_DIR_PATH + "/tesseract").exists();
        if (!have) {
            new M7LFx.Dlg(this).setTitle("🔤 " + t("Read text in photos", "قراءة النص من الصور"))
                .setMessage(t("This needs the free Tesseract text reader with Arabic and English (about 35 MB, one time).\nInstall it now?",
                    "هذي الميزة تحتاج قارئ النصوص المجاني Tesseract مع العربي والإنجليزي (تقريباً 35MB، مرة وحدة بس).\nتبي تثبته الحين؟"))
                .setPositiveButton(t("Install", "تثبيت"), (d, w) -> installOcr())
                .setNegativeButton(t("Cancel", "إلغاء"), null).show();
            return;
        }
        runOcr();
    }

    private void installOcr() {
        String script =
            "export DEBIAN_FRONTEND=noninteractive; need=''; for p in tesseract curl; do command -v $p >/dev/null 2>&1 || need=\"$need $p\"; done; " +
            "if [ -n \"$need\" ]; then apt-get update && apt-get install -y -o Dpkg::Options::=--force-confnew $need || exit 1; fi; " +
            "d=\"$PREFIX/share/tessdata\"; mkdir -p \"$d\"; " +
            "[ -s \"$d/ara.traineddata\" ] || curl -fL --retry 2 -o \"$d/ara.traineddata\" https://github.com/tesseract-ocr/tessdata_fast/raw/main/ara.traineddata || rm -f \"$d/ara.traineddata\"; " +
            "[ -s \"$d/eng.traineddata\" ] || curl -fL --retry 2 -o \"$d/eng.traineddata\" https://github.com/tesseract-ocr/tessdata_fast/raw/main/eng.traineddata || rm -f \"$d/eng.traineddata\"; " +
            "command -v tesseract";
        TextView status = label(t("Starting…", "جاري البدء…"), 12.5f, TEXT, false);
        status.setPadding(dp(20), dp(10), dp(20), dp(10));
        ProgressBar pb = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        pb.setIndeterminate(true);
        LinearLayout box = vbox();
        box.addView(pb);
        box.addView(status);
        AlertDialog dlg = new M7LFx.Dlg(this).setTitle(t("Installing text reader…", "جاري تثبيت قارئ النصوص…")).setView(box).setCancelable(false).show();
        io.execute(() -> {
            int code = runShell(script, line -> ui.post(() -> status.setText(shorten(line, 120))), null);
            ui.post(() -> {
                try { dlg.dismiss(); } catch (Exception ignored) {}
                if (code == 0 && new File(TermuxConstants.TERMUX_BIN_PREFIX_DIR_PATH + "/tesseract").exists()) runOcr();
                else toast(t("Install failed — check the internet and try again", "فشل التثبيت، تأكد من الإنترنت وجرّب مرة ثانية"));
            });
        });
    }

    private void runOcr() {
        toast(t("Reading text…", "جاري قراءة النص…"));
        bar.setVisibility(View.VISIBLE);
        io.execute(() -> {
            String txt;
            try {
                File f = new File(getCacheDir(), "m7l_ocr.jpg");
                try (FileOutputStream o = new FileOutputStream(f)) { o.write(imgUpload); }
                File td = new File(prefix() + "/share/tessdata");
                String langs = new File(td, "ara.traineddata").exists() ? (new File(td, "eng.traineddata").exists() ? "ara+eng" : "ara") : "eng";
                StringBuilder out = new StringBuilder();
                int code = runShell("tesseract '" + f.getAbsolutePath() + "' stdout -l " + langs + " 2>/dev/null", null, out);
                txt = code == 0 ? out.toString().trim() : null;
            } catch (Exception e) { txt = null; }
            final String result = txt;
            ui.post(() -> {
                bar.setVisibility(View.GONE);
                if (result == null) { toast(t("Could not read the text", "ما قدرت أقرأ النص")); return; }
                if (result.isEmpty()) { toast(t("No text found in this photo", "ما لقيت نص في الصورة")); return; }
                TextView tv = label(result, 14, TEXT, false);
                tv.setTextIsSelectable(true);
                tv.setPadding(dp(20), dp(10), dp(20), dp(10));
                new M7LFx.Dlg(this).setTitle("🔤 " + t("Text in the photo", "النص في الصورة")).setView(scrollOf(tv))
                    .setPositiveButton(t("Copy", "نسخ"), (d, w) -> copyText(result))
                    .setNeutralButton(t("Search it", "ابحث عنه"), (d, w) -> {
                        engine = "google";
                        renderChips();
                        WebView wv = web("google");
                        showWeb("google");
                        wv.loadUrl("https://www.google.com/search?q=" + Uri.encode(shorten(result.replace('\n', ' '), 300)));
                    })
                    .setNegativeButton(t("Close", "إغلاق"), null).show();
            });
        });
    }

    interface LineCb { void on(String line); }

    /** Runs a bash script in the app's terminal environment (background thread). */
    private int runShell(String script, LineCb lines, StringBuilder all) {
        try {
            HashMap<String, String> env = new TermuxShellEnvironment().getEnvironment(this, false);
            ProcessBuilder pb = new ProcessBuilder(TermuxConstants.TERMUX_BIN_PREFIX_DIR_PATH + "/bash", "-c", script);
            pb.directory(new File(TermuxConstants.TERMUX_HOME_DIR_PATH));
            pb.redirectErrorStream(lines != null);
            Map<String, String> penv = pb.environment();
            penv.clear();
            penv.putAll(env);
            if (!penv.containsKey("TMPDIR")) penv.put("TMPDIR", prefix() + "/tmp");
            Process p = pb.start();
            BufferedReader r = new BufferedReader(new InputStreamReader(p.getInputStream(), "UTF-8"));
            String ln;
            while ((ln = r.readLine()) != null) {
                if (lines != null && !ln.trim().isEmpty()) lines.on(ln.trim());
                if (all != null) all.append(ln).append('\n');
            }
            return p.waitFor();
        } catch (Exception e) {
            return -1;
        }
    }

    // ------------------------------------------------------------------ history

    private File dataDir() {
        File d = new File(getFilesDir(), "m7l_imgsearch");
        if (!d.isDirectory()) d.mkdirs();
        return d;
    }

    private JSONArray readJson(String name) {
        try {
            File f = new File(dataDir(), name);
            if (!f.exists()) return new JSONArray();
            InputStream in = new FileInputStream(f);
            String s = new String(readAll(in, 8 * 1024 * 1024), "UTF-8");
            in.close();
            return new JSONArray(s);
        } catch (Exception e) { return new JSONArray(); }
    }

    private void writeJson(String name, JSONArray a) {
        try (FileOutputStream o = new FileOutputStream(new File(dataDir(), name))) { o.write(a.toString().getBytes("UTF-8")); }
        catch (Exception ignored) {}
    }

    /** Background thread: stores thumbnail + upload copy (+ original if ≤6 MB) for this photo. */
    private synchronized String historyAdd() {
        try {
            String id = String.valueOf(System.currentTimeMillis());
            File d = new File(dataDir(), "h_" + id);
            d.mkdirs();
            Bitmap tb = decodeOriented(imgUpload, 240);
            if (tb != null) { try (FileOutputStream o = new FileOutputStream(new File(d, "thumb.jpg"))) { o.write(jpeg(tb, 80)); } tb.recycle(); }
            try (FileOutputStream o = new FileOutputStream(new File(d, "upload.jpg"))) { o.write(imgUpload); }
            if (imgOriginal.length <= 6 * 1024 * 1024) { try (FileOutputStream o = new FileOutputStream(new File(d, "original.bin"))) { o.write(imgOriginal); } }
            JSONObject e = new JSONObject();
            e.put("id", id).put("name", imgName).put("mime", imgMime).put("time", System.currentTimeMillis()).put("urls", new JSONObject());
            JSONArray a = readJson("history.json");
            JSONArray n = new JSONArray();
            n.put(e);
            for (int i = 0; i < a.length(); i++) {
                JSONObject old = a.optJSONObject(i);
                if (old == null) continue;
                if (n.length() < HISTORY_MAX) n.put(old);
                else deleteDir(new File(dataDir(), "h_" + old.optString("id")));   // oldest beyond the limit
            }
            writeJson("history.json", n);
            return id;
        } catch (Exception e) { return null; }
    }

    private void historyUpdate() {
        final String id = historyId;
        if (id == null) return;
        final Map<String, String> urls = new LinkedHashMap<>(resultUrl);
        io.execute(() -> {
            synchronized (this) {
                try {
                    JSONArray a = readJson("history.json");
                    for (int i = 0; i < a.length(); i++) {
                        JSONObject e = a.getJSONObject(i);
                        if (!id.equals(e.optString("id"))) continue;
                        JSONObject u = new JSONObject();
                        for (Map.Entry<String, String> m : urls.entrySet()) u.put(m.getKey(), m.getValue());
                        e.put("urls", u);
                    }
                    writeJson("history.json", a);
                } catch (Exception ignored) {}
            }
        });
    }

    private void showHistory() {
        JSONArray a = readJson("history.json");
        if (a.length() == 0) { toast(t("History is empty", "السجل فاضي")); return; }
        LinearLayout box = vbox();
        final AlertDialog[] dlg = new AlertDialog[1];
        SimpleDateFormat f = new SimpleDateFormat("yyyy-MM-dd  HH:mm", Locale.US);
        for (int i = 0; i < a.length(); i++) {
            JSONObject e = a.optJSONObject(i);
            if (e == null) continue;
            File d = new File(dataDir(), "h_" + e.optString("id"));
            JSONObject urls = e.optJSONObject("urls");
            StringBuilder eng = new StringBuilder();
            if (urls != null) { JSONArray names = urls.names(); if (names != null) for (int k = 0; k < names.length(); k++) eng.append(k > 0 ? " • " : "").append(engineLabel(names.optString(k))); }
            View row = listRow(new File(d, "thumb.jpg"), e.optString("name"),
                f.format(new Date(e.optLong("time"))) + (eng.length() > 0 ? "\n✓ " + eng : ""));
            row.setOnClickListener(v -> { if (dlg[0] != null) dlg[0].dismiss(); openHistory(e); });
            row.setOnLongClickListener(v -> {
                new M7LFx.Dlg(this).setTitle(t("Delete from history?", "حذف من السجل؟"))
                    .setPositiveButton(t("Delete", "حذف"), (x, w) -> { historyDelete(e.optString("id")); if (dlg[0] != null) dlg[0].dismiss(); showHistory(); })
                    .setNegativeButton(t("Cancel", "إلغاء"), null).show();
                return true;
            });
            box.addView(row);
        }
        box.addView(label(t("Tap to open • long-press to delete", "اضغط للفتح • ضغطة مطوّلة للحذف"), 11, SUB, false));
        dlg[0] = new M7LFx.Dlg(this).setTitle("🕘 " + t("History", "السجل") + " (" + a.length() + ")").setView(scrollOf(box))
            .setNeutralButton(t("Clear all", "مسح الكل"), (x, w) -> new M7LFx.Dlg(this).setTitle(t("Clear all history?", "مسح كل السجل؟"))
                .setPositiveButton(t("Clear", "مسح"), (y, z) -> historyClear()).setNegativeButton(t("Cancel", "إلغاء"), null).show())
            .setNegativeButton(t("Close", "إغلاق"), null).show();
    }

    private void openHistory(JSONObject e) {
        File d = new File(dataDir(), "h_" + e.optString("id"));
        io.execute(() -> {
            try {
                File src = new File(d, "original.bin").exists() ? new File(d, "original.bin") : new File(d, "upload.jpg");
                InputStream in = new FileInputStream(src);
                byte[] b = readAll(in, 60 * 1024 * 1024);
                in.close();
                setImage(null, b, e.optString("name"), e.optString("mime", "image/jpeg"), false);
                historyId = e.optString("id");
                JSONObject urls = e.optJSONObject("urls");
                ui.post(() -> {
                    photoChanged();
                    boolean any = false;
                    if (urls != null) {
                        JSONArray names = urls.names();
                        if (names != null) for (int k = 0; k < names.length(); k++) {
                            String id = names.optString(k), u = urls.optString(id);
                            if (u.isEmpty()) continue;
                            resultUrl.put(id, u);
                            state.put(id, "ok");
                            web(id).loadUrl(u);
                            if (!any) { engine = id; any = true; }
                        }
                    }
                    renderChips();
                    if (any) { title.setText(engineLabel(engine)); showWeb(engine); }
                    else searchDefault();
                });
            } catch (Exception ex) {
                ui.post(() -> toast(t("This history item is missing", "هذا العنصر ناقص من السجل")));
            }
        });
    }

    private void historyDelete(String id) {
        JSONArray a = readJson("history.json"), n = new JSONArray();
        for (int i = 0; i < a.length(); i++) { JSONObject e = a.optJSONObject(i); if (e != null && !id.equals(e.optString("id"))) n.put(e); }
        writeJson("history.json", n);
        deleteDir(new File(dataDir(), "h_" + id));
    }

    private void historyClear() {
        JSONArray a = readJson("history.json");
        for (int i = 0; i < a.length(); i++) { JSONObject e = a.optJSONObject(i); if (e != null) deleteDir(new File(dataDir(), "h_" + e.optString("id"))); }
        writeJson("history.json", new JSONArray());
        toast(t("History cleared", "انمسح السجل"));
    }

    private static void deleteDir(File d) {
        File[] fs = d.listFiles();
        if (fs != null) for (File f : fs) f.delete();
        d.delete();
    }

    // ------------------------------------------------------------------ favourites

    private void favAdd(String src, String page, String pageTitle) {
        try {
            if (src != null && src.startsWith("data:") && src.length() > 400_000) src = null;   // too big to keep
            JSONArray a = readJson("favorites.json");
            for (int i = 0; i < a.length(); i++) {
                JSONObject e = a.optJSONObject(i);
                if (e != null && eq(e.optString("src", null), src) && eq(e.optString("page", null), page)) { toast(t("Already in favourites", "موجودة في المفضلة")); return; }
            }
            JSONObject e = new JSONObject();
            if (src != null) e.put("src", src);
            if (page != null) e.put("page", page);
            e.put("title", pageTitle != null ? pageTitle : "").put("engine", engineLabel(engine)).put("time", System.currentTimeMillis());
            JSONArray n = new JSONArray();
            n.put(e);
            for (int i = 0; i < a.length(); i++) n.put(a.get(i));
            writeJson("favorites.json", n);
            toast("⭐ " + t("Added to favourites", "انضافت للمفضلة"));
        } catch (Exception ignored) {}
    }

    private static boolean eq(String a, String b) { return a == null ? b == null : a.equals(b); }

    private void showFavorites() {
        JSONArray a = readJson("favorites.json");
        if (a.length() == 0) { toast(t("No favourites yet — long-press an image in the results and pick ⭐", "ما في مفضلة للحين، اضغط مطولاً على صورة في النتائج واختر ⭐")); return; }
        LinearLayout box = vbox();
        final AlertDialog[] dlg = new AlertDialog[1];
        SimpleDateFormat f = new SimpleDateFormat("yyyy-MM-dd", Locale.US);
        for (int i = 0; i < a.length(); i++) {
            JSONObject e = a.optJSONObject(i);
            if (e == null) continue;
            String src = e.optString("src", null), page = e.optString("page", null);
            String host = page != null ? Uri.parse(page).getHost() : src != null && !src.startsWith("data:") ? Uri.parse(src).getHost() : "";
            String ttl = e.optString("title", "");
            View row = listRow(null, (host != null && !host.isEmpty() ? host : t("Image", "صورة")),
                (ttl.isEmpty() ? "" : shorten(ttl, 70) + "\n") + e.optString("engine") + " • " + f.format(new Date(e.optLong("time"))));
            row.setOnClickListener(v -> favMenu(e, () -> { if (dlg[0] != null) dlg[0].dismiss(); }));
            box.addView(row);
        }
        dlg[0] = new M7LFx.Dlg(this).setTitle("⭐ " + t("Favourites", "المفضلة") + " (" + a.length() + ")").setView(scrollOf(box))
            .setNegativeButton(t("Close", "إغلاق"), null).show();
    }

    private void favMenu(JSONObject e, Runnable close) {
        String src = e.optString("src", null), page = e.optString("page", null);
        List<String> labels = new ArrayList<>();
        List<Runnable> acts = new ArrayList<>();
        if (page != null) { labels.add("🌐  " + t("Open page", "فتح الصفحة")); acts.add(() -> { close.run(); openInCurrent(page); }); }
        if (src != null && !src.startsWith("data:")) { labels.add("🖼  " + t("Open image", "فتح الصورة")); acts.add(() -> { close.run(); openInCurrent(src); }); }
        if (src != null && !src.startsWith("data:")) { labels.add("🔗  " + t("Copy image link", "نسخ رابط الصورة")); acts.add(() -> copyLink(src)); }
        if (page != null) { labels.add("🔗  " + t("Copy page link", "نسخ رابط الصفحة")); acts.add(() -> copyLink(page)); }
        if (src != null) { labels.add("⬇  " + t("Download image", "تنزيل الصورة")); acts.add(() -> downloadUrl(src, null, page)); }
        if (src != null) { labels.add("🔁  " + t("Search with this image", "ابحث بهذه الصورة")); acts.add(() -> { close.run(); searchWithUrl(src); }); }
        labels.add("🗑  " + t("Remove from favourites", "حذف من المفضلة")); acts.add(() -> {
            JSONArray a = readJson("favorites.json"), n = new JSONArray();
            for (int i = 0; i < a.length(); i++) {
                JSONObject x = a.optJSONObject(i);
                if (x != null && !(x.optLong("time") == e.optLong("time") && eq(x.optString("src", null), src))) n.put(x);
            }
            writeJson("favorites.json", n);
            close.run();
            toast(t("Removed", "انحذفت"));
        });
        new M7LFx.Dlg(this).setItems(labels.toArray(new String[0]), (d, i) -> acts.get(i).run()).show();
    }

    private void openInCurrent(String url) {
        String id = "all".equals(engine) ? "google" : engine;
        WebView w = web(id);
        engine = id;
        renderChips();
        showWeb(id);
        w.loadUrl(url);
    }

    // ------------------------------------------------------------------ report

    private String esc(String s) {
        if (s == null) return "";
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\"", "&quot;");
    }

    private String reportHtml() {
        StringBuilder h = new StringBuilder();
        String now = new SimpleDateFormat("yyyy-MM-dd HH:mm", Locale.US).format(new Date());
        h.append("<!DOCTYPE html><html dir='").append(ar ? "rtl" : "ltr").append("'><head><meta charset='utf-8'><title>M7L report</title><style>")
            .append("body{font-family:sans-serif;color:#111;margin:28px;}h1{font-size:22px;margin:0 0 4px}h2{font-size:16px;margin:22px 0 8px;border-bottom:2px solid #FFB300;padding-bottom:4px}")
            .append("table{border-collapse:collapse;width:100%}td{padding:5px 8px;border-bottom:1px solid #ddd;vertical-align:top;font-size:13px}td.k{color:#555;width:32%}")
            .append("a{color:#0a58ca;word-break:break-all}img.p{max-width:260px;max-height:260px;border-radius:8px;border:1px solid #ccc}.s{color:#666;font-size:12px}</style></head><body>");
        h.append("<h1>").append(esc(t("Reverse image search report", "تقرير البحث العكسي بالصور"))).append("</h1><div class='s'>M7L • ").append(now).append("</div>");
        Bitmap tb = decodeOriented(imgUpload, 520);
        if (tb != null) { h.append("<p><img class='p' src='data:image/jpeg;base64,").append(Base64.encodeToString(jpeg(tb, 82), Base64.NO_WRAP)).append("'></p>"); tb.recycle(); }
        h.append("<h2>").append(esc(t("Photo details", "تفاصيل الصورة"))).append("</h2><table>");
        for (String[] r : pickedRows()) if (r[1] != null && !r[1].trim().isEmpty()) h.append("<tr><td class='k'>").append(esc(r[0])).append("</td><td>").append(esc(r[1])).append("</td></tr>");
        if (hasGps) {
            String ll = String.format(Locale.US, "%.6f,%.6f", imgLat, imgLon);
            h.append("<tr><td class='k'>").append(esc(t("Map", "الخريطة"))).append("</td><td><a href='https://www.google.com/maps?q=").append(ll).append("'>https://www.google.com/maps?q=").append(ll).append("</a></td></tr>");
        }
        h.append("</table><h2>").append(esc(t("Search results", "نتائج البحث"))).append("</h2><table>");
        if (resultUrl.isEmpty()) h.append("<tr><td>").append(esc(t("No searches yet", "ما في بحث للحين"))).append("</td></tr>");
        for (String[] e : ENGINES) {
            String u = resultUrl.get(e[0]);
            if (u != null) h.append("<tr><td class='k'>").append(e[1]).append("</td><td><a href='").append(esc(u)).append("'>").append(esc(u)).append("</a></td></tr>");
        }
        h.append("</table>");
        JSONArray fav = readJson("favorites.json");
        if (fav.length() > 0) {
            h.append("<h2>").append(esc(t("Saved findings (favourites)", "النتائج المحفوظة (المفضلة)"))).append("</h2><table>");
            for (int i = 0; i < fav.length(); i++) {
                JSONObject e = fav.optJSONObject(i);
                if (e == null) continue;
                String page = e.optString("page", ""), src = e.optString("src", "");
                h.append("<tr><td class='k'>").append(esc(e.optString("title", ""))).append("<div class='s'>").append(esc(e.optString("engine"))).append("</div></td><td>");
                if (!page.isEmpty()) h.append("<a href='").append(esc(page)).append("'>").append(esc(page)).append("</a><br>");
                if (!src.isEmpty() && !src.startsWith("data:")) h.append("<span class='s'>").append(esc(t("Image: ", "الصورة: "))).append("</span><a href='").append(esc(src)).append("'>").append(esc(src)).append("</a>");
                h.append("</td></tr>");
            }
            h.append("</table>");
        }
        h.append("</body></html>");
        return h.toString();
    }

    private String reportText() {
        StringBuilder s = new StringBuilder();
        s.append(t("Reverse image search report", "تقرير البحث العكسي بالصور")).append(" — M7L\n\n");
        s.append(rowsText(pickedRows())).append("\n");
        if (hasGps) s.append(String.format(Locale.US, "https://www.google.com/maps?q=%.6f,%.6f\n", imgLat, imgLon));
        s.append("\n").append(t("Search results", "نتائج البحث")).append(":\n");
        for (String[] e : ENGINES) { String u = resultUrl.get(e[0]); if (u != null) s.append("• ").append(e[1]).append(": ").append(u).append("\n"); }
        JSONArray fav = readJson("favorites.json");
        if (fav.length() > 0) {
            s.append("\n").append(t("Saved findings", "النتائج المحفوظة")).append(":\n");
            for (int i = 0; i < fav.length(); i++) {
                JSONObject e = fav.optJSONObject(i);
                if (e == null) continue;
                String page = e.optString("page", ""), src = e.optString("src", "");
                s.append("• ").append(!page.isEmpty() ? page : src.startsWith("data:") ? "" : src).append("\n");
            }
        }
        return s.toString();
    }

    private void report() {
        String[] items = {
            "🖨  " + t("Save as PDF", "حفظ كـ PDF"),
            "💾  " + t("Save as web page (HTML)", "حفظ كصفحة ويب (HTML)"),
            "📤  " + t("Share as text", "مشاركة كنص"),
        };
        new M7LFx.Dlg(this).setTitle("📄 " + t("Report", "التقرير")).setItems(items, (d, w) -> {
            if (w == 0) printReport();
            else if (w == 1) ensureWrite(() -> io.execute(() -> {
                try {
                    String where = saveNow(reportHtml().getBytes("UTF-8"), "M7L_report_" + stamp() + ".html", "text/html");
                    ui.post(() -> toast("✔ " + t("Saved: ", "تم الحفظ: ") + where));
                } catch (Exception e) { ui.post(() -> toast(t("Could not save: ", "ما قدرت أحفظ: ") + e.getMessage())); }
            }));
            else {
                Intent i = new Intent(Intent.ACTION_SEND);
                i.setType("text/plain");
                i.putExtra(Intent.EXTRA_SUBJECT, "M7L report");
                i.putExtra(Intent.EXTRA_TEXT, reportText());
                try { startActivity(Intent.createChooser(i, t("Share report", "مشاركة التقرير"))); } catch (Exception ignored) {}
            }
        }).show();
    }

    private void printReport() {
        printWeb = new WebView(this);
        printWeb.setWebViewClient(new WebViewClient() {
            @Override public void onPageFinished(WebView v, String url) {
                try {
                    PrintManager pm = (PrintManager) getSystemService(Context.PRINT_SERVICE);
                    String name = "M7L_report_" + stamp();
                    pm.print(name, v.createPrintDocumentAdapter(name), new PrintAttributes.Builder().setMediaSize(PrintAttributes.MediaSize.ISO_A4).build());
                } catch (Exception e) { toast(String.valueOf(e.getMessage())); }
            }
        });
        printWeb.loadDataWithBaseURL(null, reportHtml(), "text/html", "UTF-8", null);
        toast(t("Choose “Save as PDF” as the printer", "اختر «حفظ كـ PDF» كطابعة"));
    }

    // ------------------------------------------------------------------ fetch & download

    private static final class Fetched { byte[] bytes; String mime, lastModified, server, disposition; }

    private Fetched fetch(String src, String referer, int limit) throws Exception {
        Fetched f = new Fetched();
        if (src.startsWith("data:")) {
            int comma = src.indexOf(',');
            String meta = src.substring(5, comma);
            String payload = src.substring(comma + 1);
            f.mime = meta.contains(";") ? meta.substring(0, meta.indexOf(';')) : meta;
            f.bytes = meta.contains("base64") ? Base64.decode(payload, Base64.DEFAULT) : java.net.URLDecoder.decode(payload, "UTF-8").getBytes("UTF-8");
            return f;
        }
        String url = src;
        for (int hop = 0; hop < 6; hop++) {
            HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
            c.setInstanceFollowRedirects(false);
            c.setConnectTimeout(20000);
            c.setReadTimeout(40000);
            c.setRequestProperty("User-Agent", WebSettings.getDefaultUserAgent(this));
            c.setRequestProperty("Accept", "image/avif,image/webp,image/*,*/*;q=0.8");
            if (referer != null && referer.startsWith("http")) c.setRequestProperty("Referer", referer);
            String ck = cookiesFor(url);
            if (ck != null) c.setRequestProperty("Cookie", ck);
            int code = c.getResponseCode();
            if (code >= 300 && code < 400 && c.getHeaderField("Location") != null) {
                url = absolute(url, c.getHeaderField("Location"));
                c.disconnect();
                continue;
            }
            if (code >= 400) { c.disconnect(); throw new Exception("HTTP " + code); }
            f.mime = c.getContentType();
            if (f.mime != null && f.mime.contains(";")) f.mime = f.mime.substring(0, f.mime.indexOf(';')).trim();
            long lm = c.getLastModified();
            if (lm > 0) f.lastModified = new SimpleDateFormat("yyyy-MM-dd HH:mm", Locale.US).format(new Date(lm));
            f.server = c.getHeaderField("Server");
            f.disposition = c.getHeaderField("Content-Disposition");
            InputStream in = c.getInputStream();
            f.bytes = readAll(in, limit);
            in.close();
            c.disconnect();
            return f;
        }
        throw new Exception(t("Too many redirects", "تحويلات كثيرة"));
    }

    private String fileNameFor(String src, Fetched f) {
        String n = src.startsWith("data:") ? null : URLUtil.guessFileName(src, f.disposition, f.mime);
        if (n == null || n.isEmpty() || n.equals("downloadfile.bin") || !n.contains("."))
            n = "M7L_" + stamp() + "_" + (int) (Math.random() * 1000) + "." + ext(f.mime, src);
        return n;
    }

    private void downloadUrl(String src, String name, String referer) {
        ensureWrite(() -> {
            toast(t("Downloading…", "جاري التنزيل…"));
            io.execute(() -> {
                try {
                    Fetched f = fetch(src, referer, 80 * 1024 * 1024);
                    String where = saveNow(f.bytes, name != null && !name.isEmpty() ? name : fileNameFor(src, f), f.mime != null ? f.mime : "image/jpeg");
                    ui.post(() -> toast("✔ " + t("Saved: ", "تم الحفظ: ") + where));
                } catch (Exception e) {
                    ui.post(() -> toast(t("Download failed: ", "فشل التنزيل: ") + e.getMessage()));
                }
            });
        });
    }

    private void downloadAll() {
        WebView w = current();
        if (w == null) return;
        final String ref = w.getUrl();
        w.evaluateJavascript(ALL_IMAGES_JS, res -> {
            List<String> list = new ArrayList<>();
            try { JSONArray a = new JSONArray(res); for (int i = 0; i < a.length(); i++) list.add(a.getString(i)); } catch (Exception ignored) {}
            if (list.isEmpty()) { toast(t("No images found on this page", "ما لقيت صور في هذي الصفحة")); return; }
            new M7LFx.Dlg(this).setTitle("⬇ " + t("Download all images", "تنزيل كل الصور"))
                .setMessage(t("Found ", "لقيت ") + list.size() + t(" images on this page. Download them all to Download/M7L TERMUX/", " صورة في هذي الصفحة. تنزّلها كلها في Download/M7L TERMUX/") + SAVE_DIR + "?")
                .setPositiveButton(t("Download", "تنزيل"), (d, x) -> ensureWrite(() -> io.execute(() -> {
                    int ok = 0;
                    for (String src : list) {
                        try {
                            Fetched f = fetch(src, ref, 30 * 1024 * 1024);
                            if (f.mime != null && !f.mime.startsWith("image/")) continue;
                            saveNow(f.bytes, fileNameFor(src, f), f.mime != null ? f.mime : "image/jpeg");
                            ok++;
                        } catch (Exception ignored) {}
                    }
                    final int n = ok;
                    ui.post(() -> toast("✔ " + t("Saved ", "انحفظت ") + n + " / " + list.size()));
                })))
                .setNegativeButton(t("Cancel", "إلغاء"), null).show();
        });
    }

    /** Storage permission is only needed before Android 10. */
    private void ensureWrite(Runnable r) {
        if (Build.VERSION.SDK_INT < 29 && checkSelfPermission(Manifest.permission.WRITE_EXTERNAL_STORAGE) != PackageManager.PERMISSION_GRANTED) {
            afterWritePermission = r;
            requestPermissions(new String[]{Manifest.permission.WRITE_EXTERNAL_STORAGE}, REQ_PERM_SAVE);
            return;
        }
        r.run();
    }

    @Override
    public void onRequestPermissionsResult(int req, String[] p, int[] r) {
        super.onRequestPermissionsResult(req, p, r);
        boolean ok = r.length > 0 && r[0] == PackageManager.PERMISSION_GRANTED;
        if (req == REQ_PERM_SAVE) {
            Runnable next = afterWritePermission;
            afterWritePermission = null;
            if (ok && next != null) next.run();
            else if (!ok) toast(t("Storage permission is needed to save", "لازم صلاحية التخزين عشان أحفظ"));
        } else if (req == REQ_PERM_CAMERA) {
            if (ok) camera(); else toast(t("Storage permission is needed for camera photos", "لازم صلاحية التخزين لصور الكاميرا"));
        }
    }

    private String saveNow(byte[] bytes, String name, String mime) throws Exception {
        boolean image = mime != null && mime.startsWith("image/");
        if (Build.VERSION.SDK_INT >= 29) {
            ContentValues v = new ContentValues();
            v.put(MediaStore.MediaColumns.DISPLAY_NAME, name);
            v.put(MediaStore.MediaColumns.MIME_TYPE, mime);
            v.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + "/M7L TERMUX/" + SAVE_DIR);
            v.put(MediaStore.MediaColumns.IS_PENDING, 1);
            Uri col = MediaStore.Downloads.EXTERNAL_CONTENT_URI;     // everything under Download/M7L TERMUX/Images
            Uri item = getContentResolver().insert(col, v);
            if (item == null) throw new Exception("MediaStore");
            try (OutputStream o = getContentResolver().openOutputStream(item)) {
                if (o == null) throw new Exception("open");
                o.write(bytes);
            }
            v.clear();
            v.put(MediaStore.MediaColumns.IS_PENDING, 0);
            getContentResolver().update(item, v, null, null);
            return "Download/M7L TERMUX/" + SAVE_DIR + "/" + name;
        }
        File dir = new File(M7LFx.SAVE_ROOT, SAVE_DIR);
        if (!dir.isDirectory() && !dir.mkdirs()) throw new Exception(dir.getPath());
        File out = new File(dir, name);
        int i = 1;
        while (out.exists()) {
            int dot = name.lastIndexOf('.');
            out = new File(dir, (dot > 0 ? name.substring(0, dot) : name) + "_" + (i++) + (dot > 0 ? name.substring(dot) : ""));
        }
        try (FileOutputStream o = new FileOutputStream(out)) { o.write(bytes); }
        MediaScannerConnection.scanFile(this, new String[]{out.getAbsolutePath()}, new String[]{mime}, null);
        return out.getAbsolutePath();
    }

    private static String ext(String mime, String src) {
        if (mime != null) {
            switch (mime) {
                case "image/jpeg": case "image/jpg": return "jpg";
                case "image/png": return "png";
                case "image/webp": return "webp";
                case "image/gif": return "gif";
                case "image/avif": return "avif";
                case "image/bmp": return "bmp";
                case "image/svg+xml": return "svg";
                case "image/heic": return "heic";
            }
        }
        try {
            String p = Uri.parse(src).getLastPathSegment();
            if (p != null && p.contains(".")) {
                String e = p.substring(p.lastIndexOf('.') + 1).toLowerCase(Locale.ROOT);
                if (e.matches("[a-z0-9]{2,5}")) return e;
            }
        } catch (Exception ignored) {}
        return "jpg";
    }

    // ------------------------------------------------------------------ helpers

    private static String stamp() { return new SimpleDateFormat("yyyyMMdd_HHmmss", Locale.US).format(new Date()); }

    private void copyLink(String s) {
        try {
            ((ClipboardManager) getSystemService(CLIPBOARD_SERVICE)).setPrimaryClip(ClipData.newPlainText("link", s));
            toast(t("Link copied", "تم نسخ الرابط"));
        } catch (Exception ignored) {}
    }

    private void copyText(String s) {
        try {
            ((ClipboardManager) getSystemService(CLIPBOARD_SERVICE)).setPrimaryClip(ClipData.newPlainText("text", s));
            toast(t("Copied", "تم النسخ"));
        } catch (Exception ignored) {}
    }

    private void openExternal(String url) {
        try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url))); }
        catch (Exception e) { toast(t("No app can open this link", "ما في تطبيق يفتح هذا الرابط")); }
    }

    private static String join(String a, String b) {
        if (a == null || a.trim().isEmpty()) return b;
        if (b == null || b.trim().isEmpty()) return a;
        return b.toLowerCase(Locale.ROOT).startsWith(a.toLowerCase(Locale.ROOT)) ? b : a.trim() + " " + b.trim();
    }

    private static byte[] readAll(InputStream in, int limit) throws Exception {
        ByteArrayOutputStream bo = new ByteArrayOutputStream();
        byte[] buf = new byte[16384];
        int n, total = 0;
        while ((n = in.read(buf)) > 0) {
            total += n;
            if (total > limit) throw new Exception("too large");
            bo.write(buf, 0, n);
        }
        return bo.toByteArray();
    }

    private static String human(long b) {
        if (b < 1024) return b + " B";
        if (b < 1024 * 1024) return String.format(Locale.US, "%.1f KB", b / 1024.0);
        return String.format(Locale.US, "%.2f MB", b / (1024.0 * 1024));
    }

    private static String shortMime(String m) {
        if (m == null) return "?";
        return m.startsWith("image/") ? m.substring(6).toUpperCase(Locale.ROOT) : m;
    }

    private static String shorten(String s, int n) { return s == null ? "" : s.length() <= n ? s : s.substring(0, n - 1) + "…"; }

    private LinearLayout vbox() {
        LinearLayout b = new LinearLayout(this);
        b.setOrientation(LinearLayout.VERTICAL);
        b.setPadding(dp(18), dp(8), dp(18), dp(4));
        return b;
    }

    private ScrollView scrollOf(View v) {
        ScrollView sv = new ScrollView(this);
        sv.addView(v);
        return sv;
    }

    /** Row used by the history and favourites lists. */
    private View listRow(File thumbFile, String head, String sub) {
        LinearLayout r = new LinearLayout(this);
        r.setOrientation(LinearLayout.HORIZONTAL);
        r.setGravity(Gravity.CENTER_VERTICAL);
        r.setPadding(dp(8), dp(8), dp(8), dp(8));
        r.setBackground(round(CARD, dp(10), STROKE));
        if (thumbFile != null) {
            ImageView iv = new ImageView(this);
            iv.setScaleType(ImageView.ScaleType.CENTER_CROP);
            try { iv.setImageBitmap(BitmapFactory.decodeFile(thumbFile.getAbsolutePath())); } catch (Exception ignored) {}
            r.addView(iv, new LinearLayout.LayoutParams(dp(48), dp(48)));
        } else {
            TextView st = label("⭐", 20, AMBER, false);
            st.setGravity(Gravity.CENTER);
            r.addView(st, new LinearLayout.LayoutParams(dp(36), dp(36)));
        }
        LinearLayout tx = new LinearLayout(this);
        tx.setOrientation(LinearLayout.VERTICAL);
        tx.setPadding(dp(10), 0, 0, 0);
        TextView h = label(head, 13.5f, TEXT, true);
        h.setSingleLine(true);
        h.setEllipsize(android.text.TextUtils.TruncateAt.END);
        tx.addView(h);
        if (sub != null && !sub.isEmpty()) tx.addView(label(sub, 11.5f, SUB, false));
        r.addView(tx, new LinearLayout.LayoutParams(0, -2, 1f));
        LinearLayout.LayoutParams l = new LinearLayout.LayoutParams(-1, -2);
        l.setMargins(0, dp(4), 0, dp(4));
        r.setLayoutParams(l);
        return r;
    }

    private TextView label(String s, float size, int color, boolean bold) {
        TextView v = new TextView(this);
        v.setText(s);
        v.setTextSize(size);
        v.setTextColor(color);
        if (bold) v.setTypeface(Typeface.DEFAULT_BOLD);
        return v;
    }

    private TextView pill(String s, int color) {
        TextView v = label(s, 12.5f, color, true);
        v.setGravity(Gravity.CENTER);
        v.setPadding(dp(12), dp(7), dp(12), dp(7));
        v.setBackground(round(CARD2, dp(16), color));
        return v;
    }

    private GradientDrawable round(int fill, int radius, int stroke) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(fill);
        g.setCornerRadius(radius);
        g.setStroke(dp(1), stroke);
        return g;
    }

    private int dp(float v) { return (int) (v * getResources().getDisplayMetrics().density + 0.5f); }

    private void toast(String s) { Toast.makeText(this, s, Toast.LENGTH_SHORT).show(); }
}
