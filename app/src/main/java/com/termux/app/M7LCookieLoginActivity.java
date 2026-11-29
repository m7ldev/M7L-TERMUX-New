package com.termux.app;

import android.annotation.SuppressLint;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.webkit.CookieManager;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.TextView;
import android.widget.Toast;

import androidx.appcompat.app.AppCompatActivity;

import com.termux.shared.termux.TermuxConstants;

import java.io.File;
import java.io.FileOutputStream;
import java.util.Locale;

/**
 * Sign in to a site (Instagram, Facebook, TikTok, X …) inside the app, then save the session
 * cookies as a Netscape cookies file in ~/.m7l/cookies/<site>.txt. The video downloader passes
 * that file to yt-dlp with --cookies, so posts open as they do for you in the official app.
 * The cookies never leave the phone.
 */
public class M7LCookieLoginActivity extends AppCompatActivity {

    public static final String EXTRA_SITE = "site";

    private static final int BG = Color.parseColor("#03070A");
    private static final int BAR = Color.parseColor("#0A1613");
    private static final int TEXT = Color.parseColor("#D4FFEE");
    private static final int SUB = Color.parseColor("#5FA88A");
    private static final int GREEN = Color.parseColor("#00FF9C");
    private static final int RED = Color.parseColor("#FF2E4D");
    private static final int STROKE = Color.parseColor("#1D3A31");

    /** A normal phone Chrome, so sites show their usual login page. */
    private static final String UA = "Mozilla/5.0 (Linux; Android 14; Mobile) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36";

    private String site;
    private WebView web;
    private TextView state;
    private boolean ar;

    /** {login page, cookie domain, the cookie that only exists after signing in} */
    static String[] siteInfo(String site) {
        switch (site) {
            case "facebook": return new String[]{"https://m.facebook.com/login/", ".facebook.com", "c_user"};
            case "tiktok": return new String[]{"https://www.tiktok.com/login", ".tiktok.com", "sessionid"};
            case "x": return new String[]{"https://x.com/i/flow/login", ".x.com", "auth_token"};
            case "snapchat": return new String[]{"https://accounts.snapchat.com/accounts/login", ".snapchat.com", "sc-a-session"};
            case "youtube": return new String[]{"https://m.youtube.com/", ".youtube.com", "SID"};
            default: return new String[]{"https://www.instagram.com/accounts/login/", ".instagram.com", "sessionid"};
        }
    }

    static String siteName(String site) {
        switch (site) {
            case "facebook": return "Facebook";
            case "tiktok": return "TikTok";
            case "x": return "X";
            case "snapchat": return "Snapchat";
            case "youtube": return "YouTube";
            default: return "Instagram";
        }
    }

    static File cookieFile(String site) {
        return new File(TermuxConstants.TERMUX_HOME_DIR_PATH + "/.m7l/cookies/" + site + ".txt");
    }

    private String t(String en, String arabic) {
        return ar ? arabic : en;
    }

    private int dp(float v) {
        return (int) (v * getResources().getDisplayMetrics().density + 0.5f);
    }

    private GradientDrawable round(int color, int stroke) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(dp(12));
        if (stroke != 0) g.setStroke(dp(1.5f), stroke);
        return g;
    }

    private TextView button(String label, int color) {
        TextView b = new TextView(this);
        b.setText(label);
        b.setTextColor(color);
        b.setTextSize(14);
        b.setTypeface(Typeface.DEFAULT_BOLD);
        b.setGravity(Gravity.CENTER);
        b.setPadding(dp(14), dp(10), dp(14), dp(10));
        b.setBackground(round(BAR, color));
        return b;
    }

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        site = getIntent().getStringExtra(EXTRA_SITE);
        if (site == null || site.isEmpty()) site = "instagram";
        try {
            java.io.FileInputStream in = new java.io.FileInputStream(TermuxConstants.TERMUX_HOME_DIR_PATH + "/.m7l/lang");
            byte[] buf = new byte[16];
            int n = in.read(buf);
            in.close();
            ar = n > 0 && new String(buf, 0, n, "UTF-8").trim().toLowerCase(Locale.US).startsWith("ar");
        } catch (Throwable e) {
            ar = Locale.getDefault().getLanguage().equals("ar");
        }
        getWindow().setStatusBarColor(BG);
        getWindow().setNavigationBarColor(BG);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(BG);

        LinearLayout bar = new LinearLayout(this);
        bar.setOrientation(LinearLayout.VERTICAL);
        bar.setBackgroundColor(BAR);
        bar.setPadding(dp(14), dp(12), dp(14), dp(12));
        TextView title = new TextView(this);
        title.setText("🍪 " + t("Sign in to ", "تسجيل الدخول في ") + siteName(site));
        title.setTextColor(GREEN);
        title.setTextSize(17);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        bar.addView(title);
        state = new TextView(this);
        state.setTextColor(SUB);
        state.setTextSize(12.5f);
        state.setPadding(0, dp(4), 0, 0);
        state.setText(t("Sign in normally. When the home page opens, tap “Save login”.",
                "سجّل دخولك عادي. لما تفتح الصفحة الرئيسية اضغط «حفظ الدخول»."));
        bar.addView(state);
        LinearLayout buttons = new LinearLayout(this);
        buttons.setOrientation(LinearLayout.HORIZONTAL);
        buttons.setPadding(0, dp(10), 0, 0);
        TextView save = button("✔ " + t("Save login", "حفظ الدخول"), GREEN);
        TextView forget = button("🗑 " + t("Remove saved login", "حذف الدخول المحفوظ"), RED);
        buttons.addView(save, new LinearLayout.LayoutParams(0, -2, 1.3f));
        LinearLayout.LayoutParams fl = new LinearLayout.LayoutParams(0, -2, 1f);
        fl.leftMargin = dp(8);
        buttons.addView(forget, fl);
        bar.addView(buttons);
        root.addView(bar);

        FrameLayout box = new FrameLayout(this);
        web = new WebView(this);
        final ProgressBar progress = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        progress.setMax(100);
        box.addView(web, new FrameLayout.LayoutParams(-1, -1));
        box.addView(progress, new FrameLayout.LayoutParams(-1, dp(3), Gravity.TOP));
        root.addView(box, new LinearLayout.LayoutParams(-1, 0, 1f));
        setContentView(root);

        CookieManager cm = CookieManager.getInstance();
        cm.setAcceptCookie(true);
        cm.setAcceptThirdPartyCookies(web, true);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setUserAgentString(UA);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        web.setWebViewClient(new WebViewClient() {
            @Override
            public void onPageFinished(WebView v, String url) {
                if (signedIn()) {
                    state.setTextColor(GREEN);
                    state.setText(t("Signed in ✔ – tap “Save login”.", "تم تسجيل الدخول ✔ – اضغط «حفظ الدخول»."));
                }
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onProgressChanged(WebView v, int p) {
                progress.setProgress(p);
                progress.setVisibility(p >= 100 ? View.GONE : View.VISIBLE);
            }
        });
        web.loadUrl(siteInfo(site)[0]);

        save.setOnClickListener(v -> saveCookies());
        forget.setOnClickListener(v -> {
            File f = cookieFile(site);
            boolean had = f.delete();
            CookieManager.getInstance().removeAllCookies(null);
            CookieManager.getInstance().flush();
            Toast.makeText(this, had ? t("Saved login removed", "تم حذف الدخول المحفوظ") : t("Nothing was saved", "ما في دخول محفوظ"),
                    Toast.LENGTH_SHORT).show();
            web.loadUrl(siteInfo(site)[0]);
        });
    }

    private String cookiesFor(String host) {
        String c = CookieManager.getInstance().getCookie("https://" + host);
        return c == null ? "" : c;
    }

    private boolean signedIn() {
        String[] info = siteInfo(site);
        String host = info[1].substring(1);
        String all = cookiesFor(host) + "; " + cookiesFor("www." + host) + "; " + cookiesFor("m." + host);
        return all.contains(info[2] + "=");
    }

    private void saveCookies() {
        String[] info = siteInfo(site);
        String domain = info[1], host = domain.substring(1);
        if (!signedIn()) {
            state.setTextColor(RED);
            state.setText(t("You are not signed in yet. Finish the login first.", "لسا ما سجلت دخول. كمّل تسجيل الدخول أول."));
            return;
        }
        CookieManager.getInstance().flush();
        long expiry = System.currentTimeMillis() / 1000 + 180L * 24 * 3600;
        StringBuilder sb = new StringBuilder("# Netscape HTTP Cookie File\n# Saved by M7L TERMUX for yt-dlp. Keep it private.\n");
        java.util.HashSet<String> seen = new java.util.HashSet<>();
        int count = 0;
        for (String h : new String[]{host, "www." + host, "m." + host, "i." + host}) {
            for (String part : cookiesFor(h).split(";")) {
                String p = part.trim();
                int eq = p.indexOf('=');
                if (eq <= 0) continue;
                String name = p.substring(0, eq).trim(), value = p.substring(eq + 1).trim();
                if (!seen.add(name)) continue;
                sb.append(domain).append("\tTRUE\t/\tTRUE\t").append(expiry).append('\t').append(name).append('\t').append(value).append('\n');
                count++;
            }
        }
        try {
            File f = cookieFile(site);
            File dir = f.getParentFile();
            if (dir != null && !dir.isDirectory() && !dir.mkdirs()) throw new Exception("mkdir");
            FileOutputStream out = new FileOutputStream(f);
            try {
                out.write(sb.toString().getBytes("UTF-8"));
            } finally {
                out.close();
            }
            f.setReadable(false, false);
            f.setReadable(true, true);
            Toast.makeText(this, "✔ " + t("Login saved (" + count + " cookies). Go back and run the download again.",
                    "انحفظ الدخول (" + count + " كوكيز). ارجع وشغّل التحميل مرة ثانية."), Toast.LENGTH_LONG).show();
            setResult(RESULT_OK);
            finish();
        } catch (Exception e) {
            state.setTextColor(RED);
            state.setText(t("Could not save: ", "ما قدرت أحفظ: ") + e.getMessage());
        }
    }

    @Override
    public void onBackPressed() {
        if (web != null && web.canGoBack()) web.goBack();
        else super.onBackPressed();
    }

    @Override
    protected void onDestroy() {
        if (web != null) web.destroy();
        super.onDestroy();
    }
}
