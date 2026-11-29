package com.termux.app;

import android.app.AlertDialog;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.LinearGradient;
import android.graphics.Shader;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.Editable;
import android.text.InputType;
import android.text.SpannableStringBuilder;
import android.text.Spanned;
import android.text.TextPaint;
import android.text.TextWatcher;
import android.text.method.LinkMovementMethod;
import android.text.style.ClickableSpan;
import android.text.style.ForegroundColorSpan;
import android.text.style.StyleSpan;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.view.inputmethod.EditorInfo;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.HorizontalScrollView;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;
import androidx.appcompat.app.AppCompatActivity;
import com.termux.shared.net.uri.UriUtils;
import com.termux.shared.termux.TermuxConstants;
import com.termux.shared.termux.TermuxConstants.TERMUX_APP.TERMUX_SERVICE;
import com.termux.shared.termux.shell.command.environment.TermuxShellEnvironment;
import org.json.JSONArray;
import org.json.JSONObject;
import org.json.JSONTokener;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * M7L tools as a native app: categories → suites → tools, all as lists inside the app.
 * Formula tools and web lookups run with native forms; every other tool runs in the built-in
 * console (output, colors, an input line and quick buttons) without opening the terminal.
 */
public class M7LToolsActivity extends AppCompatActivity {

    private static final int BG = Color.parseColor("#03070A");
    private static final int CARD = Color.parseColor("#0A1613");
    private static final int CARD2 = Color.parseColor("#050D0B");
    private static final int STROKE = Color.parseColor("#1D3A31");
    private static final int TEXT = Color.parseColor("#D4FFEE");
    private static final int SUB = Color.parseColor("#5FA88A");
    private static final int RED = Color.parseColor("#FF2E4D");
    private static final int CYAN = Color.parseColor("#00E5FF");
    private static final int PURPLE = Color.parseColor("#B46CFF");
    private static final int GREEN = Color.parseColor("#00FF9C");
    private static final int AMBER = Color.parseColor("#FFB300");
    private static final int BLUE = Color.parseColor("#4D9CFF");
    private static final int[] ACCENTS = {RED, CYAN, PURPLE, GREEN, AMBER, BLUE};

    private static final String HOME = TermuxConstants.TERMUX_HOME_DIR_PATH;

    private final Handler ui = new Handler(Looper.getMainLooper());
    private boolean ar;
    private JSONArray catalog = new JSONArray();
    private FrameLayout content;
    private TextView topTitle, topSub;
    private final ArrayDeque<Runnable> history = new ArrayDeque<>();
    private Runnable current;

    // console state
    private Process proc;
    private OutputStream procIn;
    private ExecutorService writer;
    private Runnable onProcEnd;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        try {
            getWindow().setStatusBarColor(BG);
            getWindow().setNavigationBarColor(BG);
            getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
        } catch (Exception ignored) {}
        ar = readLang();
        loadCatalog();

        FrameLayout frame = new FrameLayout(this);
        frame.setBackgroundColor(BG);
        View rain = new MatrixView(this);
        rain.setAlpha(0.55f);
        frame.addView(rain, new FrameLayout.LayoutParams(-1, -1));
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.addView(topBar());
        content = new FrameLayout(this);
        root.addView(content, new LinearLayout.LayoutParams(-1, 0, 1f));
        frame.addView(root, new FrameLayout.LayoutParams(-1, -1));
        frame.addView(new ScanlineView(this), new FrameLayout.LayoutParams(-1, -1));
        setContentView(frame);
        glitchLoop();

        String folder = getIntent().getStringExtra("folder");
        String cat = getIntent().getStringExtra("cat");
        JSONObject e = folder != null ? findSuite(folder) : null;
        if (e != null) go(() -> showSuite(e));
        else if (cat != null && !cat.isEmpty()) go(() -> showCategory(cat));
        else go(this::showCategories);
    }

    // ------------------------------------------------------------------ data

    private boolean readLang() {
        try {
            File f = new File(HOME + "/.m7l/lang");
            if (f.exists()) return new String(readAll(new java.io.FileInputStream(f)), "UTF-8").trim().toLowerCase().startsWith("ar");
        } catch (Exception ignored) {}
        return java.util.Locale.getDefault().getLanguage().startsWith("ar");
    }

    private String t(String en, String arText) { return ar && arText != null && !arText.isEmpty() ? arText : en; }

    private String tr(JSONObject o, String key) {
        String en = o.optString(key, "");
        String a = o.optString(key + "_ar", "");
        if (key.equals("en")) { en = o.optString("en", ""); a = o.optString("ar", ""); }
        return t(en, a);
    }

    private void loadCatalog() {
        try (InputStream in = getAssets().open("tool/catalog_native.json")) {
            catalog = new JSONArray(new String(readAll(in), "UTF-8"));
        } catch (Exception e) {
            catalog = new JSONArray();
        }
    }

    private JSONObject findSuite(String folder) {
        String f = folder.contains("/") ? folder.substring(folder.lastIndexOf('/') + 1) : folder;
        for (int i = 0; i < catalog.length(); i++) {
            JSONObject e = catalog.optJSONObject(i);
            if (e != null && f.equals(e.optString("folder"))) return e;
        }
        return null;
    }

    private List<String> categories() {
        List<String> out = new ArrayList<>();
        for (int i = 0; i < catalog.length(); i++) {
            String c = catalog.optJSONObject(i).optString("cat");
            if (!out.contains(c)) out.add(c);
        }
        return out;
    }

    private List<JSONObject> suitesOf(String cat) {
        List<JSONObject> out = new ArrayList<>();
        for (int i = 0; i < catalog.length(); i++) {
            JSONObject e = catalog.optJSONObject(i);
            if (cat.equals(e.optString("cat"))) out.add(e);
        }
        return out;
    }

    private int toolCount(JSONObject e) {
        JSONArray s = e.optJSONArray("subs");
        return s == null || s.length() == 0 ? 1 : s.length();
    }

    private boolean isNative(JSONObject sub) {
        JSONObject sp = sub.optJSONObject("spec");
        if (sp == null) return false;
        String eng = sp.optString("engine");
        if (eng.equals("calc") || eng.equals("conv") || eng.equals("table") || eng.equals("traffic")) return true;
        if (eng.equals("api")) return M7LToolsEngine.transformSupported(sp.isNull("transform") ? null : sp.optString("transform"));
        return false;
    }

    private String catLabel(String c) {
        switch (c) {
            case "OSINT": return t("OSINT & lookups", "OSINT والتحري");
            case "WIFI AND NETWORK": return t("Wi-Fi & network", "الواي فاي والشبكات");
            case "TOOL DOWNLOAD": return t("Downloads", "التحميل");
            case "MEDIA": return t("Media: video, audio, images", "الوسائط: فيديو وصوت وصور");
            case "OTHER": return t("Everyday tools", "أدوات يومية");
            case "TOOLS OTHER": return t("More tools", "أدوات منوعة");
            case "PROGRAMMING": return t("Programming", "البرمجة");
        }
        return c;
    }

    private static String catIcon(String c) {
        String l = c.toLowerCase();
        if (l.contains("osint")) return "osint";
        if (l.contains("wifi") || l.contains("network")) return "radar";
        if (l.contains("download")) return "download";
        if (l.contains("media")) return "media";
        if (l.contains("tools other")) return "grid";
        if (l.contains("other")) return "wand";
        return "bolt";
    }

    private String suiteIcon(JSONObject e) { return M7LIcon.keyFor(e.optString("folder"), e.optString("en")); }

    private String subIcon(JSONObject s) { return M7LIcon.keyFor(s.optString("name"), s.optString("en")); }

    private View icon(String key, int color, int sizeDp) {
        View v = new M7LIcon(this, key, color);
        v.setLayoutParams(new LinearLayout.LayoutParams(dp(sizeDp), dp(sizeDp)));
        return v;
    }

    // ------------------------------------------------------------------ navigation

    private void go(Runnable page) {
        if (current != null) history.push(current);
        current = page;
        page.run();
    }

    @Override
    public void onBackPressed() {
        if (proc != null) {
            new M7LFx.Dlg(this)
                .setTitle(t("Stop the tool?", "إيقاف الأداة؟"))
                .setPositiveButton(t("Stop", "إيقاف"), (d, w) -> { stopProc(); back(); })
                .setNegativeButton(t("Stay", "بقاء"), null)
                .show();
            return;
        }
        back();
    }

    private void back() {
        if (history.isEmpty()) { finish(); return; }
        current = history.pop();
        current.run();
    }

    @Override
    protected void onDestroy() {
        stopProc();
        if (healthPool != null) healthPool.shutdownNow();
        super.onDestroy();
    }

    private void setPage(String title, String sub, View v) {
        topTitle.setText(title);
        topSub.setText(sub);
        topSub.setVisibility(sub == null || sub.isEmpty() ? View.GONE : View.VISIBLE);
        content.removeAllViews();
        content.addView(v, new FrameLayout.LayoutParams(-1, -1));
        v.setAlpha(0f);
        v.setTranslationY(dp(14));
        v.animate().alpha(1f).translationY(0).setDuration(220).start();
    }

    // ------------------------------------------------------------------ pages

    private void showCategories() {
        LinearLayout list = vlist();
        int suites = catalog.length(), tools = 0, nat = 0;
        for (int i = 0; i < catalog.length(); i++) {
            JSONObject e = catalog.optJSONObject(i);
            tools += toolCount(e);
            JSONArray s = e.optJSONArray("subs");
            if (s != null) for (int k = 0; k < s.length(); k++) if (isNative(s.optJSONObject(k))) nat++;
        }
        list.addView(hero("grid", "M7L TOOLS", t(tools + " tools • " + suites + " groups • " + nat + " with a native screen",
            tools + " أداة • " + suites + " مجموعة • " + nat + " بواجهة أصلية")));

        EditText search = searchBox(t("🔍  Search all tools…", "🔍  ابحث في كل الأدوات…"));
        list.addView(search, lp(-1, -2, 0, 6, 0, 10));
        LinearLayout grid = new LinearLayout(this);
        grid.setOrientation(LinearLayout.VERTICAL);
        LinearLayout results = new LinearLayout(this);
        results.setOrientation(LinearLayout.VERTICAL);
        list.addView(grid);
        list.addView(results);

        List<View> tiles = new ArrayList<>();
        int ci = 0;
        for (String c : categories()) {
            List<JSONObject> ss = suitesOf(c);
            int n = 0;
            for (JSONObject e : ss) n += toolCount(e);
            int acc = ACCENTS[ci++ % ACCENTS.length];
            tiles.add(tile(catIcon(c), catLabel(c), ss.size() + t(" groups", " مجموعة") + " • " + n + t(" tools", " أداة"), acc, v -> go(() -> showCategory(c))));
        }
        grid2(grid, tiles);
        grid.addView(row("health", t("Check all online tools", "فحص كل أدوات الإنترنت"), t("Tests every web lookup now and shows which work", "يجرب كل أداة أونلاين الحين ويوريك الشغالة"),
            "▶", AMBER, v -> go(this::showHealth)));

        search.addTextChangedListener(new SimpleWatcher(q -> {
            grid.setVisibility(q.isEmpty() ? View.VISIBLE : View.GONE);
            results.removeAllViews();
            if (q.isEmpty()) return;
            searchInto(results, q, null);
        }));
        setPage(t("Tools", "الأدوات"), t("Pick a section", "اختر القسم"), scroll(list));
    }

    private void showCategory(String cat) {
        LinearLayout list = vlist();
        List<JSONObject> ss = suitesOf(cat);
        int n = 0;
        for (JSONObject e : ss) n += toolCount(e);
        list.addView(hero(catIcon(cat), catLabel(cat), ss.size() + t(" groups • ", " مجموعة • ") + n + t(" tools", " أداة")));
        EditText search = searchBox(t("🔍  Search in this section…", "🔍  ابحث في هذا القسم…"));
        list.addView(search, lp(-1, -2, 0, 6, 0, 10));
        LinearLayout grid = new LinearLayout(this);
        grid.setOrientation(LinearLayout.VERTICAL);
        LinearLayout results = new LinearLayout(this);
        results.setOrientation(LinearLayout.VERTICAL);
        list.addView(grid);
        list.addView(results);

        List<View> groups = new ArrayList<>(), singles = new ArrayList<>();
        int ci = 0;
        for (JSONObject e : ss) {
            int acc = ACCENTS[ci++ % ACCENTS.length];
            JSONArray subs = e.optJSONArray("subs");
            boolean single = subs == null || subs.length() == 0;
            String sub = single ? "▶ " + t("Open", "تشغيل") : subs.length() + t(" tools", " أداة");
            View tl = tile(suiteIcon(e), tr(e, "en"), sub, acc,
                v -> { if (single) openStandalone(e); else go(() -> showSuite(e)); });
            (single ? singles : groups).add(tl);
        }
        if (!groups.isEmpty()) { grid.addView(groupLabel("🧰  " + t("Tool groups", "مجموعات الأدوات"), RED)); grid2(grid, groups); }
        if (!singles.isEmpty()) { grid.addView(groupLabel("⚡  " + t("Single tools", "أدوات مفردة"), CYAN)); grid2(grid, singles); }

        search.addTextChangedListener(new SimpleWatcher(q -> {
            grid.setVisibility(q.isEmpty() ? View.VISIBLE : View.GONE);
            results.removeAllViews();
            if (!q.isEmpty()) searchInto(results, q, cat);
        }));
        setPage(catLabel(cat), n + t(" tools", " أداة"), scroll(list));
    }

    private ExecutorService healthPool;

    /** Runs every web lookup with a sample input and marks it ✔ / ✖. */
    private void showHealth() {
        LinearLayout list = vlist();
        list.addView(hero("health", t("TOOLS HEALTH CHECK", "فحص الأدوات"), t("Each online tool is tried with a sample", "كل أداة أونلاين تنجرب بمثال")));
        TextView sum = label("", 13, CYAN, true);
        sum.setPadding(dp(6), dp(4), 0, dp(6));
        list.addView(sum);
        List<Object[]> jobs = new ArrayList<>();
        for (int i = 0; i < catalog.length(); i++) {
            JSONObject e = catalog.optJSONObject(i);
            JSONArray subs = e.optJSONArray("subs");
            if (subs == null) continue;
            for (int k = 0; k < subs.length(); k++) {
                JSONObject s = subs.optJSONObject(k);
                JSONObject sp = s.optJSONObject("spec");
                if (sp == null || !"api".equals(sp.optString("engine")) || !isNative(s)) continue;
                TextView st = label("…", 13, SUB, true);
                LinearLayout r = new LinearLayout(this);
                r.setOrientation(LinearLayout.HORIZONTAL);
                r.setGravity(Gravity.CENTER_VERTICAL);
                r.setPadding(dp(12), dp(9), dp(12), dp(9));
                r.setBackground(round(CARD, dp(12), STROKE));
                LinearLayout tx = new LinearLayout(this);
                tx.setOrientation(LinearLayout.VERTICAL);
                tx.addView(label(tr(s, "en"), 13.5f, TEXT, true));
                TextView why = label(tr(e, "en"), 11, SUB, false);
                tx.addView(why);
                r.addView(tx, new LinearLayout.LayoutParams(0, -2, 1f));
                r.addView(st);
                pressable(r, v -> go(() -> showForm(e, s)));
                list.addView(r, lp(-1, -2, 0, 3, 0, 3));
                jobs.add(new Object[]{s, sp, st, why, r});
            }
        }
        final int[] done = {0, 0};
        final int total = jobs.size();
        sum.setText(t("Testing ", "جاري فحص ") + total + "…");
        if (healthPool != null) healthPool.shutdownNow();
        healthPool = Executors.newFixedThreadPool(4);
        for (Object[] j : jobs) {
            healthPool.execute(() -> {
                JSONObject s = (JSONObject) j[0], sp = (JSONObject) j[1];
                String err = null;
                try {
                    String tf = sp.isNull("transform") ? null : sp.optString("transform");
                    String q = M7LToolsEngine.transform(tf, M7LToolsEngine.sample(s.optString("name")));
                    if (q == null) q = "";
                    String enc = sp.optBoolean("quote", true) ? M7LToolsEngine.enc(q) : q;
                    String body = httpGet(sp.optString("url").replace("{q}", enc), sp.optJSONObject("headers"), !sp.optBoolean("text"));
                    if (sp.optBoolean("text")) { if (body.trim().isEmpty()) err = t("empty reply", "رد فاضي"); }
                    else {
                        Object d = new JSONTokener(body).nextValue();
                        String ae = apiError(d);
                        if (ae != null) err = ae;
                    }
                } catch (Exception x) { err = x.getMessage() == null ? x.toString() : x.getMessage(); }
                final String fe = err;
                ui.post(() -> {
                    TextView st = (TextView) j[2], why = (TextView) j[3];
                    if (fe == null) { st.setText("✔"); st.setTextColor(GREEN); glow(st, GREEN); done[0]++; }
                    else {
                        st.setText("✖"); st.setTextColor(RED); glow(st, RED); done[1]++;
                        why.setText(clip(fe, 140)); why.setTextColor(AMBER);
                        ((View) j[4]).setBackground(round(CARD, dp(12), RED));
                    }
                    sum.setText("✔ " + done[0] + "   ✖ " + done[1] + "   /  " + total);
                });
            });
        }
        setPage(t("Health check", "فحص الأدوات"), total + t(" online tools", " أداة أونلاين"), scroll(list));
    }

    private void searchInto(LinearLayout results, String q, String onlyCat) {
        int shown = 0;
        for (int i = 0; i < catalog.length() && shown < 80; i++) {
            JSONObject e = catalog.optJSONObject(i);
            if (onlyCat != null && !onlyCat.equals(e.optString("cat"))) continue;
            JSONArray subs = e.optJSONArray("subs");
            if (subs == null || subs.length() == 0) {
                if (match(q, e.optString("en"), e.optString("ar"), e.optString("folder"))) {
                    results.addView(row(suiteIcon(e), tr(e, "en"), catLabel(e.optString("cat")), "▶", CYAN, v -> openStandalone(e)));
                    shown++;
                }
                continue;
            }
            for (int k = 0; k < subs.length() && shown < 80; k++) {
                JSONObject s = subs.optJSONObject(k);
                if (match(q, s.optString("en"), s.optString("ar"), s.optString("name"))) {
                    boolean nat = isNative(s);
                    results.addView(row(suiteIcon(e), tr(s, "en"), tr(e, "en"), nat ? "⚡" : "▶", nat ? GREEN : CYAN, v -> openSub(e, s)));
                    shown++;
                }
            }
        }
        if (shown == 0) {
            TextView none = label(t("No tools found", "ما لقيت أدوات"), 14, SUB, false);
            none.setGravity(Gravity.CENTER);
            none.setPadding(0, dp(30), 0, dp(30));
            results.addView(none);
        }
    }

    private static boolean match(String q, String... s) {
        for (String x : s) if (x != null && x.toLowerCase().contains(q)) return true;
        return false;
    }

    private void showSuite(JSONObject e) {
        LinearLayout list = vlist();
        JSONArray subs = e.optJSONArray("subs");
        int nat = 0;
        for (int k = 0; k < subs.length(); k++) if (isNative(subs.optJSONObject(k))) nat++;
        list.addView(hero(suiteIcon(e), tr(e, "en"),
            subs.length() + t(" tools", " أداة") + (nat > 0 ? "  •  ⚡ " + nat + t(" native", " أصلية") : "")));
        EditText search = searchBox(t("🔍  Search…", "🔍  ابحث…"));
        list.addView(search, lp(-1, -2, 0, 6, 0, 8));
        List<View> rows = new ArrayList<>();
        if ("WebOSINT".equals(e.optString("folder"))) {
            View r = row("image", "★ " + t("Reverse image search", "البحث العكسي بالصور"),
                t("Similar images • links • details • download", "الصور المشابهة • الروابط • التفاصيل • التنزيل"),
                "⚡ " + t("native", "أصلية"), AMBER, v -> startActivity(new Intent(this, M7LImageSearchActivity.class)));
            r.setTag("reverse image search photo picture lens بحث عكسي صور صورة مشابهة");
            rows.add(r);
            list.addView(r);
        }
        for (int k = 0; k < subs.length(); k++) {
            JSONObject s = subs.optJSONObject(k);
            boolean n = isNative(s);
            boolean term = "term".equals(s.optString("mode"));
            String badge = n ? "⚡ " + t("native", "أصلية") : term ? "🖥 " + t("terminal", "طرفية") : "▶ " + t("run", "تشغيل");
            View r = row(subIcon(s), (k + 1) + ". " + tr(s, "en"), null, badge, n ? GREEN : term ? AMBER : CYAN, v -> openSub(e, s));
            r.setTag((s.optString("en") + " " + s.optString("ar") + " " + s.optString("name")).toLowerCase());
            rows.add(r);
            list.addView(r);
        }
        search.addTextChangedListener(new SimpleWatcher(q -> {
            for (View r : rows) r.setVisibility(((String) r.getTag()).contains(q) ? View.VISIBLE : View.GONE);
        }));
        setPage(tr(e, "en"), catLabel(e.optString("cat")), scroll(list));
    }

    private void openSub(JSONObject e, JSONObject s) {
        if (isNative(s)) { go(() -> showForm(e, s)); return; }
        if (s.optJSONArray("form") != null && !"term".equals(s.optString("mode"))) { go(() -> showToolForm(e, s)); return; }
        if ("term".equals(s.optString("mode"))) { runInTerminal(e, s.optString("name"), tr(s, "en")); return; }
        go(() -> showConsole(e, s.optString("name"), tr(s, "en")));
    }

    private void openStandalone(JSONObject e) {
        if ("term".equals(e.optString("mode"))) { runInTerminal(e, "", tr(e, "en")); return; }
        go(() -> showConsole(e, "", tr(e, "en")));
    }

    // ------------------------------------------------------------------ native forms

    private void showForm(JSONObject e, JSONObject s) {
        JSONObject sp = s.optJSONObject("spec");
        String eng = sp.optString("engine");
        LinearLayout list = vlist();
        String sub = tr(sp, "sub");
        list.addView(hero(subIcon(s), tr(s, "en"), sub.isEmpty() ? tr(e, "en") : sub));
        if (eng.equals("calc")) buildCalc(list, sp);
        else if (eng.equals("conv")) buildConv(list, sp);
        else if (eng.equals("table")) buildTable(list, sp);
        else if (eng.equals("traffic")) buildTraffic(list);
        else buildApi(list, s, sp);
        TextView alt = label("▶  " + t("Open the full version", "افتح النسخة الكاملة"), 13, SUB, true);
        alt.setGravity(Gravity.CENTER);
        alt.setPadding(0, dp(18), 0, dp(10));
        alt.setOnClickListener(v -> go(() -> showConsole(e, s.optString("name"), tr(s, "en"))));
        list.addView(alt);
        setPage(tr(s, "en"), tr(e, "en"), scroll(list));
    }

    private void buildCalc(LinearLayout list, JSONObject sp) {
        JSONArray ins = sp.optJSONArray("inputs");
        JSONArray outs = sp.optJSONArray("outputs");
        JSONArray outsAr = sp.optJSONArray("outputs_ar");
        List<EditText> fields = new ArrayList<>();
        LinearLayout form = card();
        for (int i = 0; i < ins.length(); i++) {
            JSONObject in = ins.optJSONObject(i);
            form.addView(fieldLabel(t(in.optString("l"), in.optString("ar"))));
            EditText ed = input("", InputType.TYPE_CLASS_TEXT);
            if (!in.isNull("d")) ed.setText(M7LToolsEngine.num(in.optDouble("d", 0)));
            ed.setTextDirection(View.TEXT_DIRECTION_LTR);
            form.addView(ed, lp(-1, -2, 0, 4, 0, 10));
            fields.add(ed);
        }
        list.addView(form);
        LinearLayout res = card();
        res.setBackground(round(CARD2, dp(12), GREEN));
        list.addView(res);
        Runnable calc = () -> {
            res.removeAllViews();
            Map<String, Double> vars = new HashMap<>();
            for (int i = 0; i < ins.length(); i++) {
                String raw = fields.get(i).getText().toString().trim().replace("^", "**").replace(",", "");
                if (raw.isEmpty()) { res.addView(label(t("Fill in all the fields", "عبّ كل الخانات"), 14, SUB, false)); return; }
                try { vars.put(ins.optJSONObject(i).optString("v"), M7LToolsEngine.eval(raw, null)); }
                catch (Exception x) { res.addView(label("✖ " + t(ins.optJSONObject(i).optString("l"), ins.optJSONObject(i).optString("ar")) + ": " + t("not a number", "مو رقم"), 14, RED, true)); return; }
            }
            for (int i = 0; i < outs.length(); i++) {
                JSONArray o = outs.optJSONArray(i);
                String lab = t(o.optString(0), outsAr != null ? outsAr.optString(i) : "");
                String val;
                int col = GREEN;
                try { val = M7LToolsEngine.fmt(M7LToolsEngine.eval(o.optString(1), vars)); }
                catch (Exception x) { val = "—"; col = RED; }
                res.addView(resultRow(lab, val, o.optString(2), col));
            }
        };
        for (EditText f : fields) f.addTextChangedListener(new SimpleWatcher(q -> calc.run()));
        calc.run();
    }

    private void buildConv(LinearLayout list, JSONObject sp) {
        JSONObject units = sp.optJSONObject("units");
        boolean temp = sp.optBoolean("temp");
        List<String> names = new ArrayList<>();
        Iterator<String> it = units.keys();
        while (it.hasNext()) names.add(it.next());
        LinearLayout form = card();
        form.addView(fieldLabel(t("Value", "القيمة")));
        EditText val = input("1", InputType.TYPE_CLASS_TEXT);
        val.setText("1");
        form.addView(val, lp(-1, -2, 0, 4, 0, 10));
        form.addView(fieldLabel(t("From unit", "من وحدة")));
        final String[] from = {names.get(0)};
        TextView unitBtn = chip(from[0], CYAN);
        form.addView(unitBtn);
        list.addView(form);
        LinearLayout res = card();
        list.addView(res);
        Runnable calc = () -> {
            res.removeAllViews();
            double v;
            try { v = M7LToolsEngine.eval(val.getText().toString().replace(",", ""), null); } catch (Exception x) { return; }
            double base = temp ? toBaseT(v, from[0]) : v * units.optDouble(from[0], 1);
            for (String u : names) {
                double r = temp ? fromBaseT(base, u) : base / units.optDouble(u, 1);
                res.addView(resultRow(u, M7LToolsEngine.fmt(r), "", u.equals(from[0]) ? AMBER : GREEN));
            }
        };
        unitBtn.setOnClickListener(v -> new M7LFx.Dlg(this).setItems(names.toArray(new String[0]), (d, w) -> {
            from[0] = names.get(w); unitBtn.setText(from[0]); calc.run();
        }).show());
        val.addTextChangedListener(new SimpleWatcher(q -> calc.run()));
        calc.run();
    }

    /** Live data usage from Android's own counters (works without root, unlike /proc/net/dev). */
    private void buildTraffic(LinearLayout list) {
        LinearLayout box = card();
        box.setBackground(round(CARD, dp(12), GREEN));
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        TextView down = label("0", 26, GREEN, true), up = label("0", 26, CYAN, true);
        glow(down, GREEN); glow(up, CYAN);
        LinearLayout a = new LinearLayout(this); a.setOrientation(LinearLayout.VERTICAL); a.setGravity(Gravity.CENTER);
        a.addView(label("↓ " + t("DOWNLOAD", "تنزيل"), 11, SUB, true)); a.addView(down); a.addView(label("KB/s", 10, SUB, false));
        LinearLayout b = new LinearLayout(this); b.setOrientation(LinearLayout.VERTICAL); b.setGravity(Gravity.CENTER);
        b.addView(label("↑ " + t("UPLOAD", "رفع"), 11, SUB, true)); b.addView(up); b.addView(label("KB/s", 10, SUB, false));
        row.addView(a, new LinearLayout.LayoutParams(0, -2, 1f));
        row.addView(b, new LinearLayout.LayoutParams(0, -2, 1f));
        box.addView(row);
        final float[] hd = new float[60], hu = new float[60];
        View chart = new View(this) {
            final android.graphics.Paint pa = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
            @Override protected void onDraw(android.graphics.Canvas c) {
                float max = 1;
                for (int i = 0; i < 60; i++) max = Math.max(max, Math.max(hd[i], hu[i]));
                pa.setStyle(android.graphics.Paint.Style.STROKE);
                pa.setColor(STROKE); pa.setStrokeWidth(1);
                for (int k = 1; k < 4; k++) c.drawLine(0, getHeight() * k / 4f, getWidth(), getHeight() * k / 4f, pa);
                pa.setStrokeWidth(dp(2));
                for (int pass = 0; pass < 2; pass++) {
                    float[] hh = pass == 0 ? hd : hu;
                    pa.setColor(pass == 0 ? GREEN : CYAN);
                    pa.setShadowLayer(dp(4), 0, 0, pass == 0 ? GREEN : CYAN);
                    android.graphics.Path pt = new android.graphics.Path();
                    for (int i = 0; i < 60; i++) {
                        float x = getWidth() * i / 59f, y = getHeight() - hh[i] / max * (getHeight() - dp(6)) - dp(3);
                        if (i == 0) pt.moveTo(x, y); else pt.lineTo(x, y);
                    }
                    c.drawPath(pt, pa);
                }
                pa.clearShadowLayer();
            }
        };
        chart.setLayerType(View.LAYER_TYPE_SOFTWARE, null);
        box.addView(chart, lp(-1, dp(130), 0, 12, 0, 6));
        list.addView(box);
        LinearLayout totals = card();
        TextView tot = label("", 13, TEXT, false);
        tot.setLineSpacing(0, 1.3f);
        totals.addView(tot);
        list.addView(totals);
        final long[] prev = {android.net.TrafficStats.getTotalRxBytes(), android.net.TrafficStats.getTotalTxBytes()};
        ui.postDelayed(new Runnable() {
            @Override public void run() {
                if (!list.isAttachedToWindow()) return;
                long rx = android.net.TrafficStats.getTotalRxBytes(), tx = android.net.TrafficStats.getTotalTxBytes();
                if (rx < 0 || tx < 0) { tot.setText(t("This phone does not share traffic counters", "هذا الجوال ما يعطي عدادات البيانات")); return; }
                if (prev[0] >= 0) {
                    float dr = (rx - prev[0]) / 1024f, du = (tx - prev[1]) / 1024f;
                    System.arraycopy(hd, 1, hd, 0, 59); System.arraycopy(hu, 1, hu, 0, 59);
                    hd[59] = Math.max(0, dr); hu[59] = Math.max(0, du);
                    down.setText(M7LToolsEngine.fmt(Math.round(dr * 10) / 10.0));
                    up.setText(M7LToolsEngine.fmt(Math.round(du * 10) / 10.0));
                    chart.invalidate();
                }
                prev[0] = rx; prev[1] = tx;
                long mrx = android.net.TrafficStats.getMobileRxBytes(), mtx = android.net.TrafficStats.getMobileTxBytes();
                tot.setText(t("Since the phone started:\n", "من تشغيل الجوال:\n") + "↓ " + mb(rx) + "   ↑ " + mb(tx)
                    + (mrx >= 0 ? t("\nMobile data: ", "\nبيانات الجوال: ") + "↓ " + mb(mrx) + "   ↑ " + mb(mtx)
                    + t("\nWi-Fi / other: ", "\nالواي فاي / غيره: ") + "↓ " + mb(rx - mrx) + "   ↑ " + mb(tx - mtx) : ""));
                ui.postDelayed(this, 1000);
            }
        }, 1000);
    }

    private static String mb(long b) {
        if (b >= 1L << 30) return String.format(java.util.Locale.US, "%.2f GB", b / 1073741824.0);
        return String.format(java.util.Locale.US, "%.1f MB", b / 1048576.0);
    }

    private void buildTable(LinearLayout list, JSONObject sp) {
        JSONArray rows = sp.optJSONArray("rows");
        LinearLayout form = card();
        form.addView(fieldLabel(tr(sp, "prompt")));
        EditText q = input("968 / Oman / عمان", InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        form.addView(q, lp(-1, -2, 0, 4, 0, 4));
        TextView count = label("", 12, SUB, true);
        form.addView(count);
        list.addView(form);
        LinearLayout res = new LinearLayout(this);
        res.setOrientation(LinearLayout.VERTICAL);
        list.addView(res);
        Runnable fill = () -> {
            res.removeAllViews();
            String f = q.getText().toString().trim().toLowerCase().replace("+", "");
            int n = 0;
            for (int i = 0; i < rows.length(); i++) {
                JSONArray r = rows.optJSONArray(i);
                String all = r.toString().toLowerCase().replace("+", "");
                if (!f.isEmpty() && !all.contains(f)) continue;
                n++;
                if (n > 250) continue;
                final String code = r.optString(0);
                LinearLayout row = new LinearLayout(this);
                row.setOrientation(LinearLayout.HORIZONTAL);
                row.setGravity(Gravity.CENTER_VERTICAL);
                row.setPadding(dp(12), dp(10), dp(12), dp(10));
                row.setBackground(round(CARD, dp(12), STROKE));
                TextView c = label(code, 16, CYAN, true);
                c.setTextDirection(View.TEXT_DIRECTION_LTR);
                glow(c, CYAN);
                row.addView(c, new LinearLayout.LayoutParams(dp(92), -2));
                LinearLayout tx = new LinearLayout(this);
                tx.setOrientation(LinearLayout.VERTICAL);
                tx.addView(label(ar ? r.optString(2) : r.optString(1), 15, TEXT, true));
                tx.addView(label((ar ? r.optString(1) : r.optString(2)) + "  •  " + r.optString(3), 11.5f, SUB, false));
                row.addView(tx, new LinearLayout.LayoutParams(0, -2, 1f));
                TextView cp = label("⧉", 18, CYAN, true);
                cp.setPadding(dp(10), 0, 0, 0);
                row.addView(cp);
                pressable(row, v -> copy(code));
                res.addView(row, lp(-1, -2, 0, 4, 0, 4));
            }
            count.setText(n + t(" countries", " دولة"));
        };
        q.addTextChangedListener(new SimpleWatcher(x -> fill.run()));
        fill.run();
    }

    private static double toBaseT(double v, String u) {
        switch (u) { case "F": return (v - 32) * 5 / 9; case "K": return v - 273.15; case "R": return (v - 491.67) * 5 / 9; default: return v; }
    }

    private static double fromBaseT(double v, String u) {
        switch (u) { case "F": return v * 9 / 5 + 32; case "K": return v + 273.15; case "R": return (v + 273.15) * 9 / 5; default: return v; }
    }

    private void buildApi(LinearLayout list, JSONObject s, JSONObject sp) {
        String transform = sp.isNull("transform") ? null : sp.optString("transform");
        boolean noInput = "''".equals(transform);
        LinearLayout form = card();
        EditText q = null;
        if (!noInput) {
            String prompt = tr(sp, "prompt");
            form.addView(fieldLabel(prompt));
            q = input("", InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
            q.setTextDirection(View.TEXT_DIRECTION_LTR);
            q.setImeOptions(EditorInfo.IME_ACTION_SEARCH);
            form.addView(q, lp(-1, -2, 0, 4, 0, 10));
        }
        TextView go = button(noInput ? "🔍  " + t("Check now", "افحص الحين") : "🔍  " + t("Search", "بحث"), RED);
        form.addView(go);
        list.addView(form);

        ProgressBar bar = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        bar.setIndeterminate(true);
        bar.setVisibility(View.GONE);
        try { bar.setIndeterminateTintList(android.content.res.ColorStateList.valueOf(GREEN)); } catch (Exception ignored) {}
        list.addView(bar, lp(-1, dp(6), 4, 8, 4, 0));
        LinearLayout res = card();
        res.setVisibility(View.GONE);
        list.addView(res);
        final String[] lastRaw = {null};
        LinearLayout actions = new LinearLayout(this);
        actions.setOrientation(LinearLayout.HORIZONTAL);
        actions.setVisibility(View.GONE);
        TextView copy = chip("📋 " + t("Copy", "نسخ"), CYAN);
        TextView save = chip("💾 " + t("Save", "حفظ"), GREEN);
        actions.addView(copy);
        actions.addView(save, lp(-2, -2, 8, 0, 0, 0));
        list.addView(actions, lp(-1, -2, 0, 8, 0, 0));
        final StringBuilder plain = new StringBuilder();
        copy.setOnClickListener(v -> {
            ClipboardManager cm = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
            if (cm != null) cm.setPrimaryClip(ClipData.newPlainText("M7L", plain.toString()));
            toast(t("Copied", "تم النسخ"));
        });
        save.setOnClickListener(v -> {
            if (lastRaw[0] == null) return;
            String p = saveOut(s.optString("name") + new java.text.SimpleDateFormat("_yyyyMMdd_HHmmss", java.util.Locale.US).format(new java.util.Date())
                + (sp.optBoolean("text") ? ".txt" : ".json"), lastRaw[0]);
            toast(p != null ? "💾 " + p : t("Could not save", "ما قدرت أحفظ"));
        });

        final EditText qf = q;
        Runnable run = () -> {
            String query = qf == null ? "" : qf.getText().toString().trim();
            if (qf != null && query.isEmpty()) { shake(qf); return; }
            String tq;
            try { tq = M7LToolsEngine.transform(transform, query); }
            catch (Exception x) { toast(t("Check the format", "تأكد من الصيغة")); return; }
            if (tq == null) tq = query;
            String enc = sp.optBoolean("quote", true) ? M7LToolsEngine.enc(tq) : tq;
            String url = sp.optString("url").replace("{q}", enc);
            final String finalQ = query;
            bar.setVisibility(View.VISIBLE);
            res.setVisibility(View.GONE);
            actions.setVisibility(View.GONE);
            go.setEnabled(false);
            go.setAlpha(0.6f);
            new Thread(() -> {
                String body = null, error = null;
                try { body = httpGet(url, sp.optJSONObject("headers"), !sp.optBoolean("text")); }
                catch (Exception x) { error = x.getMessage() == null ? x.toString() : x.getMessage(); }
                final String fb = body, fe = error;
                ui.post(() -> {
                    bar.setVisibility(View.GONE);
                    go.setEnabled(true);
                    go.setAlpha(1f);
                    res.setVisibility(View.VISIBLE);
                    res.removeAllViews();
                    plain.setLength(0);
                    if (fe != null) {
                        res.addView(label("✖ " + t("Request failed: ", "فشل الطلب: ") + fe, 14, RED, true));
                        return;
                    }
                    lastRaw[0] = fb;
                    renderApi(res, sp, fb, finalQ, plain);
                    for (int i = 0; i < res.getChildCount(); i++) {
                        View ch = res.getChildAt(i);
                        ch.setAlpha(0f);
                        ch.setTranslationX(dp(-18));
                        ch.animate().alpha(1f).translationX(0).setStartDelay(Math.min(i, 25) * 45L).setDuration(220).start();
                    }
                    actions.setVisibility(View.VISIBLE);
                    res.setAlpha(0f);
                    res.animate().alpha(1f).setDuration(250).start();
                });
            }).start();
        };
        go.setOnClickListener(v -> run.run());
        if (q != null) q.setOnEditorActionListener((v, a, ev) -> { run.run(); return true; });
        if (noInput) run.run();
    }

    private void renderApi(LinearLayout res, JSONObject sp, String body, String q, StringBuilder plain) {
        if (sp.optBoolean("text")) {
            String txt = body.length() > 6000 ? body.substring(0, 6000) + "\n…" : body;
            TextView tv = label(txt, 12.5f, TEXT, false);
            tv.setTypeface(Typeface.MONOSPACE);
            tv.setTextIsSelectable(true);
            res.addView(tv);
            plain.append(txt);
            Matcher um = URL_RE.matcher(txt);
            java.util.LinkedHashSet<String> seen = new java.util.LinkedHashSet<>();
            while (um.find() && seen.size() < 20) if (seen.add(um.group())) res.addView(linkRow(um.group()), lp(-1, -2, 0, 4, 0, 0));
            return;
        }
        Object d;
        try { d = new JSONTokener(body).nextValue(); }
        catch (Exception x) { res.addView(label(t("Not JSON:\n", "الرد مو JSON:\n") + clip(body, 800), 13, AMBER, false)); return; }
        String apiErr = apiError(d);
        if (apiErr != null) {
            res.addView(label("✖ " + t("The service answered with an error:", "الخدمة ردّت بخطأ:"), 14, RED, true));
            TextView em = label(apiErr, 13, AMBER, false);
            em.setPadding(0, dp(6), 0, 0);
            res.addView(em);
            plain.append(apiErr);
            return;
        }
        boolean shown = false;
        JSONArray fields = sp.optJSONArray("fields");
        JSONArray fieldsAr = sp.optJSONArray("fields_ar");
        if (fields != null) for (int i = 0; i < fields.length(); i++) {
            JSONArray f = fields.optJSONArray(i);
            Object v = dig(d, f.optString(1).replace("{q}", q));
            if (empty(v)) continue;
            String lab = t(f.optString(0), fieldsAr != null ? fieldsAr.optString(i) : "");
            res.addView(resultRow(lab, shortStr(v, 300), "", GREEN));
            plain.append(lab).append(": ").append(shortStr(v, 2000)).append('\n');
            shown = true;
        }
        if (sp.has("items") && !sp.isNull("items")) {
            String ip = sp.optString("items");
            Object lst = ip.isEmpty() ? d : dig(d, ip);
            if (lst instanceof JSONArray) {
                JSONArray a = (JSONArray) lst;
                res.addView(label("✔ " + a.length() + t(" result(s)", " نتيجة"), 14, CYAN, true));
                JSONArray itf = sp.optJSONArray("item_fields");
                JSONArray itfAr = sp.optJSONArray("item_fields_ar");
                int lim = Math.min(a.length(), sp.optInt("limit", 15));
                for (int i = 0; i < lim; i++) {
                    Object it = a.opt(i);
                    LinearLayout box = new LinearLayout(this);
                    box.setOrientation(LinearLayout.VERTICAL);
                    box.setPadding(dp(12), dp(10), dp(12), dp(10));
                    box.setBackground(round(CARD, dp(14), STROKE));
                    boolean first = true;
                    if (itf != null) for (int k = 0; k < itf.length(); k++) {
                        JSONArray f = itf.optJSONArray(k);
                        Object v = dig(it, f.optString(1));
                        if (empty(v)) continue;
                        String lab = t(f.optString(0), itfAr != null ? itfAr.optString(k) : "");
                        if (first) { box.addView(label((i + 1) + ".  " + shortStr(v, 200), 15, TEXT, true)); first = false; }
                        else box.addView(label(lab + ":  " + shortStr(v, 300), 13, SUB, false));
                        plain.append(lab).append(": ").append(shortStr(v, 1000)).append('\n');
                        Matcher um = URL_RE.matcher(String.valueOf(v));
                        if (um.find()) box.addView(linkRow(um.group()), lp(-1, -2, 0, 4, 0, 0));
                    }
                    if (first) box.addView(label((i + 1) + ".  " + shortStr(it, 300), 14, TEXT, false));
                    plain.append('\n');
                    res.addView(box, lp(-1, -2, 0, 8, 0, 0));
                }
                shown = true;
            }
        }
        if (!shown) {
            List<String[]> rows = new ArrayList<>();
            flat(d, "", rows, 0);
            int n = 0;
            for (String[] r : rows) {
                if (r[1].isEmpty() || r[1].equals("null") || r[1].equals("[]") || r[1].equals("{}")) continue;
                if (n++ >= 70) break;
                res.addView(resultRow(r[0], clip(r[1], 300), "", CYAN));
                plain.append(r[0]).append(": ").append(r[1]).append('\n');
            }
            if (n == 0) res.addView(label(t("No data", "ما في بيانات"), 14, SUB, false));
        }
    }

    /** {"success":false,...} / {"error":...} / {"errors":[...]} → readable message, else null. */
    private static String apiError(Object d) {
        if (!(d instanceof JSONObject)) return null;
        JSONObject o = (JSONObject) d;
        boolean bad = (o.has("success") && !o.optBoolean("success", true)) || (o.has("status") && "error".equalsIgnoreCase(o.optString("status")))
            || (o.has("error") && !o.isNull("error") && !"false".equals(o.optString("error")) && !o.optString("error").isEmpty())
            || (o.optJSONArray("errors") != null && o.optJSONArray("errors").length() > 0)
            || (o.length() <= 3 && o.has("message") && (o.has("documentation_url") || o.has("status") || o.has("code")));
        if (!bad) return null;
        for (String path : new String[]{"errors.0.message", "errors.0.detail", "error.message", "error.info", "error", "message", "reason", "detail"}) {
            Object v = dig(o, path);
            if (v instanceof String && !((String) v).isEmpty()) return (String) v;
        }
        return o.toString();
    }

    private static Object dig(Object o, String path) {
        for (String part : path.split("\\.")) {
            if (part.isEmpty()) continue;
            if (o instanceof JSONArray) {
                try { o = ((JSONArray) o).opt(Integer.parseInt(part)); } catch (Exception e) { return null; }
            } else if (o instanceof JSONObject) {
                o = ((JSONObject) o).opt(part);
            } else return null;
            if (o == null || o == JSONObject.NULL) return null;
        }
        return o;
    }

    private static boolean empty(Object v) {
        if (v == null || v == JSONObject.NULL) return true;
        if (v instanceof String) return ((String) v).isEmpty();
        if (v instanceof JSONArray) return ((JSONArray) v).length() == 0;
        return false;
    }

    private static String shortStr(Object v, int n) {
        String s;
        if (v instanceof JSONArray) {
            JSONArray a = (JSONArray) v;
            StringBuilder b = new StringBuilder();
            boolean simple = true;
            for (int i = 0; i < a.length(); i++) if (a.opt(i) instanceof JSONObject || a.opt(i) instanceof JSONArray) simple = false;
            if (simple) { for (int i = 0; i < a.length(); i++) { if (i > 0) b.append(", "); b.append(String.valueOf(a.opt(i))); } s = b.toString(); }
            else s = a.toString();
        } else if (v instanceof Double) {
            double x = (Double) v;
            s = x == Math.rint(x) && Math.abs(x) < 1e15 ? String.valueOf((long) x) : String.valueOf(x);
        } else s = String.valueOf(v);
        s = s.replaceAll("<[^>]+>", "").replace('\n', ' ').trim();
        return clip(s, n);
    }

    private static String clip(String s, int n) { return s.length() <= n ? s : s.substring(0, n - 1) + "…"; }

    private static void flat(Object o, String pre, List<String[]> out, int depth) {
        if (o instanceof JSONObject && depth < 4) {
            JSONObject j = (JSONObject) o;
            Iterator<String> it = j.keys();
            while (it.hasNext()) { String k = it.next(); flat(j.opt(k), pre.isEmpty() ? k : pre + "." + k, out, depth + 1); }
        } else if (o instanceof JSONArray && depth < 4 && ((JSONArray) o).length() > 0
            && (((JSONArray) o).opt(0) instanceof JSONObject || ((JSONArray) o).opt(0) instanceof JSONArray)) {
            JSONArray a = (JSONArray) o;
            for (int i = 0; i < Math.min(5, a.length()); i++) flat(a.opt(i), pre + "[" + i + "]", out, depth + 1);
        } else {
            out.add(new String[]{pre.isEmpty() ? "value" : pre, o == null ? "" : shortStr(o, 400)});
        }
    }

    private static String httpGet(String url, JSONObject headers, boolean json) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setConnectTimeout(20000);
        c.setReadTimeout(25000);
        c.setInstanceFollowRedirects(true);
        c.setRequestProperty("User-Agent", "Mozilla/5.0 (Linux; Android 14) M7L-Termux");
        c.setRequestProperty("Accept", json ? "application/json" : "*/*");
        if (headers != null) {
            Iterator<String> it = headers.keys();
            while (it.hasNext()) { String k = it.next(); c.setRequestProperty(k, headers.optString(k)); }
        }
        int code = c.getResponseCode();
        InputStream in = code >= 400 ? c.getErrorStream() : c.getInputStream();
        String body = in == null ? "" : new String(readAll(in), "UTF-8");
        c.disconnect();
        if (code >= 400 && body.trim().isEmpty()) throw new Exception("HTTP " + code);
        if (code >= 400 && !(body.trim().startsWith("{") || body.trim().startsWith("["))) throw new Exception("HTTP " + code + "  " + clip(body.trim(), 160));
        return body;
    }

    private String saveOut(String name, String text) {
        File d = M7LFx.saveDirFor(this, name);
        if (!((d.isDirectory() || d.mkdirs()) && d.canWrite())) d = new File(HOME);
        File f = new File(d, name);
        try (FileOutputStream o = new FileOutputStream(f)) { o.write(text.getBytes("UTF-8")); return f.getAbsolutePath(); }
        catch (Exception e) { return null; }
    }

    // ------------------------------------------------------------------ each tool's own screen (its own fields + a live terminal log)

    private boolean formMode;
    private final List<FieldState> fields = new ArrayList<>();
    private TextView startBtn;
    private boolean waitingAgain;
    private String waitingLoop;
    private FieldState pendingField;

    private final class FieldState {
        final JSONObject f;
        final String kind;
        String value = "";
        String shown = "";
        boolean used;
        EditText edit;
        TextView status;
        FieldState(JSONObject f) { this.f = f; this.kind = f.optString("k"); }
        String label() {
            if (kind.equals("file")) {
                String acc = f.optString("acc");
                if (acc.contains("audio") && acc.contains("video")) return t("Video or audio", "الفيديو أو الصوت");
                if (acc.contains("video")) return t("Video", "الفيديو");
                if (acc.contains("audio")) return t("Audio", "الصوت");
                if (acc.contains("image")) return t("Photo", "الصورة");
                return t("File", "الملف");
            }
            if (kind.equals("folder")) return t("Folder", "المجلد");
            String ar = f.optString("ar");
            String l = t(f.optString("p"), ar.isEmpty() ? null : ar);
            return l.replaceAll("\\s*\\((?:[^()]*(?:back|Enter|exit|quit|save|رجوع|خروج)[^()]*)\\)", "").replaceAll("\\s*\\[[^\\]]{1,24}\\]\\s*$", "").trim();
        }
        String answer() {
            if (edit != null) return edit.getText().toString().trim();
            return value;
        }
        boolean matches(String n) {
            for (String x : new String[]{f.optString("p"), f.optString("ar"), f.optString("raw")}) {
                String m = norm(x);
                if (m.length() < 2) continue;
                if (n.equals(m) || (m.length() >= 5 && n.startsWith(m)) || (n.length() >= 5 && m.startsWith(n))) return true;
            }
            return false;
        }
    }

    private static String norm(String s) {
        if (s == null) return "";
        return s.toLowerCase(java.util.Locale.ROOT)
            .replaceAll("\\([^()]*(?:back|enter|exit|quit|save|رجوع|خروج|للخروج)[^()]*\\)", " ")
            .replaceAll("\\[[^\\]]{1,24}\\]", " ").replaceAll("[:：➜]", " ").replaceAll("\\s+", " ").trim();
    }

    private void showToolForm(JSONObject e, JSONObject s) {
        stopProc();
        formMode = true;
        waitingAgain = false;
        waitingLoop = null;
        runE = e; runSub = s.optString("name"); runTitle = tr(s, "en");
        runIcon = M7LIcon.keyFor(runSub, s.optString("en"), e.optString("folder"));
        fields.clear();
        JSONArray form = s.optJSONArray("form");
        for (int i = 0; form != null && i < form.length(); i++) fields.add(new FieldState(form.optJSONObject(i)));

        LinearLayout page = vlist();
        page.addView(hero(runIcon, runTitle, tr(e, "en")));
        if (!hasFileAccess()) page.addView(storageCardView());

        boolean inputs = false;
        LinearLayout box = card();
        box.setBackground(round(CARD, dp(12), CYAN));
        for (FieldState fs : fields) {
            View w = fieldWidget(fs);
            if (w == null) continue;
            inputs = true;
            box.addView(w, lp(-1, -2, 0, 4, 0, 10));
        }
        if (inputs) page.addView(box);

        String cat = e.optString("cat");
        startBtn = button(startLabel(cat), GREEN);
        startBtn.setOnClickListener(v -> startTool());
        LinearLayout btnRow = new LinearLayout(this);
        btnRow.setOrientation(LinearLayout.HORIZONTAL);
        btnRow.addView(startBtn, new LinearLayout.LayoutParams(0, -2, 2.4f));
        TextView clearBtn = button("🧹  " + t("CLEAR", "مسح"), AMBER);
        clearBtn.setOnClickListener(v -> clearToolScreen());
        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(0, -2, 1f);
        clp.setMargins(dp(8), 0, 0, 0);
        btnRow.addView(clearBtn, clp);
        page.addView(btnRow, lp(-1, -2, 0, 10, 0, 6));

        feedList = new LinearLayout(this);
        feedList.setOrientation(LinearLayout.VERTICAL);
        page.addView(feedList);
        curText = null; curTv = null; curTextCard = null; curKv = null; askBox = null;
        feedScroll = scroll(page);
        setPage(runTitle, tr(e, "en"), feedScroll);
        if (!inputs) ui.postDelayed(this::startTool, 250);
    }

    /** 🧹 stops the tool if it runs and wipes its log and results, so the screen is clean for a new run. */
    private void clearToolScreen() {
        if (proc != null) stopProc();
        waitingAgain = false;
        waitingLoop = null;
        for (FieldState fs : fields) fs.used = false;
        if (feedList != null) feedList.removeAllViews();
        curText = null; curTv = null; curTextCard = null; curKv = null; askBox = null;
        setStartState(false, null);
        if (feedScroll != null) feedScroll.post(() -> feedScroll.smoothScrollTo(0, 0));
        toast("🧹 " + t("Cleared", "تم المسح"));
    }

    private String startLabel(String cat) {
        if ("MEDIA".equals(cat) || "TOOL DOWNLOAD".equals(cat)) return "▶  " + t("START", "ابدأ المعالجة");
        if ("OSINT".equals(cat)) return "🔍  " + t("SEARCH", "ابحث");
        if ("WIFI AND NETWORK".equals(cat)) return "📡  " + t("RUN", "افحص");
        return "▶  " + t("RUN", "تشغيل");
    }

    private void setStartState(boolean running, String idleText) {
        if (startBtn == null) return;
        if (running) {
            startBtn.setText("⏹  " + t("STOP", "إيقاف"));
            startBtn.setTextColor(RED);
            startBtn.setBackground(round(CARD2, dp(12), RED));
        } else {
            startBtn.setText(idleText != null ? idleText : startLabel(runE == null ? "" : runE.optString("cat")));
            startBtn.setTextColor(GREEN);
            startBtn.setBackground(round(CARD2, dp(12), GREEN));
        }
    }

    private boolean validate() {
        for (FieldState fs : fields) {
            boolean optional = fs.f.optString("raw").matches("(?is).*enter\\s*=.*") || !fs.f.isNull("d") && !fs.f.optString("d").isEmpty();
            if ((fs.kind.equals("file") || fs.kind.equals("folder")) && fs.value.isEmpty()) {
                toast("📂 " + t("Choose the ", "اختر ") + fs.label() + t(" first", " أول"));
                if (fs.status != null) shake(fs.status);
                return false;
            }
            if (fs.edit != null && fs.answer().isEmpty() && !optional && fs.kind.equals("text") && !fs.f.optBoolean("loop") ) {
                shake(fs.edit); fs.edit.requestFocus();
                return false;
            }
            if (fs.edit != null && fs.answer().isEmpty() && !optional && fs.f.optBoolean("loop")) { shake(fs.edit); fs.edit.requestFocus(); return false; }
        }
        return true;
    }

    private void startTool() {
        if (proc != null && !waitingAgain && waitingLoop == null) { stopProc(); setStartState(false, null); return; }
        if (!validate()) return;
        for (FieldState fs : fields) fs.used = false;
        hideKeyboard();
        if (proc != null && waitingAgain) { waitingAgain = false; setStartState(true, null); send(""); return; }
        if (proc != null && waitingLoop != null) { String w = waitingLoop; waitingLoop = null; setStartState(true, null); formAnswer(w); return; }
        feedList.removeAllViews();
        curText = null; curTv = null; curTextCard = null; curKv = null;
        setStartState(true, null);
        startProc(runE, runSub);
    }

    private void hideKeyboard() {
        try {
            android.view.inputmethod.InputMethodManager im = (android.view.inputmethod.InputMethodManager) getSystemService(INPUT_METHOD_SERVICE);
            if (im != null && getCurrentFocus() != null) im.hideSoftInputFromWindow(getCurrentFocus().getWindowToken(), 0);
        } catch (Exception ignored) {}
    }

    /** A question from the tool: answer it from the tool's own fields. false = show it as a question. */
    /** "Enter = back", "Press Enter to exit" … – end-of-tool prompts that need no card. */
    static boolean isExitPrompt(String raw) {
        return raw.matches("(?is)^\\s*(➜\\s*)?(enter\\s*=\\s*(back|رجوع|exit|خروج)|(press\\s+)?enter\\s+(to|=)\\s*(exit|close|go back|back|return)|اضغط\\s*(enter|إنتر)\\s*(للخروج|للرجوع|للإغلاق)|enter\\s*=\\s*back to menu|اضغط enter للرجوع للقائمة).*");
    }

    private boolean formAnswer(String raw) {
        if (isExitPrompt(raw)) { send(""); return true; }
        String n = norm(raw);
        if (raw.matches("(?is).*enter\\s*=\\s*(again|مرة ثانية).*")) {
            waitingAgain = true;
            closeText();
            setStartState(false, "🔁  " + t("RUN AGAIN", "تشغيل مرة ثانية"));
            return true;
        }
        FieldState hit = null;
        for (FieldState fs : fields) if (fs.matches(n)) { if (!fs.used) { hit = fs; break; } if (hit == null) hit = fs; }
        if (hit == null && (n.startsWith("number of the") || n.startsWith("رقم"))) for (FieldState fs : fields) if (fs.kind.equals("file") && !fs.used) { hit = fs; break; }
        if (hit == null && n.startsWith("number") ) for (FieldState fs : fields) if ((fs.kind.equals("file") || fs.kind.equals("folder")) && !fs.used) { hit = fs; break; }
        if (hit == null) return false;
        if (hit.used) {
            if (hit.f.optBoolean("loop")) {
                waitingLoop = raw;
                closeText();
                setStartState(false, startLabel(runE.optString("cat")));
                return true;
            }
            return false;
        }
        hit.used = true;
        String a = hit.answer();
        String shown = hit.shown.isEmpty() ? (a.isEmpty() ? "↵" : a) : hit.shown;
        // answers are not echoed into the log (they are already visible in the fields)
        send(a);
        return true;
    }

    private View fieldWidget(FieldState fs) {
        switch (fs.kind) {
            case "enter": return null;
            case "file": case "folder": {
                LinearLayout c = new LinearLayout(this);
                c.setOrientation(LinearLayout.VERTICAL);
                c.addView(fieldLabel((fs.kind.equals("file") ? "📂 " : "📁 ") + fs.label()));
                LinearLayout pickBox = new LinearLayout(this);
                pickBox.setOrientation(LinearLayout.HORIZONTAL);
                pickBox.setGravity(Gravity.CENTER_VERTICAL);
                pickBox.setPadding(dp(12), dp(14), dp(12), dp(14));
                GradientDrawable dash = new GradientDrawable();
                dash.setColor(CARD2);
                dash.setCornerRadius(dp(12));
                dash.setStroke(dp(1.6f), GREEN, dp(7), dp(5));
                pickBox.setBackground(dash);
                pickBox.addView(icon(fs.kind.equals("folder") ? "folder" : fs.f.optString("acc").contains("video") ? "video"
                    : fs.f.optString("acc").contains("audio") ? "music" : fs.f.optString("acc").contains("image") ? "image" : "folder", GREEN, 42));
                TextView st = label(fs.kind.equals("file") ? t("Tap to choose from the phone storage", "اضغط واختر من ذاكرة الجوال") : t("Tap to choose a folder", "اضغط واختر مجلد"), 13.5f, TEXT, true);
                st.setPadding(dp(12), 0, 0, 0);
                pickBox.addView(st, new LinearLayout.LayoutParams(0, -2, 1f));
                fs.status = st;
                pressable(pickBox, v -> { pendingField = fs; pickDoc(fs.kind.equals("folder"), fs.f.optString("acc")); });
                c.addView(pickBox, lp(-1, -2, 0, 6, 0, 0));
                return c;
            }
            case "choice": {
                LinearLayout c = new LinearLayout(this);
                c.setOrientation(LinearLayout.VERTICAL);
                c.addView(fieldLabel(fs.label()));
                JSONArray o = fs.f.optJSONArray("opts"), oa = fs.f.optJSONArray("opts_ar");
                FlowLayout flow = new FlowLayout(this);
                List<TextView> chips = new ArrayList<>();
                for (int i = 0; o != null && i < o.length(); i++) {
                    String txt = t(o.optString(i), oa != null ? oa.optString(i) : "");
                    TextView ch = chip(txt, CYAN);
                    final int idx = i;
                    ch.setOnClickListener(v -> {
                        fs.value = String.valueOf(idx + 1); fs.shown = txt;
                        for (TextView x : chips) { x.setTextColor(CYAN); x.setBackground(round(CARD, dp(18), CYAN)); }
                        ch.setTextColor(BG); ch.setBackground(round(GREEN, dp(18), GREEN));
                    });
                    chips.add(ch);
                    flow.addView(ch);
                }
                if (!chips.isEmpty()) chips.get(0).performClick();
                c.addView(flow, lp(-1, -2, 0, 6, 0, 0));
                return c;
            }
            case "yn": {
                LinearLayout c = new LinearLayout(this);
                c.setOrientation(LinearLayout.HORIZONTAL);
                c.setGravity(Gravity.CENTER_VERTICAL);
                TextView l = fieldLabel(fs.label());
                c.addView(l, new LinearLayout.LayoutParams(0, -2, 1f));
                TextView y = chip(t("Yes", "نعم"), GREEN), n = chip(t("No", "لا"), RED);
                Runnable paint = () -> {
                    boolean yes = "y".equals(fs.value);
                    y.setTextColor(yes ? BG : GREEN); y.setBackground(round(yes ? GREEN : CARD, dp(18), GREEN));
                    n.setTextColor(!yes ? BG : RED); n.setBackground(round(!yes ? RED : CARD, dp(18), RED));
                };
                fs.value = fs.f.optString("d", "n").startsWith("y") ? "y" : "n";
                fs.shown = "";
                y.setOnClickListener(v -> { fs.value = "y"; paint.run(); });
                n.setOnClickListener(v -> { fs.value = "n"; paint.run(); });
                paint.run();
                c.addView(y, lp(-2, -2, 6, 0, 0, 0));
                c.addView(n, lp(-2, -2, 6, 0, 0, 0));
                return c;
            }
            default: {
                LinearLayout c = new LinearLayout(this);
                c.setOrientation(LinearLayout.VERTICAL);
                c.addView(fieldLabel(fs.label()));
                String d = fs.f.isNull("d") ? "" : fs.f.optString("d");
                boolean numeric = fs.kind.equals("num") && !fs.f.optString("raw").matches("(?s).*(:|x|e\\.g\\. \\d+:|W:H|HH).*");
                EditText ed = input(d.isEmpty() ? (fs.kind.equals("num") ? "0" : "…") : t("Default: ", "الافتراضي: ") + d,
                    numeric ? InputType.TYPE_CLASS_NUMBER | InputType.TYPE_NUMBER_FLAG_DECIMAL | InputType.TYPE_NUMBER_FLAG_SIGNED : InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
                ed.setTextDirection(View.TEXT_DIRECTION_ANY_RTL);
                if (fs.f.optString("p").toLowerCase().matches("(?s).*(password|كلمة السر|secret|pin).*"))
                    ed.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_VISIBLE_PASSWORD);
                fs.edit = ed;
                LinearLayout row = new LinearLayout(this);
                row.setOrientation(LinearLayout.HORIZONTAL);
                row.setGravity(Gravity.CENTER_VERTICAL);
                row.addView(ed, new LinearLayout.LayoutParams(0, -2, 1f));
                TextView paste = label("⧉", 20, PURPLE, true);
                paste.setPadding(dp(10), dp(4), dp(4), dp(4));
                paste.setOnClickListener(v -> {
                    ClipboardManager cm = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
                    if (cm != null && cm.getPrimaryClip() != null && cm.getPrimaryClip().getItemCount() > 0) {
                        CharSequence cs = cm.getPrimaryClip().getItemAt(0).coerceToText(this);
                        if (cs != null) ed.setText(cs.toString().trim());
                    }
                });
                row.addView(paste);
                ed.setImeOptions(EditorInfo.IME_ACTION_GO);
                ed.setOnEditorActionListener((v, a, ev) -> { startTool(); return true; });
                c.addView(row, lp(-1, -2, 0, 6, 0, 0));
                return c;
            }
        }
    }

    /** Wrapping row of chips. */
    private static final class FlowLayout extends ViewGroup {
        FlowLayout(Context c) { super(c); }
        @Override protected void onMeasure(int ws, int hs) {
            int maxW = MeasureSpec.getSize(ws), x = 0, y = 0, rowH = 0, gap = (int) (6 * getResources().getDisplayMetrics().density);
            for (int i = 0; i < getChildCount(); i++) {
                View c = getChildAt(i);
                c.measure(MeasureSpec.makeMeasureSpec(maxW, MeasureSpec.AT_MOST), MeasureSpec.UNSPECIFIED);
                if (x + c.getMeasuredWidth() > maxW && x > 0) { x = 0; y += rowH + gap; rowH = 0; }
                x += c.getMeasuredWidth() + gap;
                rowH = Math.max(rowH, c.getMeasuredHeight());
            }
            setMeasuredDimension(maxW, y + rowH);
        }
        @Override protected void onLayout(boolean ch, int l, int t, int r, int b) {
            int maxW = r - l, x = 0, y = 0, rowH = 0, gap = (int) (6 * getResources().getDisplayMetrics().density);
            boolean rtl = getLayoutDirection() == LAYOUT_DIRECTION_RTL;
            for (int i = 0; i < getChildCount(); i++) {
                View c = getChildAt(i);
                int w = c.getMeasuredWidth(), h = c.getMeasuredHeight();
                if (x + w > maxW && x > 0) { x = 0; y += rowH + gap; rowH = 0; }
                int left = rtl ? maxW - x - w : x;
                c.layout(left, y, left + w, y + h);
                x += w + gap;
                rowH = Math.max(rowH, h);
            }
        }
    }

    /** Real test: can this app list the phone storage right now? (whatever permission made it possible) */
    private boolean hasFileAccess() {
        try {
            if (android.os.Build.VERSION.SDK_INT >= 30 && android.os.Environment.isExternalStorageManager()) return true;
        } catch (Exception ignored) {}
        String[] l = new File("/storage/emulated/0").list();
        String[] d = new File("/storage/emulated/0/Download").list();
        return l != null && l.length > 0 && d != null;
    }

    private void askFileAccess() {
        try {
            if (android.os.Build.VERSION.SDK_INT >= 30) {
                try { startActivity(new Intent(android.provider.Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION, android.net.Uri.parse("package:" + getPackageName()))); }
                catch (Exception x) { startActivity(new Intent(android.provider.Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION)); }
                toast(t("Turn ON “Allow access to manage all files”", "فعّل “السماح بإدارة كل الملفات”"));
            } else {
                requestPermissions(new String[]{android.Manifest.permission.READ_EXTERNAL_STORAGE, android.Manifest.permission.WRITE_EXTERNAL_STORAGE}, 7801);
            }
        } catch (Exception e) { toast(String.valueOf(e.getMessage())); }
    }

    private View storageCardView() {
        LinearLayout c = card();
        c.setBackground(round(CARD, dp(12), AMBER));
        c.addView(label("⚠ " + t("One permission is missing: All files access", "ناقص صلاحية وحدة: الوصول لكل الملفات"), 14, AMBER, true));
        c.addView(label(t("Android 11+ needs “All files access” so the tools can read your videos/photos and save to Download. Normal storage permission is not enough.",
            "أندرويد 11 وفوق يحتاج “الوصول لكل الملفات” عشان الأدوات تقرأ الفيديو والصور وتحفظ في التنزيلات. صلاحية التخزين العادية ما تكفي."), 12, TEXT, false));
        TextView b = button("🔓 " + t("Open the setting", "افتح الإعداد"), AMBER);
        b.setOnClickListener(v -> askFileAccess());
        c.addView(b, lp(-1, -2, 0, 10, 0, 0));
        return c;
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (formMode && hasFileAccess() && feedScroll != null && feedScroll.getChildCount() > 0) {
            LinearLayout pg = (LinearLayout) feedScroll.getChildAt(0);
            for (int i = 0; i < pg.getChildCount(); i++) {
                View v = pg.getChildAt(i);
                if (v instanceof LinearLayout && ((LinearLayout) v).getChildCount() > 0 && ((LinearLayout) v).getChildAt(0) instanceof TextView
                    && ((TextView) ((LinearLayout) v).getChildAt(0)).getText().toString().startsWith("⚠")) { pg.removeView(v); break; }
            }
        }
    }

    // ------------------------------------------------------------------ tool runner (the Python engine in Termux, the screen is native)

    private LinearLayout feedList;
    private ScrollView feedScroll;
    private SpannableStringBuilder curText;
    private TextView curTv;
    private LinearLayout curTextCard, curKv;
    private LinearLayout askBox;
    private EditText askField;
    private int fg = TEXT;
    private boolean bold, crPending;
    private final StringBuilder esc = new StringBuilder();
    private boolean inEsc, inEvent;
    private final StringBuilder evBuf = new StringBuilder();
    private TextView statusDot;
    private long backAt, lastOut;
    // ---- apt / pkg install progress card (one fixed card, updated in place, like the Termux installer)
    private LinearLayout aptCard; private View aptFill, aptGap; private TextView aptPct, aptStatus, aptLog;
    private boolean aptMode; private float aptShown, aptTarget; private long aptLastAt; private int aptGets, aptSets;
    private final StringBuilder aptPartial = new StringBuilder();
    private final java.util.ArrayDeque<String> aptRecent = new java.util.ArrayDeque<>();
    private JSONObject runE;
    private String runSub = "", runTitle = "";

    private static final Pattern URL_RE = Pattern.compile("(?i)\\b(?:https?://|www\\.)[^\\s\"'<>()\\[\\]{}]+");
    private static final Pattern NUM_ITEM = Pattern.compile("^\\s*(?:\\[(\\d{1,3})\\]|(\\d{1,3})[)\\.])\\s+(.+)$");

    private void showConsole(JSONObject e, String sub, String title) {
        stopProc();
        formMode = false;
        runE = e; runSub = sub; runTitle = title;
        runIcon = M7LIcon.keyFor(sub, title, e.optString("folder"));
        LinearLayout page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);

        feedScroll = new ScrollView(this);
        feedScroll.setFillViewport(true);
        feedList = new LinearLayout(this);
        feedList.setOrientation(LinearLayout.VERTICAL);
        feedList.setPadding(dp(14), dp(4), dp(14), dp(24));
        feedScroll.addView(feedList);
        page.addView(feedScroll, new LinearLayout.LayoutParams(-1, 0, 1f));

        // status + actions bar
        LinearLayout bar = new LinearLayout(this);
        bar.setOrientation(LinearLayout.HORIZONTAL);
        bar.setGravity(Gravity.CENTER_VERTICAL);
        bar.setPadding(dp(12), dp(8), dp(12), dp(10));
        bar.setBackground(round(CARD2, 0, STROKE));
        statusDot = label("●", 14, AMBER, true);
        bar.addView(statusDot, lp(-2, -2, 0, 0, 8, 0));
        HorizontalScrollView hs = new HorizontalScrollView(this);
        hs.setHorizontalScrollBarEnabled(false);
        LinearLayout chips = new LinearLayout(this);
        chips.setOrientation(LinearLayout.HORIZONTAL);
        hs.addView(chips);
        bar.addView(hs, new LinearLayout.LayoutParams(0, -2, 1f));
        TextView bk = chip("⬅ " + t("Back", "رجوع"), CYAN);
        bk.setOnClickListener(v -> { stopProc(); back(); });
        TextView fold = chip("📁 " + t("Folder", "مجلد"), AMBER);
        fold.setOnClickListener(v -> pickFolder(new File("/sdcard")));
        TextView again = chip("🔁 " + t("Restart", "إعادة"), GREEN);
        again.setOnClickListener(v -> { stopProc(); current = () -> showConsole(e, sub, title); current.run(); });
        TextView clr = chip("🧹 " + t("Clear", "مسح"), PURPLE);
        clr.setOnClickListener(v -> clearFeed());
        TextView stop = chip("⏹ " + t("Stop", "إيقاف"), RED);
        stop.setOnClickListener(v -> stopProc());
        for (TextView c : new TextView[]{bk, fold, again, clr, stop}) chips.addView(c, lp(-2, -2, 0, 0, 6, 0));
        page.addView(bar, new LinearLayout.LayoutParams(-1, -2));

        setPage(title, tr(e, "en"), page);
        clearFeed();
        addCard(hero(runIcon, title, tr(e, "en")));
        startProc(e, sub);
    }

    private void clearFeed() {
        if (feedList == null) return;
        feedList.removeAllViews();
        curText = null; curTv = null; curTextCard = null; curKv = null;
        if (askBox != null && askBox.getParent() == null) askBox = null;
    }

    private void addCard(View v) {
        if (feedList == null) return;
        if (v.getLayoutParams() == null) v.setLayoutParams(lp(-1, -2, 0, 6, 0, 6));
        feedList.addView(v);
        while (feedList.getChildCount() > 260) feedList.removeViewAt(0);
        v.setAlpha(0f);
        v.setTranslationY(dp(10));
        v.animate().alpha(1f).translationY(0).setDuration(200).start();
        scrollEnd();
    }

    private void scrollEnd() {
        if (feedScroll != null) feedScroll.post(() -> feedScroll.fullScroll(View.FOCUS_DOWN));
    }

    // ------------------------------------------------------------------ install progress (apt / pkg) as one fixed card
    private static final Pattern APT_LINE = Pattern.compile(
        "^(Reading package lists|Building dependency tree|Reading state information|The following |Get:\\d|Hit:\\d|Ign:\\d|Err:\\d|Fetched \\d|Need to get |After this operation|\\(Reading database|Preparing to unpack |Unpacking \\S+ \\(|Setting up \\S+ \\(|Selecting previously|Processing triggers|Progress: \\[|\\d+ upgraded, \\d+ newly|WARNING: apt does not|Checking availability of current mirror|\\[\\*\\] https?://|No mirror or mirror group|might want to select|Extracting |Installing |Downloading ).*");

    private boolean looksApt(String line) {
        String t = line.trim();
        if (t.isEmpty()) return false;
        if (APT_LINE.matcher(t).find()) return true;
        if (t.contains("termux-change-repo")) return true;
        return false;
    }

    /** Cheap check: could this chunk contain apt/pkg output anywhere? */
    private boolean aptMaybe(String s) {
        return s.indexOf("Get:") >= 0 || s.indexOf("Reading package") >= 0 || s.indexOf("Setting up ") >= 0
            || s.indexOf("Unpacking ") >= 0 || s.indexOf("The following") >= 0 || s.indexOf("Fetched ") >= 0
            || s.indexOf("Preparing to unpack") >= 0 || s.indexOf("Processing triggers") >= 0
            || s.indexOf("Need to get") >= 0 || s.indexOf("Selecting previously") >= 0
            || s.indexOf("Checking availability") >= 0 || s.indexOf("termux-change-repo") >= 0;
    }

    /** Pulls complete apt/pkg lines out of the stream and feeds them to the install card; returns the rest. */
    private String aptFilter(String s) {
        if (!aptMode && aptPartial.length() == 0 && !aptMaybe(s)) return s;
        String data = aptPartial.length() > 0 ? aptPartial.toString() + s : s;
        aptPartial.setLength(0);
        StringBuilder out = new StringBuilder();
        int i = 0, len = data.length();
        while (i < len) {
            int nl = data.indexOf('\n', i);
            if (nl < 0) {
                String rest = data.substring(i);
                if (aptMode && (rest.startsWith(" ") || looksApt(rest))) aptPartial.append(rest);
                else out.append(rest);
                break;
            }
            String line = data.substring(i, nl);
            i = nl + 1;
            if (!aptConsume(line)) out.append(line).append('\n');
        }
        return out.toString();
    }

    private boolean aptConsume(String line) {
        String t = line.trim();
        boolean apt = looksApt(line);
        if (!aptMode) { if (!apt) return false; aptStart(); }
        // aptMode is on
        if (!apt && !t.isEmpty() && !line.startsWith(" ")) { aptFinish(true); return false; }   // real tool output → install done
        if (t.isEmpty()) return true;                                                            // swallow blanks during install
        // milestones
        if (t.startsWith("Reading package")) aptTarget = Math.max(aptTarget, 7);
        else if (t.startsWith("The following")) aptTarget = Math.max(aptTarget, 11);
        else if (t.startsWith("Get:") || t.startsWith("Hit:") || t.startsWith("Ign:")) { aptGets++; aptTarget = Math.max(aptTarget, Math.min(56, 14 + aptGets * 4)); aptStatus(CYAN, t("⬇ Downloading packages…", "⬇ جاري تنزيل الحزم…") + "  (" + aptGets + ")"); }
        else if (t.startsWith("Fetched")) { aptTarget = Math.max(aptTarget, 61); aptStatus(CYAN, t("⬇ Downloaded – installing…", "⬇ تم التنزيل – جاري التثبيت…")); }
        else if (t.startsWith("Unpacking") || t.startsWith("Preparing to unpack")) { aptTarget = Math.max(aptTarget, Math.min(82, 62 + aptSets * 3)); }
        else if (t.startsWith("Setting up")) { aptSets++; aptTarget = Math.max(aptTarget, Math.min(96, 70 + aptSets * 3)); String pk = t.length() > 11 ? t.substring(11).split(" ")[0] : ""; aptStatus(PURPLE, t("⚙ Installing ", "⚙ جاري تثبيت ") + pk); }
        else if (t.startsWith("Processing triggers")) aptTarget = Math.max(aptTarget, 97);
        aptPush(t);
        return true;
    }

    private void aptStart() {
        aptMode = true; aptShown = 0; aptTarget = 3; aptGets = 0; aptSets = 0; aptLastAt = System.currentTimeMillis();
        aptRecent.clear();
        aptCard = new LinearLayout(this);
        aptCard.setOrientation(LinearLayout.VERTICAL);
        aptCard.setPadding(dp(16), dp(16), dp(16), dp(16));
        aptCard.setBackground(round(Color.parseColor("#0A1613"), dp(18), RED));
        LinearLayout top = new LinearLayout(this); top.setGravity(Gravity.CENTER_VERTICAL);
        TextView ttl = label(t("Installing tools", "جاري تجهيز الأداة"), 15, TEXT, true);
        top.addView(ttl, new LinearLayout.LayoutParams(0, -2, 1f));
        aptPct = label("0%", 26, CYAN, true); aptPct.setShadowLayer(12, 0, 0, CYAN);
        top.addView(aptPct);
        aptCard.addView(top);
        LinearLayout track = new LinearLayout(this);
        track.setBackground(round(Color.parseColor("#12241E"), dp(8), Color.parseColor("#12241E")));
        aptFill = new View(this);
        GradientDrawable fg = new GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT, new int[]{RED, PURPLE, CYAN});
        fg.setCornerRadius(dp(8)); aptFill.setBackground(fg);
        aptGap = new View(this);
        track.addView(aptFill, new LinearLayout.LayoutParams(0, dp(13), 1));
        track.addView(aptGap, new LinearLayout.LayoutParams(0, dp(13), 99));
        LinearLayout.LayoutParams tl = new LinearLayout.LayoutParams(-1, dp(13)); tl.topMargin = dp(12);
        aptCard.addView(track, tl);
        aptStatus = label(t("Starting…", "جاري البدء…"), 12, SUB, false);
        aptStatus.setSingleLine(true); aptStatus.setPadding(0, dp(9), 0, dp(8));
        aptCard.addView(aptStatus);
        aptLog = label("", 10.5f, Color.parseColor("#7CFFB2"), false);
        aptLog.setTextDirection(View.TEXT_DIRECTION_LTR);
        LinearLayout logBox = new LinearLayout(this); logBox.setOrientation(LinearLayout.VERTICAL);
        logBox.setBackground(round(Color.parseColor("#020504"), dp(12), STROKE));
        logBox.setPadding(dp(12), dp(10), dp(12), dp(10));
        logBox.addView(aptLog);
        aptCard.addView(logBox, lp(-1, -2, 0, 0, 0, 0));
        addCard(aptCard);
        aptTick();
    }

    private void aptStatus(int col, String m) { if (aptStatus != null) { aptStatus.setText(m); aptStatus.setTextColor(col); } aptLastAt = System.currentTimeMillis(); }

    private void aptPush(String line) {
        aptRecent.addLast(line.length() > 120 ? line.substring(0, 120) : line);
        while (aptRecent.size() > 3) aptRecent.pollFirst();
        if (aptLog != null) { StringBuilder b = new StringBuilder(); for (String l : aptRecent) { if (b.length() > 0) b.append('\n'); b.append(l); } aptLog.setText(b.toString()); }
        aptLastAt = System.currentTimeMillis();
    }

    private void aptTick() {
        if (!aptMode || aptCard == null) return;
        long idle = System.currentTimeMillis() - aptLastAt;
        if (idle > 600 && aptTarget < 92) aptTarget += (92 - aptTarget) * 0.012f;
        aptShown += (aptTarget - aptShown) * 0.12f;
        aptApply(aptShown);
        ui.postDelayed(this::aptTick, 40);
    }

    private void aptApply(float v) {
        if (aptPct != null) aptPct.setText(String.format(java.util.Locale.US, "%d%%", (int) v));
        if (aptFill != null && aptGap != null) {
            int p = Math.max(1, Math.min(100, (int) v));
            ((LinearLayout.LayoutParams) aptFill.getLayoutParams()).weight = p;
            ((LinearLayout.LayoutParams) aptGap.getLayoutParams()).weight = 100 - p;
            aptFill.getParent().requestLayout();
        }
    }

    private void aptFinish(boolean ok) {
        if (!aptMode) return;
        aptMode = false;
        if (aptCard != null) {
            ((GradientDrawable) aptCard.getBackground()).setStroke(dp(2), ok ? GREEN : RED);
            aptApply(ok ? 100 : aptShown);
            if (aptPct != null) { aptPct.setTextColor(ok ? GREEN : RED); aptPct.setShadowLayer(12, 0, 0, ok ? GREEN : RED); }
            if (aptStatus != null) { aptStatus.setTextColor(ok ? GREEN : RED); aptStatus.setText(ok ? t("✔ Ready", "✔ جاهز") : t("✖ Failed", "✖ فشل")); }
        }
        aptCard = null; aptFill = null; aptGap = null; aptPct = null; aptStatus = null; aptLog = null;
    }

    private File prepareTool(JSONObject e) throws Exception {
        String rel = e.optString("cat") + "/" + e.optString("folder");
        File dest = new File(HOME + "/tools/" + rel);
        copyAsset("tool/" + rel, dest);
        try { copyAsset("myterm/m7l_deps.py", new File(HOME + "/.m7l/m7l_deps.py")); } catch (Exception ignored) {}
        try { copyAsset("myterm/m7l_cnf.sh", new File(HOME + "/.m7l/m7l_cnf.sh")); } catch (Exception ignored) {}
        return dest;
    }

    private void startProc(JSONObject e, String sub) {
        shownFiles.clear();
        if (!new File(TermuxConstants.TERMUX_BIN_PREFIX_DIR_PATH + "/bash").exists()) {
            status("err", t("The environment is still being set up – open the terminal once, then try again.", "البيئة لسه تتجهز – افتح الطرفية مرة وحدة وبعدين جرّب."));
            setStatus(RED);
            return;
        }
        final File dir;
        try { dir = prepareTool(e); }
        catch (Exception x) { status("err", String.valueOf(x.getMessage())); setStatus(RED); return; }
        String script = "export M7L_TOOL=1 M7L_UI=1 M7L_ARABIC=0 PYTHONUNBUFFERED=1 PYTHONIOENCODING=utf-8 TERM=dumb COLUMNS=48; " +
            "[ -f ~/.m7l/tor_env ] && . ~/.m7l/tor_env 2>/dev/null; " +
            "command -v python >/dev/null 2>&1 || { echo '[M7L] Installing python…'; pkg install -y python; }; " +
            "[ -f ~/.m7l/m7l_deps.py ] && python ~/.m7l/m7l_deps.py main.py; " +
            "printf '\\033[2J'; exec python -u main.py";
        try {
            HashMap<String, String> env = new TermuxShellEnvironment().getEnvironment(this, false);
            if (formMode) env.put("M7L_FORM", "1"); else env.remove("M7L_FORM");
            if (!sub.isEmpty()) env.put("M7L_SUB", sub);
            else env.remove("M7L_SUB");
            ProcessBuilder pb = new ProcessBuilder(TermuxConstants.TERMUX_BIN_PREFIX_DIR_PATH + "/bash", "-c", script);
            pb.directory(dir);
            pb.redirectErrorStream(true);
            Map<String, String> penv = pb.environment();
            penv.clear();
            penv.putAll(env);
            if (!penv.containsKey("TMPDIR")) penv.put("TMPDIR", TermuxConstants.TERMUX_PREFIX_DIR_PATH + "/tmp");
            final Process p = pb.start();
            proc = p;
            procIn = p.getOutputStream();
            writer = Executors.newSingleThreadExecutor();
            setStatus(GREEN);
            askCount = 0;
            status("info", t("Preparing the tool…", "جاري تجهيز الأداة…"));
            if (!formMode && !hasFileAccess()) addCard(storageCardView());
            new Thread(() -> {
                try (InputStreamReader r = new InputStreamReader(p.getInputStream(), "UTF-8")) {
                    char[] buf = new char[4096];
                    int n;
                    while ((n = r.read(buf)) > 0) {
                        final String chunk = new String(buf, 0, n);
                        ui.post(() -> { if (proc == p) feed(chunk); });
                    }
                } catch (Exception ignored) {}
                int code = -1;
                try { code = p.waitFor(); } catch (Exception ignored) {}
                final int fc = code;
                ui.post(() -> {
                    if (proc != p) return;
                    proc = null;
                    if (aptMode) aptFinish(fc == 0);
                    closeText();
                    lockAsk(null);
                    setStatus(SUB);
                    if (System.currentTimeMillis() - backAt < 4000) { backAt = 0; back(); return; }
                    if (formMode) {
                        waitingAgain = false; waitingLoop = null;
                        setStartState(false, null);
                        if (fc != 0) status("err", t("Stopped with code ", "توقفت بكود ") + fc);
                        return;
                    }
                    finishedCard(fc);
                });
            }).start();
            ui.postDelayed(idleCheck, 1500);
        } catch (Exception x) {
            status("err", String.valueOf(x.getMessage()));
            setStatus(RED);
        }
    }

    private void storageCard() {
        LinearLayout c = card();
        c.setBackground(round(CARD, dp(12), AMBER));
        c.addView(label("⚠ " + t("The tools can't see your files yet", "الأدوات ما تشوف ملفاتك للحين"), 14, AMBER, true));
        c.addView(label(t("Allow file access once so tools can open your videos, photos and save results to Download.",
            "اسمح بالوصول للملفات مرة وحدة عشان الأدوات تفتح الفيديو والصور وتحفظ النتائج في التنزيلات."), 12.5f, TEXT, false));
        TextView b = button("🔓 " + t("Allow file access", "اسمح بالوصول للملفات"), AMBER);
        b.setOnClickListener(v -> new Thread(() -> {
            try { com.termux.shared.android.PermissionUtils.checkAndRequestLegacyOrManageExternalStoragePermission(this, 7801, true); } catch (Exception ignored) {}
        }).start());
        c.addView(b, lp(-1, -2, 0, 10, 0, 0));
        addCard(c);
    }

    private void finishedCard(int code) {
        LinearLayout c = card();
        c.setGravity(Gravity.CENTER_HORIZONTAL);
        c.addView(label((code == 0 ? "✔ " : "■ ") + t("Tool finished", "انتهت الأداة") + (code == 0 ? "" : "  (" + code + ")"), 15, code == 0 ? GREEN : AMBER, true));
        LinearLayout r = new LinearLayout(this);
        r.setOrientation(LinearLayout.HORIZONTAL);
        r.setGravity(Gravity.CENTER);
        TextView a = chip("🔁 " + t("Run again", "شغّلها مرة ثانية"), GREEN);
        a.setOnClickListener(v -> { current = () -> showConsole(runE, runSub, runTitle); current.run(); });
        TextView b = chip("⬅ " + t("Back to the list", "رجوع للقائمة"), CYAN);
        b.setOnClickListener(v -> back());
        r.addView(a, lp(-2, -2, 0, 10, 8, 0));
        r.addView(b, lp(-2, -2, 0, 10, 0, 0));
        c.addView(r);
        addCard(c);
    }

    /** A raw input() without our question card: after a short quiet time, turn the last unfinished line into a question. */
    private final Runnable idleCheck = new Runnable() {
        @Override public void run() {
            if (proc == null) return;
            if (askBox == null && curText != null && curText.length() > 0 && curText.charAt(curText.length() - 1) != '\n'
                && System.currentTimeMillis() - lastOut > 1200) {
                int st = lastLineStart(curText);
                String prompt = curText.subSequence(st, curText.length()).toString().trim();
                curText.delete(st, curText.length());
                if (curTv != null) curTv.setText(curText);
                closeText();
                askCard(prompt.replaceAll("^[➜>:\\s]+|[:\\s]+$", ""));
            }
            ui.postDelayed(this, 700);
        }
    };

    private void setStatus(int color) {
        if (statusDot == null) return;
        statusDot.setTextColor(color);
        if (statusDot.getTag() instanceof android.animation.Animator) ((android.animation.Animator) statusDot.getTag()).cancel();
        statusDot.setAlpha(1f);
        if (color == GREEN) {
            android.animation.ObjectAnimator a = android.animation.ObjectAnimator.ofFloat(statusDot, "alpha", 1f, 0.25f);
            a.setDuration(700);
            a.setRepeatMode(android.animation.ValueAnimator.REVERSE);
            a.setRepeatCount(android.animation.ValueAnimator.INFINITE);
            a.start();
            statusDot.setTag(a);
        }
    }

    private void send(String line) {
        if (proc == null || procIn == null) { toast(t("The tool is not running", "الأداة مو شغالة")); return; }
        final OutputStream o = procIn;
        writer.execute(() -> {
            try { o.write((line + "\n").getBytes("UTF-8")); o.flush(); } catch (Exception ignored) {}
        });
    }

    private void stopProc() {
        ui.removeCallbacks(idleCheck);
        Process p = proc;
        proc = null;
        if (p != null) {
            try { p.destroy(); } catch (Exception ignored) {}
            if (aptMode) aptFinish(false);
            closeText();
            lockAsk(null);
            status("err", t("Stopped", "تم الإيقاف"));
            setStatus(RED);
            if (formMode) { waitingAgain = false; waitingLoop = null; setStartState(false, null); }
        }
        if (writer != null) { writer.shutdownNow(); writer = null; }
        procIn = null;
    }

    // ---- stream → cards

    private void feed(String s) {
        lastOut = System.currentTimeMillis();
        s = aptFilter(s);
        if (s.isEmpty()) return;
        StringBuilder run = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (inEvent) {
                if (c == '\n') { inEvent = false; flushRun(run); handleEvent(evBuf.toString()); evBuf.setLength(0); }
                else evBuf.append(c);
                continue;
            }
            if (c == 0x1e) { flushRun(run); inEvent = true; evBuf.setLength(0); continue; }
            if (inEsc) {
                esc.append(c);
                if (escDone()) { flushRun(run); handleEsc(esc.toString()); esc.setLength(0); inEsc = false; }
                else if (esc.length() > 64) { esc.setLength(0); inEsc = false; }
                continue;
            }
            if (c == 27) { inEsc = true; esc.setLength(0); esc.append(c); continue; }
            if (c == '\r') {
                if (i + 1 < s.length() && s.charAt(i + 1) == '\n') continue;
                flushRun(run);
                crPending = true;
                continue;
            }
            if (c == 7 || c == 8 || (c < 32 && c != '\n' && c != '\t')) continue;
            if (crPending && c != '\n') {
                flushRun(run);
                if (curText != null) curText.delete(lastLineStart(curText), curText.length());
                crPending = false;
            }
            if (c == '\n') crPending = false;
            run.append(c);
        }
        flushRun(run);
        if (curTv != null) curTv.setText(curText);
        scrollEnd();
    }

    private static int lastLineStart(CharSequence b) {
        for (int i = b.length() - 1; i >= 0; i--) if (b.charAt(i) == '\n') return i + 1;
        return 0;
    }

    private void flushRun(StringBuilder run) {
        if (run.length() == 0) return;
        if (curText == null) {
            if (run.toString().trim().isEmpty()) { run.setLength(0); return; }
            openText();
        }
        int st = curText.length();
        curText.append(run);
        int en = curText.length();
        if (fg != TEXT) curText.setSpan(new ForegroundColorSpan(fg), st, en, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        if (bold) curText.setSpan(new StyleSpan(Typeface.BOLD), st, en, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        if (curText.length() > 60000) { curText.delete(0, curText.length() - 50000); checkedTo = 0; }
        run.setLength(0);
        dropNoise();
    }

    private void openText() {
        curKv = null;
        curText = new SpannableStringBuilder();
        checkedTo = 0;
        curTextCard = card();
        GradientDrawable term = new GradientDrawable();
        term.setColor(Color.parseColor("#010604"));
        term.setCornerRadius(dp(10));
        term.setStroke(dp(1.2f), Color.parseColor("#1F6B4E"));
        curTextCard.setBackground(term);
        curTextCard.setPadding(dp(12), dp(8), dp(12), dp(10));
        LinearLayout bar = new LinearLayout(this);
        bar.setOrientation(LinearLayout.HORIZONTAL);
        bar.setGravity(Gravity.CENTER_VERTICAL);
        for (int c : new int[]{RED, AMBER, GREEN}) { TextView d = label("●", 9, c, true); d.setPadding(0, 0, dp(4), 0); bar.addView(d); }
        TextView path = label("  m7l@termux:~/" + (runSub.isEmpty() ? "tool" : runSub) + " $", 10.5f, SUB, true);
        path.setTextDirection(View.TEXT_DIRECTION_LTR);
        bar.addView(path);
        curTextCard.addView(bar, lp(-1, -2, 0, 0, 0, 6));
        curTv = label("", 12.5f, Color.parseColor("#9DFFD2"), false);
        curTv.setLineSpacing(0, 1.12f);
        curTv.setTextIsSelectable(true);
        curTv.setTextDirection(View.TEXT_DIRECTION_FIRST_STRONG_LTR);
        curTextCard.addView(curTv);
        addCard(curTextCard);
    }

    private int checkedTo;
    private static final Pattern FORM_NOISE = Pattern.compile("^\\s*(?:\\[?\\d{1,3}[\\])\\.]\\s.*|.*📁.*|.*0\\) ⬅.*|.*(?:To use another folder|Another folder\\?|لاستخدام مجلد ثاني|مجلد ثاني\\?).*)$");

    /** In a tool's own screen the app already answered the lists (files, choices) – hide them from the log. */
    private void dropNoise() {
        if (!formMode || curText == null) return;
        int i = checkedTo;
        while (true) {
            int nl = -1;
            for (int k = i; k < curText.length(); k++) if (curText.charAt(k) == '\n') { nl = k; break; }
            if (nl < 0) break;
            String line = curText.subSequence(i, nl).toString();
            if (FORM_NOISE.matcher(line).matches() || (line.trim().isEmpty() && (i == 0 || (i >= 1 && curText.charAt(i - 1) == '\n' && i >= 2 && curText.charAt(i - 2) == '\n')))) {
                curText.delete(i, nl + 1);
            } else i = nl + 1;
        }
        checkedTo = i;
    }

    /** Text block finished: trim it, add copy, links (copy / open) and numbered choices as buttons. */
    private void closeText() {
        if (curText == null) return;
        while (curText.length() > 0 && Character.isWhitespace(curText.charAt(curText.length() - 1))) curText.delete(curText.length() - 1, curText.length());
        while (curText.length() > 0 && curText.charAt(0) == '\n') curText.delete(0, 1);
        final String plain = curText.toString();
        scanFiles(plain);
        if (plain.trim().isEmpty()) { if (curTextCard != null) feedList.removeView(curTextCard); curText = null; curTv = null; curTextCard = null; return; }
        curTv.setText(curText);
        LinearLayout box = curTextCard;
        List<String[]> opts = new ArrayList<>();
        for (String ln : plain.split("\n")) {
            Matcher m = NUM_ITEM.matcher(ln);
            if (m.find()) opts.add(new String[]{m.group(1) != null ? m.group(1) : m.group(2), m.group(3).trim()});
        }
        if (!formMode && opts.size() >= 2 && opts.size() <= 60) {
            curTv.setVisibility(plain.split("\n").length <= opts.size() + 1 ? View.GONE : View.VISIBLE);
            for (String[] o : opts) box.addView(optionRow(o[0], o[1]), lp(-1, -2, 0, 4, 0, 0));
        }
        Matcher u = URL_RE.matcher(plain);
        java.util.LinkedHashSet<String> urls = new java.util.LinkedHashSet<>();
        while (u.find() && urls.size() < 30) urls.add(u.group().replaceAll("[.,;:!?]+$", ""));
        for (String url : urls) box.addView(linkRow(url), lp(-1, -2, 0, 6, 0, 0));
        TextView cp = label("📋 " + t("Copy", "نسخ"), 12, SUB, true);
        cp.setGravity(Gravity.END);
        cp.setPadding(0, dp(8), 0, 0);
        cp.setOnClickListener(v -> copy(plain));
        box.addView(cp);
        curText = null; curTv = null; curTextCard = null;
    }

    private View optionRow(String num, String text) {
        LinearLayout r = new LinearLayout(this);
        r.setOrientation(LinearLayout.HORIZONTAL);
        r.setGravity(Gravity.CENTER_VERTICAL);
        r.setPadding(dp(10), dp(9), dp(10), dp(9));
        r.setBackground(round(CARD2, dp(14), STROKE));
        TextView n = label(num, 13, Color.WHITE, true);
        n.setGravity(Gravity.CENTER);
        GradientDrawable g = new GradientDrawable(GradientDrawable.Orientation.TL_BR, new int[]{RED, PURPLE});
        g.setCornerRadius(dp(10));
        n.setBackground(g);
        r.addView(n, new LinearLayout.LayoutParams(dp(30), dp(30)));
        TextView tx = label(text, 14, TEXT, false);
        tx.setPadding(dp(10), 0, 0, 0);
        r.addView(tx, new LinearLayout.LayoutParams(0, -2, 1f));
        pressable(r, v -> { if (askBox != null) answer(num, num + " • " + text); else toast(t("Wait for the question", "انتظر السؤال")); });
        return r;
    }

    private View linkRow(String url) {
        LinearLayout r = new LinearLayout(this);
        r.setOrientation(LinearLayout.HORIZONTAL);
        r.setGravity(Gravity.CENTER_VERTICAL);
        r.setPadding(dp(10), dp(8), dp(8), dp(8));
        r.setBackground(round(Color.parseColor("#0D1A22"), dp(14), Color.parseColor("#1E4A55")));
        TextView tx = label("🔗 " + url, 12.5f, CYAN, false);
        tx.setSingleLine(true);
        tx.setEllipsize(android.text.TextUtils.TruncateAt.MIDDLE);
        tx.setTextDirection(View.TEXT_DIRECTION_LTR);
        r.addView(tx, new LinearLayout.LayoutParams(0, -2, 1f));
        TextView c = chip("📋", CYAN);
        c.setOnClickListener(v -> copy(url));
        TextView o = chip("↗", GREEN);
        o.setOnClickListener(v -> openUrl(url));
        r.addView(c, lp(-2, -2, 6, 0, 0, 0));
        r.addView(o, lp(-2, -2, 6, 0, 0, 0));
        r.setOnClickListener(v -> copy(url));
        return r;
    }

    /** Copy only what is worth copying (links, IPs, ids, text) – not true/false or tiny numbers. */
    private static boolean worthCopy(String v) {
        if (v == null) return false;
        String x = v.trim();
        if (x.length() < 4) return false;
        if (x.matches("(?i)true|false|null|none|yes|no|n/a|ok|error|unknown|—|-")) return false;
        if (x.matches("-?[\\d,]{1,6}(\\.\\d+)?\\s*%?")) return false;
        return true;
    }

    private void copy(String s) {
        ClipboardManager cm = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
        if (cm != null) cm.setPrimaryClip(ClipData.newPlainText("M7L", s));
        toast(t("Copied", "تم النسخ"));
    }

    private void openUrl(String url) {
        try { startActivity(new Intent(Intent.ACTION_VIEW, android.net.Uri.parse(url.startsWith("www.") ? "https://" + url : url))); }
        catch (Exception e) { copy(url); }
    }

    private void handleEvent(String js) {
        JSONObject ev;
        try { ev = new JSONObject(js); } catch (Exception x) { return; }
        String k = ev.optString("t");
        switch (k) {
            case "banner": {
                closeText(); curKv = null;
                if (ev.optString("title").trim().equals(runTitle.trim())) break;
                LinearLayout c = card();
                TextView tt = label("◆ " + ev.optString("title"), 16, TEXT, true);
                c.addView(tt);
                String sub = ev.optString("sub");
                if (!sub.isEmpty()) c.addView(label(sub, 12.5f, SUB, false));
                addCard(c);
                break;
            }
            case "ask": closeText(); curKv = null; askCard(ev.optString("p")); break;
            case "kv": closeText(); kvRow(ev.optString("k"), ev.optString("v")); break;
            case "ok": case "err": case "info": closeText(); curKv = null; status(k, ev.optString("m")); break;
            case "cookies": closeText(); curKv = null; addCard(loginCard(ev.optString("site"), ev.optBoolean("have"))); break;
        }
    }

    /** The site wants a login (Instagram rate limit, private post …): sign in once inside the app. */
    private View loginCard(final String site, boolean have) {
        LinearLayout c = card();
        c.setBackground(round(CARD2, dp(14), AMBER));
        String name = M7LCookieLoginActivity.siteName(site);
        c.addView(label("🍪 " + (have ? t(name + " login expired", "انتهى دخول " + name)
                : t("Optional: sign in to " + name, "اختياري: تسجيل الدخول في " + name)), 15, AMBER, true));
        TextView why = label(have
                ? t("Sign in again, save, then run the download again.", "سجّل دخولك من جديد واحفظ، بعدها شغّل التحميل مرة ثانية.")
                : t("Public posts download without an account. Only if it keeps refusing, or the post is private, "
                        + "sign in here; the login stays on this phone only.",
                "المنشورات العامة تنزل بدون حساب. فقط لو استمر الرفض أو المنشور خاص سجّل دخولك هنا، "
                        + "والدخول ينحفظ في جوالك فقط."), 13, TEXT, false);
        why.setPadding(0, dp(6), 0, dp(10));
        c.addView(why);
        TextView go = label("🔑  " + t("Sign in to " + name, "تسجيل الدخول في " + name), 15, GREEN, true);
        go.setGravity(Gravity.CENTER);
        go.setPadding(dp(12), dp(12), dp(12), dp(12));
        go.setBackground(round(CARD, dp(12), GREEN));
        pressable(go, v -> {
            Intent i = new Intent(this, M7LCookieLoginActivity.class);
            i.putExtra(M7LCookieLoginActivity.EXTRA_SITE, site);
            startActivity(i);
        });
        c.addView(go, lp(-1, -2, 0, 0, 0, 0));
        TextView hint = label(t("After saving, tap “Run again”.", "بعد الحفظ اضغط «تشغيل مرة ثانية»."), 12, SUB, false);
        hint.setPadding(0, dp(8), 0, 0);
        c.addView(hint);
        return c;
    }

    private final java.util.Set<String> shownFiles = new java.util.HashSet<>();
    private static final Pattern PATH_RE = Pattern.compile("(/(?:storage|sdcard|data/data/com\\.termux)[^\\s'\"<>|]*?\\.[A-Za-z0-9]{2,5})(?=[\\s'\")]|$)");

    /** Any result file the tool printed → a card with open / share / save to the phone. */
    private void scanFiles(String text) {
        Matcher m = PATH_RE.matcher(text);
        while (m.find()) {
            String p = m.group(1);
            File f = new File(p);
            if (!shownFiles.contains(p) && f.isFile() && f.length() > 0) { shownFiles.add(p); addCard(fileCard(f)); }
        }
    }

    private View fileCard(File f) {
        LinearLayout c = card();
        c.setBackground(round(CARD, dp(12), GREEN));
        LinearLayout top = new LinearLayout(this);
        top.setOrientation(LinearLayout.HORIZONTAL);
        top.setGravity(Gravity.CENTER_VERTICAL);
        String n = f.getName().toLowerCase();
        top.addView(icon(n.matches(".*\\.(mp4|mkv|mov|webm|avi|3gp|gif)$") ? "video" : n.matches(".*\\.(mp3|m4a|wav|aac|ogg|opus|flac)$") ? "music"
            : n.matches(".*\\.(jpe?g|png|webp|bmp|heic)$") ? "image" : "folder", GREEN, 44));
        LinearLayout tx = new LinearLayout(this);
        tx.setOrientation(LinearLayout.VERTICAL);
        tx.setPadding(dp(10), 0, 0, 0);
        tx.addView(label("✔ " + t("Result file", "ملف النتيجة"), 12, GREEN, true));
        TextView nm = label(f.getName(), 14, TEXT, true);
        nm.setTextDirection(View.TEXT_DIRECTION_LTR);
        tx.addView(nm);
        long sz = f.length();
        tx.addView(label((sz > 1048576 ? String.format(java.util.Locale.US, "%.1f MB", sz / 1048576.0) : (sz / 1024) + " KB") + "  •  " + f.getParent(), 10.5f, SUB, false));
        top.addView(tx, new LinearLayout.LayoutParams(0, -2, 1f));
        c.addView(top);
        LinearLayout b = new LinearLayout(this);
        b.setOrientation(LinearLayout.HORIZONTAL);
        TextView open = chip("▶ " + t("Open", "فتح"), GREEN), share = chip("↗ " + t("Share", "مشاركة"), CYAN), save = chip("💾 " + t("Save to phone", "احفظ في الجوال"), AMBER);
        open.setOnClickListener(v -> openFile(f, false));
        share.setOnClickListener(v -> openFile(f, true));
        save.setOnClickListener(v -> saveCopy(f));
        b.addView(open, lp(-2, -2, 0, 10, 6, 0));
        b.addView(share, lp(-2, -2, 0, 10, 6, 0));
        if (!f.getAbsolutePath().startsWith("/storage/emulated/0/Download")) b.addView(save, lp(-2, -2, 0, 10, 0, 0));
        HorizontalScrollView hs = new HorizontalScrollView(this);
        hs.setHorizontalScrollBarEnabled(false);
        hs.addView(b);
        c.addView(hs);
        return c;
    }

    private void openFile(File f, boolean share) {
        try {
            android.net.Uri u = UriUtils.getContentUri(TermuxConstants.TERMUX_FILE_SHARE_URI_AUTHORITY, f.getAbsolutePath());
            String ext = f.getName().contains(".") ? f.getName().substring(f.getName().lastIndexOf('.') + 1).toLowerCase() : "";
            String mime = android.webkit.MimeTypeMap.getSingleton().getMimeTypeFromExtension(ext);
            if (mime == null) mime = "*/*";
            Intent i = new Intent(share ? Intent.ACTION_SEND : Intent.ACTION_VIEW);
            if (share) { i.setType(mime); i.putExtra(Intent.EXTRA_STREAM, u); } else i.setDataAndType(u, mime);
            i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            startActivity(Intent.createChooser(i, f.getName()));
        } catch (Exception e) { toast(String.valueOf(e.getMessage())); }
    }

    private File saveSrc;
    private static final int REQ_SAVE = 8803;

    private void saveCopy(File f) {
        File dl = M7LFx.saveDirFor(this, f.getName());
        if ((dl.isDirectory() || dl.mkdirs()) && dl.canWrite()) {
            File out = new File(dl, f.getName());
            new Thread(() -> {
                String err = null;
                try (InputStream in = new java.io.FileInputStream(f); FileOutputStream o = new FileOutputStream(out)) {
                    byte[] b = new byte[65536]; int n; while ((n = in.read(b)) > 0) o.write(b, 0, n);
                } catch (Exception e) { err = e.getMessage(); }
                final String fe = err;
                ui.post(() -> toast(fe == null ? "💾 Download/M7L TERMUX/" + M7LFx.kindFolder(f.getName()) + "/" + f.getName() : "✖ " + fe));
            }).start();
            return;
        }
        saveSrc = f;
        Intent i = new Intent(Intent.ACTION_CREATE_DOCUMENT);
        i.addCategory(Intent.CATEGORY_OPENABLE);
        i.setType("*/*");
        i.putExtra(Intent.EXTRA_TITLE, f.getName());
        startActivityForResult(i, REQ_SAVE);
    }

    private void status(String kind, String m) {
        int col = kind.equals("ok") ? GREEN : kind.equals("err") ? RED : CYAN;
        String ic = kind.equals("ok") ? "✔" : kind.equals("err") ? "✖" : "•";
        LinearLayout r = new LinearLayout(this);
        r.setOrientation(LinearLayout.HORIZONTAL);
        r.setGravity(Gravity.CENTER_VERTICAL);
        r.setPadding(dp(12), dp(9), dp(12), dp(9));
        r.setBackground(round(CARD2, dp(14), col));
        TextView a = label(ic, 15, col, true);
        r.addView(a);
        TextView b = label(m.trim(), 13.5f, kind.equals("info") ? TEXT : col, kind.equals("err"));
        b.setTextIsSelectable(true);
        b.setPadding(dp(10), 0, 0, 0);
        r.addView(b, new LinearLayout.LayoutParams(0, -2, 1f));
        r.setLayoutParams(lp(-1, -2, 0, 4, 0, 4));
        addCard(r);
        if (!kind.equals("err")) scanFiles(m);
        Matcher u = URL_RE.matcher(m);
        while (u.find()) addCard(linkRow(u.group()));
    }

    private void kvRow(String key, String val) {
        if (curKv == null) {
            curKv = card();
            curKv.setBackground(round(CARD, dp(12), Color.parseColor("#1F3B2E")));
            addCard(curKv);
            TextView all = label("📋 " + t("Copy all", "نسخ الكل"), 12, SUB, true);
            all.setGravity(Gravity.END);
            all.setTag("copyall");
            final LinearLayout kvCard = curKv;
            all.setOnClickListener(v -> {
                StringBuilder b = new StringBuilder();
                for (int i = 0; i < kvCard.getChildCount(); i++) if (kvCard.getChildAt(i).getTag() instanceof String[]) {
                    String[] p = (String[]) kvCard.getChildAt(i).getTag();
                    b.append(p[0]).append(": ").append(p[1]).append('\n');
                }
                copy(b.toString().trim());
            });
            curKv.addView(all);
        }
        LinearLayout r = new LinearLayout(this);
        r.setOrientation(LinearLayout.HORIZONTAL);
        r.setGravity(Gravity.CENTER_VERTICAL);
        r.setPadding(0, dp(6), 0, dp(6));
        r.setTag(new String[]{key.trim(), val.trim()});
        LinearLayout tx = new LinearLayout(this);
        tx.setOrientation(LinearLayout.VERTICAL);
        tx.addView(label(key.trim(), 12, SUB, true));
        boolean isUrl = URL_RE.matcher(val.trim()).matches();
        TextView v = label(val.trim(), 15.5f, isUrl ? CYAN : GREEN, true);
        v.setTextIsSelectable(true);
        tx.addView(v);
        r.addView(tx, new LinearLayout.LayoutParams(0, -2, 1f));
        if (worthCopy(val)) {
            TextView c = label("⧉", 18, CYAN, true);
            c.setPadding(dp(10), dp(4), dp(4), dp(4));
            c.setOnClickListener(x -> copy(val.trim()));
            r.addView(c);
        }
        if (isUrl) {
            TextView o = label("↗", 18, GREEN, true);
            o.setPadding(dp(8), dp(6), dp(4), dp(6));
            o.setOnClickListener(x -> openUrl(val.trim()));
            r.addView(o);
        }
        curKv.addView(r, curKv.getChildCount() - 1);
        scrollEnd();
    }

    /** Question from the tool → a native card with a field, a send button and quick answers. */
    private void askCard(String raw) {
        if (isExitPrompt(raw)) { closeText(); send(""); return; }
        if (formMode && formAnswer(raw)) return;
        askCardUI(raw);
    }

    private void askCardUI(String raw) {
        lockAsk(null);
        String p = raw;
        boolean save = p.contains("s = save");
        String def = null;
        Matcher d = Pattern.compile("\\(\\s*Enter\\s*=\\s*([^)]*)\\)").matcher(p);
        if (d.find()) def = d.group(1).trim();
        boolean again = p.matches("(?is).*Enter\\s*=\\s*again.*");
        p = p.replaceAll("\\s*\\((?:s = save, )?0 = (?:back|رجوع)\\)", "").replaceAll("\\s*\\(\\s*Enter\\s*=\\s*[^)]*\\)", "")
            .replace("('q' to quit)", "").replace("Enter = again, 0 = back", "").trim();
        boolean yn = p.matches("(?is).*(\\(y/n\\)|\\[y/n\\]|y/N|Y/n).*");
        askBox = card();
        askBox.setBackground(round(Color.parseColor("#0E0A18"), dp(12), PURPLE));
        if (!p.isEmpty()) askBox.addView(label("➜ " + p, 15, TEXT, true));
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER_VERTICAL);
        askField = input(def != null && !def.isEmpty() ? def : t("Type the answer…", "اكتب الجواب…"), InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        askField.setImeOptions(EditorInfo.IME_ACTION_SEND);
        askField.setTextDirection(View.TEXT_DIRECTION_ANY_RTL);
        row.addView(askField, new LinearLayout.LayoutParams(0, -2, 1f));
        TextView go = label("➤", 20, Color.WHITE, true);
        go.setGravity(Gravity.CENTER);
        GradientDrawable g = new GradientDrawable(GradientDrawable.Orientation.TL_BR, new int[]{RED, PURPLE});
        g.setCornerRadius(dp(24));
        go.setBackground(g);
        row.addView(go, lp(dp(48), dp(48), 8, 0, 0, 0));
        if (!again) askBox.addView(row, lp(-1, -2, 0, 10, 0, 0));
        final EditText f = askField;
        Runnable submit = () -> { String a = f.getText().toString(); answer(a, a.isEmpty() ? "↵" : a); };
        go.setOnClickListener(v -> submit.run());
        f.setOnEditorActionListener((v, a, ev) -> { submit.run(); return true; });
        LinearLayout qs = new LinearLayout(this);
        qs.setOrientation(LinearLayout.HORIZONTAL);
        List<TextView> quick = new ArrayList<>();
        if (again) {
            TextView a1 = chip("🔁 " + t("Again", "مرة ثانية"), GREEN); a1.setOnClickListener(v -> answer("", t("Again", "مرة ثانية"))); quick.add(a1);
            TextView a2 = chip("⬅ " + t("Back", "رجوع"), CYAN); a2.setOnClickListener(v -> { backAt = System.currentTimeMillis(); answer("0", t("Back", "رجوع")); }); quick.add(a2);
        }
        if (def != null) { final String dd = def; TextView c = chip("↵ " + (dd.isEmpty() ? "Enter" : dd), CYAN); c.setOnClickListener(v -> answer("", "↵ " + dd)); quick.add(c); }
        if (yn) {
            TextView y = chip(t("Yes", "نعم"), GREEN); y.setOnClickListener(v -> answer("y", t("Yes", "نعم"))); quick.add(y);
            TextView n = chip(t("No", "لا"), RED); n.setOnClickListener(v -> answer("n", t("No", "لا"))); quick.add(n);
        }
        if (save) { TextView s = chip("💾 " + t("Save result", "احفظ النتيجة"), AMBER); s.setOnClickListener(v -> answer("s", "💾")); quick.add(s); }
        String low = raw.toLowerCase();
        boolean wantsUrl = low.matches("(?s).*(url|link|رابط|http).*");
        boolean wantsFile = !wantsUrl && low.matches("(?s).*(file|video|audio|image|photo|picture|pdf|apk|mp3|mp4|ملف|فيديو|صوت|صورة|الصور|مسار|path).*");
        boolean wantsDir = !wantsUrl && low.matches("(?s).*(folder|directory|مجلد).*");
        if (wantsFile) {
            TextView fc = chip("📂 " + t("Pick a file", "اختر ملف"), GREEN);
            fc.setOnClickListener(v -> pickDoc(false, low));
            quick.add(0, fc);
        }
        if (wantsDir) {
            TextView dc = chip("📁 " + t("Pick a folder", "اختر مجلد"), AMBER);
            dc.setOnClickListener(v -> pickDoc(true, low));
            quick.add(0, dc);
        }
        TextView paste = chip("📋 " + t("Paste", "لصق"), PURPLE);
        paste.setOnClickListener(v -> {
            ClipboardManager cm = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
            if (cm != null && cm.getPrimaryClip() != null && cm.getPrimaryClip().getItemCount() > 0) {
                CharSequence c = cm.getPrimaryClip().getItemAt(0).coerceToText(this);
                if (c != null) f.append(c);
            }
        });
        if (!again) quick.add(paste);
        for (TextView q : quick) qs.addView(q, lp(-2, -2, 0, 0, 6, 0));
        if (!quick.isEmpty()) {
            HorizontalScrollView hs = new HorizontalScrollView(this);
            hs.setHorizontalScrollBarEnabled(false);
            hs.addView(qs);
            askBox.addView(hs, lp(-1, -2, 0, 10, 0, 0));
        }
        addCard(askBox);
        askCount++;
        // "Press Enter to start" → start right away, no typing needed
        boolean pressOnly = p.matches("(?is)^(press enter|اضغط enter|اضغط إنتر|enter).*") && !low.matches("(?s).*(again|exit|quit|back|خروج|رجوع|مرة ثانية|another).*");
        if (pressOnly && askCount == 1) { final LinearLayout me = askBox; ui.postDelayed(() -> { if (askBox == me) answer("", "▶ " + t("Started", "بدأ")); }, 350); return; }
        if (wantsFile && askCount == 1 && !p.matches("(?s).*\\[.*") && feedHasNoList()) { ui.postDelayed(() -> { if (askBox != null) pickDoc(false, low); }, 400); }
        if (!again) f.requestFocus();
    }

    private int askCount;

    private boolean feedHasNoList() {
        for (int i = 0; i < feedList.getChildCount(); i++) {
            View c = feedList.getChildAt(i);
            if (c instanceof LinearLayout && ((LinearLayout) c).getChildCount() > 2) return false;
        }
        return true;
    }

    private static final int REQ_FILE = 8801, REQ_DIR = 8802;

    /** Android's own file / folder picker → a real path for the tool (copied in if needed). */
    private void pickDoc(boolean dir, String hint) {
        try {
            Intent i;
            if (dir) i = new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);
            else {
                i = new Intent(Intent.ACTION_OPEN_DOCUMENT);
                i.addCategory(Intent.CATEGORY_OPENABLE);
                String mime = "*/*";
                if (hint.matches("(?s).*(video|فيديو).*") && hint.matches("(?s).*(audio|صوت).*")) { mime = "*/*"; i.putExtra(Intent.EXTRA_MIME_TYPES, new String[]{"video/*", "audio/*"}); }
                else if (hint.matches("(?s).*(video|فيديو).*")) mime = "video/*";
                else if (hint.matches("(?s).*(audio|mp3|صوت).*")) mime = "audio/*";
                else if (hint.matches("(?s).*(image|photo|picture|صورة|الصور).*")) mime = "image/*";
                else if (hint.contains("pdf")) mime = "application/pdf";
                i.setType(mime);
            }
            startActivityForResult(i, dir ? REQ_DIR : REQ_FILE);
        } catch (Exception e) { toast(String.valueOf(e.getMessage())); }
    }

    @Override
    protected void onActivityResult(int req, int res, Intent data) {
        super.onActivityResult(req, res, data);
        if (req == REQ_SAVE) {
            if (res != RESULT_OK || data == null || data.getData() == null || saveSrc == null) return;
            final File src = saveSrc; final android.net.Uri dst = data.getData();
            new Thread(() -> {
                String err = null;
                try (InputStream in = new java.io.FileInputStream(src); java.io.OutputStream o = getContentResolver().openOutputStream(dst)) {
                    byte[] b = new byte[65536]; int n; while ((n = in.read(b)) > 0) o.write(b, 0, n);
                } catch (Exception e) { err = e.getMessage(); }
                final String fe = err;
                ui.post(() -> toast(fe == null ? "💾 " + t("Saved", "تم الحفظ") : "✖ " + fe));
            }).start();
            return;
        }
        if ((req != REQ_FILE && req != REQ_DIR) || res != RESULT_OK || data == null || data.getData() == null) { pendingField = null; return; }
        android.net.Uri u = data.getData();
        if (pendingField != null) { fieldPicked(pendingField, u, req == REQ_DIR); pendingField = null; return; }
        if (req == REQ_DIR) {
            String path = treePath(u);
            if (path == null) { toast(t("Pick a folder on the phone storage", "اختر مجلد من ذاكرة الجوال")); return; }
            if (askBox != null) answer(path, "📁 " + path); else send(path);
            return;
        }
        String direct = docPath(u);
        if (direct != null && new File(direct).canRead()) { if (askBox != null) answer(direct, "📄 " + new File(direct).getName()); return; }
        status("info", t("Copying the file into the tools folder…", "جاري نسخ الملف لمجلد الأدوات…"));
        new Thread(() -> {
            String name = "file";
            try (android.database.Cursor c = getContentResolver().query(u, new String[]{android.provider.OpenableColumns.DISPLAY_NAME}, null, null, null)) {
                if (c != null && c.moveToFirst()) name = c.getString(0);
            } catch (Exception ignored) {}
            File dest = new File(HOME + "/.m7l/picked/" + name.replaceAll("[/\\\\]", "_"));
            String err = null;
            try {
                dest.getParentFile().mkdirs();
                try (InputStream in = getContentResolver().openInputStream(u); FileOutputStream o = new FileOutputStream(dest)) {
                    byte[] b = new byte[65536]; int n;
                    while ((n = in.read(b)) > 0) o.write(b, 0, n);
                }
            } catch (Exception e) { err = e.getMessage(); }
            final String fe = err, fn = name;
            ui.post(() -> {
                if (fe != null) { status("err", fe); return; }
                if (askBox != null) answer(dest.getAbsolutePath(), "📄 " + fn);
            });
        }).start();
    }

    private void fieldPicked(FieldState fs, android.net.Uri u, boolean dir) {
        if (dir) {
            String path = treePath(u);
            if (path == null) { toast(t("Pick a folder on the phone storage", "اختر مجلد من ذاكرة الجوال")); return; }
            fs.value = path; fs.shown = path;
            fs.status.setText("✔ " + path); fs.status.setTextColor(GREEN);
            return;
        }
        String name = "file";
        long size = -1;
        try (android.database.Cursor c = getContentResolver().query(u, new String[]{android.provider.OpenableColumns.DISPLAY_NAME, android.provider.OpenableColumns.SIZE}, null, null, null)) {
            if (c != null && c.moveToFirst()) { name = c.getString(0); if (!c.isNull(1)) size = c.getLong(1); }
        } catch (Exception ignored) {}
        final String fn = name;
        final String sz = size > 0 ? "  •  " + (size > 1048576 ? String.format(java.util.Locale.US, "%.1f MB", size / 1048576.0) : (size / 1024) + " KB") : "";
        String direct = docPath(u);
        if (direct != null && new File(direct).canRead()) {
            fs.value = direct; fs.shown = fn;
            fs.status.setText("✔ " + fn + sz); fs.status.setTextColor(GREEN);
            return;
        }
        fs.status.setText("⏳ " + t("Preparing ", "جاري التجهيز ") + fn + "…"); fs.status.setTextColor(AMBER);
        new Thread(() -> {
            File dest = new File(HOME + "/.m7l/picked/" + fn.replaceAll("[/\\\\]", "_"));
            String err = null;
            try {
                dest.getParentFile().mkdirs();
                try (InputStream in = getContentResolver().openInputStream(u); FileOutputStream o = new FileOutputStream(dest)) {
                    byte[] b = new byte[65536]; int n;
                    while ((n = in.read(b)) > 0) o.write(b, 0, n);
                }
            } catch (Exception e) { err = e.getMessage(); }
            final String fe = err;
            ui.post(() -> {
                if (fe != null) { fs.status.setText("✖ " + fe); fs.status.setTextColor(RED); return; }
                fs.value = dest.getAbsolutePath(); fs.shown = fn;
                fs.status.setText("✔ " + fn + sz); fs.status.setTextColor(GREEN);
            });
        }).start();
    }

    private static String docPath(android.net.Uri u) {
        try {
            if ("file".equals(u.getScheme())) return u.getPath();
            String id = android.provider.DocumentsContract.getDocumentId(u);
            if (id.startsWith("raw:")) return id.substring(4);
            if (id.startsWith("primary:")) return "/storage/emulated/0/" + id.substring(8);
            int c = id.indexOf(':');
            if (c > 0 && "com.android.externalstorage.documents".equals(u.getAuthority())) return "/storage/" + id.substring(0, c) + "/" + id.substring(c + 1);
        } catch (Exception ignored) {}
        return null;
    }

    private static String treePath(android.net.Uri u) {
        try {
            String id = android.provider.DocumentsContract.getTreeDocumentId(u);
            if (id.startsWith("primary:")) return ("/storage/emulated/0/" + id.substring(8)).replaceAll("/$", "");
            int c = id.indexOf(':');
            if (c > 0) return "/storage/" + id.substring(0, c) + "/" + id.substring(c + 1);
        } catch (Exception ignored) {}
        return null;
    }

    private void answer(String value, String shown) {
        if (askBox == null) return;
        lockAsk(shown);
        send(value);
    }

    /** The question was answered: freeze its card and show the answer as a chat bubble. */
    private void lockAsk(String shown) {
        if (askBox == null) return;
        LinearLayout b = askBox;
        askBox = null;
        askField = null;
        for (int i = b.getChildCount() - 1; i >= 1; i--) b.removeViewAt(i);
        if (b.getChildCount() == 0) b.addView(label("➜", 14, SUB, true));
        b.setBackground(round(CARD, dp(12), STROKE));
        if (shown != null) {
            TextView a = label(shown, 14, Color.WHITE, true);
            a.setPadding(dp(14), dp(8), dp(14), dp(8));
            GradientDrawable g = new GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT, new int[]{Color.parseColor("#3A1E5C"), Color.parseColor("#5B1F35")});
            g.setCornerRadius(dp(16));
            a.setBackground(g);
            LinearLayout.LayoutParams p = lp(-2, -2, 0, 8, 0, 0);
            p.gravity = Gravity.END;
            b.addView(a, p);
        }
        try {
            android.view.inputmethod.InputMethodManager im = (android.view.inputmethod.InputMethodManager) getSystemService(INPUT_METHOD_SERVICE);
            if (im != null && getCurrentFocus() != null) im.hideSoftInputFromWindow(getCurrentFocus().getWindowToken(), 0);
        } catch (Exception ignored) {}
    }

    private boolean escDone() {
        String e = esc.toString();
        if (e.length() < 2) return false;
        char k = e.charAt(1);
        if (k == '[') {
            char last = e.charAt(e.length() - 1);
            return e.length() > 2 && last >= '@' && last <= '~';
        }
        if (k == ']') return e.endsWith("\u0007") || e.endsWith("\u001b\\");
        if (k == '(' || k == ')') return e.length() >= 3;
        return true;
    }

    private void handleEsc(String e) {
        if (e.length() < 3 || e.charAt(1) != '[') return;
        char cmd = e.charAt(e.length() - 1);
        String params = e.substring(2, e.length() - 1);
        if (cmd == 'J' && (params.equals("2") || params.equals("3"))) {
            closeText();
            clearFeed();
            if (!formMode) addCard(hero(runIcon, runTitle, runE != null ? tr(runE, "en") : ""));
            return;
        }
        if (cmd != 'm') return;
        if (params.isEmpty()) params = "0";
        String[] ps = params.split(";");
        for (int i = 0; i < ps.length; i++) {
            int n;
            try { n = Integer.parseInt(ps[i]); } catch (Exception x) { continue; }
            if (n == 0) { fg = TEXT; bold = false; }
            else if (n == 1) bold = true;
            else if (n == 22) bold = false;
            else if (n == 39) fg = TEXT;
            else if (n >= 30 && n <= 37) fg = ansi(n - 30, false);
            else if (n >= 90 && n <= 97) fg = ansi(n - 90, true);
            else if (n == 38 && i + 2 < ps.length && ps[i + 1].equals("5")) {
                try { fg = xterm(Integer.parseInt(ps[i + 2])); } catch (Exception ignored) {}
                i += 2;
            } else if (n == 38 && i + 4 < ps.length && ps[i + 1].equals("2")) {
                try { fg = Color.rgb(Integer.parseInt(ps[i + 2]), Integer.parseInt(ps[i + 3]), Integer.parseInt(ps[i + 4])); } catch (Exception ignored) {}
                i += 4;
            }
        }
    }

    private static int ansi(int i, boolean bright) {
        int[] n = {Color.parseColor("#6B7280"), Color.parseColor("#FF5A64"), Color.parseColor("#3BE37A"), Color.parseColor("#FFC940"),
            Color.parseColor("#5AA2FF"), Color.parseColor("#C084FC"), Color.parseColor("#22E3D2"), Color.parseColor("#E5E7EB")};
        return n[Math.max(0, Math.min(7, i))];
    }

    private static int xterm(int c) {
        if (c < 16) return ansi(c % 8, c >= 8);
        if (c >= 232) { int g = 8 + (c - 232) * 10; return Color.rgb(g, g, g); }
        c -= 16;
        int[] lv = {0, 95, 135, 175, 215, 255};
        return Color.rgb(lv[(c / 36) % 6], lv[(c / 6) % 6], lv[c % 6]);
    }

    // ------------------------------------------------------------------ 📁 folder for the running tool

    private void pickFolder(File dir) {
        if (proc == null) { toast(t("The tool is not running", "الأداة مو شغالة")); return; }
        File[] kids = dir.listFiles();
        List<File> dirs = new ArrayList<>();
        if (kids != null) for (File k : kids) if (k.isDirectory() && !k.getName().startsWith(".")) dirs.add(k);
        java.util.Collections.sort(dirs, (a, b) -> a.getName().compareToIgnoreCase(b.getName()));
        List<String> names = new ArrayList<>();
        names.add("✔  " + t("Use this folder", "استخدم هذا المجلد"));
        if (dir.getParentFile() != null && !dir.getAbsolutePath().equals("/sdcard") && !dir.getAbsolutePath().equals("/storage/emulated/0")) names.add("⬆  ..");
        for (File k : dirs) names.add("📁  " + k.getName());
        final boolean hasUp = names.size() > 1 && names.get(1).startsWith("⬆");
        new M7LFx.Dlg(this)
            .setTitle(dir.getAbsolutePath())
            .setItems(names.toArray(new String[0]), (d, w) -> {
                if (w == 0) {
                    try {
                        File f = new File(HOME + "/.m7l/picked_folder");
                        f.getParentFile().mkdirs();
                        try (FileOutputStream o = new FileOutputStream(f)) { o.write(dir.getAbsolutePath().getBytes("UTF-8")); }
                        if (askBox != null) answer("@@M7L_FOLDER", "📁 " + dir.getAbsolutePath()); else send("@@M7L_FOLDER");
                    } catch (Exception x) { toast(x.getMessage()); }
                } else if (hasUp && w == 1) pickFolder(dir.getParentFile());
                else pickFolder(dirs.get(w - (hasUp ? 2 : 1)));
            })
            .show();
    }

    // ------------------------------------------------------------------ tools that need a real terminal (games)

    private void runInTerminal(JSONObject e, String sub, String title) {
        final File dir;
        try { dir = prepareTool(e); } catch (Exception x) { toast(x.getMessage()); return; }
        String cmd = "export M7L_TOOL=1" + (sub.isEmpty() ? "" : " M7L_SUB=" + sub.replaceAll("[^A-Za-z0-9_]", "")) + "; cd " + q(dir.getAbsolutePath()) +
            "; clear; python main.py; echo; read -p '[M7L] Enter…' _";
        Intent i = new Intent(TERMUX_SERVICE.ACTION_SERVICE_EXECUTE, UriUtils.getFileUri(TermuxConstants.TERMUX_BIN_PREFIX_DIR_PATH + "/bash"));
        i.setClass(this, TermuxService.class);
        i.putExtra(TERMUX_SERVICE.EXTRA_ARGUMENTS, new String[]{"-c", cmd});
        i.putExtra(TERMUX_SERVICE.EXTRA_WORKDIR, dir.getAbsolutePath());
        i.putExtra(TERMUX_SERVICE.EXTRA_SESSION_ACTION, String.valueOf(TERMUX_SERVICE.VALUE_EXTRA_SESSION_ACTION_SWITCH_TO_NEW_SESSION_AND_DONT_OPEN_ACTIVITY));
        i.putExtra(TERMUX_SERVICE.EXTRA_COMMAND_LABEL, title);
        i.putExtra(TERMUX_SERVICE.EXTRA_SHELL_NAME, title);
        startService(i);
        ui.postDelayed(() -> startActivity(new Intent(this, TermuxActivity.class)), 250);
    }

    private static String q(String s) { return "'" + s.replace("'", "'\\''") + "'"; }

    private void copyAsset(String path, File dest) throws Exception {
        String[] kids = getAssets().list(path);
        if (kids == null || kids.length == 0) {
            File parent = dest.getParentFile();
            if (parent != null && !parent.exists()) parent.mkdirs();
            try (InputStream in = getAssets().open(path); FileOutputStream o = new FileOutputStream(dest)) {
                byte[] b = new byte[16384];
                int n;
                while ((n = in.read(b)) > 0) o.write(b, 0, n);
            }
            return;
        }
        if (!dest.exists()) dest.mkdirs();
        for (String k : kids) copyAsset(path + "/" + k, new File(dest, k));
    }

    private static byte[] readAll(InputStream in) throws Exception {
        try (InputStream i = in) {
            ByteArrayOutputStream o = new ByteArrayOutputStream();
            byte[] b = new byte[16384];
            int n;
            while ((n = i.read(b)) > 0) { o.write(b, 0, n); if (o.size() > 4_000_000) break; }
            return o.toByteArray();
        }
    }

    // ------------------------------------------------------------------ UI helpers

    private static final String BRAND = "M7L TEAM";

    /** "M7L TEAM" with a moving rainbow gradient – shown on top of every list. */
    private TextView teamLabel(float size) {
        TextView v = label(BRAND, size, Color.WHITE, true);
        v.setLetterSpacing(0.12f);
        v.setShadowLayer(dp(6), 0, 0, Color.argb(160, 180, 108, 255));
        final android.graphics.Matrix m = new android.graphics.Matrix();
        v.post(() -> {
            float w = Math.max(1, v.getPaint().measureText(BRAND));
            LinearGradient g = new LinearGradient(0, 0, w, 0, new int[]{RED, AMBER, GREEN, CYAN, PURPLE, RED}, null, Shader.TileMode.MIRROR);
            v.getPaint().setShader(g);
            android.animation.ValueAnimator a = android.animation.ValueAnimator.ofFloat(0, 2 * w);
            a.setDuration(3200);
            a.setRepeatCount(android.animation.ValueAnimator.INFINITE);
            a.setInterpolator(new android.view.animation.LinearInterpolator());
            a.addUpdateListener(x -> { m.setTranslate((float) x.getAnimatedValue(), 0); g.setLocalMatrix(m); v.invalidate(); });
            a.start();
        });
        return v;
    }
    private TextView brand;

    private void glitchLoop() {
        final java.util.Random rnd = new java.util.Random();
        final String g = "!<>-_/[]{}=+*^?#░▒▓";
        ui.postDelayed(new Runnable() {
            public void run() {
                if (isFinishing() || brand == null) return;
                if (rnd.nextInt(10) < 4) {
                    brand.setTranslationX(rnd.nextInt(dp(4)) - dp(2));
                    brand.setAlpha(0.55f);
                    if (topTitle != null) topTitle.setTranslationX(rnd.nextInt(dp(4)) - dp(2));
                    ui.postDelayed(() -> { brand.setTranslationX(0); brand.setAlpha(1f); if (topTitle != null) topTitle.setTranslationX(0); }, 90);
                }
                ui.postDelayed(this, 900 + rnd.nextInt(1600));
            }
        }, 1200);
    }

    private void glow(TextView v, int c) { v.setShadowLayer(dp(7), 0, 0, c); }

    class MatrixView extends View {
        final android.graphics.Paint p = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        final java.util.Random r = new java.util.Random();
        float[] y; int cols; final String chars = "0123456789ABCDEF<>/#$%&*ｱｲｳｴｵｶｷｸｹｺ";
        MatrixView(Context c) {
            super(c);
            p.setTypeface(Typeface.MONOSPACE); p.setTextSize(dp(13));
            android.animation.ValueAnimator a = android.animation.ValueAnimator.ofFloat(0, 1); a.setDuration(1000); a.setRepeatCount(android.animation.ValueAnimator.INFINITE);
            a.addUpdateListener(x -> invalidate()); a.start();
        }
        @Override protected void onDraw(android.graphics.Canvas c) {
            if (y == null || cols != getWidth() / dp(18)) { cols = Math.max(1, getWidth() / dp(18)); y = new float[cols]; for (int i = 0; i < cols; i++) y[i] = r.nextInt(Math.max(1, getHeight())); }
            for (int i = 0; i < cols; i++) {
                for (int k = 0; k < 7; k++) {
                    p.setColor(Color.argb(k == 0 ? 60 : Math.max(0, 34 - k * 5), 0, 255, 156));
                    c.drawText("" + chars.charAt(r.nextInt(chars.length())), i * dp(18), y[i] - k * dp(15), p);
                }
                y[i] += dp(3f);
                if (y[i] > getHeight() + dp(120) && r.nextInt(20) == 0) y[i] = 0;
            }
        }
    }

    class ScanlineView extends View {
        final android.graphics.Paint p = new android.graphics.Paint();
        float band = 0;
        ScanlineView(Context c) {
            super(c);
            setClickable(false); setFocusable(false);
            android.animation.ValueAnimator a = android.animation.ValueAnimator.ofFloat(0, 1); a.setDuration(4200); a.setRepeatCount(android.animation.ValueAnimator.INFINITE);
            a.setInterpolator(new android.view.animation.LinearInterpolator());
            a.addUpdateListener(x -> { band = (float) x.getAnimatedValue(); invalidate(); }); a.start();
        }
        @Override protected void onDraw(android.graphics.Canvas c) {
            p.setShader(null);
            p.setColor(Color.argb(20, 0, 0, 0));
            for (int yy = 0; yy < getHeight(); yy += dp(3)) c.drawRect(0, yy, getWidth(), yy + dp(1), p);
            float by = band * getHeight();
            p.setShader(new LinearGradient(0, by - dp(60), 0, by + dp(60), new int[]{Color.TRANSPARENT, Color.argb(16, 0, 255, 156), Color.TRANSPARENT}, null, Shader.TileMode.CLAMP));
            c.drawRect(0, by - dp(60), getWidth(), by + dp(60), p);
        }
        @Override public boolean onTouchEvent(MotionEvent e) { return false; }
    }

    private View topBar() {
        LinearLayout bar = new LinearLayout(this);
        bar.setOrientation(LinearLayout.HORIZONTAL);
        bar.setGravity(Gravity.CENTER_VERTICAL);
        bar.setPadding(dp(8), dp(10), dp(14), dp(8));
        TextView backBtn = label("◀", 20, GREEN, true);
        backBtn.setGravity(Gravity.CENTER);
        backBtn.setBackground(round(CARD, dp(12), GREEN));
        glow(backBtn, GREEN);
        backBtn.setOnClickListener(v -> onBackPressed());
        bar.addView(backBtn, new LinearLayout.LayoutParams(dp(44), dp(44)));
        LinearLayout tt = new LinearLayout(this);
        tt.setOrientation(LinearLayout.VERTICAL);
        tt.setPadding(dp(12), 0, 0, 0);
        topTitle = label("", 17, GREEN, true);
        glow(topTitle, GREEN);
        topTitle.setSingleLine(true);
        topTitle.setEllipsize(android.text.TextUtils.TruncateAt.END);
        topSub = label("", 12, SUB, false);
        topSub.setSingleLine(true);
        tt.addView(topTitle);
        tt.addView(topSub);
        bar.addView(tt, new LinearLayout.LayoutParams(0, -2, 1f));
        brand = teamLabel(15);
        bar.addView(brand);
        return bar;
    }

    private String runIcon = "bolt";

    private View hero(String iconKey, String title, String sub) {
        LinearLayout h = new LinearLayout(this);
        h.setOrientation(LinearLayout.VERTICAL);
        h.setGravity(Gravity.CENTER);
        TextView team = teamLabel(11);
        team.setGravity(Gravity.CENTER);
        h.addView(team);
        View ic = icon(iconKey, GREEN, 62);
        ((LinearLayout.LayoutParams) ic.getLayoutParams()).bottomMargin = dp(6);
        ((LinearLayout.LayoutParams) ic.getLayoutParams()).gravity = Gravity.CENTER_HORIZONTAL;
        h.addView(ic);
        h.setPadding(dp(16), dp(18), dp(16), dp(18));
        GradientDrawable g = new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, new int[]{Color.parseColor("#0C2019"), CARD});
        g.setCornerRadius(dp(14));
        g.setStroke(dp(1.4f), GREEN);
        h.setBackground(g);

        TextView t1 = label(title, 20, GREEN, true);
        t1.setGravity(Gravity.CENTER);
        t1.setPadding(0, dp(4), 0, 0);
        glow(t1, GREEN);
        h.addView(t1);
        if (sub != null && !sub.isEmpty()) {
            TextView t2 = label(sub, 12.5f, SUB, true);
            t2.setGravity(Gravity.CENTER);
            t2.setPadding(0, dp(6), 0, 0);
            h.addView(t2);
        }
        h.setLayoutParams(lp(-1, -2, 0, 4, 0, 8));
        return h;
    }

    private View tile(String icon, String title, String sub, int accent, View.OnClickListener click) {
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.VERTICAL);
        c.setGravity(Gravity.CENTER_HORIZONTAL);
        c.setPadding(dp(10), dp(16), dp(10), dp(14));
        c.setBackground(round(CARD, dp(12), STROKE));
        c.addView(icon(icon, accent, 60));
        TextView tt = label(title, 14.5f, TEXT, true);
        tt.setGravity(Gravity.CENTER);
        tt.setMaxLines(2);
        tt.setPadding(0, dp(10), 0, 0);
        c.addView(tt);
        TextView s = label(sub, 11, accent, true);
        s.setGravity(Gravity.CENTER);
        s.setMaxLines(2);
        s.setPadding(0, dp(4), 0, 0);
        c.addView(s);
        pressable(c, click);
        return c;
    }

    private void grid2(LinearLayout list, List<View> tiles) {
        for (int i = 0; i < tiles.size(); i += 2) {
            LinearLayout row = new LinearLayout(this);
            row.setOrientation(LinearLayout.HORIZONTAL);
            for (int k = 0; k < 2; k++) {
                LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, -1, 1f);
                p.setMargins(k == 0 ? 0 : dp(6), dp(6), k == 0 ? dp(6) : 0, dp(6));
                if (i + k < tiles.size()) row.addView(tiles.get(i + k), p);
                else row.addView(new View(this), p);
            }
            list.addView(row, new LinearLayout.LayoutParams(-1, -2));
        }
    }

    private View row(String badgeText, String title, String sub, String tag, int accent, View.OnClickListener click) {
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.HORIZONTAL);
        c.setGravity(Gravity.CENTER_VERTICAL);
        c.setPadding(dp(12), dp(12), dp(12), dp(12));
        c.setBackground(round(CARD, dp(12), STROKE));
        c.addView(icon(badgeText, accent, 46));
        LinearLayout tx = new LinearLayout(this);
        tx.setOrientation(LinearLayout.VERTICAL);
        tx.setPadding(dp(12), 0, dp(8), 0);
        TextView tt = label(title, 15, TEXT, true);
        tt.setMaxLines(2);
        tx.addView(tt);
        if (sub != null && !sub.isEmpty()) tx.addView(label(sub, 11.5f, SUB, false));
        c.addView(tx, new LinearLayout.LayoutParams(0, -2, 1f));
        TextView tg = label(tag, 11, accent, true);
        tg.setPadding(dp(8), dp(4), dp(8), dp(4));
        tg.setBackground(round(CARD2, dp(10), accent));
        c.addView(tg);
        c.setLayoutParams(lp(-1, -2, 0, 5, 0, 5));
        pressable(c, click);
        return c;
    }

    private TextView groupLabel(String text, int color) {
        TextView h = label(text, 14, color, true);
        h.setPadding(dp(6), dp(14), dp(6), dp(2));
        return h;
    }

    private LinearLayout card() {
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.VERTICAL);
        c.setPadding(dp(14), dp(14), dp(14), dp(14));
        c.setBackground(round(CARD, dp(12), STROKE));
        c.setLayoutParams(lp(-1, -2, 0, 6, 0, 6));
        return c;
    }

    private TextView fieldLabel(String s) {
        TextView l = label(s, 13, CYAN, true);
        l.setPadding(dp(4), 0, dp(4), 0);
        return l;
    }

    private View resultRow(String label, String value, String unit, int color) {
        LinearLayout r = new LinearLayout(this);
        r.setOrientation(LinearLayout.VERTICAL);
        r.setPadding(dp(4), dp(8), dp(4), dp(8));
        LinearLayout h = new LinearLayout(this);
        h.setOrientation(LinearLayout.HORIZONTAL);
        h.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout tx = new LinearLayout(this);
        tx.setOrientation(LinearLayout.VERTICAL);
        tx.addView(label(label, 12, SUB, true));
        boolean isUrl = URL_RE.matcher(value.trim()).matches();
        TextView v = label(value + (unit == null || unit.isEmpty() ? "" : "  " + unit), 17, isUrl ? CYAN : color, true);
        v.setTextIsSelectable(true);
        tx.addView(v);
        h.addView(tx, new LinearLayout.LayoutParams(0, -2, 1f));
        if (worthCopy(value)) {
            TextView c = label("⧉", 18, CYAN, true);
            c.setPadding(dp(10), dp(4), dp(4), dp(4));
            c.setOnClickListener(x -> copy(value));
            h.addView(c);
        }
        if (isUrl) {
            TextView o = label("↗", 18, GREEN, true);
            o.setPadding(dp(8), dp(6), dp(4), dp(6));
            o.setOnClickListener(x -> openUrl(value.trim()));
            h.addView(o);
        }
        r.addView(h);
        View line = new View(this);
        line.setBackgroundColor(STROKE);
        r.addView(line, lp(-1, 1, 0, 8, 0, 0));
        return r;
    }

    private EditText input(String hint, int type) {
        EditText e = new EditText(this);
        e.setHint(hint);
        e.setHintTextColor(SUB);
        e.setTextColor(TEXT);
        e.setSingleLine(true);
        e.setInputType(type);
        e.setPadding(dp(16), dp(12), dp(16), dp(12));
        e.setBackground(round(CARD2, dp(12), STROKE));
        return e;
    }

    private EditText searchBox(String hint) {
        EditText s = input(hint, InputType.TYPE_CLASS_TEXT);
        s.setBackground(round(CARD, dp(30), STROKE));
        s.setPadding(dp(20), dp(14), dp(20), dp(14));
        return s;
    }

    private TextView button(String text, int color) {
        TextView b = label(text, 15, color, true);
        b.setGravity(Gravity.CENTER);
        b.setPadding(dp(16), dp(14), dp(16), dp(14));
        GradientDrawable d = new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, new int[]{Color.argb(60, Color.red(color), Color.green(color), Color.blue(color)), CARD2});
        d.setCornerRadius(dp(12));
        d.setStroke(dp(1.6f), color);
        b.setBackground(d);
        glow(b, color);
        return b;
    }

    private TextView chip(String text, int color) {
        TextView c = label(text, 13, color, true);
        c.setGravity(Gravity.CENTER);
        c.setPadding(dp(14), dp(9), dp(14), dp(9));
        c.setBackground(round(CARD, dp(12), color));
        return c;
    }

    private LinearLayout vlist() {
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setPadding(dp(14), dp(6), dp(14), dp(40));
        return l;
    }

    private ScrollView scroll(View v) {
        ScrollView s = new ScrollView(this);
        s.setFillViewport(true);
        s.addView(v);
        return s;
    }

    private LinearLayout.LayoutParams lp(int w, int h, int l, int t, int r, int b) {
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(w, h);
        p.setMargins(dp(l), dp(t), dp(r), dp(b));
        return p;
    }

    private TextView label(String s, float size, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setText(s);
        t.setTextSize(size);
        t.setTextColor(color);
        t.setTypeface(Typeface.MONOSPACE, bold ? Typeface.BOLD : Typeface.NORMAL);
        return t;
    }

    private GradientDrawable round(int color, int radius, int stroke) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(radius);
        d.setStroke(dp(1.2f), stroke);
        return d;
    }

    private void pressable(View v, View.OnClickListener click) {
        v.setClickable(true);
        v.setOnTouchListener((view, e) -> {
            switch (e.getAction()) {
                case MotionEvent.ACTION_DOWN: view.animate().scaleX(0.96f).scaleY(0.96f).setDuration(90).start(); break;
                case MotionEvent.ACTION_UP: case MotionEvent.ACTION_CANCEL: view.animate().scaleX(1f).scaleY(1f).setDuration(120).start(); break;
            }
            return false;
        });
        v.setOnClickListener(click);
    }

    private void shake(View v) {
        v.animate().translationX(dp(8)).setDuration(50).withEndAction(() ->
            v.animate().translationX(-dp(8)).setDuration(50).withEndAction(() ->
                v.animate().translationX(0).setDuration(50).start()).start()).start();
    }

    private int dp(float v) { return (int) (v * getResources().getDisplayMetrics().density + 0.5f); }

    private void toast(String s) { Toast.makeText(this, s, Toast.LENGTH_SHORT).show(); }

    private static final class SimpleWatcher implements TextWatcher {
        interface Cb { void on(String q); }
        private final Cb cb;
        SimpleWatcher(Cb cb) { this.cb = cb; }
        public void beforeTextChanged(CharSequence s, int a, int b, int c) {}
        public void onTextChanged(CharSequence s, int a, int b, int c) {}
        public void afterTextChanged(Editable s) { cb.on(s.toString().trim().toLowerCase()); }
    }
}
