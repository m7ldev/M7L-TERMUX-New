package com.termux.app;

import android.content.Context;
import android.net.DhcpInfo;
import android.net.wifi.WifiManager;
import android.util.Base64;

import com.termux.shared.termux.TermuxConstants;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.io.OutputStreamWriter;
import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.HttpURLConnection;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.MulticastSocket;
import java.net.Socket;
import java.net.URL;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * M7L Network engine (native): root shell, LAN scan, device database, vendors,
 * UPnP, speed test, Wi-Fi channels, security audit and router drivers.
 * Works on the user's OWN network only.
 */
public final class M7LNet {

    public static final String HOME = TermuxConstants.TERMUX_HOME_DIR_PATH;
    public static final String PREFIX = TermuxConstants.TERMUX_PREFIX_DIR_PATH;
    public static final File DIR = new File(HOME + "/.m7l/net");
    public static final File DEV_DB = new File(DIR, "devices.json");
    public static final File EVENTS = new File(DIR, "events.log");
    public static final File OUTAGES = new File(DIR, "outages.log");
    public static final File SPEEDS = new File(DIR, "speed.csv");
    public static final File CFG = new File(DIR, "monitor.json");
    public static final File ROUTER = new File(DIR, "router.json");
    public static final String UA = "Mozilla/5.0 (Linux; Android 14) M7L-Net";

    private M7LNet() {}

    static { try { DIR.mkdirs(); } catch (Exception ignored) {} }

    // =========================================================== root shell (one grant, many commands)
    private static Process suProc;
    private static BufferedWriter suIn;
    private static BufferedReader suOut;
    private static Boolean rooted;
    private static int seq = 0;

    public static synchronized boolean hasRoot() {
        if (rooted != null) return rooted;
        String r = su("id", 20);
        rooted = r.contains("uid=0");
        return rooted;
    }

    public static synchronized void resetRoot() { rooted = null; closeSu(); }

    private static void closeSu() {
        try { if (suProc != null) suProc.destroy(); } catch (Exception ignored) {}
        suProc = null; suIn = null; suOut = null;
    }

    private static boolean openSu() {
        if (suProc != null) return true;
        String[] cands = {"su", "/system/bin/su", "/system/xbin/su", "/sbin/su", "/debug_ramdisk/su", "/su/bin/su"};
        for (String c : cands) {
            try {
                suProc = Runtime.getRuntime().exec(c);
                suIn = new BufferedWriter(new OutputStreamWriter(suProc.getOutputStream()));
                suOut = new BufferedReader(new InputStreamReader(suProc.getInputStream()));
                suIn.write("export PATH=" + PREFIX + "/bin:/system/bin:/system/xbin:$PATH\n");
                suIn.flush();
                return true;
            } catch (Exception e) { closeSu(); }
        }
        return false;
    }

    /** Run a command as root, return stdout (empty when no root). */
    public static synchronized String su(String cmd, int timeoutSec) {
        if (rooted != null && !rooted) return "";
        if (!openSu()) { rooted = false; return ""; }
        final String mark = "__M7L_END_" + (++seq) + "__";
        final StringBuilder sb = new StringBuilder();
        try {
            suIn.write("( " + cmd + " ) 2>/dev/null; echo " + mark + "\n");
            suIn.flush();
            final boolean[] done = {false};
            Thread t = new Thread(() -> {
                try {
                    String l;
                    while ((l = suOut.readLine()) != null) {
                        if (l.contains(mark)) { done[0] = true; break; }
                        sb.append(l).append('\n');
                    }
                } catch (Exception ignored) {}
            });
            t.start();
            t.join(timeoutSec * 1000L);
            if (!done[0]) { closeSu(); if (sb.length() == 0 && rooted == null) rooted = false; }
        } catch (Exception e) { closeSu(); }
        return sb.toString();
    }

    // =========================================================== small utils
    public static String read(File f) {
        try (InputStream in = new FileInputStream(f)) {
            ByteArrayOutputStream bo = new ByteArrayOutputStream();
            byte[] b = new byte[8192]; int n;
            while ((n = in.read(b)) > 0) bo.write(b, 0, n);
            return bo.toString("UTF-8");
        } catch (Exception e) { return ""; }
    }

    public static void write(File f, String s, boolean append) {
        try (FileOutputStream o = new FileOutputStream(f, append)) { o.write(s.getBytes(StandardCharsets.UTF_8)); } catch (Exception ignored) {}
        try { f.setReadable(false, false); f.setReadable(true, true); } catch (Exception ignored) {}
    }

    public static JSONObject jload(File f) {
        try { return new JSONObject(read(f)); } catch (Exception e) { return new JSONObject(); }
    }

    public static void jsave(File f, JSONObject o) {
        try { write(f, o.toString(1), false); } catch (Exception ignored) {}
    }

    public static long now() { return System.currentTimeMillis() / 1000; }

    public static String http(String url, String method, String body, Map<String, String> headers, int timeoutMs) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setConnectTimeout(timeoutMs); c.setReadTimeout(timeoutMs);
        c.setInstanceFollowRedirects(true);
        c.setRequestProperty("User-Agent", UA);
        if (headers != null) for (Map.Entry<String, String> e : headers.entrySet()) c.setRequestProperty(e.getKey(), e.getValue());
        if (method != null) c.setRequestMethod(method);
        if (body != null) {
            c.setDoOutput(true);
            try (OutputStream o = c.getOutputStream()) { o.write(body.getBytes(StandardCharsets.UTF_8)); }
        }
        int code = c.getResponseCode();
        InputStream in = code >= 400 ? c.getErrorStream() : c.getInputStream();
        String s = "";
        if (in != null) {
            ByteArrayOutputStream bo = new ByteArrayOutputStream();
            byte[] b = new byte[8192]; int n;
            while ((n = in.read(b)) > 0 && bo.size() < 3_000_000) bo.write(b, 0, n);
            s = bo.toString("UTF-8");
        }
        if (code >= 400) throw new HttpError(code, s, c.getHeaderField("WWW-Authenticate"));
        return s;
    }

    public static String get(String url) throws Exception { return http(url, null, null, null, 8000); }

    public static class HttpError extends Exception {
        public final int code; public final String body; public final String auth;
        HttpError(int c, String b, String a) { super("HTTP " + c); code = c; body = b; auth = a; }
    }

    public static boolean tcp(String host, int port, int ms) {
        try (Socket s = new Socket()) { s.connect(new InetSocketAddress(host, port), ms); return true; } catch (Exception e) { return false; }
    }

    public static String fmtMac(String m) {
        if (m == null) return "";
        String h = m.replaceAll("[^0-9a-fA-F]", "").toLowerCase(Locale.ROOT);
        if (h.length() != 12) return "";
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < 12; i += 2) { if (i > 0) sb.append(':'); sb.append(h, i, i + 2); }
        return sb.toString();
    }

    public static String md5(String s) {
        try {
            byte[] d = MessageDigest.getInstance("MD5").digest(s.getBytes(StandardCharsets.UTF_8));
            StringBuilder sb = new StringBuilder();
            for (byte b : d) sb.append(String.format("%02x", b));
            return sb.toString();
        } catch (Exception e) { return ""; }
    }

    // =========================================================== my network
    public static class NetInfo {
        public String iface = "wlan0", ip = "", gw = "", base = ""; public int prefix = 24;
        public String cidr() { return base + ".0/" + prefix; }
    }

    public static NetInfo myNet(Context ctx) {
        NetInfo n = new NetInfo();
        if (hasRoot()) {
            String out = su("ip -4 -o addr show", 15);
            Matcher m = Pattern.compile("(?m)^\\d+:\\s+(\\S+)\\s+inet\\s+(\\d+\\.\\d+\\.\\d+\\.\\d+)/(\\d+)").matcher(out);
            while (m.find()) {
                String ifc = m.group(1), ip = m.group(2);
                if (ifc.equals("lo") || ifc.startsWith("rmnet") || ifc.startsWith("ccmni") || ifc.startsWith("dummy") || ifc.startsWith("tun") || ifc.startsWith("v4-")) continue;
                if (!ip.matches("^(10\\.|192\\.168\\.|172\\.(1[6-9]|2\\d|3[01])\\.).*")) continue;
                if (n.ip.isEmpty() || ifc.startsWith("wlan")) { n.iface = ifc; n.ip = ip; n.prefix = Integer.parseInt(m.group(3)); }
            }
            String rt = su("ip route show table all", 15);
            Matcher g = Pattern.compile("default via (\\d+\\.\\d+\\.\\d+\\.\\d+) dev " + Pattern.quote(n.iface)).matcher(rt);
            if (g.find()) n.gw = g.group(1);
        }
        if (n.ip.isEmpty() && ctx != null) {
            try {
                WifiManager wm = (WifiManager) ctx.getApplicationContext().getSystemService(Context.WIFI_SERVICE);
                DhcpInfo d = wm.getDhcpInfo();
                if (d != null && d.ipAddress != 0) { n.ip = ipStr(d.ipAddress); if (d.gateway != 0) n.gw = ipStr(d.gateway); }
            } catch (Exception ignored) {}
        }
        if (n.ip.isEmpty()) return null;
        n.base = n.ip.substring(0, n.ip.lastIndexOf('.'));
        if (n.gw.isEmpty()) n.gw = n.base + ".1";
        return n;
    }

    static String ipStr(int a) { return (a & 255) + "." + ((a >> 8) & 255) + "." + ((a >> 16) & 255) + "." + ((a >> 24) & 255); }

    // =========================================================== vendors / kinds
    private static final Map<String, String> OUI = new HashMap<>();

    public static String vendor(String mac) {
        if (mac == null || mac.length() < 8) return "";
        char c = Character.toUpperCase(mac.charAt(1));
        if (c == '2' || c == '6' || c == 'A' || c == 'E') return "Private (random) MAC";
        synchronized (OUI) {
            if (OUI.isEmpty()) {
                for (String f : new String[]{PREFIX + "/share/nmap/nmap-mac-prefixes", PREFIX + "/share/arp-scan/ieee-oui.txt"}) {
                    try (BufferedReader r = new BufferedReader(new InputStreamReader(new FileInputStream(f)))) {
                        String l;
                        while ((l = r.readLine()) != null) {
                            l = l.trim();
                            int sp = l.indexOf(' '), tb = l.indexOf('\t');
                            int i = sp < 0 ? tb : tb < 0 ? sp : Math.min(sp, tb);
                            if (i == 6) OUI.put(l.substring(0, 6).toUpperCase(Locale.ROOT), l.substring(7).trim());
                        }
                    } catch (Exception ignored) {}
                }
                JSONObject cache = jload(new File(DIR, "oui_cache.json"));
                for (Iterator<String> it = cache.keys(); it.hasNext(); ) { String k = it.next(); OUI.put(k, cache.optString(k)); }
                if (OUI.isEmpty()) OUI.put("-", "-");
            }
            String v = OUI.get(mac.replace(":", "").substring(0, 6).toUpperCase(Locale.ROOT));
            return v == null ? "" : v;
        }
    }

    /** Online vendor lookup for unknown MACs (cached). */
    public static String vendorOnline(String mac) {
        String v = vendor(mac);
        if (!v.isEmpty()) return v;
        try {
            v = get("https://api.macvendors.com/" + mac.substring(0, 8)).trim();
            if (!v.isEmpty() && !v.toLowerCase(Locale.ROOT).contains("error")) {
                JSONObject c = jload(new File(DIR, "oui_cache.json"));
                String k = mac.replace(":", "").substring(0, 6).toUpperCase(Locale.ROOT);
                c.put(k, v); jsave(new File(DIR, "oui_cache.json"), c);
                synchronized (OUI) { OUI.put(k, v); }
                return v;
            }
        } catch (Exception ignored) {}
        return "";
    }

    private static final String[][] KINDS = {
        {"apple", "📱", "Apple"}, {"samsung", "📱", "Samsung"}, {"xiaomi|redmi", "📱", "Xiaomi"}, {"huawei device|honor", "📱", "Huawei"},
        {"oppo|vivo|realme|oneplus|guangdong", "📱", "Android"}, {"hikvision|dahua|ezviz|uniview|reolink|imou", "📷", "Camera"},
        {"espressif|tuya|shelly|sonoff|broadlink|lumi|aqara", "🔌", "Smart home"}, {"amazon", "🔊", "Amazon"},
        {"google", "📺", "Google"}, {"sony", "🎮", "Sony"}, {"nintendo", "🎮", "Nintendo"}, {"microsoft", "🎮", "Microsoft"},
        {"lg electronics|lg innotek|tcl|hisense|roku|skyworth", "📺", "Smart TV"}, {"hewlett|hp inc|canon|epson|brother|xerox", "🖨", "Printer"},
        {"intel|realtek|liteon|lite-on|azurewave|cloud network|hon hai|foxconn|dell|lenovo|asustek|micro-star|gigabyte", "💻", "PC"},
        {"tp-link|tplink|zte|nokia|netgear|d-link|tenda|mikrotik|ubiquiti|cisco|linksys|mercusys|fiberhome|huawei tech", "📡", "Router"},
        {"raspberry", "🖥", "Raspberry Pi"}, {"private", "📱", "Phone"}};

    /** [icon, type] */
    public static String[] kind(String vendor, String host) {
        String t = (vendor + " " + host).toLowerCase(Locale.ROOT);
        for (String[] k : KINDS) if (Pattern.compile(k[0]).matcher(t).find()) return new String[]{k[1], k[2]};
        if (t.matches(".*(iphone|ipad|galaxy|android|redmi|phone).*")) return new String[]{"📱", "Phone"};
        if (t.matches(".*(desktop|laptop|pc|win).*")) return new String[]{"💻", "PC"};
        return new String[]{"❔", ""};
    }

    // =========================================================== device
    public static class Device {
        public String mac = "", ip = "", host = "", vendor = "", name = "";
        public boolean trusted, online, isNew, router, me, blocked;
        public long bytes;
        public long first, last;
        public float angle, dist;   // radar position
        public String label() { return !name.isEmpty() ? name : !host.isEmpty() ? host : !vendor.isEmpty() ? vendor : ip; }
        public String key() { return mac.isEmpty() ? ip : mac; }
    }

    public interface ScanListener {
        void log(String line);
        void progress(int pct, String status);
        void found(Device d);
    }

    public static JSONObject db() { return jload(DEV_DB); }

    /** Full LAN scan. Calls listener as devices appear (for the radar animation). */
    public static List<Device> scan(Context ctx, ScanListener L) {
        List<Device> out = new ArrayList<>();
        Map<String, Device> map = new LinkedHashMap<>();
        boolean root = hasRoot();
        L.progress(1, "INIT");
        L.log("[*] M7L NET DEFENSE // scan engine v2");
        L.log(root ? "[+] root access ........ GRANTED" : "[!] root access ........ DENIED (limited mode)");
        NetInfo n = myNet(ctx);
        if (n == null) { L.log("[x] not connected to a Wi-Fi / LAN"); L.progress(100, "NO NETWORK"); return out; }
        L.log("[*] interface " + n.iface + "  ip " + n.ip + "/" + n.prefix);
        L.log("[*] gateway " + n.gw + "  target " + n.cidr());
        JSONObject known = db();
        String arp = PREFIX + "/bin/arp-scan";
        if (root && new File(arp).exists()) {
            L.log("[>] arp-scan sweep ...");
            L.progress(5, "ARP SWEEP");
            String o = su(arp + " -l -I " + n.iface + " -q -g -r 2", 120);
            Matcher m = Pattern.compile("(?m)^(\\d+\\.\\d+\\.\\d+\\.\\d+)\\s+([0-9a-fA-F:]{17})").matcher(o);
            while (m.find()) addDev(map, m.group(2).toLowerCase(Locale.ROOT), m.group(1), n, known, L);
        }
        int chunks = 8;
        for (int c = 0; c < chunks; c++) {
            int a = c * 32 + 1, b = Math.min(254, a + 31);
            L.progress(8 + c * 9, "PROBING " + n.base + "." + a + "-" + b);
            L.log(String.format(Locale.ROOT, "[>] probe %s.%d-%d", n.base, a, b));
            if (root) {
                su("for i in $(seq " + a + " " + b + "); do ping -c1 -W1 " + n.base + ".$i >/dev/null 2>&1 & done; wait", 20);
                readNeigh(map, n, known, L);
            } else {
                ExecutorService ex = Executors.newFixedThreadPool(32);
                List<Future<Boolean>> fs = new ArrayList<>();
                List<String> ips = new ArrayList<>();
                for (int i = a; i <= b; i++) {
                    final String ip = n.base + "." + i;
                    ips.add(ip);
                    fs.add(ex.submit(() -> tcp(ip, 80, 400) || tcp(ip, 443, 300) || tcp(ip, 53, 250) || tcp(ip, 62078, 250) || InetAddress.getByName(ip).isReachable(400)));
                }
                for (int i = 0; i < fs.size(); i++) {
                    try { if (fs.get(i).get(3, TimeUnit.SECONDS)) addDev(map, "", ips.get(i), n, known, L); } catch (Exception ignored) {}
                }
                ex.shutdownNow();
            }
        }
        if (root) { L.progress(82, "ARP TABLE"); su("sleep 1", 5); readNeigh(map, n, known, L); }
        L.progress(86, "RESOLVING NAMES");
        L.log("[>] resolving host names (DNS / NetBIOS) ...");
        ExecutorService ex = Executors.newFixedThreadPool(16);
        List<Future<?>> fs = new ArrayList<>();
        for (Device d : map.values()) fs.add(ex.submit(() -> {
            if (d.host.isEmpty()) {
                try { String h = InetAddress.getByName(d.ip).getCanonicalHostName(); if (h != null && !h.equals(d.ip)) d.host = h; } catch (Exception ignored) {}
                if (d.host.isEmpty()) d.host = nbName(d.ip);
            }
        }));
        for (Future<?> f : fs) { try { f.get(6, TimeUnit.SECONDS); } catch (Exception ignored) {} }
        ex.shutdownNow();
        // save database
        long t = now();
        for (Device d : map.values()) {
            JSONObject k = known.optJSONObject(d.key());
            try {
                if (k == null) { k = new JSONObject(); k.put("first", t); k.put("trusted", false); known.put(d.key(), k); }
                k.put("last", t); k.put("ip", d.ip);
                if (!d.vendor.isEmpty()) k.put("vendor", d.vendor);
                if (!d.host.isEmpty()) k.put("host", d.host);
            } catch (Exception ignored) {}
            out.add(d);
        }
        jsave(DEV_DB, known);
        Collections.sort(out, (x, y) -> Integer.compare(lastOctet(x.ip), lastOctet(y.ip)));
        int unk = 0;
        for (Device d : out) if (!d.trusted && !d.router && !d.me) unk++;
        L.log("[✔] scan complete: " + out.size() + " devices, " + unk + " not trusted");
        L.progress(100, "COMPLETE");
        return out;
    }

    static int lastOctet(String ip) { try { return Integer.parseInt(ip.substring(ip.lastIndexOf('.') + 1)); } catch (Exception e) { return 999; } }

    private static void readNeigh(Map<String, Device> map, NetInfo n, JSONObject known, ScanListener L) {
        String o = su("ip neigh show", 15);
        Matcher m = Pattern.compile("(?m)^(\\d+\\.\\d+\\.\\d+\\.\\d+)\\s+dev\\s+" + Pattern.quote(n.iface) + "\\s+lladdr\\s+([0-9a-f:]{17})\\s+(\\w+)").matcher(o);
        while (m.find()) {
            if ("FAILED".equals(m.group(3)) || "INCOMPLETE".equals(m.group(3))) continue;
            addDev(map, m.group(2), m.group(1), n, known, L);
        }
    }

    private static void addDev(Map<String, Device> map, String mac, String ip, NetInfo n, JSONObject known, ScanListener L) {
        String key = mac.isEmpty() ? ip : mac;
        if (map.containsKey(key) || mac.equals("00:00:00:00:00:00") || mac.equals("ff:ff:ff:ff:ff:ff")) return;
        Device d = new Device();
        d.mac = mac; d.ip = ip; d.online = true;
        d.vendor = mac.isEmpty() ? "" : vendor(mac);
        d.router = ip.equals(n.gw); d.me = ip.equals(n.ip);
        JSONObject k = known.optJSONObject(key);
        if (k != null) { d.name = k.optString("name"); d.trusted = k.optBoolean("trusted"); d.first = k.optLong("first"); if (d.host.isEmpty()) d.host = k.optString("host"); }
        else d.isNew = true;
        int h = Math.abs(key.hashCode());
        d.angle = (h % 3600) / 10f;
        d.dist = d.router ? 0.12f : 0.3f + (h / 3600 % 60) / 100f;
        map.put(key, d);
        String[] kd = kind(d.vendor, d.host);
        L.log(String.format(Locale.ROOT, "[+] %-15s %s  %s %s%s", ip, mac.isEmpty() ? "--:--:--:--:--:--" : mac, kd[0],
            d.label(), d.router ? "  [GATEWAY]" : d.me ? "  [THIS PHONE]" : d.isNew ? "  [NEW]" : !d.trusted ? "  [UNTRUSTED]" : ""));
        L.found(d);
    }

    /** NetBIOS computer name (Windows / Samba). */
    public static String nbName(String ip) {
        try (DatagramSocket s = new DatagramSocket()) {
            s.setSoTimeout(700);
            byte[] q = {0x13, 0x37, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0x20};
            byte[] nm = "CKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA".getBytes();
            byte[] tail = {0, 0, 0x21, 0, 1};
            byte[] pk = new byte[q.length + nm.length + tail.length];
            System.arraycopy(q, 0, pk, 0, q.length); System.arraycopy(nm, 0, pk, q.length, nm.length); System.arraycopy(tail, 0, pk, q.length + nm.length, tail.length);
            s.send(new DatagramPacket(pk, pk.length, InetAddress.getByName(ip), 137));
            byte[] buf = new byte[1024];
            DatagramPacket r = new DatagramPacket(buf, buf.length);
            s.receive(r);
            if (r.getLength() > 72) return new String(buf, 57, 15, StandardCharsets.US_ASCII).trim();
        } catch (Exception ignored) {}
        return "";
    }

    public static void setDevice(String key, String field, Object value) {
        JSONObject db = db();
        try {
            JSONObject k = db.optJSONObject(key);
            if (k == null) { k = new JSONObject(); k.put("first", now()); db.put(key, k); }
            if (value == null) db.remove(key); else k.put(field, value);
        } catch (Exception ignored) {}
        jsave(DEV_DB, db);
    }

    public static void logEvent(String kind, String mac, String ip, String name) {
        write(EVENTS, now() + "\t" + kind + "\t" + mac + "\t" + ip + "\t" + name.replace('\t', ' ') + "\n", true);
    }

    // =========================================================== ports
    public static final int[][] PORTS = {{21}, {22}, {23}, {53}, {80}, {139}, {443}, {445}, {554}, {631}, {1883}, {3389}, {5000}, {5353}, {5555}, {7547}, {8000}, {8008}, {8080}, {8443}, {8888}, {9100}, {62078}, {49152}, {37777}, {8009}, {1900}, {3306}, {5900}, {10000}};
    public static final Map<Integer, String> PORT_NAMES = new HashMap<>();
    static {
        String[] s = {"21:FTP", "22:SSH", "23:Telnet ⚠", "53:DNS", "80:Web", "139:NetBIOS", "443:Web HTTPS", "445:SMB ⚠", "554:RTSP camera ⚠", "631:Printer",
            "1883:MQTT", "3389:Remote desktop ⚠", "5000:UPnP/Web", "5353:mDNS", "5555:Android ADB ⚠", "7547:TR-069", "8000:Web", "8008:Chromecast", "8080:Web",
            "8443:Web", "8888:Web", "9100:Printer", "62078:iPhone sync", "49152:UPnP", "37777:DVR camera", "8009:Chromecast", "1900:UPnP", "3306:MySQL ⚠", "5900:VNC ⚠", "10000:Webmin"};
        for (String x : s) { String[] p = x.split(":", 2); PORT_NAMES.put(Integer.parseInt(p[0]), p[1]); }
    }

    public static List<Integer> openPorts(String ip) {
        ExecutorService ex = Executors.newFixedThreadPool(15);
        List<Integer> res = Collections.synchronizedList(new ArrayList<>());
        List<Future<?>> fs = new ArrayList<>();
        for (int[] p : PORTS) fs.add(ex.submit(() -> { if (tcp(ip, p[0], 600)) res.add(p[0]); }));
        for (Future<?> f : fs) { try { f.get(4, TimeUnit.SECONDS); } catch (Exception ignored) {} }
        ex.shutdownNow();
        Collections.sort(res);
        return res;
    }

    // =========================================================== UPnP
    public static class Igd { public Map<String, String> desc = new LinkedHashMap<>(); public String ctl, st; }

    public static Igd igd(Context ctx) {
        Igd g = new Igd();
        WifiManager.MulticastLock lock = null;
        try {
            WifiManager wm = (WifiManager) ctx.getApplicationContext().getSystemService(Context.WIFI_SERVICE);
            lock = wm.createMulticastLock("m7l"); lock.acquire();
        } catch (Exception ignored) {}
        List<String> locs = new ArrayList<>();
        try (MulticastSocket s = new MulticastSocket()) {
            s.setSoTimeout(2500);
            for (String st : new String[]{"urn:schemas-upnp-org:device:InternetGatewayDevice:1", "ssdp:all"}) {
                byte[] m = ("M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\nMAN: \"ssdp:discover\"\r\nMX: 2\r\nST: " + st + "\r\n\r\n").getBytes();
                s.send(new DatagramPacket(m, m.length, InetAddress.getByName("239.255.255.250"), 1900));
                long end = System.currentTimeMillis() + 2600;
                while (System.currentTimeMillis() < end) {
                    try {
                        byte[] b = new byte[4096];
                        DatagramPacket p = new DatagramPacket(b, b.length);
                        s.receive(p);
                        Matcher mm = Pattern.compile("(?i)location:\\s*(\\S+)").matcher(new String(b, 0, p.getLength()));
                        if (mm.find() && !locs.contains(mm.group(1))) locs.add(mm.group(1));
                    } catch (Exception e) { break; }
                }
                if (!locs.isEmpty()) break;
            }
        } catch (Exception ignored) {}
        try { if (lock != null) lock.release(); } catch (Exception ignored) {}
        for (String loc : locs) {
            try {
                String x = get(loc);
                for (String k : new String[]{"friendlyName", "manufacturer", "modelName", "modelNumber", "modelDescription"}) {
                    Matcher m = Pattern.compile("<" + k + ">(.*?)</" + k + ">", Pattern.DOTALL).matcher(x);
                    if (m.find() && !g.desc.containsKey(k)) g.desc.put(k, m.group(1).trim());
                }
                Matcher sv = Pattern.compile("<service>(.*?)</service>", Pattern.DOTALL).matcher(x);
                while (sv.find()) {
                    String b = sv.group(1);
                    String t = tag(b, "serviceType");
                    if (t.contains("WANIPConnection") || t.contains("WANPPPConnection")) {
                        g.st = t; g.ctl = new URL(new URL(loc), tag(b, "controlURL")).toString();
                        return g;
                    }
                }
            } catch (Exception ignored) {}
        }
        return g;
    }

    public static String tag(String x, String t) {
        Matcher m = Pattern.compile("<" + t + ">(.*?)</" + t + ">", Pattern.DOTALL).matcher(x);
        return m.find() ? m.group(1).trim() : "";
    }

    public static String soap(String url, String st, String action, Map<String, String> args, String authHeader) throws Exception {
        StringBuilder body = new StringBuilder();
        if (args != null) for (Map.Entry<String, String> e : args.entrySet()) body.append('<').append(e.getKey()).append('>').append(e.getValue()).append("</").append(e.getKey()).append('>');
        String env = "<?xml version=\"1.0\"?><s:Envelope xmlns:s=\"http://schemas.xmlsoap.org/soap/envelope/\" s:encodingStyle=\"http://schemas.xmlsoap.org/soap/encoding/\">"
            + "<s:Body><u:" + action + " xmlns:u=\"" + st + "\">" + body + "</u:" + action + "></s:Body></s:Envelope>";
        Map<String, String> h = new HashMap<>();
        h.put("Content-Type", "text/xml; charset=\"utf-8\"");
        h.put("SOAPAction", "\"" + st + "#" + action + "\"");
        if (authHeader != null) h.put("Authorization", authHeader);
        return http(url, "POST", env, h, 10000);
    }

    public static List<Map<String, String>> upnpMappings(Igd g) {
        List<Map<String, String>> out = new ArrayList<>();
        if (g.ctl == null) return out;
        for (int i = 0; i < 64; i++) {
            try {
                Map<String, String> a = new HashMap<>(); a.put("NewPortMappingIndex", "" + i);
                String x = soap(g.ctl, g.st, "GetGenericPortMappingEntry", a, null);
                Map<String, String> m = new LinkedHashMap<>();
                for (String k : new String[]{"Protocol", "ExternalPort", "InternalClient", "InternalPort", "PortMappingDescription", "RemoteHost"}) m.put(k, tag(x, "New" + k));
                out.add(m);
            } catch (Exception e) { break; }
        }
        return out;
    }

    public static void upnpDelete(Igd g, Map<String, String> m) throws Exception {
        Map<String, String> a = new LinkedHashMap<>();
        a.put("NewRemoteHost", m.get("RemoteHost")); a.put("NewExternalPort", m.get("ExternalPort")); a.put("NewProtocol", m.get("Protocol"));
        soap(g.ctl, g.st, "DeletePortMapping", a, null);
    }

    public static String upnpExternalIp(Igd g) {
        try { return tag(soap(g.ctl, g.st, "GetExternalIPAddress", null, null), "NewExternalIPAddress"); } catch (Exception e) { return ""; }
    }

    // =========================================================== speed
    public interface SpeedListener { void update(String phase, double value); }

    public static double[] speedTest(SpeedListener L) {
        double ping = 0;
        int ok = 0;
        for (int i = 0; i < 5; i++) {
            long t = System.nanoTime();
            if (tcp("1.1.1.1", 443, 2000)) { ping += (System.nanoTime() - t) / 1e6; ok++; }
            L.update("ping", ok > 0 ? ping / ok : 0);
        }
        ping = ok > 0 ? ping / ok : 0;
        double down = 0;
        try {
            HttpURLConnection c = (HttpURLConnection) new URL("https://speed.cloudflare.com/__down?bytes=60000000").openConnection();
            c.setRequestProperty("User-Agent", UA); c.setConnectTimeout(8000); c.setReadTimeout(8000);
            InputStream in = c.getInputStream();
            byte[] b = new byte[65536];
            long t0 = System.nanoTime(), n = 0, lastUi = 0;
            while (true) {
                int r = in.read(b);
                if (r <= 0) break;
                n += r;
                long el = System.nanoTime() - t0;
                if (el - lastUi > 150_000_000L) { lastUi = el; down = n * 8 / (el / 1e9) / 1e6; L.update("down", down); }
                if (el > 10_000_000_000L) break;
            }
            in.close();
            down = n * 8 / ((System.nanoTime() - t0) / 1e9) / 1e6;
            L.update("down", down);
        } catch (Exception ignored) {}
        double up = 0;
        try {
            HttpURLConnection c = (HttpURLConnection) new URL("https://speed.cloudflare.com/__up").openConnection();
            c.setRequestProperty("User-Agent", UA); c.setDoOutput(true); c.setFixedLengthStreamingMode(8_000_000);
            c.setConnectTimeout(8000); c.setReadTimeout(15000); c.setRequestMethod("POST");
            OutputStream o = c.getOutputStream();
            byte[] b = new byte[65536];
            long t0 = System.nanoTime(), n = 0, lastUi = 0;
            while (n < 8_000_000) {
                int w = (int) Math.min(b.length, 8_000_000 - n);
                o.write(b, 0, w); n += w;
                long el = System.nanoTime() - t0;
                if (el - lastUi > 150_000_000L) { lastUi = el; up = n * 8 / (el / 1e9) / 1e6; L.update("up", up); }
                if (el > 12_000_000_000L) break;
            }
            o.close();
            c.getResponseCode();
            up = n * 8 / ((System.nanoTime() - t0) / 1e9) / 1e6;
            L.update("up", up);
        } catch (Exception ignored) {}
        write(SPEEDS, now() + "," + String.format(Locale.ROOT, "%.2f", down) + "," + String.format(Locale.ROOT, "%.2f", up) + "," + String.format(Locale.ROOT, "%.0f", ping) + "\n", true);
        return new double[]{ping, down, up};
    }

    // =========================================================== Wi-Fi scan
    public static class Wifi { public String ssid = "", bssid = "", caps = ""; public int freq, rssi, ch; }

    public static int chOf(int f) { return f < 3000 ? (f - 2407) / 5 : f < 5900 ? (f - 5000) / 5 : (f - 5950) / 5; }

    public static List<Wifi> wifiScan(Context ctx) {
        List<Wifi> out = new ArrayList<>();
        try {
            WifiManager wm = (WifiManager) ctx.getApplicationContext().getSystemService(Context.WIFI_SERVICE);
            wm.startScan();
            Thread.sleep(3500);
            for (android.net.wifi.ScanResult r : wm.getScanResults()) {
                Wifi w = new Wifi(); w.ssid = r.SSID; w.bssid = r.BSSID; w.caps = r.capabilities; w.freq = r.frequency; w.rssi = r.level; w.ch = chOf(r.frequency);
                out.add(w);
            }
        } catch (Exception ignored) {}
        if (out.isEmpty() && hasRoot()) {
            String o = su("cmd wifi start-scan; sleep 4; cmd wifi list-scan-results", 30);
            Matcher m = Pattern.compile("(?m)^\\s*([0-9a-f:]{17})\\s+(\\d{4})\\s+(-?\\d+)\\s+\\S+\\s+(.*?)\\s+(\\[.*)$").matcher(o);
            while (m.find()) {
                Wifi w = new Wifi(); w.bssid = m.group(1); w.freq = Integer.parseInt(m.group(2)); w.rssi = Integer.parseInt(m.group(3));
                w.ssid = m.group(4).trim(); w.caps = m.group(5); w.ch = chOf(w.freq);
                out.add(w);
            }
        }
        return out;
    }

    public static String currentBssid(Context ctx) {
        try {
            WifiManager wm = (WifiManager) ctx.getApplicationContext().getSystemService(Context.WIFI_SERVICE);
            String b = wm.getConnectionInfo().getBSSID();
            if (b != null && !b.startsWith("02:00:00")) return b.toLowerCase(Locale.ROOT);
        } catch (Exception ignored) {}
        String o = su("dumpsys wifi | grep -m1 -i 'mWifiInfo'", 15);
        Matcher m = Pattern.compile("BSSID: ([0-9a-f:]{17})").matcher(o);
        return m.find() ? m.group(1) : "";
    }

    // =========================================================== hotspot (root)
    public static List<String> hotspotIfaces() {
        List<String> r = new ArrayList<>();
        Matcher m = Pattern.compile("(?m)^\\d+:\\s+([\\w.-]+)[:@]").matcher(su("ip -o link show", 10));
        while (m.find()) if (m.group(1).matches("(swlan|ap|wlan1|softap|rndis|ncm|bt-pan|wigig).*")) r.add(m.group(1));
        return r;
    }

    public static List<Device> hotspotClients() {
        List<Device> out = new ArrayList<>();
        List<String> ifs = hotspotIfaces();
        if (ifs.isEmpty()) return out;
        su("iptables -N M7L_ACCT; iptables -C FORWARD -j M7L_ACCT || iptables -I FORWARD -j M7L_ACCT", 10);
        String acct = su("iptables -L M7L_ACCT -n -v -x", 10);
        String blocked = su("iptables -L M7L_BLOCK -n", 10).toLowerCase(Locale.ROOT);
        JSONObject known = db();
        Matcher m = Pattern.compile("(?m)^(\\d+\\.\\d+\\.\\d+\\.\\d+) dev (\\S+) lladdr ([0-9a-f:]{17}) (\\w+)").matcher(su("ip neigh show", 10));
        while (m.find()) {
            if (!ifs.contains(m.group(2)) || m.group(4).equals("FAILED")) continue;
            Device d = new Device(); d.ip = m.group(1); d.mac = m.group(3); d.vendor = vendor(d.mac); d.online = true;
            JSONObject k = known.optJSONObject(d.mac);
            if (k != null) { d.name = k.optString("name"); d.trusted = k.optBoolean("trusted"); }
            if (!acct.contains(" " + d.ip + " ")) su("iptables -A M7L_ACCT -s " + d.ip + "; iptables -A M7L_ACCT -d " + d.ip, 10);
            d.blocked = blocked.contains(d.mac);
            out.add(d);
        }
        return out;
    }

    public static long hotspotBytes(String ip) {
        String acct = su("iptables -L M7L_ACCT -n -v -x", 10);
        long b = 0;
        Matcher m = Pattern.compile("(?m)^\\s*\\d+\\s+(\\d+)\\s+all.*?\\b" + Pattern.quote(ip) + "\\b").matcher(acct);
        while (m.find()) b += Long.parseLong(m.group(1));
        return b;
    }

    public static void hotspotBlock(String mac, boolean on) {
        su("iptables -N M7L_BLOCK; iptables -C FORWARD -j M7L_BLOCK || iptables -I FORWARD -j M7L_BLOCK; iptables -C INPUT -j M7L_BLOCK || iptables -I INPUT -j M7L_BLOCK", 10);
        su("iptables -D M7L_BLOCK -m mac --mac-source " + mac + " -j DROP", 10);
        if (on) su("iptables -A M7L_BLOCK -m mac --mac-source " + mac + " -j DROP", 10);
    }

    // =========================================================== router drivers
    /** Last router changes (URL, fields without passwords, reply) – shown and saved when something fails. */
    public static final StringBuilder TRACE = new StringBuilder();

    public static String saveTrace(String why) {
        try {
            File out = new File("/sdcard/Download/M7L TERMUX/router_debug.txt");
            out.getParentFile().mkdirs();
            String t;
            synchronized (TRACE) { t = "M7L ROUTER DEBUG – " + why + "\n\n" + TRACE; }
            try (java.io.FileOutputStream o = new java.io.FileOutputStream(out)) { o.write(t.getBytes(StandardCharsets.UTF_8)); }
            return out.getAbsolutePath();
        } catch (Exception e) { return null; }
    }

    public static abstract class Router {
        public String host, user, pw;
        protected final Map<String, String> cookies = new LinkedHashMap<>();
        public abstract String name();
        public boolean canBlock() { return false; }
        public boolean canReboot() { return true; }
        public abstract void login() throws Exception;
        public abstract List<Device> clients() throws Exception;
        public void block(String mac, boolean on) throws Exception { throw new Exception("not supported"); }
        public abstract void reboot() throws Exception;

        protected String req(String path, String method, String body, Map<String, String> h) throws Exception {
            HttpURLConnection c = (HttpURLConnection) new URL(path.startsWith("http") ? path : "http://" + host + path).openConnection();
            c.setConnectTimeout(9000); c.setReadTimeout(15000); c.setInstanceFollowRedirects(false);
            c.setRequestProperty("User-Agent", UA);
            // the router checks that a change comes from its own page: send that page as Referer
            String ref = "http://" + host + "/";
            Matcher rf = Pattern.compile("RequestFile=([^&]+)").matcher(path);
            if (body != null && rf.find()) ref = "http://" + host + "/" + rf.group(1);
            c.setRequestProperty("Referer", ref);
            c.setRequestProperty("Origin", "http://" + host);
            StringBuilder ck = new StringBuilder();
            for (Map.Entry<String, String> e : cookies.entrySet()) { if (ck.length() > 0) ck.append("; "); ck.append(e.getKey()).append('=').append(e.getValue()); }
            if (ck.length() > 0) c.setRequestProperty("Cookie", ck.toString());
            if (h != null) for (Map.Entry<String, String> e : h.entrySet()) c.setRequestProperty(e.getKey(), e.getValue());
            if (method != null) c.setRequestMethod(method);
            if (body != null) {
                c.setDoOutput(true);
                if (h == null || !h.containsKey("Content-Type")) c.setRequestProperty("Content-Type", "application/x-www-form-urlencoded");
                try (OutputStream o = c.getOutputStream()) { o.write(body.getBytes(StandardCharsets.UTF_8)); }
            }
            int code = c.getResponseCode();
            List<String> sc = c.getHeaderFields().get("Set-Cookie");
            if (sc != null) for (String s : sc) {
                String kv = s.split(";", 2)[0]; int i = kv.indexOf('=');
                if (i > 0) cookies.put(kv.substring(0, i).trim(), kv.substring(i + 1).trim());
            }
            InputStream in = code >= 400 ? c.getErrorStream() : c.getInputStream();
            String r = "";
            if (in != null) {
                ByteArrayOutputStream bo = new ByteArrayOutputStream(); byte[] b = new byte[8192]; int n;
                while ((n = in.read(b)) > 0) bo.write(b, 0, n);
                r = bo.toString("UTF-8");
            }
            if (body == null) synchronized (TRACE) {
                TRACE.append("GET ").append(path).append("  -> HTTP ").append(code).append("  (").append(r.length()).append(" bytes)\n");
            }
            if (body != null) {
                synchronized (TRACE) {
                    String b2 = body.replaceAll("(?i)((?:PreSharedKey|password|pwd|psk|KeyPassphrase)[^=&]*=)[^&]*", "$1***");
                    String txt = r.replaceAll("(?is)<script.*?</script>|<style.*?</style>", " ").replaceAll("(?s)<[^>]+>", " ").replaceAll("\\s+", " ").trim();
                    TRACE.append(method).append(' ').append(path).append("\n  body: ").append(b2.length() > 400 ? b2.substring(0, 400) : b2)
                        .append("\n  -> HTTP ").append(code).append("  ").append(txt.length() > 300 ? txt.substring(0, 300) : txt).append("\n\n");
                    if (TRACE.length() > 12000) TRACE.delete(0, TRACE.length() - 12000);
                }
            }
            if (code >= 400) throw new HttpError(code, r, c.getHeaderField("WWW-Authenticate"));
            return r;
        }

        protected static String enc(String s) { try { return URLEncoder.encode(s, "UTF-8"); } catch (Exception e) { return s; } }
        protected String basic() { return "Basic " + Base64.encodeToString((user + ":" + pw).getBytes(StandardCharsets.UTF_8), Base64.NO_WRAP); }
    }

    public static class OpenWrt extends Router {
        String sid = "00000000000000000000000000000000";
        public String name() { return "OpenWrt / LuCI"; }
        public boolean canBlock() { return true; }
        JSONObject call(String obj, String meth, JSONObject args) throws Exception {
            JSONObject q = new JSONObject().put("jsonrpc", "2.0").put("id", 1).put("method", "call")
                .put("params", new JSONArray().put(sid).put(obj).put(meth).put(args == null ? new JSONObject() : args));
            Map<String, String> h = new HashMap<>(); h.put("Content-Type", "application/json");
            JSONObject r = new JSONObject(req("/ubus", "POST", q.toString(), h));
            JSONArray res = r.optJSONArray("result");
            if (res == null || res.optInt(0) != 0) throw new Exception("ubus " + obj + "." + meth + ": " + r.opt("result") + r.opt("error"));
            return res.optJSONObject(1) == null ? new JSONObject() : res.optJSONObject(1);
        }
        public void login() throws Exception {
            sid = "00000000000000000000000000000000";
            sid = call("session", "login", new JSONObject().put("username", user.isEmpty() ? "root" : user).put("password", pw)).getString("ubus_rpc_session");
        }
        public List<Device> clients() throws Exception {
            Map<String, Device> m = new LinkedHashMap<>();
            try {
                JSONArray l = call("luci-rpc", "getDHCPLeases", null).optJSONArray("dhcp_leases");
                for (int i = 0; l != null && i < l.length(); i++) {
                    JSONObject o = l.getJSONObject(i); Device d = new Device();
                    d.mac = o.optString("macaddr").toLowerCase(Locale.ROOT); d.ip = o.optString("ipaddr"); d.host = o.optString("hostname"); m.put(d.mac, d);
                }
            } catch (Exception ignored) {}
            try {
                JSONObject h = call("luci-rpc", "getHostHints", null);
                for (Iterator<String> it = h.keys(); it.hasNext(); ) {
                    String key = it.next(); String mac = key.toLowerCase(Locale.ROOT); JSONObject o = h.optJSONObject(key);
                    if (o == null) continue;
                    Device d = m.get(mac); if (d == null) { d = new Device(); d.mac = mac; m.put(mac, d); }
                    JSONArray ips = o.optJSONArray("ipaddrs"); if (d.ip.isEmpty() && ips != null && ips.length() > 0) d.ip = ips.optString(0);
                    if (d.host.isEmpty()) d.host = o.optString("name");
                }
            } catch (Exception ignored) {}
            return new ArrayList<>(m.values());
        }
        public void block(String mac, boolean on) throws Exception {
            String nm = "M7L-block-" + mac.replace(":", "");
            JSONObject vals = call("uci", "get", new JSONObject().put("config", "firewall")).optJSONObject("values");
            if (vals != null) for (Iterator<String> it = vals.keys(); it.hasNext(); ) {
                String sec = it.next();
                if (nm.equals(vals.getJSONObject(sec).optString("name"))) call("uci", "delete", new JSONObject().put("config", "firewall").put("section", sec));
            }
            if (on) call("uci", "add", new JSONObject().put("config", "firewall").put("type", "rule").put("values",
                new JSONObject().put("name", nm).put("src", "lan").put("dest", "*").put("src_mac", mac).put("target", "REJECT").put("proto", "all")));
            call("uci", "commit", new JSONObject().put("config", "firewall"));
            try { call("file", "exec", new JSONObject().put("command", "/etc/init.d/firewall").put("params", new JSONArray().put("reload"))); }
            catch (Exception e) { call("rc", "init", new JSONObject().put("name", "firewall").put("action", "reload")); }
        }
        public void reboot() throws Exception { call("system", "reboot", null); }
    }

    public static class MikroTik extends Router {
        public String name() { return "MikroTik RouterOS 7"; }
        public boolean canBlock() { return true; }
        String api(String p, String method, String body) throws Exception {
            Map<String, String> h = new HashMap<>(); h.put("Authorization", basic()); h.put("Content-Type", "application/json");
            return req("/rest" + p, method, body, h);
        }
        public void login() throws Exception { if (user.isEmpty()) user = "admin"; api("/system/identity", null, null); }
        public List<Device> clients() throws Exception {
            Map<String, Device> m = new LinkedHashMap<>();
            JSONArray l = new JSONArray(api("/ip/dhcp-server/lease", null, null));
            for (int i = 0; i < l.length(); i++) {
                JSONObject o = l.getJSONObject(i); Device d = new Device();
                d.mac = o.optString("mac-address").toLowerCase(Locale.ROOT); d.ip = o.optString("address"); d.host = o.optString("host-name");
                d.online = "bound".equals(o.optString("status")); if (!d.mac.isEmpty()) m.put(d.mac, d);
            }
            try {
                JSONArray a = new JSONArray(api("/ip/arp", null, null));
                for (int i = 0; i < a.length(); i++) {
                    JSONObject o = a.getJSONObject(i); String mac = o.optString("mac-address").toLowerCase(Locale.ROOT);
                    if (!mac.isEmpty() && !m.containsKey(mac)) { Device d = new Device(); d.mac = mac; d.ip = o.optString("address"); d.online = true; m.put(mac, d); }
                }
            } catch (Exception ignored) {}
            return new ArrayList<>(m.values());
        }
        public void block(String mac, boolean on) throws Exception {
            JSONArray l = new JSONArray(api("/ip/firewall/filter", null, null));
            for (int i = 0; i < l.length(); i++) {
                JSONObject o = l.getJSONObject(i);
                if ("M7L-block".equals(o.optString("comment")) && mac.equalsIgnoreCase(o.optString("src-mac-address"))) api("/ip/firewall/filter/" + o.optString(".id"), "DELETE", null);
            }
            if (on) api("/ip/firewall/filter", "PUT", new JSONObject().put("chain", "forward").put("src-mac-address", mac.toUpperCase(Locale.ROOT)).put("action", "drop").put("comment", "M7L-block").toString());
        }
        public void reboot() throws Exception { api("/system/reboot", "POST", "{}"); }
    }

    public static class Asus extends Router {
        static final String AUA = "asusrouter-Android-DUTUtil-1.0.0.245";
        String token = "";
        public String name() { return "ASUS (Asuswrt / Merlin)"; }
        Map<String, String> h() { Map<String, String> h = new HashMap<>(); h.put("User-Agent", AUA); if (!token.isEmpty()) h.put("Cookie", "asus_token=" + token); return h; }
        public void login() throws Exception {
            if (user.isEmpty()) user = "admin";
            String a = Base64.encodeToString((user + ":" + pw).getBytes(StandardCharsets.UTF_8), Base64.NO_WRAP);
            JSONObject r = new JSONObject(req("/login.cgi", "POST", "login_authorization=" + enc(a), h()));
            token = r.optString("asus_token");
            if (token.isEmpty()) throw new Exception("login failed");
        }
        public List<Device> clients() throws Exception {
            JSONObject r = new JSONObject(req("/appGet.cgi", "POST", "hook=" + enc("get_clientlist()"), h())).optJSONObject("get_clientlist");
            List<Device> out = new ArrayList<>();
            if (r != null) for (Iterator<String> it = r.keys(); it.hasNext(); ) {
                String k = it.next(); JSONObject o = r.optJSONObject(k);
                if (o == null || !k.contains(":")) continue;
                Device d = new Device(); d.mac = k.toLowerCase(Locale.ROOT); d.ip = o.optString("ip");
                d.host = o.optString("nickName").isEmpty() ? o.optString("name") : o.optString("nickName"); d.online = "1".equals(o.optString("isOnline"));
                out.add(d);
            }
            return out;
        }
        public void reboot() throws Exception { req("/apply.cgi", "POST", "action_mode=reboot", h()); }
    }

    public static class Fritz extends Router {
        public String name() { return "AVM FRITZ!Box (TR-064)"; }
        public boolean canBlock() { return true; }
        String tr(String url, String st, String action, Map<String, String> args) throws Exception {
            String u = "http://" + host + ":49000" + url;
            try { return soap(u, st, action, args, null); }
            catch (HttpError e) {
                if (e.code != 401 || e.auth == null) throw e;
                Map<String, String> p = new HashMap<>();
                Matcher m = Pattern.compile("(\\w+)=\"([^\"]*)\"").matcher(e.auth);
                while (m.find()) p.put(m.group(1), m.group(2));
                String realm = p.get("realm"), nonce = p.get("nonce"), qop = p.containsKey("qop") ? "auth" : null;
                String uri = url, cnonce = md5("" + System.nanoTime()).substring(0, 16), nc = "00000001";
                String ha1 = md5((user.isEmpty() ? "admin" : user) + ":" + realm + ":" + pw), ha2 = md5("POST:" + uri);
                String resp = qop != null ? md5(ha1 + ":" + nonce + ":" + nc + ":" + cnonce + ":auth:" + ha2) : md5(ha1 + ":" + nonce + ":" + ha2);
                String auth = "Digest username=\"" + (user.isEmpty() ? "admin" : user) + "\", realm=\"" + realm + "\", nonce=\"" + nonce + "\", uri=\"" + uri + "\", response=\"" + resp + "\""
                    + (qop != null ? ", qop=auth, nc=" + nc + ", cnonce=\"" + cnonce + "\"" : "") + (p.containsKey("opaque") ? ", opaque=\"" + p.get("opaque") + "\"" : "");
                return soap(u, st, action, args, auth);
            }
        }
        static final String HOSTS = "urn:dslforum-org:service:Hosts:1";
        public void login() throws Exception { tr("/upnp/control/hosts", HOSTS, "GetHostNumberOfEntries", null); }
        public List<Device> clients() throws Exception {
            int n = Integer.parseInt("0" + tag(tr("/upnp/control/hosts", HOSTS, "GetHostNumberOfEntries", null), "NewHostNumberOfEntries"));
            List<Device> out = new ArrayList<>();
            for (int i = 0; i < Math.min(n, 150); i++) {
                Map<String, String> a = new HashMap<>(); a.put("NewIndex", "" + i);
                String x = tr("/upnp/control/hosts", HOSTS, "GetGenericHostEntry", a);
                Device d = new Device(); d.mac = tag(x, "NewMACAddress").toLowerCase(Locale.ROOT); d.ip = tag(x, "NewIPAddress"); d.host = tag(x, "NewHostName");
                d.online = "1".equals(tag(x, "NewActive")); out.add(d);
            }
            return out;
        }
        public void block(String mac, boolean on) throws Exception {
            String ip = "";
            for (Device d : clients()) if (d.mac.equals(mac)) ip = d.ip;
            if (ip.isEmpty()) throw new Exception("device has no IP now");
            Map<String, String> a = new LinkedHashMap<>(); a.put("NewIPv4Address", ip); a.put("NewDisallow", on ? "1" : "0");
            tr("/upnp/control/x_hostfilter", "urn:dslforum-org:service:X_AVM-DE_HostFilter:1", "DisallowWANAccessByIP", a);
        }
        public void reboot() throws Exception { tr("/upnp/control/deviceconfig", "urn:dslforum-org:service:DeviceConfig:1", "Reboot", null); }
    }

    public static class DDWrt extends Router {
        public String name() { return "DD-WRT"; }
        Map<String, String> h() { Map<String, String> h = new HashMap<>(); h.put("Authorization", basic()); return h; }
        public void login() throws Exception { if (user.isEmpty()) user = "root"; req("/Status_Lan.live.asp", null, null, h()); }
        public List<Device> clients() throws Exception {
            String t = req("/Status_Lan.live.asp", null, null, h());
            Map<String, Device> m = new LinkedHashMap<>();
            Matcher a = Pattern.compile("\\{dhcp_leases::(.*?)\\}", Pattern.DOTALL).matcher(t);
            if (a.find()) {
                List<String> v = quoted(a.group(1));
                for (int i = 0; i + 4 < v.size(); i += 5) { Device d = new Device(); d.host = v.get(i); d.ip = v.get(i + 1); d.mac = v.get(i + 2).toLowerCase(Locale.ROOT); m.put(d.mac, d); }
            }
            Matcher b = Pattern.compile("\\{arp_table::(.*?)\\}", Pattern.DOTALL).matcher(t);
            if (b.find()) {
                List<String> v = quoted(b.group(1));
                for (int i = 0; i + 3 < v.size(); i += 4) {
                    String mac = v.get(i + 2).toLowerCase(Locale.ROOT); Device d = m.get(mac);
                    if (d == null) { d = new Device(); d.mac = mac; d.ip = v.get(i + 1); d.host = v.get(i); m.put(mac, d); }
                    d.online = true;
                }
            }
            return new ArrayList<>(m.values());
        }
        static List<String> quoted(String s) { List<String> r = new ArrayList<>(); Matcher m = Pattern.compile("'([^']*)'").matcher(s); while (m.find()) r.add(m.group(1)); return r; }
        public void reboot() throws Exception { req("/apply.cgi", "POST", "submit_button=Management&action=Reboot&change_action=&submit_type=", h()); }
    }

    public static class HuaweiOnt extends Router {
        public String name() { return "Huawei ONT (HG8xxx / EG8xxx – Awasr, Omantel ...)"; }
        public void login() throws Exception {
            if (user.isEmpty()) user = "root";
            cookies.put("Cookie", "body:Language:english:id=-1");
            String tok = req("/asp/GetRandCount.asp", "POST", "", null).trim().replace("﻿", "");
            String r = req("/login.cgi", "POST", "UserName=" + enc(user) + "&PassWord=" + enc(Base64.encodeToString(pw.getBytes(StandardCharsets.UTF_8), Base64.NO_WRAP))
                + "&Language=english&x.X_HW_Token=" + enc(tok), null);
            if (r.matches("(?is).*(loginfailed|incorrect|locked|errorcode).*") && !r.contains("index.asp"))
                throw new Exception("wrong user / password (or locked for a few minutes)");
        }
        public List<Device> clients() throws Exception {
            List<Device> out = new ArrayList<>();
            for (String p : new String[]{"/html/bbsp/common/GetLanUserDevInfo.asp", "/html/bbsp/userdevinfo/userdevinfo.asp"}) {
                String t;
                try { t = req(p, "GET", null, null); } catch (Exception e) { continue; }
                Matcher m = Pattern.compile("new\\s+USERDevice\\((.*?)\\)", Pattern.DOTALL).matcher(t);
                while (m.find()) {
                    List<String> v = new ArrayList<>();
                    Matcher q = Pattern.compile("\"([^\"]*)\"").matcher(m.group(1));
                    while (q.find()) v.add(q.group(1).replace("\\x2e", ".").replace("\\x3a", ":").replace("\\x2d", "-").replace("\\x5f", "_"));
                    Device d = new Device();
                    for (String s : v) {
                        if (d.mac.isEmpty() && !fmtMac(s).isEmpty() && s.matches("(?i)([0-9a-f]{2}[:-]){5}[0-9a-f]{2}")) d.mac = fmtMac(s);
                        else if (d.ip.isEmpty() && s.matches("\\d+\\.\\d+\\.\\d+\\.\\d+")) d.ip = s;
                        else if (s.equalsIgnoreCase("Online")) d.online = true;
                    }
                    for (int i = v.size() - 1; i >= 0; i--) {
                        String s = v.get(i);
                        if (!s.isEmpty() && s.length() < 40 && !s.matches("(?i)[\\d.:a-f-]+|online|offline|eth\\d*|ssid\\d*|dhcp|static|active|inactive|lan\\d*")) { d.host = s; break; }
                    }
                    if (!d.mac.isEmpty()) out.add(d);
                }
                if (!out.isEmpty()) break;
            }
            if (out.isEmpty()) throw new Exception("could not read the device list on this firmware – use the admin page");
            return out;
        }
        public void reboot() throws Exception {
            String t = req("/html/ssmp/devmanage/cfgfile.asp", "GET", null, null);
            Matcher m = Pattern.compile("hwonttoken[^>]*value=\"([^\"]+)\"").matcher(t);
            if (!m.find()) throw new Exception("reboot token not found on this firmware");
            req("/html/ssmp/devmanage/set.cgi?x=InternetGatewayDevice.X_HW_DEBUG.SMP.DM.ResetBoard&RequestFile=html/ssmp/devmanage/cfgfile.asp", "POST", "x.X_HW_Token=" + enc(m.group(1)), null);
        }

        // ---------------------------------------------------------------- Huawei: page helpers
        public boolean canBlock() { return true; }

        static String unesc(String s) {
            StringBuilder b = new StringBuilder();
            for (int i = 0; i < s.length(); i++) {
                char c = s.charAt(i);
                if (c == '\\' && i + 3 < s.length() && s.charAt(i + 1) == 'x') {
                    try { b.append((char) Integer.parseInt(s.substring(i + 2, i + 4), 16)); i += 3; continue; } catch (Exception ignored) {}
                }
                if (c == '\\' && i + 1 < s.length()) { b.append(s.charAt(++i)); continue; }
                b.append(c);
            }
            return b.toString();
        }

        static boolean loggedOut(String h) {
            return h != null && h.length() < 1500 && h.contains("<title>Waiting...</title>") && h.contains("top.location");
        }

        public String page(String path) throws Exception {
            String h = req(path, "GET", null, null);
            if (loggedOut(h)) { login(); h = req(path, "GET", null, null); }
            return h;
        }

        @Override protected String req(String path, String method, String body, Map<String, String> h) throws Exception {
            synchronized (RLOCK) { return super.req(path, method, body, h); }
        }

        static String tokenOf(String h) {
            Matcher m = Pattern.compile("(?i)(?:hwonttoken|onttoken)[^>]*?value=\"([0-9a-f]{16,128})\"").matcher(h);
            if (m.find()) return m.group(1);
            m = Pattern.compile("(?i)value=\"([0-9a-f]{16,128})\"[^>]*?(?:hwonttoken|onttoken)").matcher(h);
            if (m.find()) return m.group(1);
            m = Pattern.compile("(?i)(?:token)\\w*\\s*=\\s*['\"]([0-9a-f]{32,128})['\"]").matcher(h);
            return m.find() ? m.group(1) : "";
        }

        String token(String h) throws Exception {
            String t = tokenOf(h);
            if (t.isEmpty()) t = req("/asp/GetRandCount.asp", "POST", "", null).trim().replace("\uFEFF", "");
            if (!t.matches("(?i)[0-9a-f]{16,128}")) throw new Exception("the router did not give a security token (logged out?) – try again");
            return t;
        }

        /** Parameter names the router's own page uses (x.SSID, x.BeaconType ...). */
        static java.util.Set<String> params(String h) {
            java.util.Set<String> r = new java.util.HashSet<>();
            Matcher m = Pattern.compile("['\"]([a-z])\\.([A-Za-z0-9_]+)['\"]").matcher(h);
            while (m.find()) r.add(m.group(1) + "." + m.group(2));
            return r;
        }

        static String pick(java.util.Set<String> ps, String re, String def) {
            for (String p : ps) if (p.startsWith("x.") && p.substring(2).matches(re)) return p.substring(2);
            return def;
        }

        // ---------------------------------------------------------------- Huawei: Wi-Fi networks (SSIDs)
        public static class WlanNet { public String domain = "", name = "", band = "", fn = ""; public int idx; public boolean named; }

        static final String WB = "html/amp/wlanbasic/WlanBasic.asp";
        String lastWlanPage = "";
        final StringBuilder allWlanText = new StringBuilder();

        /** Find SSID names the router page did not show directly: match names / BSSIDs seen on the air
         *  with the WLANConfiguration.N they sit next to in the router's own page; then local labels. */
        public void fillNames(List<WlanNet> ws, List<Wifi> air) {
            String txt = allWlanText.toString();
            String low = txt.toLowerCase(Locale.ROOT);
            Map<Integer, WlanNet> by = new HashMap<>();
            for (WlanNet w : ws) by.put(w.idx, w);
            Pattern dom = Pattern.compile("WLANConfiguration\\.(\\d+)");
            for (Wifi a : air) {
                if (a.ssid == null || a.ssid.isEmpty()) continue;
                for (String needle : new String[]{"\"" + a.ssid + "\"", "'" + a.ssid + "'", ">" + a.ssid + "<", "=" + a.ssid + "&"}) {
                    int at = txt.indexOf(needle);
                    while (at >= 0) {
                        Matcher m = dom.matcher(txt.substring(Math.max(0, at - 1500), at));
                        int idx = -1;
                        while (m.find()) idx = Integer.parseInt(m.group(1));
                        WlanNet w = by.get(idx);
                        if (w != null && w.name.isEmpty()) w.name = a.ssid;
                        at = txt.indexOf(needle, at + 1);
                    }
                }
                if (a.bssid != null && a.bssid.length() == 17) {
                    for (String bs : new String[]{a.bssid.toLowerCase(Locale.ROOT), a.bssid.toLowerCase(Locale.ROOT).replace(":", "-")}) {
                        int at = low.indexOf(bs);
                        if (at < 0) continue;
                        Matcher m = dom.matcher(txt.substring(Math.max(0, at - 1500), at));
                        int idx = -1;
                        while (m.find()) idx = Integer.parseInt(m.group(1));
                        WlanNet w = by.get(idx);
                        if (w != null && w.name.isEmpty()) w.name = a.ssid;
                    }
                }
            }
            JSONObject lab = cfg().optJSONObject("ssid_labels");
            for (WlanNet w : ws) {
                if (w.name.isEmpty() && lab != null) w.name = lab.optString("" + w.idx);
                if (!w.name.isEmpty()) { w.named = true; }
            }
            // last resort: the phone's own network on the matching band
            String mine = ssid();
            if (!mine.isEmpty()) {
                boolean known = false;
                for (WlanNet w : ws) if (mine.equals(w.name)) known = true;
                if (!known) for (Wifi a : air) if (mine.equals(a.ssid)) {
                    for (WlanNet w : ws) if (w.name.isEmpty() && w.band.equals(a.freq < 3000 ? "2.4G" : "5G") && (w.idx == 1 || w.idx == 5)) { w.name = mine; break; }
                }
            }
        }

        public static void saveLabel(int idx, String name) {
            JSONObject c = cfg();
            try {
                JSONObject l = c.optJSONObject("ssid_labels"); if (l == null) l = new JSONObject();
                l.put("" + idx, name); c.put("ssid_labels", l);
            } catch (Exception ignored) {}
            jsave(CFG, c);
        }

        public List<WlanNet> wlans() throws Exception {
            Map<Integer, WlanNet> m = new java.util.TreeMap<>();
            allWlanText.setLength(0);
            for (String q : new String[]{"2G", "5G"}) {
                String h;
                try { h = page("/" + WB + "?" + q); } catch (Exception e) { continue; }
                lastWlanPage = h;
                allWlanText.append(unesc(h)).append('\n');
                Matcher b = Pattern.compile("new\\s+(\\w+)\\(\\s*\"(InternetGatewayDevice\\.LANDevice\\.1\\.WLANConfiguration\\.(\\d+))\"([^)]*)\\)").matcher(h);
                while (b.find()) {
                    int idx = Integer.parseInt(b.group(3));
                    String fn = b.group(1);
                    String name = "";
                    Matcher qq = Pattern.compile("\"((?:[^\"\\\\]|\\\\.)*)\"").matcher(b.group(4));
                    while (qq.find()) {
                        String v = unesc(qq.group(1));
                        if (!v.isEmpty() && v.length() <= 32 && !v.matches("(?i)\\d+|on|off|true|false|enabled?|disabled?|none|basic|wpa.*|11i|psk.*|aes.*|tkip.*|InternetGatewayDevice.*|[0-9a-f:]{17}|pbc|pin|auto")) { name = v; break; }
                    }
                    WlanNet w = m.get(idx);
                    boolean better = w == null || (w.name.isEmpty() && !name.isEmpty()) || (fn.matches("(?i)stWlan|stWlanInfo|stWlanBasic") && !w.fn.matches("(?i)stWlan|stWlanInfo|stWlanBasic") && !name.isEmpty());
                    if (better) {
                        w = new WlanNet(); w.idx = idx; w.domain = b.group(2); w.name = name; w.fn = fn;
                        // the page lists every SSID: the interface name (ath0-3 = 2.4G, ath4-7 = 5G) or the radio says the band
                        String args = unesc(b.group(4));
                        Matcher ath = Pattern.compile("['\"]ath(\\d+)['\"]").matcher(args);
                        Matcher rad = Pattern.compile("WiFi\\.Radio\\.(\\d)").matcher(args);
                        Matcher ghz = Pattern.compile("['\"](2\\.4G|5G)(?:Hz)?['\"]", Pattern.CASE_INSENSITIVE).matcher(args);
                        if (rad.find()) w.band = "2".equals(rad.group(1)) ? "5G" : "2.4G";
                        else if (ath.find()) w.band = Integer.parseInt(ath.group(1)) >= 4 ? "5G" : "2.4G";
                        else if (ghz.find()) w.band = ghz.group(1).startsWith("5") ? "5G" : "2.4G";
                        else w.band = idx >= 5 ? "5G" : "2.4G";   // HG8145V5: SSID 1-4 = 2.4G, 5-8 = 5G
                        m.put(idx, w);
                    }
                }
            }
            if (m.isEmpty()) {
                String f = saveTrace("wifi list\nlast page (" + lastWlanPage.length() + " bytes): " + lastWlanPage.replaceAll("\\s+", " ").substring(0, Math.min(400, lastWlanPage.length())));
                throw new Exception("could not read the Wi-Fi networks (page " + lastWlanPage.length() + " bytes" + (loggedOut(lastWlanPage) ? ", logged out" : "") + ")"
                    + (f != null ? "\n📄 " + f : ""));
            }
            return new ArrayList<>(m.values());
        }

        /** Change an SSID. Any null argument = keep. */
        /** Router replies of the last "create network" try (shown in the error and in Router inspector). */
        public static final StringBuilder CREATE_LOG = new StringBuilder();

        static String replyText(String r) {
            if (r == null) return "";
            String t = r.replaceAll("(?is)<script.*?</script>", " ").replaceAll("(?s)<[^>]+>", " ").replaceAll("\\s+", " ").trim();
            return t.length() > 220 ? t.substring(0, 220) + "…" : t;
        }

        static void debugSave() {
            try {
                File f = new File(M7LFx.SAVE_ROOT + "/Logs", "router_debug.txt");
                f.getParentFile().mkdirs();
                try (java.io.FileOutputStream o = new java.io.FileOutputStream(f)) { o.write(CREATE_LOG.toString().getBytes("UTF-8")); }
            } catch (Exception ignored) {}
        }

        WlanNet newOne(List<WlanNet> before, int waitMs) throws Exception {
            long until = System.currentTimeMillis() + waitMs;
            while (true) {
                Thread.sleep(2500);
                try {
                    for (WlanNet w : wlans()) {
                        boolean old = false;
                        for (WlanNet o : before) if (o.idx == w.idx) old = true;
                        if (!old) return w;
                    }
                } catch (Exception ignored) {}
                if (System.currentTimeMillis() > until) return null;
            }
        }

        // Requests below are the ones the HG8145V5 admin page itself sends (read from WlanBasic.asp,
        // macfilter.asp and wlanmacfilter.asp on this router).
        static final String WB_RF = "RequestFile=html/amp/wlanbasic/WlanBasic.asp";
        static final String MF = "html/bbsp/macfilter/macfilter.asp";

        String wbPage(boolean five) throws Exception { return page("/" + WB + "?" + (five ? "5G" : "2G")); }

        /** Change an SSID. Any null argument = keep.  set.cgi?y=<WLANConfiguration.N>&z=<…WPS>&k=<…PreSharedKey.1> */
        public void setWlan(WlanNet w, String name, String psk, Boolean hidden, Boolean wps, boolean wpa2aes) throws Exception {
            String h = wbPage(w.band.equals("5G"));
            StringBuilder b = new StringBuilder();
            if (name != null) { b.append("y.SSID=").append(enc(name)).append('&'); saveLabel(w.idx, name); }
            if (hidden != null) b.append("y.SSIDAdvertisementEnabled=").append(hidden ? "0" : "1").append('&');
            if (wpa2aes) b.append("y.BeaconType=11i&y.IEEE11iAuthenticationMode=PSKAuthentication&y.IEEE11iEncryptionModes=AESEncryption&");
            else if (psk != null) b.append("y.BeaconType=WPAand11i&y.X_HW_WPAand11iAuthenticationMode=PSKAuthentication&y.X_HW_WPAand11iEncryptionModes=TKIPandAESEncryption&");
            if (psk != null) b.append("k.PreSharedKey=").append(enc(psk)).append("&y.X_HW_GroupRekey=3600&");
            if (wps != null) b.append("z.Enable=").append(wps ? "1" : "0").append('&');
            b.append("x.X_HW_Token=").append(enc(token(h)));
            String url = "/html/amp/wlanbasic/set.cgi?y=" + w.domain + "&z=" + w.domain + ".WPS"
                + (psk != null ? "&k=" + w.domain + ".PreSharedKey.1" : "") + "&" + WB_RF;
            String r = req(url, "POST", b.toString(), null);
            String err = cgiError(r);
            if (err != null) throw new Exception(err);
        }

        /** Router error text inside a reply page (Huawei shows it with AlertEx / errcode). */
        static String cgiError(String r) {
            if (r == null || r.length() > 6000) return null;
            Matcher m = Pattern.compile("(?i)(?:errcode|error_code)\\s*[=:]\\s*['\"]?(\\d+)").matcher(r);
            if (m.find() && !"0".equals(m.group(1))) return "router error code " + m.group(1);
            m = Pattern.compile("(?i)AlertEx\\(['\"]([^'\"]{4,120})['\"]").matcher(r);
            if (m.find() && !r.contains("WlanBasic") && r.length() < 4000) return m.group(1);
            return null;
        }

        /** Radio the new SSID hangs on (node2G / node5G in the page; Radio.1 = 2.4G, Radio.2 = 5G). */
        static String radioOf(String h, boolean five) {
            Matcher m = Pattern.compile((five ? "node5G" : "node2G") + "\\s*=\\s*['\"]([^'\"]+)['\"]").matcher(h);
            if (m.find()) return m.group(1);
            return "InternetGatewayDevice.LANDevice.1.WiFi.Radio." + (five ? "2" : "1");
        }

        /** add.cgi?y=InternetGatewayDevice.LANDevice.1.WLANConfiguration (y.* fields), then password via set.cgi. */
        public WlanNet createWlan(String name, String psk, boolean five) throws Exception {
            CREATE_LOG.setLength(0);
            List<WlanNet> before;
            try { before = wlans(); } catch (Exception e) { before = new ArrayList<>(); CREATE_LOG.append("list: ").append(e.getMessage()).append('\n'); }
            String h = wbPage(five);
            String body = "y.Enable=1&y.SSIDAdvertisementEnabled=1&y.WMMEnable=1&y.SSID=" + enc(name) + "&y.X_HW_AssociateNum=32&y.LowerLayers="
                + enc(radioOf(h, five)) + "&x.X_HW_Token=" + enc(token(h));
            String r;
            try { r = req("/html/amp/wlanbasic/add.cgi?y=InternetGatewayDevice.LANDevice.1.WLANConfiguration&" + WB_RF, "POST", body, null); }
            catch (HttpError he) { r = "HTTP " + he.getMessage(); }
            CREATE_LOG.append("existing: ");
            for (WlanNet w : before) CREATE_LOG.append(w.idx).append('=').append(w.name).append('/').append(w.band).append(' ');
            CREATE_LOG.append("\nadd.cgi radio=").append(radioOf(h, five)).append(" reply(").append(r.length()).append("): ").append(replyText(r)).append('\n');
            debugSave();
            String err = cgiError(r);
            if (err != null) throw new Exception("the router refused: " + err);
            WlanNet nw = newOne(before, 15000);
            if (nw == null) {
                for (WlanNet w : wlans()) if (name.equals(w.name)) nw = w;
            }
            CREATE_LOG.append("after: ");
            try { for (WlanNet w : wlans()) CREATE_LOG.append(w.idx).append('=').append(w.name).append(' '); } catch (Exception ignored) {}
            debugSave();
            if (nw == null) throw new Exception("the router did not show the new network after 15 s (maybe this band already has 4 networks)");
            nw.band = five ? "5G" : "2.4G";
            Thread.sleep(1500);
            try { setWlan(nw, null, psk, null, false, true); }
            catch (Exception e) { Thread.sleep(2500); setWlan(nw, null, psk, null, false, true); }
            saveLabel(nw.idx, name);
            nw.name = name;
            return nw;
        }

        /** set.cgi?y=…ParallelDelSsid (y.DeleteInstArray=N) and then del.cgi with the SSID domain. */
        public void deleteWlan(WlanNet w) throws Exception {
            String h = wbPage(w.band.equals("5G"));
            req("/html/amp/wlanbasic/set.cgi?y=InternetGatewayDevice.X_HW_DEBUG.AMP.ParallelDelSsid&" + WB_RF, "POST",
                "y.DeleteInstArray=" + w.idx + "&x.X_HW_Token=" + enc(token(h)), null);
            h = wbPage(w.band.equals("5G"));
            String r = req("/html/amp/wlanbasic/del.cgi?" + WB_RF, "POST", enc(w.domain) + "=&x.X_HW_Token=" + enc(token(h)), null);
            String err = cgiError(r);
            if (err != null) throw new Exception(err);
        }

        // ---------------------------------------------------------------- Huawei: MAC filter (block internet)
        static final String[] MF_PAGES = {MF, "html/bbsp/wlanmacfilter/wlanmacfilter.asp"};

        String findPage(String re, String[] guesses) {
            for (String c : guesses) {
                try { String h = page("/" + c); if (h.contains("cgi?") || h.contains("Form")) return c; } catch (Exception ignored) {}
            }
            return null;
        }

        /** Entries of the router's MAC filter: {domain, MAC, alias}. Only the real list, not the device picker of the page. */
        public List<String[]> blocked() throws Exception {
            List<String[]> out = new ArrayList<>();
            String h = page("/" + MF);
            Matcher e = Pattern.compile("['\"](InternetGatewayDevice\\.X_HW_Security\\.MacFilter\\.\\d+)['\"]([^)]*)\\)").matcher(h);
            while (e.find()) {
                String args = unesc(e.group(2));
                Matcher mm = Pattern.compile("([0-9A-Fa-f]{2}(?:[:-][0-9A-Fa-f]{2}){5})").matcher(args);
                if (!mm.find()) continue;
                String mac = mm.group(1).toUpperCase(Locale.ROOT).replace('-', ':');
                String alias = "";
                Matcher q = Pattern.compile("['\"]([^'\"]*)['\"]").matcher(args);
                while (q.find()) { String v = q.group(1); if (!v.isEmpty() && !v.matches("(?i)[0-9a-f:\\-]{17}|\\d+|true|false")) { alias = v; break; } }
                boolean dup = false;
                for (String[] x : out) if (x[1].equals(mac)) dup = true;
                if (!dup) out.add(new String[]{e.group(1), mac, alias});
            }
            return out;
        }

        /** Both lists, for the "blocked devices" screen. */
        public List<String[]> blockedAll() throws Exception {
            List<String[]> out = blocked();
            try {
                for (String[] w : wlanBlocked()) {
                    boolean dup = false;
                    for (String[] x : out) if (x[1].equals(w[1])) dup = true;
                    if (!dup) out.add(new String[]{w[0], w[1], "Wi-Fi"});
                }
            } catch (Exception ignored) {}
            return out;
        }

        boolean isBlocked(String mac) throws Exception {
            for (String[] b : blocked()) if (b[1].equalsIgnoreCase(mac)) return true;
            return false;
        }

        /** Security → MAC Filtering (blocks the device on Wi-Fi and cable). Turns the filter on (blacklist) if it is off. */
        static final String WMF = "html/bbsp/wlanmacfilter/wlanmacfilter.asp";

        /** Reads "<name> … 0/1" switches the page writes (MacFilterRight, MacFilterPolicy …). -1 = not found. */
        static int flag(String h, String name) {
            Matcher m = Pattern.compile(name + "\\W{1,12}?([01])\\b").matcher(h);
            return m.find() ? Integer.parseInt(m.group(1)) : -1;
        }

        /** Turn a filter on in blacklist mode. Refuses when the owner uses whitelist mode (then an entry would ALLOW). */
        void filterOn(String page, String rf, String right, String policy) throws Exception {
            String h = page("/" + page);
            int r = flag(h, right), pol = flag(h, policy);
            if (r == 1 && pol == 1) throw new Exception("the router filter is in WHITELIST mode – switch it to blacklist in the admin page first");
            if (r == 1 && pol == 0) return;
            req("/html/bbsp/" + rf + "/set.cgi?x=InternetGatewayDevice.X_HW_Security&RequestFile=" + page, "POST",
                "x." + right + "=1&x." + policy + "=0&x.X_HW_Token=" + enc(token(h)), null);
        }

        /** Wi-Fi MAC filter entries: {domain, MAC}. */
        List<String[]> wlanBlocked() throws Exception {
            List<String[]> out = new ArrayList<>();
            String h = page("/" + WMF);
            Matcher e = Pattern.compile("['\"](InternetGatewayDevice\\.X_HW_Security\\.WLANMacFilter\\.\\d+)['\"]([^)]*)\\)").matcher(h);
            while (e.find()) {
                Matcher mm = Pattern.compile("([0-9A-Fa-f]{2}(?::[0-9A-Fa-f]{2}){5})").matcher(unesc(e.group(2)));
                if (mm.find()) out.add(new String[]{e.group(1), mm.group(1).toUpperCase(Locale.ROOT)});
            }
            return out;
        }

        /** Security → MAC Filtering (internet) + Wi-Fi MAC filter on every SSID (cannot join the Wi-Fi). */
        public void block(String mac, boolean on) throws Exception {
            String m = mac.toUpperCase(Locale.ROOT).replace('-', ':');
            StringBuilder why = new StringBuilder();
            if (on) {
                // 1) internet MAC filter
                try {
                    filterOn(MF, "macfilter", "MacFilterRight", "MacFilterPolicy");
                    if (!isBlocked(m)) {
                        String h = page("/" + MF);
                        String r = req("/html/bbsp/macfilter/add.cgi?x=InternetGatewayDevice.X_HW_Security.MacFilter&RequestFile=" + MF, "POST",
                            "x.SourceMACAddress=" + enc(m) + "&x.DeviceAlias=" + enc("M7L-block") + "&x.X_HW_Token=" + enc(token(h)), null);
                        String err = cgiError(r);
                        if (err != null) why.append("MAC filter: ").append(err).append('\n');
                    }
                } catch (Exception ex) { why.append("MAC filter: ").append(ex.getMessage()).append('\n'); }
                // 2) Wi-Fi MAC filter on each SSID, so the phone is thrown off the Wi-Fi
                int added = 0;
                try {
                    filterOn(WMF, "wlanmacfilter", "WlanMacFilterRight", "WlanMacFilterPolicy");
                    java.util.Set<String> have = new java.util.HashSet<>();
                    for (String[] b : wlanBlocked()) have.add(b[1]);
                    List<Integer> ids = new ArrayList<>();
                    try { for (WlanNet w : wlans()) ids.add(w.idx); } catch (Exception ex) { ids.add(1); ids.add(5); }
                    if (!have.contains(m)) for (int id : ids) {
                        String h = page("/" + WMF);
                        String r = req("/html/bbsp/wlanmacfilter/add.cgi?x=InternetGatewayDevice.X_HW_Security.WLANMacFilter&RequestFile=" + WMF, "POST",
                            "x.SourceMACAddress=" + enc(m) + "&x.SSIDName=" + enc("SSID" + id) + "&x.DeviceName=" + enc("M7L-block") + "&x.Enable=1&x.X_HW_Token=" + enc(token(h)), null);
                        if (cgiError(r) == null) added++;
                        Thread.sleep(400);
                    } else added = 1;
                } catch (Exception ex) { why.append("Wi-Fi MAC filter: ").append(ex.getMessage()).append('\n'); }
                Thread.sleep(1200);
                boolean inMf = false, inW = false;
                try { inMf = isBlocked(m); } catch (Exception ignored) {}
                try { for (String[] b : wlanBlocked()) if (b[1].equals(m)) inW = true; } catch (Exception ignored) {}
                if (!inMf && !inW) throw new Exception("the router did not add the device to its block lists\n" + why);
            } else {
                String h = page("/" + MF);
                boolean any = false;
                for (String[] b : blocked()) if (b[1].equalsIgnoreCase(m)) {
                    any = true;
                    req("/html/bbsp/macfilter/del.cgi?x=InternetGatewayDevice.X_HW_Security.MacFilter&RequestFile=" + MF, "POST",
                        enc(b[0]) + "=&x.X_HW_Token=" + enc(token(h)), null);
                    h = page("/" + MF);
                }
                try {
                    for (String[] b : wlanBlocked()) if (b[1].equals(m)) {
                        any = true;
                        String hw = page("/" + WMF);
                        req("/html/bbsp/wlanmacfilter/del.cgi?x=InternetGatewayDevice.X_HW_Security.WLANMacFilter&RequestFile=" + WMF, "POST",
                            enc(b[0]) + "=&x.X_HW_Token=" + enc(token(hw)), null);
                    }
                } catch (Exception ignored) {}
                if (!any) throw new Exception("this device is not in the router's block list");
            }
        }

        // ---------------------------------------------------------------- Huawei: LAN DNS given by DHCP (whole-house ad blocking)
        static final String[] DHCP_PAGES = {"html/bbsp/dhcpservercfg/dhcp2.asp", "html/bbsp/dhcpservercfg/dhcpservercfg.asp", "html/bbsp/dhcpservercfg/dhcp.asp",
            "html/bbsp/dhcp/dhcp2.asp", "html/bbsp/dhcpserver/dhcpserver.asp", "html/bbsp/landhcp/landhcp.asp", "html/bbsp/lanhost/dhcp2.asp"};
        String dhcpPage, dhcpHtml;

        String dhcp() throws Exception {
            if (dhcpPage != null) { dhcpHtml = page("/" + dhcpPage); return dhcpHtml; }
            List<String> cands = new ArrayList<>();
            for (String src : new String[]{"/asp/getMenuArray.asp", "/index.asp", "/CustomApp/mainpage.asp"}) {
                try {
                    Matcher m = Pattern.compile("html/[A-Za-z0-9_/]*dhcp[A-Za-z0-9_/]*\\.asp", Pattern.CASE_INSENSITIVE).matcher(page(src));
                    while (m.find()) if (!m.group().toLowerCase(Locale.ROOT).contains("v6") && !cands.contains(m.group())) cands.add(m.group());
                } catch (Exception ignored) {}
            }
            for (String c : DHCP_PAGES) if (!cands.contains(c)) cands.add(c);
            for (String c : cands) {
                try {
                    String h = page("/" + c);
                    if (h.length() > 3000 && h.contains("LANHostConfigManagement") && h.contains("set.cgi")) { dhcpPage = c; dhcpHtml = h; return h; }
                } catch (Exception ignored) {}
            }
            throw new Exception("DHCP server page not found on this router");
        }

        /** DNS servers the router hands to every device ("" = the router itself). */
        public String[] lanDns() throws Exception {
            String h = dhcp();
            Matcher m = Pattern.compile("DNSServers['\"]?\\s*[:=,]\\s*['\"]([0-9.,\\s]*)['\"]").matcher(h);
            String v = m.find() ? m.group(1) : "";
            if (v.isEmpty()) {
                Matcher q = Pattern.compile("(?i)(?:dns)[^\\n]{0,80}?['\"]((?:\\d{1,3}\\.){3}\\d{1,3}(?:\\s*,\\s*(?:\\d{1,3}\\.){3}\\d{1,3})?)['\"]").matcher(h);
                if (q.find()) v = q.group(1);
            }
            String[] p = v.split("\\s*,\\s*");
            return new String[]{p.length > 0 ? p[0].trim() : "", p.length > 1 ? p[1].trim() : ""};
        }

        /** Set the LAN DNS (empty = back to the router). Uses the request and field names written in the router's own page. */
        public void setLanDns(String primary, String secondary) throws Exception {
            String h = dhcp();
            String obj = "InternetGatewayDevice.LANDevice.1.LANHostConfigManagement";
            Matcher u = Pattern.compile("set\\.cgi\\?x=(InternetGatewayDevice\\.LANDevice\\.1\\.LANHostConfigManagement)").matcher(h);
            if (u.find()) obj = u.group(1);
            java.util.Set<String> ps = params(h);
            StringBuilder b = new StringBuilder();
            String both = primary.isEmpty() ? "" : primary + (secondary.isEmpty() ? "" : "," + secondary);
            String pri = null, sec = null;
            for (String q : ps) {
                String l = q.toLowerCase(Locale.ROOT);
                if (!q.startsWith("x.") || !l.contains("dns")) continue;
                if (l.contains("second")) sec = q; else if (l.contains("primary") || l.contains("first")) pri = q;
            }
            if (pri != null && sec != null && !ps.contains("x.DNSServers")) {
                b.append(pri).append('=').append(enc(primary)).append('&').append(sec).append('=').append(enc(secondary)).append('&');
            } else {
                b.append("x.DNSServers=").append(enc(both)).append('&');
            }
            b.append("x.X_HW_Token=").append(enc(token(h)));
            String r = req("/" + dhcpPage.substring(0, dhcpPage.lastIndexOf('/') + 1) + "set.cgi?x=" + obj + "&RequestFile=" + dhcpPage, "POST", b.toString(), null);
            String err = cgiError(r);
            if (err != null) throw new Exception(err);
            Thread.sleep(1500);
            dhcpHtml = null;
            if (!primary.isEmpty() && !dhcp().contains(primary)) throw new Exception("the router did not keep the new DNS");
        }

        /** Structure only (pages, actions, parameter names) – no values, no passwords. */
        public String inspect() {
            StringBuilder out = new StringBuilder("M7L ROUTER INSPECTOR – " + name() + "\n");
            List<String> pages = new ArrayList<>();
            try {
                String idx = page("/index.asp");
                Matcher m = Pattern.compile("html/[A-Za-z0-9_/]+\\.asp").matcher(idx);
                while (m.find()) if (!pages.contains(m.group())) pages.add(m.group());
            } catch (Exception e) { out.append("index.asp: ").append(e.getMessage()).append('\n'); }
            for (String g : new String[]{WB, "html/amp/wlanadv/WlanAdvance.asp", "html/bbsp/common/GetLanUserDevInfo.asp"}) if (!pages.contains(g)) pages.add(g);
            for (String g : MF_PAGES) if (!pages.contains(g)) pages.add(g);
            out.append("pages: ").append(pages.size()).append('\n');
            try {   // how this firmware lists each SSID (names hidden) – tells the band of every slot
                Matcher b = Pattern.compile("new\\s+\\w+\\(\\s*\"InternetGatewayDevice\\.LANDevice\\.1\\.WLANConfiguration\\.\\d+\"[^)]*\\)").matcher(page("/" + WB + "?2G"));
                int n = 0;
                while (b.find() && n++ < 24) out.append("WLAN: ").append(unesc(b.group()).replaceAll("\"[^\"]{3,32}\"(?=,)", "\"…\"")).append('\n');
            } catch (Exception e) { out.append("WLAN list: ").append(e.getMessage()).append('\n'); }
            for (String p : pages) {
                if (!p.toLowerCase(Locale.ROOT).matches(".*(wlan|wifi|mac|filter|secur|wps|devinfo|lanuser|guest).*")) continue;
                String h;
                try { h = page("/" + p + (p.equals(WB) ? "?2G" : "")); } catch (Exception e) { out.append("\n### ").append(p).append(" -> ").append(e.getMessage()).append('\n'); continue; }
                out.append("\n### ").append(p).append("  (").append(h.length()).append(" bytes)\n");
                java.util.Set<String> seen = new java.util.LinkedHashSet<>();
                Matcher a = Pattern.compile("(?:set|add|del|complex)\\.cgi\\?[^'\"\\s;)]*").matcher(h);
                while (a.find()) seen.add("ACTION " + a.group());
                Matcher o = Pattern.compile("InternetGatewayDevice(?:\\.[A-Za-z_][A-Za-z0-9_]*|\\.\\d+|\\.\\{i\\})+").matcher(h);
                while (o.find()) seen.add("OBJ " + o.group().replaceAll("\\.\\d+", ".N"));
                Matcher f = Pattern.compile("new\\s+(\\w+)\\(").matcher(h);
                while (f.find()) seen.add("FUNC " + f.group(1));
                for (String pr : params(h)) seen.add("PARAM " + pr);
                Matcher ac = Pattern.compile("add\\.cgi").matcher(h);
                int shown = 0;
                while (ac.find() && shown++ < 3) {
                    String sn = h.substring(Math.max(0, ac.start() - 700), Math.min(h.length(), ac.end() + 500));
                    sn = sn.replaceAll("(?i)((?:psk|passphrase|presharedkey|wepkey|key|pwd|password|pass)[\\w.]*['\"]?\\s*[:=,]\\s*['\"])[^'\"]*", "$1***");
                    seen.add("ADDCODE " + sn.replaceAll("\\s+", " "));
                }
                for (String x : seen) out.append(x).append('\n');
            }
            if (CREATE_LOG.length() > 0) out.append("\n### last create-network try\n").append(CREATE_LOG);
            return out.toString();
        }
    }

    public static final String[][] MARKERS = {
        {"openwrt", "luci|openwrt|/cgi-bin/luci"}, {"mikrotik", "routeros|mikrotik|webfig"}, {"asus", "asus|main_login\\.asp|asuswrt"},
        {"fritz", "fritz!?box|avm"}, {"ddwrt", "dd-wrt"}, {"huawei", "huawei|echolife|getrandcount\\.asp|hg8\\d{3}|eg8\\d{3}|optixstar"},
        {"zte", "zte|zxhn|f6\\d\\d"}, {"tplink", "tp-?link|archer|deco|mercusys"}, {"nokia", "nokia|alcatel"}, {"netgear", "netgear|orbi"},
        {"tenda", "tenda"}, {"xiaomi", "miwifi|xiaomi"}, {"dlink", "d-link|dlink"}, {"linksys", "linksys"}, {"ubiquiti", "ubiquiti|unifi"}};

    public static final Map<String, String> ADMIN_HELP = new HashMap<>();
    static {
        ADMIN_HELP.put("zte", "Advanced → Security → MAC filter"); ADMIN_HELP.put("tplink", "Advanced → Security → Access Control");
        ADMIN_HELP.put("nokia", "Security → MAC filter"); ADMIN_HELP.put("netgear", "Security → Access Control");
        ADMIN_HELP.put("tenda", "Device management → Blacklist"); ADMIN_HELP.put("xiaomi", "Security → Blacklist");
        ADMIN_HELP.put("dlink", "Advanced → MAC address filter"); ADMIN_HELP.put("linksys", "Access control");
        ADMIN_HELP.put("ubiquiti", "UniFi app → Clients → Block"); ADMIN_HELP.put("huawei", "Security → WLAN MAC filter");
    }

    public static Router driver(String brand) {
        switch (brand == null ? "" : brand) {
            case "openwrt": return new OpenWrt();
            case "mikrotik": return new MikroTik();
            case "asus": return new Asus();
            case "fritz": return new Fritz();
            case "ddwrt": return new DDWrt();
            case "huawei": return new HuaweiOnt();
            default: return null;
        }
    }

    /** [brand, model] */
    public static String[] detect(Context ctx, String gw) {
        StringBuilder txt = new StringBuilder();
        for (String u : new String[]{"http://" + gw + "/", "https://" + gw + "/"}) {
            try {
                HttpURLConnection c = (HttpURLConnection) new URL(u).openConnection();
                c.setConnectTimeout(5000); c.setReadTimeout(6000);
                if (c instanceof javax.net.ssl.HttpsURLConnection) {
                    javax.net.ssl.SSLContext sc = javax.net.ssl.SSLContext.getInstance("TLS");
                    sc.init(null, new javax.net.ssl.TrustManager[]{new javax.net.ssl.X509TrustManager() {
                        public void checkClientTrusted(java.security.cert.X509Certificate[] a, String b) {}
                        public void checkServerTrusted(java.security.cert.X509Certificate[] a, String b) {}
                        public java.security.cert.X509Certificate[] getAcceptedIssuers() { return new java.security.cert.X509Certificate[0]; }
                    }}, null);
                    ((javax.net.ssl.HttpsURLConnection) c).setSSLSocketFactory(sc.getSocketFactory());
                    ((javax.net.ssl.HttpsURLConnection) c).setHostnameVerifier((h, s) -> h.equals(gw));
                }
                txt.append(c.getHeaderFields().toString());
                InputStream in = c.getResponseCode() >= 400 ? c.getErrorStream() : c.getInputStream();
                if (in != null) { byte[] b = new byte[60000]; int n, tot = 0; while (tot < b.length && (n = in.read(b, tot, b.length - tot)) > 0) tot += n; txt.append(new String(b, 0, tot, StandardCharsets.UTF_8)); }
                break;
            } catch (Exception ignored) {}
        }
        Igd g = igd(ctx);
        for (String v : g.desc.values()) txt.append(' ').append(v);
        if (tcp(gw, 49000, 1000)) txt.append(" fritz");
        String low = txt.toString().toLowerCase(Locale.ROOT), brand = "";
        for (String[] mk : MARKERS) if (Pattern.compile(mk[1]).matcher(low).find()) { brand = mk[0]; break; }
        if (brand.isEmpty() && low.matches("(?s).*(x\\.x_hw_token|hwonttoken|getrandcount|loginwithoutpwd|/html/ssmp/|onttoken).*")) brand = "huawei";
        if (brand.isEmpty()) {
            // Huawei ONT answers this page even when the login page is customised by the ISP
            try {
                String r = http("http://" + gw + "/asp/GetRandCount.asp", "POST", "", null, 5000).trim().replace("\uFEFF", "");
                if (r.matches("[0-9a-fA-F]{16,64}")) brand = "huawei";
            } catch (Exception ignored) {}
        }
        String gwMac = "";
        if (hasRoot()) {
            su("ping -c1 -W1 " + gw + " >/dev/null 2>&1", 5);
            Matcher mm = Pattern.compile("(?m)^" + Pattern.quote(gw) + "\\s+dev\\s+\\S+\\s+lladdr\\s+([0-9a-f:]{17})").matcher(su("ip neigh show", 10));
            if (mm.find()) gwMac = mm.group(1);
        }
        String gv = gwMac.isEmpty() ? "" : vendorOnline(gwMac).toLowerCase(Locale.ROOT);
        if (brand.isEmpty() && !gv.isEmpty()) {
            String[][] byVendor = {{"huawei", "huawei"}, {"zte", "zte"}, {"tp-link|tplink", "tplink"}, {"nokia|alcatel", "nokia"}, {"mikrotik|routerboard", "mikrotik"},
                {"asustek", "asus"}, {"avm", "fritz"}, {"netgear", "netgear"}, {"tenda", "tenda"}, {"xiaomi", "xiaomi"}, {"d-link", "dlink"}, {"ubiquiti", "ubiquiti"}};
            for (String[] bv : byVendor) if (Pattern.compile(bv[0]).matcher(gv).find()) { brand = bv[1]; break; }
        }
        String model = ((g.desc.containsKey("modelName") ? g.desc.get("modelName") : "") + " " + (g.desc.containsKey("modelNumber") ? g.desc.get("modelNumber") : "")).trim();
        if (model.isEmpty()) { Matcher m = Pattern.compile("(?is)<title>(.*?)</title>").matcher(txt); if (m.find()) model = m.group(1).trim(); }
        if (model.length() > 60) model = model.substring(0, 60);
        if (model.isEmpty() && !gv.isEmpty()) model = "MAC " + gwMac + " (" + gv + ")";
        return new String[]{brand, model};
    }

    public static final Object RLOCK = new Object();
    static Router shared; static String sharedKey; static long sharedAt;

    public static Router connect(String[] err) {
        JSONObject c = jload(ROUTER);
        String key = c.optString("brand") + "|" + c.optString("host") + "|" + c.optString("user") + "|" + c.optString("pw").hashCode();
        synchronized (RLOCK) {
            if (shared instanceof HuaweiOnt && key.equals(sharedKey) && System.currentTimeMillis() - sharedAt < 4 * 60_000) { sharedAt = System.currentTimeMillis(); return shared; }
            Router r0 = connect0(c, err);
            if (r0 instanceof HuaweiOnt) { shared = r0; sharedKey = key; sharedAt = System.currentTimeMillis(); }
            return r0;
        }
    }

    static Router connect0(JSONObject c, String[] err) {
        Router r = driver(c.optString("brand"));
        if (r == null) { err[0] = "nodriver"; return null; }
        r.host = c.optString("host"); r.user = c.optString("user"); r.pw = c.optString("pw");
        if (r.pw.isEmpty()) { err[0] = "nologin"; return null; }
        try { r.login(); return r; } catch (Exception e) { err[0] = e.getMessage(); return null; }
    }

    // =========================================================== security audit
    public interface AuditListener { void item(boolean ok, String text, int penalty); }

    public static int audit(Context ctx, AuditListener L, boolean ar) {
        int score = 100;
        NetInfo n = myNet(ctx);
        if (n == null) { L.item(false, ar ? "مو متصل بشبكة" : "Not connected to a network", 0); return 0; }
        String gw = n.gw;
        Object[][] rp = {{23, "Telnet", 15}, {21, "FTP", 10}, {7547, "TR-069", 0}, {22, "SSH", 0}, {80, "HTTP admin", 0}, {443, "HTTPS admin", 0}};
        for (Object[] p : rp) {
            if (tcp(gw, (Integer) p[0], 1200)) {
                int pen = (Integer) p[2];
                score -= pen;
                L.item(pen == 0, (ar ? "الراوتر: منفذ " : "Router: port ") + p[0] + " " + p[1] + (pen > 0 ? (ar ? " مفتوح – أطفيه" : " open – turn it off") : (ar ? " مفتوح" : " open")), pen);
            }
        }
        Igd g = igd(ctx);
        if (g.ctl != null) {
            int maps = upnpMappings(g).size();
            if (maps > 0) { int pen = Math.min(20, maps * 4); score -= pen; L.item(false, (ar ? "UPnP فتح " : "UPnP opened ") + maps + (ar ? " منفذ للإنترنت" : " ports to the internet"), pen); }
            else L.item(true, ar ? "UPnP شغال بدون منافذ مفتوحة" : "UPnP on, no open ports", 0);
        } else L.item(true, ar ? "UPnP مطفي (أأمن)" : "UPnP off (safer)", 0);
        String bssid = currentBssid(ctx);
        String caps = "";
        for (Wifi w : wifiScan(ctx)) if (w.bssid.equalsIgnoreCase(bssid)) caps = w.caps;
        if (!caps.isEmpty()) {
            if (caps.contains("WPS")) { score -= 15; L.item(false, ar ? "WPS شغال – أطفيه من الراوتر" : "WPS is ON – turn it off", 15); }
            else L.item(true, ar ? "WPS مطفي" : "WPS off", 0);
            if (caps.contains("SAE")) L.item(true, "WPA3 ✔", 0);
            else if (caps.contains("WPA2") || caps.contains("RSN")) L.item(true, "WPA2 ✔", 0);
            else { score -= 30; L.item(false, ar ? "تشفير الواي فاي ضعيف / ما فيه" : "Weak / no Wi-Fi encryption", 30); }
        }
        try {
            String sys = InetAddress.getByName("example.com").getHostAddress();
            JSONArray ans = new JSONObject(get("https://dns.google/resolve?name=example.com&type=A")).optJSONArray("Answer");
            boolean same = false;
            for (int i = 0; ans != null && i < ans.length(); i++) if (sys.equals(ans.getJSONObject(i).optString("data"))) same = true;
            if (ans != null && !same) { score -= 25; L.item(false, ar ? "ردود الـ DNS مختلفة – ممكن DNS الراوتر متغير" : "DNS answers differ – router DNS may be hijacked", 25); }
            else L.item(true, ar ? "الـ DNS سليم" : "DNS looks normal", 0);
        } catch (Exception e) { L.item(true, ar ? "تم تخطي فحص DNS" : "DNS check skipped", 0); }
        JSONObject known = db();
        int unk = 0;
        long t = now();
        for (Iterator<String> it = known.keys(); it.hasNext(); ) {
            JSONObject k = known.optJSONObject(it.next());
            if (k != null && !k.optBoolean("trusted") && t - k.optLong("last") < 86400) unk++;
        }
        if (unk > 0) { int pen = Math.min(15, unk * 3); score -= pen; L.item(false, unk + (ar ? " جهاز غير موثوق ظهر اليوم" : " untrusted devices seen today"), pen); }
        else L.item(true, ar ? "كل الأجهزة موثوقة" : "All devices trusted", 0);
        return Math.max(0, score);
    }

    // =========================================================== ARP GUARD
    public static final File ARPLOG = new File(DIR, "arp.log");

    public static class ArpEntry { public String ip = "", mac = "", state = ""; }

    public static class ArpStatus {
        public String key = "", gwIp = "", gwMac = "", expected = "", vendor = "", attacker = "", iface = "wlan0";
        public boolean spoofed, locked, dupGw;
        public List<String> dups = new ArrayList<>();
        public int replies;
    }

    public static List<ArpEntry> arpTable(String iface) {
        List<ArpEntry> out = new ArrayList<>();
        Matcher m = Pattern.compile("(?m)^(\\d+\\.\\d+\\.\\d+\\.\\d+)\\s+dev\\s+(\\S+)\\s+lladdr\\s+([0-9a-f:]{17})\\s*(?:router\\s+)?(\\w*)").matcher(su("ip neigh show", 10));
        while (m.find()) {
            if (iface != null && !iface.equals(m.group(2))) continue;
            ArpEntry e = new ArpEntry(); e.ip = m.group(1); e.mac = m.group(3); e.state = m.group(4);
            out.add(e);
        }
        return out;
    }

    private static String ssidCache = ""; private static long ssidAt = 0;

    public static String ssid() {
        if (System.currentTimeMillis() - ssidAt < 60000) return ssidCache;
        ssidAt = System.currentTimeMillis();
        ssidCache = ssid0();
        return ssidCache;
    }

    static String ssid0() {
        Matcher m = Pattern.compile("SSID: \"?([^\",]*)\"?,").matcher(su("dumpsys wifi | grep -m1 'mWifiInfo'", 15));
        return m.find() ? m.group(1) : "";
    }

    /** Network identity: Wi-Fi name + gateway IP (so a friend's 192.168.1.1 is not mixed with yours). */
    public static String netKey(NetInfo n) { return ssid() + "|" + n.gw; }

    public static ArpStatus arpCheck(Context ctx) {
        NetInfo n = myNet(ctx);
        if (n == null || !hasRoot()) return null;
        ArpStatus st = new ArpStatus();
        st.gwIp = n.gw; st.iface = n.iface; st.key = netKey(n);
        su("ping -c1 -W1 " + n.gw + " >/dev/null 2>&1", 5);
        Map<String, List<String>> byMac = new HashMap<>();
        for (ArpEntry e : arpTable(n.iface)) {
            if (e.ip.equals(n.gw)) { st.gwMac = e.mac; st.locked = "PERMANENT".equals(e.state); }
            List<String> l = byMac.get(e.mac); if (l == null) { l = new ArrayList<>(); byMac.put(e.mac, l); }
            l.add(e.ip);
        }
        for (Map.Entry<String, List<String>> e : byMac.entrySet()) if (e.getValue().size() > 1) {
            st.dups.add(e.getKey() + " → " + e.getValue());
            if (e.getKey().equals(st.gwMac)) { st.dupGw = true; st.attacker = e.getKey(); }
        }
        JSONObject g = cfg().optJSONObject("gw_macs");
        st.expected = g == null ? "" : g.optString(st.key);
        st.vendor = vendor(st.expected.isEmpty() ? st.gwMac : st.expected);
        if (!st.expected.isEmpty() && !st.gwMac.isEmpty() && !st.expected.equals(st.gwMac)) { st.spoofed = true; st.attacker = st.gwMac; }
        if (st.locked && !st.expected.isEmpty() && !st.expected.equals(st.gwMac)) st.locked = false;
        return st;
    }

    /** Learn the real router MAC (several checks so an attacker is not learned by mistake). Returns log lines. */
    public static List<String> arpLearn(Context ctx) {
        List<String> log = new ArrayList<>();
        NetInfo n = myNet(ctx);
        if (n == null) { log.add("[x] no network"); return log; }
        if (!hasRoot()) { log.add("[x] root needed"); return log; }
        log.add("[*] gateway " + n.gw + " on " + n.iface);
        Map<String, Integer> seen = new HashMap<>();
        for (int i = 0; i < 4; i++) {
            su("ip neigh del " + n.gw + " dev " + n.iface + "; ping -c1 -W1 " + n.gw + " >/dev/null 2>&1", 6);
            for (ArpEntry e : arpTable(n.iface)) if (e.ip.equals(n.gw)) { Integer c = seen.get(e.mac); seen.put(e.mac, c == null ? 1 : c + 1); }
        }
        if (seen.isEmpty()) { log.add("[x] router did not answer ARP"); return log; }
        if (seen.size() > 1) { log.add("[!] DIFFERENT MACs answered for the router: " + seen.keySet() + " – possible attack, not learned"); return log; }
        String mac = seen.keySet().iterator().next();
        int other = 0;
        for (ArpEntry e : arpTable(n.iface)) if (e.mac.equals(mac) && !e.ip.equals(n.gw)) other++;
        if (other > 0) { log.add("[!] " + mac + " also claims " + other + " other IP(s) – possible attack, not learned"); return log; }
        String v = vendorOnline(mac);
        log.add("[+] router MAC " + mac + "  " + (v.isEmpty() ? "(unknown maker)" : v));
        if (v.startsWith("Private")) log.add("[!] random MAC on the gateway is unusual – check it");
        String bssid = currentBssid(ctx);
        if (!bssid.isEmpty()) log.add("[*] Wi-Fi BSSID " + bssid + (bssid.substring(0, 8).equalsIgnoreCase(mac.substring(0, 8)) ? "  ✔ same maker as router" : ""));
        JSONObject c = cfg();
        try {
            JSONObject g = c.optJSONObject("gw_macs"); if (g == null) g = new JSONObject();
            g.put(netKey(n), mac); c.put("gw_macs", g);
        } catch (Exception ignored) {}
        jsave(CFG, c);
        log.add("[✔] learned & saved for network \"" + netKey(n) + "\"");
        return log;
    }

    public static void arpLock(ArpStatus st, boolean on) {
        if (st == null || st.expected.isEmpty()) return;
        if (on) su("ip neigh replace " + st.gwIp + " lladdr " + st.expected + " dev " + st.iface + " nud permanent", 8);
        else su("ip neigh del " + st.gwIp + " dev " + st.iface, 8);
    }

    public static String arptablesBin() {
        for (String b : new String[]{PREFIX + "/bin/arptables", "/system/bin/arptables", "/system/xbin/arptables", PREFIX + "/bin/arptables-legacy"})
            if (new File(b).exists()) return b;
        return "";
    }

    public static void arpFilter(ArpStatus st, boolean on) {
        String a = arptablesBin();
        if (a.isEmpty() || st == null || st.expected.isEmpty()) return;
        su(a + " -D INPUT --source-ip " + st.gwIp + " ! --source-mac " + st.expected + " -j DROP", 8);
        if (on) su(a + " -I INPUT --source-ip " + st.gwIp + " ! --source-mac " + st.expected + " -j DROP", 8);
    }

    /** Count ARP replies that claim the router IP with a wrong MAC (works even when locked). Needs tcpdump. */
    public static int arpSniff(ArpStatus st, int sec, String[] attacker) {
        String td = PREFIX + "/bin/tcpdump";
        if (!new File(td).exists() || st == null || st.expected.isEmpty()) return -1;
        String o = su("timeout " + sec + " " + td + " -l -n -e -i " + st.iface + " arp 2>/dev/null", sec + 6);
        int bad = 0;
        Matcher m = Pattern.compile("Reply " + Pattern.quote(st.gwIp) + " is-at ([0-9a-f:]{17})").matcher(o);
        while (m.find()) if (!m.group(1).equals(st.expected)) { bad++; attacker[0] = m.group(1); }
        st.replies = o.split("\n").length;
        return bad;
    }

    public static void arpLog(String s) { write(ARPLOG, now() + "\t" + s.replace('\n', ' ') + "\n", true); }

    /** Run a Termux package install as the app user (for tcpdump / arptables). */
    public static String pkgInstall(String pkgs) {
        try {
            String env = "export PREFIX=" + PREFIX + " HOME=" + HOME + " PATH=" + PREFIX + "/bin TMPDIR=" + PREFIX + "/tmp LD_PRELOAD=" + PREFIX + "/lib/libtermux-exec.so LANG=en_US.UTF-8; ";
            Process p = Runtime.getRuntime().exec(new String[]{PREFIX + "/bin/bash", "-c", env + "apt-get install -y root-repo >/dev/null 2>&1; apt-get update >/dev/null 2>&1; apt-get install -y " + pkgs + " 2>&1 | tail -n 4"});
            BufferedReader r = new BufferedReader(new InputStreamReader(p.getInputStream()));
            StringBuilder sb = new StringBuilder(); String l;
            while ((l = r.readLine()) != null) sb.append(l).append('\n');
            p.waitFor();
            return sb.toString();
        } catch (Exception e) { return e.getMessage(); }
    }

    /** Private build only: start the privacy VPN if the user already allowed it once. */
    public static boolean vpnAvailable() {
        try { Class.forName("com.termux.app.M7LPrivacyService"); return true; } catch (Exception e) { return false; }
    }

    public static boolean startVpn(Context ctx) {
        try {
            if (android.net.VpnService.prepare(ctx) != null) return false;
            Class<?> c = Class.forName("com.termux.app.M7LPrivacyService");
            ctx.startService(new android.content.Intent(ctx, c).setAction((String) c.getField("ACTION_START").get(null)));
            return true;
        } catch (Exception e) { return false; }
    }

    // =========================================================== HOME PROTECTION (all devices)
    public static final File FIXPY = new File(DIR, "m7l_arpfix.py");
    static final String FIX_SRC =
        "import socket, struct, sys, time\n" +
        "# M7L home protection: re-announce the REAL addresses after an ARP attack (own network only)\n" +
        "iface, gwip, gwmac, rounds = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])\n" +
        "pairs = [p.split('=') for p in sys.argv[5:] if '=' in p]\n" +
        "mac = lambda m: bytes.fromhex(m.replace(':', ''))\n" +
        "ip = lambda a: socket.inet_aton(a)\n" +
        "s = socket.socket(socket.AF_PACKET, socket.SOCK_RAW)\n" +
        "s.bind((iface, 0))\n" +
        "me = s.getsockname()[4]\n" +
        "def arp(dst, sha, spa, tha, tpa):\n" +
        "    return dst + me + b'\\x08\\x06' + struct.pack('!HHBBH', 1, 0x0800, 6, 4, 2) + sha + spa + tha + tpa\n" +
        "n = 0\n" +
        "for r in range(rounds):\n" +
        "    s.send(arp(b'\\xff' * 6, mac(gwmac), ip(gwip), b'\\xff' * 6, ip(gwip))); n += 1\n" +
        "    for a, m in pairs:\n" +
        "        s.send(arp(mac(m), mac(gwmac), ip(gwip), mac(m), ip(a)))\n" +
        "        s.send(arp(mac(gwmac), mac(m), ip(a), mac(gwmac), ip(gwip)))\n" +
        "        n += 2\n" +
        "    time.sleep(1)\n" +
        "print('sent', n)\n";

    public static String python() {
        for (String b : new String[]{PREFIX + "/bin/python3", PREFIX + "/bin/python"}) if (new File(b).exists()) return b;
        return "";
    }

    /** Tell every device the real router MAC, and tell the router the real MAC of every device. */
    public static String counterArp(ArpStatus st, List<String[]> pairs, int rounds) {
        String py = python();
        if (py.isEmpty() || st == null || st.expected.isEmpty()) return "python / router MAC missing";
        write(FIXPY, FIX_SRC, false);
        StringBuilder a = new StringBuilder();
        for (String[] p : pairs) if (p[0].matches("\\d+\\.\\d+\\.\\d+\\.\\d+") && p[1].matches("[0-9a-f:]{17}")) a.append(' ').append(p[0]).append('=').append(p[1]);
        return su(py + " " + FIXPY.getAbsolutePath() + " " + st.iface + " " + st.gwIp + " " + st.expected + " " + rounds + a, 30 + rounds * 2).trim();
    }

    /** ARP replies seen on the air: [ip, mac] */
    public static List<String[]> sniffReplies(String iface, int sec) {
        List<String[]> r = new ArrayList<>();
        String td = PREFIX + "/bin/tcpdump";
        if (!new File(td).exists()) return r;
        Matcher m = Pattern.compile("Reply (\\d+\\.\\d+\\.\\d+\\.\\d+) is-at ([0-9a-f:]{17})").matcher(su("timeout " + sec + " " + td + " -l -n -e -i " + iface + " arp", sec + 6));
        while (m.find()) r.add(new String[]{m.group(1), m.group(2)});
        return r;
    }

    public static class HomeStatus {
        public int watched;
        public final List<String> attacks = new ArrayList<>();
        public final List<String[]> pairs = new ArrayList<>();
        public final java.util.Set<String> attackers = new java.util.HashSet<>(), victims = new java.util.HashSet<>();
    }

    public static HomeStatus homeCheck(Context ctx, ArpStatus st, boolean sniff) {
        HomeStatus h = new HomeStatus();
        if (st == null) return h;
        NetInfo n = myNet(ctx);
        String myIp = n == null ? "" : n.ip;
        long t = now();
        JSONObject db = db();
        Map<String, String> owner = new HashMap<>();
        Map<String, Long> ownerAt = new HashMap<>();
        for (Iterator<String> it = db.keys(); it.hasNext(); ) {
            String k = it.next();
            JSONObject o = db.optJSONObject(k);
            if (o == null || !k.contains(":") || o.optString("ip").isEmpty() || t - o.optLong("last") > 7 * 86400) continue;
            String ip = o.optString("ip");
            if (!ownerAt.containsKey(ip) || ownerAt.get(ip) < o.optLong("last")) { owner.put(ip, k); ownerAt.put(ip, o.optLong("last")); }
        }
        if (!st.expected.isEmpty()) owner.put(st.gwIp, st.expected);
        List<ArpEntry> tb = arpTable(st.iface);
        h.watched = tb.size();
        Map<String, List<String>> ipsOf = new HashMap<>();
        for (ArpEntry e : tb) { List<String> l = ipsOf.get(e.mac); if (l == null) { l = new ArrayList<>(); ipsOf.put(e.mac, l); } l.add(e.ip); }
        for (Map.Entry<String, List<String>> e : ipsOf.entrySet()) {
            if (e.getValue().size() < 2) continue;
            for (String ip : e.getValue()) {
                String real = owner.get(ip);
                if (real != null && !real.equals(e.getKey())) {
                    h.attackers.add(e.getKey()); h.victims.add(ip);
                    h.attacks.add(e.getKey() + " → " + ip + "  (real " + real + ")");
                }
            }
        }
        if (sniff) for (String[] r : sniffReplies(st.iface, 3)) {
            String real = owner.get(r[0]);
            if (real != null && !real.equals(r[1]) && t - (ownerAt.containsKey(r[0]) ? ownerAt.get(r[0]) : t) < 3600) {
                h.attackers.add(r[1]); h.victims.add(r[0]);
                String a = r[1] + " → " + r[0] + "  (real " + real + ", fake reply)";
                if (!h.attacks.contains(a)) h.attacks.add(a);
            }
        }
        for (ArpEntry e : tb) {
            if (e.ip.equals(st.gwIp) || e.ip.equals(myIp)) continue;
            String real = owner.get(e.ip);
            String m = real != null ? real : e.mac;
            if (!h.attackers.contains(m)) h.pairs.add(new String[]{e.ip, m});
        }
        return h;
    }

    // =========================================================== strong password
    public static String strongPassword(int n) {
        String a = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789@#%+=";
        java.security.SecureRandom r = new java.security.SecureRandom();
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < n; i++) b.append(a.charAt(r.nextInt(a.length())));
        return b.toString();
    }

    // =========================================================== monitor config
    public static JSONObject cfg() {
        JSONObject c = jload(CFG);
        try {
            if (!c.has("devices_min")) c.put("devices_min", 5);
            if (!c.has("ping_sec")) c.put("ping_sec", 30);
            if (!c.has("speed_min")) c.put("speed_min", 0);
            if (!c.has("alert")) c.put("alert", "untrusted");
            if (!c.has("sound")) c.put("sound", true);
            if (!c.has("arp_on")) c.put("arp_on", false);
            if (!c.has("arp_lock")) c.put("arp_lock", false);
            if (!c.has("arp_filter")) c.put("arp_filter", false);
            if (!c.has("arp_action")) c.put("arp_action", "alert");
            if (!c.has("home_on")) c.put("home_on", false);
            if (!c.has("home_fix")) c.put("home_fix", true);
        } catch (Exception ignored) {}
        return c;
    }
}
