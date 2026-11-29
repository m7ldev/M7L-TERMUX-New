package com.termux.app;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.AlertDialog;
import android.app.Dialog;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.CookieManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.File;
import java.net.URLDecoder;
import java.net.URLEncoder;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * "Teach the app your router": works with ANY router in the world.
 * The router's own admin page opens inside the app; you do the action once (create a network,
 * block a device …) and the app records the exact request the page sends. Later the app
 * replays it with new values (name / password / MAC) and a fresh security token.
 */
public final class M7LRouterLearn {

    private M7LRouterLearn() {}

    public static final File FILE = new File(M7LNet.DIR, "router_learn.json");
    public static final String NAME = "M7LTEST1", PSK = "M7Lpass1234", MAC = "02:00:00:00:07:01";

    static final int BG = Color.parseColor("#03070A"), PANEL = Color.parseColor("#0A1613"), GREEN = Color.parseColor("#00FF9C"),
        CYAN = Color.parseColor("#00E5FF"), RED = Color.parseColor("#FF2E4D"), AMBER = Color.parseColor("#FFB300"),
        TXT = Color.parseColor("#B8FFE2"), SUB = Color.parseColor("#5FA88A");

    public interface Done { void result(boolean ok, String msg); }

    public static JSONObject all() { return M7LNet.jload(FILE); }

    public static boolean has(String action) { return all().has(action); }

    public static List<String> customNames() {
        List<String> out = new ArrayList<>();
        JSONObject a = all();
        for (java.util.Iterator<String> it = a.keys(); it.hasNext(); ) { String k = it.next(); if (k.startsWith("custom:")) out.add(k.substring(7)); }
        return out;
    }

    static String t(boolean ar, String en, String a) { return ar ? a : en; }

    // ------------------------------------------------------------------ recording

    /** Injected into every frame: reports every form submit / XHR / fetch the router page sends. */
    static final String HOOK = "(function(){function hook(w){try{if(!w.__m7l){w.__m7l=1;" +
        "function rep(m,u,b){try{M7L.req(String(m||'GET').toUpperCase(),new w.URL(u,w.location.href).href,b||'',w.location.href)}catch(e){}}" +
        "function form(fm){var p=[];for(var i=0;i<fm.elements.length;i++){var el=fm.elements[i];if(!el.name)continue;" +
        "if((el.type==='checkbox'||el.type==='radio')&&!el.checked)continue;p.push(encodeURIComponent(el.name)+'='+encodeURIComponent(el.value))}" +
        "rep(fm.method||'GET',fm.getAttribute('action')||w.location.href,p.join('&'))}" +
        "var s=w.HTMLFormElement.prototype.submit;w.HTMLFormElement.prototype.submit=function(){form(this);return s.apply(this,arguments)};" +
        "w.document.addEventListener('submit',function(e){form(e.target)},true);" +
        "var o=w.XMLHttpRequest.prototype.open,se=w.XMLHttpRequest.prototype.send;" +
        "w.XMLHttpRequest.prototype.open=function(m,u){this.__m=m;this.__u=u;return o.apply(this,arguments)};" +
        "w.XMLHttpRequest.prototype.send=function(b){rep(this.__m,this.__u,typeof b==='string'?b:'');return se.apply(this,arguments)};" +
        "if(w.fetch){var f=w.fetch;w.fetch=function(u,i){rep(i&&i.method,typeof u==='string'?u:u.url,i&&typeof i.body==='string'?i.body:'');return f.apply(this,arguments)}}" +
        "}}catch(e){}try{for(var i=0;i<w.frames.length;i++)hook(w.frames[i])}catch(e){}}" +
        "hook(window);if(!window.__m7lt)window.__m7lt=setInterval(function(){hook(window)},800);})();";

    static final class Rec {
        final List<String[]> reqs = new ArrayList<>();
        @JavascriptInterface public void req(String m, String u, String b, String page) {
            String lu = u.toLowerCase(Locale.ROOT);
            if (lu.matches(".*\\.(js|css|png|gif|jpe?g|ico|svg|woff2?|ttf)(\\?.*)?$")) return;
            if (lu.matches(".*(login|logout|getrandcount|auth|captcha).*")) return;
            if ("GET".equals(m) && !lu.matches(".*(cgi|set|add|del|apply|save|submit|api|action|block|filter|wlan|wifi|wireless).*")) return;
            synchronized (reqs) { reqs.add(new String[]{m, u, b == null ? "" : b, page}); }
        }
        @JavascriptInterface public void done(String code, String text) { last = code + " " + text; }
        volatile String last;
    }

    /** action: create_wlan | block | unblock | custom:<name> */
    @SuppressLint({"SetJavaScriptEnabled", "AddJavascriptInterface"})
    public static void learn(Activity a, boolean ar, String action, String host, Runnable saved) {
        Dialog d = new Dialog(a, android.R.style.Theme_Black_NoTitleBar_Fullscreen);
        LinearLayout col = new LinearLayout(a);
        col.setOrientation(LinearLayout.VERTICAL);
        col.setBackgroundColor(BG);
        TextView head = txt(a, "🎓 " + t(ar, "TEACH THE APP YOUR ROUTER", "علّم التطبيق على راوترك"), 15, GREEN, true);
        head.setPadding(dp(a, 12), dp(a, 10), dp(a, 12), dp(a, 4));
        col.addView(head);
        String how;
        switch (action) {
            case "create_wlan": how = t(ar, "In the router page below: add a NEW Wi-Fi network named  " + NAME + "  with password  " + PSK + "  and press Apply / Save.",
                "في صفحة الراوتر تحت: سوِّ شبكة واي فاي جديدة باسم  " + NAME + "  وباسورد  " + PSK + "  واضغط تطبيق / حفظ."); break;
            case "block": how = t(ar, "In the router page below: add the MAC  " + MAC + "  to the block list (MAC filter / Access control) and save.",
                "في صفحة الراوتر تحت: ضيف الـ MAC هذا  " + MAC + "  لقائمة الحظر (MAC filter / Access control) واحفظ."); break;
            case "unblock": how = t(ar, "Now remove  " + MAC + "  from the block list and save.", "الحين احذف  " + MAC + "  من قائمة الحظر واحفظ."); break;
            default: how = t(ar, "Do the setting once in the router page below (e.g. turn on ARP protection / AP isolation) and press Apply.",
                "سوِّ الإعداد مرة وحدة في صفحة الراوتر تحت (مثلاً تفعيل حماية ARP / عزل الأجهزة) واضغط تطبيق.");
        }
        TextView info = txt(a, how + t(ar, "\nLog in normally first. When done tap ✔ DONE.", "\nسجّل دخول عادي أول. لما تخلص اضغط ✔ خلصت."), 12, TXT, false);
        info.setPadding(dp(a, 12), 0, dp(a, 12), dp(a, 6));
        info.setTextIsSelectable(true);
        col.addView(info);
        TextView count = txt(a, "", 11, CYAN, true);
        count.setPadding(dp(a, 12), 0, 0, dp(a, 4));
        col.addView(count);
        LinearLayout bar = new LinearLayout(a);
        bar.setPadding(dp(a, 8), 0, dp(a, 8), dp(a, 6));
        TextView ok = btn(a, "✔ " + t(ar, "DONE", "خلصت"), GREEN), cancel = btn(a, "✖ " + t(ar, "CANCEL", "إلغاء"), RED);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, -2, 1); lp.setMargins(dp(a, 4), 0, dp(a, 4), 0);
        bar.addView(ok, lp);
        LinearLayout.LayoutParams lp2 = new LinearLayout.LayoutParams(0, -2, 1); lp2.setMargins(dp(a, 4), 0, dp(a, 4), 0);
        bar.addView(cancel, lp2);
        col.addView(bar);

        WebView w = new WebView(a);
        WebSettings s = w.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setUseWideViewPort(true);
        s.setLoadWithOverviewMode(true);
        s.setBuiltInZoomControls(true);
        s.setDisplayZoomControls(false);
        try { s.setMixedContentMode(WebSettings.MIXED_CONTENT_ALWAYS_ALLOW); } catch (Exception ignored) {}
        CookieManager.getInstance().setAcceptCookie(true);
        Rec rec = new Rec();
        w.addJavascriptInterface(rec, "M7L");
        Handler ui = new Handler(Looper.getMainLooper());
        w.setWebViewClient(new WebViewClient() {
            @Override public void onPageFinished(WebView v, String url) { v.evaluateJavascript(HOOK, null); }
        });
        w.setWebChromeClient(new WebChromeClient());
        Runnable tick = new Runnable() {
            @Override public void run() {
                if (!d.isShowing()) return;
                w.evaluateJavascript(HOOK, null);
                synchronized (rec.reqs) { count.setText("● REC  " + rec.reqs.size() + t(ar, " requests captured", " طلب مسجّل")); }
                ui.postDelayed(this, 1500);
            }
        };
        col.addView(w, new LinearLayout.LayoutParams(-1, 0, 1));
        d.setContentView(col);
        cancel.setOnClickListener(v -> d.dismiss());
        ok.setOnClickListener(v -> {
            List<String[]> got;
            synchronized (rec.reqs) { got = new ArrayList<>(rec.reqs); }
            String msg = save(action, got, ar);
            new M7LFx.Dlg(a).setMessage(msg).setPositiveButton("OK", null).show();
            if (msg.startsWith("✔")) { d.dismiss(); if (saved != null) saved.run(); }
        });
        d.setOnDismissListener(x -> { try { w.destroy(); } catch (Exception ignored) {} });
        d.show();
        w.loadUrl("http://" + host + "/");
        ui.postDelayed(tick, 1500);
    }

    static List<String> macForms(String mac) {
        List<String> f = new ArrayList<>();
        for (String sep : new String[]{":", "-", ""}) {
            String m = mac.replace(":", sep);
            f.add(m.toUpperCase(Locale.ROOT)); f.add(m.toLowerCase(Locale.ROOT));
        }
        return f;
    }

    static String enc(String s) { try { return URLEncoder.encode(s, "UTF-8"); } catch (Exception e) { return s; } }
    static String dec(String s) { try { return URLDecoder.decode(s, "UTF-8"); } catch (Exception e) { return s; } }

    /** Turn the captured request(s) into a template and store it. */
    static String save(String action, List<String[]> got, boolean ar) {
        if (got.isEmpty()) return t(ar, "✖ Nothing was captured – make sure you pressed Apply / Save in the router page.", "✖ ما تسجل شي – تأكد إنك ضغطت تطبيق / حفظ في صفحة الراوتر.");
        JSONArray steps = new JSONArray();
        boolean custom = action.startsWith("custom:");
        for (String[] r : got) {
            String url = r[1], body = r[2];
            String hay = dec(url) + " " + dec(body);
            boolean hit = custom;
            String macFmt = null;
            if (action.equals("create_wlan") && hay.contains(NAME)) hit = true;
            if (action.equals("block") || action.equals("unblock")) for (String m : macForms(MAC)) if (hay.contains(m)) { hit = true; macFmt = m; break; }
            if (!hit) continue;
            try {
                JSONObject st = new JSONObject();
                st.put("method", r[0]); st.put("url", templ(url, macFmt)); st.put("body", templ(body, macFmt)); st.put("page", r[3]);
                if (macFmt != null) st.put("macfmt", macFmt.contains("-") ? "-" : macFmt.contains(":") ? ":" : "");
                if (macFmt != null) st.put("macupper", macFmt.equals(macFmt.toUpperCase(Locale.ROOT)));
                JSONArray tk = new JSONArray();
                for (String kv : body.split("&")) {
                    int i = kv.indexOf('='); if (i <= 0) continue;
                    String k = dec(kv.substring(0, i));
                    if (k.matches("(?i).*(token|csrf|xsrf|sessionkey|session_key|stok|_tn|nonce|sessionid|^sid$).*")) tk.put(k);
                }
                st.put("tokens", tk);
                steps.put(st);
            } catch (Exception ignored) {}
        }
        if (steps.length() == 0) {
            String what = action.equals("create_wlan") ? NAME : MAC;
            return t(ar, "✖ " + got.size() + " requests were captured but none contained " + what + ". Type exactly " + what + " in the router page.",
                "✖ تسجل " + got.size() + " طلب بس ولا واحد فيه " + what + ". اكتب بالضبط " + what + " في صفحة الراوتر.");
        }
        JSONObject a = all();
        try { a.put(action, steps); } catch (Exception ignored) {}
        M7LNet.jsave(FILE, a);
        // a copy without values, to send to M7L if a router still needs a native driver
        try {
            StringBuilder b = new StringBuilder("M7L ROUTER LEARN – " + action + "\n");
            for (int i = 0; i < steps.length(); i++) {
                JSONObject st = steps.getJSONObject(i);
                b.append(st.optString("method")).append(' ').append(st.optString("url")).append('\n')
                    .append(st.optString("body").replaceAll("(?i)((?:pass|pwd|key|psk)[^=&]*=)[^&]*", "$1***")).append("\n\n");
            }
            File out = new File("/sdcard/Download/M7L TERMUX/router_learn_" + action.replace(':', '_') + ".txt");
            out.getParentFile().mkdirs();
            try (java.io.FileOutputStream o = new java.io.FileOutputStream(out)) { o.write(b.toString().getBytes("UTF-8")); }
        } catch (Exception ignored) {}
        return t(ar, "✔ Learned (" + steps.length() + " step). From now on the app does this by itself.", "✔ تعلّمها (" + steps.length() + " خطوة). من الحين التطبيق يسويها بنفسه.");
    }

    static String templ(String s, String macFmt) {
        if (s == null) return "";
        String out = s.replace(NAME, "{{name}}").replace(PSK, "{{psk}}").replace(enc(PSK), "{{psk}}");
        String b64 = android.util.Base64.encodeToString(PSK.getBytes(), android.util.Base64.NO_WRAP);
        out = out.replace(b64, "{{psk64}}").replace(enc(b64), "{{psk64}}");
        if (macFmt != null) out = out.replace(macFmt, "{{mac}}").replace(enc(macFmt), "{{mac}}");
        return out;
    }

    static String fill(String s, JSONObject st, Map<String, String> v, boolean urlPart) {
        String mac = v.get("mac");
        if (mac != null) {
            mac = mac.replace("-", ":");
            mac = mac.replace(":", st.optString("macfmt", ":"));
            mac = st.optBoolean("macupper", true) ? mac.toUpperCase(Locale.ROOT) : mac.toLowerCase(Locale.ROOT);
        }
        String name = v.get("name"), psk = v.get("psk");
        if (name != null) s = s.replace("{{name}}", enc(name));
        if (psk != null) {
            s = s.replace("{{psk64}}", enc(android.util.Base64.encodeToString(psk.getBytes(), android.util.Base64.NO_WRAP)));
            s = s.replace("{{psk}}", enc(psk));
        }
        if (mac != null) s = s.replace("{{mac}}", urlPart ? mac : enc(mac));
        return s;
    }

    // ------------------------------------------------------------------ replay

    /** Fresh value of a token field from the router page (hidden input or JS variable). */
    static String tokenFrom(String html, String name) {
        String n = Pattern.quote(name), last = Pattern.quote(name.contains(".") ? name.substring(name.lastIndexOf('.') + 1) : name);
        for (String re : new String[]{"name=[\"']" + n + "[\"'][^>]*value=[\"']([^\"']+)", "value=[\"']([^\"']+)[\"'][^>]*name=[\"']" + n + "[\"']",
            "id=[\"']" + last + "[\"'][^>]*value=[\"']([^\"']+)", last + "[\"']?\\s*[:=]\\s*[\"']([^\"']{6,})"}) {
            Matcher m = Pattern.compile(re, Pattern.CASE_INSENSITIVE).matcher(html);
            if (m.find()) return m.group(1);
        }
        return null;
    }

    static String setParam(String body, String k, String v) {
        return body.replaceAll("(^|&)" + Pattern.quote(enc(k)) + "=[^&]*", "$1" + Matcher.quoteReplacement(enc(k) + "=" + enc(v)))
            .replaceAll("(^|&)" + Pattern.quote(k) + "=[^&]*", "$1" + Matcher.quoteReplacement(enc(k) + "=" + enc(v)));
    }

    /** Runs a learned action. Uses the saved router login when a driver exists; else the page session inside a hidden WebView. */
    public static void run(Activity a, boolean ar, String action, Map<String, String> vals, Done done) {
        JSONArray steps = all().optJSONArray(action);
        if (steps == null) { done.result(false, t(ar, "Not learned yet", "لسه ما تعلّمها")); return; }
        new Thread(() -> {
            String[] e = new String[1];
            M7LNet.Router r = M7LNet.connect(e);
            if (r != null) {
                try {
                    String last = "";
                    for (int i = 0; i < steps.length(); i++) {
                        JSONObject st = steps.getJSONObject(i);
                        String page = st.optString("page"), html = "";
                        try { html = r.req(page, "GET", null, null); } catch (Exception ignored) {}
                        String body = fill(st.optString("body"), st, vals, false);
                        JSONArray tk = st.optJSONArray("tokens");
                        for (int k = 0; tk != null && k < tk.length(); k++) {
                            String name = tk.getString(k), val = tokenFrom(html, name);
                            if (val == null && r instanceof M7LNet.HuaweiOnt) val = ((M7LNet.HuaweiOnt) r).token(html);
                            if (val != null) body = setParam(body, name, val);
                        }
                        String url = fill(st.optString("url"), st, vals, true);
                        last = r.req(url, st.optString("method", "POST"), "GET".equals(st.optString("method")) ? null : body, null);
                    }
                    String fl = last;
                    a.runOnUiThread(() -> done.result(true, short1(fl)));
                } catch (Exception x) {
                    a.runOnUiThread(() -> done.result(false, String.valueOf(x.getMessage())));
                }
                return;
            }
            a.runOnUiThread(() -> runInWebView(a, ar, steps, vals, done));
        }).start();
    }

    static String short1(String s) {
        String t = s == null ? "" : s.replaceAll("(?is)<script.*?</script>|<style.*?</style>", " ").replaceAll("(?s)<[^>]+>", " ").replaceAll("\\s+", " ").trim();
        return t.length() > 160 ? t.substring(0, 160) + "…" : t;
    }

    @SuppressLint({"SetJavaScriptEnabled", "AddJavascriptInterface"})
    static void runInWebView(Activity a, boolean ar, JSONArray steps, Map<String, String> vals, Done done) {
        try {
            JSONObject st = steps.getJSONObject(0);
            WebView w = new WebView(a);
            w.getSettings().setJavaScriptEnabled(true);
            w.getSettings().setDomStorageEnabled(true);
            Rec rec = new Rec();
            w.addJavascriptInterface(rec, "M7L");
            JSONObject job = new JSONObject();
            job.put("method", st.optString("method", "POST"));
            job.put("url", fill(st.optString("url"), st, vals, true));
            job.put("body", fill(st.optString("body"), st, vals, false));
            job.put("tokens", st.optJSONArray("tokens"));
            String js = "(async function(){try{var j=" + job + ";var b=j.body;" +
                "function esc(s){return s.replace(/[.*+?^${}()|[\\]\\\\]/g,'\\\\$&')}" +
                "function tok(n){var ds=[document];try{for(var i=0;i<frames.length;i++)ds.push(frames[i].document)}catch(e){}" +
                "var short=n.split('.').pop();for(var d of ds){var el=d.getElementsByName(n)[0]||d.getElementById(short);if(el&&el.value)return el.value;" +
                "var m=d.documentElement.innerHTML.match(new RegExp(esc(short)+\"['\\\"]?\\\\s*[:=]\\\\s*['\\\"]([^'\\\"]{6,})\"));if(m)return m[1]}return null}" +
                "for(var n of (j.tokens||[])){var v=tok(n);if(v)b=b.replace(new RegExp('(^|&)'+esc(encodeURIComponent(n))+'=[^&]*'),'$1'+encodeURIComponent(n)+'='+encodeURIComponent(v))}" +
                "var r=await fetch(j.url,{method:j.method,body:j.method==='GET'?undefined:b,credentials:'include',headers:{'Content-Type':'application/x-www-form-urlencoded'}});" +
                "var t=await r.text();M7L.done(String(r.status),t.slice(0,500))}catch(e){M7L.done('-1',String(e))}})();";
            Handler ui = new Handler(Looper.getMainLooper());
            final boolean[] fired = {false};
            w.setWebViewClient(new WebViewClient() {
                @Override public void onPageFinished(WebView v, String url) {
                    if (fired[0]) return;
                    fired[0] = true;
                    v.evaluateJavascript(js, null);
                    ui.postDelayed(new Runnable() {
                        int n = 0;
                        @Override public void run() {
                            String l = rec.last;
                            if (l == null && n++ < 30) { ui.postDelayed(this, 500); return; }
                            try { w.destroy(); } catch (Exception ignored) {}
                            if (l == null) { done.result(false, t(ar, "No answer from the router", "الراوتر ما رد")); return; }
                            boolean login = l.toLowerCase(Locale.ROOT).matches("(?s).*(login|password|كلمة المرور|username).*") && l.length() < 520 && l.toLowerCase(Locale.ROOT).contains("<form");
                            boolean ok = l.startsWith("2") || l.startsWith("3");
                            if (login) done.result(false, t(ar, "The router session ended – open 🎓 Teach once and log in, then try again.", "انتهت جلسة الراوتر – افتح 🎓 التعليم وسجّل دخول مرة، وجرّب مرة ثانية."));
                            else done.result(ok, short1(l.substring(l.indexOf(' ') + 1)));
                        }
                    }, 500);
                }
            });
            w.loadUrl(st.optString("page"));
        } catch (Exception x) { done.result(false, String.valueOf(x.getMessage())); }
    }

    // ------------------------------------------------------------------ small UI helpers

    static int dp(Activity a, float v) { return (int) (v * a.getResources().getDisplayMetrics().density + 0.5f); }

    static TextView txt(Activity a, String s, float sp, int c, boolean bold) {
        TextView v = new TextView(a);
        v.setText(s); v.setTextSize(sp); v.setTextColor(c);
        v.setTypeface(Typeface.MONOSPACE, bold ? Typeface.BOLD : Typeface.NORMAL);
        return v;
    }

    static TextView btn(Activity a, String s, int c) {
        TextView b = txt(a, s, 14, c, true);
        b.setGravity(Gravity.CENTER);
        b.setPadding(dp(a, 10), dp(a, 11), dp(a, 10), dp(a, 11));
        GradientDrawable g = new GradientDrawable();
        g.setColor(PANEL); g.setCornerRadius(dp(a, 10)); g.setStroke(dp(a, 1.4f), c);
        b.setBackground(g);
        return b;
    }
}
