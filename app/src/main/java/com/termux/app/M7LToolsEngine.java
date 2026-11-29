package com.termux.app;

import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/** Pure-Java helpers for the native M7L tools: formula evaluator, number format, query transforms. */
public final class M7LToolsEngine {

    private M7LToolsEngine() {}

    // ------------------------------------------------------------------ formula evaluator (Python-like subset)

    public static double eval(String src, Map<String, Double> vars) {
        P p = new P(src, vars);
        double v = p.cond();
        p.ws();
        if (p.i < p.s.length()) throw new IllegalArgumentException("unexpected '" + p.s.substring(p.i) + "'");
        return v;
    }

    private static final class P {
        final String s; final Map<String, Double> vars; int i = 0;
        P(String s, Map<String, Double> v) { this.s = s; this.vars = v; }

        void ws() { while (i < s.length() && Character.isWhitespace(s.charAt(i))) i++; }

        boolean word(String w) {
            ws();
            if (s.startsWith(w, i)) {
                int e = i + w.length();
                if (e >= s.length() || !(Character.isLetterOrDigit(s.charAt(e)) || s.charAt(e) == '_')) { i = e; return true; }
            }
            return false;
        }

        boolean sym(String w) {
            ws();
            if (s.startsWith(w, i)) { i += w.length(); return true; }
            return false;
        }

        double cond() {
            double a = or();
            int save = i;
            if (word("if")) {
                double c = or();
                if (!word("else")) throw new IllegalArgumentException("missing else");
                double b = cond();
                return c != 0 ? a : b;
            }
            i = save;
            return a;
        }

        double or() {
            double a = and();
            while (word("or")) { double b = and(); a = (a != 0 || b != 0) ? (a != 0 ? a : b) : 0; }
            return a;
        }

        double and() {
            double a = not();
            while (word("and")) { double b = not(); a = (a != 0 && b != 0) ? b : 0; }
            return a;
        }

        double not() {
            if (word("not")) return not() == 0 ? 1 : 0;
            return cmp();
        }

        double cmp() {
            double a = add();
            while (true) {
                ws();
                if (sym("<=")) { double b = add(); a = a <= b ? 1 : 0; }
                else if (sym(">=")) { double b = add(); a = a >= b ? 1 : 0; }
                else if (sym("==")) { double b = add(); a = a == b ? 1 : 0; }
                else if (sym("!=")) { double b = add(); a = a != b ? 1 : 0; }
                else if (sym("<")) { double b = add(); a = a < b ? 1 : 0; }
                else if (sym(">")) { double b = add(); a = a > b ? 1 : 0; }
                else return a;
            }
        }

        double add() {
            double a = mul();
            while (true) {
                if (sym("+")) a += mul();
                else if (sym("-")) a -= mul();
                else return a;
            }
        }

        double mul() {
            double a = unary();
            while (true) {
                ws();
                if (s.startsWith("**", i)) return a;
                if (sym("//")) a = Math.floor(a / unary());
                else if (sym("*")) a *= unary();
                else if (sym("/")) { double b = unary(); if (b == 0) throw new ArithmeticException("division by zero"); a /= b; }
                else if (sym("%")) { double b = unary(); a = a - b * Math.floor(a / b); }
                else return a;
            }
        }

        double unary() {
            if (sym("-")) return -unary();
            if (sym("+")) return unary();
            return power();
        }

        double power() {
            double a = atom();
            if (sym("**")) return Math.pow(a, unary());
            return a;
        }

        double atom() {
            ws();
            if (i >= s.length()) throw new IllegalArgumentException("unexpected end");
            char c = s.charAt(i);
            if (c == '(') {
                i++;
                double v = cond();
                if (!sym(")")) throw new IllegalArgumentException("missing )");
                return v;
            }
            if (Character.isDigit(c) || c == '.') {
                int st = i;
                while (i < s.length() && (Character.isDigit(s.charAt(i)) || s.charAt(i) == '.' || s.charAt(i) == '_')) i++;
                if (i < s.length() && (s.charAt(i) == 'e' || s.charAt(i) == 'E')) {
                    int k = i + 1;
                    if (k < s.length() && (s.charAt(k) == '+' || s.charAt(k) == '-')) k++;
                    if (k < s.length() && Character.isDigit(s.charAt(k))) {
                        i = k;
                        while (i < s.length() && Character.isDigit(s.charAt(i))) i++;
                    }
                }
                return Double.parseDouble(s.substring(st, i).replace("_", ""));
            }
            if (Character.isLetter(c) || c == '_') {
                int st = i;
                while (i < s.length() && (Character.isLetterOrDigit(s.charAt(i)) || s.charAt(i) == '_' || s.charAt(i) == '.')) i++;
                String name = s.substring(st, i);
                if (name.startsWith("math.")) name = name.substring(5);
                if (sym("(")) {
                    List<Double> a = new ArrayList<>();
                    if (!sym(")")) {
                        do { a.add(cond()); } while (sym(","));
                        if (!sym(")")) throw new IllegalArgumentException("missing )");
                    }
                    return call(name, a);
                }
                if (name.equals("True")) return 1;
                if (name.equals("False")) return 0;
                if (vars != null && vars.containsKey(name)) return vars.get(name);
                switch (name) {
                    case "pi": return Math.PI;
                    case "e": return Math.E;
                    case "tau": return Math.PI * 2;
                    case "inf": return Double.POSITIVE_INFINITY;
                }
                throw new IllegalArgumentException("unknown name " + name);
            }
            throw new IllegalArgumentException("unexpected '" + c + "'");
        }

        double call(String f, List<Double> a) {
            double x = a.isEmpty() ? 0 : a.get(0);
            switch (f) {
                case "sqrt": return Math.sqrt(x);
                case "log10": return Math.log10(x);
                case "log2": return Math.log(x) / Math.log(2);
                case "log": return a.size() > 1 ? Math.log(x) / Math.log(a.get(1)) : Math.log(x);
                case "exp": return Math.exp(x);
                case "sin": return Math.sin(x);
                case "cos": return Math.cos(x);
                case "tan": return Math.tan(x);
                case "asin": return Math.asin(x);
                case "acos": return Math.acos(x);
                case "atan": return Math.atan(x);
                case "atan2": return Math.atan2(x, a.get(1));
                case "radians": return Math.toRadians(x);
                case "degrees": return Math.toDegrees(x);
                case "abs": case "fabs": return Math.abs(x);
                case "floor": return Math.floor(x);
                case "ceil": return Math.ceil(x);
                case "int": case "trunc": return x < 0 ? Math.ceil(x) : Math.floor(x);
                case "float": return x;
                case "pow": return Math.pow(x, a.get(1));
                case "hypot": return Math.hypot(x, a.get(1));
                case "round": {
                    int n = a.size() > 1 ? (int) (double) a.get(1) : 0;
                    double m = Math.pow(10, n);
                    return Math.rint(x * m) / m;
                }
                case "min": { double r = x; for (double v : a) r = Math.min(r, v); return r; }
                case "max": { double r = x; for (double v : a) r = Math.max(r, v); return r; }
                case "sum": { double r = 0; for (double v : a) r += v; return r; }
                case "factorial": { double r = 1; for (int k = 2; k <= (int) x; k++) r *= k; return r; }
            }
            throw new IllegalArgumentException("unknown function " + f);
        }
    }

    /** Same look as the Python tools: 1,234.5 / 1.2e+10 */
    public static String fmt(double x) {
        if (Double.isNaN(x) || Double.isInfinite(x)) return String.valueOf(x);
        if (x != 0 && (Math.abs(x) >= 1e9 || Math.abs(x) < 1e-4)) return new java.math.BigDecimal(x).round(new java.math.MathContext(6)).stripTrailingZeros().toString().replace("E+", "e+").replace("E-", "e-");
        String s = String.format(Locale.US, "%,.6f", x);
        if (s.contains(".")) { s = s.replaceAll("0+$", ""); if (s.endsWith(".")) s = s.substring(0, s.length() - 1); }
        return s;
    }

    // ------------------------------------------------------------------ query transforms used by the web lookups

    /** Returns the transformed query, or null if this transform needs the console version. */
    public static String transform(String t, String q) {
        if (t == null || t.isEmpty() || t.equals("null")) return q;
        switch (t) {
            case "''": return "";
            case "q.lower()": return q.toLowerCase(Locale.ROOT);
            case "q.upper()": return q.toUpperCase(Locale.ROOT);
            case "q.strip().replace(' ', '_')": return q.trim().replace(' ', '_');
            case "hashlib.md5(q.strip().lower().encode()).hexdigest()": return md5(q.trim().toLowerCase(Locale.ROOT));
            case "re.sub(r'^https?://', '', q).split('/')[0].strip()": return q.replaceFirst("^https?://", "").split("/")[0].trim();
            case "'/'.join(x.strip() for x in q.split(','))": {
                StringBuilder b = new StringBuilder();
                for (String x : q.split(",", -1)) { if (b.length() > 0) b.append('/'); b.append(x.trim()); }
                return b.toString();
            }
            case "'lat=%s&lon=%s' % tuple(x.strip() for x in q.split(','))": {
                String[] p = q.split(",");
                if (p.length != 2) throw new IllegalArgumentException("lat, lon");
                return "lat=" + p[0].trim() + "&lon=" + p[1].trim();
            }
        }
        if (t.equals("hashlib.sha256(q.strip().lower().encode()).hexdigest()")) return sha256(q.trim().toLowerCase(Locale.ROOT));
        if (t.equals("q.strip().split('@')[-1].strip().lower()")) { String[] p = q.trim().split("@"); return p[p.length - 1].trim().toLowerCase(Locale.ROOT); }
        if (t.startsWith("urllib.parse.urlencode({'q': q, 'langpair'")) {
            String text = q, pair;
            int bar = q.lastIndexOf(" | ");
            if (bar > 0 && q.substring(bar + 3).matches("[a-zA-Z-]{2,5}\\|[a-zA-Z-]{2,5}")) { text = q.substring(0, bar); pair = q.substring(bar + 3); }
            else pair = text.matches("(?s).*[\\u0600-\\u06FF].*") ? "ar|en" : "en|ar";
            return "q=" + enc(text) + "&langpair=" + enc(pair);
        }
        if (t.startsWith("urllib.parse.urlencode({'city'")) {
            String[] p = (q + ",").split(",", -1);
            String method = q.toLowerCase(Locale.ROOT).contains("oman") ? "8" : "4";
            return "city=" + enc(p[0].trim()) + "&country=" + enc(p[1].trim()) + "&method=" + method;
        }
        return null;
    }

    public static boolean transformSupported(String t) {
        try { return transform(t, "1,2") != null; } catch (Exception e) { return true; }
    }

    public static String enc(String s) {
        try { return java.net.URLEncoder.encode(s, "UTF-8").replace("+", "%20"); } catch (Exception e) { return s; }
    }

    static String sha256(String s) {
        try {
            byte[] d = MessageDigest.getInstance("SHA-256").digest(s.getBytes("UTF-8"));
            StringBuilder b = new StringBuilder();
            for (byte x : d) b.append(String.format("%02x", x));
            return b.toString();
        } catch (Exception e) { return s; }
    }

    /** Sample input for each web lookup – used by the "check all tools" screen. */
    public static String sample(String name) {
        switch (name) {
            case "IPInfoLookup": case "IPWhoIs": case "RDAPIP": case "InternetDBScan": case "IPRouting": return "8.8.8.8";
            case "AbuseContact": return "1.1.1.1";
            case "ASNLookup": case "ASPrefixes": return "AS13335";
            case "HSTSPreload": case "RDAPDomain": case "CertHistory": case "URLScanSearch": case "ReverseIPLookup": return "example.com";
            case "RedditUser": return "spez";
            case "SubredditInfo": return "android";
            case "RedditSearch": case "HackerNewsSearch": case "ArchiveSearch": case "NewsSearch": return "android";
            case "HackerNewsUser": return "pg";
            case "BlueskyProfile": return "bsky.app";
            case "KeybaseLookup": return "chris";
            case "GravatarProfile": return "beau@dentedreality.com.au";
            case "DevToUser": return "ben";
            case "VideoInfo": return "https://www.youtube.com/watch?v=dQw4w9WgXcQ";
            case "RobloxUser": return "builderman";
            case "MinecraftPlayer": return "Notch";
            case "ChessPlayer": return "hikaru";
            case "LichessUser": return "DrNykterstein";
            case "DuolingoUser": return "luis";
            case "WikiSummary": return "Oman";
            case "WikiSummaryAR": return "عمان";
            case "ORCIDSearch": return "einstein";
            case "GitHubUser": case "GitHubUserRepos": return "torvalds";
            case "GitHubRepoInfo": return "torvalds/linux";
            case "GitHubSearch": return "osint language:python";
            case "GitHubOrgInfo": return "google";
            case "GitLabUser": return "gitlab";
            case "CodebergUser": return "forgejo";
            case "EmailValidator": return "test@gmail.com";
            case "DomainBreaches": return "adobe.com";
            case "CVESearch": return "openssh";
            case "PyPIPackage": return "requests";
            case "NPMPackage": return "react";
            case "DockerHubImage": return "library/nginx";
            case "CratesPackage": return "serde";
            case "GeocodeAddress": return "Muscat";
            case "ReverseGeocode": return "23.588,58.3829";
            case "CityInfo": return "Muscat";
            case "CompanyLEI": return "Apple";
            case "WikidataSearch": return "Oman";
            case "VINDecoder": return "1HGCM82633A004352";
            case "ISBNLookup": return "9780140328721";
            case "BTCAddressLookup": return "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa";
            case "BTCTransaction": return "4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b";
            case "Translator": return "Good morning";
            case "URLShortener": return "https://example.com";
            case "PrayerTimes": return "Muscat,Oman";
            case "QiblaDirection": return "23.588,58.3829";
            case "QuranAyah": return "2:255";
            case "WeatherASCII": return "Muscat";
            case "WorldClock": return "Asia/Muscat";
            case "PublicHolidays": return "2026/US";
            case "ExchangeRates": return "USD";
            case "CryptoPrices": return "bitcoin";
        }
        return "";
    }

    static String md5(String s) {
        try {
            byte[] d = MessageDigest.getInstance("MD5").digest(s.getBytes("UTF-8"));
            StringBuilder b = new StringBuilder();
            for (byte x : d) b.append(String.format("%02x", x));
            return b.toString();
        } catch (Exception e) { return s; }
    }

    /** Python's str(): numbers without a useless .0 */
    public static String num(double v) {
        if (v == Math.rint(v) && Math.abs(v) < 1e15) return String.valueOf((long) v);
        return String.valueOf(v);
    }
}
