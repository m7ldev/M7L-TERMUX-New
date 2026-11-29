# WIFI AND NETWORK: diagnostics, DNS, HTTP/TLS, IP math, LAN utilities (defensive / own-network use)
N = "WIFI AND NETWORK"

DOH = r'''
DOH_SERVERS = {"Google": "https://dns.google/resolve", "Cloudflare": "https://cloudflare-dns.com/dns-query", "Quad9": "https://dns.quad9.net:5053/dns-query"}


def doh(name, rtype="A", server="Google"):
    u = DOH_SERVERS[server] + "?" + urllib.parse.urlencode({"name": name, "type": rtype})
    d = json.loads(fetch(u, headers={"Accept": "application/dns-json"}))
    return [a.get("data", "") for a in d.get("Answer", []) or []], d
'''


def hostify():
    return "re.sub(r'^https?://', '', q).split('/')[0].strip()"


api(N, "PublicIP", "My public IP", "https://ipwho.is/{q}", "Press Enter to check (or 'any' + Enter)", quote=False, transform="''",
    fields=[("IP", "ip"), ("Type", "type"), ("Country", "country"), ("Region", "region"), ("City", "city"), ("ISP", "connection.isp"), ("ASN", "connection.asn"), ("Org", "connection.org"), ("Timezone", "timezone.id")],
    sub="Shows the IP the internet sees (with Privacy ON it shows the Tor exit)")
api(N, "IPInfoLookup", "IP info (ipinfo.io)", "https://ipinfo.io/{q}/json", "IP address", fields=[("IP", "ip"), ("Hostname", "hostname"), ("City", "city"), ("Region", "region"), ("Country", "country"), ("Location", "loc"), ("Org / ASN", "org"), ("Postal", "postal"), ("Timezone", "timezone"), ("Anycast", "anycast")])
api(N, "IPWhoIs", "IP geolocation (ipwho.is)", "https://ipwho.is/{q}", "IP address", fields=[("IP", "ip"), ("Type", "type"), ("Continent", "continent"), ("Country", "country"), ("Region", "region"), ("City", "city"),
    ("Lat / Lon", "latitude"), ("Longitude", "longitude"), ("ISP", "connection.isp"), ("ASN", "connection.asn"), ("Domain", "connection.domain"), ("Timezone", "timezone.id"), ("Calling code", "calling_code")])
api(N, "ASNLookup", "ASN overview (RIPEstat)", "https://stat.ripe.net/data/as-overview/data.json?resource={q}", "AS number (e.g. AS13335)",
    fields=[("ASN", "data.resource"), ("Holder", "data.holder"), ("Announced", "data.announced"), ("Block", "data.block.desc")])
api(N, "ASPrefixes", "Prefixes announced by an ASN", "https://stat.ripe.net/data/announced-prefixes/data.json?resource={q}", "AS number",
    items="data.prefixes", item_fields=[("Prefix", "prefix"), ("Since", "timelines.0.starttime")], limit=60)
api(N, "IPRouting", "IP / prefix routing overview", "https://stat.ripe.net/data/prefix-overview/data.json?resource={q}", "IP or prefix",
    fields=[("Resource", "data.resource"), ("Announced", "data.announced"), ("Covering prefix", "data.block.resource"), ("Block", "data.block.desc"), ("ASN", "data.asns.0.asn"), ("Holder", "data.asns.0.holder")])
api(N, "AbuseContact", "Abuse contact for an IP / domain network", "https://stat.ripe.net/data/abuse-contact-finder/data.json?resource={q}", "IP / prefix / ASN",
    fields=[("Abuse contacts", "data.abuse_contacts"), ("Authoritative RIR", "data.authoritative_rir")], sub="Report spam / attacks from an IP to its owner")
api(N, "InternetDBScan", "Exposure check (Shodan InternetDB)", "https://internetdb.shodan.io/{q}", "IP address (your own server/router)",
    fields=[("IP", "ip"), ("Open ports", "ports"), ("Hostnames", "hostnames"), ("CPEs", "cpes"), ("Tags", "tags"), ("Known CVEs", "vulns")], sub="Passive data – nothing is sent to the target")
api(N, "RDAPDomain", "Domain registration (RDAP)", "https://rdap.org/domain/{q}", "Domain", transform=hostify(),
    fields=[("Domain", "ldhName"), ("Status", "status"), ("Registered", "events.0.eventDate"), ("Event 2", "events.1.eventDate"), ("Event 3", "events.2.eventDate"), ("Registrar", "entities.0.vcardArray.1.1.3"), ("Nameservers", "nameservers.0.ldhName"), ("NS 2", "nameservers.1.ldhName"), ("DNSSEC", "secureDNS.delegationSigned")])
api(N, "RDAPIP", "IP registration (RDAP)", "https://rdap.org/ip/{q}", "IP address",
    fields=[("Range start", "startAddress"), ("Range end", "endAddress"), ("Name", "name"), ("Type", "type"), ("Country", "country"), ("Handle", "handle"), ("Registered", "events.0.eventDate"), ("Org", "entities.0.vcardArray.1.1.3")])
api(N, "TorCheck", "Am I using Tor?", "https://check.torproject.org/api/ip{q}", "Press Enter", quote=False, transform="''", fields=[("Using Tor", "IsTor"), ("Exit IP", "IP")])
api(N, "CloudflareTrace", "Cloudflare trace (IP, location, TLS, HTTP)", "https://1.1.1.1/cdn-cgi/trace{q}", "Press Enter", text=True, quote=False, transform="''")
api(N, "HTTPFingerprint", "What my requests reveal", "https://httpbin.org/anything{q}", "Press Enter", quote=False, transform="''",
    fields=[("Origin IP", "origin"), ("User-Agent", "headers.User-Agent"), ("Accept", "headers.Accept"), ("Via / proxy", "headers.Via"), ("Forwarded", "headers.X-Forwarded-For")])
api(N, "HSTSPreload", "HSTS preload status", "https://hstspreload.org/api/v2/status?domain={q}", "Domain", transform=hostify(), fields=[("Domain", "name"), ("Status", "status"), ("Include subdomains", "include_subdomains"), ("Bulk", "bulk")])

tool(N, "DoHLookup", DOH + r'''
TYPES = ["A", "AAAA", "CNAME", "MX", "NS", "TXT", "SOA", "CAA", "SRV", "PTR", "DS", "DNSKEY", "HTTPS"]


def run(q):
    q = re.sub(r"^https?://", "", q).split("/")[0]
    t = ask("Record type (Enter = all common): " + " ".join(TYPES)).upper()
    for rt in ([t] if t else TYPES[:9]):
        name = q
        if rt == "PTR" and re.match(r"^\d+\.\d+\.\d+\.\d+$", q):
            name = ".".join(reversed(q.split("."))) + ".in-addr.arpa"
        ans, _ = doh(name, rt)
        if ans:
            print(f"\n  {R}{BOLD}{rt}{W}")
            for a in ans:
                print(f"    {G}{a}{W}")


def main():
    banner("DNS lookup over HTTPS", "Encrypted DNS (Google) – works on Android without resolv.conf")
    loop("Domain", run)


main()
''')
tool(N, "DNSPropagation", DOH + r'''
def run(q):
    q = re.sub(r"^https?://", "", q).split("/")[0]
    rt = (ask("Type [A]") or "A").upper()
    res = {}
    for s in DOH_SERVERS:
        try:
            res[s] = sorted(doh(q, rt, s)[0])
        except Exception as e:
            res[s] = ["error: " + str(e)]
    same = len({tuple(v) for v in res.values()}) == 1
    for s, v in res.items():
        print(f"  {Y}{s:<11}{W} {', '.join(v) or '(none)'}")
    print(f"\n  {G + '✔ All resolvers agree' if same else Y + '⚠ Resolvers differ (propagating / geo DNS)'}{W}")


def main():
    banner("DNS propagation check", "Compares Google, Cloudflare and Quad9")
    loop("Domain", run)


main()
''')
tool(N, "EmailDNSCheck", DOH + r'''
def run(q):
    d = q.split("@")[-1].strip()
    mx = doh(d, "MX")[0]
    kv("MX", ", ".join(mx) or "NONE – domain can't receive mail", G if mx else R)
    spf = [t for t in doh(d, "TXT")[0] if "v=spf1" in t]
    kv("SPF", spf[0] if spf else "missing", G if spf else R)
    if spf:
        s = spf[0]
        kv("SPF policy", "hard fail (-all) ✔" if "-all" in s else "soft fail (~all)" if "~all" in s else "neutral/pass (weak)", G if "-all" in s else Y)
    dm = [t for t in doh("_dmarc." + d, "TXT")[0] if "DMARC1" in t]
    kv("DMARC", dm[0] if dm else "missing", G if dm else R)
    if dm:
        p = re.search(r"p=(\w+)", dm[0])
        kv("DMARC policy", p.group(1) if p else "?", G if p and p.group(1) in ("reject", "quarantine") else Y)
    found = []
    for sel in ("default", "google", "selector1", "selector2", "k1", "mail", "dkim", "s1", "s2", "smtp", "mxvault", "zoho"):
        if [t for t in doh(f"{sel}._domainkey.{d}", "TXT")[0] if "p=" in t]:
            found.append(sel)
    kv("DKIM selectors", ", ".join(found) or "none of the common ones", G if found else Y)
    bimi = doh("default._bimi." + d, "TXT")[0]
    kv("BIMI", bimi[0] if bimi else "-")
    mta = doh("_mta-sts." + d, "TXT")[0]
    kv("MTA-STS", mta[0] if mta else "-")


def main():
    banner("Email security DNS check", "MX • SPF • DKIM • DMARC • BIMI • MTA-STS")
    loop("Domain or email", run)


main()
''')
tool(N, "DNSSECCheck", DOH + r'''
def run(q):
    q = re.sub(r"^https?://", "", q).split("/")[0]
    _, d = doh(q, "A")
    kv("Authenticated (AD)", "YES – DNSSEC validated" if d.get("AD") else "no", G if d.get("AD") else Y)
    ds = doh(q, "DS")[0]
    kv("DS records", len(ds)); kv("DNSKEY records", len(doh(q, "DNSKEY")[0]))
    kv("Status", {0: "NOERROR", 2: "SERVFAIL (broken DNSSEC?)", 3: "NXDOMAIN"}.get(d.get("Status"), d.get("Status")))


def main():
    banner("DNSSEC check")
    loop("Domain", run)


main()
''')
tool(N, "DNSBenchmark", r'''
RESOLVERS = {"Google": "8.8.8.8", "Google 2": "8.8.4.4", "Cloudflare": "1.1.1.1", "Cloudflare 2": "1.0.0.1", "Quad9": "9.9.9.9", "OpenDNS": "208.67.222.222",
             "AdGuard": "94.140.14.14", "CleanBrowsing": "185.228.168.9", "Comodo": "8.26.56.26", "Level3": "4.2.2.1", "Yandex": "77.88.8.8", "DNS.Watch": "84.200.69.80"}


def query(server, name):
    tid = random.randint(0, 65535)
    q = tid.to_bytes(2, "big") + b"\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00"
    for p in name.split("."):
        q += bytes([len(p)]) + p.encode()
    q += b"\x00\x00\x01\x00\x01"
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(2)
    t = time.time()
    s.sendto(q, (server, 53)); s.recvfrom(512)
    s.close()
    return (time.time() - t) * 1000


def run(name):
    name = name or "google.com"
    res = []
    for n, ip in RESOLVERS.items():
        times = []
        for _ in range(3):
            try:
                times.append(query(ip, name))
            except Exception:
                pass
        res.append((min(times) if times else 9e9, n, ip, len(times)))
    for ms, n, ip, okc in sorted(res):
        col = G if ms < 50 else Y if ms < 150 else R
        print(f"  {Y}{n:<14}{W} {ip:<16} {col}{('%.1f ms' % ms) if okc else 'timeout'}{W}")
    info("UDP DNS on port 53 – if all time out, your network blocks external DNS")


def main():
    banner("DNS speed benchmark", "Find the fastest DNS resolver for your connection")
    loop("Domain to test (Enter = google.com)", run, True)


main()
''')
pyfn(N, "ReverseDNSLookup", "Reverse DNS (PTR)", "IP address", r'''
def run(s):
    try:
        h = socket.gethostbyaddr(s)
        kv("Hostname", h[0]); kv("Aliases", ", ".join(h[1]) or "-")
    except Exception as e:
        rev = ".".join(reversed(s.split("."))) + ".in-addr.arpa"
        d = json.loads(fetch("https://dns.google/resolve?type=PTR&name=" + rev))
        kv("PTR", ", ".join(a["data"] for a in d.get("Answer", [])) or f"none ({e})")
''')

# ---------------- HTTP / TLS
HTTP = r'''
import http.client


def norm_url(u):
    return u if re.match(r"^https?://", u) else "https://" + u


def request(u, method="GET", headers=None, body=None, timeout=20):
    p = urllib.parse.urlsplit(norm_url(u))
    C = http.client.HTTPSConnection if p.scheme == "https" else http.client.HTTPConnection
    c = C(p.hostname, p.port, timeout=timeout)
    h = {"User-Agent": UA}
    h.update(headers or {})
    c.request(method, (p.path or "/") + ("?" + p.query if p.query else ""), body=body, headers=h)
    r = c.getresponse()
    data = r.read() if method != "HEAD" else b""
    c.close()
    return r, data
'''
tool(N, "HTTPHeaders", HTTP + r'''
def run(u):
    r, d = request(u)
    print(f"  {G}{BOLD}HTTP {r.status} {r.reason}{W}\n")
    for k, v in r.getheaders():
        print(f"  {Y}{k}{W}: {v}")


def main():
    banner("HTTP response headers")
    loop("URL", run)


main()
''')
tool(N, "RedirectTracer", HTTP + r'''
def run(u):
    u = norm_url(u)
    for hop in range(15):
        t = time.time()
        r, _ = request(u, "GET")
        ms = (time.time() - t) * 1000
        col = G if r.status < 300 else Y if r.status < 400 else R
        print(f"  {R}{hop + 1:>2}.{W} {col}{r.status}{W} {ms:6.0f} ms  {u}")
        loc = r.getheader("Location")
        if r.status in (301, 302, 303, 307, 308) and loc:
            u = urllib.parse.urljoin(u, loc)
        else:
            break


def main():
    banner("Redirect chain tracer", "Follow short links / redirects step by step")
    loop("URL", run)


main()
''')
tool(N, "HTTPTiming", HTTP + r'''
def run(u):
    p = urllib.parse.urlsplit(norm_url(u)); port = p.port or (443 if p.scheme == "https" else 80)
    t0 = time.time(); ip = socket.gethostbyname(p.hostname); t1 = time.time()
    s = socket.create_connection((ip, port), 15); t2 = time.time()
    if p.scheme == "https":
        s = ssl.create_default_context().wrap_socket(s, server_hostname=p.hostname)
    t3 = time.time()
    s.sendall(f"GET {p.path or '/'} HTTP/1.1\r\nHost: {p.hostname}\r\nUser-Agent: {UA}\r\nConnection: close\r\n\r\n".encode())
    first = s.recv(1); t4 = time.time()
    n = 1
    while True:
        b = s.recv(65536)
        if not b:
            break
        n += len(b)
    t5 = time.time(); s.close()
    for lab, a, b in (("DNS lookup", t0, t1), ("TCP connect", t1, t2), ("TLS handshake", t2, t3), ("Time to first byte", t3, t4), ("Download", t4, t5), ("TOTAL", t0, t5)):
        ms = (b - a) * 1000
        print(f"  {Y}{lab:<20}{W} {G}{ms:8.1f} ms{W} {'▇' * min(50, int(ms / 20))}")
    kv("IP", ip); kv("Bytes", f"{n:,}")


def main():
    banner("HTTP timing breakdown", "DNS • TCP • TLS • TTFB • download")
    loop("URL", run)


main()
''')
pyfn(N, "TLSVersions", "Supported TLS versions", "Host (domain[:port])", r'''
def run(s):
    host, _, port = re.sub(r"^https?://", "", s).split("/")[0].partition(":")
    port = int(port or 443)
    for name, v in (("TLS 1.0", ssl.TLSVersion.TLSv1), ("TLS 1.1", ssl.TLSVersion.TLSv1_1), ("TLS 1.2", ssl.TLSVersion.TLSv1_2), ("TLS 1.3", ssl.TLSVersion.TLSv1_3)):
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
        try:
            ctx.set_ciphers("ALL:@SECLEVEL=0")
        except Exception:
            pass
        ctx.minimum_version = v; ctx.maximum_version = v
        try:
            with socket.create_connection((host, port), 8) as so, ctx.wrap_socket(so, server_hostname=host) as t:
                good = v >= ssl.TLSVersion.TLSv1_2
                print(f"  {Y}{name}{W}  {G if good else R}supported{W}  {t.cipher()[0]}" + ("" if good else f"  {R}(outdated!){W}"))
        except Exception:
            print(f"  {Y}{name}{W}  {C}not supported{W}")
    ctx = ssl.create_default_context(); ctx.set_alpn_protocols(["h2", "http/1.1"])
    with socket.create_connection((host, port), 8) as so, ctx.wrap_socket(so, server_hostname=host) as t:
        kv("HTTP/2 (ALPN)", "yes" if t.selected_alpn_protocol() == "h2" else "no")
''')
pyfn(N, "CertExpiryBatch", "Certificate expiry checker (many domains)", "Domains separated by space/comma", r'''
def days(host):
    ctx = ssl.create_default_context()
    with socket.create_connection((host, 443), 10) as s, ctx.wrap_socket(s, server_hostname=host) as t:
        c = t.getpeercert()
    exp = ssl.cert_time_to_seconds(c["notAfter"])
    issuer = dict(x[0] for x in c["issuer"]).get("organizationName", "?")
    return (exp - time.time()) / 86400, c["notAfter"], issuer


def run(s):
    for h in re.split(r"[\s,]+", s.strip()):
        h = re.sub(r"^https?://", "", h).split("/")[0]
        try:
            d, when, iss = days(h)
            col = G if d > 30 else Y if d > 7 else R
            print(f"  {Y}{h:<32}{W} {col}{d:6.0f} days{W}  {when}  {C}{iss}{W}")
        except Exception as e:
            print(f"  {Y}{h:<32}{W} {R}error: {short(e, 60)}{W}")
''')
tool(N, "HTTPMethodsCheck", HTTP + r'''
def run(u):
    for m in ("GET", "HEAD", "OPTIONS", "POST", "PUT", "DELETE", "PATCH", "TRACE"):
        try:
            r, _ = request(u, m, body=b"" if m in ("POST", "PUT", "PATCH") else None)
            col = G if r.status < 300 else Y if r.status < 500 else R
            extra = r.getheader("Allow") or ""
            print(f"  {Y}{m:<8}{W} {col}{r.status} {r.reason}{W} {extra}")
        except Exception as e:
            print(f"  {Y}{m:<8}{W} {R}{short(e, 60)}{W}")
    info("TRACE / PUT / DELETE answering 2xx on a public site may be a misconfiguration")


def main():
    banner("HTTP methods check", "Audit your own web server")
    loop("URL", run)


main()
''')
tool(N, "RobotsTxt", HTTP + r'''
def run(u):
    p = urllib.parse.urlsplit(norm_url(u))
    t = fetch(f"{p.scheme}://{p.netloc}/robots.txt")
    dis = [l for l in t.splitlines() if l.lower().startswith("disallow")]
    maps = [l for l in t.splitlines() if l.lower().startswith("sitemap")]
    print(t[:4000])
    kv("Disallow rules", len(dis)); kv("Sitemaps", ", ".join(m.split(":", 1)[1].strip() for m in maps) or "-")


def main():
    banner("robots.txt reader")
    loop("Website", run)


main()
''')
tool(N, "SitemapReader", HTTP + r'''
def urls(u, depth=0):
    x = fetch(u)
    locs = re.findall(r"<loc>\s*(.*?)\s*</loc>", x)
    if "<sitemapindex" in x and depth < 2:
        out = []
        for l in locs[:20]:
            try:
                out += urls(l, depth + 1)
            except Exception:
                pass
        return out
    return locs


def run(u):
    u = norm_url(u)
    if not u.endswith(".xml"):
        u = u.rstrip("/") + "/sitemap.xml"
    L = urls(u)
    ok(f"{len(L)} URLs")
    for l in L[:80]:
        print("  " + l)
    if L and ask("Save all to file? (y/N)").lower() == "y":
        save("sitemap_" + urllib.parse.urlsplit(u).netloc + ".txt", "\n".join(L))


def main():
    banner("Sitemap reader", "List every page a site publishes")
    loop("Website or sitemap URL", run)


main()
''')
tool(N, "SecurityTxt", HTTP + r'''
def run(u):
    p = urllib.parse.urlsplit(norm_url(u))
    for path in ("/.well-known/security.txt", "/security.txt"):
        try:
            print(fetch(f"https://{p.netloc}{path}")[:3000]); return
        except Exception:
            pass
    err("No security.txt found")


def main():
    banner("security.txt finder", "How to report a vulnerability to a website")
    loop("Website", run)


main()
''')
tool(N, "CookieInspector", HTTP + r'''
def run(u):
    r, _ = request(u)
    cs = [v for k, v in r.getheaders() if k.lower() == "set-cookie"]
    if not cs:
        info("No cookies set on first response"); return
    for c in cs:
        name = c.split("=", 1)[0]
        low = c.lower()
        flags = [(f, f.lower() in low) for f in ("Secure", "HttpOnly", "SameSite")]
        print(f"\n  {BOLD}{name}{W}")
        for f, has in flags:
            print(f"     {G + '✔' if has else R + '✖'} {f}{W}")
        m = re.search(r"expires=([^;]+)", c, re.I) or re.search(r"max-age=(\d+)", c, re.I)
        print(f"     {Y}Expiry{W}: {m.group(1) if m else 'session'}")


def main():
    banner("Cookie security inspector")
    loop("URL", run)


main()
''')
tool(N, "CORSCheck", HTTP + r'''
def run(u):
    origin = ask("Test Origin [https://evil.example]") or "https://evil.example"
    r, _ = request(u, "GET", headers={"Origin": origin})
    acao = r.getheader("Access-Control-Allow-Origin"); acc = r.getheader("Access-Control-Allow-Credentials")
    kv("Allow-Origin", acao or "-"); kv("Allow-Credentials", acc or "-")
    if acao == "*" and (acc or "").lower() == "true":
        err("Wildcard + credentials (browsers block it, but config is wrong)")
    elif acao == origin:
        err("Reflects any Origin – review your CORS config") if (acc or "").lower() == "true" else info("Origin reflected (no credentials)")
    else:
        ok("No permissive CORS for this origin")


def main():
    banner("CORS configuration check", "For your own APIs")
    loop("URL", run)


main()
''')
tool(N, "SEOAudit", HTTP + r'''
def run(u):
    r, d = request(u)
    h = d.decode("utf-8", "replace")
    g = lambda p: (re.search(p, h, re.I | re.S) or [None, None])[1]
    title = g(r"<title[^>]*>(.*?)</title>"); desc = g(r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']')
    kv("Status", r.status); kv("Title", f"{short(title or 'MISSING', 70)} ({len(title or '')} chars)", G if title and 10 < len(title) < 65 else Y)
    kv("Meta description", f"{len(desc or '')} chars", G if desc and 50 < len(desc) < 165 else Y)
    kv("H1 count", len(re.findall(r"<h1", h, re.I))); kv("H2 count", len(re.findall(r"<h2", h, re.I)))
    imgs = re.findall(r"<img[^>]*>", h, re.I)
    kv("Images without alt", f"{sum(1 for i in imgs if 'alt=' not in i.lower())} / {len(imgs)}")
    kv("Canonical", g(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\'](.*?)["\']') or "-")
    kv("Viewport (mobile)", "yes" if "name=\"viewport\"" in h.lower() or "name='viewport'" in h.lower() else "NO", G)
    kv("Open Graph tags", len(re.findall(r'property=["\']og:', h)))
    kv("Lang attribute", g(r"<html[^>]+lang=[\"']([^\"']+)") or "-")
    kv("Links", len(re.findall(r"<a\s", h, re.I))); kv("Page size", f"{len(d) / 1024:.1f} KB")
    words = re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", h, flags=re.S)
    kv("Word count", len(words.split()))


def main():
    banner("SEO quick audit")
    loop("URL", run)


main()
''')
tool(N, "BrokenLinkChecker", HTTP + r'''
def run(u):
    u = norm_url(u)
    h = fetch(u)
    links = sorted({urllib.parse.urljoin(u, l) for l in re.findall(r'href=["\'](.*?)["\']', h) if not l.startswith(("#", "mailto:", "javascript:", "tel:"))})
    ok(f"{len(links)} links – checking (max 120)")
    bad = 0
    for l in links[:120]:
        try:
            r, _ = request(l, "HEAD", timeout=10)
            st = r.status
        except Exception:
            st = 0
        if st == 0 or st >= 400:
            bad += 1
            print(f"  {R}{st or 'ERR'}{W} {l}")
    ok(f"Done. Broken: {bad}")


def main():
    banner("Broken link checker")
    loop("Page URL", run)


main()
''')
tool(N, "PageWeight", HTTP + r'''
def run(u):
    u = norm_url(u)
    h = fetch(u)
    res = set(re.findall(r'(?:src|href)=["\']([^"\']+\.(?:js|css|png|jpe?g|gif|webp|svg|woff2?)(?:\?[^"\']*)?)["\']', h, re.I))
    total = len(h.encode())
    rows = []
    for r_ in list(res)[:60]:
        full = urllib.parse.urljoin(u, r_)
        try:
            n = len(fetch(full, raw=True, timeout=15)); total += n; rows.append((n, full))
        except Exception:
            pass
    for n, f in sorted(rows, reverse=True)[:20]:
        print(f"  {G}{n / 1024:8.1f} KB{W}  {short(f, 80)}")
    kv("HTML", f"{len(h.encode()) / 1024:.1f} KB"); kv("Total (approx)", f"{total / 1024 / 1024:.2f} MB"); kv("Resources", len(res))


def main():
    banner("Page weight analyzer", "Find what makes a page heavy")
    loop("URL", run)


main()
''')
tool(N, "CDNDetect", HTTP + r'''
SIG = {"cloudflare": "Cloudflare", "cf-ray": "Cloudflare", "x-amz-cf": "Amazon CloudFront", "akamai": "Akamai", "x-fastly": "Fastly", "fastly": "Fastly",
       "x-azure-ref": "Azure Front Door", "x-cdn": "Generic CDN", "bunny": "BunnyCDN", "x-sucuri": "Sucuri", "x-vercel": "Vercel", "netlify": "Netlify", "gws": "Google", "x-served-by": "Varnish/Fastly"}


def run(u):
    r, _ = request(u, "HEAD")
    blob = " ".join(f"{k}: {v}" for k, v in r.getheaders()).lower()
    hits = sorted({v for k, v in SIG.items() if k in blob})
    kv("Server", r.getheader("Server") or "-"); kv("CDN / host", ", ".join(hits) or "none detected", G if hits else Y)
    kv("Cache", r.getheader("Cache-Control") or "-"); kv("Age", r.getheader("Age") or "-")


def main():
    banner("CDN / hosting detector")
    loop("URL", run)


main()
''')
tool(N, "UptimeMonitor", HTTP + r'''
def run(s):
    urls = [norm_url(x) for x in re.split(r"[\s,]+", s.strip())]
    every = int(num("Check every N seconds", 30))
    info("Ctrl+C to stop")
    try:
        while True:
            line = time.strftime("%H:%M:%S ")
            for u in urls:
                t = time.time()
                try:
                    r, _ = request(u, "HEAD", timeout=10); st = r.status
                except Exception:
                    st = 0
                ms = (time.time() - t) * 1000
                line += f" {G if 0 < st < 400 else R}{'UP' if 0 < st < 400 else 'DOWN'}{W} {urllib.parse.urlsplit(u).netloc} {ms:.0f}ms |"
                if not (0 < st < 400):
                    print("\a", end="")
            print(line)
            time.sleep(every)
    except KeyboardInterrupt:
        print()


def main():
    banner("Uptime monitor", "Watch websites and beep when one goes down")
    loop("URLs (space separated)", run)


main()
''')
pyfn(N, "TCPPing", "TCP ping (works where ICMP ping is blocked)", "host[:port]", r'''
def run(s):
    host, _, port = s.partition(":")
    port = int(port or 443)
    ts = []
    for i in range(int(num("Count", 8))):
        t = time.time()
        try:
            socket.create_connection((host, port), 5).close()
            ms = (time.time() - t) * 1000; ts.append(ms)
            print(f"  {G}connected{W} {host}:{port}  {ms:.1f} ms")
        except Exception as e:
            print(f"  {R}failed{W} {e}")
        time.sleep(0.5)
    if ts:
        kv("min / avg / max", f"{min(ts):.1f} / {sum(ts) / len(ts):.1f} / {max(ts):.1f} ms")
        kv("jitter", f"{(sum(abs(a - b) for a, b in zip(ts, ts[1:])) / max(1, len(ts) - 1)):.1f} ms")
''')
pyfn(N, "MultiHostPing", "Latency to popular services", "Press Enter (or your own hosts space-separated)", r'''
DEF = ["google.com", "cloudflare.com", "youtube.com", "whatsapp.net", "instagram.com", "x.com", "github.com", "amazon.com", "microsoft.com", "telegram.org", "tiktok.com", "netflix.com"]


def run(s):
    for h in (s.split() or DEF):
        t = time.time()
        try:
            socket.create_connection((h, 443), 5).close(); ms = (time.time() - t) * 1000
            col = G if ms < 80 else Y if ms < 200 else R
            print(f"  {Y}{h:<22}{W} {col}{ms:7.1f} ms{W} {'▇' * min(40, int(ms / 10))}")
        except Exception:
            print(f"  {Y}{h:<22}{W} {R}unreachable{W}")
''', allow_empty=True)
pyfn(N, "ServiceCheck", "Service check of your own server", "Host / IP you own", r'''
PORTS = {21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS", 80: "HTTP", 110: "POP3", 143: "IMAP", 443: "HTTPS", 445: "SMB", 465: "SMTPS", 587: "Submission",
         993: "IMAPS", 995: "POP3S", 1433: "MSSQL", 1883: "MQTT", 3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL", 5900: "VNC", 6379: "Redis", 8080: "HTTP-alt",
         8443: "HTTPS-alt", 9200: "Elasticsearch", 27017: "MongoDB"}
RISKY = {23, 445, 3389, 5900, 6379, 9200, 27017, 1433, 3306, 5432}


def run(h):
    from concurrent.futures import ThreadPoolExecutor
    def probe(p):
        try:
            socket.create_connection((h, p), 2).close(); return p
        except Exception:
            return None
    with ThreadPoolExecutor(32) as ex:
        openp = [p for p in ex.map(probe, PORTS) if p]
    for p in openp:
        print(f"  {G}OPEN{W} {p:<6} {PORTS[p]:<14} {R + '⚠ should not be public' + W if p in RISKY else ''}")
    ok(f"{len(openp)} open of {len(PORTS)} checked")
''')
pyfn(N, "BannerGrab", "Service banner / version (own hosts)", "host:port", r'''
def run(s):
    h, _, p = s.partition(":"); p = int(p or 22)
    so = socket.create_connection((h, p), 6); so.settimeout(4)
    try:
        data = so.recv(1024)
    except socket.timeout:
        so.sendall(b"HEAD / HTTP/1.0\r\nHost: " + h.encode() + b"\r\n\r\n")
        data = so.recv(2048)
    so.close()
    print(f"  {G}{data.decode('utf-8', 'replace')[:1500]}{W}")
''')
pyfn(N, "NTPTime", "NTP time check (clock accuracy)", "NTP server (Enter = pool.ntp.org)", r'''
def run(s):
    s = s or "pool.ntp.org"
    so = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); so.settimeout(5)
    t0 = time.time(); so.sendto(b"\x1b" + 47 * b"\0", (s, 123)); d, _ = so.recvfrom(48); t1 = time.time()
    secs = int.from_bytes(d[40:44], "big") + int.from_bytes(d[44:48], "big") / 2 ** 32 - 2208988800
    off = secs - (t0 + t1) / 2
    kv("Server time (UTC)", time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(secs)))
    kv("Phone clock offset", f"{off * 1000:+.1f} ms", G if abs(off) < 1 else R); kv("Round trip", f"{(t1 - t0) * 1000:.1f} ms"); kv("Stratum", d[1])
''', allow_empty=True)

# ---------------- IP math
pyfn(N, "SubnetCalculator", "Subnet calculator (IPv4/IPv6)", "CIDR (e.g. 192.168.1.10/24)", r'''
import ipaddress


def run(s):
    n = ipaddress.ip_interface(s.strip()); net = n.network
    kv("Network", net.network_address); kv("Netmask", net.netmask); kv("Wildcard", net.hostmask); kv("Prefix", f"/{net.prefixlen}")
    if net.version == 4:
        kv("Broadcast", net.broadcast_address)
        hosts = net.num_addresses - 2 if net.prefixlen < 31 else net.num_addresses
        kv("First host", net.network_address + (1 if net.prefixlen < 31 else 0)); kv("Last host", net.broadcast_address - (1 if net.prefixlen < 31 else 0))
        kv("Usable hosts", f"{hosts:,}"); kv("Class", "A" if net.network_address.packed[0] < 128 else "B" if net.network_address.packed[0] < 192 else "C" if net.network_address.packed[0] < 224 else "D/E")
        kv("Binary mask", ".".join(f"{b:08b}" for b in net.netmask.packed))
    else:
        kv("Addresses", f"{net.num_addresses:,}")
    kv("Private", net.is_private)
    sp = ask("Split into subnets of prefix /N (Enter = skip)")
    if sp:
        for i, sub in enumerate(net.subnets(new_prefix=int(sp.strip("/")))):
            if i >= 64:
                info("... (first 64)"); break
            print(f"   {sub}")
''')
pyfn(N, "CIDRExpander", "CIDR / range expander", "CIDR or range (10.0.0.0/29 or 10.0.0.1-10.0.0.20)", r'''
import ipaddress


def run(s):
    if "-" in s:
        a, b = [ipaddress.ip_address(x.strip()) for x in s.split("-")]
        nets = list(ipaddress.summarize_address_range(a, b))
        kv("As CIDR blocks", ", ".join(map(str, nets)))
        ips = [str(ipaddress.ip_address(i)) for i in range(int(a), min(int(b), int(a) + 4095) + 1)]
    else:
        ips = [str(i) for i in list(ipaddress.ip_network(s.strip(), strict=False))[:4096]]
    ok(f"{len(ips)} addresses"); print("  " + "  ".join(ips[:256]))
    if ask("Save list? (y/N)").lower() == "y":
        save("ips.txt", "\n".join(ips))
''')
pyfn(N, "IPConverter", "IP address converter", "IPv4 / integer / hex", r'''
import ipaddress


def run(s):
    s = s.strip()
    ip = ipaddress.ip_address(int(s, 16) if s.lower().startswith("0x") else int(s) if s.isdigit() else s)
    kv("Dotted / standard", ip); kv("Integer", int(ip)); kv("Hex", hex(int(ip)))
    kv("Binary", ".".join(f"{b:08b}" for b in ip.packed) if ip.version == 4 else bin(int(ip)))
    if ip.version == 4:
        kv("IPv6 mapped", "::ffff:" + str(ip)); kv("Reverse DNS name", ip.reverse_pointer)
''')
pyfn(N, "IPv6Tools", "IPv6 expand / compress / info", "IPv6 address", r'''
import ipaddress


def run(s):
    ip = ipaddress.IPv6Address(s.strip())
    kv("Compressed", ip.compressed); kv("Expanded", ip.exploded); kv("Reverse", ip.reverse_pointer)
    for t in ("is_global", "is_private", "is_link_local", "is_multicast", "is_loopback", "is_site_local"):
        if getattr(ip, t):
            kv("Type", t[3:])
    if ip.ipv4_mapped:
        kv("IPv4 mapped", ip.ipv4_mapped)
    if ip.teredo:
        kv("Teredo", ip.teredo)
''')
pyfn(N, "IPClassifier", "What kind of IP is this?", "IP address", r'''
import ipaddress


def run(s):
    ip = ipaddress.ip_address(s.strip())
    kv("Version", f"IPv{ip.version}")
    for t in ("is_private", "is_global", "is_loopback", "is_link_local", "is_multicast", "is_reserved", "is_unspecified"):
        kv(t[3:].replace("_", " "), getattr(ip, t), G if getattr(ip, t) else C)
    special = {"100.64.0.0/10": "Carrier-grade NAT (mobile operator)", "192.168.0.0/16": "Home LAN", "10.0.0.0/8": "Private LAN", "172.16.0.0/12": "Private LAN", "169.254.0.0/16": "No DHCP (APIPA)"}
    for n, d in special.items():
        if ip.version == 4 and ip in ipaddress.ip_network(n):
            kv("Meaning", d)
''')

# ---------------- radio / wifi math
calc(N, "dBmConverter", "dBm ↔ milliwatts", [("dbm", "Power (dBm)", 20)], [("Power", "10**(dbm/10)", "mW"), ("Power", "10**(dbm/10)/1000", "W"), ("dBW", "dbm - 30", "dBW")],
     sub="Wi-Fi signal: -30 excellent • -67 good • -70 fair • -80 weak • -90 unusable")
calc(N, "FreeSpacePathLoss", "Free-space path loss", [("d", "Distance (km)"), ("f", "Frequency (MHz)", 2437)],
     [("FSPL", "20*log10(d) + 20*log10(f) + 32.44", "dB")])
calc(N, "LinkBudget", "Wireless link budget", [("tx", "Transmit power (dBm)", 20), ("gt", "TX antenna gain (dBi)", 2), ("gr", "RX antenna gain (dBi)", 2), ("d", "Distance (km)", 0.1), ("f", "Frequency (MHz)", 2437), ("loss", "Other losses (dB, walls…)", 10)],
     [("Received signal", "tx + gt + gr - (20*log10(d) + 20*log10(f) + 32.44) - loss", "dBm")])
calc(N, "FresnelZone", "Fresnel zone clearance", [("d", "Link distance (km)"), ("f", "Frequency (GHz)", 5.8)],
     [("1st Fresnel radius (mid)", "8.657*sqrt(d/f)", "m"), ("60% clearance", "0.6*8.657*sqrt(d/f)", "m"), ("Earth bulge", "d**2/(8*8.5)*1000/1000", "m")])
calc(N, "AntennaLength", "Antenna length", [("f", "Frequency (MHz)")], [("Wavelength", "299.792458/f", "m"), ("Half-wave dipole", "142.65/f", "m"), ("Quarter-wave", "71.3/f", "m")])
calc(N, "BandwidthCalc", "Download / transfer time", [("size", "File size (MB)"), ("speed", "Speed (Mbit/s)")],
     [("Time", "size*8/speed", "s"), ("Time", "size*8/speed/60", "min"), ("Data per hour at this speed", "speed/8*3600/1000", "GB")])
calc(N, "DataUsage", "Mobile data usage estimate", [("h", "Hours of video per day", 1), ("q", "Video quality MB/hour (SD 700, HD 2500, 4K 7000)", 2500), ("m", "Hours of music per day", 1), ("web", "Hours browsing/social per day", 2)],
     [("Per day", "(h*q + m*150 + web*300)/1000", "GB"), ("Per month", "(h*q + m*150 + web*300)*30/1000", "GB")])
pyfn(N, "WifiChannelInfo", "Wi-Fi channel / frequency reference", "Channel number or frequency MHz", r'''
def run(s):
    v = int(s)
    if v > 1000:
        f = v
        ch = (f - 2407) // 5 if f < 2500 else (f - 5000) // 5 if f < 5900 else (f - 5950) // 5
    else:
        ch = v
        f = 2484 if ch == 14 else 2407 + 5 * ch if ch <= 13 else 5000 + 5 * ch
    band = "2.4 GHz" if f < 2500 else "5 GHz" if f < 5900 else "6 GHz"
    kv("Channel", ch); kv("Center frequency", f"{f} MHz"); kv("Band", band)
    if band == "2.4 GHz":
        kv("Non-overlapping", "1, 6, 11 – pick one of these"); kv("Overlaps with", ", ".join(str(c) for c in range(max(1, ch - 4), min(13, ch + 4) + 1) if c != ch))
    else:
        kv("DFS (radar) channel", "yes" if 52 <= ch <= 144 else "no")
''')
tool(N, "WifiInfo", r'''
def main():
    banner("Wi-Fi connection info", "Needs the Termux:API app + 'pkg install termux-api'")
    out = subprocess.run(["termux-wifi-connectioninfo"], capture_output=True, text=True, timeout=20).stdout
    d = json.loads(out or "{}")
    for k, v in d.items():
        kv(k, v)
    rssi = d.get("rssi")
    if isinstance(rssi, int):
        kv("Signal quality", "excellent" if rssi > -55 else "good" if rssi > -67 else "fair" if rssi > -75 else "weak", G if rssi > -67 else Y)
    ask("Enter to exit")


main()
''')
tool(N, "WifiScan", r'''
def main():
    banner("Nearby Wi-Fi networks", "Needs Termux:API app + location permission. Shows channels to pick the least crowded one")
    out = subprocess.run(["termux-wifi-scaninfo"], capture_output=True, text=True, timeout=30).stdout
    nets = json.loads(out or "[]")
    if isinstance(nets, dict):
        err(str(nets)); return
    chans = {}
    for n in sorted(nets, key=lambda x: -x.get("rssi", -100)):
        f = n.get("frequency_mhz", 0)
        ch = (f - 2407) // 5 if f < 2500 else (f - 5000) // 5
        chans[ch] = chans.get(ch, 0) + 1
        rssi = n.get("rssi", -100)
        print(f"  {G if rssi > -67 else Y if rssi > -80 else R}{rssi:>4} dBm{W}  ch {ch:<4} {short(n.get('ssid') or '(hidden)', 28):<28} {n.get('bssid', '')}")
    print()
    for ch in sorted(chans):
        print(f"  {Y}ch {ch:<4}{W} {'█' * chans[ch]} {chans[ch]}")
    ask("Enter to exit")


main()
''')
tool(N, "NetConnections", r'''
STATES = {"01": "ESTABLISHED", "02": "SYN_SENT", "03": "SYN_RECV", "04": "FIN_WAIT1", "05": "FIN_WAIT2", "06": "TIME_WAIT", "07": "CLOSE", "08": "CLOSE_WAIT", "0A": "LISTEN", "0B": "CLOSING"}


def addr(h):
    ip, port = h.split(":")
    if len(ip) == 8:
        ip = ".".join(str(int(ip[i:i + 2], 16)) for i in (6, 4, 2, 0))
    else:
        ip = "v6:" + ip[-8:]
    return f"{ip}:{int(port, 16)}"


def main():
    banner("Network connections (this app)", "Android only shows Termux's own sockets")
    rows = 0
    for f in ("/proc/net/tcp", "/proc/net/tcp6", "/proc/net/udp", "/proc/net/udp6"):
        try:
            for line in open(f).read().splitlines()[1:]:
                p = line.split()
                st = STATES.get(p[3], p[3]) if "tcp" in f else "UDP"
                print(f"  {Y}{f.split('/')[-1]:<5}{W} {addr(p[1]):<24} → {addr(p[2]):<24} {G if st == 'LISTEN' else C}{st}{W}")
                rows += 1
        except Exception as e:
            info(f"{f}: {e}")
    ok(f"{rows} sockets")
    ask("Enter to exit")


main()
''')
pyfn(N, "WakeOnLAN", "Wake-on-LAN sender", "MAC address of the PC (e.g. AA:BB:CC:DD:EE:FF)", r'''
def run(s):
    mac = bytes.fromhex(re.sub(r"[^0-9a-fA-F]", "", s))
    if len(mac) != 6:
        err("MAC must be 6 bytes"); return
    pkt = b"\xff" * 6 + mac * 16
    so = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); so.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    for port in (9, 7):
        so.sendto(pkt, ("255.255.255.255", port))
    ok("Magic packet sent (ports 9 and 7)")
''')
tool(N, "FileShareServer", r'''
import http.server, socketserver, functools


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1)); return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()


def main():
    banner("Wi-Fi file sharing server", "Share a folder with any device on the same Wi-Fi (browser)")
    folder = ask("Folder to share [Download]") or "/sdcard/Download"
    port = int(ask("Port [8000]") or 8000)
    H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=os.path.expanduser(folder))
    with socketserver.ThreadingTCPServer(("0.0.0.0", port), H) as srv:
        ok(f"Open on another device:  http://{lan_ip()}:{port}")
        info("Read-only. Ctrl+C to stop sharing")
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            print()


main()
''')
tool(N, "LANChat", r'''
import threading
PORT = 50999


def listen(me):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(("", PORT))
    while True:
        d, a = s.recvfrom(4096)
        name, _, msg = d.decode("utf-8", "replace").partition("\x00")
        if name != me:
            print(f"\r{C}[{time.strftime('%H:%M')}] {name}@{a[0]}{W}: {msg}\n{M}➜ {W}", end="")


def main():
    banner("LAN chat", "Chat with anyone on the same Wi-Fi running this tool – no internet")
    me = ask("Your nickname") or "M7L"
    threading.Thread(target=listen, args=(me,), daemon=True).start()
    out = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); out.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    out.sendto(f"{me}\x00joined the chat".encode(), ("255.255.255.255", PORT))
    while True:
        m = ask("")
        if m in ("/q", "/quit"):
            break
        if m:
            out.sendto(f"{me}\x00{m}".encode(), ("255.255.255.255", PORT))


main()
''')
pyfn(N, "PortReference", "Common port reference", "Port number or service name", r'''
P = {20: "FTP data", 21: "FTP", 22: "SSH/SFTP", 23: "Telnet", 25: "SMTP", 53: "DNS", 67: "DHCP server", 68: "DHCP client", 69: "TFTP", 80: "HTTP", 110: "POP3", 119: "NNTP",
     123: "NTP", 137: "NetBIOS", 143: "IMAP", 161: "SNMP", 179: "BGP", 389: "LDAP", 443: "HTTPS", 445: "SMB", 465: "SMTPS", 500: "IPsec IKE", 514: "Syslog", 587: "SMTP submission",
     631: "IPP printing", 853: "DNS over TLS", 993: "IMAPS", 995: "POP3S", 1080: "SOCKS proxy", 1194: "OpenVPN", 1433: "MS SQL", 1521: "Oracle DB", 1723: "PPTP", 1883: "MQTT",
     2049: "NFS", 3000: "Dev servers", 3306: "MySQL", 3389: "RDP", 5060: "SIP", 5222: "XMPP", 5353: "mDNS", 5432: "PostgreSQL", 5900: "VNC", 6379: "Redis", 6881: "BitTorrent",
     8000: "HTTP alt", 8080: "HTTP proxy/alt", 8118: "Privoxy (M7L proxy)", 8443: "HTTPS alt", 9050: "Tor SOCKS", 9051: "Tor control", 9100: "Printer", 9200: "Elasticsearch",
     11211: "Memcached", 25565: "Minecraft", 27017: "MongoDB", 51820: "WireGuard"}


def run(s):
    for p, n in P.items():
        if s.strip() == str(p) or s.lower() in n.lower():
            print(f"  {G}{p:<6}{W} {n}")
''')
pyfn(N, "HTTPStatusCodes", "HTTP status code reference", "Code or word", r'''
import http


def run(s):
    for c in http.HTTPStatus:
        if s == str(c.value) or s.lower() in c.phrase.lower():
            col = G if c.value < 300 else Y if c.value < 400 else R
            print(f"  {col}{c.value}{W} {BOLD}{c.phrase}{W} – {c.description}")
''')
pyfn(N, "URLParser", "URL parser / encoder", "URL or text", r'''
def run(s):
    p = urllib.parse.urlsplit(s)
    if p.scheme:
        kv("Scheme", p.scheme); kv("Host", p.hostname); kv("Port", p.port or "default"); kv("Path", p.path); kv("Fragment", p.fragment or "-")
        for k, v in urllib.parse.parse_qsl(p.query):
            kv("  ?" + k, v)
    kv("URL-encoded", urllib.parse.quote(s, safe="")); kv("URL-decoded", urllib.parse.unquote(s))
    try:
        kv("Punycode host", (p.hostname or s).encode("idna").decode())
    except Exception:
        pass
''')
pyfn(N, "ProxyStatus", "Privacy / proxy status", "Press Enter", r'''
def run(s):
    for k in ("http_proxy", "https_proxy", "ALL_PROXY", "M7L_TOR"):
        kv(k, os.environ.get(k, "-"))
    try:
        d = json.loads(fetch("https://check.torproject.org/api/ip"))
        kv("Exit IP", d.get("IP")); kv("Through Tor", d.get("IsTor"), G if d.get("IsTor") else Y)
    except Exception as e:
        err(str(e))
''', allow_empty=True)
pyfn(N, "MyLocalIPs", "Local IP addresses & gateway", "Press Enter", r'''
def run(s):
    so = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        so.connect(("8.8.8.8", 80)); kv("Primary local IP", so.getsockname()[0])
    except Exception:
        kv("Primary local IP", "offline")
    so.close()
    kv("Hostname", socket.gethostname())
    out = subprocess.run(["ip", "-o", "addr"], capture_output=True, text=True).stdout
    for line in out.splitlines():
        p = line.split()
        if len(p) > 3:
            kv(p[1], p[3])
    r = subprocess.run(["ip", "route"], capture_output=True, text=True).stdout
    print(f"\n{C}{r}{W}")
''', allow_empty=True)
pyfn(N, "DomainAvailability", "Is this domain free to register?", "Domain (e.g. myidea.com)", r'''
def run(s):
    s = re.sub(r"^https?://", "", s).split("/")[0].lower()
    try:
        d = json.loads(fetch("https://rdap.org/domain/" + s))
        err(f"{s} is TAKEN")
        for e in d.get("events", []):
            kv(e.get("eventAction"), e.get("eventDate"))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            ok(f"{s} looks AVAILABLE (no registration found)")
        else:
            err(f"RDAP error {e.code} (TLD may not support RDAP)")
''')
