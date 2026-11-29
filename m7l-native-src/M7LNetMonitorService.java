package com.termux.app;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.media.AudioManager;
import android.media.ToneGenerator;
import android.os.Build;
import android.os.IBinder;
import android.os.PowerManager;

import org.json.JSONObject;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Background "network shield": intruder alerts, join/leave log, outage log, optional speed history. */
public class M7LNetMonitorService extends Service {

    public static final String CH_STATUS = "m7l_net_status", CH_ALERT = "m7l_net_alert";
    public static volatile boolean running = false;
    public static volatile String lastStatus = "";
    private volatile boolean stop = false;
    private Thread worker;
    private PowerManager.WakeLock wake;

    public static void start(Context c) {
        Intent i = new Intent(c, M7LNetMonitorService.class);
        if (Build.VERSION.SDK_INT >= 26) c.startForegroundService(i); else c.startService(i);
    }

    public static void stop(Context c) { c.stopService(new Intent(c, M7LNetMonitorService.class)); }

    static boolean ar(Context c) { return "ar".equals(c.getSharedPreferences("m7l_prefs", MODE_PRIVATE).getString("lang", "en")); }

    static void channels(Context c) {
        if (Build.VERSION.SDK_INT < 26) return;
        NotificationManager nm = (NotificationManager) c.getSystemService(NOTIFICATION_SERVICE);
        NotificationChannel s = new NotificationChannel(CH_STATUS, "M7L Network Shield", NotificationManager.IMPORTANCE_LOW);
        NotificationChannel a = new NotificationChannel(CH_ALERT, "M7L Network Alerts", NotificationManager.IMPORTANCE_HIGH);
        a.enableVibration(true); a.setVibrationPattern(new long[]{0, 300, 150, 300, 150, 600});
        nm.createNotificationChannel(s); nm.createNotificationChannel(a);
    }

    private Notification status(String text) {
        Intent open = new Intent(this, M7LNetActivity.class);
        PendingIntent pi = PendingIntent.getActivity(this, 1, open, Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0);
        Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(this, CH_STATUS) : new Notification.Builder(this);
        return b.setSmallIcon(android.R.drawable.ic_lock_lock)
            .setContentTitle(ar(this) ? "🛡️ درع الشبكة شغال" : "🛡️ Network shield active")
            .setContentText(text).setOngoing(true).setContentIntent(pi).build();
    }

    public static void alert(Context c, String title, String text) {
        channels(c);
        Intent open = new Intent(c, M7LNetActivity.class);
        PendingIntent pi = PendingIntent.getActivity(c, 2, open, Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0);
        Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(c, CH_ALERT) : new Notification.Builder(c);
        b.setSmallIcon(android.R.drawable.stat_sys_warning).setContentTitle(title).setContentText(text)
            .setStyle(new Notification.BigTextStyle().bigText(text)).setAutoCancel(true).setContentIntent(pi);
        if (Build.VERSION.SDK_INT < 26) { b.setPriority(Notification.PRIORITY_HIGH); b.setVibrate(new long[]{0, 300, 150, 300}); }
        ((NotificationManager) c.getSystemService(NOTIFICATION_SERVICE)).notify((int) (System.currentTimeMillis() % 100000), b.build());
        try {
            if (M7LNet.cfg().optBoolean("sound", true)) {
                ToneGenerator tg = new ToneGenerator(AudioManager.STREAM_NOTIFICATION, 90);
                tg.startTone(ToneGenerator.TONE_CDMA_ALERT_CALL_GUARD, 700);
            }
        } catch (Exception ignored) {}
    }

    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        channels(this);
        startForeground(7311, status(ar(this) ? "جاري التشغيل..." : "Starting..."));
        if (worker == null) {
            try {
                wake = ((PowerManager) getSystemService(POWER_SERVICE)).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "m7l:netshield");
                wake.acquire();
            } catch (Exception ignored) {}
            stop = false;
            worker = new Thread(this::loop, "m7l-net-shield");
            worker.start();
        }
        running = true;
        return START_STICKY;
    }

    private void loop() {
        boolean ar = ar(this);
        Set<String> online = new HashSet<>();
        boolean first = true;
        long lastDev = 0, lastSpeed = 0, downSince = 0;
        while (!stop) {
            JSONObject cfg = M7LNet.cfg();
            long now = M7LNet.now();
            boolean up = M7LNet.tcp("1.1.1.1", 53, 3000) || M7LNet.tcp("8.8.8.8", 53, 3000) || M7LNet.tcp("9.9.9.9", 53, 3000);
            if (!up && downSince == 0) downSince = now;
            if (up && downSince != 0) {
                long d = now - downSince;
                if (d >= 10) {
                    M7LNet.write(M7LNet.OUTAGES, downSince + "\t" + now + "\n", true);
                    alert(this, ar ? "📶 النت رجع" : "📶 Internet is back", ar ? ("النت كان فاصل " + d + " ثانية") : ("Internet was down for " + d + " s"));
                }
                downSince = 0;
            }
            if (now - lastDev >= cfg.optInt("devices_min", 5) * 60L) {
                lastDev = now;
                final int[] cnt = {0};
                List<M7LNet.Device> found = M7LNet.scan(this, new M7LNet.ScanListener() {
                    public void log(String l) {}
                    public void progress(int p, String s) {}
                    public void found(M7LNet.Device d) { cnt[0]++; }
                });
                JSONObject known = M7LNet.db();
                Set<String> cur = new HashSet<>();
                String alertMode = cfg.optString("alert", "untrusted");
                for (M7LNet.Device d : found) {
                    String k = d.key();
                    cur.add(k);
                    if (online.contains(k)) continue;
                    if (d.isNew) {
                        M7LNet.logEvent("new", d.mac, d.ip, d.label());
                        if (!"none".equals(alertMode))
                            alert(this, ar ? "⚠ جهاز جديد دخل شبكتك" : "⚠ New device on your network", d.ip + "  " + d.mac + "  " + (d.vendor.isEmpty() ? d.host : d.vendor));
                    } else {
                        if (!first) M7LNet.logEvent("join", d.mac, d.ip, d.label());
                        if (!first && "untrusted".equals(alertMode) && !d.trusted && !d.router && !d.me)
                            alert(this, ar ? "⚠ جهاز غير موثوق دخل" : "⚠ Untrusted device joined", d.label() + "  " + d.ip);
                        if (!first && "all".equals(alertMode))
                            alert(this, ar ? "➕ جهاز دخل" : "➕ Device joined", d.label() + "  " + d.ip);
                    }
                }
                for (String k : online) if (!cur.contains(k)) {
                    JSONObject o = known.optJSONObject(k);
                    M7LNet.logEvent("leave", k, "", o == null ? "" : o.optString("name"));
                }
                online = cur;
                first = false;
                lastStatus = (ar ? found.size() + " جهاز • " : found.size() + " devices • ") + (up ? (ar ? "النت شغال" : "internet OK") : (ar ? "النت فاصل" : "internet DOWN"));
                ((android.app.NotificationManager) getSystemService(NOTIFICATION_SERVICE)).notify(7311, status(lastStatus));
            }
            int sp = cfg.optInt("speed_min", 0);
            if (sp > 0 && up && now - lastSpeed >= sp * 60L) { lastSpeed = now; M7LNet.speedTest((p, v) -> {}); }
            for (int i = 0; i < Math.max(5, cfg.optInt("ping_sec", 30)) && !stop; i++) {
                if (i % 4 == 0) arpTick(ar);
                if (i % 8 == 2) homeTick(ar);
                try { Thread.sleep(1000); } catch (InterruptedException e) { break; }
            }
        }
    }

    private long lastArpAlert = 0, lastSniff = 0;
    public static volatile String arpState = "";

    /** ARP guard: runs every ~4 s while the service is on. */
    private void arpTick(boolean ar) {
        JSONObject c = M7LNet.cfg();
        if (!c.optBoolean("arp_on")) { arpState = ""; return; }
        M7LNet.ArpStatus st = M7LNet.arpCheck(this);
        if (st == null) return;
        if (st.expected.isEmpty()) {
            if (st.dups.isEmpty() && !st.gwMac.isEmpty()) M7LNet.arpLearn(this);
            return;
        }
        long now = M7LNet.now();
        String[] att = {st.attacker};
        int bad = 0;
        if (now - lastSniff >= 20) { lastSniff = now; bad = Math.max(0, M7LNet.arpSniff(st, 3, att)); }
        boolean attack = st.spoofed || st.dupGw || bad > 0;
        if (attack) {
            String who = att[0] == null || att[0].isEmpty() ? st.gwMac : att[0];
            String v = M7LNet.vendor(who);
            arpState = "ATTACK " + who;
            if (c.optBoolean("arp_lock") || st.spoofed) M7LNet.arpLock(st, true);
            if (now - lastArpAlert > 60) {
                lastArpAlert = now;
                M7LNet.arpLog("ATTACK\t" + who + "\t" + v + "\t" + (st.spoofed ? "gateway MAC changed" : st.dupGw ? "gateway MAC used by another IP" : bad + " fake ARP replies"));
                alert(this, ar ? "🚨 هجوم ARP على شبكتك!" : "🚨 ARP attack on your network!",
                    (ar ? "جهاز يحاول ينتحل الراوتر: " : "A device is impersonating the router: ") + who + (v.isEmpty() ? "" : " (" + v + ")")
                    + (ar ? "\nتم إرجاع MAC الراوتر الحقيقي" : "\nReal router MAC restored"));
                String act = c.optString("arp_action", "alert");
                if ("wifi".equals(act)) M7LNet.su("svc wifi disable", 10);
                else if ("vpn".equals(act)) M7LNet.startVpn(this);
            }
        } else {
            arpState = st.locked ? "LOCKED" : "OK";
            if (c.optBoolean("arp_lock") && !st.locked) M7LNet.arpLock(st, true);
        }
        if (c.optBoolean("arp_filter")) M7LNet.arpFilter(st, true);
    }

    private long lastHomeAlert = 0, lastHomeSniff = 0;
    public static volatile String homeState = "";
    public static volatile int homeWatched = 0;

    /** Whole-house protection: watches every device's IP/MAC, repairs poisoned caches. */
    private void homeTick(boolean ar) {
        JSONObject c = M7LNet.cfg();
        if (!c.optBoolean("home_on")) { homeState = ""; return; }
        M7LNet.ArpStatus st = M7LNet.arpCheck(this);
        if (st == null) return;
        if (st.expected.isEmpty()) { if (st.dups.isEmpty() && !st.gwMac.isEmpty()) M7LNet.arpLearn(this); return; }
        long now = M7LNet.now();
        boolean sniff = now - lastHomeSniff >= 30;
        if (sniff) lastHomeSniff = now;
        M7LNet.HomeStatus h = M7LNet.homeCheck(this, st, sniff);
        homeWatched = h.watched;
        boolean attack = !h.attacks.isEmpty() || st.spoofed || st.dupGw;
        if (attack) {
            homeState = "ATTACK";
            if (c.optBoolean("home_fix", true)) M7LNet.counterArp(st, h.pairs, 3);
            if (now - lastHomeAlert > 60) {
                lastHomeAlert = now;
                String who = h.attackers.isEmpty() ? st.attacker : h.attackers.iterator().next();
                String v = M7LNet.vendor(who == null ? "" : who);
                M7LNet.arpLog("HOME\t" + who + "\t" + v + "\t" + (h.attacks.isEmpty() ? "gateway spoofing" : android.text.TextUtils.join(" | ", h.attacks)));
                alert(this, ar ? "🚨 هجوم ARP على أجهزة البيت!" : "🚨 ARP attack on your home devices!",
                    (ar ? "المهاجم: " : "Attacker: ") + who + (v.isEmpty() ? "" : " (" + v + ")") + "\n" + (ar ? "الضحايا: " : "Victims: ") + h.victims
                    + (c.optBoolean("home_fix", true) ? (ar ? "\nجاري إصلاح العناوين تلقائي" : "\nRepairing addresses automatically") : ""));
            }
        } else homeState = "OK";
    }

    @Override public void onDestroy() {
        stop = true; running = false;
        if (worker != null) worker.interrupt();
        try { if (wake != null && wake.isHeld()) wake.release(); } catch (Exception ignored) {}
        super.onDestroy();
    }

    @Override public IBinder onBind(Intent intent) { return null; }
}
