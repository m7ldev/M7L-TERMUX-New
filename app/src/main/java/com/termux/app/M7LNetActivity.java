package com.termux.app;

import android.Manifest;
import android.animation.ValueAnimator;
import android.app.AlertDialog;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.LinearGradient;
import android.graphics.Matrix;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Shader;
import android.graphics.SweepGradient;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.media.AudioManager;
import android.media.ToneGenerator;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import android.text.InputType;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.view.animation.LinearInterpolator;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.HorizontalScrollView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;

import org.json.JSONObject;

import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Date;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.LinkedList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Random;
import java.util.Set;

/** M7L NET DEFENSE – native home network management (root) with a "movie security console" look. */
public class M7LNetActivity extends AppCompatActivity {

    static final int BG = Color.parseColor("#03070A"), PANEL = Color.parseColor("#0A1613"), GREEN = Color.parseColor("#00FF9C"),
        CYAN = Color.parseColor("#00E5FF"), RED = Color.parseColor("#FF2E4D"), AMBER = Color.parseColor("#FFB300"),
        DIM = Color.parseColor("#1D3A31"), TXT = Color.parseColor("#B8FFE2"), SUB = Color.parseColor("#5FA88A"), PURPLE = Color.parseColor("#B46CFF");

    boolean ar;
    final Handler ui = new Handler(Looper.getMainLooper());
    FrameLayout page;
    TextView title, statusLine;
    LinearLayout tabs;
    String current = "radar";
    final Map<String, TextView> tabViews = new HashMap<>();
    List<M7LNet.Device> lastScan = new ArrayList<>();
    final Set<String> onlineNow = new HashSet<>();
    ToneGenerator tone;
    boolean busy = false;

    String t(String en, String a) { return ar ? a : en; }
    int dp(float v) { return (int) (v * getResources().getDisplayMetrics().density + 0.5f); }

    // ------------------------------------------------------------------ lifecycle
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        ar = "ar".equals(getSharedPreferences("m7l_prefs", MODE_PRIVATE).getString("lang", "en"));
        if (getSupportActionBar() != null) getSupportActionBar().hide();
        getWindow().setStatusBarColor(BG);
        getWindow().setNavigationBarColor(BG);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        try { tone = new ToneGenerator(AudioManager.STREAM_MUSIC, 35); } catch (Exception ignored) {}

        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(BG);
        root.addView(new MatrixView(this), new FrameLayout.LayoutParams(-1, -1));

        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        col.setPadding(dp(12), dp(10), dp(12), 0);
        root.addView(col, new FrameLayout.LayoutParams(-1, -1));

        LinearLayout head = new LinearLayout(this);
        head.setGravity(Gravity.CENTER_VERTICAL);
        TextView back = txt("◀", 22, GREEN, true);
        back.setPadding(dp(4), 0, dp(14), 0);
        back.setOnClickListener(v -> finish());
        head.addView(back);
        title = txt("◢ M7L NET DEFENSE ◣", 20, GREEN, true);
        glow(title, GREEN);
        head.addView(title, new LinearLayout.LayoutParams(0, -2, 1));
        boolean ipOn = M7LFx.showIp(this);
        android.widget.FrameLayout eye = new android.widget.FrameLayout(this);
        eye.setPadding(dp(9), dp(7), dp(9), dp(7));
        android.graphics.drawable.GradientDrawable eg = new android.graphics.drawable.GradientDrawable();
        eg.setColor(Color.parseColor("#0C1C18")); eg.setCornerRadius(dp(12)); eg.setStroke(dp(1), ipOn ? GREEN : DIM);
        eye.setBackground(eg);
        eye.addView(new M7LIcon(this, "eye", ipOn ? GREEN : SUB), new android.widget.FrameLayout.LayoutParams(dp(22), dp(22)));
        eye.setOnClickListener(v -> { M7LFx.setShowIp(this, !ipOn); recreate(); });
        head.addView(eye);
        col.addView(head);
        statusLine = txt("", 11, SUB, false);
        statusLine.setPadding(dp(4), dp(2), 0, dp(6));
        col.addView(statusLine);

        LinearLayout groupBar = new LinearLayout(this);
        String[][] G = {{"rmgr", "🌐 ROUTER", "🌐 إدارة الراوتر"}, {"nmgr", "📡 NETWORK", "📡 إدارة الشبكات"}, {"prot", "🛡 PROTECTION", "🛡 حماية الشبكات"}};
        for (String[] g : G) {
            TextView tv = txt(ar ? g[2] : g[1], 12.5f, SUB, true);
            tv.setGravity(Gravity.CENTER);
            tv.setPadding(dp(4), dp(11), dp(4), dp(11));
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, -2, 1);
            lp.setMargins(dp(3), dp(4), dp(3), dp(4));
            tv.setOnClickListener(v -> show(GROUP_FIRST.get(g[0])));
            groupBar.addView(tv, lp);
            groupViews.put(g[0], tv);
        }
        col.addView(groupBar);
        HorizontalScrollView hs = new HorizontalScrollView(this);
        hs.setHorizontalScrollBarEnabled(false);
        tabs = new LinearLayout(this);
        hs.addView(tabs);
        col.addView(hs);
        page = new FrameLayout(this);
        col.addView(page, new LinearLayout.LayoutParams(-1, 0, 1));
        root.addView(new ScanlineView(this), new FrameLayout.LayoutParams(-1, -1));
        setContentView(root);
        glitchLoop();
        new Thread(() -> {
            boolean r = M7LNet.hasRoot();
            M7LNet.NetInfo n = M7LNet.myNet(this);
            ui.post(() -> {
                statusLine.setText((r ? "ROOT ✔" : "ROOT ✖") + "  │  " + (n == null ? t("NO NETWORK", "ما فيه شبكة") : n.iface + " " + n.ip + "  │  GW " + n.gw)
                    + "  │  " + t("SHIELD ", "الدرع ") + (M7LNetMonitorService.running ? "ON" : "OFF"));
                statusLine.setTextColor(r ? SUB : AMBER);
                if (!r) toast(t("Root not granted: limited mode (allow Termux in Magisk / KernelSU)", "ما فيه صلاحية روت: وضع محدود (اسمح لتيرمكس في Magisk / KernelSU)"));
            });
        }).start();
        show("radar");
    }

    @Override protected void onDestroy() { super.onDestroy(); try { if (tone != null) tone.release(); } catch (Exception ignored) {} }

    void beep(int t, int ms) {
        try { if (tone != null && M7LNet.cfg().optBoolean("sound", true)) tone.startTone(t, ms); } catch (Exception ignored) {}
    }

    // ------------------------------------------------------------------ view helpers
    TextView txt(String s, float sp, int color, boolean bold) {
        TextView v = new M7LFx.IpText(this);
        v.setText(s); v.setTextSize(sp); v.setTextColor(color);
        v.setTypeface(Typeface.MONOSPACE, bold ? Typeface.BOLD : Typeface.NORMAL);
        return v;
    }

    void glow(TextView v, int c) { v.setShadowLayer(dp(8), 0, 0, c); }

    GradientDrawable box(int fill, int stroke, int radius) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(fill); g.setCornerRadius(dp(radius)); g.setStroke(dp(1.3f), stroke);
        return g;
    }

    TextView button(String s, int color, View.OnClickListener l) {
        TextView b = txt(s, 15, color, true);
        b.setGravity(Gravity.CENTER);
        b.setPadding(dp(14), dp(13), dp(14), dp(13));
        b.setBackground(box(Color.argb(40, Color.red(color), Color.green(color), Color.blue(color)), color, 10));
        glow(b, color);
        b.setOnClickListener(v -> { beep(ToneGenerator.TONE_PROP_BEEP, 40); l.onClick(v); });
        return b;
    }

    LinearLayout.LayoutParams mlp(int top) { LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, -2); lp.setMargins(0, dp(top), 0, 0); return lp; }

    LinearLayout scrollPage() {
        page.removeAllViews();
        ScrollView sv = new ScrollView(this);
        sv.setVerticalScrollBarEnabled(false);
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setPadding(0, 0, 0, dp(40));
        sv.addView(l);
        page.addView(sv, new FrameLayout.LayoutParams(-1, -1));
        sv.setAlpha(0f); sv.setTranslationY(dp(20));
        sv.animate().alpha(1f).translationY(0).setDuration(260).start();
        return l;
    }

    TextView header(LinearLayout l, String s) {
        TextView h = txt("// " + s, 13, CYAN, true);
        h.setPadding(dp(2), dp(16), 0, dp(6));
        glow(h, CYAN);
        l.addView(h);
        return h;
    }

    LinearLayout card(int stroke) {
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.VERTICAL);
        c.setPadding(dp(14), dp(12), dp(14), dp(12));
        c.setBackground(box(PANEL, stroke, 12));
        return c;
    }

    void toast(String s) { Toast.makeText(this, s, Toast.LENGTH_LONG).show(); }

    void bg(Runnable r) { new Thread(r).start(); }

    // groups: router management • network management • network protection
    static final String[][] SUBS = {
        {"rmgr", "router", "🌐 ROUTER", "🌐 الراوتر"}, {"rmgr", "hotspot", "📲 HOTSPOT", "📲 الهوتسبوت"}, {"rmgr", "wifi", "📶 WI-FI", "📶 الواي فاي"},
        {"nmgr", "radar", "📡 RADAR", "📡 الرادار"}, {"nmgr", "devices", "🖥 DEVICES", "🖥 الأجهزة"}, {"nmgr", "speed", "⚡ SPEED", "⚡ السرعة"},
        {"prot", "shield", "🛡 PROTECTION", "🛡 حماية الشبكة"}, {"prot", "audit", "🔒 AUDIT", "🔒 الأمان"}, {"prot", "history", "🕒 LOG", "🕒 السجل"}};
    static final Map<String, String> GROUP_FIRST = new HashMap<>();
    static { GROUP_FIRST.put("rmgr", "router"); GROUP_FIRST.put("nmgr", "radar"); GROUP_FIRST.put("prot", "shield"); }
    final Map<String, TextView> groupViews = new HashMap<>();
    String curGroup = "";

    String groupOf(String p) { for (String[] x : SUBS) if (x[1].equals(p)) return x[0]; return "nmgr"; }

    void buildSubTabs(String g) {
        curGroup = g;
        tabs.removeAllViews();
        tabViews.clear();
        for (String[] x : SUBS) {
            if (!x[0].equals(g)) continue;
            TextView tv = txt(ar ? x[3] : x[2], 13, SUB, true);
            tv.setPadding(dp(14), dp(8), dp(14), dp(8));
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-2, -2);
            lp.setMargins(0, dp(4), dp(8), dp(8));
            tv.setOnClickListener(v -> show(x[1]));
            tabs.addView(tv, lp);
            tabViews.put(x[1], tv);
        }
        for (Map.Entry<String, TextView> e : groupViews.entrySet()) {
            boolean on = e.getKey().equals(g);
            e.getValue().setTextColor(on ? BG : TXT);
            e.getValue().setBackground(on ? box(CYAN, CYAN, 12) : box(PANEL, DIM, 12));
            if (on) glow(e.getValue(), CYAN); else e.getValue().setShadowLayer(0, 0, 0, 0);
        }
    }

    void show(String p) {
        if (busy) { toast(t("Please wait – a task is running", "انتظر – فيه عملية شغالة")); return; }
        if (!groupOf(p).equals(curGroup)) buildSubTabs(groupOf(p));
        current = p;
        for (Map.Entry<String, TextView> e : tabViews.entrySet()) {
            boolean on = e.getKey().equals(p);
            e.getValue().setTextColor(on ? BG : SUB);
            e.getValue().setBackground(on ? box(GREEN, GREEN, 18) : box(Color.TRANSPARENT, DIM, 18));
        }
        switch (p) {
            case "radar": pageRadar(); break;
            case "devices": pageDevices(); break;
            case "shield": pageShield(); break;
            case "history": pageHistory("events"); break;
            case "speed": pageSpeed(); break;
            case "wifi": pageWifi(); break;
            case "audit": pageAudit(); break;
            case "router": pageRouter(); break;
            case "hotspot": pageHotspot(); break;
        }
    }

    void glitchLoop() {
        final Random rnd = new Random();
        final String base = "◢ M7L NET DEFENSE ◣";
        final String g = "!<>-_\\/[]{}—=+*^?#░▒▓";
        ui.postDelayed(new Runnable() {
            int n = 0;
            public void run() {
                if (isFinishing()) return;
                if (rnd.nextInt(10) < 3) {
                    char[] c = base.toCharArray();
                    for (int i = 0; i < 3; i++) { int k = 2 + rnd.nextInt(c.length - 4); if (c[k] != ' ') c[k] = g.charAt(rnd.nextInt(g.length())); }
                    title.setText(new String(c));
                    title.setTranslationX(rnd.nextInt(dp(4)) - dp(2));
                    title.setTextColor(rnd.nextBoolean() ? CYAN : GREEN);
                    ui.postDelayed(() -> { title.setText(base); title.setTranslationX(0); title.setTextColor(GREEN); }, 90);
                }
                n++;
                ui.postDelayed(this, 700 + rnd.nextInt(1500));
            }
        }, 1200);
    }

    // ================================================================== RADAR
    RadarView radar;
    TextView logView, scanState;
    BarView scanBar;
    final LinkedList<String> logQ = new LinkedList<>();
    boolean logPumping = false;

    void log(String s) {
        synchronized (logQ) { logQ.add(s); }
        ui.post(this::pump);
    }

    void pump() {
        if (logPumping || logView == null) return;
        String s;
        synchronized (logQ) { s = logQ.poll(); }
        if (s == null) return;
        logPumping = true;
        final String line = s;
        final int[] i = {0};
        ui.post(new Runnable() {
            public void run() {
                if (logView == null) { logPumping = false; return; }
                CharSequence cur = logView.getText();
                String base = cur.toString().endsWith("█") ? cur.subSequence(0, cur.length() - 1).toString() : cur.toString();
                int step = Math.max(2, line.length() / 8);
                int to = Math.min(line.length(), i[0] + step);
                base = base + line.substring(i[0], to);
                i[0] = to;
                if (i[0] >= line.length()) base += "\n";
                String[] ls = base.split("\n", -1);
                if (ls.length > 60) base = base.substring(base.indexOf('\n') + 1);
                logView.setText(base + "█");
                ((ScrollView) logView.getParent()).fullScroll(View.FOCUS_DOWN);
                if (i[0] < line.length()) ui.postDelayed(this, 12);
                else { logPumping = false; ui.postDelayed(M7LNetActivity.this::pump, 25); }
            }
        });
    }

    void pageRadar() {
        LinearLayout l = scrollPage();
        radar = new RadarView(this);
        int w = getResources().getDisplayMetrics().widthPixels - dp(24);
        l.addView(radar, new LinearLayout.LayoutParams(-1, (int) (w * 0.92f)));
        for (M7LNet.Device d : lastScan) radar.add(d);
        scanState = txt(lastScan.isEmpty() ? t("STANDBY // ready to scan", "جاهز // ابدأ الفحص") : summary(), 13, GREEN, true);
        scanState.setGravity(Gravity.CENTER);
        glow(scanState, GREEN);
        l.addView(scanState, mlp(4));
        scanBar = new BarView(this);
        l.addView(scanBar, new LinearLayout.LayoutParams(-1, dp(6)));
        l.addView(button(t("⚡  INITIATE NETWORK SCAN", "⚡  ابدأ فحص الشبكة"), GREEN, v -> runScan()), mlp(12));
        ScrollView ls = new ScrollView(this);
        logView = txt("█", 10.5f, GREEN, false);
        logView.setPadding(dp(10), dp(8), dp(10), dp(8));
        ls.addView(logView);
        ls.setBackground(box(Color.argb(200, 0, 12, 8), DIM, 8));
        l.addView(ls, new LinearLayout.LayoutParams(-1, dp(190)) {{ setMargins(0, dp(12), 0, 0); }});
        if (!lastScan.isEmpty()) deviceList(l, lastScan);
        log("M7L NET DEFENSE  //  " + new SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.ROOT).format(new Date()));
        log(t("awaiting command ...", "بانتظار الأمر ..."));
    }

    String summary() {
        int unk = 0;
        for (M7LNet.Device d : lastScan) if (!d.trusted && !d.router && !d.me) unk++;
        return lastScan.size() + t(" DEVICES ONLINE  //  ", " جهاز متصل  //  ") + (unk > 0 ? unk + t(" UNTRUSTED ⚠", " غير موثوق ⚠") : t("ALL TRUSTED ✔", "كلهم موثوقين ✔"));
    }

    void runScan() {
        if (busy) return;
        busy = true;
        radar.clear(); radar.scanning = true;
        scanState.setTextColor(CYAN);
        onlineNow.clear();
        bg(() -> {
            List<M7LNet.Device> r = M7LNet.scan(this, new M7LNet.ScanListener() {
                public void log(String line) { M7LNetActivity.this.log(line); }
                public void progress(int pct, String st) { ui.post(() -> { scanState.setText(t("SCANNING ", "جاري الفحص ") + pct + "%  //  " + st); scanBar.set(pct / 100f); }); }
                public void found(M7LNet.Device d) { ui.post(() -> { radar.add(d); beep(d.isNew || !d.trusted ? ToneGenerator.TONE_PROP_ACK : ToneGenerator.TONE_PROP_BEEP, 60); }); }
            });
            ui.post(() -> {
                busy = false;
                lastScan = r;
                for (M7LNet.Device d : r) onlineNow.add(d.key());
                radar.scanning = false;
                int unk = 0;
                for (M7LNet.Device d : r) if (!d.trusted && !d.router && !d.me) unk++;
                scanState.setText(summary());
                scanState.setTextColor(unk > 0 ? RED : GREEN);
                glow(scanState, unk > 0 ? RED : GREEN);
                if (unk > 0) { alarmFlash(); beep(ToneGenerator.TONE_CDMA_ALERT_CALL_GUARD, 500); }
                else beep(ToneGenerator.TONE_PROP_ACK, 200);
                if (current.equals("radar")) {
                    LinearLayout l = (LinearLayout) ((ScrollView) page.getChildAt(0)).getChildAt(0);
                    while (l.getChildCount() > 5) l.removeViewAt(5);
                    deviceList(l, r);
                }
            });
        });
    }

    void alarmFlash() {
        View f = new View(this);
        f.setBackgroundColor(RED);
        ((FrameLayout) page.getRootView().findViewById(android.R.id.content)).addView(f, new FrameLayout.LayoutParams(-1, -1));
        ValueAnimator a = ValueAnimator.ofFloat(0f, .35f, 0f, .3f, 0f);
        a.setDuration(1100);
        a.addUpdateListener(x -> f.setAlpha((float) x.getAnimatedValue()));
        a.addListener(new android.animation.AnimatorListenerAdapter() {
            public void onAnimationEnd(android.animation.Animator an) { ((ViewGroup) f.getParent()).removeView(f); }
        });
        a.start();
    }

    void deviceList(LinearLayout l, List<M7LNet.Device> list) {
        header(l, t("DETECTED DEVICES", "الأجهزة المكتشفة"));
        int i = 0;
        for (M7LNet.Device d : list) {
            View c = deviceCard(d);
            l.addView(c, mlp(8));
            c.setAlpha(0f); c.setTranslationX(dp(40));
            c.animate().alpha(1f).translationX(0).setStartDelay(60L * i++).setDuration(260).start();
        }
    }

    int devColor(M7LNet.Device d) { return d.router ? CYAN : d.me ? CYAN : d.trusted ? GREEN : d.isNew ? RED : AMBER; }

    View deviceCard(M7LNet.Device d) {
        int col = devColor(d);
        LinearLayout c = new LinearLayout(this);
        c.setGravity(Gravity.CENTER_VERTICAL);
        c.setPadding(dp(12), dp(10), dp(12), dp(10));
        c.setBackground(box(PANEL, col, 12));
        String[] k = M7LNet.kind(d.vendor, d.host);
        TextView ic = txt(d.router ? "📡" : d.me ? "📱" : k[0], 26, col, false);
        ic.setPadding(0, 0, dp(12), 0);
        c.addView(ic);
        LinearLayout tx = new LinearLayout(this);
        tx.setOrientation(LinearLayout.VERTICAL);
        TextView n = txt(d.label(), 14, TXT, true);
        n.setSingleLine(true);
        tx.addView(n);
        tx.addView(txt(d.ip + "   " + (d.mac.isEmpty() ? "" : d.mac), 11, SUB, false));
        String v = (k[1].isEmpty() ? "" : k[1] + " • ") + d.vendor;
        if (!v.trim().isEmpty()) { TextView vv = txt(v, 10.5f, SUB, false); vv.setSingleLine(true); tx.addView(vv); }
        c.addView(tx, new LinearLayout.LayoutParams(0, -2, 1));
        String tag = d.router ? t("GATEWAY", "الراوتر") : d.me ? t("THIS PHONE", "جوالك") : d.trusted ? t("TRUSTED", "موثوق") : d.isNew ? t("NEW ⚠", "جديد ⚠") : t("UNKNOWN", "مجهول");
        TextView tg = txt(tag, 10, col, true);
        tg.setPadding(dp(8), dp(4), dp(8), dp(4));
        tg.setBackground(box(Color.TRANSPARENT, col, 8));
        c.addView(tg);
        if (d.isNew && !d.router && !d.me) {
            ValueAnimator a = ValueAnimator.ofFloat(1f, .35f);
            a.setDuration(600); a.setRepeatMode(ValueAnimator.REVERSE); a.setRepeatCount(ValueAnimator.INFINITE);
            a.addUpdateListener(x -> tg.setAlpha((float) x.getAnimatedValue()));
            a.start();
        }
        c.setOnClickListener(x -> deviceDialog(d));
        return c;
    }

    // ================================================================== DEVICE DIALOG
    void deviceDialog(M7LNet.Device d) {
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setPadding(dp(18), dp(16), dp(18), dp(10));
        l.setBackground(box(BG, GREEN, 14));
        TextView h = txt("▣ " + d.label(), 16, GREEN, true);
        glow(h, GREEN);
        l.addView(h);
        String info = "IP      " + d.ip + "\nMAC     " + (d.mac.isEmpty() ? "-" : d.mac) + "\n" + t("MAKER   ", "الشركة  ") + (d.vendor.isEmpty() ? "-" : d.vendor)
            + "\n" + t("HOST    ", "الاسم   ") + (d.host.isEmpty() ? "-" : d.host)
            + (d.first > 0 ? "\n" + t("FIRST   ", "أول ظهور ") + new SimpleDateFormat("yyyy-MM-dd HH:mm", Locale.ROOT).format(new Date(d.first * 1000)) : "");
        TextView inf = txt(info, 12, TXT, false);
        inf.setPadding(0, dp(8), 0, dp(8));
        l.addView(inf);
        if (!d.mac.isEmpty() && d.vendor.isEmpty()) bg(() -> { String v = M7LNet.vendorOnline(d.mac); if (!v.isEmpty()) ui.post(() -> { d.vendor = v; inf.setText(inf.getText().toString().replace(t("MAKER   ", "الشركة  ") + "-", t("MAKER   ", "الشركة  ") + v)); }); });
        EditText name = new EditText(this);
        name.setHint(t("Name (e.g. Ahmed phone)", "الاسم (مثل جوال أحمد)"));
        name.setText(d.name); name.setTextColor(TXT); name.setHintTextColor(SUB); name.setTypeface(Typeface.MONOSPACE);
        name.setBackground(box(PANEL, DIM, 8)); name.setPadding(dp(10), dp(8), dp(10), dp(8));
        l.addView(name, mlp(4));
        TextView ports = txt("", 11.5f, CYAN, false);
        AlertDialog dlg = new M7LFx.Dlg(this).setView(l).create();
        LinearLayout row = new LinearLayout(this);
        row.addView(button(t("💾 SAVE", "💾 حفظ"), GREEN, v -> {
            M7LNet.setDevice(d.key(), "name", name.getText().toString().trim());
            M7LNet.setDevice(d.key(), "trusted", true);
            d.name = name.getText().toString().trim(); d.trusted = true; d.isNew = false;
            toast(t("Saved & trusted", "تم الحفظ والتوثيق")); dlg.dismiss(); refreshPage();
        }), new LinearLayout.LayoutParams(0, -2, 1));
        row.addView(new View(this), new LinearLayout.LayoutParams(dp(8), 1));
        row.addView(button(d.trusted ? t("✖ UNTRUST", "✖ إلغاء التوثيق") : t("✔ TRUST", "✔ توثيق"), d.trusted ? AMBER : GREEN, v -> {
            M7LNet.setDevice(d.key(), "trusted", !d.trusted); d.trusted = !d.trusted; d.isNew = false; dlg.dismiss(); refreshPage();
        }), new LinearLayout.LayoutParams(0, -2, 1));
        l.addView(row, mlp(10));
        l.addView(button(t("🔍 SCAN OPEN PORTS", "🔍 فحص المنافذ المفتوحة"), CYAN, v -> {
            ports.setText(t("[>] probing " + M7LNet.PORTS.length + " ports ...", "[>] جاري فحص " + M7LNet.PORTS.length + " منفذ ..."));
            bg(() -> {
                List<Integer> op = M7LNet.openPorts(d.ip);
                StringBuilder sb = new StringBuilder();
                for (int p : op) sb.append("[+] ").append(p).append("/tcp  ").append(M7LNet.PORT_NAMES.get(p)).append('\n');
                if (op.isEmpty()) sb.append(t("[✔] no open ports found", "[✔] ما فيه منافذ مفتوحة"));
                ui.post(() -> ports.setText(sb.toString()));
            });
        }), mlp(8));
        l.addView(ports, mlp(6));
        if (!d.mac.isEmpty() && !d.router && !d.me) l.addView(button(t("⛔ BLOCK / UNBLOCK (router)", "⛔ حظر / فك حظر (الراوتر)"), RED, v -> routerBlock(d)), mlp(8));
        l.addView(button(t("🗑 FORGET", "🗑 حذف من القائمة"), SUB, v -> { M7LNet.setDevice(d.key(), "x", null); dlg.dismiss(); refreshPage(); }), mlp(8));
        dlg.show();
        if (dlg.getWindow() != null) dlg.getWindow().setBackgroundDrawableResource(android.R.color.transparent);
    }

    void refreshPage() { if (!busy) show(current); }

    String routerHost() {
        String h = M7LNet.jload(M7LNet.ROUTER).optString("host");
        if (h.isEmpty()) { M7LNet.NetInfo n = M7LNet.myNet(this); h = n == null ? "192.168.1.1" : n.gw; }
        return h;
    }

    static final String[][] ADBLOCK = {
        {"AdGuard – ads + trackers", "AdGuard – إعلانات ومتتبعات", "94.140.14.14", "94.140.15.15"},
        {"AdGuard Family – ads + adult content", "AdGuard العائلة – إعلانات + محتوى للكبار", "94.140.14.15", "94.140.15.16"},
        {"Cloudflare Family – malware + adult", "Cloudflare العائلة – مواقع ضارة + للكبار", "1.1.1.3", "1.0.0.3"},
        {"Quad9 – malware / phishing only", "Quad9 – مواقع ضارة واحتيال بس", "9.9.9.9", "149.112.112.112"}};

    /** 🛡 Whole-house ad blocking: the router hands an ad-blocking DNS to every device (DHCP). */
    void adBlockSection(LinearLayout l) {
        header(l, t("🛡 AD BLOCK FOR THE WHOLE HOUSE", "🛡 حظر الإعلانات للبيت كامل"));
        LinearLayout c = card(GREEN);
        TextView st = txt(t("[>] reading the router DNS ...", "[>] جاري قراءة DNS الراوتر ..."), 12, CYAN, false);
        c.addView(st);
        c.addView(txt(t("Every phone, TV and PC on your Wi-Fi gets the blocking DNS – nothing to install on them. Devices pick it up when they reconnect (turn Wi-Fi off/on).",
            "كل جوال وتلفزيون وكمبيوتر على الواي فاي ياخذ DNS الحاجب – ما تحتاج تثبت شي فيهم. الأجهزة تاخذه لما تتصل من جديد (طفي الواي فاي وشغله)."), 11, SUB, false));
        l.addView(c, mlp(6));
        bg(() -> {
            String[] e = new String[1];
            M7LNet.Router r = M7LNet.connect(e);
            String msg;
            if (!(r instanceof M7LNet.HuaweiOnt)) msg = r == null ? routerErr(e[0]) : t("This router: use 🎓 Teach with its DNS page", "هذا الراوتر: استخدم 🎓 علّمه مع صفحة DNS حقه");
            else {
                try {
                    String[] d = ((M7LNet.HuaweiOnt) r).lanDns();
                    String name = null;
                    for (String[] a : ADBLOCK) if (a[2].equals(d[0])) name = t(a[0], a[1]);
                    msg = (name != null ? "[✔] " + t("ON: ", "شغال: ") + name : "[!] " + t("OFF – devices use: ", "مطفي – الأجهزة تستخدم: ") + (d[0].isEmpty() ? t("the router", "الراوتر") : d[0] + (d[1].isEmpty() ? "" : ", " + d[1])));
                } catch (Exception ex) { msg = "[✖] " + ex.getMessage(); }
            }
            String fm = msg;
            ui.post(() -> { st.setText(fm); st.setTextColor(fm.startsWith("[✔]") ? GREEN : fm.startsWith("[✖]") ? RED : AMBER); });
        });
        for (String[] a : ADBLOCK)
            l.addView(button("🛡  " + t(a[0], a[1]), a[2].startsWith("94") ? GREEN : CYAN, v -> setHouseDns(a[2], a[3], t(a[0], a[1]))), mlp(5));
        l.addView(button("↩  " + t("Turn off (back to the old DNS)", "إطفاء (رجوع للـ DNS القديم)"), SUB, v -> {
            JSONObject b = M7LNet.cfg().optJSONObject("dns_backup");
            setHouseDns(b == null ? "" : b.optString("p"), b == null ? "" : b.optString("s"), t("old DNS", "الـ DNS القديم"));
        }), mlp(5));
        l.addView(button("🧪  " + t("Test ad blocking on this phone", "اختبر الحجب على هذا الجوال"), PURPLE, v -> bg(() -> {
            StringBuilder b = new StringBuilder();
            int blocked = 0, total = 0;
            for (String h : new String[]{"doubleclick.net", "googleadservices.com", "ads.yahoo.com", "adservice.google.com"}) {
                total++;
                String ip;
                try { ip = java.net.InetAddress.getByName(h).getHostAddress(); } catch (Exception ex) { ip = "blocked"; }
                boolean bl = ip.equals("blocked") || ip.equals("0.0.0.0") || ip.equals("::") || ip.startsWith("127.");
                if (bl) blocked++;
                b.append(bl ? "✔ " : "✖ ").append(h).append("  →  ").append(ip).append('\n');
            }
            String res = b.toString();
            int fb = blocked, ft = total;
            ui.post(() -> new M7LFx.Dlg(this).setTitle(fb == ft ? t("✔ Ads are blocked", "✔ الإعلانات محجوبة") : t("✖ Not blocked on this phone yet", "✖ لسه ما انحجبت على هذا الجوال"))
                .setMessage(res + (fb == ft ? "" : t("\nTurn Wi-Fi off/on so the phone takes the new DNS, and turn off Settings → Private DNS.",
                    "\nطفي الواي فاي وشغله عشان الجوال ياخذ الـ DNS الجديد، وطفي الإعدادات ← DNS الخاص.")))
                .setPositiveButton("OK", null).show());
        })), mlp(5));
        l.addView(button("📱  " + t("Only this phone (Private DNS, also on mobile data)", "هذا الجوال بس (DNS خاص، حتى على بيانات الجوال)"), SUB, v -> {
            android.content.ClipboardManager cm = (android.content.ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
            if (cm != null) cm.setPrimaryClip(android.content.ClipData.newPlainText("dns", "dns.adguard-dns.com"));
            toast(t("Copied dns.adguard-dns.com → Private DNS → Private DNS provider hostname → paste", "تم نسخ dns.adguard-dns.com ← DNS الخاص ← اسم مضيف مزود DNS الخاص ← الصق"));
            try { startActivity(new Intent("android.settings.WIRELESS_SETTINGS")); } catch (Exception ignored) {}
        }), mlp(5));
        l.addView(txt(t("Note: DNS blocking stops most web/app ads and trackers, not YouTube ads.", "ملاحظة: حجب الـ DNS يوقف أغلب إعلانات المواقع والتطبيقات والمتتبعات، بس مو إعلانات يوتيوب."), 10.5f, SUB, false), mlp(4));
    }

    /** Result dialog; on failure a button copies the router's exact replies to send to M7L. */
    void errDialog(String msg) {
        AlertDialog.Builder b = new M7LFx.Dlg(this).setMessage(msg).setPositiveButton("OK", null);
        if (msg.startsWith("✖") || msg.contains("فشل") || msg.contains("Failed")) b.setNeutralButton(t("📋 Copy details", "📋 انسخ التفاصيل"), (d, w) -> {
            android.content.ClipboardManager cm = (android.content.ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
            String tr; synchronized (M7LNet.TRACE) { tr = msg + "\n\n" + M7LNet.TRACE; }
            if (cm != null) cm.setPrimaryClip(android.content.ClipData.newPlainText("router", tr));
            toast(t("Copied – paste it to M7L", "تم النسخ – الصقه لـ M7L"));
        });
        b.show();
    }

    void setHouseDns(String p, String s2, String label) {
        toast(t("Sending to the router ...", "جاري الإرسال للراوتر ..."));
        bg(() -> {
            String[] e = new String[1];
            M7LNet.Router r = M7LNet.connect(e);
            String msg;
            if (!(r instanceof M7LNet.HuaweiOnt)) msg = r == null ? routerErr(e[0]) : t("Not supported on this router yet", "غير مدعوم في هذا الراوتر للحين");
            else {
                M7LNet.HuaweiOnt h = (M7LNet.HuaweiOnt) r;
                try {
                    JSONObject c = M7LNet.cfg();
                    if (!c.has("dns_backup") && !p.isEmpty()) {
                        String[] old = h.lanDns();
                        boolean isBlock = false;
                        for (String[] a : ADBLOCK) if (a[2].equals(old[0])) isBlock = true;
                        if (!isBlock) { JSONObject b = new JSONObject(); b.put("p", old[0]); b.put("s", old[1]); c.put("dns_backup", b); M7LNet.jsave(M7LNet.CFG, c); }
                    }
                    h.setLanDns(p, s2);
                    if (p.isEmpty() || !M7LNet.cfg().has("dns_backup") || p.equals(M7LNet.cfg().optJSONObject("dns_backup").optString("p"))) {
                        JSONObject c2 = M7LNet.cfg(); c2.remove("dns_backup"); M7LNet.jsave(M7LNet.CFG, c2);
                    }
                    msg = "✔ " + label + "\n" + t("Devices take it when they reconnect to the Wi-Fi.", "الأجهزة تاخذه لما تتصل بالواي فاي من جديد.");
                } catch (Exception ex) { String f = M7LNet.saveTrace("ad block DNS\nERROR: " + ex); msg = "✖ " + ex.getMessage() + (f != null ? "\n\n📄 " + f : ""); }
            }
            String fm = msg;
            ui.post(() -> { errDialog(fm); if ("router".equals(current)) show("router"); });
        });
    }

    /** 🎓 Teach: works with any router – the app records the router page's own request once and replays it. */
    void teachSection(LinearLayout l) {
        header(l, t("🎓 TEACH THE APP YOUR ROUTER (any brand)", "🎓 علّم التطبيق على راوترك (أي نوع)"));
        l.addView(txt(t("If create / block don't work on your model: do it once in the router page inside the app – after that the app does it by itself.",
            "إذا الإنشاء أو الحظر ما اشتغل على موديلك: سوّه مرة وحدة في صفحة الراوتر داخل التطبيق – بعدها التطبيق يسويه بنفسه."), 11.5f, SUB, false), mlp(4));
        String[][] acts = {{"create_wlan", "➕ " + t("Teach: create Wi-Fi network", "علّمه: إنشاء شبكة واي فاي")},
            {"block", "⛔ " + t("Teach: block a device", "علّمه: حظر جهاز")}, {"unblock", "✔ " + t("Teach: unblock a device", "علّمه: فك حظر جهاز")}};
        for (String[] a : acts) {
            boolean has = M7LRouterLearn.has(a[0]);
            l.addView(button(a[1] + (has ? "   ✔" : ""), has ? GREEN : CYAN, v -> M7LRouterLearn.learn(this, ar, a[0], routerHost(), () -> show("router"))), mlp(5));
        }
        l.addView(button("🛡 " + t("Teach: a router setting (ARP protection, AP isolation …)", "علّمه: إعداد في الراوتر (حماية ARP، عزل الأجهزة …)"), PURPLE, v -> {
            EditText nm = edit(t("Name of the setting", "اسم الإعداد"), t("Router ARP protection ON", "تفعيل حماية ARP بالراوتر"), false);
            new M7LFx.Dlg(this).setTitle(t("Name it", "سمّه")).setView(nm).setPositiveButton("OK", (d, w) ->
                M7LRouterLearn.learn(this, ar, "custom:" + nm.getText().toString().trim(), routerHost(), () -> show("router"))).show();
        }), mlp(5));
        for (String c : M7LRouterLearn.customNames())
            l.addView(button("▶ " + c, GREEN, v -> M7LRouterLearn.run(this, ar, "custom:" + c, new HashMap<>(), (ok, msg) ->
                toast((ok ? "✔ " : "✖ ") + c + "\n" + msg))), mlp(5));
        if (M7LRouterLearn.has("create_wlan") && !(M7LNet.driver(M7LNet.jload(M7LNet.ROUTER).optString("brand")) instanceof M7LNet.HuaweiOnt))
            l.addView(button("➕ " + t("CREATE NETWORK (learned)", "إنشاء شبكة (المتعلَّمة)"), GREEN, v -> learnedCreateDialog()), mlp(5));
    }

    void learnedCreateDialog() {
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(dp(16), dp(8), dp(16), 0);
        EditText name = edit(t("Network name", "اسم الشبكة"), "GUEST_WiFi", false);
        EditText pass = edit(t("Password (8-63)", "الباسورد (8-63)"), M7LNet.strongPassword(14), false);
        box.addView(name, mlp(4)); box.addView(pass, mlp(6));
        new M7LFx.Dlg(this).setTitle(t("➕ Create network", "➕ إنشاء شبكة")).setView(box).setPositiveButton(t("Create", "إنشاء"), (d, w) -> {
            Map<String, String> v = new HashMap<>();
            v.put("name", name.getText().toString().trim()); v.put("psk", pass.getText().toString());
            M7LRouterLearn.run(this, ar, "create_wlan", v, (ok, msg) -> new M7LFx.Dlg(this)
                .setMessage((ok ? t("✔ Sent to the router – the network appears in 10-30 s.\n", "✔ انرسل للراوتر – الشبكة تطلع خلال 10-30 ثانية.\n") : "✖ ") + msg).setPositiveButton("OK", null).show());
        }).setNegativeButton(t("Cancel", "إلغاء"), null).show();
    }

    void routerBlock(M7LNet.Device d) {
        new M7LFx.Dlg(this).setTitle(d.label())
            .setItems(new String[]{t("⛔ Block internet", "⛔ حظر الإنترنت"), t("✔ Unblock", "✔ فك الحظر")}, (x, which) -> {
                String act = which == 0 ? "block" : "unblock";
                boolean huawei = M7LNet.driver(M7LNet.jload(M7LNet.ROUTER).optString("brand")) instanceof M7LNet.HuaweiOnt;
                if (M7LRouterLearn.has(act) && !huawei) {
                    Map<String, String> v = new HashMap<>();
                    v.put("mac", d.mac);
                    M7LRouterLearn.run(this, ar, act, v, (ok, msg) -> toast(ok ? (which == 0 ? t("⛔ Blocked ", "⛔ تم حظر ") : t("✔ Unblocked ", "✔ تم فك حظر ")) + d.label() : t("Failed: ", "فشل: ") + msg));
                    return;
                }
                bg(() -> {
                String[] e = new String[1];
                M7LNet.Router r = M7LNet.connect(e);
                String msg;
                if (r == null) msg = routerErr(e[0]);
                else if (!r.canBlock()) msg = r.name() + ": " + t("blocking is not supported – use the admin page", "الحظر غير مدعوم – استخدم صفحة الإدارة");
                else {
                    try {
                        r.block(d.mac, which == 0);
                        msg = (which == 0 ? t("⛔ Blocked ", "⛔ تم حظر ") : t("✔ Unblocked ", "✔ تم فك حظر ")) + d.label();
                        if (r instanceof M7LNet.HuaweiOnt && which == 0) msg += t("\n(Router: Security → MAC Filtering – Blacklist)", "\n(الراوتر: الأمان ← تصفية MAC – القائمة السوداء)");
                    }
                    catch (Exception ex) { String f = M7LNet.saveTrace("block\nERROR: " + ex); msg = t("Failed: ", "فشل: ") + ex.getMessage() + (f != null ? "\n\n📄 " + f : ""); }
                }
                String fm = msg;
                ui.post(() -> errDialog(fm));
                });
            }).show();
    }

    String routerErr(String e) {
        if ("nodriver".equals(e)) return t("Direct control not available for this router – ROUTER tab → Detect / admin page", "التحكم المباشر غير متاح لهذا الراوتر – تبويب الراوتر ← اكتشاف / صفحة الإدارة");
        if ("nologin".equals(e)) return t("Save the router login first (ROUTER tab)", "احفظ بيانات دخول الراوتر أول (تبويب الراوتر)");
        return t("Router login failed: ", "فشل دخول الراوتر: ") + e;
    }

    // ================================================================== DEVICES
    void pageDevices() {
        LinearLayout l = scrollPage();
        header(l, t("KNOWN DEVICES (WHITELIST)", "الأجهزة المعروفة (القائمة البيضاء)"));
        JSONObject db = M7LNet.db();
        List<M7LNet.Device> list = new ArrayList<>();
        for (Iterator<String> it = db.keys(); it.hasNext(); ) {
            String k = it.next();
            JSONObject o = db.optJSONObject(k);
            if (o == null) continue;
            M7LNet.Device d = new M7LNet.Device();
            if (k.contains(":")) d.mac = k; else d.ip = k;
            d.ip = o.optString("ip", d.ip); d.name = o.optString("name"); d.trusted = o.optBoolean("trusted"); d.vendor = o.optString("vendor");
            d.host = o.optString("host"); d.first = o.optLong("first"); d.last = o.optLong("last"); d.online = onlineNow.contains(k);
            list.add(d);
        }
        Collections.sort(list, (a, b) -> Long.compare(b.last, a.last));
        l.addView(wanCard(), mlp(8));
        if (list.isEmpty()) { l.addView(txt(t("No devices yet – run a scan from RADAR", "ما فيه أجهزة – سوّ فحص من الرادار"), 13, SUB, false)); return; }
        int tr = 0;
        for (M7LNet.Device d : list) if (d.trusted) tr++;
        l.addView(txt(list.size() + t(" devices  •  ", " جهاز  •  ") + tr + t(" trusted", " موثوق"), 12, SUB, false));
        l.addView(button(t("✔ TRUST ALL DEVICES SEEN IN THE LAST SCAN", "✔ وثّق كل الأجهزة اللي في آخر فحص"), GREEN, v -> {
            for (M7LNet.Device d : lastScan) M7LNet.setDevice(d.key(), "trusted", true);
            for (M7LNet.Device d : lastScan) d.trusted = true;
            toast(t("Done", "تم")); show("devices");
        }), mlp(8));
        for (M7LNet.Device d : list) {
            View c = deviceCard(d);
            ((TextView) ((LinearLayout) ((LinearLayout) c).getChildAt(1)).getChildAt(1)).append("   " + (d.online ? "● ONLINE" : t("○ seen ", "○ آخر ظهور ") + ago(d.last)));
            if (!wanIp.isEmpty()) ((TextView) ((LinearLayout) ((LinearLayout) c).getChildAt(1)).getChildAt(1)).append("\n🌍 " + t("Public IP: ", "IP العام: ") + wanIp + t(" (shared via router)", " (مشترك عبر الراوتر)"));
            l.addView(c, mlp(8));
        }
    }

    static String wanIp = "", wanInfo = "";
    static long wanAt = 0;

    /** The public (internet) IP of the home network: every device behind the router goes out with this IP. */
    View wanCard() {
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.VERTICAL);
        c.setPadding(dp(14), dp(12), dp(14), dp(12));
        c.setBackground(box(PANEL, CYAN, 12));
        TextView h = txt("🌍 " + t("PUBLIC IP OF THIS NETWORK", "الـ IP العام للشبكة"), 12, CYAN, true);
        c.addView(h);
        TextView ip = txt(wanIp.isEmpty() ? "…" : wanIp, 22, GREEN, true);
        glow(ip, GREEN);
        ip.setTextIsSelectable(true);
        ip.setPadding(0, dp(6), 0, dp(2));
        c.addView(ip);
        TextView inf = txt(wanInfo, 11.5f, SUB, false);
        c.addView(inf);
        TextView note = txt(t("All devices on your router reach the internet with this same IP (NAT). Tap to copy.",
            "كل الأجهزة على راوترك تطلع للإنترنت بنفس هذا الـ IP (NAT). اضغط للنسخ."), 10.5f, SUB, false);
        note.setPadding(0, dp(6), 0, 0);
        c.addView(note);
        c.setOnClickListener(v -> {
            if (wanIp.isEmpty()) return;
            android.content.ClipboardManager cm = (android.content.ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
            if (cm != null) cm.setPrimaryClip(android.content.ClipData.newPlainText("ip", wanIp));
            toast(t("Copied ", "تم نسخ ") + wanIp);
        });
        if (wanIp.isEmpty() || M7LNet.now() - wanAt > 300) {
            new Thread(() -> {
                String got = "", info = "";
                try {
                    java.net.HttpURLConnection k = (java.net.HttpURLConnection) new java.net.URL("https://ipwho.is/").openConnection();
                    k.setConnectTimeout(8000); k.setReadTimeout(10000);
                    k.setRequestProperty("User-Agent", "Mozilla/5.0 (Linux; Android 14) M7L-Termux");
                    java.io.InputStream in = k.getInputStream();
                    java.io.ByteArrayOutputStream bo = new java.io.ByteArrayOutputStream(); byte[] b = new byte[4096]; int n;
                    while ((n = in.read(b)) > 0) bo.write(b, 0, n);
                    JSONObject o = new JSONObject(bo.toString("UTF-8"));
                    got = o.optString("ip");
                    JSONObject con = o.optJSONObject("connection");
                    info = (con != null ? con.optString("isp") : "") + "  •  " + o.optString("city") + ", " + o.optString("country") + "  •  " + o.optString("type");
                } catch (Exception e) { info = t("could not read: ", "ما قدرت أقرأ: ") + e.getMessage(); }
                final String g = got, fi = info;
                ui.post(() -> {
                    if (!g.isEmpty()) { wanIp = g; wanAt = M7LNet.now(); }
                    wanInfo = fi;
                    ip.setText(g.isEmpty() ? "—" : g);
                    inf.setText(fi);
                });
            }).start();
        }
        return c;
    }

    String ago(long t) {
        long s = M7LNet.now() - t;
        return s >= 86400 ? s / 86400 + t("d", " يوم") : s >= 3600 ? s / 3600 + t("h", " س") : s / 60 + t("m", " د");
    }

    // ================================================================== SHIELD
    String protSub = "shield";

    void pageShield() {
        LinearLayout l = scrollPage();
        LinearLayout seg = new LinearLayout(this);
        String[][] m0 = {{"shield", t("🛡 SHIELD", "🛡 الدرع")}, {"arp", t("🧿 ARP", "🧿 حماية ARP")}, {"home", t("🏠 HOME", "🏠 حماية البيت")}};
        for (String[] x : m0) {
            boolean sel = x[0].equals(protSub);
            TextView b = txt(x[1], 13, sel ? BG : SUB, true);
            b.setGravity(Gravity.CENTER); b.setPadding(dp(4), dp(10), dp(4), dp(10));
            b.setBackground(sel ? box(GREEN, GREEN, 10) : box(Color.TRANSPARENT, DIM, 10));
            b.setOnClickListener(v -> { protSub = x[0]; show("shield"); });
            LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, -2, 1); p.setMargins(dp(3), dp(4), dp(3), dp(4));
            seg.addView(b, p);
        }
        l.addView(seg);
        if (protSub.equals("arp")) { arpBody(l); return; }
        if (protSub.equals("home")) { homeBody(l); return; }
        boolean on = M7LNetMonitorService.running;
        TextView orb = txt(on ? "🛡\nSHIELD\nON" : "🛡\nSHIELD\nOFF", 20, on ? GREEN : RED, true);
        orb.setGravity(Gravity.CENTER);
        GradientDrawable g = new GradientDrawable();
        g.setShape(GradientDrawable.OVAL); g.setColor(Color.argb(40, Color.red(on ? GREEN : RED), Color.green(on ? GREEN : RED), Color.blue(on ? GREEN : RED)));
        g.setStroke(dp(3), on ? GREEN : RED);
        orb.setBackground(g);
        glow(orb, on ? GREEN : RED);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(dp(190), dp(190));
        lp.gravity = Gravity.CENTER_HORIZONTAL; lp.setMargins(0, dp(18), 0, dp(8));
        l.addView(orb, lp);
        ValueAnimator pulse = ValueAnimator.ofFloat(1f, on ? 1.07f : 1.02f);
        pulse.setDuration(on ? 900 : 1600); pulse.setRepeatMode(ValueAnimator.REVERSE); pulse.setRepeatCount(ValueAnimator.INFINITE);
        pulse.addUpdateListener(a -> { float s = (float) a.getAnimatedValue(); orb.setScaleX(s); orb.setScaleY(s); });
        pulse.start();
        orb.setOnClickListener(v -> {
            if (!M7LNet.hasRoot()) { toast(t("Root is needed for the shield", "الدرع يحتاج روت")); return; }
            if (M7LNetMonitorService.running) M7LNetMonitorService.stop(this); else M7LNetMonitorService.start(this);
            beep(ToneGenerator.TONE_PROP_ACK, 150);
            ui.postDelayed(() -> show("shield"), 700);
        });
        TextView st = txt(on ? (M7LNetMonitorService.lastStatus.isEmpty() ? t("watching your network ...", "يراقب شبكتك ...") : M7LNetMonitorService.lastStatus)
            : t("Tap the shield to start background protection", "اضغط الدرع عشان تبدأ الحماية بالخلفية"), 12, SUB, false);
        st.setGravity(Gravity.CENTER);
        l.addView(st);
        header(l, t("SETTINGS", "الإعدادات"));
        JSONObject c = M7LNet.cfg();
        l.addView(stepper(t("Scan devices every (min)", "فحص الأجهزة كل (دقيقة)"), "devices_min", c.optInt("devices_min", 5), 1, 60), mlp(6));
        l.addView(stepper(t("Check internet every (sec)", "فحص النت كل (ثانية)"), "ping_sec", c.optInt("ping_sec", 30), 10, 600), mlp(6));
        l.addView(stepper(t("Speed test every (min, 0 = off)", "اختبار السرعة كل (دقيقة، 0 = إطفاء)"), "speed_min", c.optInt("speed_min", 0), 0, 1440), mlp(6));
        LinearLayout al = card(DIM);
        al.addView(txt(t("ALERT ME FOR", "نبهني لـ"), 12, CYAN, true));
        LinearLayout row = new LinearLayout(this);
        String[][] modes = {{"untrusted", t("Untrusted", "غير الموثوق")}, {"all", t("Every join", "كل دخول")}, {"none", t("Log only", "سجل بس")}};
        for (String[] m : modes) {
            boolean sel = m[0].equals(c.optString("alert", "untrusted"));
            TextView b = txt(m[1], 12, sel ? BG : SUB, true);
            b.setGravity(Gravity.CENTER); b.setPadding(dp(6), dp(9), dp(6), dp(9));
            b.setBackground(sel ? box(GREEN, GREEN, 8) : box(Color.TRANSPARENT, DIM, 8));
            b.setOnClickListener(v -> { put("alert", m[0]); show("shield"); });
            LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, -2, 1); p.setMargins(dp(3), dp(8), dp(3), 0);
            row.addView(b, p);
        }
        al.addView(row);
        l.addView(al, mlp(6));
        boolean snd = c.optBoolean("sound", true);
        l.addView(button((snd ? "🔊 " : "🔇 ") + t("Sound effects & alarm: ", "المؤثرات الصوتية والإنذار: ") + (snd ? "ON" : "OFF"), snd ? GREEN : SUB, v -> { put("sound", !snd); show("shield"); }), mlp(8));
        l.addView(button(t("🔔 TEST ALERT", "🔔 تجربة التنبيه"), AMBER, v -> M7LNetMonitorService.alert(this, t("⚠ New device on your network", "⚠ جهاز جديد دخل شبكتك"), "192.168.1.66  aa:bb:cc:dd:ee:ff  (test)")), mlp(8));
        l.addView(button(t("🔋 KEEP RUNNING (battery: unrestricted)", "🔋 خليه يشتغل دايم (البطارية: غير مقيد)"), CYAN, v -> {
            try { startActivity(new Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS)); } catch (Exception e) { toast("Settings → Battery"); }
        }), mlp(8));
        if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission("android.permission.POST_NOTIFICATIONS") != PackageManager.PERMISSION_GRANTED)
            requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"}, 5);
    }

    // ================================================================== ARP GUARD
    void arpBody(LinearLayout l) {
        JSONObject c = M7LNet.cfg();
        boolean on = c.optBoolean("arp_on") && M7LNetMonitorService.running;
        boolean attack = M7LNetMonitorService.arpState.startsWith("ATTACK");
        int col = attack ? RED : on ? GREEN : SUB;
        TextView orb = txt("🧿\nARP GUARD\n" + (attack ? "ATTACK!" : on ? "ON" : "OFF"), 19, col, true);
        orb.setGravity(Gravity.CENTER);
        GradientDrawable g = new GradientDrawable();
        g.setShape(GradientDrawable.OVAL); g.setColor(Color.argb(40, Color.red(col), Color.green(col), Color.blue(col))); g.setStroke(dp(3), col);
        orb.setBackground(g); glow(orb, col);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(dp(170), dp(170));
        lp.gravity = Gravity.CENTER_HORIZONTAL; lp.setMargins(0, dp(10), 0, dp(6));
        l.addView(orb, lp);
        ValueAnimator pulse = ValueAnimator.ofFloat(1f, attack ? 1.12f : on ? 1.06f : 1.02f);
        pulse.setDuration(attack ? 300 : 900); pulse.setRepeatMode(ValueAnimator.REVERSE); pulse.setRepeatCount(ValueAnimator.INFINITE);
        pulse.addUpdateListener(a -> { float sc = (float) a.getAnimatedValue(); orb.setScaleX(sc); orb.setScaleY(sc); });
        pulse.start();
        orb.setOnClickListener(v -> {
            if (!M7LNet.hasRoot()) { toast(t("Root is needed", "يحتاج روت")); return; }
            boolean nw = !c.optBoolean("arp_on");
            put("arp_on", nw);
            if (nw && !M7LNetMonitorService.running) M7LNetMonitorService.start(this);
            beep(ToneGenerator.TONE_PROP_ACK, 150);
            ui.postDelayed(() -> show("shield"), 600);
        });
        TextView hint = txt(t("Tap to turn the ARP guard on / off (runs with the shield in the background)", "اضغط عشان تشغّل / تطفي حماية ARP (تشتغل مع الدرع بالخلفية)"), 11.5f, SUB, false);
        hint.setGravity(Gravity.CENTER);
        l.addView(hint);

        LinearLayout stc = card(CYAN);
        TextView stv = txt(t("[>] reading ARP table ...", "[>] جاري قراءة جدول ARP ..."), 12, TXT, false);
        stc.addView(stv);
        TextView verdict = txt("", 14, GREEN, true);
        verdict.setPadding(0, dp(8), 0, 0);
        stc.addView(verdict);
        l.addView(stc, mlp(10));

        TextView term = txt("", 11, GREEN, false);
        l.addView(button(t("🧠  LEARN / RE-LEARN THE REAL ROUTER MAC", "🧠  تعلّم / أعد تعلّم MAC الراوتر الحقيقي"), CYAN, v -> {
            if (busy) return;
            busy = true;
            term.setText(t("[>] verifying gateway ...\n", "[>] جاري التحقق من الراوتر ...\n"));
            bg(() -> {
                List<String> out = M7LNet.arpLearn(this);
                ui.post(() -> { busy = false; for (String s1 : out) term.append(s1 + "\n"); beep(ToneGenerator.TONE_PROP_ACK, 120); });
            });
        }), mlp(10));
        l.addView(term, mlp(4));

        boolean lock = c.optBoolean("arp_lock");
        l.addView(button((lock ? "🔒 " : "🔓 ") + t("LOCK ROUTER MAC (static ARP): ", "قفل MAC الراوتر (ARP ثابت): ") + (lock ? "ON" : "OFF"), lock ? GREEN : SUB, v -> {
            put("arp_lock", !lock);
            bg(() -> { M7LNet.ArpStatus st = M7LNet.arpCheck(this); M7LNet.arpLock(st, !lock); ui.post(() -> show("shield")); });
        }), mlp(8));
        boolean hasArpt = !M7LNet.arptablesBin().isEmpty();
        boolean filt = c.optBoolean("arp_filter");
        l.addView(button(hasArpt ? ("🧱 " + t("ARPTABLES FILTER (drop fake router replies): ", "فلتر ARPTABLES (يرفض ردود الراوتر المزيفة): ") + (filt ? "ON" : "OFF"))
            : t("🧱 arptables not available on this phone", "🧱 arptables غير متوفر في هذا الجوال"), hasArpt ? (filt ? GREEN : SUB) : DIM, v -> {
            if (!hasArpt) return;
            put("arp_filter", !filt);
            bg(() -> { M7LNet.ArpStatus st = M7LNet.arpCheck(this); M7LNet.arpFilter(st, !filt); ui.post(() -> show("shield")); });
        }), mlp(8));

        LinearLayout al = card(DIM);
        al.addView(txt(t("WHEN AN ATTACK IS DETECTED", "لما ينكشف هجوم"), 12, CYAN, true));
        LinearLayout row = new LinearLayout(this);
        List<String[]> acts = new ArrayList<>();
        acts.add(new String[]{"alert", t("Alert + restore", "تنبيه + إصلاح")});
        acts.add(new String[]{"wifi", t("Cut Wi-Fi", "قطع الواي فاي")});
        if (M7LNet.vpnAvailable()) acts.add(new String[]{"vpn", t("Start VPN", "تشغيل VPN")});
        for (String[] a : acts) {
            boolean sel = a[0].equals(c.optString("arp_action", "alert"));
            TextView b = txt(a[1], 11.5f, sel ? BG : SUB, true);
            b.setGravity(Gravity.CENTER); b.setPadding(dp(4), dp(9), dp(4), dp(9));
            b.setBackground(sel ? box(GREEN, GREEN, 8) : box(Color.TRANSPARENT, DIM, 8));
            b.setOnClickListener(v -> { put("arp_action", a[0]); show("shield"); });
            LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, -2, 1); p.setMargins(dp(3), dp(8), dp(3), 0);
            row.addView(b, p);
        }
        al.addView(row);
        if (M7LNet.vpnAvailable()) al.addView(txt(t("VPN needs to be allowed once from the privacy page first", "الـ VPN لازم تسمح له مرة وحدة من صفحة الخصوصية أول"), 10.5f, SUB, false));
        l.addView(al, mlp(8));

        boolean td = new java.io.File(M7LNet.PREFIX + "/bin/tcpdump").exists();
        TextView tdv = txt("", 11, SUB, false);
        l.addView(button(td ? t("🔬 DEEP DETECTION: tcpdump ✔ (catches fake replies even when locked)", "🔬 كشف عميق: tcpdump ✔ (يكشف الردود المزيفة حتى والقفل شغال)")
            : t("🔬 INSTALL DEEP DETECTION (tcpdump)", "🔬 تثبيت الكشف العميق (tcpdump)"), td ? GREEN : AMBER, v -> {
            if (td || busy) return;
            busy = true;
            tdv.setText(t("[>] installing tcpdump (root-repo) ...", "[>] جاري تثبيت tcpdump (root-repo) ..."));
            bg(() -> { String o = M7LNet.pkgInstall("tcpdump arptables"); ui.post(() -> { busy = false; tdv.setText(o); show("shield"); }); });
        }), mlp(8));
        l.addView(tdv);

        header(l, t("LIVE ARP TABLE", "جدول ARP المباشر"));
        LinearLayout table = new LinearLayout(this);
        table.setOrientation(LinearLayout.VERTICAL);
        l.addView(table);
        header(l, t("ATTACK LOG", "سجل الهجمات"));
        String[] lines = M7LNet.read(M7LNet.ARPLOG).trim().split("\n");
        SimpleDateFormat f = new SimpleDateFormat("MM-dd HH:mm:ss", Locale.ROOT);
        int n = 0;
        for (int i = lines.length - 1; i >= 0 && n < 30; i--) {
            String[] p = lines[i].split("\t");
            if (p.length < 3) continue;
            n++;
            l.addView(txt("🚨 " + f.format(new Date(Long.parseLong(p[0]) * 1000)) + "  " + p[2] + (p.length > 3 && !p[3].isEmpty() ? " (" + p[3] + ")" : "") + (p.length > 4 ? "\n    " + p[4] : ""), 11.5f, RED, false), mlp(4));
        }
        if (n == 0) l.addView(txt(t("[✔] no attacks recorded", "[✔] ما فيه هجمات مسجلة"), 12, GREEN, false));
        else l.addView(button(t("CLEAR LOG", "مسح السجل"), SUB, v -> { M7LNet.write(M7LNet.ARPLOG, "", false); show("shield"); }), mlp(8));

        header(l, t("PROTECT THE WHOLE HOUSE (router)", "حماية البيت كله (الراوتر)"));
        String brand = M7LNet.jload(M7LNet.ROUTER).optString("brand");
        Map<String, String> bind = new HashMap<>();
        bind.put("huawei", "Security → ARP / IP-MAC binding");
        bind.put("tplink", "Advanced → Security → IP & MAC Binding");
        bind.put("mikrotik", "IP → ARP → Make Static, then Interface → ARP = reply-only");
        bind.put("openwrt", "Network → DHCP → Static Leases (+ firewall: drop invalid ARP)");
        bind.put("asus", "LAN → DHCP Server → Manually Assigned IP");
        bind.put("zte", "Network → LAN → Static IP / MAC binding");
        bind.put("ddwrt", "Services → Static Leases");
        bind.put("fritz", "Home Network → Network → always assign same IP");
        l.addView(txt(t("This phone is protected by the lock above. To protect every device, turn on ARP / IP-MAC binding in your router",
            "جوالك محمي بالقفل اللي فوق. عشان تحمي كل الأجهزة، فعّل ربط ARP / IP-MAC في الراوتر") + (bind.containsKey(brand) ? ":\n→ " + bind.get(brand) : t(" (ROUTER tab → open admin page).", " (تبويب الراوتر ← صفحة الإدارة)."))
            + t("\nAlso: WPA2/WPA3 + strong Wi-Fi password + guest network for visitors.", "\nوكمان: WPA2/WPA3 + باسورد واي فاي قوي + شبكة ضيوف للزوار."), 11.5f, SUB, false));

        final Runnable[] refresh = new Runnable[1];
        refresh[0] = () -> bg(() -> {
            M7LNet.ArpStatus st = M7LNet.arpCheck(this);
            List<M7LNet.ArpEntry> tb = st == null ? new ArrayList<>() : M7LNet.arpTable(st.iface);
            ui.post(() -> {
                if (!current.equals("shield") || !protSub.equals("arp") || stv.getParent() == null || !stv.isAttachedToWindow()) return;
                if (st == null) { stv.setText(t("[x] root / network needed", "[x] يحتاج روت / شبكة")); return; }
                stv.setText("GATEWAY   " + st.gwIp + "\n" + t("MAC NOW   ", "MAC الحين ") + (st.gwMac.isEmpty() ? "-" : st.gwMac) + "\n"
                    + t("EXPECTED  ", "المتوقع   ") + (st.expected.isEmpty() ? t("not learned yet", "ما انحفظ بعد") : st.expected) + "\n"
                    + t("MAKER     ", "الشركة    ") + (st.vendor.isEmpty() ? "-" : st.vendor) + "\n"
                    + t("LOCK      ", "القفل     ") + (st.locked ? "🔒 PERMANENT" : "🔓 dynamic") + "\n"
                    + t("NETWORK   ", "الشبكة    ") + st.key);
                boolean atk = st.spoofed || st.dupGw;
                verdict.setText(st.expected.isEmpty() ? t("⚠ LEARN THE ROUTER MAC FIRST", "⚠ تعلّم MAC الراوتر أول")
                    : atk ? t("🚨 ARP SPOOFING DETECTED: ", "🚨 انكشف هجوم ARP: ") + st.attacker : t("✔ NO ATTACK DETECTED", "✔ ما فيه هجوم"));
                int vc = st.expected.isEmpty() ? AMBER : atk ? RED : GREEN;
                verdict.setTextColor(vc); glow(verdict, vc);
                if (atk) { alarmFlash(); beep(ToneGenerator.TONE_CDMA_ALERT_CALL_GUARD, 400); }
                table.removeAllViews();
                Map<String, Integer> cnt = new HashMap<>();
                for (M7LNet.ArpEntry e : tb) cnt.put(e.mac, (cnt.containsKey(e.mac) ? cnt.get(e.mac) : 0) + 1);
                for (M7LNet.ArpEntry e : tb) {
                    boolean gw = e.ip.equals(st.gwIp), dup = cnt.get(e.mac) > 1;
                    int cc = dup && (gw || e.mac.equals(st.gwMac)) ? RED : dup ? AMBER : gw ? CYAN : TXT;
                    table.addView(txt(String.format(Locale.ROOT, "%-15s %s %-9s%s", e.ip, e.mac, e.state, gw ? " ◀GW" : dup ? " ⚠DUP" : ""), 11, cc, gw || dup), mlp(2));
                }
                ui.postDelayed(refresh[0], 3000);
            });
        });
        refresh[0].run();
    }

    // ================================================================== HOME PROTECTION
    void homeBody(LinearLayout l) {
        JSONObject c = M7LNet.cfg();
        boolean on = c.optBoolean("home_on") && M7LNetMonitorService.running;
        boolean attack = "ATTACK".equals(M7LNetMonitorService.homeState);
        int col = attack ? RED : on ? GREEN : SUB;
        TextView orb = txt("🏠\nHOME SHIELD\n" + (attack ? "ATTACK!" : on ? "ON" : "OFF"), 18, col, true);
        orb.setGravity(Gravity.CENTER);
        GradientDrawable g = new GradientDrawable();
        g.setShape(GradientDrawable.OVAL); g.setColor(Color.argb(40, Color.red(col), Color.green(col), Color.blue(col))); g.setStroke(dp(3), col);
        orb.setBackground(g); glow(orb, col);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(dp(170), dp(170));
        lp.gravity = Gravity.CENTER_HORIZONTAL; lp.setMargins(0, dp(10), 0, dp(6));
        l.addView(orb, lp);
        LinearLayout why = card(CYAN);
        why.addView(txt(t("🏠 WHOLE-HOUSE PROTECTION", "🏠 حماية البيت كامل"), 13, CYAN, true));
        why.addView(txt(t("This phone watches the WHOLE network (every device, every IP→MAC change) and warns you. "
            + "But a phone can't stand in front of the other devices: real whole-house protection must be switched on INSIDE the router "
            + "(ARP protection / anti-spoofing, AP isolation for guests, IP-MAC binding). Teach the app those router settings once and turn them on from here.",
            "هذا الجوال يراقب الشبكة كلها (كل جهاز وكل تغيير IP→MAC) وينبهك. "
            + "بس الجوال ما يقدر يوقف قدام باقي الأجهزة: الحماية الحقيقية للبيت كامل لازم تتفعل داخل الراوتر "
            + "(حماية ARP / منع الانتحال، عزل أجهزة الضيوف، ربط IP بالـ MAC). علّم التطبيق هالإعدادات مرة وحدة وشغلها من هنا."), 11.5f, TXT, false));
        List<String> macros = M7LRouterLearn.customNames();
        for (String c0 : macros)
            why.addView(button("▶ " + c0, GREEN, v -> M7LRouterLearn.run(this, ar, "custom:" + c0, new HashMap<>(), (ok, msg) -> toast((ok ? "✔ " : "✖ ") + c0 + "\n" + msg))), mlp(5));
        why.addView(button("🎓 " + t("Teach a router protection setting", "علّمه إعداد حماية في الراوتر"), PURPLE, v -> {
            EditText nm = edit(t("Name of the setting", "اسم الإعداد"), t("Router ARP protection ON", "تفعيل حماية ARP بالراوتر"), false);
            new M7LFx.Dlg(this).setTitle(t("Name it", "سمّه")).setView(nm).setPositiveButton("OK", (d, w) ->
                M7LRouterLearn.learn(this, ar, "custom:" + nm.getText().toString().trim(), routerHost(), () -> show("shield"))).show();
        }), mlp(5));
        l.addView(why, mlp(8));
        ValueAnimator pulse = ValueAnimator.ofFloat(1f, attack ? 1.12f : on ? 1.06f : 1.02f);
        pulse.setDuration(attack ? 300 : 900); pulse.setRepeatMode(ValueAnimator.REVERSE); pulse.setRepeatCount(ValueAnimator.INFINITE);
        pulse.addUpdateListener(a -> { float sc = (float) a.getAnimatedValue(); orb.setScaleX(sc); orb.setScaleY(sc); });
        pulse.start();
        orb.setOnClickListener(v -> {
            if (!M7LNet.hasRoot()) { toast(t("Root is needed", "يحتاج روت")); return; }
            boolean nw = !c.optBoolean("home_on");
            put("home_on", nw);
            if (nw && !M7LNetMonitorService.running) M7LNetMonitorService.start(this);
            beep(ToneGenerator.TONE_PROP_ACK, 150);
            ui.postDelayed(() -> show("shield"), 600);
        });
        TextView hint = txt(t("Watches the IP ⇄ MAC of EVERY device in the house. If someone poisons them, you get an alarm and the real addresses are re-announced.",
            "يراقب IP ⇄ MAC لكل جهاز في البيت. إذا أحد سمّمهم يجيك إنذار ويرجّع العناوين الصحيحة للكل."), 11.5f, SUB, false);
        hint.setGravity(Gravity.CENTER);
        l.addView(hint);
        LinearLayout stc = card(CYAN);
        TextView stv = txt(on ? (t("Watching ", "يراقب ") + M7LNetMonitorService.homeWatched + t(" devices", " جهاز")) : t("Shield is off", "الحماية مطفية"), 12.5f, TXT, false);
        stc.addView(stv);
        l.addView(stc, mlp(10));

        String py = M7LNet.python();
        boolean fix = c.optBoolean("home_fix", true);
        l.addView(button((fix ? "🛠 " : "✖ ") + t("AUTO-REPAIR (re-announce real addresses): ", "إصلاح تلقائي (إرجاع العناوين الصحيحة): ") + (fix ? "ON" : "OFF")
            + (py.isEmpty() ? t("  – needs Python", "  – يحتاج Python") : ""), fix && !py.isEmpty() ? GREEN : SUB, v -> { put("home_fix", !fix); show("shield"); }), mlp(8));
        TextView out = txt("", 11, GREEN, false);
        l.addView(button(t("⚡ REPAIR NOW (whole house)", "⚡ إصلاح الحين (البيت كله)"), CYAN, v -> {
            if (busy) return;
            if (py.isEmpty()) { toast(t("Install Python first: Settings → Download basic tools", "ثبّت Python أول: الإعدادات ← تحميل الأدوات الأساسية")); return; }
            busy = true;
            out.setText(t("[>] checking every device ...\n", "[>] جاري فحص كل الأجهزة ...\n"));
            bg(() -> {
                M7LNet.ArpStatus st = M7LNet.arpCheck(this);
                if (st == null || st.expected.isEmpty()) { ui.post(() -> { busy = false; out.append(t("[x] learn the router MAC first (🧿 ARP tab)\n", "[x] تعلّم MAC الراوتر أول (تبويب 🧿 ARP)\n")); }); return; }
                M7LNet.HomeStatus h = M7LNet.homeCheck(this, st, true);
                String r = M7LNet.counterArp(st, h.pairs, 3);
                ui.post(() -> {
                    busy = false;
                    out.append("[*] " + h.watched + t(" devices in the ARP table\n", " جهاز في جدول ARP\n"));
                    for (String a : h.attacks) out.append("[!] " + a + "\n");
                    out.append(h.attacks.isEmpty() ? t("[✔] no attack found\n", "[✔] ما فيه هجوم\n") : "");
                    out.append("[✔] " + t("re-announced ", "تم إرجاع ") + h.pairs.size() + t(" devices + router  (", " جهاز + الراوتر  (") + r + ")\n");
                    beep(ToneGenerator.TONE_PROP_ACK, 150);
                });
            });
        }), mlp(8));
        l.addView(out, mlp(4));

        checklist(l);
    }

    // ================================================================== HARDENING CHECKLIST (tap = do it)
    void checklist(LinearLayout l) {
        header(l, t("ROUTER HARDENING – tap an item to fix it", "تقوية الراوتر – اضغط البند عشان تصلحه"));
        boolean hw = "huawei".equals(M7LNet.jload(M7LNet.ROUTER).optString("brand"));
        // key, title, how, action
        String[][] items = {
            {"wps", t("WPS OFF", "إطفاء WPS"), t("tap = turn WPS off on all networks", "اضغط = يطفي WPS في كل الشبكات")},
            {"aes", t("WPA2 + AES only", "WPA2 + AES بس"), t("tap = set WPA2 + AES on all networks", "اضغط = يحط WPA2 + AES في كل الشبكات")},
            {"pass", t("Strong Wi-Fi password (12+)", "باسورد واي فاي قوي (12+)"), t("tap = open Wi-Fi networks → change password", "اضغط = يفتح شبكات الواي فاي ← تغيير الباسورد")},
            {"admin", t("Change the admin password", "غيّر باسورد الإدارة"), t("tap = open router page → System Management → Account", "اضغط = يفتح صفحة الراوتر ← إدارة النظام ← الحساب")},
            {"guest", t("Guest network for visitors", "شبكة ضيوف للزوار"), t("tap = create a guest network", "اضغط = ينشئ شبكة ضيوف")},
            {"mac", t("Block strangers (MAC filter)", "حظر الغرباء (تصفية MAC)"), t("tap = open router page → Security → MAC Filtering", "اضغط = يفتح صفحة الراوتر ← الأمان ← تصفية MAC")},
            {"chan", t("Channel 1 / 6 / 11", "القناة 1 / 6 / 11"), t("tap = find the best channel (📶 tab)", "اضغط = يلقى أفضل قناة (تبويب 📶)")},
            {"upnp", t("UPnP off / no open ports", "UPnP مطفي / بدون منافذ مفتوحة"), t("tap = show & close UPnP ports", "اضغط = يعرض ويسكر منافذ UPnP")}};
        Map<String, TextView> marks = new HashMap<>();
        JSONObject c = M7LNet.cfg();
        for (String[] it : items) {
            LinearLayout cc = card(DIM);
            LinearLayout row = new LinearLayout(this);
            row.setGravity(Gravity.CENTER_VERTICAL);
            boolean done = c.optBoolean("chk_" + it[0]);
            TextView mk = txt(done ? "✔" : "…", 18, done ? GREEN : SUB, true);
            mk.setPadding(0, 0, dp(10), 0);
            marks.put(it[0], mk);
            row.addView(mk);
            LinearLayout tx = new LinearLayout(this);
            tx.setOrientation(LinearLayout.VERTICAL);
            tx.addView(txt(it[1], 13, TXT, true));
            tx.addView(txt(it[2], 10.5f, SUB, false));
            row.addView(tx, new LinearLayout.LayoutParams(0, -2, 1));
            row.addView(txt("›", 22, CYAN, true));
            cc.addView(row);
            cc.setOnClickListener(v -> { beep(ToneGenerator.TONE_PROP_BEEP, 40); fixItem(it[0], hw); });
            cc.setOnLongClickListener(v -> {
                boolean nw = !M7LNet.cfg().optBoolean("chk_" + it[0]);
                put("chk_" + it[0], nw);
                mk.setText(nw ? "✔" : "…"); mk.setTextColor(nw ? GREEN : SUB);
                toast(nw ? t("Marked as done", "تم التعليم كمنجز") : t("Unmarked", "تم إلغاء التعليم"));
                return true;
            });
            l.addView(cc, mlp(5));
        }
        l.addView(txt(t("✔ = OK   ✖ = needs fixing   … = check it yourself (long-press to mark done)", "✔ = سليم   ✖ = يحتاج إصلاح   … = تأكد بنفسك (ضغطة طويلة = تعليمه منجز)"), 10.5f, SUB, false), mlp(4));
        if (hw) l.addView(button(t("⚡ ONE-TAP: WPS OFF + WPA2-AES (all networks)", "⚡ بضغطة: إطفاء WPS + WPA2-AES (كل الشبكات)"), AMBER, v -> hardenAll(true, true)), mlp(8));
        // live status from the air / router
        bg(() -> {
            String bssid = M7LNet.currentBssid(this);
            String caps = ""; int ch = 0, freq = 0;
            for (M7LNet.Wifi w : M7LNet.wifiScan(this)) if (w.bssid.equalsIgnoreCase(bssid)) { caps = w.caps; ch = w.ch; freq = w.freq; }
            M7LNet.Igd g = M7LNet.igd(this);
            int maps = g.ctl == null ? 0 : M7LNet.upnpMappings(g).size();
            String fc = caps; int fch = ch, ff = freq;
            ui.post(() -> {
                if (!fc.isEmpty()) {
                    setMark(marks.get("wps"), !fc.contains("WPS"));
                    setMark(marks.get("aes"), fc.contains("CCMP") && !fc.contains("TKIP"));
                }
                if (fch > 0 && ff < 3000) setMark(marks.get("chan"), fch == 1 || fch == 6 || fch == 11);
                setMark(marks.get("upnp"), maps == 0);
            });
        });
    }

    void setMark(TextView mk, boolean ok) {
        if (mk == null) return;
        mk.setText(ok ? "✔" : "✖");
        mk.setTextColor(ok ? GREEN : RED);
        glow(mk, ok ? GREEN : RED);
    }

    boolean openWifiMgr = false, openCreate = false;

    void fixItem(String k, boolean hw) {
        switch (k) {
            case "wps": if (hw) hardenAll(true, false); else adminPage(); break;
            case "aes": if (hw) hardenAll(false, true); else adminPage(); break;
            case "pass": openWifiMgr = true; show("router"); break;
            case "guest": openWifiMgr = true; openCreate = true; show("router"); break;
            case "chan": show("wifi"); break;
            case "upnp": show("router"); toast(t("Tap: 🔌 UPnP – open ports", "اضغط: 🔌 UPnP – المنافذ المفتوحة")); break;
            default: adminPage();
        }
    }

    void adminPage() {
        String h = M7LNet.jload(M7LNet.ROUTER).optString("host", "192.168.100.1");
        try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("http://" + h + "/"))); } catch (Exception e) { toast("http://" + h); }
    }

    void hardenAll(boolean wps, boolean aes) {
        new M7LFx.Dlg(this).setTitle(t("Harden all Wi-Fi networks?", "تقوية كل شبكات الواي فاي؟"))
            .setMessage((wps ? t("• WPS will be turned off\n", "• بيطفي WPS\n") : "") + (aes ? t("• Security set to WPA2 + AES\n", "• بيخلي الحماية WPA2 + AES\n") : "")
                + t("Wi-Fi restarts for a few seconds; very old devices that only support TKIP may not reconnect.", "الواي فاي يعيد التشغيل كم ثانية، والأجهزة القديمة جداً اللي تدعم TKIP بس ممكن ما ترجع تتصل."))
            .setPositiveButton("OK", (d, w) -> { toast(t("Working ... (≈10 s)", "جاري التنفيذ ... (تقريباً 10 ثواني)")); bg(() -> {
                String[] e = new String[1];
                M7LNet.Router r = M7LNet.connect(e);
                StringBuilder sb = new StringBuilder();
                if (!(r instanceof M7LNet.HuaweiOnt)) sb.append(r == null ? routerErr(e[0]) : t("Only for Huawei ONT", "لراوترات هواوي بس"));
                else try {
                    for (M7LNet.HuaweiOnt.WlanNet n : ((M7LNet.HuaweiOnt) r).wlans()) {
                        try { ((M7LNet.HuaweiOnt) r).setWlan(n, null, null, null, wps ? Boolean.FALSE : null, aes); sb.append("✔ ").append(n.name).append(" (").append(n.band).append(")\n"); }
                        catch (Exception ex) { sb.append("✖ ").append(n.name).append(": ").append(ex.getMessage()).append('\n'); }
                    }
                } catch (Exception ex) { sb.append(ex.getMessage()); }
                if (sb.length() == 0) sb.append(t("No networks found", "ما لقيت شبكات"));
                ui.post(() -> new M7LFx.Dlg(this).setMessage(sb.toString()).setPositiveButton("OK", null).show());
            }); }).setNegativeButton(t("Cancel", "إلغاء"), null).show();
    }

    // ================================================================== ROUTER: Wi-Fi networks (Huawei)
    void wifiManager(LinearLayout out) {
        out.removeAllViews();
        out.addView(txt(t("[>] reading Wi-Fi networks from the router ...", "[>] جاري قراءة شبكات الواي فاي من الراوتر ..."), 12, CYAN, false));
        bg(() -> {
            String[] e = new String[1];
            M7LNet.Router r = M7LNet.connect(e);
            List<M7LNet.HuaweiOnt.WlanNet> ws = null; String err = null;
            if (r == null) err = routerErr(e[0]);
            else if (!(r instanceof M7LNet.HuaweiOnt)) err = t("Wi-Fi network manager is for Huawei ONT routers (like your HG8145V5)", "مدير الشبكات لراوترات هواوي ONT (مثل HG8145V5 حقك)");
            else try { ws = ((M7LNet.HuaweiOnt) r).wlans(); ((M7LNet.HuaweiOnt) r).fillNames(ws, M7LNet.wifiScan(this)); } catch (Exception ex) { err = ex.getMessage(); }
            List<M7LNet.HuaweiOnt.WlanNet> fw = ws; String fe = err; M7LNet.Router fr = r;
            String mySsid = M7LNet.ssid();
            ui.post(() -> {
                out.removeAllViews();
                if (fe != null) { out.addView(txt("[✖] " + fe, 12, RED, false)); return; }
                M7LNet.HuaweiOnt h = (M7LNet.HuaweiOnt) fr;
                for (M7LNet.HuaweiOnt.WlanNet w : fw) {
                    boolean mine = !mySsid.isEmpty() && mySsid.equals(w.name);
                    LinearLayout cc = card(mine ? GREEN : CYAN);
                    cc.addView(txt("📶 " + (w.name.isEmpty() ? t("Network ", "شبكة ") + w.idx + t(" (name hidden by router)", " (الراوتر ما أظهر الاسم)") : w.name) + (mine ? t("   ◀ you are on it", "   ◀ أنت متصل فيها") : ""), 14, mine ? GREEN : TXT, true));
                    cc.addView(txt((w.band.equals("5G") ? "5 GHz" : "2.4 GHz") + "   •   " + t("slot ", "خانة ") + w.idx + (w.idx == 1 || w.idx == 5 ? t("  •  main", "  •  أساسية") : t("  •  extra", "  •  إضافية")), 11, SUB, false));
                    if (w.name.isEmpty()) cc.addView(txt(t("Long-press to type its name (saved on this phone)", "ضغطة طويلة عشان تكتب اسمها (ينحفظ في جوالك)"), 10, AMBER, false));
                    cc.setOnLongClickListener(x -> {
                        EditText ed = edit(t("Name of this network", "اسم هذي الشبكة"), w.name, false);
                        new M7LFx.Dlg(this).setTitle(t("Label slot ", "تسمية الخانة ") + w.idx).setView(ed).setPositiveButton("OK", (d1, d2) -> {
                            M7LNet.HuaweiOnt.saveLabel(w.idx, ed.getText().toString().trim()); wifiManager(out);
                        }).setNegativeButton(t("Cancel", "إلغاء"), null).show();
                        return true;
                    });
                    cc.setOnClickListener(x -> wlanDialog(h, w, mine, out));
                    out.addView(cc, mlp(6));
                }
                out.addView(button(t("➕  CREATE NEW NETWORK (guest / extra)", "➕  إنشاء شبكة جديدة (ضيوف / إضافية)"), GREEN, x -> createWlanDialog(h, out)), mlp(8));
                out.addView(txt(t("Tap a network to rename it, change its password, hide it or delete it.", "اضغط على أي شبكة عشان تغير اسمها أو الباسورد أو تخفيها أو تحذفها."), 11, SUB, false), mlp(4));
                if (openCreate) { openCreate = false; createWlanDialog(h, out); }
            });
        });
    }

    void wlanDialog(M7LNet.HuaweiOnt h, M7LNet.HuaweiOnt.WlanNet w, boolean mine, LinearLayout out) {
        String[] acts = {t("✏ Rename", "✏ تغيير الاسم"), t("🔑 Change password", "🔑 تغيير الباسورد"), t("🙈 Hide network", "🙈 إخفاء الشبكة"),
            t("👁 Show network", "👁 إظهار الشبكة"), t("🛡 WPS off + WPA2-AES", "🛡 إطفاء WPS + WPA2-AES"), t("🗑 Delete network", "🗑 حذف الشبكة")};
        new M7LFx.Dlg(this).setTitle("📶 " + w.name + "  (" + w.band + ")").setItems(acts, (d, which) -> {
            if (which == 0 || which == 1) {
                EditText e = edit(which == 0 ? t("New name", "الاسم الجديد") : t("New password (8-63)", "الباسورد الجديد (8-63)"), which == 0 ? w.name : M7LNet.strongPassword(14), false);
                new M7LFx.Dlg(this).setTitle(acts[which]).setView(e).setPositiveButton("OK", (d2, w2) -> {
                    String val = e.getText().toString();
                    if (which == 1 && (val.length() < 8 || val.length() > 63)) { toast(t("8 to 63 characters", "من 8 إلى 63 حرف")); return; }
                    if (which == 0 && (val.isEmpty() || val.length() > 32)) { toast(t("1 to 32 characters", "من 1 إلى 32 حرف")); return; }
                    routerAction(mine, () -> h.setWlan(w, which == 0 ? val : null, which == 1 ? val : null, null, null, false), out);
                }).setNegativeButton(t("Cancel", "إلغاء"), null).show();
            } else if (which == 2 || which == 3) routerAction(mine, () -> h.setWlan(w, null, null, which == 2, null, false), out);
            else if (which == 4) routerAction(mine, () -> h.setWlan(w, null, null, null, false, true), out);
            else {
                boolean main = w.idx == 1 || w.idx == 5;
                new M7LFx.Dlg(this).setTitle(t("Delete ", "حذف ") + w.name + "?")
                    .setMessage(main ? t("⚠ This is a MAIN network. Devices on it will disconnect.", "⚠ هذي شبكة أساسية. الأجهزة اللي عليها بتنفصل.") : t("Devices on this network will disconnect.", "الأجهزة اللي على هذي الشبكة بتنفصل."))
                    .setPositiveButton(t("Delete", "حذف"), (d2, w2) -> routerAction(mine, () -> h.deleteWlan(w), out))
                    .setNegativeButton(t("Cancel", "إلغاء"), null).show();
            }
        }).show();
    }

    interface RouterJob { void run() throws Exception; }

    void routerAction(boolean mine, RouterJob job, LinearLayout out) {
        if (mine) toast(t("Your phone is on this network – it may disconnect for a few seconds", "جوالك متصل بهذي الشبكة – ممكن ينفصل كم ثانية"));
        bg(() -> {
            String msg;
            try { job.run(); msg = t("✔ Sent to the router – re-reading ...", "✔ تم الإرسال للراوتر – جاري التحقق ..."); }
            catch (Exception ex) { msg = "✖ " + ex.getMessage(); }
            String fm = msg;
            ui.post(() -> { toast(fm); ui.postDelayed(() -> wifiManager(out), 3500); });
        });
    }

    void createWlanDialog(M7LNet.HuaweiOnt h, LinearLayout out) {
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setPadding(dp(16), dp(8), dp(16), 0);
        EditText name = edit(t("Network name", "اسم الشبكة"), "GUEST_WiFi", false);
        EditText pass = edit(t("Password (8-63)", "الباسورد (8-63)"), M7LNet.strongPassword(14), false);
        l.addView(name, mlp(4)); l.addView(pass, mlp(6));
        final boolean[] five = {false};
        TextView band = txt(t("Band: 2.4 GHz (tap to change)", "النطاق: 2.4 GHz (اضغط للتغيير)"), 13, CYAN, true);
        band.setPadding(0, dp(10), 0, dp(4));
        band.setOnClickListener(v -> { five[0] = !five[0]; band.setText(five[0] ? t("Band: 5 GHz (tap to change)", "النطاق: 5 GHz (اضغط للتغيير)") : t("Band: 2.4 GHz (tap to change)", "النطاق: 2.4 GHz (اضغط للتغيير)")); });
        l.addView(band);
        l.addView(txt(t("Security: WPA2 + AES • WPS off", "الحماية: WPA2 + AES • WPS مطفي"), 11, SUB, false));
        new M7LFx.Dlg(this).setTitle(t("➕ Create network", "➕ إنشاء شبكة")).setView(l).setPositiveButton(t("Create", "إنشاء"), (d, w) -> {
            String n = name.getText().toString().trim(), p = pass.getText().toString();
            if (n.isEmpty() || n.length() > 32 || p.length() < 8 || p.length() > 63) { toast(t("Name 1-32, password 8-63 characters", "الاسم 1-32 والباسورد 8-63 حرف")); return; }
            out.removeAllViews();
            out.addView(txt(t("[>] creating network ... (tries several router formats, up to ~40 s)", "[>] جاري إنشاء الشبكة ... (يجرب أكثر من صيغة للراوتر، لين 40 ثانية)"), 12, CYAN, false));
            bg(() -> {
                String msg;
                if (false && M7LRouterLearn.has("create_wlan")) {
                    Map<String, String> vv = new HashMap<>();
                    vv.put("name", n); vv.put("psk", p);
                    ui.post(() -> M7LRouterLearn.run(this, ar, "create_wlan", vv, (ok, m2) -> {
                        new M7LFx.Dlg(this).setMessage((ok ? t("✔ Sent to the router – the network appears in 10-30 s.\n", "✔ انرسل للراوتر – الشبكة تطلع خلال 10-30 ثانية.\n") : "✖ ") + m2).setPositiveButton("OK", null).show();
                        ui.postDelayed(() -> wifiManager(out), 8000);
                    }));
                    return;
                }
                try { M7LNet.HuaweiOnt.WlanNet nw = h.createWlan(n, p, five[0]); msg = t("✔ Created ", "✔ تم إنشاء ") + n + "  (SSID " + nw.idx + ")\n" + t("Password: ", "الباسورد: ") + p; }
                catch (Exception ex) {
                    String log = M7LNet.HuaweiOnt.CREATE_LOG.toString().trim();
                    String f = M7LNet.saveTrace("create network\nERROR: " + ex + "\n" + log);
                    msg = "✖ " + t("The router did not create the network:\n", "الراوتر ما أنشأ الشبكة:\n") + ex.getMessage() + (f != null ? "\n📄 " + f : "")
                        + (log.isEmpty() ? "" : "\n\n" + t("Router reply:\n", "رد الراوتر:\n") + (log.length() > 500 ? log.substring(0, 500) : log));
                }
                String fm = msg;
                ui.post(() -> { errDialog(fm); wifiManager(out); });
            });
        }).setNegativeButton(t("Cancel", "إلغاء"), null).show();
    }

    void routerInspector() {
        toast(t("Reading router page structure ...", "جاري قراءة هيكل صفحات الراوتر ..."));
        bg(() -> {
            String[] e = new String[1];
            M7LNet.Router r = M7LNet.connect(e);
            String msg;
            if (!(r instanceof M7LNet.HuaweiOnt)) msg = r == null ? routerErr(e[0]) : t("Only for Huawei ONT", "لراوترات هواوي بس");
            else {
                String rep = ((M7LNet.HuaweiOnt) r).inspect();
                java.io.File f = new java.io.File(M7LNet.DIR, "router_inspect.txt");
                M7LNet.write(f, rep, false);
                M7LNet.su("mkdir -p '/sdcard/Download/M7L TERMUX'; cp " + f.getAbsolutePath() + " '/sdcard/Download/M7L TERMUX/router_inspect.txt'; chmod 666 '/sdcard/Download/M7L TERMUX/router_inspect.txt'", 10);
                msg = t("✔ Saved: Download/M7L TERMUX/router_inspect.txt\nIt has only page names & settings names (no passwords). Send it to M7L if a Wi-Fi feature fails.",
                    "✔ انحفظ: Download/M7L TERMUX/router_inspect.txt\nفيه بس أسماء الصفحات والإعدادات (بدون باسوردات). ارسله إذا ميزة من ميزات الواي فاي ما اشتغلت.");
            }
            String fm = msg;
            ui.post(() -> new M7LFx.Dlg(this).setMessage(fm).setPositiveButton("OK", null).show());
        });
    }

    void put(String k, Object v) {
        JSONObject c = M7LNet.cfg();
        try { c.put(k, v); } catch (Exception ignored) {}
        M7LNet.jsave(M7LNet.CFG, c);
    }

    View stepper(String label, String key, int val, int min, int max) {
        LinearLayout r = card(DIM);
        r.setOrientation(LinearLayout.HORIZONTAL);
        r.setGravity(Gravity.CENTER_VERTICAL);
        r.addView(txt(label, 12, TXT, false), new LinearLayout.LayoutParams(0, -2, 1));
        TextView vv = txt("" + val, 16, GREEN, true);
        vv.setGravity(Gravity.CENTER);
        int step = max > 100 ? 10 : 1;
        TextView minus = txt("  −  ", 18, CYAN, true), plus = txt("  +  ", 18, CYAN, true);
        minus.setOnClickListener(v -> { int x = Math.max(min, Integer.parseInt(vv.getText().toString()) - step); vv.setText("" + x); put(key, x); });
        plus.setOnClickListener(v -> { int x = Math.min(max, Integer.parseInt(vv.getText().toString()) + step); vv.setText("" + x); put(key, x); });
        r.addView(minus); r.addView(vv, new LinearLayout.LayoutParams(dp(54), -2)); r.addView(plus);
        return r;
    }

    // ================================================================== HISTORY
    void pageHistory(String mode) {
        LinearLayout l = scrollPage();
        LinearLayout seg = new LinearLayout(this);
        String[][] m = {{"events", t("EVENTS", "الأحداث")}, {"time", t("TIME ONLINE", "مدة الاتصال")}, {"outages", t("OUTAGES", "الانقطاعات")}};
        for (String[] x : m) {
            boolean sel = x[0].equals(mode);
            TextView b = txt(x[1], 12, sel ? BG : SUB, true);
            b.setGravity(Gravity.CENTER); b.setPadding(dp(4), dp(9), dp(4), dp(9));
            b.setBackground(sel ? box(CYAN, CYAN, 8) : box(Color.TRANSPARENT, DIM, 8));
            b.setOnClickListener(v -> pageHistory(x[0]));
            LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, -2, 1); p.setMargins(dp(3), dp(4), dp(3), dp(8));
            seg.addView(b, p);
        }
        l.addView(seg);
        JSONObject db = M7LNet.db();
        SimpleDateFormat f = new SimpleDateFormat("MM-dd HH:mm", Locale.ROOT);
        if (mode.equals("outages")) {
            String[] rows = M7LNet.read(M7LNet.OUTAGES).trim().split("\n");
            long tot = 0, week = 0; int n = 0;
            List<String> out = new ArrayList<>();
            for (String r : rows) {
                String[] p = r.split("\t");
                if (p.length < 2) continue;
                long a = Long.parseLong(p[0]), b = Long.parseLong(p[1]); n++; tot += b - a;
                if (a > M7LNet.now() - 7 * 86400) week += b - a;
                out.add("✖ " + f.format(new Date(a * 1000)) + "   " + (b - a) / 60 + "m " + (b - a) % 60 + "s");
            }
            LinearLayout c = card(n > 0 ? RED : GREEN);
            c.addView(txt(t("OUTAGES: ", "الانقطاعات: ") + n + "\n" + t("TOTAL DOWN: ", "مجموع الانقطاع: ") + tot / 60 + t(" min", " دقيقة") + "\n" + t("LAST 7 DAYS: ", "آخر 7 أيام: ") + week / 60 + t(" min", " دقيقة"), 14, n > 0 ? RED : GREEN, true));
            l.addView(c);
            Collections.reverse(out);
            for (String s : out.subList(0, Math.min(60, out.size()))) l.addView(txt(s, 12, RED, false), mlp(4));
            if (n == 0) l.addView(txt(M7LNetMonitorService.running ? t("No outages recorded ✔", "ما فيه انقطاعات ✔") : t("Start the SHIELD to record outages", "شغّل الدرع عشان تتسجل الانقطاعات"), 12, SUB, false), mlp(8));
            l.addView(button(t("CLEAR", "مسح"), SUB, v -> { M7LNet.write(M7LNet.OUTAGES, "", false); pageHistory(mode); }), mlp(14));
            return;
        }
        String[] lines = M7LNet.read(M7LNet.EVENTS).trim().split("\n");
        if (mode.equals("events")) {
            int shown = 0;
            for (int i = lines.length - 1; i >= 0 && shown < 80; i--) {
                String[] p = lines[i].split("\t", -1);
                if (p.length < 4) continue;
                shown++;
                JSONObject k = db.optJSONObject(p[2]);
                String nm = k != null && !k.optString("name").isEmpty() ? k.optString("name") : p.length > 4 && !p[4].isEmpty() ? p[4] : p[2];
                int col = p[1].equals("join") ? GREEN : p[1].equals("leave") ? SUB : RED;
                String ev = p[1].equals("join") ? t("JOIN ", "دخل  ") : p[1].equals("leave") ? t("LEAVE", "طلع  ") : t("NEW⚠ ", "جديد⚠");
                l.addView(txt(f.format(new Date(Long.parseLong(p[0]) * 1000)) + "  " + ev + "  " + nm + (p[3].isEmpty() ? "" : "  " + p[3]), 11.5f, col, false), mlp(3));
            }
            if (shown == 0) l.addView(txt(t("No events yet – start the SHIELD", "ما فيه أحداث – شغّل الدرع"), 12, SUB, false));
            l.addView(button(t("CLEAR", "مسح"), SUB, v -> { M7LNet.write(M7LNet.EVENTS, "", false); pageHistory(mode); }), mlp(14));
        } else {
            long day0 = M7LNet.now() - (M7LNet.now() + 4 * 3600) % 86400;
            Map<String, Long> on = new HashMap<>(), tot = new HashMap<>();
            for (String ln : lines) {
                String[] p = ln.split("\t", -1);
                if (p.length < 3) continue;
                long tt = Long.parseLong(p[0]);
                if (tt < day0 - 86400) continue;
                if (p[1].equals("join") || p[1].equals("new")) { if (!on.containsKey(p[2])) on.put(p[2], Math.max(tt, day0)); }
                else if (p[1].equals("leave") && on.containsKey(p[2])) { tot.put(p[2], (tot.containsKey(p[2]) ? tot.get(p[2]) : 0) + Math.max(0, tt - on.remove(p[2]))); }
            }
            for (Map.Entry<String, Long> e : on.entrySet()) tot.put(e.getKey(), (tot.containsKey(e.getKey()) ? tot.get(e.getKey()) : 0) + M7LNet.now() - e.getValue());
            List<Map.Entry<String, Long>> ls = new ArrayList<>(tot.entrySet());
            Collections.sort(ls, (a, b) -> Long.compare(b.getValue(), a.getValue()));
            long mx = ls.isEmpty() ? 1 : Math.max(1, ls.get(0).getValue());
            for (Map.Entry<String, Long> e : ls) {
                JSONObject k = db.optJSONObject(e.getKey());
                String nm = k != null && !k.optString("name").isEmpty() ? k.optString("name") : k != null && !k.optString("host").isEmpty() ? k.optString("host") : e.getKey();
                LinearLayout c = card(DIM);
                c.addView(txt(nm + "   " + String.format(Locale.ROOT, "%.1f h", e.getValue() / 3600f), 12, TXT, true));
                BarView b = new BarView(this); b.set(e.getValue() / (float) mx);
                c.addView(b, new LinearLayout.LayoutParams(-1, dp(6)) {{ setMargins(0, dp(6), 0, 0); }});
                l.addView(c, mlp(6));
            }
            if (ls.isEmpty()) l.addView(txt(t("No data yet – start the SHIELD", "ما فيه بيانات – شغّل الدرع"), 12, SUB, false));
        }
    }

    // ================================================================== SPEED
    void pageSpeed() {
        LinearLayout l = scrollPage();
        GaugeView gauge = new GaugeView(this);
        int w = getResources().getDisplayMetrics().widthPixels - dp(24);
        l.addView(gauge, new LinearLayout.LayoutParams(-1, (int) (w * 0.72f)));
        LinearLayout tiles = new LinearLayout(this);
        TextView[] v = new TextView[3];
        String[] names = {"PING ms", "DOWN Mbps", "UP Mbps"};
        int[] cols = {CYAN, GREEN, AMBER};
        for (int i = 0; i < 3; i++) {
            LinearLayout c = card(cols[i]);
            c.setGravity(Gravity.CENTER);
            c.addView(txt(names[i], 10, SUB, true));
            v[i] = txt("--", 20, cols[i], true);
            glow(v[i], cols[i]);
            c.addView(v[i]);
            LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, -2, 1); p.setMargins(dp(3), 0, dp(3), 0);
            tiles.addView(c, p);
        }
        l.addView(tiles, mlp(6));
        l.addView(button(t("⚡  START SPEED TEST", "⚡  ابدأ اختبار السرعة"), GREEN, x -> {
            if (busy) return;
            busy = true;
            gauge.label = "PING";
            bg(() -> {
                double[] r = M7LNet.speedTest((ph, val) -> ui.post(() -> {
                    if (ph.equals("ping")) { v[0].setText(String.format(Locale.ROOT, "%.0f", val)); gauge.label = "PING"; }
                    if (ph.equals("down")) { v[1].setText(String.format(Locale.ROOT, "%.1f", val)); gauge.label = "DOWNLOAD"; gauge.setValue((float) val); gauge.color = GREEN; }
                    if (ph.equals("up")) { v[2].setText(String.format(Locale.ROOT, "%.1f", val)); gauge.label = "UPLOAD"; gauge.setValue((float) val); gauge.color = AMBER; }
                }));
                ui.post(() -> { busy = false; gauge.label = "DONE"; gauge.setValue((float) r[1]); gauge.color = GREEN; beep(ToneGenerator.TONE_PROP_ACK, 200); if (current.equals("speed")) ui.postDelayed(this::pageSpeed, 2500); });
            });
        }), mlp(10));
        header(l, t("DOWNLOAD HISTORY (Mbps)", "سجل سرعة التحميل (Mbps)"));
        String[] rows = M7LNet.read(M7LNet.SPEEDS).trim().split("\n");
        List<Float> vals = new ArrayList<>(); List<String> labs = new ArrayList<>();
        SimpleDateFormat f = new SimpleDateFormat("dd HH:mm", Locale.ROOT);
        for (int i = Math.max(0, rows.length - 14); i < rows.length; i++) {
            String[] p = rows[i].split(",");
            if (p.length < 2) continue;
            try { vals.add(Float.parseFloat(p[1])); labs.add(f.format(new Date(Long.parseLong(p[0]) * 1000))); } catch (Exception ignored) {}
        }
        if (vals.isEmpty()) l.addView(txt(t("No history yet", "ما فيه سجل"), 12, SUB, false));
        else { ChartView ch = new ChartView(this, vals, labs, GREEN, -1); l.addView(ch, new LinearLayout.LayoutParams(-1, dp(190))); }
    }

    // ================================================================== WIFI
    void pageWifi() {
        LinearLayout l = scrollPage();
        header(l, t("MY WI-FI NETWORKS (router)", "شبكاتي (من الراوتر)"));
        LinearLayout myNets = new LinearLayout(this);
        myNets.setOrientation(LinearLayout.VERTICAL);
        l.addView(myNets);
        if ("huawei".equals(M7LNet.jload(M7LNet.ROUTER).optString("brand"))) wifiManager(myNets);
        else myNets.addView(button(t("📶 LOAD MY NETWORKS", "📶 اعرض شبكاتي"), PURPLE, v -> wifiManager(myNets)), mlp(4));
        header(l, t("NETWORKS AROUND YOU & BEST CHANNEL", "الشبكات حولك وأفضل قناة"));
        if (Build.VERSION.SDK_INT >= 23 && checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) != PackageManager.PERMISSION_GRANTED)
            requestPermissions(new String[]{Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION}, 6);
        TextView st = txt(t("Scan the air for Wi-Fi networks and find the least crowded channel for your router.", "افحص الشبكات اللي حولك ولقى أقل قناة زحمة لراوترك."), 12, SUB, false);
        l.addView(st);
        LinearLayout res = new LinearLayout(this);
        res.setOrientation(LinearLayout.VERTICAL);
        l.addView(button(t("📶  SCAN THE AIR", "📶  افحص الجو"), CYAN, v -> {
            if (busy) return;
            busy = true;
            st.setText(t("[>] scanning radio spectrum ...", "[>] جاري فحص الترددات ..."));
            bg(() -> {
                List<M7LNet.Wifi> ws = M7LNet.wifiScan(this);
                String mine = M7LNet.currentBssid(this);
                ui.post(() -> { busy = false; wifiResults(res, ws, mine); st.setText(ws.size() + t(" networks found", " شبكة")); });
            });
        }), mlp(8));
        l.addView(res);
    }

    void wifiResults(LinearLayout res, List<M7LNet.Wifi> ws, String mine) {
        res.removeAllViews();
        if (ws.isEmpty()) { res.addView(txt(t("Nothing found – turn on location & allow the permission (or root)", "ما لقيت شي – شغّل الموقع واسمح بالصلاحية (أو الروت)"), 12, AMBER, false)); return; }
        int[][] bands = {{1, 13}, {36, 165}};
        String[] bn = {"2.4 GHz", "5 GHz"};
        for (int bi = 0; bi < 2; bi++) {
            List<Integer> chs = new ArrayList<>();
            if (bi == 0) for (int c = 1; c <= 13; c++) chs.add(c);
            else for (int c : new int[]{36, 40, 44, 48, 52, 56, 60, 64, 100, 104, 108, 112, 116, 132, 136, 140, 149, 153, 157, 161, 165}) chs.add(c);
            Map<Integer, Float> load = new HashMap<>();
            int cnt = 0;
            for (M7LNet.Wifi w : ws) {
                if ((bi == 0) != (w.freq < 3000)) continue;
                cnt++;
                float wt = Math.max(0.1f, (w.rssi + 100) / 40f);
                for (int d = (bi == 0 ? -2 : 0); d <= (bi == 0 ? 2 : 0); d++) {
                    int c = w.ch + d;
                    load.put(c, (load.containsKey(c) ? load.get(c) : 0) + wt * (d == 0 ? 1f : .5f));
                }
            }
            if (cnt == 0) continue;
            int[] cand = bi == 0 ? new int[]{1, 6, 11} : new int[]{36, 40, 44, 48, 149, 153, 157, 161};
            int best = cand[0];
            for (int c : cand) if ((load.containsKey(c) ? load.get(c) : 0) < (load.containsKey(best) ? load.get(best) : 0)) best = c;
            header(res, bn[bi] + "  (" + cnt + ")   " + t("BEST CHANNEL → ", "أفضل قناة ← ") + best);
            List<Float> vals = new ArrayList<>(); List<String> labs = new ArrayList<>();
            int bestIdx = -1;
            for (int c : chs) { vals.add(load.containsKey(c) ? load.get(c) : 0f); labs.add("" + c); if (c == best) bestIdx = labs.size() - 1; }
            res.addView(new ChartView(this, vals, labs, CYAN, bestIdx), new LinearLayout.LayoutParams(-1, dp(160)));
        }
        header(res, t("NETWORKS AROUND YOU", "الشبكات اللي حولك"));
        Collections.sort(ws, (a, b) -> b.rssi - a.rssi);
        for (M7LNet.Wifi w : ws.subList(0, Math.min(25, ws.size()))) {
            boolean me = w.bssid.equalsIgnoreCase(mine);
            boolean open = !w.caps.matches(".*(WPA|WEP|SAE).*"), wps = w.caps.contains("WPS");
            String warn = (open ? t("  ⚠OPEN", "  ⚠مفتوحة") : "") + (wps ? "  ⚠WPS" : "");
            TextView tv = txt(String.format(Locale.ROOT, "%4d dBm  ch%-3d %s%s%s", w.rssi, w.ch, w.ssid.isEmpty() ? "(hidden)" : w.ssid, me ? t("  ◀ YOU", "  ◀ شبكتك") : "", warn), 11.5f,
                me ? GREEN : open || wps ? AMBER : TXT, me);
            res.addView(tv, mlp(3));
        }
    }

    // ================================================================== AUDIT
    void pageAudit() {
        LinearLayout l = scrollPage();
        RingView ring = new RingView(this);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(dp(200), dp(200));
        lp.gravity = Gravity.CENTER_HORIZONTAL; lp.setMargins(0, dp(10), 0, dp(6));
        l.addView(ring, lp);
        LinearLayout items = new LinearLayout(this);
        items.setOrientation(LinearLayout.VERTICAL);
        l.addView(button(t("🔒  RUN SECURITY AUDIT", "🔒  ابدأ فحص الأمان"), GREEN, v -> {
            if (busy) return;
            busy = true;
            items.removeAllViews();
            ring.scanning = true; ring.invalidate();
            bg(() -> {
                int score = M7LNet.audit(this, (ok, text, pen) -> ui.post(() -> {
                    TextView tv = txt((ok ? "[✔] " : "[✖] ") + text + (pen > 0 ? "   −" + pen : ""), 12, ok ? GREEN : RED, !ok);
                    items.addView(tv, mlp(5));
                    tv.setAlpha(0f); tv.animate().alpha(1f).setDuration(300).start();
                    beep(ok ? ToneGenerator.TONE_PROP_BEEP : ToneGenerator.TONE_PROP_NACK, 60);
                }), ar);
                ui.post(() -> { busy = false; ring.scanning = false; ring.animateTo(score); beep(score >= 80 ? ToneGenerator.TONE_PROP_ACK : ToneGenerator.TONE_CDMA_ALERT_CALL_GUARD, 300); });
            });
        }), mlp(6));
        l.addView(items);
    }

    // ================================================================== ROUTER
    String routerSub = "main";
    TextView devBtn;

    LinearLayout vbox() { LinearLayout v = new LinearLayout(this); v.setOrientation(LinearLayout.VERTICAL); return v; }

    /** Devices in the router's MAC filter, each with "unblock". */
    void blockedList(LinearLayout out) {
        out.removeAllViews();
        out.addView(txt(t("[>] reading the router block list ...", "[>] جاري قراءة قائمة الحظر ..."), 12, CYAN, false));
        bg(() -> {
            String[] e = new String[1];
            M7LNet.Router r = M7LNet.connect(e);
            List<String[]> list = new ArrayList<>(); String err = null;
            if (!(r instanceof M7LNet.HuaweiOnt)) err = r == null ? routerErr(e[0]) : t("Only for Huawei ONT for now", "لراوترات هواوي بس للحين");
            else try { list = ((M7LNet.HuaweiOnt) r).blockedAll(); } catch (Exception ex) { err = ex.getMessage(); }
            List<String[]> fl = list; String fe = err;
            ui.post(() -> {
                out.removeAllViews();
                if (fe != null) { out.addView(txt("[✖] " + fe, 12, RED, false)); return; }
                header(out, t("⛔ BLOCKED (", "⛔ المحظورين (") + fl.size() + ")");
                if (fl.isEmpty()) out.addView(txt(t("Nobody is blocked", "ما فيه أحد محظور"), 12, SUB, false));
                for (String[] b : fl) {
                    LinearLayout c = card(RED);
                    c.addView(txt("⛔ " + b[1] + (b[2].isEmpty() || b[2].equals("--") ? "" : "   " + b[2]) + "   " + M7LNet.vendor(b[1]), 13, TXT, true));
                    c.addView(button(t("✔ UNBLOCK", "✔ فك الحظر"), GREEN, v -> bg(() -> {
                        String[] e2 = new String[1];
                        M7LNet.Router r2 = M7LNet.connect(e2);
                        String msg;
                        try { if (r2 == null) throw new Exception(routerErr(e2[0])); r2.block(b[1], false); msg = t("✔ Unblocked ", "✔ تم فك حظر ") + b[1]; }
                        catch (Exception ex) { String f = M7LNet.saveTrace("unblock\nERROR: " + ex); msg = "✖ " + ex.getMessage() + (f != null ? "\n📄 " + f : ""); }
                        String fm = msg;
                        ui.post(() -> { errDialog(fm); blockedList(out); });
                    })), mlp(6));
                    out.addView(c, mlp(6));
                }
            });
        });
    }

    void pageRouter() {
        LinearLayout l = scrollPage();
        // sub-tabs so the page is not one long list
        LinearLayout seg = new LinearLayout(this);
        String[][] tabsR = {{"main", t("🌐 ROUTER", "🌐 الراوتر")}, {"nets", t("📶 NETWORKS", "📶 الشبكات")}, {"users", t("👥 USERS", "👥 المستخدمين")},
            {"ads", t("🛡 ADS", "🛡 الإعلانات")}, {"adv", t("⚙ MORE", "⚙ متقدم")}};
        HorizontalScrollView segS = new HorizontalScrollView(this);
        segS.setHorizontalScrollBarEnabled(false);
        for (String[] x : tabsR) {
            boolean sel = x[0].equals(routerSub);
            TextView tv = txt(x[1], 12, sel ? BG : GREEN, true);
            tv.setGravity(Gravity.CENTER);
            tv.setPadding(dp(14), dp(9), dp(14), dp(9));
            tv.setBackground(box(sel ? GREEN : PANEL, GREEN, 18));
            tv.setOnClickListener(v -> { routerSub = x[0]; show("router"); });
            LinearLayout.LayoutParams lp0 = new LinearLayout.LayoutParams(-2, -2);
            lp0.setMargins(0, 0, dp(6), 0);
            seg.addView(tv, lp0);
        }
        segS.addView(seg);
        l.addView(segS, mlp(8));
        LinearLayout secMain = vbox(), secNets = vbox(), secUsers = vbox(), secAds = vbox(), secAdv = vbox();
        JSONObject c = M7LNet.jload(M7LNet.ROUTER);
        LinearLayout info = card(CYAN);
        TextView it = txt(routerInfo(c), 12.5f, TXT, false);
        info.addView(it);
        secMain.addView(info);
        secMain.addView(button(t("🔎  DETECT MY ROUTER", "🔎  اكتشف راوتري"), CYAN, v -> {
            if (busy) return;
            busy = true;
            it.setText(t("[>] fingerprinting gateway ...", "[>] جاري التعرف على الراوتر ..."));
            bg(() -> {
                M7LNet.NetInfo n = M7LNet.myNet(this);
                String gw = n == null ? "192.168.1.1" : n.gw;
                String[] bm = M7LNet.detect(this, gw);
                JSONObject cc = M7LNet.jload(M7LNet.ROUTER);
                try { if (!gw.equals(cc.optString("host")) || !bm[0].equals(cc.optString("brand"))) { cc.put("host", gw); cc.put("brand", bm[0]); } cc.put("model", bm[1]); } catch (Exception ignored) {}
                M7LNet.jsave(M7LNet.ROUTER, cc);
                ui.post(() -> { busy = false; it.setText(routerInfo(cc)); beep(ToneGenerator.TONE_PROP_ACK, 150); });
            });
        }), mlp(8));
        LinearLayout wifiOut = new LinearLayout(this);
        wifiOut.setOrientation(LinearLayout.VERTICAL);
        secNets.addView(button(t("📶  MY WI-FI NETWORKS: add • delete • password", "📶  شبكاتي: إضافة • حذف • تغيير الباسورد"), PURPLE, v -> wifiManager(wifiOut)), mlp(8));
        secNets.addView(wifiOut, mlp(4));
        if (openWifiMgr) {
            openWifiMgr = false;
            wifiManager(wifiOut);
        }
        header(secMain, t("ROUTER LOGIN (stored only on this phone)", "دخول الراوتر (ينحفظ في جوالك بس)"));
        EditText user = edit(t("Admin user", "يوزر الإدارة"), c.optString("user"), false);
        EditText pass = edit(t("Admin password", "باسورد الإدارة"), c.optString("pw"), true);
        secMain.addView(user, mlp(4)); secMain.addView(pass, mlp(6));
        LinearLayout row = new LinearLayout(this);
        row.addView(button(t("💾 SAVE", "💾 حفظ"), GREEN, v -> {
            JSONObject cc = M7LNet.jload(M7LNet.ROUTER);
            try { cc.put("user", user.getText().toString().trim()); cc.put("pw", pass.getText().toString()); } catch (Exception ignored) {}
            M7LNet.jsave(M7LNet.ROUTER, cc);
            toast(t("Saved", "تم الحفظ"));
        }), new LinearLayout.LayoutParams(0, -2, 1));
        row.addView(new View(this), new LinearLayout.LayoutParams(dp(8), 1));
        row.addView(button(t("🧪 TEST", "🧪 تجربة"), CYAN, v -> bg(() -> {
            String[] e = new String[1];
            M7LNet.Router r = M7LNet.connect(e);
            ui.post(() -> toast(r != null ? "✔ " + r.name() + t(" – login OK", " – الدخول ناجح") : routerErr(e[0])));
        })), new LinearLayout.LayoutParams(0, -2, 1));
        secMain.addView(row, mlp(4));
        secMain.addView(button(t("🧭 CHOOSE ROUTER TYPE BY HAND", "🧭 اختر نوع الراوتر يدوي"), SUB, v -> {
            String[] keys = {"openwrt", "mikrotik", "asus", "fritz", "ddwrt", "huawei"};
            String[] names = new String[keys.length];
            for (int i = 0; i < keys.length; i++) names[i] = M7LNet.driver(keys[i]).name();
            new M7LFx.Dlg(this).setItems(names, (d, w) -> {
                JSONObject cc = M7LNet.jload(M7LNet.ROUTER);
                try { cc.put("brand", keys[w]); if (!cc.has("host")) { M7LNet.NetInfo n = M7LNet.myNet(this); cc.put("host", n == null ? "192.168.1.1" : n.gw); } } catch (Exception ignored) {}
                M7LNet.jsave(M7LNet.ROUTER, cc); it.setText(routerInfo(cc));
            }).show();
        }), mlp(8));
        header(secUsers, t("CONNECTED DEVICES", "الأجهزة المتصلة"));
        LinearLayout out = new LinearLayout(this);
        out.setOrientation(LinearLayout.VERTICAL);
        devBtn = button(t("🔄  REFRESH CONNECTED DEVICES", "🔄  تحديث الأجهزة المتصلة"), GREEN, v -> bg(() -> {
            String[] e = new String[1];
            M7LNet.Router r = M7LNet.connect(e);
            List<M7LNet.Device> cl = null; String err = null;
            if (r == null) err = routerErr(e[0]);
            else try { cl = r.clients(); } catch (Exception ex) { err = ex.getMessage(); }
            List<M7LNet.Device> fc = cl; String fe = err;
            ui.post(() -> {
                out.removeAllViews();
                if (fe != null) { out.addView(txt("[✖] " + fe, 12, RED, false)); return; }
                JSONObject db = M7LNet.db();
                boolean anyOnline = false;
                for (M7LNet.Device d : fc) if (d.online) anyOnline = true;
                long now = M7LNet.now();
                List<M7LNet.Device> on = new ArrayList<>(), off = new ArrayList<>();
                for (M7LNet.Device d : fc) {
                    if (!anyOnline) d.online = true;
                    JSONObject k = db.optJSONObject(d.mac);
                    if (k != null) { d.name = k.optString("name"); d.trusted = k.optBoolean("trusted"); d.last = k.optLong("last"); d.first = k.optLong("first"); }
                    d.vendor = M7LNet.vendor(d.mac);
                    if (d.online) {
                        M7LNet.setDevice(d.mac, "last", now);
                        if (!d.ip.isEmpty()) M7LNet.setDevice(d.mac, "ip", d.ip);
                        if (!d.host.isEmpty()) M7LNet.setDevice(d.mac, "host", d.host);
                        if (d.first == 0) M7LNet.setDevice(d.mac, "first", now);
                        on.add(d);
                    } else off.add(d);
                }
                Collections.sort(off, (x1, x2) -> Long.compare(x2.last, x1.last));
                SimpleDateFormat sf = new SimpleDateFormat("yyyy-MM-dd  HH:mm", Locale.ROOT);
                out.addView(wanCard(), mlp(6));
                header(out, t("🟢 ONLINE NOW (", "🟢 متصلين الحين (") + on.size() + ")");
                for (M7LNet.Device d : on) {
                    View cv = deviceCard(d);
                    ((TextView) ((LinearLayout) ((LinearLayout) cv).getChildAt(1)).getChildAt(1)).append("\n🏠 " + t("Local IP: ", "IP المحلي: ") + (d.ip.isEmpty() ? "—" : d.ip)
                        + "\n🌍 " + t("Public IP: ", "IP العام: ") + (wanIp.isEmpty() ? t("(see the card above)", "(شوف الكرت فوق)") : wanIp));
                    out.addView(cv, mlp(6));
                }
                header(out, t("⚪ NOT CONNECTED (", "⚪ غير متصلين (") + off.size() + ")");
                for (M7LNet.Device d : off) {
                    View cv = deviceCard(d);
                    ((TextView) ((LinearLayout) ((LinearLayout) cv).getChildAt(1)).getChildAt(1)).append("\n" + t("last seen: ", "آخر ظهور: ")
                        + (d.last > 0 ? sf.format(new Date(d.last * 1000)) + "  (" + ago(d.last) + ")" : t("unknown (will be recorded from now)", "غير معروف (بيتسجل من الحين)")));
                    cv.setAlpha(0.75f);
                    out.addView(cv, mlp(6));
                }
            });
        }));
        secUsers.addView(devBtn, mlp(6));
        secUsers.addView(button(t("⛔  BLOCKED DEVICES (router list)", "⛔  الأجهزة المحظورة (قائمة الراوتر)"), RED, v -> blockedList(out)), mlp(6));
        LinearLayout upOut = new LinearLayout(this);
        upOut.setOrientation(LinearLayout.VERTICAL);
        secAdv.addView(button(t("🔌  UPnP: OPEN PORTS ON THE ROUTER", "🔌  UPnP: المنافذ المفتوحة في الراوتر"), AMBER, v -> bg(() -> {
            M7LNet.Igd g = M7LNet.igd(this);
            List<Map<String, String>> maps = M7LNet.upnpMappings(g);
            String ext = g.ctl == null ? "" : M7LNet.upnpExternalIp(g);
            ui.post(() -> {
                upOut.removeAllViews();
                if (g.ctl == null) { upOut.addView(txt(t("[✔] UPnP is off on the router (safer)", "[✔] UPnP مطفي في الراوتر (أأمن)"), 12, GREEN, false), mlp(6)); return; }
                upOut.addView(txt(t("External IP: ", "IP الخارجي: ") + ext + "\n" + maps.size() + t(" open ports", " منفذ مفتوح"), 12.5f, AMBER, true), mlp(6));
                for (Map<String, String> m : maps) {
                    LinearLayout r = card(AMBER);
                    r.addView(txt(m.get("Protocol") + " " + m.get("ExternalPort") + " → " + m.get("InternalClient") + ":" + m.get("InternalPort") + "\n" + m.get("PortMappingDescription"), 12, TXT, false));
                    r.setOnClickListener(x -> new M7LFx.Dlg(this).setMessage(t("Close this port?", "تسكر هذا المنفذ؟"))
                        .setPositiveButton("OK", (d, w) -> bg(() -> { try { M7LNet.upnpDelete(g, m); ui.post(() -> { toast(t("Closed", "تم التسكير")); upOut.removeView(r); }); } catch (Exception ex) { ui.post(() -> toast(ex.getMessage())); } }))
                        .setNegativeButton(t("Cancel", "إلغاء"), null).show());
                    upOut.addView(r, mlp(6));
                }
            });
        })), mlp(6));
        secAdv.addView(upOut, mlp(6));
        adBlockSection(secAds);
        teachSection(secAdv);
        secAdv.addView(button(t("🔬  ROUTER INSPECTOR (send to M7L if something fails)", "🔬  فاحص الراوتر (ارسله لـ M7L إذا شي ما اشتغل)"), SUB, v -> routerInspector()), mlp(6));
        secAdv.addView(button(t("🔄  REBOOT ROUTER", "🔄  إعادة تشغيل الراوتر"), RED, v -> new M7LFx.Dlg(this)
            .setMessage(t("The internet will stop for 1-3 minutes. Reboot now?", "النت بيوقف من 1 إلى 3 دقائق. تعيد التشغيل؟"))
            .setPositiveButton("OK", (d, w) -> bg(() -> {
                String[] e = new String[1];
                M7LNet.Router r = M7LNet.connect(e);
                String msg;
                if (r == null) msg = routerErr(e[0]);
                else { try { r.reboot(); msg = t("Reboot sent ✔", "تم إرسال إعادة التشغيل ✔"); } catch (Exception ex) { msg = t("Reboot sent ✔", "تم إرسال إعادة التشغيل ✔"); } }
                String fm = msg; ui.post(() -> toast(fm));
            })).setNegativeButton(t("Cancel", "إلغاء"), null).show()), mlp(6));
        secAdv.addView(button(t("🌐  OPEN ADMIN PAGE", "🌐  فتح صفحة الإدارة"), CYAN, v -> {
            JSONObject cc = M7LNet.jload(M7LNet.ROUTER);
            String h = cc.optString("host", "192.168.1.1");
            try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("http://" + h + "/"))); } catch (Exception e) { toast("http://" + h); }
        }), mlp(6));
        secUsers.addView(out, mlp(8));
        header(secAdv, t("SUPPORTED", "المدعوم"));
        secAdv.addView(txt(t("FULL CONTROL: OpenWrt • MikroTik • ASUS • FRITZ!Box • DD-WRT (list + reboot) • Huawei ONT (list + reboot)\n"
            + "ALL ROUTERS: radar • shield • log • audit • UPnP ports • speed • Wi-Fi channel • admin page",
            "تحكم كامل: OpenWrt • MikroTik • ASUS • FRITZ!Box • DD-WRT (القائمة + إعادة التشغيل) • هواوي ONT (القائمة + إعادة التشغيل)\n"
            + "كل الراوترات: الرادار • الدرع • السجل • الأمان • منافذ UPnP • السرعة • قناة الواي فاي • صفحة الإدارة"), 11.5f, SUB, false));
        LinearLayout pick = routerSub.equals("nets") ? secNets : routerSub.equals("users") ? secUsers : routerSub.equals("ads") ? secAds : routerSub.equals("adv") ? secAdv : secMain;
        l.addView(pick);
        if (routerSub.equals("nets") && wifiOut.getChildCount() == 0) wifiManager(wifiOut);
        if (routerSub.equals("users") && devBtn != null) devBtn.performClick();
    }

    String routerInfo(JSONObject c) {
        String b = c.optString("brand");
        M7LNet.Router r = M7LNet.driver(b);
        String help = M7LNet.ADMIN_HELP.get(b);
        return t("ROUTER   ", "الراوتر  ") + c.optString("host", "-") + "\n" + t("BRAND    ", "الشركة   ") + (b.isEmpty() ? "?" : b.toUpperCase(Locale.ROOT)) + "\n"
            + t("MODEL    ", "الموديل  ") + (c.optString("model").isEmpty() ? "-" : c.optString("model")) + "\n"
            + t("CONTROL  ", "التحكم   ") + (r != null ? "✔ " + r.name() + (r.canBlock() ? t(" (list, block, reboot)", " (قائمة، حظر، إعادة تشغيل)") : t(" (list, reboot)", " (قائمة، إعادة تشغيل)"))
            : t("✖ direct control not available – use admin page", "✖ التحكم المباشر غير متاح – استخدم صفحة الإدارة") + (help != null ? "\n         → " + help : ""))
            + "\n" + t("LOGIN    ", "الدخول   ") + (c.optString("pw").isEmpty() ? "-" : "✔");
    }

    EditText edit(String hint, String val, boolean pw) {
        EditText e = new EditText(this);
        e.setHint(hint); e.setText(val); e.setTextColor(TXT); e.setHintTextColor(SUB); e.setTypeface(Typeface.MONOSPACE);
        e.setSingleLine(true);
        if (pw) e.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_PASSWORD);
        e.setBackground(box(PANEL, DIM, 8)); e.setPadding(dp(12), dp(10), dp(12), dp(10));
        return e;
    }

    // ================================================================== HOTSPOT
    void pageHotspot() {
        LinearLayout l = scrollPage();
        TextView st = txt(t("Devices connected to THIS phone's hotspot. Block = until the phone restarts.", "الأجهزة المتصلة بهوتسبوت جوالك. الحظر يبقى لين يعيد تشغيل الجوال."), 12, SUB, false);
        l.addView(st);
        LinearLayout res = new LinearLayout(this);
        res.setOrientation(LinearLayout.VERTICAL);
        Runnable load = () -> {
            if (!M7LNet.hasRoot()) { ui.post(() -> st.setText(t("Root is needed", "يحتاج روت"))); return; }
            List<M7LNet.Device> cl = M7LNet.hotspotClients();
            for (M7LNet.Device d : cl) d.bytes = M7LNet.hotspotBytes(d.ip);
            List<String> ifs = M7LNet.hotspotIfaces();
            ui.post(() -> {
                res.removeAllViews();
                if (ifs.isEmpty()) { res.addView(txt(t("Hotspot is off", "الهوتسبوت مطفي"), 13, AMBER, true), mlp(8)); return; }
                res.addView(txt(cl.size() + t(" devices on ", " جهاز على ") + ifs, 12, SUB, false), mlp(8));
                for (M7LNet.Device d : cl) {
                    View c = deviceCard(d);
                    ((TextView) ((LinearLayout) ((LinearLayout) c).getChildAt(1)).getChildAt(1)).append("   " + human(d.bytes) + (d.blocked ? "   ⛔" : ""));
                    c.setOnClickListener(x -> new M7LFx.Dlg(this).setTitle(d.label())
                        .setItems(new String[]{d.blocked ? t("✔ Unblock", "✔ فك الحظر") : t("⛔ Block", "⛔ حظر")}, (dd, w) -> bg(() -> {
                            M7LNet.hotspotBlock(d.mac, !d.blocked);
                            ui.post(() -> { toast(d.blocked ? t("Unblocked", "تم فك الحظر") : t("Blocked", "تم الحظر")); pageHotspot(); });
                        })).show());
                    res.addView(c, mlp(6));
                }
            });
        };
        l.addView(button(t("🔄  REFRESH", "🔄  تحديث"), CYAN, v -> bg(load)), mlp(8));
        l.addView(res);
        bg(load);
    }

    static String human(long n) {
        if (n < 1024) return n + " B";
        if (n < 1048576) return String.format(Locale.ROOT, "%.1f KB", n / 1024f);
        if (n < 1073741824) return String.format(Locale.ROOT, "%.1f MB", n / 1048576f);
        return String.format(Locale.ROOT, "%.2f GB", n / 1073741824f);
    }

    // ================================================================== CUSTOM VIEWS
    /** Falling hex / code rain behind everything. */
    class MatrixView extends View {
        final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
        final Random r = new Random();
        float[] y; int cols; final String chars = "0123456789ABCDEF<>/\\#$%&*ｱｲｳｴｵｶｷｸｹｺ";
        MatrixView(Context c) {
            super(c);
            p.setTypeface(Typeface.MONOSPACE); p.setTextSize(dp(13));
            ValueAnimator a = ValueAnimator.ofFloat(0, 1); a.setDuration(1000); a.setRepeatCount(ValueAnimator.INFINITE);
            a.addUpdateListener(x -> invalidate()); a.start();
        }
        @Override protected void onDraw(Canvas c) {
            if (y == null || cols != getWidth() / dp(16)) { cols = Math.max(1, getWidth() / dp(16)); y = new float[cols]; for (int i = 0; i < cols; i++) y[i] = r.nextInt(Math.max(1, getHeight())); }
            for (int i = 0; i < cols; i++) {
                for (int k = 0; k < 8; k++) {
                    p.setColor(Color.argb(k == 0 ? 70 : Math.max(0, 40 - k * 5), 0, 255, 156));
                    c.drawText("" + chars.charAt(r.nextInt(chars.length())), i * dp(16), y[i] - k * dp(15), p);
                }
                y[i] += dp(3.2f);
                if (y[i] > getHeight() + dp(120) && r.nextInt(20) == 0) y[i] = 0;
            }
        }
    }

    /** CRT scanlines + a moving bright band. */
    class ScanlineView extends View {
        final Paint p = new Paint();
        float band = 0;
        ScanlineView(Context c) {
            super(c);
            setClickable(false); setFocusable(false);
            ValueAnimator a = ValueAnimator.ofFloat(0, 1); a.setDuration(4200); a.setRepeatCount(ValueAnimator.INFINITE); a.setInterpolator(new LinearInterpolator());
            a.addUpdateListener(x -> { band = (float) x.getAnimatedValue(); invalidate(); }); a.start();
        }
        @Override protected void onDraw(Canvas c) {
            p.setShader(null);
            p.setColor(Color.argb(22, 0, 0, 0));
            for (int yy = 0; yy < getHeight(); yy += dp(3)) c.drawRect(0, yy, getWidth(), yy + dp(1), p);
            float by = band * getHeight();
            p.setShader(new LinearGradient(0, by - dp(60), 0, by + dp(60), new int[]{Color.TRANSPARENT, Color.argb(18, 0, 255, 156), Color.TRANSPARENT}, null, Shader.TileMode.CLAMP));
            c.drawRect(0, by - dp(60), getWidth(), by + dp(60), p);
        }
        @Override public boolean onTouchEvent(android.view.MotionEvent e) { return false; }
    }

    /** Rotating radar with device blips that light up when the sweep passes. */
    class RadarView extends View {
        final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG), tp = new Paint(Paint.ANTI_ALIAS_FLAG);
        final List<M7LNet.Device> blips = new ArrayList<>();
        final Map<M7LNet.Device, Long> born = new HashMap<>();
        float sweep = 0; boolean scanning = false; float pulse = 0;
        RadarView(Context c) {
            super(c);
            tp.setTypeface(Typeface.MONOSPACE); tp.setTextSize(dp(9));
            ValueAnimator a = ValueAnimator.ofFloat(0, 360); a.setDuration(3000); a.setRepeatCount(ValueAnimator.INFINITE); a.setInterpolator(new LinearInterpolator());
            a.addUpdateListener(x -> { sweep = (float) x.getAnimatedValue(); pulse = (pulse + 0.012f) % 1f; invalidate(); }); a.start();
        }
        void add(M7LNet.Device d) { blips.add(d); born.put(d, System.currentTimeMillis()); }
        void clear() { blips.clear(); born.clear(); }
        @Override protected void onDraw(Canvas c) {
            float cx = getWidth() / 2f, cy = getHeight() / 2f, R = Math.min(cx, cy) - dp(8);
            p.setStyle(Paint.Style.FILL);
            p.setShader(null); p.setColor(Color.argb(150, 0, 20, 14));
            c.drawCircle(cx, cy, R, p);
            p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(dp(1));
            for (int i = 1; i <= 4; i++) { p.setColor(Color.argb(i == 4 ? 200 : 90, 0, 255, 156)); c.drawCircle(cx, cy, R * i / 4f, p); }
            p.setColor(Color.argb(60, 0, 255, 156));
            c.drawLine(cx - R, cy, cx + R, cy, p); c.drawLine(cx, cy - R, cx, cy + R, p);
            for (int a = 0; a < 360; a += 10) {
                double r = Math.toRadians(a); float l = a % 30 == 0 ? dp(8) : dp(4);
                c.drawLine(cx + (float) Math.cos(r) * (R - l), cy + (float) Math.sin(r) * (R - l), cx + (float) Math.cos(r) * R, cy + (float) Math.sin(r) * R, p);
            }
            if (scanning) {
                p.setColor(Color.argb((int) (120 * (1 - pulse)), 0, 229, 255)); p.setStrokeWidth(dp(2));
                c.drawCircle(cx, cy, R * pulse, p);
            }
            // sweep
            p.setStyle(Paint.Style.FILL);
            SweepGradient sg = new SweepGradient(cx, cy, new int[]{Color.TRANSPARENT, Color.TRANSPARENT, Color.argb(scanning ? 150 : 90, 0, 255, 156)}, new float[]{0f, 0.75f, 1f});
            Matrix m = new Matrix(); m.setRotate(sweep - 360 + 0.5f, cx, cy); sg.setLocalMatrix(m);
            p.setShader(sg);
            c.drawCircle(cx, cy, R, p);
            p.setShader(null);
            p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(dp(2)); p.setColor(GREEN);
            double sr = Math.toRadians(sweep);
            c.drawLine(cx, cy, cx + (float) Math.cos(sr) * R, cy + (float) Math.sin(sr) * R, p);
            // blips
            long now = System.currentTimeMillis();
            p.setStyle(Paint.Style.FILL);
            for (M7LNet.Device d : new ArrayList<>(blips)) {
                double a = Math.toRadians(d.angle);
                float bx = cx + (float) Math.cos(a) * R * d.dist, by = cy + (float) Math.sin(a) * R * d.dist;
                float diff = (sweep - d.angle + 360) % 360;
                float lit = Math.max(0.25f, 1f - diff / 300f);
                Long b0 = born.get(d);
                float grow = b0 == null ? 1 : Math.min(1f, (now - b0) / 500f);
                int col = devColor(d);
                p.setColor(Color.argb((int) (70 * lit), Color.red(col), Color.green(col), Color.blue(col)));
                c.drawCircle(bx, by, dp(12) * grow * (1 + (1 - lit) * .3f), p);
                p.setColor(Color.argb((int) (255 * lit), Color.red(col), Color.green(col), Color.blue(col)));
                c.drawCircle(bx, by, dp(4.5f) * grow, p);
                tp.setColor(Color.argb((int) (230 * lit), Color.red(col), Color.green(col), Color.blue(col)));
                // IPs on the radar follow the 👁 button: hidden ends (192.168.•••.•••) unless it is on
                boolean showIp = M7LFx.showIp(getContext());
                String lb = M7LFx.ipm(getContext(), d.label()); if (lb.length() > 15) lb = lb.substring(0, 15);
                c.drawText(lb, bx + dp(8), by - dp(4), tp);
                c.drawText(showIp ? d.ip.substring(d.ip.lastIndexOf('.')) : ".•••", bx + dp(8), by + dp(7), tp);
            }
            p.setColor(CYAN); c.drawCircle(cx, cy, dp(4), p);
            tp.setColor(SUB);
            c.drawText(blips.size() + " TARGETS", dp(6), dp(12), tp);
            c.drawText(scanning ? "● SCANNING" : "○ IDLE", getWidth() - dp(72), dp(12), tp);
        }
    }

    /** Thin neon progress bar. */
    class BarView extends View {
        final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG); float v = 0, shown = 0;
        BarView(Context c) { super(c); }
        void set(float x) {
            ValueAnimator a = ValueAnimator.ofFloat(shown, x); a.setDuration(300);
            a.addUpdateListener(an -> { shown = (float) an.getAnimatedValue(); invalidate(); }); a.start(); v = x;
        }
        @Override protected void onDraw(Canvas c) {
            p.setShader(null); p.setColor(DIM);
            c.drawRoundRect(new RectF(0, 0, getWidth(), getHeight()), getHeight() / 2f, getHeight() / 2f, p);
            p.setShader(new LinearGradient(0, 0, getWidth(), 0, new int[]{RED, CYAN, GREEN}, null, Shader.TileMode.CLAMP));
            c.drawRoundRect(new RectF(0, 0, getWidth() * shown, getHeight()), getHeight() / 2f, getHeight() / 2f, p);
        }
    }

    /** Speed gauge. */
    class GaugeView extends View {
        final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG); float val = 0, shown = 0; String label = "READY"; int color = GREEN;
        GaugeView(Context c) { super(c); }
        void setValue(float v) {
            val = v;
            ValueAnimator a = ValueAnimator.ofFloat(shown, v); a.setDuration(250);
            a.addUpdateListener(x -> { shown = (float) x.getAnimatedValue(); invalidate(); }); a.start();
        }
        @Override protected void onDraw(Canvas c) {
            float cx = getWidth() / 2f, cy = getHeight() * 0.62f, R = Math.min(getWidth() / 2f, getHeight() * 0.6f) - dp(16);
            RectF o = new RectF(cx - R, cy - R, cx + R, cy + R);
            float max = shown <= 100 ? 100 : shown <= 300 ? 300 : 1000;
            p.setStyle(Paint.Style.STROKE); p.setStrokeCap(Paint.Cap.ROUND); p.setStrokeWidth(dp(14)); p.setShader(null);
            p.setColor(DIM); c.drawArc(o, 150, 240, false, p);
            p.setShader(new SweepGradient(cx, cy, new int[]{CYAN, color, RED, CYAN}, new float[]{0f, 0.5f, 0.85f, 1f}));
            c.drawArc(o, 150, 240 * Math.min(1f, shown / max), false, p);
            p.setShader(null); p.setStrokeWidth(dp(1.5f)); p.setColor(SUB);
            p.setStyle(Paint.Style.FILL); p.setTextSize(dp(10)); p.setTypeface(Typeface.MONOSPACE); p.setTextAlign(Paint.Align.CENTER);
            for (int i = 0; i <= 4; i++) {
                double a = Math.toRadians(150 + 60 * i);
                c.drawText("" + (int) (max * i / 4), cx + (float) Math.cos(a) * (R - dp(28)), cy + (float) Math.sin(a) * (R - dp(28)) + dp(4), p);
            }
            p.setColor(color); p.setTextSize(dp(40)); p.setTypeface(Typeface.create(Typeface.MONOSPACE, Typeface.BOLD));
            p.setShadowLayer(dp(10), 0, 0, color);
            c.drawText(String.format(Locale.ROOT, "%.1f", shown), cx, cy + dp(6), p);
            p.setShadowLayer(0, 0, 0, 0);
            p.setTextSize(dp(12)); p.setColor(SUB);
            c.drawText("Mbps  //  " + label, cx, cy + dp(28), p);
        }
    }

    /** Animated security score ring. */
    class RingView extends View {
        final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG); float shown = 0; boolean scanning = false; float spin = 0;
        RingView(Context c) {
            super(c);
            ValueAnimator a = ValueAnimator.ofFloat(0, 360); a.setDuration(1400); a.setRepeatCount(ValueAnimator.INFINITE); a.setInterpolator(new LinearInterpolator());
            a.addUpdateListener(x -> { spin = (float) x.getAnimatedValue(); if (scanning) invalidate(); }); a.start();
        }
        void animateTo(int s) {
            ValueAnimator a = ValueAnimator.ofFloat(0, s); a.setDuration(1600);
            a.addUpdateListener(x -> { shown = (float) x.getAnimatedValue(); invalidate(); }); a.start();
        }
        @Override protected void onDraw(Canvas c) {
            float cx = getWidth() / 2f, cy = getHeight() / 2f, R = Math.min(cx, cy) - dp(14);
            RectF o = new RectF(cx - R, cy - R, cx + R, cy + R);
            int col = shown >= 80 ? GREEN : shown >= 50 ? AMBER : RED;
            p.setStyle(Paint.Style.STROKE); p.setStrokeWidth(dp(12)); p.setStrokeCap(Paint.Cap.ROUND);
            p.setColor(DIM); c.drawArc(o, 0, 360, false, p);
            if (scanning) { p.setColor(CYAN); c.drawArc(o, spin, 70, false, p); c.drawArc(o, spin + 180, 40, false, p); }
            else { p.setColor(col); c.drawArc(o, -90, 360 * shown / 100f, false, p); }
            p.setStyle(Paint.Style.FILL); p.setTextAlign(Paint.Align.CENTER); p.setTypeface(Typeface.create(Typeface.MONOSPACE, Typeface.BOLD));
            p.setTextSize(dp(46)); p.setColor(scanning ? CYAN : col); p.setShadowLayer(dp(12), 0, 0, scanning ? CYAN : col);
            c.drawText(scanning ? "..." : "" + (int) shown, cx, cy + dp(14), p);
            p.setShadowLayer(0, 0, 0, 0);
            p.setTextSize(dp(11)); p.setColor(SUB);
            c.drawText(scanning ? "AUDITING" : "SECURITY SCORE", cx, cy + dp(36), p);
        }
    }

    /** Neon bar chart. */
    class ChartView extends View {
        final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG); final List<Float> v; final List<String> lab; final int col, hi; float grow = 0;
        ChartView(Context c, List<Float> v, List<String> lab, int col, int hi) {
            super(c); this.v = v; this.lab = lab; this.col = col; this.hi = hi;
            ValueAnimator a = ValueAnimator.ofFloat(0, 1); a.setDuration(900);
            a.addUpdateListener(x -> { grow = (float) x.getAnimatedValue(); invalidate(); }); a.start();
        }
        @Override protected void onDraw(Canvas c) {
            if (v.isEmpty()) return;
            float mx = 0.01f; for (float x : v) mx = Math.max(mx, x);
            float w = getWidth() / (float) v.size(), H = getHeight() - dp(22);
            p.setTextAlign(Paint.Align.CENTER); p.setTypeface(Typeface.MONOSPACE); p.setTextSize(dp(8.5f));
            for (int i = 0; i < v.size(); i++) {
                float h = H * v.get(i) / mx * grow;
                int cc = i == hi ? GREEN : col;
                p.setShader(new LinearGradient(0, H - h, 0, H, cc, Color.argb(40, Color.red(cc), Color.green(cc), Color.blue(cc)), Shader.TileMode.CLAMP));
                c.drawRoundRect(new RectF(i * w + w * .18f, H - h, (i + 1) * w - w * .18f, H), dp(3), dp(3), p);
                p.setShader(null); p.setColor(i == hi ? GREEN : SUB);
                c.drawText(lab.get(i), i * w + w / 2, getHeight() - dp(6), p);
                if (v.size() <= 16 && v.get(i) > 0) { p.setColor(TXT); c.drawText(String.format(Locale.ROOT, v.get(i) >= 10 ? "%.0f" : "%.1f", v.get(i)), i * w + w / 2, H - h - dp(3), p); }
            }
        }
    }
}
