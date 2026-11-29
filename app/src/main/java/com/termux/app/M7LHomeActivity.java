package com.termux.app;

import android.animation.ObjectAnimator;
import android.animation.ValueAnimator;
import android.app.AlertDialog;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.LinearGradient;
import android.graphics.Matrix;
import android.graphics.Shader;
import android.graphics.Typeface;
import android.graphics.drawable.ClipDrawable;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.LayerDrawable;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.system.Os;
import android.text.Editable;
import android.text.InputType;
import android.text.TextWatcher;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.animation.AccelerateDecelerateInterpolator;
import android.view.animation.DecelerateInterpolator;
import android.view.animation.LinearInterpolator;
import android.view.animation.OvershootInterpolator;
import android.view.inputmethod.EditorInfo;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;

import com.termux.shared.android.PermissionUtils;
import com.termux.shared.net.uri.UriUtils;
import com.termux.shared.termux.TermuxConstants;
import com.termux.shared.termux.TermuxConstants.TERMUX_APP.TERMUX_SERVICE;
import com.termux.shared.termux.shell.command.environment.TermuxShellEnvironment;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * M7L TEAM home screen: a graphical front-end on top of the terminal.
 *  - Terminal Settings: update / upgrade / install by name with live progress, storage access.
 *  - Tools: lists folders from assets/tool/<folder>/ and runs the .sh / .py inside on tap.
 */
public class M7LHomeActivity extends AppCompatActivity {

    private static final String TOOLS_ASSET_DIR = "tool";
    /** Your own tools: assets/FOLDER/<section>/<tool>/script.py|.sh (e.g. FOLDER/NET/MyTool/main.py). */
    private static final String USER_ASSET_DIR = "FOLDER";
    /** Non-interactive dpkg options so config-file prompts never block. */
    private static final String DPKG_OPTS = "-o Dpkg::Options::=--force-confnew -o Dpkg::Options::=--force-confdef ";
    /** Repair any interrupted dpkg run before doing anything else. */
    private static final String FIX = "echo '[M7L] Checking package database...'; " +
        "dpkg --force-confnew --force-confdef --configure -a; ";

    // Palette
    private static final int BG = Color.parseColor("#03070A");
    private static final int CARD = Color.parseColor("#0A1613");
    private static final int CARD_STROKE = Color.parseColor("#1D3A31");
    private static final int TEXT = Color.parseColor("#D4FFEE");
    private static final int SUBTEXT = Color.parseColor("#5FA88A");
    private static final int RED = Color.parseColor("#FF2E4D");
    private static final int CYAN = Color.parseColor("#00E5FF");
    private static final int PURPLE = Color.parseColor("#B46CFF");
    private static final int GREEN = Color.parseColor("#00FF9C");

    private final Handler ui = new Handler(Looper.getMainLooper());

    // ---- language (English default, Arabic optional)
    private static final String PREFS = "m7l_prefs";
    private boolean ar = false;

    private String t(String en, String arabic) { return ar ? arabic : en; }

    /** Tools read ~/.m7l/lang: "ar" = every tool and its menus in Arabic. */
    private void writeLangFile(boolean arabic) {
        try {
            File d = new File(TermuxConstants.TERMUX_HOME_DIR_PATH + "/.m7l");
            d.mkdirs();
            java.io.FileOutputStream o = new java.io.FileOutputStream(new File(d, "lang"));
            o.write((arabic ? "ar\n" : "en\n").getBytes("UTF-8"));
            o.close();
        } catch (Exception ignored) {}
    }

    private void setLanguage(boolean arabic) {
        getSharedPreferences(PREFS, MODE_PRIVATE).edit().putString("lang", arabic ? "ar" : "en").apply();
        writeLangFile(arabic);
        recreate();
    }

    // ---- social accounts
    private static final String[][] SOCIAL = {
        // name, url, color, glyph
        {"YouTube",   "https://youtube.com/@androidplus4494",       "#FF0000", "▶"},
        {"Instagram", "https://www.instagram.com/m7l.misoz",        "#DD2A7B", "📷"},
        {"Telegram",  "https://t.me/m7lmisoz",                      "#229ED9", "✈"},
        {"X (Twitter)", "https://x.com/m7lmisoz",                   "#000000", "𝕏"},
        {"PayPal",    "https://www.paypal.com/paypalme/hakrm7l",    "#003087", "P"},
    };

    private FrameLayout content;
    private TextView titleView;
    private TextView backView;
    private String currentPage = "home";

    // progress panel
    private LinearLayout progressPanel;
    private ProgressBar progressBar;
    private TextView percentView, statusView, logView;
    private ScrollView logScroll;
    private ValueAnimator glowAnim;
    private volatile boolean busy = false;
    private float shownProgress = 0f;
    private volatile float targetProgress = 0f;
    private volatile long lastStatusAt = 0;

    // ------------------------------------------------------------------ lifecycle

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        ar = "ar".equals(getSharedPreferences(PREFS, MODE_PRIVATE).getString("lang", "en"));
        writeLangFile(ar);
        if (getSupportActionBar() != null) getSupportActionBar().hide();
        getWindow().setStatusBarColor(BG);
        getWindow().setNavigationBarColor(BG);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(Color.TRANSPARENT);
        root.addView(buildHeader());

        content = new FrameLayout(this);
        root.addView(content, new LinearLayout.LayoutParams(-1, 0, 1f));
        setContentView(M7LFx.wrap(this, root));     // falling code + scan lines, like NET DEFENSE

        showHome();

        // Make sure the Linux environment is installed (shows its own progress dialog the first time).
        TermuxInstaller.setupBootstrapIfNeeded(this, () -> {});
        new Thread(this::updateBashrc).start();
    }

    @Override
    public void onBackPressed() {
        if (busy) { toast(t("Please wait for the current task to finish", "انتظر حتى تنتهي العملية الحالية")); return; }
        if (currentPage.startsWith("cat:") || "ucat".equals(currentPage)) showTools();
        else if (currentPage.startsWith("ucat:")) showUserFolder();
        else if ("installed".equals(currentPage)) showSettings();
        else if (!"home".equals(currentPage)) showHome();
        else super.onBackPressed();
    }

    // ------------------------------------------------------------------ header

    private View buildHeader() {
        LinearLayout header = new LinearLayout(this);
        header.setOrientation(LinearLayout.VERTICAL);
        header.setPadding(dp(20), dp(18), dp(20), dp(10));
        header.setBackgroundColor(Color.argb(170, 3, 7, 10));

        // Rights banner
        TextView brand = new TextView(this);
        brand.setText("M7L TEAM");
        brand.setTextSize(30);
        brand.setTypeface(Typeface.MONOSPACE, Typeface.BOLD);
        brand.setLetterSpacing(0.18f);
        brand.setGravity(Gravity.CENTER);
        brand.setShadowLayer(18, 0, 0, RED);
        header.addView(brand, new LinearLayout.LayoutParams(-1, -2));
        animateGradientText(brand);

        TextView rights = new TextView(this);
        rights.setText("© All rights reserved — M7L TEAM");
        rights.setTextSize(11);
        rights.setTextColor(SUBTEXT);
        rights.setGravity(Gravity.CENTER);
        header.addView(rights, new LinearLayout.LayoutParams(-1, -2));

        LinearLayout bar = new LinearLayout(this);
        bar.setOrientation(LinearLayout.HORIZONTAL);
        bar.setGravity(Gravity.CENTER_VERTICAL);
        bar.setPadding(0, dp(14), 0, 0);

        backView = new TextView(this);
        backView.setText("◀");
        backView.setTextSize(22);
        backView.setTextColor(GREEN);
        backView.setPadding(0, 0, dp(16), 0);
        backView.setOnClickListener(v -> onBackPressed());
        bar.addView(backView);

        titleView = new TextView(this);
        titleView.setTextSize(20);
        titleView.setTextColor(GREEN);
        titleView.setTypeface(Typeface.MONOSPACE, Typeface.BOLD);
        titleView.setShadowLayer(dp(8), 0, 0, GREEN);
        bar.addView(titleView, new LinearLayout.LayoutParams(0, -2, 1f));

        TextView term = new TextView(this);
        term.setText(">_");
        term.setTextSize(18);
        term.setTypeface(Typeface.MONOSPACE, Typeface.BOLD);
        term.setTextColor(CYAN);
        term.setPadding(dp(14), dp(6), dp(14), dp(6));
        term.setBackground(round(Color.parseColor("#0A1613"), dp(12), CARD_STROKE));
        term.setOnClickListener(v -> openTerminal());
        bar.addView(term);

        header.addView(bar);
        return header;
    }

    private void animateGradientText(TextView tv) {
        tv.post(() -> {
            float w = Math.max(tv.getWidth(), 1);
            LinearGradient g = new LinearGradient(0, 0, w, 0,
                new int[]{RED, PURPLE, CYAN, RED}, null, Shader.TileMode.MIRROR);
            tv.getPaint().setShader(g);
            Matrix m = new Matrix();
            ValueAnimator a = ValueAnimator.ofFloat(0, w * 2);
            a.setDuration(3500);
            a.setRepeatCount(ValueAnimator.INFINITE);
            a.setInterpolator(new LinearInterpolator());
            a.addUpdateListener(an -> {
                m.setTranslate((float) an.getAnimatedValue(), 0);
                g.setLocalMatrix(m);
                tv.invalidate();
            });
            a.start();
        });
    }

    // ------------------------------------------------------------------ pages

    private void setPage(String key, String title, View page) {
        currentPage = key;
        titleView.setText(title);
        backView.setVisibility("home".equals(key) ? View.GONE : View.VISIBLE);
        content.removeAllViews();
        content.addView(page);
        page.setAlpha(0f);
        page.setTranslationY(dp(24));
        page.animate().alpha(1f).translationY(0).setDuration(320)
            .setInterpolator(new DecelerateInterpolator()).start();
    }

    private void showHome() {
        LinearLayout list = vlist();
        list.addView(sectionBanner("MAIN MENU"));
        List<View> tiles = new ArrayList<>();
        tiles.add(tileCard("ic:box", t("Terminal Settings", "إعدادات الطرفية"), t("Update • Upgrade • Install tools • Permissions", "تحديث • ترقية • تثبيت أدوات • صلاحيات"), RED, v -> showSettings()));
        tiles.add(tileCard("🧰", t("Tools", "الأدوات"), t("Run your tools directly (sh / py)", "تشغيل أدواتك مباشرة (sh / py)"), CYAN, v -> showTools()));
        tiles.add(tileCard("ic:radar", t("Network management (Root)", "إدارة الشبكة Root"), t("Radar • intruder alarm • router control • speed • Wi-Fi • security", "رادار • إنذار الدخيل • التحكم في الراوتر • السرعة • الواي فاي • الأمان"), GREEN,
            v -> startActivity(new Intent(this, M7LNetActivity.class))));
        tiles.add(tileCard(">_", t("Open Terminal", "فتح الطرفية"), t("Open the normal terminal", "فتح الطرفية العادية"), PURPLE, v -> openTerminal()));
        tiles.add(tileCard("ic:lock", t("Privacy (Tor / VPN)", "الخصوصية (Tor / VPN)"),
            t("Hide your IP • change country • one tap", "إخفاء الـ IP • تغيير الدولة • بضغطة زر"), Color.parseColor("#F59E0B"), v -> showPrivacy()));
        tiles.add(tileCard("🧅", t("Tor Browser", "متصفح Tor"),
            t("Private browsing • .onion sites • wiped on exit", "تصفح خاص • مواقع ‎.onion • يُمسح عند الخروج"), PURPLE,
            v -> startActivity(new Intent(this, M7LBrowserActivity.class))));
        tiles.add(tileCard("⚙", t("Settings", "الإعدادات"), t("Language • Root mode • Accounts • Permissions", "اللغة • وضع الروت • الحسابات • الصلاحيات"), GREEN, v -> showAppSettings()));
        grid2(list, tiles);
        staggerIn(list);
        setPage("home", t("Home", "الرئيسية"), scroll(list));
    }

    private void showSettings() {
        LinearLayout list = vlist();
        list.addView(sectionBanner("TERMINAL SETTINGS"));

        // Install by name
        LinearLayout installBox = new LinearLayout(this);
        installBox.setOrientation(LinearLayout.VERTICAL);
        installBox.setPadding(dp(16), dp(16), dp(16), dp(16));
        installBox.setBackground(round(CARD, dp(22), CARD_STROKE));
        TextView l = label(t("📦  Install a tool", "📦  تثبيت أداة"), 16, TEXT, true);
        installBox.addView(l);
        TextView hint = label(t("Type names only (pkg or pip), e.g. nmap git pillow colorama", "اكتب الأسماء فقط (pkg أو pip)، مثال: nmap git pillow colorama"), 12, SUBTEXT, false);
        hint.setPadding(0, dp(4), 0, dp(10));
        installBox.addView(hint);

        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        EditText pkgInput = new EditText(this);
        pkgInput.setHint(t("Tool name...", "اسم الأداة..."));
        pkgInput.setHintTextColor(SUBTEXT);
        pkgInput.setTextColor(TEXT);
        pkgInput.setSingleLine(true);
        pkgInput.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        pkgInput.setImeOptions(EditorInfo.IME_ACTION_GO);
        pkgInput.setPadding(dp(16), dp(12), dp(16), dp(12));
        pkgInput.setBackground(round(Color.parseColor("#050D0B"), dp(16), CARD_STROKE));
        row.addView(pkgInput, new LinearLayout.LayoutParams(0, -2, 1f));
        TextView go = pill(t("Install", "تثبيت"), RED);
        LinearLayout.LayoutParams gp = new LinearLayout.LayoutParams(-2, -2);
        gp.leftMargin = dp(10);
        row.addView(go, gp);
        installBox.addView(row);

        Runnable doInstall = () -> {
            String names = sanitizePkgs(pkgInput.getText().toString());
            if (names.isEmpty()) { shake(pkgInput); toast(t("Enter a valid tool name", "اكتب اسم أداة صحيح")); return; }
            runApt(t("Installing: ", "تثبيت: ") + names,
                "apt-get -o APT::Status-Fd=1 update; " + smartInstall(names));
        };
        go.setOnClickListener(v -> doInstall.run());
        pkgInput.setOnEditorActionListener((v, a, e) -> { doInstall.run(); return true; });
        list.addView(installBox, cardLp());

        list.addView(bigCard("🔄", "Update", t("Refresh package lists (pkg update)", "تحديث قوائم الحزم (pkg update)"), CYAN,
            v -> runApt(t("Updating package lists", "تحديث القوائم"), "apt-get -o APT::Status-Fd=1 update")));
        list.addView(bigCard("⬆️", "Upgrade", t("Upgrade all installed packages (pkg upgrade)", "ترقية كل الحزم المثبتة (pkg upgrade)"), PURPLE,
            v -> runApt(t("Upgrading packages", "ترقية الحزم"), "apt-get -o APT::Status-Fd=1 update && " +
                "apt-get -o APT::Status-Fd=1 " + DPKG_OPTS + "-y full-upgrade")));
        list.addView(bigCard("⚡", "Update + Upgrade + Fix", t("Update, upgrade and repair broken packages", "تحديث وترقية وإصلاح الحزم المعطوبة"), RED,
            v -> runApt(t("Full update & upgrade", "تحديث وترقية شاملة"), "apt-get -o APT::Status-Fd=1 update && " +
                "apt-get -o APT::Status-Fd=1 " + DPKG_OPTS + "-y full-upgrade && " +
                "apt-get -o APT::Status-Fd=1 " + DPKG_OPTS + "-y -f install && apt-get -y autoremove")));
        list.addView(bigCard("📁", "Storage Access", t("Allow access to device files (termux-setup-storage)", "السماح بالوصول إلى ملفات الجهاز (termux-setup-storage)"), GREEN,
            v -> requestStorage()));
        list.addView(bigCard("📦", t("Installed tools", "الأدوات المثبتة"), t("See installed / missing programs & libraries • install one by one", "شوف البرامج والمكتبات المثبتة والناقصة • تثبيت كل وحدة لحالها"), PURPLE,
            v -> showInstalled()));
        list.addView(bigCard("🧹", "Clean Cache", t("Delete temporary download files", "حذف ملفات التنزيل المؤقتة"), SUBTEXT,
            v -> runApt(t("Cleaning cache", "تنظيف الكاش"), "apt-get clean && apt-get -y autoremove")));

        // progress panel lives at the bottom of the settings page
        list.addView(buildProgressPanel(), cardLp());
        staggerIn(list);
        setPage("settings", t("Terminal Settings", "إعدادات الطرفية"), scroll(list));
    }

    private void showTools() {
        LinearLayout list = vlist();
        list.addView(sectionBanner("TOOLS"));
        LinearLayout items = new LinearLayout(this);
        items.setOrientation(LinearLayout.VERTICAL);
        list.addView(items);
        int nTools = nativeToolCount();
        // only the tools that have their own app screens
        View all = bigCard("🧰", t("Built-in tools", "أدوات مدمجة"),
            (nTools > 0 ? nTools + t(" tools • ", " أداة • ") : "") + t("tap to open", "اضغط للفتح"), RED,
            v -> startActivity(new Intent(this, M7LToolsActivity.class)));
        items.addView(all);
        List<String> userCats = listDirs(USER_ASSET_DIR);
        if (!userCats.isEmpty()) {
            int n = 0;
            for (String c : userCats) n += userTools(c).size();
            items.addView(bigCard("📂", USER_ASSET_DIR,
                userCats.size() + t(" sections • ", " أقسام • ") + n + t(" tools", " أداة"), CYAN, v -> showUserFolder()));
        }
        staggerIn(items);
        setPage("tools", t("Tools", "الأدوات"), scroll(list));
    }

    /** Tool folders (with a .py / .sh inside) of one section of assets/FOLDER. */
    private List<String> userTools(String section) {
        List<String> out = new ArrayList<>();
        for (String d : listDirs(USER_ASSET_DIR + "/" + section))
            if (!listScriptsAt(USER_ASSET_DIR + "/" + section + "/" + d).isEmpty()) out.add(d);
        return out;
    }

    /** assets/FOLDER: one card per section (NET, WEB, ...). */
    private void showUserFolder() {
        LinearLayout list = vlist();
        list.addView(sectionBanner(USER_ASSET_DIR));
        LinearLayout items = new LinearLayout(this);
        items.setOrientation(LinearLayout.VERTICAL);
        list.addView(items);
        for (String sec : listDirs(USER_ASSET_DIR)) {
            int n = userTools(sec).size();
            items.addView(bigCard("📁", sec, n + t(" tools • tap to open", " أداة • اضغط للفتح"), CYAN, v -> showUserSection(sec)));
        }
        if (items.getChildCount() == 0) items.addView(emptyHint());
        staggerIn(items);
        setPage("ucat", USER_ASSET_DIR, scroll(list));
    }

    /** One section of assets/FOLDER: a card per tool, tap = run its script in a terminal. */
    private void showUserSection(String sec) {
        LinearLayout list = vlist();
        list.addView(sectionBanner(sec.toUpperCase()));
        EditText search = searchBox(t("🔍  Search in ", "🔍  ابحث في ") + sec + "...");
        list.addView(search, cardLp());
        LinearLayout items = new LinearLayout(this);
        items.setOrientation(LinearLayout.VERTICAL);
        list.addView(items);
        List<View> cards = new ArrayList<>();
        for (String tn : userTools(sec)) {
            String rel = sec + "/" + tn;
            List<String> scripts = listScriptsAt(USER_ASSET_DIR + "/" + rel);
            View c = bigCard("🧩", tn, "▶ " + android.text.TextUtils.join(" • ", scripts), CYAN, v -> runToolAt(USER_ASSET_DIR, rel));
            c.setTag(tn.toLowerCase());
            items.addView(c);
            cards.add(c);
        }
        if (cards.isEmpty()) items.addView(emptyHint());
        search.addTextChangedListener(new TextWatcher() {
            public void beforeTextChanged(CharSequence s, int a, int b, int c) {}
            public void onTextChanged(CharSequence s, int a, int b, int c) {}
            public void afterTextChanged(Editable s) {
                String q = s.toString().trim().toLowerCase();
                for (View c : cards) c.setVisibility(((String) c.getTag()).contains(q) ? View.VISIBLE : View.GONE);
            }
        });
        staggerIn(items);
        setPage("ucat:" + sec, sec, scroll(list));
    }

    private void showCategory(String category) {
        LinearLayout list = vlist();
        list.addView(sectionBanner(catLabel(category).toUpperCase()));
        EditText search = searchBox(t("🔍  Search in ", "🔍  ابحث في ") + catLabel(category) + "...");
        list.addView(search, cardLp());

        LinearLayout items = new LinearLayout(this);
        items.setOrientation(LinearLayout.VERTICAL);
        list.addView(items);

        List<View> cards = new ArrayList<>();
        List<String> builtIn = listDirs(TOOLS_ASSET_DIR + "/" + category);
        boolean anyNative = false;
        for (String tn : builtIn) if (nativeInfo(tn) != null) anyNative = true;
        if (anyNative) {
            View open = bigCard("⚡", t("Open this section in the app", "افتح القسم بواجهة التطبيق"),
                t("Groups in 2 columns, native screens, built-in console", "مجموعات بعمودين، شاشات أصلية، كونسول داخل التطبيق"), CYAN,
                v -> startActivity(new Intent(this, M7LToolsActivity.class).putExtra("cat", category)));
            open.setTag("");
            items.addView(open);
        }
        if (!builtIn.isEmpty()) {
            items.addView(groupLabel("⭐  " + t("M7L tools", "أدوات M7L") + " (" + builtIn.size() + ")", RED));
            for (String tn : builtIn) {
                View c = toolCard(category + "/" + tn);
                items.addView(c);
                cards.add(c);
            }
        }
        Status st = status();
        List<String[]> installed = new ArrayList<>(), more = new ArrayList<>();
        for (String[] e : catalog()) if (category.equals(e[1])) (st.has(e) ? installed : more).add(e);
        if (!installed.isEmpty()) {
            items.addView(groupLabel("✔  " + t("Installed", "مثبّتة") + " (" + installed.size() + ")", GREEN));
            for (String[] e : installed) { View c = catalogCard(e, true); items.addView(c); cards.add(c); }
        }
        if (!more.isEmpty()) {
            items.addView(groupLabel("⬇  " + t("Tap to install", "اضغط للتثبيت") + " (" + more.size() + ")", CYAN));
            for (String[] e : more) { View c = catalogCard(e, false); items.addView(c); cards.add(c); }
        }
        if (cards.isEmpty()) items.addView(emptyHint());
        search.addTextChangedListener(new TextWatcher() {
            public void beforeTextChanged(CharSequence s, int a, int b, int c) {}
            public void onTextChanged(CharSequence s, int a, int b, int c) {}
            public void afterTextChanged(Editable s) {
                String q = s.toString().trim().toLowerCase();
                for (View c : cards) c.setVisibility(((String) c.getTag()).contains(q) ? View.VISIBLE : View.GONE);
            }
        });
        staggerIn(items);
        setPage("cat:" + category, category, scroll(list));
    }

    private TextView groupLabel(String text, int color) {
        TextView h = label(text, 14, color, true);
        h.setPadding(dp(8), dp(16), dp(8), dp(4));
        h.setTag("");
        return h;
    }

    // ------------------------------------------------------------------ tool catalog (installed on demand)

    private static List<String[]> catalogCache;

    /** {name, category, how(pkg|pip|git), package, command, description} from assets/myterm/catalog.json */
    private List<String[]> catalog() {
        // Categories show only the ready, bundled tools (the downloadable store was removed).
        if (catalogCache == null) catalogCache = new ArrayList<>();
        if (catalogCache != null) return catalogCache;
        List<String[]> out = new ArrayList<>();
        try (InputStream in = getAssets().open("myterm/catalog.json")) {
            java.io.ByteArrayOutputStream bo = new java.io.ByteArrayOutputStream();
            byte[] buf = new byte[16384]; int n;
            while ((n = in.read(buf)) != -1) bo.write(buf, 0, n);
            org.json.JSONArray arr = new org.json.JSONArray(bo.toString("UTF-8"));
            for (int i = 0; i < arr.length(); i++) {
                org.json.JSONObject o = arr.getJSONObject(i);
                out.add(new String[]{o.getString("n"), o.getString("c"), o.getString("h"), o.getString("p"), o.getString("x"), o.getString("d")});
            }
        } catch (Exception ignored) {}
        catalogCache = out;
        return out;
    }

    /** Category folders from assets + categories used by the catalog (TOOL STORE is gone). */
    private List<String> toolCategories() {
        List<String> cats = new ArrayList<>();
        for (String e : listDirs(TOOLS_ASSET_DIR)) {
            if (listScripts(e).isEmpty() && !"TOOL STORE".equalsIgnoreCase(e)) cats.add(e);
        }
        for (String[] e : catalog()) if (!cats.contains(e[1])) cats.add(e[1]);
        return cats;
    }

    /** Snapshot of what is installed: Termux packages, Python packages, cloned git tools. */
    private static class Status {
        final java.util.Set<String> pkgs = new java.util.HashSet<>(), pips = new java.util.HashSet<>();
        boolean has(String[] e) {
            switch (e[2]) {
                case "pkg": return pkgs.contains(e[3]);
                case "pip": return pips.contains(norm(e[3]));
                default: return new File(TermuxConstants.TERMUX_HOME_DIR_PATH + "/m7l-store/" + e[0]).isDirectory();
            }
        }
        static String norm(String s) { return s.toLowerCase().replace('-', '_').replace('.', '_'); }
    }

    private Status status() {
        Status st = new Status();
        String[] info = new File(TermuxConstants.TERMUX_PREFIX_DIR_PATH + "/var/lib/dpkg/info").list();
        if (info != null) for (String f : info) if (f.endsWith(".list")) st.pkgs.add(f.substring(0, f.length() - 5).split(":")[0]);
        String[] libs = new File(TermuxConstants.TERMUX_PREFIX_DIR_PATH + "/lib").list();
        if (libs != null) for (String l : libs) {
            if (!l.startsWith("python3")) continue;
            String[] sp = new File(TermuxConstants.TERMUX_PREFIX_DIR_PATH + "/lib/" + l + "/site-packages").list();
            if (sp != null) for (String d : sp) {
                if (d.endsWith(".dist-info") || d.endsWith(".egg-info")) {
                    String base = d.substring(0, d.lastIndexOf('.'));
                    int dash = base.indexOf('-');
                    st.pips.add(Status.norm(dash > 0 ? base.substring(0, dash) : base));
                }
            }
        }
        return st;
    }

    private View catalogCard(String[] e, boolean installed) {
        String how = "pkg".equals(e[2]) ? "pkg" : "pip".equals(e[2]) ? "pip" : "git";
        String sub = installed ? "✔ " + e[5] : "⬇ " + e[5] + "  •  " + how;
        View c = bigCardInfo(installed ? "📦" : "⬇", e[0], sub, installed ? GREEN : SUBTEXT, v -> runCatalog(e, installed));
        c.setTag(e[0].toLowerCase() + " " + e[5].toLowerCase());
        if (!installed) c.setAlpha(0.85f);
        return c;
    }

    /** Opens a terminal page: installs the tool first if needed, then shows its help and leaves a shell. */
    private void runCatalog(String[] e, boolean installed) {
        if (!bootstrapReady()) { toast(t("Setting up the environment, try again in a moment", "جاري تجهيز البيئة، حاول بعد لحظات")); return; }
        String name = e[0], how = e[2], pkg = e[3];
        String dir = "git".equals(how) ? TermuxConstants.TERMUX_HOME_DIR_PATH + "/m7l-store/" + name : "";
        String install = "";
        if (!installed) {
            String q = shellQuote(pkg);
            String banner = "echo -e '\\e[1;31m  M7L TEAM\\e[0m  \\e[33m⬇ Installing " + name.replace("'", "") + "…\\e[0m\\n'; ";
            if ("pkg".equals(how)) {
                install = banner + "pkg install -y " + q + " || echo -e '\\e[31m[M7L] install failed\\e[0m'; ";
            } else if ("pip".equals(how)) {
                install = banner + "command -v python >/dev/null 2>&1 || pkg install -y python; " +
                    "python -m pip install --disable-pip-version-check " + q + " || " +
                    "python -m pip install --disable-pip-version-check --break-system-packages " + q + " || echo -e '\\e[31m[M7L] install failed\\e[0m'; ";
            } else {
                String d = shellQuote(dir);
                install = banner + "command -v git >/dev/null 2>&1 || pkg install -y git; " +
                    "command -v python >/dev/null 2>&1 || pkg install -y python; " +
                    "mkdir -p ~/m7l-store; [ -d " + d + " ] || git clone --depth 1 " + q + " " + d + "; " +
                    "[ -f " + d + "/requirements.txt ] && python -m pip install --disable-pip-version-check -r " + d + "/requirements.txt; " +
                    "cd " + d + " 2>/dev/null; ";
            }
            install += "sleep 1; ";
        }
        runInstalled(e[1], new String[]{name, e[4], dir, e[5]}, install);
        if (!installed) toast("⬇ " + name);
    }

    private EditText searchBox(String hintText) {
        EditText search = new EditText(this);
        search.setHint(hintText);
        search.setHintTextColor(SUBTEXT);
        search.setTextColor(TEXT);
        search.setSingleLine(true);
        search.setPadding(dp(20), dp(14), dp(20), dp(14));
        search.setBackground(round(CARD, dp(30), CARD_STROKE));
        return search;
    }

    private View emptyHint() {
        TextView empty = label(t("No tools here yet.\nPut the tool folder inside:\nassets/tool/<Category>/<ToolName>/script.sh", "لا توجد أدوات هنا بعد.\nضع مجلد الأداة داخل:\nassets/tool/<التصنيف>/<اسم_الأداة>/script.sh"), 14, SUBTEXT, false);
        empty.setGravity(Gravity.CENTER);
        empty.setPadding(dp(20), dp(40), dp(20), dp(40));
        return empty;
    }

    /** Folder name -> shown name (NETWORK ROOT = home network management for rooted phones). */
    private String catLabel(String c) {
        if ("NETWORK ROOT".equals(c)) return t("Network management (Root)", "إدارة الشبكة Root");
        return c;
    }

    private static String categoryIcon(String c) {
        String l = c.toLowerCase();
        if (l.contains("root")) return "🛡️";
        if (l.contains("osint")) return "🕵️";
        if (l.contains("wifi") || l.contains("network")) return "📡";
        if (l.contains("download")) return "⬇️";
        if (l.contains("programming")) return "💻";
        if (l.contains("media")) return "🎬";
        if (l.contains("tools other")) return "🛠️";
        if (l.contains("other")) return "🧩";
        return "🗂️";
    }


    private void showAppSettings() {
        LinearLayout list = vlist();
        list.addView(sectionBanner(t("SETTINGS", "الإعدادات")));

        // Language
        LinearLayout langBox = new LinearLayout(this);
        langBox.setOrientation(LinearLayout.VERTICAL);
        langBox.setPadding(dp(16), dp(16), dp(16), dp(16));
        langBox.setBackground(round(CARD, dp(22), CARD_STROKE));
        langBox.addView(label("🌐  " + t("Language", "اللغة"), 16, TEXT, true));
        LinearLayout langRow = new LinearLayout(this);
        langRow.setOrientation(LinearLayout.HORIZONTAL);
        langRow.setPadding(0, dp(12), 0, 0);
        TextView en = langPill("English", !ar);
        TextView arb = langPill("العربية", ar);
        en.setOnClickListener(v -> { if (ar) setLanguage(false); });
        arb.setOnClickListener(v -> { if (!ar) setLanguage(true); });
        langRow.addView(en, new LinearLayout.LayoutParams(0, -2, 1f));
        LinearLayout.LayoutParams alp = new LinearLayout.LayoutParams(0, -2, 1f);
        alp.leftMargin = dp(10);
        langRow.addView(arb, alp);
        langBox.addView(langRow);
        list.addView(langBox, cardLp());

        // Terminal mode
        LinearLayout modeBox = new LinearLayout(this);
        modeBox.setOrientation(LinearLayout.VERTICAL);
        modeBox.setPadding(dp(16), dp(16), dp(16), dp(16));
        modeBox.setBackground(round(CARD, dp(22), CARD_STROKE));
        modeBox.addView(label("#  " + t("Terminal mode", "وضع الطرفية"), 16, TEXT, true));
        String su = TermuxActivity.m7lSuPath();
        TextView modeHint = label(su != null ? t("Root found: ", "تم العثور على الروت: ") + su
            : t("This phone is not rooted — root mode is unavailable", "هذا الجوال غير مروّت — وضع الروت غير متاح"), 11.5f, su != null ? GREEN : SUBTEXT, false);
        modeHint.setPadding(0, dp(4), 0, 0);
        modeBox.addView(modeHint);
        boolean rootOn = getSharedPreferences(PREFS, MODE_PRIVATE).getBoolean("root_mode", false);
        LinearLayout modeRow = new LinearLayout(this);
        modeRow.setOrientation(LinearLayout.HORIZONTAL);
        modeRow.setPadding(0, dp(12), 0, 0);
        TextView normal = langPill("👤 " + t("Normal", "عادي"), !rootOn);
        TextView rootP = langPill("# Root", rootOn);
        normal.setOnClickListener(v -> { getSharedPreferences(PREFS, MODE_PRIVATE).edit().putBoolean("root_mode", false).apply(); showAppSettings(); });
        rootP.setOnClickListener(v -> {
            if (TermuxActivity.m7lSuPath() == null) { shake(modeBox); toast(t("Device is not rooted", "الجهاز غير مروّت")); return; }
            getSharedPreferences(PREFS, MODE_PRIVATE).edit().putBoolean("root_mode", true).apply();
            toast(t("Root mode: new terminal pages (+) open as root", "وضع الروت: صفحات الطرفية الجديدة (+) تفتح كروت"));
            showAppSettings();
        });
        modeRow.addView(normal, new LinearLayout.LayoutParams(0, -2, 1f));
        LinearLayout.LayoutParams mlp = new LinearLayout.LayoutParams(0, -2, 1f);
        mlp.leftMargin = dp(10);
        modeRow.addView(rootP, mlp);
        modeBox.addView(modeRow);
        list.addView(modeBox, cardLp());

        // Basic tools: everything the built-in tools and most catalog tools need, in one tap
        list.addView(bigCard("⚡", t("Download basic tools", "تحميل الأدوات الأساسية"),
            t("Python, git, curl, wget, nmap, ffmpeg, Node.js, PHP, openssl, Termux:API, pip libraries … all in one tap",
              "بايثون، git، curl، wget، nmap، ffmpeg، Node.js، PHP، openssl، Termux:API، مكتبات pip … كلها بضغطة وحدة"),
            GREEN, v -> downloadBasicTools()));

        // Accounts
        TextView accTitle = label(t("My accounts", "حساباتي"), 15, SUBTEXT, true);
        accTitle.setPadding(dp(6), dp(14), dp(6), dp(2));
        list.addView(accTitle);
        for (String[] a : SOCIAL) list.addView(socialCard(a[0], a[1], Color.parseColor(a[2]), a[3]));

        // Permissions
        TextView permTitle = label(t("Permissions", "الصلاحيات"), 15, SUBTEXT, true);
        permTitle.setPadding(dp(6), dp(14), dp(6), dp(2));
        list.addView(permTitle);
        list.addView(buildPermissionsBox(), cardLp());

        // About
        TextView about = label("M7L Termux  •  © M7L TEAM", 12, SUBTEXT, false);
        about.setGravity(Gravity.CENTER);
        about.setPadding(0, dp(24), 0, 0);
        list.addView(about);

        staggerIn(list);
        setPage("app_settings", t("Settings", "الإعدادات"), scroll(list));
    }

    private TextView langPill(String text, boolean selected) {
        TextView t = label(text, 15, selected ? Color.WHITE : SUBTEXT, true);
        t.setGravity(Gravity.CENTER);
        t.setPadding(dp(12), dp(12), dp(12), dp(12));
        if (selected) {
            GradientDrawable d = new GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT, new int[]{RED, PURPLE});
            d.setCornerRadius(dp(16));
            t.setBackground(d);
        } else {
            t.setBackground(round(Color.parseColor("#050D0B"), dp(16), CARD_STROKE));
        }
        return t;
    }

    private View socialCard(String name, String url, int color, String glyph) {
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.HORIZONTAL);
        c.setGravity(Gravity.CENTER_VERTICAL);
        c.setPadding(dp(14), dp(12), dp(14), dp(12));
        c.setBackground(round(CARD, dp(20), CARD_STROKE));
        c.setLayoutParams(cardLp());

        TextView ic = label(glyph, 22, Color.WHITE, true);
        ic.setGravity(Gravity.CENTER);
        GradientDrawable bg;
        if ("Instagram".equals(name)) {
            bg = new GradientDrawable(GradientDrawable.Orientation.BL_TR,
                new int[]{Color.parseColor("#F58529"), Color.parseColor("#DD2A7B"), Color.parseColor("#8134AF")});
        } else {
            bg = new GradientDrawable();
            bg.setColor(color);
        }
        bg.setCornerRadius(dp(14));
        if (color == Color.BLACK) bg.setStroke(dp(1.2f), Color.parseColor("#1D3A31"));
        ic.setBackground(bg);
        c.addView(ic, new LinearLayout.LayoutParams(dp(48), dp(48)));

        LinearLayout txt = new LinearLayout(this);
        txt.setOrientation(LinearLayout.VERTICAL);
        txt.setPadding(dp(14), 0, dp(8), 0);
        txt.addView(label(name, 16, TEXT, true));
        TextView u = label(url.replace("https://", "").replace("www.", ""), 12, SUBTEXT, false);
        u.setSingleLine(true);
        u.setTextDirection(View.TEXT_DIRECTION_LTR);
        txt.addView(u);
        c.addView(txt, new LinearLayout.LayoutParams(0, -2, 1f));
        c.addView(label("›", 26, SUBTEXT, false));

        pressable(c, v -> {
            try {
                startActivity(new Intent(Intent.ACTION_VIEW, android.net.Uri.parse(url)));
            } catch (Exception e) {
                toast(t("No app can open this link", "لا يوجد تطبيق يفتح هذا الرابط"));
            }
        });
        return c;
    }


    // ------------------------------------------------------------------ privacy (Tor / VPN)

    private static final int REQ_VPN = 7703;
    private static final String[][] COUNTRIES = {
        {"", "🌍", "Auto"}, {"us", "🇺🇸", "USA"}, {"de", "🇩🇪", "Germany"}, {"nl", "🇳🇱", "Netherlands"},
        {"gb", "🇬🇧", "UK"}, {"fr", "🇫🇷", "France"}, {"ca", "🇨🇦", "Canada"}, {"se", "🇸🇪", "Sweden"},
        {"ch", "🇨🇭", "Switzerland"}, {"fi", "🇫🇮", "Finland"}, {"no", "🇳🇴", "Norway"}, {"at", "🇦🇹", "Austria"},
        {"ro", "🇷🇴", "Romania"}, {"jp", "🇯🇵", "Japan"}, {"sg", "🇸🇬", "Singapore"},
    };
    private TextView pvPower, pvStatus, pvTorIp, pvRealIp;
    private ProgressBar pvBar;
    private View pvRing;
    private LinearLayout pvModeRow, pvCountryRow;
    private TextView pvNewId;
    private ObjectAnimator pvRingAnim;
    private String pvLastState = "";
    private volatile String realIpCache = "";
    private boolean pvRevealIp = false;

    private void showPrivacy() {
        LinearLayout list = vlist();
        list.addView(sectionBanner(t("PRIVACY", "الخصوصية")));

        // power button with rotating glow ring
        FrameLayout powerWrap = new FrameLayout(this);
        pvRing = new View(this);
        GradientDrawable ring = new GradientDrawable(GradientDrawable.Orientation.TL_BR, new int[]{RED, PURPLE, CYAN, RED});
        ring.setShape(GradientDrawable.OVAL);
        ring.setGradientType(GradientDrawable.SWEEP_GRADIENT);
        pvRing.setBackground(ring);
        FrameLayout.LayoutParams rlp = new FrameLayout.LayoutParams(dp(196), dp(196), Gravity.CENTER);
        powerWrap.addView(pvRing, rlp);
        pvPower = label("", 1, Color.WHITE, true);
        pvPower.setGravity(Gravity.CENTER);
        FrameLayout.LayoutParams plp = new FrameLayout.LayoutParams(dp(180), dp(180), Gravity.CENTER);
        powerWrap.addView(pvPower, plp);
        // power symbol drawn with lines (the ⏻ character is missing from many phone fonts)
        View icon = new View(this) {
            final android.graphics.Paint pt = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
            @Override protected void onDraw(android.graphics.Canvas c) {
                float w = getWidth(), h = getHeight(), r = Math.min(w, h) * 0.30f, cx = w / 2f, cy = h / 2f + r * 0.08f;
                pt.setColor(Color.WHITE);
                pt.setStyle(android.graphics.Paint.Style.STROKE);
                pt.setStrokeCap(android.graphics.Paint.Cap.ROUND);
                pt.setStrokeWidth(r * 0.22f);
                c.drawArc(new android.graphics.RectF(cx - r, cy - r, cx + r, cy + r), -60, 300, false, pt);
                c.drawLine(cx, cy - r * 1.25f, cx, cy - r * 0.15f, pt);
            }
        };
        icon.setClickable(false);
        powerWrap.addView(icon, new FrameLayout.LayoutParams(dp(180), dp(180), Gravity.CENTER));
        pvPower.setOnClickListener(v -> onPowerTap());
        LinearLayout.LayoutParams wlp = new LinearLayout.LayoutParams(-1, dp(220));
        wlp.topMargin = dp(6);
        list.addView(powerWrap, wlp);

        pvStatus = label("", 16, TEXT, true);
        pvStatus.setGravity(Gravity.CENTER);
        list.addView(pvStatus);
        pvBar = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        pvBar.setMax(100);
        GradientDrawable track = new GradientDrawable();
        track.setColor(Color.parseColor("#12241E"));
        track.setCornerRadius(dp(6));
        GradientDrawable fill = new GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT, new int[]{RED, PURPLE, CYAN});
        fill.setCornerRadius(dp(6));
        LayerDrawable ld = new LayerDrawable(new android.graphics.drawable.Drawable[]{track, new ClipDrawable(fill, Gravity.START, ClipDrawable.HORIZONTAL)});
        ld.setId(0, android.R.id.background);
        ld.setId(1, android.R.id.progress);
        pvBar.setProgressDrawable(ld);
        LinearLayout.LayoutParams blp = new LinearLayout.LayoutParams(-1, dp(8));
        blp.setMargins(dp(40), dp(10), dp(40), dp(6));
        list.addView(pvBar, blp);

        // IP card
        LinearLayout ipBox = new LinearLayout(this);
        ipBox.setOrientation(LinearLayout.VERTICAL);
        ipBox.setPadding(dp(16), dp(14), dp(16), dp(14));
        ipBox.setBackground(round(CARD, dp(20), CARD_STROKE));
        pvRealIp = label("", 13.5f, SUBTEXT, false);
        pvRealIp.setOnClickListener(v -> { pvRevealIp = !pvRevealIp; renderPrivacy(); });
        pvTorIp = label("", 15, GREEN, true);
        pvTorIp.setPadding(0, dp(6), 0, 0);
        ipBox.addView(pvRealIp);
        ipBox.addView(pvTorIp);
        list.addView(ipBox, cardLp());

        // mode
        TextView mt = label(t("Protect", "الحماية لـ"), 14, SUBTEXT, true);
        mt.setPadding(dp(6), dp(10), dp(6), dp(2));
        list.addView(mt);
        pvModeRow = new LinearLayout(this);
        pvModeRow.setOrientation(LinearLayout.HORIZONTAL);
        list.addView(pvModeRow, cardLp());

        // country
        TextView ct = label(t("Exit country", "دولة الخروج"), 14, SUBTEXT, true);
        ct.setPadding(dp(6), dp(10), dp(6), dp(2));
        list.addView(ct);
        android.widget.HorizontalScrollView hs = new android.widget.HorizontalScrollView(this);
        hs.setHorizontalScrollBarEnabled(false);
        pvCountryRow = new LinearLayout(this);
        pvCountryRow.setOrientation(LinearLayout.HORIZONTAL);
        hs.addView(pvCountryRow);
        list.addView(hs, cardLp());

        pvNewId = pill("🔄  " + t("New identity (new IP + new device)", "هوية جديدة (IP جديد + جهاز جديد)"), PURPLE);
        pvNewId.setOnClickListener(v -> {
            if (!"on".equals(M7LPrivacyService.state)) { toast(t("Turn privacy on first", "شغّل الخصوصية أولاً")); return; }
            startService(new Intent(this, M7LPrivacyService.class).setAction(M7LPrivacyService.ACTION_NEWNYM));
            toast(t("Getting a new IP…", "جاري الحصول على IP جديد…"));
        });
        list.addView(pvNewId, cardLp());
        TextView openBrowser = pill("🧅  " + t("Open Tor Browser", "فتح متصفح Tor"), CYAN);
        openBrowser.setOnClickListener(v -> startActivity(new Intent(this, M7LBrowserActivity.class)));
        list.addView(openBrowser, cardLp());

        TextView note = label(t(
            "• Terminal: new pages and tools use Tor while it is on (curl, pip, yt-dlp, OSINT tools…).\n" +
            "• Fake identity: while it is on, terminal tools show a random device, browser (User-Agent) and computer name to websites. It changes with New identity and is removed when you turn it off.\n" +
            "• Whole phone: browsers and apps that follow Android's proxy go through Tor. Apps that try to skip it are blocked, so your real IP does not leak.\n" +
            "• Tor is slower than normal internet and some sites block it. No account or API needed.",
            "• الطرفية: الصفحات والأدوات الجديدة تمر عبر Tor وهو شغّال (curl و pip و yt-dlp وأدوات OSINT…).\n" +
            "• الهوية الوهمية: وهو شغّال، أدوات الطرفية تظهر للمواقع بجهاز ومتصفح (User-Agent) واسم كمبيوتر عشوائي. تتغيّر مع الهوية الجديدة وتنحذف لما توقفه.\n" +
            "• الجوال كامل: المتصفحات والتطبيقات اللي تتبع إعدادات البروكسي في أندرويد تمر عبر Tor، واللي تحاول تتخطاه تنحظر عشان ما يتسرب الـ IP الحقيقي.\n" +
            "• Tor أبطأ من الإنترنت العادي وبعض المواقع تحظره. ما يحتاج حساب ولا API."), 12, SUBTEXT, false);
        note.setPadding(dp(8), dp(12), dp(8), dp(8));
        list.addView(note);

        setPage("privacy", t("Privacy", "الخصوصية"), scroll(list));
        pvLastState = "";
        renderPrivacy();
        pvTick();
        if (realIpCache.isEmpty() && !"on".equals(M7LPrivacyService.state)) {
            new Thread(() -> { realIpCache = M7LPrivacyService.realIp(); ui.post(this::renderPrivacy); }).start();
        }
    }

    /** 38.51.168.104 -> 38.51.•••.•••  (IPv6: first block only). */
    private static String maskIp(String ip) {
        if (ip == null || ip.isEmpty() || "?".equals(ip)) return ip;
        if (ip.contains(":")) return ip.substring(0, Math.max(0, ip.indexOf(':'))) + ":••••:••••:••••";
        String[] p = ip.split("\\.");
        return p.length == 4 ? p[0] + "." + p[1] + ".•••.•••" : "•••";
    }

    private boolean pvVpnPref() { return getSharedPreferences(PREFS, MODE_PRIVATE).getBoolean("tor_vpn", false); }
    private String pvCountryPref() { return getSharedPreferences(PREFS, MODE_PRIVATE).getString("tor_country", ""); }

    private void pvTick() {
        if (!"privacy".equals(currentPage)) return;
        renderPrivacy();
        ui.postDelayed(this::pvTick, 500);
    }

    private void renderPrivacy() {
        if (pvPower == null) return;
        String st = M7LPrivacyService.state;
        boolean on = "on".equals(st), busy = "starting".equals(st) || "installing".equals(st);
        int color = on ? GREEN : busy ? Color.parseColor("#F59E0B") : "error".equals(st) ? RED : Color.parseColor("#1D3A31");

        GradientDrawable btn = new GradientDrawable(GradientDrawable.Orientation.TL_BR,
            on ? new int[]{Color.parseColor("#16A34A"), Color.parseColor("#065F46")}
               : busy ? new int[]{Color.parseColor("#F59E0B"), Color.parseColor("#B45309")}
               : new int[]{Color.parseColor("#12241E"), Color.parseColor("#0A1613")});
        btn.setShape(GradientDrawable.OVAL);
        btn.setStroke(dp(3), color);
        pvPower.setBackground(btn);
        pvPower.setShadowLayer(on || busy ? 30 : 0, 0, 0, color);

        if (!st.equals(pvLastState)) {
            pvLastState = st;
            if (pvRingAnim != null) pvRingAnim.cancel();
            pvRing.setVisibility(on || busy ? View.VISIBLE : View.INVISIBLE);
            if (on || busy) {
                pvRingAnim = ObjectAnimator.ofFloat(pvRing, "rotation", 0f, 360f);
                pvRingAnim.setDuration(on ? 4000 : 1200);
                pvRingAnim.setRepeatCount(ValueAnimator.INFINITE);
                pvRingAnim.setInterpolator(new LinearInterpolator());
                pvRingAnim.start();
            }
            pvPower.animate().scaleX(1.08f).scaleY(1.08f).setDuration(150).withEndAction(() ->
                pvPower.animate().scaleX(1f).scaleY(1f).setDuration(250).setInterpolator(new OvershootInterpolator(3f)).start()).start();
            buildModeRow();
            buildCountryRow();
        }

        String msg = M7LPrivacyService.message;
        pvStatus.setTextColor(on ? GREEN : "error".equals(st) ? RED : TEXT);
        pvStatus.setText(on ? "✔ " + (msg.isEmpty() ? t("Protected", "محمي") : msg)
            : busy ? msg
            : "error".equals(st) ? "✖ " + msg
            : t("OFF — tap the button to hide your IP", "متوقف — اضغط الزر لإخفاء الـ IP"));
        pvBar.setVisibility(busy ? View.VISIBLE : View.INVISIBLE);
        pvBar.setProgress(M7LPrivacyService.progress);

        pvRealIp.setVisibility(on ? View.GONE : View.VISIBLE);
        pvRealIp.setText(t("Real IP: ", "الـ IP الحقيقي: ") + (realIpCache.isEmpty() ? "…" : pvRevealIp ? realIpCache : maskIp(realIpCache))
            + (realIpCache.isEmpty() ? "" : pvRevealIp ? "   🙈 " + t("hide", "إخفاء") : "   👁 " + t("show", "إظهار")));
        if (on) {
            String ip = M7LPrivacyService.torIp;
            pvTorIp.setText("🧅 " + t("Tor IP: ", "IP الـ Tor: ") + (ip.isEmpty() ? "…" : ip)
                + (M7LPrivacyService.torCountry.isEmpty() ? "" : "\n📍 " + M7LPrivacyService.torCountry)
                + (M7LPrivacyService.fakeDevice.isEmpty() ? "" :
                    "\n\n🎭 " + t("Fake identity (terminal):", "الهوية الوهمية (الطرفية):") +
                    "\n   📱 " + M7LPrivacyService.fakeDevice +
                    "\n   🌐 " + M7LPrivacyService.fakeBrowser +
                    "\n   💻 " + M7LPrivacyService.fakeHost));
            pvTorIp.setVisibility(View.VISIBLE);
        } else {
            pvTorIp.setVisibility(View.GONE);
        }
        pvNewId.setAlpha(on ? 1f : 0.4f);
    }

    private void buildModeRow() {
        pvModeRow.removeAllViews();
        boolean vpn = pvVpnPref();
        boolean locked = !"off".equals(M7LPrivacyService.state) && !"error".equals(M7LPrivacyService.state);
        TextView term = langPill(">_  " + t("Terminal", "الطرفية"), !vpn);
        TextView phone = langPill("📱  " + t("Whole phone", "الجوال كامل"), vpn);
        term.setOnClickListener(v -> { if (locked) { toast(t("Turn it off to change mode", "أوقفه أولاً لتغيير الوضع")); return; }
            getSharedPreferences(PREFS, MODE_PRIVATE).edit().putBoolean("tor_vpn", false).apply(); buildModeRow(); });
        phone.setOnClickListener(v -> { if (locked) { toast(t("Turn it off to change mode", "أوقفه أولاً لتغيير الوضع")); return; }
            if (Build.VERSION.SDK_INT < 29) { toast(t("Needs Android 10+", "يحتاج أندرويد 10 أو أحدث")); return; }
            getSharedPreferences(PREFS, MODE_PRIVATE).edit().putBoolean("tor_vpn", true).apply(); buildModeRow(); });
        pvModeRow.addView(term, new LinearLayout.LayoutParams(0, -2, 1f));
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, -2, 1f);
        lp.leftMargin = dp(10);
        pvModeRow.addView(phone, lp);
        pvModeRow.setAlpha(locked ? 0.6f : 1f);
    }

    private void buildCountryRow() {
        pvCountryRow.removeAllViews();
        String cur = pvCountryPref();
        boolean locked = !"off".equals(M7LPrivacyService.state) && !"error".equals(M7LPrivacyService.state);
        for (String[] c : COUNTRIES) {
            boolean sel = c[0].equals(cur);
            TextView chip = label(c[1] + " " + (c[0].isEmpty() ? t("Auto", "تلقائي") : c[2]), 13, sel ? Color.WHITE : SUBTEXT, sel);
            chip.setPadding(dp(14), dp(9), dp(14), dp(9));
            if (sel) {
                GradientDrawable g = new GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT, new int[]{Color.parseColor("#F59E0B"), RED});
                g.setCornerRadius(dp(16));
                chip.setBackground(g);
            } else {
                chip.setBackground(round(CARD, dp(16), CARD_STROKE));
            }
            chip.setOnClickListener(v -> {
                if (locked) { toast(t("Turn it off to change country", "أوقفه أولاً لتغيير الدولة")); return; }
                getSharedPreferences(PREFS, MODE_PRIVATE).edit().putString("tor_country", c[0]).apply();
                buildCountryRow();
            });
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-2, -2);
            lp.rightMargin = dp(8);
            pvCountryRow.addView(chip, lp);
        }
        pvCountryRow.setAlpha(locked ? 0.6f : 1f);
    }

    private void onPowerTap() {
        String st = M7LPrivacyService.state;
        if ("on".equals(st) || "starting".equals(st) || "installing".equals(st)) {
            startService(new Intent(this, M7LPrivacyService.class).setAction(M7LPrivacyService.ACTION_STOP));
            toast(t("Privacy OFF", "تم إيقاف الخصوصية"));
            return;
        }
        if (!bootstrapReady()) { toast(t("Setting up the environment, try again in a moment", "جاري تجهيز البيئة، حاول بعد لحظات")); return; }
        if (pvVpnPref()) {
            Intent prep = android.net.VpnService.prepare(this);
            if (prep != null) { startActivityForResult(prep, REQ_VPN); return; }
        }
        startPrivacy();
    }

    private void startPrivacy() {
        M7LPrivacyService.state = "starting";
        M7LPrivacyService.progress = 1;
        M7LPrivacyService.message = t("Starting…", "جاري التشغيل…");
        Intent i = new Intent(this, M7LPrivacyService.class).setAction(M7LPrivacyService.ACTION_START)
            .putExtra(M7LPrivacyService.EXTRA_VPN, pvVpnPref())
            .putExtra(M7LPrivacyService.EXTRA_COUNTRY, pvCountryPref());
        if (Build.VERSION.SDK_INT >= 26) startForegroundService(i); else startService(i);
        renderPrivacy();
    }

    // ------------------------------------------------------------------ tools

    /** Sub-directories (non-empty asset folders) of an asset path. */
    private List<String> listDirs(String assetPath) {
        List<String> out = new ArrayList<>();
        try {
            String[] entries = getAssets().list(assetPath);
            if (entries != null) for (String e : entries) {
                String[] sub = getAssets().list(assetPath + "/" + e);
                if (sub != null && sub.length > 0) out.add(e);
            }
        } catch (Exception ignored) {}
        java.util.Collections.sort(out, String.CASE_INSENSITIVE_ORDER);
        return out;
    }

    private List<String> listScripts(String folder) { return listScriptsAt(TOOLS_ASSET_DIR + "/" + folder); }

    private List<String> listScriptsAt(String assetPath) {
        List<String> out = new ArrayList<>();
        try {
            String[] files = getAssets().list(assetPath);
            if (files != null) for (String f : files) {
                String lf = f.toLowerCase();
                if (lf.endsWith(".sh") || lf.endsWith(".py")) out.add(f);
            }
        } catch (Exception ignored) {}
        java.util.Collections.sort(out);
        return out;
    }

    private void runTool(String folder) { runToolAt(TOOLS_ASSET_DIR, folder); }

    /** Runs the .py / .sh of assets/{@code root}/{@code folder} (asks which one if there are several). */
    private void runToolAt(String root, String folder) {
        if (!bootstrapReady()) { toast(t("Setting up the environment, try again in a moment", "جاري تجهيز البيئة، حاول بعد لحظات")); return; }
        List<String> scripts = listScriptsAt(root + "/" + folder);
        if (scripts.isEmpty()) { toast(t("No .sh or .py file inside ", "لا يوجد ملف .sh أو .py داخل ") + folder); return; }
        if (scripts.size() == 1) { launchScriptAt(root, folder, scripts.get(0)); return; }
        new M7LFx.Dlg(this)
            .setTitle(folder.substring(folder.lastIndexOf('/') + 1))
            .setItems(scripts.toArray(new String[0]), (d, i) -> launchScriptAt(root, folder, scripts.get(i)))
            .show();
    }

    private void launchScript(String folder, String script) { launchScriptAt(TOOLS_ASSET_DIR, folder, script); }

    private void launchScriptAt(String root, String folder, String script) {
        // built-in tools keep ~/tools/<folder>; FOLDER tools go to ~/tools/FOLDER/<section>/<tool>
        File dest = new File(TermuxConstants.TERMUX_HOME_DIR_PATH + "/tools/" + (TOOLS_ASSET_DIR.equals(root) ? folder : root + "/" + folder));
        try {
            copyAssetDir(root + "/" + folder, dest);
        } catch (Exception e) {
            toast(t("Failed to copy tool: ", "فشل نسخ الأداة: ") + e.getMessage());
            return;
        }
        String abs = shellQuote(dest.getAbsolutePath() + "/" + script);
        String toolName = folder.substring(folder.lastIndexOf('/') + 1);
        String safeName = toolName.replace("'", "");

        // auto-install any missing command the tool calls (works for .sh and for shell calls from tools)
        String cnf = TermuxConstants.TERMUX_HOME_DIR_PATH + "/.m7l/m7l_cnf.sh";
        try { copyAssetDir("myterm/m7l_cnf.sh", new File(cnf)); } catch (Exception ignored) {}
        // shared helpers used by catalog tools (install / ask / output folder)
        try { copyAssetDir("myterm/m7l_lib.sh", new File(TermuxConstants.TERMUX_HOME_DIR_PATH + "/.m7l/m7l_lib.sh")); } catch (Exception ignored) {}

        String prep = "export M7L_TOOL=1; " + TORENV + "m7l_torenv && echo -e '\\e[35m[M7L] 🧅 Tor ON — this tool uses a hidden IP\\e[0m'; " +
            "source " + shellQuote(cnf) + " 2>/dev/null; " +
            "echo -e '\\e[33m[M7L] Preparing " + safeName + "...\\e[0m'; ";
        String run;
        if (script.toLowerCase().endsWith(".py")) {
            String deps = TermuxConstants.TERMUX_HOME_DIR_PATH + "/.m7l/m7l_deps.py";
            try { copyAssetDir("myterm/m7l_deps.py", new File(deps)); } catch (Exception ignored) {}
            try { copyAssetDir("myterm/m7l_arabic.py", new File(TermuxConstants.TERMUX_HOME_DIR_PATH + "/.m7l/m7l_arabic.py")); } catch (Exception ignored) {}
            prep += "command -v python >/dev/null 2>&1 || { echo '[M7L] Installing python...'; pkg install -y python; }; " +
                "if python " + shellQuote(deps) + " " + abs + "; then " +
                "echo -e '\\n\\e[32m[M7L] Starting tool...\\e[0m'; sleep 2; " +
                "else echo; read -p '[M7L] Some libraries failed. Press Enter to run the tool anyway...' _; fi; ";
            run = ARABIC_SH + "python " + abs;
        } else {
            run = "bash " + abs;
        }
        // libraries are ready -> clean screen, show banner, start the tool
        String cmd = prep + "clear; echo -e '\\e[1;31m  M7L TEAM\\e[0m  \\e[36m▶ " + safeName + "\\e[0m\\n'; " + run +
            "; echo; read -p '[M7L] Press Enter to close...' _";

        startToolSession(toolName, cmd, dest.getAbsolutePath());
    }

    /** Opens a new terminal page that runs {@code cmd} with bash in {@code workdir}. */
    private void startToolSession(String toolName, String cmd, String workdir) {
        Intent i = new Intent(TERMUX_SERVICE.ACTION_SERVICE_EXECUTE,
            UriUtils.getFileUri(TermuxConstants.TERMUX_BIN_PREFIX_DIR_PATH + "/bash"));
        i.setClass(this, TermuxService.class);
        i.putExtra(TERMUX_SERVICE.EXTRA_ARGUMENTS, new String[]{"-c", cmd});
        i.putExtra(TERMUX_SERVICE.EXTRA_WORKDIR, workdir);
        i.putExtra(TERMUX_SERVICE.EXTRA_SESSION_ACTION,
            String.valueOf(TERMUX_SERVICE.VALUE_EXTRA_SESSION_ACTION_SWITCH_TO_NEW_SESSION_AND_DONT_OPEN_ACTIVITY));
        i.putExtra(TERMUX_SERVICE.EXTRA_COMMAND_LABEL, toolName);
        i.putExtra(TERMUX_SERVICE.EXTRA_SHELL_NAME, toolName);
        startService(i);
        // Open the terminal from this (foreground) activity, so no "display over other apps" permission is needed.
        ui.postDelayed(this::openTerminal, 250);
        toast(t("▶ Running ", "▶ تشغيل ") + toolName);
    }

    // ------------------------------------------------------------------ tools installed from the Tool Store

    private static final String INSTALLED_DB = TermuxConstants.TERMUX_HOME_DIR_PATH + "/.m7l/installed.json";

    /** {name, cmd, dir, desc} of Store-installed tools that belong to {@code category}. */
    private List<String[]> installedTools(String category) {
        List<String[]> out = new ArrayList<>();
        try {
            File f = new File(INSTALLED_DB);
            if (!f.exists()) return out;
            byte[] b = new byte[(int) f.length()];
            try (java.io.FileInputStream in = new java.io.FileInputStream(f)) { int n = 0; while (n < b.length) { int r = in.read(b, n, b.length - n); if (r < 0) break; n += r; } }
            org.json.JSONObject db = new org.json.JSONObject(new String(b, "UTF-8"));
            java.util.Iterator<String> it = db.keys();
            while (it.hasNext()) {
                String name = it.next();
                org.json.JSONObject e = db.getJSONObject(name);
                if (!category.equals(e.optString("cat"))) continue;
                String cmd = e.optString("cmd", "");
                if (cmd.isEmpty()) continue;
                out.add(new String[]{name, cmd, e.optString("dir", ""), e.optString("desc", "")});
            }
        } catch (Exception ignored) {}
        java.util.Collections.sort(out, (x, y) -> x[0].compareToIgnoreCase(y[0]));
        return out;
    }

    private View installedCard(String category, String[] e) {
        View c = bigCardInfo("📦", e[0], "⬇ Tool Store • " + e[1], CYAN, v -> runInstalled(category, e));
        c.setTag(e[0].toLowerCase() + " " + e[3].toLowerCase());
        return c;
    }

    /** Opens the installed command in a page: shows its help (or starts it), then leaves a shell to type commands. */
    private void runInstalled(String category, String[] e) { runInstalled(category, e, ""); }

    private void runInstalled(String category, String[] e, String installFirst) {
        if (!bootstrapReady()) { toast(t("Setting up the environment, try again in a moment", "جاري تجهيز البيئة، حاول بعد لحظات")); return; }
        String name = e[0].replace("'", ""), cmd = e[1], dir = e[2];
        boolean showHelp = category.equals("OSINT") || category.equals("WIFI AND NETWORK") || category.equals("TOOL DOWNLOAD") || category.equals("PROGRAMMING");
        String work = !dir.isEmpty() && new File(dir).isDirectory() ? dir : defaultOutDir();
        if (!dir.isEmpty()) installFirst = installFirst + "cd " + shellQuote(dir) + " 2>/dev/null; ";
        String run = showHelp ? "(" + cmd + " --help 2>&1 || " + cmd + " -h 2>&1) | head -n 45" : cmd;
        String full = "export M7L_TOOL=1; " + TORENV + "m7l_torenv; " + installFirst + "clear; " +
            "echo -e '\\e[1;31m  M7L TEAM\\e[0m  \\e[36m▶ " + name + "\\e[0m  \\e[33m(Tool Store)\\e[0m\\n'; " +
            run + "; echo; " +
            "echo -e '\\e[32m[M7L] Type your command here, e.g.:\\e[0m  \\e[36m" + cmd.replace("'", "") + " ...\\e[0m'; " +
            "echo -e '\\e[33m[M7L] Folder: '\"$PWD\"'\\e[0m\\n'; exec bash -l";
        startToolSession(name, full, work);
    }

    /** Download/M7L TERMUX if storage is allowed, else home. */
    private static String defaultOutDir() {
        File d = new File("/sdcard/Download/M7L TERMUX");
        if ((d.isDirectory() || d.mkdirs()) && d.canWrite()) return d.getAbsolutePath();
        return TermuxConstants.TERMUX_HOME_DIR_PATH;
    }

    private void copyAssetDir(String assetPath, File dest) throws Exception {
        String[] children = getAssets().list(assetPath);
        if (children == null || children.length == 0) {
            // it's a file
            File parent = dest.getParentFile();
            if (parent != null && !parent.exists()) parent.mkdirs();
            try (InputStream in = getAssets().open(assetPath); FileOutputStream out = new FileOutputStream(dest)) {
                byte[] buf = new byte[8192];
                int n;
                while ((n = in.read(buf)) != -1) out.write(buf, 0, n);
            }
            Os.chmod(dest.getAbsolutePath(), 0700);
            return;
        }
        if (!dest.exists()) dest.mkdirs();
        for (String c : children) copyAssetDir(assetPath + "/" + c, new File(dest, c));
    }

    // ------------------------------------------------------------------ apt with progress

    private void runApt(String title, String aptCommand) {
        if (busy) { toast(t("A task is already running", "هناك عملية قيد التنفيذ")); return; }
        if (!bootstrapReady()) { toast(t("Setting up the environment, try again in a moment", "جاري تجهيز البيئة، حاول بعد لحظات")); return; }
        busy = true;
        showProgressPanel(title);

        new Thread(() -> {
            int exit = -1;
            try {
                HashMap<String, String> env = new TermuxShellEnvironment().getEnvironment(this, false);
                env.put("DEBIAN_FRONTEND", "noninteractive");
                env.put("APT_LISTCHANGES_FRONTEND", "none");
                ProcessBuilder pb = new ProcessBuilder(TermuxConstants.TERMUX_BIN_PREFIX_DIR_PATH + "/bash", "-c", FIX + aptCommand);
                pb.directory(new File(TermuxConstants.TERMUX_HOME_DIR_PATH));
                pb.redirectErrorStream(true);
                Map<String, String> penv = pb.environment();
                penv.clear();
                penv.putAll(env);
                Process p = pb.start();
                p.getOutputStream().close();
                try (BufferedReader r = new BufferedReader(new InputStreamReader(p.getInputStream()))) {
                    String line;
                    while ((line = r.readLine()) != null) handleAptLine(line);
                }
                exit = p.waitFor();
            } catch (Exception e) {
                appendLog("ERROR: " + e.getMessage());
            }
            final int code = exit;
            ui.post(() -> finishProgress(code == 0));
        }).start();
    }

    private void handleAptLine(String line) {
        // apt Status-Fd format:  dlstatus:<n>:<percent>:<desc>  /  pmstatus:<pkg>:<percent>:<desc>
        if (line.startsWith("dlstatus:") || line.startsWith("pmstatus:")) {
            String[] parts = line.split(":", 4);
            if (parts.length >= 4) {
                float pct;
                try { pct = Float.parseFloat(parts[2]); } catch (Exception e) { pct = 0; }
                boolean dl = line.startsWith("dl");
                float overall = dl ? pct * 0.5f : 50f + pct * 0.5f;
                if (overall > targetProgress) targetProgress = Math.min(overall, 99f);
                lastStatusAt = System.currentTimeMillis();
                String desc = parts[3];
                ui.post(() -> statusView.setText((dl ? "⬇  " : "⚙  ") + desc));
            }
            return;
        }
        if (line.startsWith("dpkg-exec") || line.startsWith("media-change")) return;
        appendLog(line);
    }

    private void appendLog(String line) {
        ui.post(() -> {
            if (logView == null) return;
            CharSequence cur = logView.getText();
            String next = cur + (cur.length() > 0 ? "\n" : "") + line;
            if (next.length() > 6000) next = next.substring(next.length() - 6000);
            logView.setText(next);
            logScroll.post(() -> logScroll.fullScroll(View.FOCUS_DOWN));
        });
    }

    private View buildProgressPanel() {
        progressPanel = new LinearLayout(this);
        progressPanel.setOrientation(LinearLayout.VERTICAL);
        progressPanel.setPadding(dp(18), dp(18), dp(18), dp(18));
        progressPanel.setBackground(round(Color.parseColor("#0A1613"), dp(22), RED));
        progressPanel.setVisibility(View.GONE);

        LinearLayout top = new LinearLayout(this);
        top.setOrientation(LinearLayout.HORIZONTAL);
        top.setGravity(Gravity.CENTER_VERTICAL);
        TextView ttl = label("", 15, TEXT, true);
        ttl.setId(View.generateViewId());
        ttl.setTag("title");
        top.addView(ttl, new LinearLayout.LayoutParams(0, -2, 1f));
        percentView = label("0%", 28, CYAN, true);
        percentView.setTypeface(Typeface.MONOSPACE, Typeface.BOLD);
        percentView.setShadowLayer(14, 0, 0, CYAN);
        top.addView(percentView);
        progressPanel.addView(top);

        progressBar = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        progressBar.setMax(1000);
        GradientDrawable track = new GradientDrawable();
        track.setColor(Color.parseColor("#12241E"));
        track.setCornerRadius(dp(8));
        GradientDrawable fill = new GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT, new int[]{RED, PURPLE, CYAN});
        fill.setCornerRadius(dp(8));
        LayerDrawable ld = new LayerDrawable(new android.graphics.drawable.Drawable[]{
            track, new ClipDrawable(fill, Gravity.START, ClipDrawable.HORIZONTAL)});
        ld.setId(0, android.R.id.background);
        ld.setId(1, android.R.id.progress);
        progressBar.setProgressDrawable(ld);
        LinearLayout.LayoutParams pbl = new LinearLayout.LayoutParams(-1, dp(14));
        pbl.topMargin = dp(12);
        progressPanel.addView(progressBar, pbl);

        statusView = label("...", 12, SUBTEXT, false);
        statusView.setSingleLine(true);
        statusView.setPadding(0, dp(8), 0, dp(8));
        progressPanel.addView(statusView);

        logScroll = new ScrollView(this);
        logScroll.setBackground(round(Color.parseColor("#020504"), dp(14), CARD_STROKE));
        logView = new TextView(this);
        logView.setTypeface(Typeface.MONOSPACE);
        logView.setTextSize(10.5f);
        logView.setTextColor(Color.parseColor("#7CFFB2"));
        logView.setPadding(dp(12), dp(10), dp(12), dp(10));
        logScroll.addView(logView);
        progressPanel.addView(logScroll, new LinearLayout.LayoutParams(-1, dp(170)));
        return progressPanel;
    }

    private void showProgressPanel(String title) {
        View t = progressPanel.findViewWithTag("title");
        if (t instanceof TextView) ((TextView) t).setText(title);
        logView.setText("");
        statusView.setText(t("Starting...", "جاري البدء..."));
        statusView.setTextColor(SUBTEXT);
        percentView.setTextColor(CYAN);
        shownProgress = 0; targetProgress = 2; lastStatusAt = System.currentTimeMillis();
        progressBar.setProgress(0);
        progressPanel.setVisibility(View.VISIBLE);
        progressPanel.setScaleX(0.9f); progressPanel.setScaleY(0.9f); progressPanel.setAlpha(0f);
        progressPanel.animate().scaleX(1f).scaleY(1f).alpha(1f).setDuration(350)
            .setInterpolator(new OvershootInterpolator()).start();
        // scroll to the panel
        progressPanel.post(() -> {
            View p = (View) content.getChildAt(0);
            if (p instanceof ScrollView) ((ScrollView) p).smoothScrollTo(0, progressPanel.getTop());
        });

        // pulsing border glow
        GradientDrawable bg = (GradientDrawable) progressPanel.getBackground();
        glowAnim = ValueAnimator.ofArgb(RED, PURPLE, CYAN, RED);
        glowAnim.setDuration(2400);
        glowAnim.setRepeatCount(ValueAnimator.INFINITE);
        glowAnim.addUpdateListener(an -> bg.setStroke(dp(2), (int) an.getAnimatedValue()));
        glowAnim.start();

        tick();
    }

    private void tick() {
        if (!busy) return;
        // creep forward slowly if apt doesn't report status, so the bar always feels alive
        long idle = System.currentTimeMillis() - lastStatusAt;
        if (idle > 700 && targetProgress < 90f) targetProgress += (90f - targetProgress) * 0.01f;
        shownProgress += (targetProgress - shownProgress) * 0.12f;
        progressBar.setProgress((int) (shownProgress * 10));
        percentView.setText(String.format(java.util.Locale.US, "%d%%", (int) shownProgress));
        ui.postDelayed(this::tick, 33);
    }

    private void finishProgress(boolean ok) {
        busy = false;
        if (glowAnim != null) glowAnim.cancel();
        GradientDrawable bg = (GradientDrawable) progressPanel.getBackground();
        bg.setStroke(dp(2), ok ? GREEN : RED);
        ValueAnimator a = ValueAnimator.ofFloat(shownProgress, ok ? 100f : shownProgress);
        a.setDuration(500);
        a.setInterpolator(new AccelerateDecelerateInterpolator());
        a.addUpdateListener(an -> {
            float v = (float) an.getAnimatedValue();
            progressBar.setProgress((int) (v * 10));
            percentView.setText(String.format(java.util.Locale.US, "%d%%", (int) v));
        });
        a.start();
        percentView.setTextColor(ok ? GREEN : RED);
        percentView.setShadowLayer(14, 0, 0, ok ? GREEN : RED);
        statusView.setTextColor(ok ? GREEN : RED);
        statusView.setText(ok ? t("✔  Completed successfully", "✔  تمت العملية بنجاح") : t("✖  Failed — check the log below", "✖  فشلت العملية — راجع السجل بالأسفل"));
        percentView.animate().scaleX(1.35f).scaleY(1.35f).setDuration(180).withEndAction(() ->
            percentView.animate().scaleX(1f).scaleY(1f).setDuration(260)
                .setInterpolator(new OvershootInterpolator(3f)).start()).start();
        if (!ok) shake(progressPanel);
        if ("installed".equals(currentPage)) ui.postDelayed(() -> { if (!busy && "installed".equals(currentPage)) showInstalled(); }, 3500);
    }

    // ------------------------------------------------------------------ storage

    private void requestStorage() { storageFlow(false); }

    private void storageFlow(boolean isCallback) {
        new Thread(() -> {
            int code = isCallback ? -1 : PermissionUtils.REQUEST_GRANT_STORAGE_PERMISSION;
            boolean ok = PermissionUtils.checkAndRequestLegacyOrManageExternalStoragePermission(this, code, !isCallback);
            if (ok) {
                TermuxInstaller.setupStorageSymlinks(this);
                ui.post(() -> {
                    toast(t("✔ Storage access granted — path: ~/storage", "✔ تم منح صلاحية الملفات — المسار: ~/storage"));
                    if ("app_settings".equals(currentPage)) showAppSettings();
                });
            } else if (isCallback) {
                ui.post(() -> toast(t("Permission not granted", "لم يتم منح الصلاحية")));
            }
        }).start();
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == REQ_VPN) {
            if (resultCode == RESULT_OK) startPrivacy();
            else toast(t("VPN permission was not given", "لم يتم منح صلاحية VPN"));
            return;
        }
        if (requestCode == PermissionUtils.REQUEST_GRANT_STORAGE_PERMISSION) storageFlow(true);
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, @NonNull String[] permissions, @NonNull int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if ("app_settings".equals(currentPage)) ui.postDelayed(this::showAppSettings, 300);
        if (requestCode == PermissionUtils.REQUEST_GRANT_STORAGE_PERMISSION) storageFlow(true);
    }


    /** Keep the M7L block of ~/.bashrc up to date (welcome screen, prompt); the user's own lines are kept. */
    private void updateBashrc() {
        copyInstaller();
        try { copyAssetDir("myterm/m7l_arabic.py", new File(TermuxConstants.TERMUX_HOME_DIR_PATH + "/.m7l/m7l_arabic.py")); } catch (Exception ignored) {}
        File rc = new File(TermuxConstants.TERMUX_HOME_DIR_PATH + "/.bashrc");
        try {
            String block;
            try (InputStream in = getAssets().open("myterm/bashrc")) {
                java.io.ByteArrayOutputStream bo = new java.io.ByteArrayOutputStream();
                byte[] buf = new byte[4096]; int n;
                while ((n = in.read(buf)) != -1) bo.write(buf, 0, n);
                block = bo.toString("UTF-8").trim();
            }
            String cur = "";
            if (rc.exists()) {
                byte[] b = new byte[(int) rc.length()];
                try (java.io.FileInputStream in = new java.io.FileInputStream(rc)) { int n = 0; while (n < b.length) { int r = in.read(b, n, b.length - n); if (r < 0) break; n += r; } }
                cur = new String(b, "UTF-8");
            }
            String next;
            int a = cur.indexOf("# >>> myterm >>>"), z = cur.indexOf("# <<< myterm <<<");
            if (a >= 0 && z > a) next = cur.substring(0, a) + block + cur.substring(z + "# <<< myterm <<<".length());
            else next = cur + (cur.isEmpty() || cur.endsWith("\n") ? "" : "\n") + block + "\n";
            if (next.equals(cur)) return;
            File parent = rc.getParentFile();
            if (parent != null && !parent.exists()) parent.mkdirs();
            try (FileOutputStream o = new FileOutputStream(rc, false)) { o.write(next.getBytes("UTF-8")); }
        } catch (Exception ignored) {}
    }

    // ------------------------------------------------------------------ permissions

    private static final int REQ_LOCATION = 7702;

    /** {title, subtitle, granted?} rows; index used by grantPermission(i). */
    private Object[][] permissionRows() {
        boolean storage = Build.VERSION.SDK_INT < 23
            || checkSelfPermission(android.Manifest.permission.WRITE_EXTERNAL_STORAGE) == android.content.pm.PackageManager.PERMISSION_GRANTED
            || (Build.VERSION.SDK_INT >= 30 && android.os.Environment.isExternalStorageManager());
        boolean notif = androidx.core.app.NotificationManagerCompat.from(this).areNotificationsEnabled();
        boolean loc = Build.VERSION.SDK_INT < 23
            || checkSelfPermission(android.Manifest.permission.ACCESS_FINE_LOCATION) == android.content.pm.PackageManager.PERMISSION_GRANTED;
        boolean battery = Build.VERSION.SDK_INT < 23
            || ((android.os.PowerManager) getSystemService(POWER_SERVICE)).isIgnoringBatteryOptimizations(getPackageName());
        boolean overlay = Build.VERSION.SDK_INT < 23 || android.provider.Settings.canDrawOverlays(this);
        boolean install = Build.VERSION.SDK_INT < 26 || getPackageManager().canRequestPackageInstalls();
        return new Object[][]{
            {"📁", t("Files & storage", "الملفات والتخزين"), t("Read/write your files (~/storage)", "قراءة وكتابة ملفاتك (~/storage)"), storage},
            {"🔔", t("Notifications", "الإشعارات"), t("Keep sessions running in background", "إبقاء الجلسات تعمل في الخلفية"), notif},
            {"📍", t("Location (Wi-Fi tools)", "الموقع (أدوات الواي فاي)"), t("Needed by Android to scan Wi-Fi networks", "يحتاجه أندرويد لفحص شبكات الواي فاي"), loc},
            {"🔋", t("Ignore battery optimization", "تجاهل تحسين البطارية"), t("Stops Android from killing long tasks", "يمنع أندرويد من إيقاف المهام الطويلة"), battery},
            {"🪟", t("Display over other apps", "الظهور فوق التطبيقات"), t("Lets tools open the terminal from background", "يسمح للأدوات بفتح الطرفية من الخلفية"), overlay},
            {"📦", t("Install apps", "تثبيت التطبيقات"), t("Install APKs built or downloaded by tools", "تثبيت ملفات APK التي تنزلها الأدوات"), install},
        };
    }

    private View buildPermissionsBox() {
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(dp(12), dp(10), dp(12), dp(12));
        box.setBackground(round(CARD, dp(22), CARD_STROKE));
        Object[][] rows = permissionRows();
        int missing = 0;
        for (int i = 0; i < rows.length; i++) {
            final int idx = i;
            boolean ok = (Boolean) rows[i][3];
            if (!ok) missing++;
            LinearLayout r = new LinearLayout(this);
            r.setOrientation(LinearLayout.HORIZONTAL);
            r.setGravity(Gravity.CENTER_VERTICAL);
            r.setPadding(dp(6), dp(10), dp(6), dp(10));
            r.addView(label((String) rows[i][0], 20, Color.WHITE, false), new LinearLayout.LayoutParams(dp(36), -2));
            LinearLayout txt = new LinearLayout(this);
            txt.setOrientation(LinearLayout.VERTICAL);
            txt.addView(label((String) rows[i][1], 14.5f, TEXT, true));
            txt.addView(label((String) rows[i][2], 11.5f, SUBTEXT, false));
            r.addView(txt, new LinearLayout.LayoutParams(0, -2, 1f));
            TextView st = label(ok ? "✔" : t("Allow", "سماح"), ok ? 18 : 13, ok ? GREEN : Color.WHITE, true);
            st.setGravity(Gravity.CENTER);
            if (!ok) {
                st.setPadding(dp(14), dp(7), dp(14), dp(7));
                GradientDrawable g = new GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT, new int[]{RED, PURPLE});
                g.setCornerRadius(dp(12));
                st.setBackground(g);
                pressable(r, v -> grantPermission(idx));
            }
            r.addView(st);
            box.addView(r);
        }
        if (missing > 0) {
            TextView all = pill("⚡ " + t("Allow all missing", "سماح بكل الناقص") + " (" + missing + ")", GREEN);
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
            lp.topMargin = dp(8);
            all.setOnClickListener(v -> {
                Object[][] rs = permissionRows();
                for (int i = 0; i < rs.length; i++) if (!(Boolean) rs[i][3]) { grantPermission(i); return; }
            });
            box.addView(all, lp);
        } else {
            TextView done = label("✔  " + t("All permissions granted", "تم منح كل الصلاحيات"), 13, GREEN, true);
            done.setGravity(Gravity.CENTER);
            done.setPadding(0, dp(8), 0, dp(4));
            box.addView(done);
        }
        return box;
    }

    private void grantPermission(int i) {
        String pkg = "package:" + getPackageName();
        try {
            switch (i) {
                case 0: requestStorage(); break;
                case 1:
                    if (Build.VERSION.SDK_INT >= 26) {
                        startActivity(new Intent(android.provider.Settings.ACTION_APP_NOTIFICATION_SETTINGS)
                            .putExtra(android.provider.Settings.EXTRA_APP_PACKAGE, getPackageName()));
                    } else {
                        startActivity(new Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS, android.net.Uri.parse(pkg)));
                    }
                    break;
                case 2:
                    if (Build.VERSION.SDK_INT >= 23) requestPermissions(new String[]{
                        android.Manifest.permission.ACCESS_FINE_LOCATION, android.Manifest.permission.ACCESS_COARSE_LOCATION}, REQ_LOCATION);
                    break;
                case 3:
                    startActivity(new Intent(android.provider.Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, android.net.Uri.parse(pkg)));
                    break;
                case 4:
                    startActivity(new Intent(android.provider.Settings.ACTION_MANAGE_OVERLAY_PERMISSION, android.net.Uri.parse(pkg)));
                    break;
                case 5:
                    if (Build.VERSION.SDK_INT >= 26)
                        startActivity(new Intent(android.provider.Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, android.net.Uri.parse(pkg)));
                    break;
            }
        } catch (Exception e) {
            startActivity(new Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS, android.net.Uri.parse(pkg)));
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        // returning from a system settings screen -> refresh permission status
        if ("app_settings".equals(currentPage)) showAppSettings();
        else if (currentPage.startsWith("cat:")) showCategory(currentPage.substring(4));
    }


    /** Python prints Arabic correctly (joined letters, right order): installs ~/.m7l/m7l_arabic.py as a .pth hook. */
    static final String ARABIC_SH = "for d in \"$PREFIX\"/lib/python3*/site-packages; do [ -d \"$d\" ] && [ -f ~/.m7l/m7l_arabic.py ] && { cmp -s ~/.m7l/m7l_arabic.py \"$d/m7l_arabic.py\" || cp ~/.m7l/m7l_arabic.py \"$d/\"; [ -f \"$d/m7l_arabic.pth\" ] || echo 'import m7l_arabic' > \"$d/m7l_arabic.pth\"; }; done 2>/dev/null; ";

    /** Source ~/.m7l/tor_env only while the Tor proxy really listens; a stale file (app killed) is removed. */
    private static final String TORENV = "m7l_torenv() { [ -f ~/.m7l/tor_env ] || return 1; if (exec 3<>/dev/tcp/127.0.0.1/8118) 2>/dev/null; then . ~/.m7l/tor_env; else rm -f ~/.m7l/tor_env; unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY all_proxy M7L_TOR; return 1; fi; }; ";

    /** Settings → "Download basic tools": Termux packages first, then pip libraries (smartInstall picks pkg/pip). */
    private static final String BASIC_TOOLS =
        "python python-pip git curl wget openssl-tool nmap ffmpeg dnsutils whois traceroute iproute2 net-tools " +
        "nodejs php ruby clang make zip unzip tar nano vim jq aria2 termux-api tor proot imagemagick " +
        "python-pillow python-numpy python-cryptography " +
        "requests beautifulsoup4 dnspython yt-dlp gallery-dl rich colorama phonenumbers python-whois qrcode exifread speedtest-cli";

    /** Opens a terminal page that installs every basic tool one by one, so the whole download is visible live. */
    private void downloadBasicTools() {
        if (!bootstrapReady()) { toast(t("Setting up the environment, try again in a moment", "جاري تجهيز البيئة، حاول بعد لحظات")); return; }
        copyInstaller();
        String cmd = "export M7L_TOOL=1 M7L_GUI=1; " + TORENV + "m7l_torenv; clear; " +
            "echo -e '\\e[1;31m  M7L TEAM\\e[0m  \\e[36m⚡ Download basic tools / تحميل الأدوات الأساسية\\e[0m'; " +
            ". ~/.m7l/m7l_install.sh; m7l_many " + BASIC_TOOLS + "; echo; read -p '[M7L] Press Enter to close...' _";
        startToolSession(t("Basic tools", "الأدوات الأساسية"), cmd, TermuxConstants.TERMUX_HOME_DIR_PATH);
    }

    private void copyInstaller() {
        try { copyAssetDir("myterm/m7l_install.sh", new File(TermuxConstants.TERMUX_HOME_DIR_PATH + "/.m7l/m7l_install.sh")); } catch (Exception ignored) {}
    }

    // ------------------------------------------------------------------ installed tools page

    private static final String[] BASIC_PIP = {"requests", "beautifulsoup4", "dnspython", "yt-dlp", "gallery-dl", "rich", "colorama", "phonenumbers", "python-whois", "qrcode", "exifread", "speedtest-cli"};

    private boolean isPipName(String n) { for (String x : BASIC_PIP) if (x.equals(n)) return true; return false; }

    private void showInstalled() {
        Status st = status();
        LinearLayout list = vlist();
        list.addView(sectionBanner(t("INSTALLED TOOLS", "الأدوات المثبتة")));
        java.util.List<String> progs = new java.util.ArrayList<>(), libs = new java.util.ArrayList<>(), missing = new java.util.ArrayList<>();
        for (String n : BASIC_TOOLS.trim().split("\\s+")) {
            if (isPipName(n) || (n.startsWith("python-") && !n.equals("python-pip"))) libs.add(n); else progs.add(n);
        }
        int have = 0, all = progs.size() + libs.size();
        for (String n : progs) if (st.pkgs.contains(n)) have++; else missing.add(n);
        for (String n : libs) if (libInstalled(st, n)) have++; else missing.add(n);

        TextView sum = label("✔ " + have + " / " + all + t(" installed", " مثبتة") + "   •   ✖ " + missing.size() + t(" not installed", " غير مثبتة"),
            14, have == all ? GREEN : TEXT, true);
        sum.setPadding(dp(6), dp(4), dp(6), dp(6));
        list.addView(sum);
        if (!missing.isEmpty()) {
            String names = android.text.TextUtils.join(" ", missing);
            list.addView(bigCardInfo("⬇", t("Install all missing", "تثبيت كل الناقص") + " (" + missing.size() + ")", names, RED,
                v -> runInstallFrom(t("Installing missing tools", "تثبيت الأدوات الناقصة"), names)), cardLp());
        }
        TextView h1 = label("🧰  " + t("Programs (pkg)", "البرامج (pkg)"), 15, SUBTEXT, true);
        h1.setPadding(dp(6), dp(14), dp(6), dp(4));
        list.addView(h1);
        for (String n : progs) list.addView(installedRow(n, "pkg", st.pkgs.contains(n)), cardLp());
        TextView h2 = label("📚  " + t("Libraries (Python)", "المكتبات (بايثون)"), 15, SUBTEXT, true);
        h2.setPadding(dp(6), dp(14), dp(6), dp(4));
        list.addView(h2);
        for (String n : libs) list.addView(installedRow(n, isPipName(n) ? "pip" : "pkg", libInstalled(st, n)), cardLp());
        list.addView(buildProgressPanel(), cardLp());
        setPage("installed", t("Installed tools", "الأدوات المثبتة"), scroll(list));
    }

    private boolean libInstalled(Status st, String n) {
        return st.pkgs.contains(n) || st.pkgs.contains("python-" + n) || st.pips.contains(Status.norm(n.startsWith("python-") && !isPipName(n) ? n.substring(7) : n));
    }

    private View installedRow(String name, String how, boolean ok) {
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER_VERTICAL);
        row.setPadding(dp(16), dp(12), dp(12), dp(12));
        row.setBackground(round(CARD, dp(18), ok ? Color.parseColor("#1F3B2A") : CARD_STROKE));
        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        col.addView(label(name, 15, TEXT, true));
        col.addView(label((ok ? "✔ " + t("Installed", "مثبت") : "✖ " + t("Not installed", "غير مثبت")) + "  •  " + how, 12, ok ? GREEN : RED, false));
        row.addView(col, new LinearLayout.LayoutParams(0, -2, 1f));
        TextView btn = pill(ok ? t("Reinstall", "إعادة") : t("Install", "تثبيت"), ok ? SUBTEXT : RED);
        btn.setOnClickListener(v -> runInstallFrom((ok ? t("Reinstalling: ", "إعادة تثبيت: ") : t("Installing: ", "تثبيت: ")) + name, name));
        row.addView(btn);
        return row;
    }

    private void runInstallFrom(String title, String names) {
        runApt(title, "apt-get -o APT::Status-Fd=1 update; " + smartInstall(names));
        ui.postDelayed(() -> { View pp = progressPanel; if (pp != null && pp.getParent() != null) pp.requestRectangleOnScreen(new android.graphics.Rect(0, 0, pp.getWidth(), pp.getHeight()), false); }, 400);
    }

    /** Shell function m7l_apt PKG: install, and if the mirror is out of date (404) refresh the lists,
     *  then switch to the official Termux mirror and try again. */
    static final String APT_FIX =
        "m7l_apt() { apt-get ${M7L_FD--o APT::Status-Fd=1} " + DPKG_OPTS + "-y install \"$@\" && return 0; " +
        "echo '[M7L] Download failed - refreshing package lists and retrying...'; apt-get ${M7L_FD--o APT::Status-Fd=1} update; " +
        "apt-get ${M7L_FD--o APT::Status-Fd=1} " + DPKG_OPTS + "-y --fix-missing install \"$@\" && return 0; " +
        "echo '[M7L] This mirror is broken - switching to the official Termux mirror...'; " +
        "echo 'deb https://packages-cf.termux.dev/apt/termux-main stable main' > \"$PREFIX/etc/apt/sources.list\"; " +
        "rm -f \"$PREFIX/etc/termux/chosen_mirrors\" 2>/dev/null; apt-get ${M7L_FD--o APT::Status-Fd=1} update; " +
        "apt-get ${M7L_FD--o APT::Status-Fd=1} " + DPKG_OPTS + "-y --fix-missing install \"$@\"; }; ";

    /** For each name: pkg if it exists, else python-NAME from pkg, else pip. Exit code 1 if any failed. */
    private static String smartInstall(String names) {
        return APT_FIX + "m7l_inst() { n=\"$1\"; " +
            "if apt-cache show \"$n\" >/dev/null 2>&1; then m7l_apt \"$n\"; " +
            "elif apt-cache show \"python-$n\" >/dev/null 2>&1; then echo \"[M7L] $n -> python-$n (pkg)\"; m7l_apt \"python-$n\"; " +
            "else echo \"[M7L] $n is not in pkg -> trying pip\"; " +
            "command -v python >/dev/null 2>&1 || m7l_apt python; " +
            "python -m pip install --disable-pip-version-check \"$n\" || " +
            "python -m pip install --disable-pip-version-check --break-system-packages \"$n\"; fi; }; " +
            "rc=0; for n in " + names + "; do m7l_inst \"$n\" || { echo \"[M7L] FAILED: $n\"; rc=1; }; done; exit $rc";
    }

    // ------------------------------------------------------------------ helpers

    private void openTerminal() {
        startActivity(new Intent(this, TermuxActivity.class));
    }

    private boolean bootstrapReady() {
        return new File(TermuxConstants.TERMUX_BIN_PREFIX_DIR_PATH + "/bash").exists();
    }

    private static String sanitizePkgs(String in) {
        StringBuilder sb = new StringBuilder();
        for (String t : in.trim().split("\\s+")) {
            if (t.matches("[A-Za-z0-9][A-Za-z0-9.+_-]*")) sb.append(sb.length() > 0 ? " " : "").append(t.toLowerCase());
        }
        return sb.toString();
    }

    private static String shellQuote(String s) {
        return "'" + s.replace("'", "'\\''") + "'";
    }

    private void toast(String s) { Toast.makeText(this, s, Toast.LENGTH_SHORT).show(); }

    private int dp(float v) { return (int) (v * getResources().getDisplayMetrics().density + 0.5f); }

    private GradientDrawable round(int color, int radius, int stroke) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(radius);
        d.setStroke(dp(1.2f), stroke);
        return d;
    }

    private LinearLayout vlist() {
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setPadding(dp(14), dp(12), dp(14), dp(40));
        return l;
    }

    private ScrollView scroll(View v) {
        ScrollView s = new ScrollView(this);
        s.setFillViewport(true);
        s.addView(v);
        return s;
    }

    private LinearLayout.LayoutParams cardLp() {
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
        lp.topMargin = dp(8); lp.bottomMargin = dp(8);
        return lp;
    }

    private TextView label(String s, float size, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setText(s);
        t.setTextSize(size);
        t.setTextColor(color);
        t.setTypeface(Typeface.MONOSPACE, bold ? Typeface.BOLD : Typeface.NORMAL);
        return t;
    }

    private TextView pill(String s, int color) {
        TextView t = label(s, 15, Color.WHITE, true);
        t.setGravity(Gravity.CENTER);
        t.setPadding(dp(20), dp(12), dp(20), dp(12));
        GradientDrawable d = new GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT, new int[]{color, PURPLE});
        d.setCornerRadius(dp(16));
        t.setBackground(d);
        return t;
    }

    private View sectionBanner(String text) {
        TextView t = label("◢ " + text + " ◣", 20, GREEN, true);
        t.setGravity(Gravity.CENTER);
        t.setLetterSpacing(0.08f);
        t.setShadowLayer(dp(10), 0, 0, GREEN);
        t.setPadding(dp(16), dp(16), dp(16), dp(16));
        t.setBackground(round(Color.argb(190, 5, 13, 11), dp(14), GREEN));
        LinearLayout.LayoutParams lp = cardLp();
        lp.bottomMargin = dp(14);
        t.setLayoutParams(lp);
        return t;
    }

    /** Square-ish card for the 2-column home grid. */
    private View tileCard(String icon, String title, String sub, int accent, View.OnClickListener click) {
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.VERTICAL);
        c.setGravity(Gravity.CENTER_HORIZONTAL);
        c.setPadding(dp(8), dp(12), dp(8), dp(10));
        c.setBackground(round(Color.argb(215, 10, 22, 19), dp(16), accent));
        c.addView(iconBox(icon, title, accent, 44));
        TextView tt = label(title, 12.5f, TEXT, true);
        tt.setGravity(Gravity.CENTER);
        tt.setPadding(0, dp(7), 0, dp(2));
        c.addView(tt);
        pressable(c, click);
        return c;
    }

    /** Two cards side by side. */
    private void grid2(LinearLayout list, List<View> tiles) {
        for (int i = 0; i < tiles.size(); i += 2) {
            if (i + 1 == tiles.size()) {   // odd one out: a full-width tile with the normal height, not a tall half box
                LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2);
                lp.setMargins(0, dp(6), 0, dp(6));
                list.addView(tiles.get(i), lp);
                break;
            }
            LinearLayout row = new LinearLayout(this);
            row.setOrientation(LinearLayout.HORIZONTAL);
            for (int k = 0; k < 2; k++) {
                LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, -1, 1f);
                lp.setMargins(k == 0 ? 0 : dp(6), dp(6), k == 0 ? dp(6) : 0, dp(6));
                if (i + k < tiles.size()) row.addView(tiles.get(i + k), lp);
                else row.addView(new View(this), lp);
            }
            list.addView(row, new LinearLayout.LayoutParams(-1, -2));
        }
    }

    /** A row with the icon and the name only. */
    private View bigCard(String icon, String title, String sub, int accent, View.OnClickListener click) { return bigCardInfo(icon, title, null, accent, click); }

    /** Same row with one status line under the name (used where the line is real information, not a description). */
    private View bigCardInfo(String icon, String title, String sub, int accent, View.OnClickListener click) {
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.HORIZONTAL);
        c.setGravity(Gravity.CENTER_VERTICAL);
        c.setPadding(dp(14), dp(13), dp(14), dp(13));
        c.setBackground(round(Color.argb(215, 10, 22, 19), dp(18), accent));
        c.setLayoutParams(cardLp());
        c.addView(iconBox(icon, title, accent, 50));
        LinearLayout txt = new LinearLayout(this);
        txt.setOrientation(LinearLayout.VERTICAL);
        txt.setPadding(dp(14), 0, dp(8), 0);
        txt.addView(label(title, 16.5f, TEXT, true));
        if (sub != null && !sub.isEmpty()) {
            TextView s = label(sub, 12, accent == SUBTEXT ? SUBTEXT : accent, false);
            s.setPadding(0, dp(4), 0, 0);
            txt.addView(s);
        }
        c.addView(txt, new LinearLayout.LayoutParams(0, -2, 1f));
        c.addView(label("›", 26, accent == SUBTEXT ? SUBTEXT : accent, false));
        pressable(c, click);
        return c;
    }

    /** One drawn line-icon in the card's colour inside a dark rounded box – the same style for every entry. */
    private View iconBox(String icon, String title, int accent, int sizeDp) {
        String key;
        switch (icon) {
            case "⚙️": case "⚙": key = "gear"; break;
            case "🧰": key = "grid"; break;
            case "🛡️": case "🛡": key = "shield"; break;
            case "🖥": key = "monitor"; break;
            case ">_": key = "terminal"; break;
            case "🧅": key = "onion"; break;
            case "🔄": key = "refresh"; break;
            case "⬆️": case "⬆": key = "upgrade"; break;
            case "⚡": key = "bolt"; break;
            case "📁": key = "folder"; break;
            case "📦": key = "box"; break;
            case "🧹": key = "broom"; break;
            case "⬇": key = "download"; break;
            default: key = icon.startsWith("ic:") ? icon.substring(3) : M7LIcon.keyFor(title);
        }
        int col = accent == SUBTEXT ? GREEN : accent;
        FrameLayout box = new FrameLayout(this);
        GradientDrawable bg = new GradientDrawable(GradientDrawable.Orientation.TL_BR,
            new int[]{Color.argb(70, Color.red(col), Color.green(col), Color.blue(col)), Color.parseColor("#050D0B")});
        bg.setCornerRadius(dp(sizeDp * 0.3f));
        bg.setStroke(dp(1.2f), Color.argb(170, Color.red(col), Color.green(col), Color.blue(col)));
        box.setBackground(bg);
        int pad = dp(sizeDp * 0.22f);
        box.setPadding(pad, pad, pad, pad);
        box.addView(new M7LIcon(this, key, col), new FrameLayout.LayoutParams(-1, -1));
        box.setLayoutParams(new LinearLayout.LayoutParams(dp(sizeDp), dp(sizeDp)));
        return box;
    }

    private View toolCard(String path) {
        String name = path.substring(path.lastIndexOf('/') + 1);
        String[] info = nativeInfo(name);
        if (info != null) {
            String title = t(info[0], info[1].isEmpty() ? info[0] : info[1]);
            String sub = "0".equals(info[2]) ? "▶ " + t("Open", "تشغيل") : "☰ " + info[2] + t(" tools • app list", " أداة • قائمة بالتطبيق");
            View c = bigCard("🧰", title, sub, RED, v -> startActivity(new Intent(this, M7LToolsActivity.class).putExtra("folder", path)));
            c.setTag((name + " " + info[0] + " " + info[1]).toLowerCase());
            return c;
        }
        List<String> scripts = listScripts(path);
        String sub = scripts.isEmpty() ? t("No script", "لا يوجد سكربت") : android.text.TextUtils.join(" • ", scripts);
        View c = bigCard("📁", name, "▶ " + sub, RED, v -> runTool(path));
        c.setTag(name.toLowerCase());
        return c;
    }

    private static Map<String, String[]> nativeCache;

    /** folder → {english title, arabic title, number of tools} from assets/tool/catalog_native.json */
    private String[] nativeInfo(String folder) {
        if (nativeCache == null) {
            nativeCache = new HashMap<>();
            try (InputStream in = getAssets().open(TOOLS_ASSET_DIR + "/catalog_native.json")) {
                java.io.ByteArrayOutputStream bo = new java.io.ByteArrayOutputStream();
                byte[] b = new byte[16384]; int n;
                while ((n = in.read(b)) > 0) bo.write(b, 0, n);
                org.json.JSONArray a = new org.json.JSONArray(bo.toString("UTF-8"));
                for (int i = 0; i < a.length(); i++) {
                    org.json.JSONObject e = a.getJSONObject(i);
                    org.json.JSONArray subs = e.optJSONArray("subs");
                    nativeCache.put(e.optString("folder"), new String[]{e.optString("en"), e.optString("ar"), String.valueOf(subs == null ? 0 : subs.length())});
                }
            } catch (Exception ignored) {}
        }
        return nativeCache.get(folder);
    }

    private int nativeToolCount() {
        nativeInfo("");
        int n = 0;
        for (String[] v : nativeCache.values()) n += Math.max(1, Integer.parseInt(v[2]));
        return n;
    }

    private void pressable(View v, View.OnClickListener click) {
        v.setClickable(true);
        v.setOnTouchListener((view, e) -> {
            switch (e.getAction()) {
                case android.view.MotionEvent.ACTION_DOWN:
                    view.animate().scaleX(0.96f).scaleY(0.96f).setDuration(90).start(); break;
                case android.view.MotionEvent.ACTION_UP:
                case android.view.MotionEvent.ACTION_CANCEL:
                    view.animate().scaleX(1f).scaleY(1f).setDuration(160)
                        .setInterpolator(new OvershootInterpolator(2.5f)).start(); break;
            }
            return false;
        });
        v.setOnClickListener(click);
    }

    private void staggerIn(ViewGroup g) {
        for (int i = 0; i < g.getChildCount(); i++) {
            View c = g.getChildAt(i);
            if (c.getVisibility() != View.VISIBLE) continue;
            if (i > 14) break;   // only animate what is on screen; long lists appear instantly
            final float keepAlpha = c.getAlpha();
            c.setAlpha(0f);
            c.setTranslationX(dp(40));
            c.animate().alpha(keepAlpha).translationX(0).setStartDelay(45L * i + 60).setDuration(320)
                .setInterpolator(new DecelerateInterpolator()).start();
        }
    }

    private void shake(View v) {
        ObjectAnimator.ofFloat(v, "translationX", 0, 18, -18, 12, -12, 6, -6, 0).setDuration(450).start();
    }

    @SuppressWarnings("unused")
    private static String join(List<String> l) { return Arrays.toString(l.toArray()); }
}
