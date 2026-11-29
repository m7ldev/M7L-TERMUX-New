# Extra network + OSINT tools (stdlib)
LANHELP = r'''
from concurrent.futures import ThreadPoolExecutor
SERVICES = {21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS", 80: "HTTP", 110: "POP3", 135: "RPC", 139: "NetBIOS", 143: "IMAP", 443: "HTTPS",
            445: "SMB", 548: "AFP", 554: "RTSP camera", 631: "Printer IPP", 1883: "MQTT", 1900: "UPnP", 3306: "MySQL", 3389: "RDP", 5000: "UPnP/NAS",
            5353: "mDNS", 5555: "ADB", 5900: "VNC", 7000: "AirPlay", 8000: "HTTP-alt", 8008: "Chromecast", 8080: "HTTP-proxy", 8443: "HTTPS-alt",
            8888: "HTTP-alt", 9100: "Printer", 32400: "Plex", 49152: "UPnP", 62078: "iPhone sync"}


def my_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1)); return s.getsockname()[0]
    except Exception:
        return "192.168.1.2"
    finally:
        s.close()


def tcp_open(host, port, t=0.6):
    try:
        socket.create_connection((host, port), t).close(); return True
    except ConnectionRefusedError:
        return "refused"
    except Exception:
        return False


def ping(host, t=1):
    return subprocess.run(["ping", "-c", "1", "-W", str(t), host], capture_output=True).returncode == 0
'''

pyfn(N, "LANDevices", "Find devices on my Wi-Fi", "Press Enter to scan (or subnet like 192.168.1)", LANHELP + r'''
def run(s):
    base = s.strip() or ".".join(my_ip().split(".")[:3])
    info(f"Scanning {base}.1-254 ... (≈20s)")
    def probe(i):
        h = f"{base}.{i}"
        alive = ping(h)
        ports = []
        for p in (80, 443, 22, 445, 8080, 554, 62078, 5555, 8008, 9100):
            r = tcp_open(h, p, 0.3)
            if r is True:
                ports.append(p)
            if r:
                alive = True
        if not alive:
            return None
        try:
            name = socket.gethostbyaddr(h)[0]
        except Exception:
            name = ""
        return h, name, ports
    with ThreadPoolExecutor(64) as ex:
        found = [r for r in ex.map(probe, range(1, 255)) if r]
    me = my_ip()
    for h, name, ports in found:
        tag = " (this phone)" if h == me else " (router?)" if h.endswith((".1", ".254")) else ""
        print(f"  {G}●{W} {h:<16} {Y}{short(name, 28):<28}{W} {C}{', '.join(SERVICES.get(p, str(p)) for p in ports)}{W}{R}{tag}{W}")
    ok(f"{len(found)} devices online")
''', allow_empty=True)
pyfn(N, "PortScanner", "Port scanner (your own devices)", "Host / IP", LANHELP + r'''
def run(h):
    rng = ask("Ports: 'top' (100 common), '1-1024', '1-65535' or list '22,80,443' [top]") or "top"
    if rng == "top":
        ports = sorted(set(SERVICES) | {20, 69, 111, 161, 389, 465, 587, 993, 995, 1080, 1433, 1521, 2049, 2082, 2083, 2181, 2375, 3000, 4000, 4443, 5432, 5601, 5672,
                                         6379, 6443, 7001, 8001, 8081, 8088, 8181, 8880, 9000, 9001, 9090, 9200, 9300, 10000, 11211, 27017, 50000})
    elif "-" in rng:
        a, b = map(int, rng.split("-")); ports = range(a, b + 1)
    else:
        ports = [int(x) for x in rng.split(",")]
    ip = socket.gethostbyname(h); t = time.time()
    info(f"Scanning {ip} ({len(ports)} ports) ...")
    with ThreadPoolExecutor(300) as ex:
        res = [p for p, r in zip(ports, ex.map(lambda p: tcp_open(ip, p, 0.8), ports)) if r is True]
    for p in res:
        try:
            nm = SERVICES.get(p) or socket.getservbyport(p)
        except Exception:
            nm = "?"
        print(f"  {G}OPEN{W}  {p:<6} {nm}")
    ok(f"{len(res)} open • {time.time() - t:.1f}s")
''')
pyfn(N, "UPnPDiscovery", "Smart devices discovery (UPnP / SSDP)", "Press Enter", r'''
def run(s):
    msg = "M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\nMAN: \"ssdp:discover\"\r\nMX: 2\r\nST: ssdp:all\r\n\r\n".encode()
    so = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP); so.settimeout(3)
    so.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
    so.sendto(msg, ("239.255.255.250", 1900))
    seen = {}
    try:
        while True:
            d, a = so.recvfrom(65507)
            h = dict(re.findall(r"(?im)^([\w-]+):\s*(.+?)\r?$", d.decode("utf-8", "replace")))
            h = {k.upper(): v for k, v in h.items()}
            seen.setdefault(a[0], h)
    except socket.timeout:
        pass
    for ip, h in seen.items():
        name = ""
        try:
            x = fetch(h.get("LOCATION", ""), timeout=4)
            name = " / ".join(re.findall(r"<(?:friendlyName|modelName|manufacturer)>(.*?)<", x)[:3])
        except Exception:
            pass
        print(f"  {G}●{W} {ip:<16} {Y}{short(name or h.get('SERVER', ''), 60)}{W}")
    ok(f"{len(seen)} UPnP devices (TVs, routers, speakers, consoles...)")
''', allow_empty=True)
pyfn(N, "RouterFinder", "Find my router admin page", "Press Enter", LANHELP + r'''
def run(s):
    base = ".".join(my_ip().split(".")[:3])
    for h in (f"{base}.1", f"{base}.254", f"{base}.100", "192.168.0.1", "192.168.1.1", "10.0.0.1", "192.168.8.1", "192.168.100.1"):
        for port, sch in ((80, "http"), (443, "https"), (8080, "http")):
            if tcp_open(h, port, 0.7) is True:
                title = ""
                try:
                    ctx = ssl._create_unverified_context()
                    with urllib.request.urlopen(urllib.request.Request(f"{sch}://{h}:{port}/", headers={"User-Agent": UA}), timeout=4, context=ctx) as r:
                        title = (re.search(r"<title>(.*?)</title>", r.read(20000).decode("utf-8", "replace"), re.S | re.I) or [None, ""])[1].strip()
                except Exception:
                    pass
                print(f"  {G}●{W} {sch}://{h}:{port}/  {Y}{short(title, 50)}{W}")
    info("Default logins are printed on the sticker under your router")
''', allow_empty=True)
pyfn(N, "LANWebFinder", "Web pages / cameras on my network", "Press Enter", LANHELP + r'''
def run(s):
    base = ".".join(my_ip().split(".")[:3])
    targets = [(f"{base}.{i}", p) for i in range(1, 255) for p in (80, 8080, 8000, 8443, 443, 554, 81, 8888)]
    with ThreadPoolExecutor(200) as ex:
        live = [t for t, r in zip(targets, ex.map(lambda t: tcp_open(t[0], t[1], 0.4), targets)) if r is True]
    for h, p in live:
        title = "RTSP camera stream" if p == 554 else ""
        if p != 554:
            try:
                sch = "https" if p in (443, 8443) else "http"
                with urllib.request.urlopen(urllib.request.Request(f"{sch}://{h}:{p}/", headers={"User-Agent": UA}), timeout=3, context=ssl._create_unverified_context()) as r:
                    title = (re.search(r"<title>(.*?)</title>", r.read(20000).decode("utf-8", "replace"), re.S | re.I) or [None, ""])[1].strip()
            except Exception as e:
                title = short(e, 30)
        print(f"  {G}●{W} {h}:{p:<6} {Y}{short(title, 55)}{W}")
    ok(f"{len(live)} web services")
''', allow_empty=True)
pyfn(N, "Traceroute", "Traceroute (path to a host)", "Host", r'''
def run(h):
    import shutil
    if shutil.which("traceroute"):
        subprocess.run(["traceroute", "-n", "-w", "2", "-q", "1", "-m", "25", h]); return
    ip = socket.gethostbyname(h)
    for ttl in range(1, 26):
        r = subprocess.run(["ping", "-c", "1", "-W", "2", "-t", str(ttl), ip], capture_output=True, text=True).stdout
        m = re.search(r"[Ff]rom ([\d.]+)", r) or re.search(r"bytes from ([\d.]+)", r)
        hop = m.group(1) if m else "*"
        print(f"  {Y}{ttl:>2}{W}  {hop}")
        if hop == ip:
            break
''')
pyfn(N, "MTUFinder", "Find best MTU size", "Host [google.com]", r'''
def run(h):
    h = h or "google.com"; lo, hi = 1200, 1500
    while lo < hi:
        mid = (lo + hi + 1) // 2
        okp = subprocess.run(["ping", "-c", "1", "-W", "2", "-M", "do", "-s", str(mid - 28), h], capture_output=True).returncode == 0
        lo, hi = (mid, hi) if okp else (lo, mid - 1)
    kv("Best MTU", lo, G); kv("Payload size", lo - 28)
''', allow_empty=True)
pyfn(N, "CloudflareSpeed", "Internet speed test (Cloudflare)", "Press Enter", r'''
def run(s):
    lat = []
    for _ in range(6):
        t = time.time(); fetch("https://speed.cloudflare.com/__down?bytes=0", raw=True); lat.append((time.time() - t) * 1000)
    kv("Ping", f"{min(lat):.0f} ms"); kv("Jitter", f"{sum(abs(a - b) for a, b in zip(lat, lat[1:])) / 5:.0f} ms")
    for mb in (10, 25):
        t = time.time(); n = len(fetch(f"https://speed.cloudflare.com/__down?bytes={mb * 1000000}", raw=True, timeout=120)); dt = time.time() - t
        kv(f"Download ({mb} MB)", f"{n * 8 / dt / 1e6:.1f} Mbps", G)
    data = os.urandom(5 * 1000000); t = time.time()
    fetch("https://speed.cloudflare.com/__up", data=data, timeout=120, method="POST"); dt = time.time() - t
    kv("Upload (5 MB)", f"{len(data) * 8 / dt / 1e6:.1f} Mbps", G)
''', allow_empty=True)
pyfn(N, "BandwidthMonitor", "Live data usage monitor", "Press Enter (Ctrl+C to stop)", r'''
def read():
    out = {}
    for l in open("/proc/net/dev").read().splitlines()[2:]:
        n, d = l.split(":", 1); v = d.split(); out[n.strip()] = (int(v[0]), int(v[8]))
    return out


def run(s):
    prev = read()
    try:
        while True:
            time.sleep(1); cur = read()
            line = []
            for n, (rx, tx) in cur.items():
                if n == "lo" or n not in prev:
                    continue
                dr, dt = rx - prev[n][0], tx - prev[n][1]
                if dr or dt or rx:
                    line.append(f"{Y}{n}{W} ↓{G}{dr / 1024:7.1f}{W} ↑{C}{dt / 1024:7.1f}{W} KB/s")
            print("\r  " + "   ".join(line) + "   ", end="", flush=True); prev = cur
    except KeyboardInterrupt:
        print()
    except Exception as e:
        err(f"Android blocks this counter on your phone ({e})")
''', allow_empty=True)
pyfn(N, "HTTPRequest", "HTTP request builder (like curl / Postman)", "URL", r'''
def run(u):
    u = u if u.startswith("http") else "https://" + u
    m = (ask("Method [GET]") or "GET").upper()
    hdr = {"User-Agent": UA}
    while True:
        h = ask("Header 'Name: value' (Enter = done)")
        if not h:
            break
        k, _, v = h.partition(":"); hdr[k.strip()] = v.strip()
    body = ask("Body (JSON or text, Enter = none)") if m in ("POST", "PUT", "PATCH") else ""
    if body.strip().startswith(("{", "[")):
        hdr.setdefault("Content-Type", "application/json")
    t = time.time()
    try:
        with urllib.request.urlopen(urllib.request.Request(u, data=body.encode() if body else None, headers=hdr, method=m), timeout=30) as r:
            st, hs, data = r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        st, hs, data = e.code, e.headers, e.read()
    print(f"\n  {G if st < 400 else R}{BOLD}HTTP {st}{W}  {(time.time() - t) * 1000:.0f} ms  {len(data)} bytes")
    for k, v in hs.items():
        print(f"  {Y}{k}{W}: {v}")
    txt = data.decode("utf-8", "replace")
    try:
        txt = json.dumps(json.loads(txt), indent=2, ensure_ascii=False)
    except Exception:
        pass
    print("\n" + txt[:5000])
''')
pyfn(N, "MACTools", "MAC address tools (vendor, random, formats)", "MAC address (or 'random')", r'''
def run(s):
    if s.lower() == "random":
        b = [random.randint(0, 255) for _ in range(6)]; b[0] = (b[0] & 0xFC) | 0x02
        s = ":".join(f"{x:02X}" for x in b); kv("Random (local) MAC", s)
    h = re.sub(r"[^0-9A-Fa-f]", "", s).upper()
    if len(h) != 12:
        err("Need 12 hex digits"); return
    kv("Colon", ":".join(h[i:i + 2] for i in range(0, 12, 2))); kv("Dash", "-".join(h[i:i + 2] for i in range(0, 12, 2))); kv("Cisco", ".".join(h[i:i + 4] for i in range(0, 12, 4)).lower())
    b0 = int(h[:2], 16)
    kv("Type", ("multicast" if b0 & 1 else "unicast") + (", locally administered / randomized" if b0 & 2 else ", factory (global)"))
    try:
        kv("Vendor", fetch("https://api.macvendors.com/" + h[:6]).strip())
    except Exception:
        kv("Vendor", "unknown / randomized MAC")
''')

# ---------------- OSINT extras
pyfn(O, "IPReport", "Full IP report (saved to file)", "IP address or domain", r'''
def run(s):
    s = re.sub(r"^https?://", "", s).split("/")[0]
    ip = socket.gethostbyname(s); rep = [f"# IP report: {ip} ({s})", time.strftime("%Y-%m-%d %H:%M")]
    def add(k, v):
        kv(k, short(v, 80)); rep.append(f"- {k}: {v}")
    try:
        g = jget("https://ipwho.is/" + ip)
        for k, p in (("Country", "country"), ("City", "city"), ("ISP", "connection.isp"), ("ASN", "connection.asn"), ("Org", "connection.org"), ("Timezone", "timezone.id")):
            add(k, dig(g, p))
    except Exception as e:
        add("Geo", e)
    try:
        add("Reverse DNS", socket.gethostbyaddr(ip)[0])
    except Exception:
        add("Reverse DNS", "-")
    try:
        d = jget("https://internetdb.shodan.io/" + ip)
        add("Open ports (Shodan)", d.get("ports")); add("Known CVEs", d.get("vulns") or "none"); add("Hostnames", d.get("hostnames"))
    except Exception:
        add("Shodan", "no data")
    try:
        tor = ip in fetch("https://check.torproject.org/torbulkexitlist").split()
        add("Tor exit node", tor)
    except Exception:
        pass
    rev = ".".join(reversed(ip.split("."))); hits = []
    for l in ("bl.spamcop.net", "b.barracudacentral.org", "cbl.abuseat.org", "dnsbl.sorbs.net"):
        try:
            if json.loads(fetch(f"https://dns.google/resolve?type=A&name={rev}.{l}")).get("Answer"):
                hits.append(l)
        except Exception:
            pass
    add("Blacklists", ", ".join(hits) or "clean")
    save(f"ip_report_{ip}.md", "\n".join(rep))
''')
pyfn(O, "DomainReport", "Full domain report (saved to file)", "Domain", r'''
def doh(n, t):
    return [a["data"] for a in json.loads(fetch(f"https://dns.google/resolve?name={n}&type={t}")).get("Answer", []) or []]


def run(s):
    s = re.sub(r"^https?://", "", s).split("/")[0].lower(); rep = [f"# Domain report: {s}", time.strftime("%Y-%m-%d %H:%M")]
    def add(k, v):
        kv(k, short(v, 85)); rep.append(f"- {k}: {v}")
    for t in ("A", "AAAA", "MX", "NS", "TXT"):
        try:
            add(t, ", ".join(doh(s, t)) or "-")
        except Exception:
            pass
    try:
        d = jget("https://rdap.org/domain/" + s)
        ev = {e["eventAction"]: e["eventDate"][:10] for e in d.get("events", [])}
        add("Registered", ev.get("registration")); add("Expires", ev.get("expiration")); add("Status", ", ".join(d.get("status", [])))
    except Exception:
        add("RDAP", "not available")
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((s, 443), 8) as so, ctx.wrap_socket(so, server_hostname=s) as t:
            c = t.getpeercert()
        add("SSL issuer", dict(x[0] for x in c["issuer"]).get("organizationName")); add("SSL expires", c["notAfter"])
    except Exception as e:
        add("SSL", f"error {e}")
    try:
        with urllib.request.urlopen(urllib.request.Request("https://" + s, headers={"User-Agent": UA}), timeout=15) as r:
            h = r.headers; body = r.read(300000).decode("utf-8", "replace")
        add("Server", h.get("Server")); add("Title", (re.search(r"<title[^>]*>(.*?)</title>", body, re.S | re.I) or [None, "-"])[1].strip())
        add("Security headers", sum(1 for k in ("strict-transport-security", "content-security-policy", "x-frame-options", "x-content-type-options") if h.get(k)))
    except Exception as e:
        add("Website", e)
    try:
        rows = jget("https://crt.sh/?output=json&q=%25." + s, timeout=60)
        subs = sorted({n.lower().lstrip("*.") for r in rows for n in r["name_value"].split("\n") if n.lower().endswith(s)})
        add("Subdomains (crt.sh)", f"{len(subs)}: " + ", ".join(subs[:25]))
    except Exception:
        pass
    try:
        w = jget("https://archive.org/wayback/available?timestamp=19900101&url=" + s)
        add("First archived", dig(w, "archived_snapshots.closest.timestamp"))
    except Exception:
        pass
    save(f"domain_report_{s}.md", "\n".join(rep))
''')
WEB = r'''
def page(u):
    u = u if u.startswith("http") else "https://" + u
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=20) as r:
        return r.geturl(), dict(r.headers), r.read(2000000).decode("utf-8", "replace")
'''
pyfn(O, "TechDetect", "Website technology detector", "Website", WEB + r'''
SIG = {"WordPress": r"wp-content|wp-includes", "Joomla": r"/media/jui/|joomla", "Drupal": r"drupal-settings|/sites/default/", "Shopify": r"cdn\.shopify|Shopify\.theme",
       "Wix": r"wixstatic|_wixCIDX", "Squarespace": r"squarespace", "Magento": r"Mage\.Cookies|/static/version", "Laravel": r"laravel_session|XSRF-TOKEN",
       "Django": r"csrfmiddlewaretoken", "Next.js": r"__NEXT_DATA__|/_next/", "Nuxt": r"__NUXT__", "React": r"react(-dom)?(\.min)?\.js|data-reactroot", "Vue.js": r"vue(\.min)?\.js|data-v-",
       "Angular": r"ng-version|angular(\.min)?\.js", "jQuery": r"jquery(\.min)?\.js", "Bootstrap": r"bootstrap(\.min)?\.(css|js)", "Tailwind": r"tailwind",
       "Google Analytics": r"googletagmanager|google-analytics", "Facebook Pixel": r"connect\.facebook\.net|fbq\(", "Cloudflare": r"cdn-cgi|cloudflare",
       "reCAPTCHA": r"recaptcha", "Font Awesome": r"font-?awesome", "Google Fonts": r"fonts\.googleapis", "Hotjar": r"hotjar", "Stripe": r"js\.stripe\.com", "PHP": r"\.php"}


def run(s):
    u, h, b = page(s)
    blob = b + " ".join(f"{k}: {v}" for k, v in h.items())
    for k in ("Server", "X-Powered-By", "X-Generator", "Via"):
        if h.get(k):
            kv(k, h[k])
    gen = re.search(r'<meta[^>]+name=["\']generator["\'][^>]+content=["\']([^"\']+)', b, re.I)
    if gen:
        kv("Generator", gen.group(1))
    hits = [k for k, p in SIG.items() if re.search(p, blob, re.I)]
    kv("Detected", ", ".join(hits) or "nothing known", G)
''')
pyfn(O, "LinkExtractor", "Extract all links from a page", "Page URL", WEB + r'''
def run(s):
    u, h, b = page(s); host = urllib.parse.urlsplit(u).netloc
    links = sorted({urllib.parse.urljoin(u, l) for l in re.findall(r'href=["\']([^"\'#]+)', b) if not l.startswith(("javascript:", "mailto:", "tel:"))})
    inner = [l for l in links if urllib.parse.urlsplit(l).netloc == host]; outer = [l for l in links if l not in inner]
    print(f"\n  {BOLD}Internal ({len(inner)}){W}"); [print("   " + l) for l in inner[:60]]
    print(f"\n  {BOLD}External ({len(outer)}){W}"); [print("   " + l) for l in outer[:60]]
    if ask("Save all? (y/N)").lower() == "y":
        save("links_" + host + ".txt", "\n".join(links))
''')
pyfn(O, "JSEndpoints", "JavaScript files & API paths (your site / bug bounty)", "Website", WEB + r'''
def run(s):
    u, h, b = page(s)
    js = sorted({urllib.parse.urljoin(u, x) for x in re.findall(r'<script[^>]+src=["\']([^"\']+)', b)})
    eps = set()
    for j in js[:25]:
        try:
            t = fetch(j, timeout=15)
            eps |= set(re.findall(r'["\'](/(?:api|v\d|graphql|rest|auth|admin|user)[\w/\-.?=&{}]*)["\']', t))
        except Exception:
            pass
    eps |= set(re.findall(r'["\'](/(?:api|v\d|graphql)[\w/\-.?=&]*)["\']', b))
    print(f"  {BOLD}JS files ({len(js)}){W}"); [print("   " + x) for x in js]
    print(f"\n  {BOLD}Paths found ({len(eps)}){W}"); [print(f"   {G}{x}{W}") for x in sorted(eps)[:150]]
''')
pyfn(O, "TrackingIDs", "Analytics / AdSense IDs (find sites of the same owner)", "Website", WEB + r'''
P = {"Google Analytics UA": r"UA-\d{4,10}-\d{1,4}", "Google Analytics 4": r"G-[A-Z0-9]{6,12}", "Google Tag Manager": r"GTM-[A-Z0-9]{4,8}",
     "AdSense publisher": r"ca-pub-\d{10,20}|pub-\d{10,20}", "Facebook Pixel": r"fbq\(['\"]init['\"],\s*['\"](\d{10,20})", "Yandex Metrika": r"ym\((\d{5,12})",
     "Hotjar": r"hjid:(\d+)", "TikTok Pixel": r"ttq\.load\(['\"]([A-Z0-9]+)"}


def run(s):
    u, h, b = page(s); found = 0
    for k, p in P.items():
        for m in sorted(set(re.findall(p, b))):
            found += 1; kv(k, m)
            print(f"     {C}https://www.google.com/search?q=%22{urllib.parse.quote(m)}%22{W}")
    if not found:
        info("No tracking IDs in the HTML")
''')
pyfn(O, "WaybackURLs", "All archived URLs of a domain (Wayback)", "Domain", r'''
def run(s):
    s = re.sub(r"^https?://", "", s).split("/")[0]
    info("Fetching from the Internet Archive ...")
    rows = jget(f"https://web.archive.org/cdx/search/cdx?url={s}/*&output=json&fl=original&collapse=urlkey&limit=5000", timeout=90)
    urls = [r[0] for r in rows[1:]]
    exts = {}
    for x in urls:
        e = os.path.splitext(urllib.parse.urlsplit(x).path)[1].lower() or "(page)"
        exts[e] = exts.get(e, 0) + 1
    for e, n in sorted(exts.items(), key=lambda x: -x[1])[:15]:
        kv(e, n)
    for x in urls[:40]:
        print("   " + x)
    ok(f"{len(urls)} URLs")
    if urls and ask("Save all? (y/N)").lower() == "y":
        save(f"wayback_{s}.txt", "\n".join(urls))
''')
pyfn(O, "FaviconHash", "Favicon hash (find same servers on Shodan)", "Website", r'''
def mmh3(data, seed=0):
    c1, c2 = 0xcc9e2d51, 0x1b873593; h = seed; n = len(data); r = n & 3
    for i in range(0, n - r, 4):
        k = int.from_bytes(data[i:i + 4], "little"); k = (k * c1) & 0xFFFFFFFF; k = ((k << 15) | (k >> 17)) & 0xFFFFFFFF; k = (k * c2) & 0xFFFFFFFF
        h ^= k; h = ((h << 13) | (h >> 19)) & 0xFFFFFFFF; h = (h * 5 + 0xe6546b64) & 0xFFFFFFFF
    k = 0
    if r:
        k = int.from_bytes(data[n - r:], "little"); k = (k * c1) & 0xFFFFFFFF; k = ((k << 15) | (k >> 17)) & 0xFFFFFFFF; k = (k * c2) & 0xFFFFFFFF; h ^= k
    h ^= n; h ^= h >> 16; h = (h * 0x85ebca6b) & 0xFFFFFFFF; h ^= h >> 13; h = (h * 0xc2b2ae35) & 0xFFFFFFFF; h ^= h >> 16
    return h - 2 ** 32 if h & 0x80000000 else h


def run(s):
    u = s if s.startswith("http") else "https://" + s
    if not u.endswith((".ico", ".png")):
        u = u.rstrip("/") + "/favicon.ico"
    b = fetch(u, raw=True)
    h = mmh3(base64.encodebytes(b))
    kv("Favicon", u); kv("mmh3 hash", h, G)
    print(f"  {C}https://www.shodan.io/search?query=http.favicon.hash%3A{h}{W}")
''')
pyfn(O, "DomainDorks", "Search dorks for YOUR domain (exposed files, logins)", "Your domain", r'''
D = {"Exposed documents": "site:{d} ext:pdf OR ext:doc OR ext:docx OR ext:xls OR ext:xlsx OR ext:ppt", "Config / backup files": "site:{d} ext:env OR ext:bak OR ext:sql OR ext:log OR ext:conf OR ext:ini",
     "Login pages": "site:{d} inurl:login OR inurl:admin OR inurl:signin OR intitle:login", "Directory listing": "site:{d} intitle:\"index of\"",
     "Subdomains": "site:*.{d} -www", "Error pages": "site:{d} \"error\" OR \"warning\" OR \"stack trace\"", "Pastes mentioning": "site:pastebin.com \"{d}\"",
     "GitHub code mentioning": "site:github.com \"{d}\"", "Emails": "\"@{d}\" -site:{d}", "Open redirects": "site:{d} inurl:redirect OR inurl:url= OR inurl:next="}


def run(s):
    d = re.sub(r"^https?://", "", s).split("/")[0]; lines = []
    for k, q in D.items():
        q = q.format(d=d); link = "https://www.google.com/search?q=" + urllib.parse.quote(q)
        print(f"\n  {Y}{k}{W}\n   {q}\n   {C}{link}{W}"); lines.append(f"{k}: {link}")
    if ask("Save? (y/N)").lower() == "y":
        save(f"dorks_{d}.txt", "\n".join(lines))
''')
pyfn(O, "PhotoGPS", "Photo EXIF reader (camera, date, GPS location)", "Photo path (.jpg)", r'''
TAGS = {0x010F: "Make", 0x0110: "Model", 0x0131: "Software", 0x0132: "DateTime", 0x9003: "Taken", 0x829A: "Exposure", 0x829D: "F-number", 0x8827: "ISO",
        0x920A: "Focal length", 0xA002: "Width", 0xA003: "Height", 0x8769: "ExifIFD", 0x8825: "GPSIFD", 0xA434: "Lens"}


def parse(p):
    b = open(os.path.expanduser(p), "rb").read()
    i = b.find(b"Exif\x00\x00")
    if i < 0:
        return {}, {}
    t = b[i + 6:]; le = t[:2] == b"II"
    u = lambda o, n: int.from_bytes(t[o:o + n], "little" if le else "big")
    def ifd(off):
        out = {}
        for k in range(u(off, 2)):
            e = off + 2 + k * 12; tag, typ, cnt = u(e, 2), u(e + 2, 2), u(e + 4, 4)
            size = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 7: 1, 9: 4, 10: 8}.get(typ, 1) * cnt
            vo = e + 8 if size <= 4 else u(e + 8, 4)
            if typ == 2:
                v = t[vo:vo + cnt].split(b"\0")[0].decode("utf-8", "replace")
            elif typ in (5, 10):
                v = [u(vo + j * 8, 4) / max(1, u(vo + j * 8 + 4, 4)) for j in range(cnt)]
                v = v[0] if cnt == 1 else v
            elif typ == 3:
                v = u(vo, 2) if cnt == 1 else [u(vo + j * 2, 2) for j in range(cnt)]
            elif typ == 4:
                v = u(vo, 4)
            else:
                v = t[vo:vo + cnt]
            out[tag] = v
        return out
    main_ = ifd(u(4, 4)); ex = ifd(main_[0x8769]) if 0x8769 in main_ else {}; gps = ifd(main_[0x8825]) if 0x8825 in main_ else {}
    main_.update(ex)
    return main_, gps


def run(s):
    tags, gps = parse(s.strip().strip("'\""))
    if not tags:
        err("No EXIF data (WhatsApp / social apps remove it)"); return
    for k, v in tags.items():
        if k in TAGS and k not in (0x8769, 0x8825):
            kv(TAGS[k], v)
    if 2 in gps and 4 in gps:
        dms = lambda x: x[0] + x[1] / 60 + x[2] / 3600
        lat = dms(gps[2]) * (-1 if gps.get(1) == "S" else 1); lon = dms(gps[4]) * (-1 if gps.get(3) == "W" else 1)
        kv("GPS", f"{lat:.6f}, {lon:.6f}", R); print(f"  {C}https://maps.google.com/?q={lat:.6f},{lon:.6f}{W}")
        info("Tip: MEDIA → Image tools → Remove hidden data, before sharing your photos")
    else:
        kv("GPS", "none")
''')
pyfn(O, "ReverseImageLinks", "Reverse image search links", "Image URL (public link)", r'''
def run(s):
    q = urllib.parse.quote(s, safe="")
    for n, u in (("Google Lens", f"https://lens.google.com/uploadbyurl?url={q}"), ("Yandex", f"https://yandex.com/images/search?rpt=imageview&url={q}"),
                 ("Bing", f"https://www.bing.com/images/search?view=detailv2&iss=sbi&q=imgurl:{q}"), ("TinEye", f"https://tineye.com/search?url={q}")):
        print(f"  {Y}{n:<12}{W} {C}{u}{W}")
''')
pyfn(O, "PhoneLinks", "Phone number: format & quick links (WhatsApp, Telegram)", "Number with country code (e.g. +968 9xxxxxxx)", r'''
CC = {"968": "Oman", "971": "UAE", "966": "Saudi Arabia", "965": "Kuwait", "974": "Qatar", "973": "Bahrain", "962": "Jordan", "20": "Egypt", "964": "Iraq", "963": "Syria",
      "961": "Lebanon", "967": "Yemen", "212": "Morocco", "213": "Algeria", "216": "Tunisia", "218": "Libya", "249": "Sudan", "90": "Turkey", "98": "Iran", "92": "Pakistan",
      "91": "India", "880": "Bangladesh", "63": "Philippines", "62": "Indonesia", "1": "USA/Canada", "44": "UK", "49": "Germany", "33": "France", "7": "Russia", "86": "China"}


def run(s):
    d = re.sub(r"\D", "", s)
    cc = next((c for c in sorted(CC, key=len, reverse=True) if d.startswith(c)), None)
    kv("International", "+" + d); kv("Country", CC.get(cc, "unknown") if cc else "add the country code")
    if cc:
        kv("Local part", d[len(cc):])
    for n, u in (("WhatsApp chat", f"https://wa.me/{d}"), ("Telegram", f"https://t.me/+{d}"), ("Google", f"https://www.google.com/search?q=%22%2B{d}%22"),
                 ("Sync.me", f"https://sync.me/search/?number={d}")):
        print(f"  {Y}{n:<14}{W} {C}{u}{W}")
''')
pyfn(O, "EmailIntel", "Email address check (provider, MX, Gravatar, disposable)", "Email", r'''
PROV = {"gmail.com": "Google", "googlemail.com": "Google", "outlook.com": "Microsoft", "hotmail.com": "Microsoft", "live.com": "Microsoft", "yahoo.com": "Yahoo",
        "icloud.com": "Apple", "me.com": "Apple", "proton.me": "Proton (encrypted)", "protonmail.com": "Proton (encrypted)", "yandex.com": "Yandex", "gmx.com": "GMX"}


def run(s):
    s = s.strip().lower()
    if not re.fullmatch(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", s):
        err("Invalid email format"); return
    dom = s.split("@")[1]
    kv("Provider", PROV.get(dom, "custom / company domain"))
    mx = [a["data"] for a in json.loads(fetch(f"https://dns.google/resolve?name={dom}&type=MX")).get("Answer", []) or []]
    kv("MX", ", ".join(mx) or "NONE – can't receive mail", G if mx else R)
    blob = " ".join(mx).lower()
    kv("Mail hosted by", "Google Workspace" if "google" in blob else "Microsoft 365" if "outlook" in blob else "Zoho" if "zoho" in blob else "other")
    try:
        d = jget("https://www.disify.com/api/email/" + s); kv("Disposable", d.get("disposable"), R if d.get("disposable") else G)
    except Exception:
        pass
    h = hashlib.md5(s.encode()).hexdigest()
    try:
        g = jget(f"https://en.gravatar.com/{h}.json"); kv("Gravatar", dig(g, "entry.0.profileUrl"))
    except Exception:
        kv("Gravatar", "no public profile")
    try:
        br = jget("https://haveibeenpwned.com/api/v3/breaches?domain=" + dom)
        kv("Breaches of this domain", ", ".join(b["Name"] for b in br) or "none")
    except Exception:
        pass
''')
