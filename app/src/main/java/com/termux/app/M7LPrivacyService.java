package com.termux.app;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.net.ProxyInfo;
import android.net.VpnService;
import android.os.Build;
import android.os.ParcelFileDescriptor;
import android.system.Os;

import com.termux.R;
import com.termux.shared.termux.TermuxConstants;
import com.termux.shared.termux.shell.command.environment.TermuxShellEnvironment;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.Proxy;
import java.net.ServerSocket;
import java.net.Socket;
import java.net.URL;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * M7L Privacy: Tor for the terminal and (optionally) the whole phone.
 *
 *  - Runs Termux's `tor` (installed automatically) with a SOCKS port.
 *  - Runs a small HTTP + CONNECT proxy on 127.0.0.1:8118 that forwards everything through Tor
 *    (remote DNS, so no DNS leaks). The terminal uses it through http(s)_proxy variables.
 *  - "Whole phone" mode starts an Android VPN whose system proxy is that local proxy. Traffic that
 *    ignores the proxy is sent into the VPN and dropped (fail-closed) so the real IP does not leak.
 */
public class M7LPrivacyService extends VpnService {

    public static final String ACTION_START = "m7l.privacy.START";
    public static final String ACTION_STOP = "m7l.privacy.STOP";
    public static final String ACTION_NEWNYM = "m7l.privacy.NEWNYM";
    public static final String EXTRA_VPN = "vpn";
    public static final String EXTRA_COUNTRY = "country";

    public static final int SOCKS_PORT = 9050;
    public static final int CONTROL_PORT = 9051;
    public static final int HTTP_PORT = 8118;

    // ---- state read by the UI
    public static volatile String state = "off";       // off | installing | starting | on | error
    public static volatile int progress = 0;
    public static volatile String message = "";
    public static volatile boolean vpnMode = false;
    public static volatile String torIp = "", torCountry = "";
    public static volatile long startedAt = 0;
    public static volatile String fakeDevice = "", fakeBrowser = "", fakeHost = "";

    private static final String HOME = TermuxConstants.TERMUX_HOME_DIR_PATH;
    private static final String DIR = HOME + "/.m7l";
    private static final String ENV_FILE = DIR + "/tor_env";
    private static final String CHANNEL = "m7l_privacy";

    private Process tor;
    private ServerSocket proxyServer;
    private ParcelFileDescriptor tun;
    private final ExecutorService pool = Executors.newCachedThreadPool();
    private volatile boolean running = false;

    // ------------------------------------------------------------------ lifecycle

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        String action = intent != null ? intent.getAction() : null;
        if (ACTION_STOP.equals(action)) {
            stopAll();
            stopSelf();
            return START_NOT_STICKY;
        }
        if (ACTION_NEWNYM.equals(action)) {
            pool.execute(this::newIdentity);
            return START_STICKY;
        }
        if (ACTION_START.equals(action) && !running) {
            running = true;
            vpnMode = intent.getBooleanExtra(EXTRA_VPN, false);
            String country = intent.getStringExtra(EXTRA_COUNTRY);
            startForeground(7701, notification(t("Starting Tor…", "جاري تشغيل Tor…")));
            pool.execute(() -> startAll(country == null ? "" : country));
        }
        return START_STICKY;
    }

    @Override
    public void onRevoke() {      // user turned the VPN off from Android settings
        stopAll();
        stopSelf();
    }

    @Override
    public void onDestroy() {
        stopAll();
        super.onDestroy();
    }

    // ------------------------------------------------------------------ start / stop

    private void startAll(String country) {
        try {
            torIp = ""; torCountry = "";
            if (!new File(TermuxConstants.TERMUX_BIN_PREFIX_DIR_PATH + "/tor").exists()) {
                set("installing", 2, t("Installing Tor (first time only)…", "تثبيت Tor (أول مرة فقط)…"));
                int r = shell("apt-get update >/dev/null 2>&1; apt-get -y -o Dpkg::Options::=--force-confnew install tor", true);
                if (r != 0 || !new File(TermuxConstants.TERMUX_BIN_PREFIX_DIR_PATH + "/tor").exists()) {
                    fail(t("Could not install Tor. Check your internet and try again.", "تعذّر تثبيت Tor. تأكد من الإنترنت وحاول مرة ثانية."));
                    return;
                }
            }
            set("starting", 5, t("Connecting to the Tor network…", "الاتصال بشبكة Tor…"));
            startTor(country);
            if (!running) return;
            startProxy();
            makeIdentity();
            writeEnv(true);
            if (vpnMode) {
                if (!startVpn()) return;
            }
            startedAt = System.currentTimeMillis();
            set("on", 100, vpnMode ? t("Whole phone protected", "الجوال كامل محمي") : t("Terminal protected", "الطرفية محمية"));
            updateNotification();
            checkIp();
        } catch (Exception e) {
            fail(e.getMessage() == null ? e.toString() : e.getMessage());
        }
    }

    private synchronized void stopAll() {
        running = false;
        writeEnv(false);
        clearIdentity();
        try { if (tun != null) tun.close(); } catch (Exception ignored) {}
        tun = null;
        try { if (proxyServer != null) proxyServer.close(); } catch (Exception ignored) {}
        proxyServer = null;
        if (tor != null) { tor.destroy(); tor = null; }
        if (!"error".equals(state)) set("off", 0, "");
        torIp = ""; torCountry = "";
        startedAt = 0;
        try { stopForeground(true); } catch (Exception ignored) {}
    }

    private void fail(String msg) {
        set("error", 0, msg);
        running = false;
        writeEnv(false);
        clearIdentity();
        try { if (tun != null) tun.close(); } catch (Exception ignored) {}
        try { if (proxyServer != null) proxyServer.close(); } catch (Exception ignored) {}
        if (tor != null) { tor.destroy(); tor = null; }
        try { stopForeground(true); } catch (Exception ignored) {}
        stopSelf();
    }

    // ------------------------------------------------------------------ tor

    private void startTor(String country) throws Exception {
        new File(DIR + "/tor-data").mkdirs();
        StringBuilder rc = new StringBuilder();
        rc.append("SocksPort 127.0.0.1:").append(SOCKS_PORT).append("\n")
          .append("ControlPort 127.0.0.1:").append(CONTROL_PORT).append("\n")
          .append("CookieAuthentication 1\n")
          .append("DataDirectory ").append(DIR).append("/tor-data\n")
          .append("ClientOnly 1\nAvoidDiskWrites 1\nLog notice stdout\n");
        if (!country.isEmpty()) rc.append("ExitNodes {").append(country).append("}\nStrictNodes 1\n");
        File torrc = new File(DIR + "/torrc");
        try (FileOutputStream o = new FileOutputStream(torrc)) { o.write(rc.toString().getBytes("UTF-8")); }

        ProcessBuilder pb = new ProcessBuilder(TermuxConstants.TERMUX_BIN_PREFIX_DIR_PATH + "/tor", "-f", torrc.getAbsolutePath());
        pb.directory(new File(HOME));
        pb.redirectErrorStream(true);
        Map<String, String> env = pb.environment();
        env.clear();
        env.putAll(new TermuxShellEnvironment().getEnvironment(this, false));
        tor = pb.start();
        tor.getOutputStream().close();

        final Object done = new Object();
        final boolean[] ok = {false};
        pool.execute(() -> {
            try (BufferedReader r = new BufferedReader(new InputStreamReader(tor.getInputStream()))) {
                String line;
                while ((line = r.readLine()) != null) {
                    int i = line.indexOf("Bootstrapped ");
                    if (i >= 0) {
                        try {
                            int p = Integer.parseInt(line.substring(i + 13, line.indexOf('%', i)).trim());
                            if (!"on".equals(state)) set("starting", Math.max(5, p), t("Connecting to the Tor network… ", "الاتصال بشبكة Tor… ") + p + "%");
                            if (p >= 100) synchronized (done) { ok[0] = true; done.notifyAll(); }
                        } catch (Exception ignored) {}
                    } else if (line.contains("[err]")) {
                        message = line.substring(line.indexOf("[err]") + 5).trim();
                    }
                }
            } catch (Exception ignored) {}
            synchronized (done) { done.notifyAll(); }
            if (running && "on".equals(state)) fail(t("Tor stopped unexpectedly", "توقف Tor بشكل غير متوقع"));
        });
        synchronized (done) { if (!ok[0]) done.wait(180_000); }
        if (!ok[0]) {
            fail(t("Tor could not connect (", "تعذّر اتصال Tor (") + (message.isEmpty() ? "timeout" : message) + ")");
        }
    }

    private void newIdentity() {
        if (!"on".equals(state)) return;
        try (Socket s = new Socket()) {
            s.connect(new InetSocketAddress("127.0.0.1", CONTROL_PORT), 3000);
            byte[] cookie = readAll(new File(DIR + "/tor-data/control_auth_cookie"));
            StringBuilder hex = new StringBuilder();
            for (byte b : cookie) hex.append(String.format("%02x", b));
            OutputStream o = s.getOutputStream();
            o.write(("AUTHENTICATE " + hex + "\r\nSIGNAL NEWNYM\r\nQUIT\r\n").getBytes("US-ASCII"));
            o.flush();
            BufferedReader r = new BufferedReader(new InputStreamReader(s.getInputStream()));
            r.readLine(); r.readLine();
        } catch (Exception e) {
            message = e.toString();
        }
        torIp = ""; torCountry = "";
        makeIdentity();
        message = t("New identity… checking IP", "هوية جديدة… فحص الـ IP");
        try { Thread.sleep(3500); } catch (InterruptedException ignored) {}
        checkIp();
    }

    /** Ask through Tor which IP/country the internet sees now. */
    private void checkIp() {
        try {
            Proxy p = new Proxy(Proxy.Type.HTTP, new InetSocketAddress("127.0.0.1", HTTP_PORT));
            String j = get("https://api.ipify.org?format=json", p);
            String ip = j.replaceAll(".*\"ip\"\\s*:\\s*\"([^\"]+)\".*", "$1").trim();
            torIp = ip;
            String g = get("http://ip-api.com/json/" + ip + "?fields=country,countryCode,city", null);
            String c = g.replaceAll(".*\"country\"\\s*:\\s*\"([^\"]*)\".*", "$1");
            String city = g.contains("\"city\"") ? g.replaceAll(".*\"city\"\\s*:\\s*\"([^\"]*)\".*", "$1") : "";
            torCountry = c + (city.isEmpty() ? "" : " • " + city);
            message = vpnMode ? t("Whole phone protected", "الجوال كامل محمي") : t("Terminal protected", "الطرفية محمية");
            updateNotification();
        } catch (Exception e) {
            torIp = "?";
            torCountry = "";
        }
    }

    // ------------------------------------------------------------------ local HTTP / CONNECT proxy → Tor

    private void startProxy() throws Exception {
        proxyServer = new ServerSocket();
        proxyServer.setReuseAddress(true);
        proxyServer.bind(new InetSocketAddress(InetAddress.getByName("127.0.0.1"), HTTP_PORT));
        pool.execute(() -> {
            while (running && proxyServer != null && !proxyServer.isClosed()) {
                try {
                    Socket c = proxyServer.accept();
                    pool.execute(() -> handle(c));
                } catch (Exception ignored) {}
            }
        });
    }

    private void handle(Socket client) {
        Socket up = null;
        try {
            client.setSoTimeout(0);
            InputStream in = client.getInputStream();
            String requestLine = readLine(in);
            if (requestLine == null || requestLine.isEmpty()) { client.close(); return; }
            StringBuilder headers = new StringBuilder();
            String h;
            while ((h = readLine(in)) != null && !h.isEmpty()) {
                String lower = h.toLowerCase();
                if (lower.startsWith("proxy-connection:") || lower.startsWith("proxy-authorization:")) continue;
                headers.append(h).append("\r\n");
            }
            String[] parts = requestLine.split(" ");
            if (parts.length < 3) { client.close(); return; }
            if ("CONNECT".equalsIgnoreCase(parts[0])) {
                int colon = parts[1].lastIndexOf(':');
                int port = colon > 0 ? Integer.parseInt(parts[1].substring(colon + 1)) : 443;
                String host = (colon > 0 ? parts[1].substring(0, colon) : parts[1]).replace("[", "").replace("]", "");
                up = socks5(host, port);
                client.getOutputStream().write("HTTP/1.1 200 Connection established\r\n\r\n".getBytes("US-ASCII"));
                client.getOutputStream().flush();
            } else {
                URL u = new URL(parts[1]);
                int port = u.getPort() > 0 ? u.getPort() : 80;
                up = socks5(u.getHost(), port);
                String path = u.getFile().isEmpty() ? "/" : u.getFile();
                String req = parts[0] + " " + path + " " + parts[2] + "\r\n" + headers + "Connection: close\r\n\r\n";
                up.getOutputStream().write(req.getBytes("ISO-8859-1"));
                up.getOutputStream().flush();
            }
            final Socket upF = up;
            pool.execute(() -> pipe(client, upF));
            pipe(upF, client);
        } catch (Exception e) {
            try {
                client.getOutputStream().write("HTTP/1.1 502 Bad Gateway (M7L Tor)\r\nContent-Length: 0\r\n\r\n".getBytes("US-ASCII"));
            } catch (Exception ignored) {}
            closeQuietly(client);
            closeQuietly(up);
        }
    }

    /** Open a connection through Tor's SOCKS5 port; the hostname is resolved by Tor (no DNS leak). */
    private static Socket socks5(String host, int port) throws Exception {
        Socket s = new Socket();
        s.connect(new InetSocketAddress("127.0.0.1", SOCKS_PORT), 10000);
        s.setSoTimeout(60000);
        OutputStream o = s.getOutputStream();
        InputStream in = s.getInputStream();
        o.write(new byte[]{5, 1, 0});                       // version 5, 1 method, "no auth"
        o.flush();
        if (in.read() != 5 || in.read() != 0) { s.close(); throw new Exception("SOCKS auth refused"); }
        byte[] h = host.getBytes("US-ASCII");
        java.io.ByteArrayOutputStream req = new java.io.ByteArrayOutputStream();
        req.write(new byte[]{5, 1, 0, 3, (byte) h.length});  // CONNECT, domain name
        req.write(h);
        req.write((port >> 8) & 0xff);
        req.write(port & 0xff);
        o.write(req.toByteArray());
        o.flush();
        int ver = in.read(), rep = in.read();
        in.read();                                           // reserved
        int atyp = in.read();
        if (ver != 5 || rep != 0) { s.close(); throw new Exception("SOCKS connect failed (" + rep + ")"); }
        int skip = atyp == 1 ? 4 : atyp == 4 ? 16 : in.read();
        for (int i = 0; i < skip + 2; i++) in.read();       // bound address + port
        s.setSoTimeout(0);
        return s;
    }

    private static void pipe(Socket from, Socket to) {
        byte[] buf = new byte[16384];
        try {
            InputStream in = from.getInputStream();
            OutputStream out = to.getOutputStream();
            int n;
            while ((n = in.read(buf)) != -1) { out.write(buf, 0, n); out.flush(); }
        } catch (Exception ignored) {
        } finally {
            closeQuietly(from);
            closeQuietly(to);
        }
    }

    private static String readLine(InputStream in) throws Exception {
        StringBuilder sb = new StringBuilder();
        int c;
        while ((c = in.read()) != -1) {
            if (c == '\n') break;
            if (c != '\r') sb.append((char) c);
            if (sb.length() > 16384) break;
        }
        return (c == -1 && sb.length() == 0) ? null : sb.toString();
    }

    // ------------------------------------------------------------------ whole-phone VPN

    private boolean startVpn() {
        if (Build.VERSION.SDK_INT < 29) {
            fail(t("Whole-phone mode needs Android 10 or newer", "وضع الجوال كامل يحتاج أندرويد 10 أو أحدث"));
            return false;
        }
        try {
            Builder b = new Builder()
                .setSession("M7L Privacy (Tor)")
                .setMtu(1500)
                .addAddress("10.111.222.1", 32)
                .addRoute("0.0.0.0", 0)
                .addDnsServer("10.111.222.2")
                .addDisallowedApplication(getPackageName());   // Tor itself (and the terminal) must reach the internet
            try { b.addAddress("fd00:111:222::1", 128).addRoute("::", 0); } catch (Exception ignored) {}
            b.setHttpProxy(ProxyInfo.buildDirectProxy("127.0.0.1", HTTP_PORT));
            Intent open = new Intent(this, M7LHomeActivity.class);
            b.setConfigureIntent(PendingIntent.getActivity(this, 0, open, PendingIntent.FLAG_IMMUTABLE));
            tun = b.establish();
            if (tun == null) {
                fail(t("VPN permission was not given", "لم يتم منح صلاحية VPN"));
                return false;
            }
            // Read and drop anything that ignores the proxy (fail-closed: no leaks of the real IP).
            final ParcelFileDescriptor fd = tun;
            pool.execute(() -> {
                byte[] buf = new byte[32767];
                try (FileInputStream in = new FileInputStream(fd.getFileDescriptor())) {
                    while (running && in.read(buf) >= 0) { /* drop */ }
                } catch (Exception ignored) {}
            });
            return true;
        } catch (Exception e) {
            fail("VPN: " + e.getMessage());
            return false;
        }
    }

    // ------------------------------------------------------------------ terminal environment

    /** ~/.m7l/tor_env is sourced by new terminal pages and tools. */
    private void writeEnv(boolean on) {
        File f = new File(ENV_FILE);
        if (!on) { f.delete(); return; }
        String p = "http://127.0.0.1:" + HTTP_PORT;
        String env = "# M7L Privacy: route terminal traffic through Tor (only while the proxy is alive)\n" +
            "if ! (exec 3<>/dev/tcp/127.0.0.1/" + HTTP_PORT + ") 2>/dev/null; then rm -f \"$HOME/.m7l/tor_env\"; return 0 2>/dev/null; fi\n" +
            "export http_proxy=" + p + " https_proxy=" + p + " HTTP_PROXY=" + p + " HTTPS_PROXY=" + p + "\n" +
            "export ALL_PROXY=" + p + " all_proxy=" + p + "\n" +
            "export no_proxy=localhost,127.0.0.1 NO_PROXY=localhost,127.0.0.1\n" +
            "export M7L_TOR=1\n" +
            "# M7L fake identity (device, browser, hostname) - files are read live, so New identity applies at once\n" +
            "export PATH=\"$HOME/.m7l/fake/bin:$PATH\"\n" +
            "export CURL_HOME=\"$HOME/.m7l/fake\" WGETRC=\"$HOME/.m7l/fake/wgetrc\"\n" +
            "export PYTHONPATH=\"$HOME/.m7l/fake/py${PYTHONPATH:+:$PYTHONPATH}\"\n";
        try {
            new File(DIR).mkdirs();
            try (FileOutputStream o = new FileOutputStream(f)) { o.write(env.getBytes("UTF-8")); }
        } catch (Exception ignored) {}
    }


    // ------------------------------------------------------------------ fake identity (terminal)

    private static final String FAKE = DIR + "/fake";
    // brand, model, device, android version, sdk
    private static final String[][] DEVICES = {
        {"Google", "Pixel 8 Pro", "husky", "14", "34"}, {"Google", "Pixel 7", "panther", "13", "33"},
        {"Google", "Pixel 9", "tokay", "15", "35"}, {"samsung", "SM-S918B", "dm3q", "14", "34"},
        {"samsung", "SM-A546B", "a54x", "14", "34"}, {"Xiaomi", "23049PCD8G", "fuxi", "14", "34"},
        {"OnePlus", "CPH2449", "OP5958L1", "14", "34"}, {"Sony", "XQ-DQ72", "pdx234", "14", "34"},
        {"motorola", "XT2301-4", "rtwo", "13", "33"}, {"Nothing", "A065", "Pong", "14", "34"},
        {"OPPO", "CPH2581", "OP5A0DL1", "14", "34"}, {"HONOR", "PGT-N19", "HNPGT", "14", "34"},
    };
    // label, user-agent
    private static final String[][] BROWSERS = {
        {"Chrome 131 • Windows 11", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"},
        {"Chrome 130 • macOS", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"},
        {"Firefox 133 • Windows", "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0"},
        {"Firefox 132 • Linux", "Mozilla/5.0 (X11; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0"},
        {"Safari 18 • macOS", "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_7_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15"},
        {"Edge 131 • Windows", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0"},
        {"Chrome 131 • Linux", "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"},
    };

    /** Picks a random device + browser + hostname and writes the files the terminal reads. */
    private void makeIdentity() {
        java.security.SecureRandom r = new java.security.SecureRandom();
        String[] d = DEVICES[r.nextInt(DEVICES.length)];
        String[] b = BROWSERS[r.nextInt(BROWSERS.length)];
        String abc = "ABCDEFGHJKLMNPQRSTUVWXYZ0123456789";
        StringBuilder host = new StringBuilder(r.nextBoolean() ? "DESKTOP-" : "LAPTOP-");
        for (int i = 0; i < 7; i++) host.append(abc.charAt(r.nextInt(abc.length())));
        StringBuilder serial = new StringBuilder();
        for (int i = 0; i < 12; i++) serial.append(abc.charAt(r.nextInt(abc.length())));
        String androidId = Long.toHexString(r.nextLong()).replace("-", "");
        while (androidId.length() < 16) androidId = "0" + androidId;
        String ua = b[1];
        String sh = TermuxConstants.TERMUX_BIN_PREFIX_DIR_PATH + "/sh";
        try {
            new File(FAKE + "/bin").mkdirs();
            new File(FAKE + "/py").mkdirs();
            write(FAKE + "/identity.env",
                "M7L_UA=" + ua + "\nM7L_HOST=" + host + "\nM7L_BRAND=" + d[0] + "\nM7L_MODEL=" + d[1] +
                "\nM7L_DEVICE=" + d[2] + "\nM7L_ANDROID=" + d[3] + "\nM7L_SDK=" + d[4] + "\nM7L_SERIAL=" + serial +
                "\nM7L_ANDROID_ID=" + androidId + "\n");
            // curl / wget read these on every run
            write(FAKE + "/.curlrc", "user-agent = \"" + ua + "\"\n");
            write(FAKE + "/wgetrc", "user_agent = " + ua + "\n");
            // getprop: fake device values, everything else from the real one
            write(FAKE + "/bin/getprop", "#!" + sh + "\n" +
                "case \"$1\" in\n" +
                "  ro.product.brand|ro.product.manufacturer|ro.product.system.brand|ro.product.vendor.brand) echo '" + d[0] + "';;\n" +
                "  ro.product.model|ro.product.system.model|ro.product.vendor.model) echo '" + d[1] + "';;\n" +
                "  ro.product.device|ro.product.name|ro.product.system.device|ro.build.product) echo '" + d[2] + "';;\n" +
                "  ro.build.version.release|ro.build.version.release_or_codename) echo '" + d[3] + "';;\n" +
                "  ro.build.version.sdk) echo '" + d[4] + "';;\n" +
                "  ro.serialno|ro.boot.serialno) echo '" + serial + "';;\n" +
                "  net.hostname) echo '" + host + "';;\n" +
                "  *) exec /system/bin/getprop \"$@\";;\n" +
                "esac\n");
            write(FAKE + "/bin/hostname", "#!" + sh + "\necho '" + host + "'\n");
            // python tools: hostname, default User-Agent for requests / urllib
            write(FAKE + "/py/sitecustomize.py",
                "# M7L fake identity (active only while M7L Privacy is on)\n" +
                "import os\n" +
                "_f = os.path.expanduser('~/.m7l/fake/identity.env')\n" +
                "if os.path.exists(_f):\n" +
                "    _id = dict(l.rstrip('\\n').split('=', 1) for l in open(_f) if '=' in l)\n" +
                "    _ua, _hn = _id.get('M7L_UA'), _id.get('M7L_HOST')\n" +
                "    os.environ['HOSTNAME'] = _hn or ''\n" +
                "    try:\n" +
                "        import socket, platform\n" +
                "        socket.gethostname = lambda: _hn\n" +
                "        platform.node = lambda: _hn\n" +
                "    except Exception:\n" +
                "        pass\n" +
                "    try:\n" +
                "        import urllib.request as _ur\n" +
                "        _bo = _ur.build_opener\n" +
                "        def _build(*h):\n" +
                "            o = _bo(*h)\n" +
                "            o.addheaders = [('User-agent', _ua)]\n" +
                "            return o\n" +
                "        _ur.build_opener = _build\n" +
                "    except Exception:\n" +
                "        pass\n" +
                "    try:\n" +
                "        import importlib.util\n" +
                "        if importlib.util.find_spec('requests'):\n" +
                "            import requests.utils as _ru\n" +
                "            _ru.default_user_agent = lambda *a, **k: _ua\n" +
                "    except Exception:\n" +
                "        pass\n");
            Os.chmod(FAKE + "/bin/getprop", 0700);
            Os.chmod(FAKE + "/bin/hostname", 0700);
            fakeDevice = d[0].substring(0, 1).toUpperCase() + d[0].substring(1) + " " + d[1] + " • Android " + d[3];
            fakeBrowser = b[0];
            fakeHost = host.toString();
        } catch (Exception e) {
            message = "identity: " + e.getMessage();
        }
    }

    private void clearIdentity() {
        deleteTree(new File(FAKE));
        fakeDevice = ""; fakeBrowser = ""; fakeHost = "";
    }

    private static void deleteTree(File f) {
        File[] kids = f.listFiles();
        if (kids != null) for (File k : kids) deleteTree(k);
        f.delete();
    }

    private static void write(String path, String text) throws Exception {
        try (FileOutputStream o = new FileOutputStream(path, false)) { o.write(text.getBytes("UTF-8")); }
    }

    // ------------------------------------------------------------------ helpers

    private int shell(String cmd, boolean showProgress) {
        try {
            HashMap<String, String> env = new TermuxShellEnvironment().getEnvironment(this, false);
            env.put("DEBIAN_FRONTEND", "noninteractive");
            ProcessBuilder pb = new ProcessBuilder(TermuxConstants.TERMUX_BIN_PREFIX_DIR_PATH + "/bash", "-c", cmd);
            pb.directory(new File(HOME));
            pb.redirectErrorStream(true);
            Map<String, String> pe = pb.environment();
            pe.clear();
            pe.putAll(env);
            Process p = pb.start();
            p.getOutputStream().close();
            try (BufferedReader r = new BufferedReader(new InputStreamReader(p.getInputStream()))) {
                String line;
                int n = 0;
                while ((line = r.readLine()) != null) if (showProgress) progress = Math.min(4, 2 + (++n / 20));
            }
            return p.waitFor();
        } catch (Exception e) {
            return -1;
        }
    }

    private static String get(String url, Proxy proxy) throws Exception {
        java.net.HttpURLConnection c = (java.net.HttpURLConnection) (proxy != null ? new URL(url).openConnection(proxy) : new URL(url).openConnection());
        c.setConnectTimeout(25000);
        c.setReadTimeout(25000);
        c.setRequestProperty("User-Agent", "curl/8");
        try (InputStream in = c.getInputStream()) { return new String(readStream(in), "UTF-8"); }
    }

    /** The phone's real public IP (direct, not through Tor). */
    public static String realIp() {
        try {
            String j = get("https://api.ipify.org?format=json", Proxy.NO_PROXY);
            return j.replaceAll(".*\"ip\"\\s*:\\s*\"([^\"]+)\".*", "$1").trim();
        } catch (Exception e) {
            return "?";
        }
    }

    private static byte[] readAll(File f) throws Exception {
        try (FileInputStream in = new FileInputStream(f)) { return readStream(in); }
    }

    private static byte[] readStream(InputStream in) throws Exception {
        java.io.ByteArrayOutputStream bo = new java.io.ByteArrayOutputStream();
        byte[] b = new byte[8192];
        int n;
        while ((n = in.read(b)) != -1) bo.write(b, 0, n);
        return bo.toByteArray();
    }

    private static void closeQuietly(Socket s) {
        try { if (s != null) s.close(); } catch (Exception ignored) {}
    }

    private void set(String st, int p, String msg) {
        state = st;
        progress = p;
        message = msg;
    }

    private String t(String en, String ar) {
        return "ar".equals(getSharedPreferences("m7l_prefs", MODE_PRIVATE).getString("lang", "en")) ? ar : en;
    }

    private Notification notification(String text) {
        NotificationManager nm = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
        if (Build.VERSION.SDK_INT >= 26 && nm.getNotificationChannel(CHANNEL) == null) {
            nm.createNotificationChannel(new NotificationChannel(CHANNEL, "M7L Privacy", NotificationManager.IMPORTANCE_LOW));
        }
        Intent stop = new Intent(this, M7LPrivacyService.class).setAction(ACTION_STOP);
        PendingIntent stopPi = PendingIntent.getService(this, 1, stop, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        PendingIntent openPi = PendingIntent.getActivity(this, 2, new Intent(this, M7LHomeActivity.class), PendingIntent.FLAG_IMMUTABLE);
        Notification.Builder nb = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(this, CHANNEL) : new Notification.Builder(this);
        nb.setSmallIcon(R.drawable.ic_service_notification)
            .setContentTitle("M7L Privacy • Tor")
            .setContentText(text)
            .setOngoing(true)
            .setContentIntent(openPi)
            .addAction(0, t("Stop", "إيقاف"), stopPi);
        return nb.build();
    }

    private void updateNotification() {
        String text = (vpnMode ? "📱 " : ">_ ") + (torIp.isEmpty() ? message : torIp + (torCountry.isEmpty() ? "" : "  •  " + torCountry));
        NotificationManager nm = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
        nm.notify(7701, notification(text));
    }
}
