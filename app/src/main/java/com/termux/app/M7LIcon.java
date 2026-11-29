package com.termux.app;

import android.content.Context;
import android.graphics.BlurMaskFilter;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RadialGradient;
import android.graphics.RectF;
import android.graphics.Shader;
import android.view.View;
import java.util.Locale;

/** Hand-drawn neon line icons (24×24 grid) – one for every tool group and tool. */
public class M7LIcon extends View {

    private final String key;
    private final int color;
    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint glow = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint bg = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Path path = new Path();
    private float s, ox, oy;
    private Canvas cv;
    private float pulse;

    public M7LIcon(Context c, String key, int color) {
        super(c);
        this.key = key == null ? "bolt" : key;
        this.color = color;
        setLayerType(LAYER_TYPE_SOFTWARE, null);
        p.setStyle(Paint.Style.STROKE);
        p.setStrokeCap(Paint.Cap.ROUND);
        p.setStrokeJoin(Paint.Join.ROUND);
        glow.set(p);
        pulse = 0.6f;
    }

    // ------------------------------------------------------------------ which icon fits a tool

    private static final String[][] RULES = {
        {"snake|game|gaming|chess|lichess|roblox|minecraft|duolingo|play", "game"},
        {"bitcoin|btc|crypto|wallet|ledger|coin", "bitcoin"},
        {"github|gitlab|codeberg|\\bgit\\b|repo|clone", "branch"},
        {"prayer|quran|qibla|islam|hijri|ayah|azkar|tasbeeh", "crescent"},
        {"weather|wttr|forecast", "cloud"},
        {"translat", "translate"},
        {"qr", "qr"},
        {"hash|md5|sha|checksum|fingerprint", "hash"},
        {"password|passphrase|pwd|totp|2fa|hmac|jwt|token|cipher|encrypt|decrypt|secret|security|vault", "key"},
        {"phish|fraud|scam|breach|pwned|threat|cve|abuse|malware|vuln|exposure|internetdb", "shield"},
        {"ssl|tls|cert|hsts|https", "lock"},
        {"wifi|wi-fi|wlan|wireless|ssid|signal|dbm|radio", "wifi"},
        {"router|gateway|upnp|admin page", "router"},
        {"nmap|port", "target"},
        {"lan|network scan|devices|mdns|ssdp|sweep|networkscanner|lanscanner|subnet|cidr", "radar"},
        {"speed|bandwidth|latency|jitter|quality|mtu|data usage|traffic", "gauge"},
        {"ping|trace", "pulse"},
        {"dns|domain|whois|rdap|mx|ptr|nameserver|reverse ip", "server"},
        {"asn|bgp|routing|prefix|as number", "nodes"},
        {"tor|vpn|privacy|proxy|connectivity|connection|cloudflare", "eye"},
        {"\\bip\\b|ipv6|ipinfo|ipwho|geoip|public ip|my ip|ip tools|ipintel|iptools|classifier", "globe"},
        {"website|web|http|url|header|link|short|robots|sitemap|redirect|embed|archive", "link"},
        {"email|mail|gravatar", "mail"},
        {"phone|calling|sms|number|contact|vin|imei", "phone"},
        {"social|profile|people|person|user|account|reddit|bluesky|keybase|hacker ?news|dev\\.to|orcid|username", "user"},
        {"photo|image|picture|png|jpg|exif|background|wallpaper|sticker|gif|meme|thumbnail", "image"},
        {"cut|trim|crop|split|clip", "scissors"},
        {"video|movie|reel|youtube|tiktok|mp4|frames|subtitle|vertical|watermark", "video"},
        {"audio|sound|music|mp3|voice|vocal|ringtone|wav|tone|volume", "music"},
        {"download|yt-dlp|gallery", "download"},
        {"package|pypi|npm|docker|crate", "box"},
        {"place|map|address|location|city|geocode|coordinates|lat", "pin"},
        {"company|lei|business|wikidata|wiki|book|isbn|reference", "book"},
        {"news|gdelt|rss|text|word|string|case|lorem|count|diff|regex|markdown", "text"},
        {"json|csv|html|xml|yaml|base64|encod|decod|data format|dataformat|url encode", "code"},
        {"file|folder|backup|zip|archive|rename|duplicate|storage|manager", "folder"},
        {"currency|money|exchange|loan|tax|zakat|tip|salary|vat|price|discount|budget|financ|interest|invest", "coin"},
        {"time|clock|date|timer|stopwatch|age|holiday|calendar|countdown|zone", "clock"},
        {"calc|convert|unit|bmi|percent|formula|math|fuel|recipe|cook", "calc"},
        {"system|device|battery|cpu|info|sensor|storage info", "chip"},
        {"note|todo|task|productiv|habit|pomodoro|list", "list"},
        {"joke|quote|fact|advice|random|fun|dice|coin flip|horoscope", "star"},
        {"valid|check|verify|luhn|iban", "check"},
        {"report|summary|full", "chart"},
        {"osint|search|lookup|finder|intel|investig", "search"},
        {"media|edit|effect|filter|editor", "wand"},
        {"other|tools|misc", "grid"},
    };

    public static String keyFor(String... words) {
        StringBuilder b = new StringBuilder();
        for (String w : words) if (w != null) b.append(' ').append(w.replaceAll("([a-z])([A-Z])", "$1 $2"));
        String s = b.toString().toLowerCase(Locale.ROOT);
        for (String[] r : RULES) if (java.util.regex.Pattern.compile(r[0]).matcher(s).find()) return r[1];
        return "bolt";
    }

    // ------------------------------------------------------------------ drawing helpers (24×24 grid)

    private float X(float v) { return ox + v * s; }
    private float Y(float v) { return oy + v * s; }

    private void line(float a, float b, float c, float d) { cv.drawLine(X(a), Y(b), X(c), Y(d), glow); cv.drawLine(X(a), Y(b), X(c), Y(d), p); }
    private void circle(float x, float y, float r) { cv.drawCircle(X(x), Y(y), r * s, glow); cv.drawCircle(X(x), Y(y), r * s, p); }
    private void dot(float x, float y) {
        Paint f = new Paint(p); f.setStyle(Paint.Style.FILL);
        cv.drawCircle(X(x), Y(y), 1.25f * s, f);
    }
    private void rect(float l, float t, float r, float b, float rad) {
        RectF q = new RectF(X(l), Y(t), X(r), Y(b));
        cv.drawRoundRect(q, rad * s, rad * s, glow); cv.drawRoundRect(q, rad * s, rad * s, p);
    }
    private void arc(float cx, float cy, float r, float start, float sweep) {
        RectF q = new RectF(X(cx - r), Y(cy - r), X(cx + r), Y(cy + r));
        cv.drawArc(q, start, sweep, false, glow); cv.drawArc(q, start, sweep, false, p);
    }
    private void poly(boolean close, float... pts) {
        path.reset();
        path.moveTo(X(pts[0]), Y(pts[1]));
        for (int i = 2; i + 1 < pts.length; i += 2) path.lineTo(X(pts[i]), Y(pts[i + 1]));
        if (close) path.close();
        cv.drawPath(path, glow); cv.drawPath(path, p);
    }
    private void curve(float... v) { // moveTo + cubic segments: x0 y0 (c1x c1y c2x c2y x y)*
        path.reset();
        path.moveTo(X(v[0]), Y(v[1]));
        for (int i = 2; i + 5 < v.length; i += 6) path.cubicTo(X(v[i]), Y(v[i + 1]), X(v[i + 2]), Y(v[i + 3]), X(v[i + 4]), Y(v[i + 5]));
        cv.drawPath(path, glow); cv.drawPath(path, p);
    }

    @Override
    protected void onDraw(Canvas c) {
        int w = getWidth(), h = getHeight();
        float size = Math.min(w, h);
        float r = size * 0.28f;
        // plate: dark glass with a colored rim and a soft inner glow
        RectF plate = new RectF(1.5f, 1.5f, w - 1.5f, h - 1.5f);
        bg.setShader(new LinearGradient(0, 0, w, h, new int[]{Color.argb(70, Color.red(color), Color.green(color), Color.blue(color)), Color.parseColor("#06100D")}, null, Shader.TileMode.CLAMP));
        bg.setStyle(Paint.Style.FILL);
        c.drawRoundRect(plate, r, r, bg);
        bg.setShader(new RadialGradient(w / 2f, h / 2f, size * 0.55f, Color.argb((int) (40 + 40 * pulse), Color.red(color), Color.green(color), Color.blue(color)), Color.TRANSPARENT, Shader.TileMode.CLAMP));
        c.drawRoundRect(plate, r, r, bg);
        bg.setShader(null);
        bg.setStyle(Paint.Style.STROKE);
        bg.setStrokeWidth(size * 0.03f);
        bg.setColor(Color.argb(200, Color.red(color), Color.green(color), Color.blue(color)));
        c.drawRoundRect(plate, r, r, bg);

        s = size * 0.58f / 24f;
        ox = (w - 24 * s) / 2f;
        oy = (h - 24 * s) / 2f;
        p.setStrokeWidth(Math.max(1.6f, 1.9f * s));
        p.setColor(Color.WHITE);
        p.setShader(new LinearGradient(ox, oy, ox + 24 * s, oy + 24 * s, Color.WHITE, color, Shader.TileMode.CLAMP));
        glow.setStrokeWidth(p.getStrokeWidth() * 2.6f);
        glow.setColor(Color.argb((int) (90 + 70 * pulse), Color.red(color), Color.green(color), Color.blue(color)));
        glow.setMaskFilter(new BlurMaskFilter(Math.max(2f, 2.6f * s), BlurMaskFilter.Blur.NORMAL));
        cv = c;
        draw(key);
    }

    private void draw(String k) {
        switch (k) {
            case "globe": circle(12, 12, 9); line(3, 12, 21, 12); oval(8, 3, 16, 21); line(4.5f, 7.5f, 19.5f, 7.5f); line(4.5f, 16.5f, 19.5f, 16.5f); break;
            case "radar": circle(12, 12, 9); circle(12, 12, 5); line(12, 12, 18.4f, 5.6f); dot(15.5f, 9.2f); dot(8, 15); break;
            case "wifi": arc(12, 19, 13, 225, 90); arc(12, 19, 8.5f, 225, 90); arc(12, 19, 4, 225, 90); dot(12, 19); break;
            case "router": rect(3, 13, 21, 19.5f, 2.5f); dot(7, 16.2f); dot(10.5f, 16.2f); line(14, 16.2f, 18, 16.2f); line(7, 13, 5, 5); line(17, 13, 19, 5); arc(5, 5, 2.2f, 200, 140); arc(19, 5, 2.2f, 200, 140); break;
            case "shield": poly(true, 12, 2.5f, 20, 5.5f, 20, 11.5f, 17.5f, 17.5f, 12, 21.5f, 6.5f, 17.5f, 4, 11.5f, 4, 5.5f); poly(false, 8.5f, 12, 11, 14.5f, 15.5f, 9.5f); break;
            case "lock": rect(5, 11, 19, 21, 2.5f); arc(12, 8, 4, 180, 180); line(8, 8, 8, 11); line(16, 8, 16, 11); dot(12, 15.2f); line(12, 15.5f, 12, 18); break;
            case "key": circle(7.5f, 15.5f, 4.5f); line(10.8f, 12.2f, 20.5f, 2.5f); line(17, 6, 20, 9); line(14.5f, 8.5f, 16.8f, 10.8f); dot(7.5f, 15.5f); break;
            case "search": circle(10.5f, 10.5f, 6.5f); line(15.3f, 15.3f, 20.5f, 20.5f); arc(10.5f, 10.5f, 3.8f, 200, 70); break;
            case "user": circle(12, 8, 4); curve(4.5f, 21, 4.5f, 16, 8, 14, 12, 14, 16, 14, 19.5f, 16, 19.5f, 21); break;
            case "mail": rect(3, 5.5f, 21, 18.5f, 2.5f); poly(false, 3.5f, 7, 12, 13, 20.5f, 7); break;
            case "phone": rect(7, 2.5f, 17, 21.5f, 2.8f); line(10.5f, 18.5f, 13.5f, 18.5f); line(10.5f, 5.2f, 13.5f, 5.2f); break;
            case "pin": curve(12, 21.5f, 9, 18, 5, 13.5f, 5, 9.5f, 5, 5.5f, 8.2f, 2.5f, 12, 2.5f); curve(12, 21.5f, 15, 18, 19, 13.5f, 19, 9.5f, 19, 5.5f, 15.8f, 2.5f, 12, 2.5f); circle(12, 9.5f, 2.6f); break;
            case "clock": circle(12, 12, 9); poly(false, 12, 6.5f, 12, 12, 16, 14.5f); break;
            case "coin": circle(12, 12, 9); line(12, 5.5f, 12, 18.5f); curve(15.2f, 8.8f, 14.5f, 7.6f, 13.3f, 7.2f, 12, 7.2f, 10, 7.2f, 8.8f, 8.4f, 8.8f, 9.8f); curve(8.8f, 9.8f, 8.8f, 12.6f, 15.2f, 11.4f, 15.2f, 14.2f); curve(15.2f, 14.2f, 15.2f, 15.8f, 14, 16.8f, 12, 16.8f, 10.6f, 16.8f, 9.4f, 16.3f, 8.6f, 15.2f); break;
            case "chart": line(4, 20.5f, 20.5f, 20.5f); rect(5.5f, 12, 8.5f, 20.5f, 1); rect(10.5f, 6.5f, 13.5f, 20.5f, 1); rect(15.5f, 14, 18.5f, 20.5f, 1); break;
            case "bolt": poly(true, 13.5f, 2, 4.5f, 13.5f, 11, 13.5f, 10, 22, 19.5f, 10, 13, 10); break;
            case "code": poly(false, 8, 7, 3, 12, 8, 17); poly(false, 16, 7, 21, 12, 16, 17); line(14, 4, 10, 20); break;
            case "terminal": rect(3, 4, 21, 20, 2.5f); poly(false, 7, 9, 10, 12, 7, 15); line(12, 15, 17, 15); break;
            case "folder": poly(true, 3, 6, 9.5f, 6, 11.5f, 8.5f, 21, 8.5f, 21, 19, 3, 19); line(3, 11, 21, 11); break;
            case "image": rect(3, 4.5f, 21, 19.5f, 2.5f); circle(8.5f, 9.5f, 1.8f); poly(false, 3.5f, 17, 9, 12, 13, 16, 16, 13, 20.5f, 17); break;
            case "video": rect(2.5f, 6.5f, 15, 17.5f, 2.5f); poly(true, 15, 10, 21.5f, 6.8f, 21.5f, 17.2f, 15, 14); break;
            case "music": line(9, 18, 9, 5.5f); line(9, 5.5f, 19.5f, 3.5f); line(19.5f, 3.5f, 19.5f, 16); circle(6.8f, 18, 2.4f); circle(17.3f, 16, 2.4f); break;
            case "scissors": circle(6, 6.5f, 2.6f); circle(6, 17.5f, 2.6f); line(8.2f, 8, 20.5f, 18); line(8.2f, 16, 20.5f, 6); break;
            case "text": line(5, 5.5f, 19, 5.5f); line(12, 5.5f, 12, 19.5f); line(9, 19.5f, 15, 19.5f); line(5, 5.5f, 5, 8); line(19, 5.5f, 19, 8); break;
            case "server": rect(4, 3.5f, 20, 10.5f, 2); rect(4, 13.5f, 20, 20.5f, 2); dot(7.5f, 7); dot(7.5f, 17); line(12, 7, 16.5f, 7); line(12, 17, 16.5f, 17); break;
            case "link": rect(2.5f, 8.5f, 12.5f, 15.5f, 3.5f); rect(11.5f, 8.5f, 21.5f, 15.5f, 3.5f); line(8.5f, 12, 15.5f, 12); break;
            case "game": rect(2.5f, 7.5f, 21.5f, 17.5f, 5); line(6.5f, 12.5f, 10.5f, 12.5f); line(8.5f, 10.5f, 8.5f, 14.5f); dot(15, 11.2f); dot(17.6f, 13.8f); break;
            case "book": curve(12, 6, 10, 4, 7, 4, 3.5f, 5); line(3.5f, 5, 3.5f, 19); curve(3.5f, 19, 7, 18, 10, 18, 12, 20); curve(12, 6, 14, 4, 17, 4, 20.5f, 5); line(20.5f, 5, 20.5f, 19); curve(20.5f, 19, 17, 18, 14, 18, 12, 20); line(12, 6, 12, 20); break;
            case "crescent": arc(11, 12, 8.5f, 70, 220); arc(14.2f, 10.5f, 6.6f, 105, 150); line(17.8f, 4.5f, 17.8f, 9.5f); line(15.3f, 7, 20.3f, 7); break;
            case "cloud": curve(7, 18.5f, 3.5f, 18.5f, 2.5f, 13.5f, 6.5f, 12); curve(6.5f, 12, 6.5f, 6.5f, 14.5f, 5, 16, 10); curve(16, 10, 21, 9.5f, 22, 18.5f, 17, 18.5f); line(7, 18.5f, 17, 18.5f); break;
            case "download": line(12, 3, 12, 15); poly(false, 7, 10.5f, 12, 15.5f, 17, 10.5f); poly(false, 4, 16, 4, 20.5f, 20, 20.5f, 20, 16); break;
            case "branch": circle(6, 5, 2.2f); circle(6, 19, 2.2f); circle(18, 8, 2.2f); line(6, 7.2f, 6, 16.8f); curve(18, 10.2f, 18, 15, 8, 12.5f, 6.8f, 16.8f, 0, 0, 0, 0); break;
            case "bitcoin": circle(12, 12, 9.2f); line(10, 6.5f, 10, 17.5f); line(11.5f, 5, 11.5f, 6.5f); line(11.5f, 17.5f, 11.5f, 19); curve(10, 7, 13.5f, 7, 15.2f, 7.4f, 15.2f, 9.4f); curve(15.2f, 9.4f, 15.2f, 11.4f, 13.5f, 11.8f, 10, 11.8f); curve(10, 11.8f, 14, 11.8f, 16, 12.3f, 16, 14.6f); curve(16, 14.6f, 16, 17, 14, 17.3f, 10, 17.3f); break;
            case "qr": rect(3.5f, 3.5f, 10, 10, 1.2f); rect(14, 3.5f, 20.5f, 10, 1.2f); rect(3.5f, 14, 10, 20.5f, 1.2f); dot(6.7f, 6.7f); dot(17.2f, 6.7f); dot(6.7f, 17.2f); line(14, 14, 14, 17); line(17, 14, 20.5f, 14); line(17, 17.5f, 17, 20.5f); line(20.5f, 17.5f, 20.5f, 20.5f); break;
            case "hash": line(9.5f, 3.5f, 7.5f, 20.5f); line(16.5f, 3.5f, 14.5f, 20.5f); line(4, 9, 20.5f, 9); line(3.5f, 15, 20, 15); break;
            case "gear": circle(12, 12, 3.2f); circle(12, 12, 6.6f); for (int i = 0; i < 8; i++) { double a = Math.PI / 4 * i; line((float) (12 + 6.6 * Math.cos(a)), (float) (12 + 6.6 * Math.sin(a)), (float) (12 + 9.2 * Math.cos(a)), (float) (12 + 9.2 * Math.sin(a))); } break;
            case "box": poly(true, 12, 2.5f, 20.5f, 7, 20.5f, 17, 12, 21.5f, 3.5f, 17, 3.5f, 7); poly(false, 3.5f, 7, 12, 11.5f, 20.5f, 7); line(12, 11.5f, 12, 21.5f); line(7.8f, 4.8f, 16.2f, 9.2f); break;
            case "calc": rect(5, 2.5f, 19, 21.5f, 2.5f); rect(8, 5.5f, 16, 9.5f, 1); dot(9, 13.5f); dot(12, 13.5f); dot(15, 13.5f); dot(9, 17.5f); dot(12, 17.5f); dot(15, 17.5f); break;
            case "translate": poly(false, 2.5f, 20, 6.5f, 9, 10.5f, 20); line(4, 16, 9, 16); line(12.5f, 5.5f, 21.5f, 5.5f); line(17, 3, 17, 5.5f); curve(13.5f, 5.5f, 14.5f, 10.5f, 17.5f, 13.5f, 21.5f, 15); curve(20.5f, 5.5f, 19.5f, 10.5f, 16.5f, 13.5f, 12.5f, 15.5f); break;
            case "star": poly(true, 12, 2.5f, 14.8f, 8.6f, 21.5f, 9.3f, 16.5f, 13.8f, 17.9f, 20.5f, 12, 17.2f, 6.1f, 20.5f, 7.5f, 13.8f, 2.5f, 9.3f, 9.2f, 8.6f); break;
            case "eye": curve(2, 12, 5, 6, 19, 6, 22, 12); curve(22, 12, 19, 18, 5, 18, 2, 12); circle(12, 12, 3.2f); dot(12, 12); break;
            case "target": circle(12, 12, 9); circle(12, 12, 5.2f); dot(12, 12); line(12, 1.5f, 12, 5); line(12, 19, 12, 22.5f); line(1.5f, 12, 5, 12); line(19, 12, 22.5f, 12); break;
            case "gauge": arc(12, 14, 9, 160, 220); line(12, 14, 17, 8.5f); dot(12, 14); line(5, 14, 6.5f, 14); line(17.5f, 14, 19, 14); line(12, 5, 12, 6.5f); break;
            case "pulse": poly(false, 2, 12, 6.5f, 12, 9, 6, 12.5f, 18.5f, 15, 9.5f, 16.8f, 12, 22, 12); break;
            case "chip": rect(6.5f, 6.5f, 17.5f, 17.5f, 2); rect(9.8f, 9.8f, 14.2f, 14.2f, 0.8f); for (float v = 9; v <= 15.1f; v += 3) { line(v, 3, v, 6.5f); line(v, 17.5f, v, 21); line(3, v, 6.5f, v); line(17.5f, v, 21, v); } break;
            case "list": dot(4.5f, 6); dot(4.5f, 12); dot(4.5f, 18); line(8.5f, 6, 20, 6); line(8.5f, 12, 20, 12); line(8.5f, 18, 16, 18); break;
            case "check": circle(12, 12, 9); poly(false, 7.5f, 12.5f, 10.5f, 15.5f, 16.5f, 9); break;
            case "nodes": circle(12, 5, 2.4f); circle(5, 18, 2.4f); circle(19, 18, 2.4f); line(11, 7.2f, 6.2f, 15.8f); line(13, 7.2f, 17.8f, 15.8f); line(7.4f, 18, 16.6f, 18); break;
            case "wand": line(3.5f, 20.5f, 14.5f, 9.5f); line(13, 8, 16, 11); poly(false, 18, 3, 18.6f, 5.4f, 21, 6, 18.6f, 6.6f, 18, 9, 17.4f, 6.6f, 15, 6, 17.4f, 5.4f, 18, 3); dot(20.5f, 11); dot(10.5f, 4); break;
            case "grid": rect(3.5f, 3.5f, 10.5f, 10.5f, 2); rect(13.5f, 3.5f, 20.5f, 10.5f, 2); rect(3.5f, 13.5f, 10.5f, 20.5f, 2); rect(13.5f, 13.5f, 20.5f, 20.5f, 2); break;
            case "health": poly(false, 2, 13, 6, 13, 8.5f, 8, 11.5f, 18, 14, 11, 15.5f, 13, 22, 13); circle(12, 12, 10); break;
            case "osint": circle(10.5f, 10.5f, 6.5f); line(15.3f, 15.3f, 20.5f, 20.5f); circle(10.5f, 9, 2); curve(7, 14.2f, 7.5f, 12.4f, 9, 11.8f, 10.5f, 11.8f, 12, 11.8f, 13.5f, 12.4f, 14, 14.2f); break;
            case "monitor": rect(2.5f, 4, 21.5f, 16, 2.2f); line(12, 16, 12, 19.8f); line(7.5f, 20, 16.5f, 20); poly(false, 8, 8.5f, 10.5f, 11, 8, 13.5f); line(12.5f, 13.5f, 16, 13.5f); break;
            case "onion": curve(12, 21.5f, 5, 21.5f, 3.5f, 14, 9.5f, 9); curve(12, 21.5f, 19, 21.5f, 20.5f, 14, 14.5f, 9); curve(9.5f, 9, 11, 7, 11, 5, 10, 2.5f); curve(14.5f, 9, 13, 7, 13.5f, 5, 14.5f, 3); curve(12, 21.5f, 8.5f, 18, 9, 13, 12, 10.5f); curve(12, 21.5f, 15.5f, 18, 15, 13, 12, 10.5f); break;
            case "refresh": arc(12, 12, 8.5f, 20, 250); poly(false, 20.5f, 4.5f, 20.2f, 10, 14.8f, 9.6f); break;
            case "upgrade": circle(12, 12, 9.2f); line(12, 17, 12, 7.5f); poly(false, 8, 11.2f, 12, 7.2f, 16, 11.2f); break;
            case "broom": line(19.5f, 3.5f, 11, 12); poly(true, 8.5f, 10.5f, 13.5f, 15.5f, 9.5f, 21, 3, 20.5f, 3.5f, 14.5f); line(6.5f, 17, 8.5f, 19); break;
            case "media": rect(2.5f, 5, 21.5f, 19, 2.5f); poly(true, 10, 9, 15.5f, 12, 10, 15); line(2.5f, 8.5f, 21.5f, 8.5f); break;
            default: poly(true, 13.5f, 2, 4.5f, 13.5f, 11, 13.5f, 10, 22, 19.5f, 10, 13, 10);
        }
    }

    private void oval(float l, float t, float r, float b) {
        RectF q = new RectF(X(l), Y(t), X(r), Y(b));
        cv.drawOval(q, glow); cv.drawOval(q, p);
    }
}
