# More network + OSINT tools (stdlib unless noted)

# ---------------- internet speed / quality
pyfn(N, "SpeedDownload", "Download speed test (Cloudflare)", "Press Enter to start", r'''
def run(s):
    for mb in (1, 10, 25):
        t = time.time(); b = fetch(f"https://speed.cloudflare.com/__down?bytes={mb * 1000000}", raw=True, timeout=120); dt = time.time() - t
        print(f"  {Y}{mb:>3} MB{W}  {G}{len(b) * 8 / dt / 1e6:7.2f} Mbit/s{W}  ({dt:.1f}s)")
''', allow_empty=True)
pyfn(N, "SpeedUpload", "Upload speed test (Cloudflare)", "Press Enter to start", r'''
def run(s):
    for mb in (1, 5, 10):
        data = os.urandom(mb * 1000000); t = time.time()
        fetch("https://speed.cloudflare.com/__up", data=data, method="POST", timeout=120, headers={"Content-Type": "application/octet-stream"}); dt = time.time() - t
        print(f"  {Y}{mb:>3} MB{W}  {G}{mb * 8 / dt:7.2f} Mbit/s{W}  ({dt:.1f}s)")
''', allow_empty=True)
pyfn(N, "LatencyJitter", "Latency, jitter & packet loss", "Host [1.1.1.1]", r'''
def run(s):
    h = s or "1.1.1.1"; ts = []; lost = 0
    for i in range(20):
        t = time.time()
        try:
            socket.create_connection((h, 443 if h != "8.8.8.8" else 53), 3).close(); ts.append((time.time() - t) * 1000)
        except Exception:
            lost += 1
        print(f"\r  probe {i + 1}/20", end="", flush=True); time.sleep(0.2)
    print()
    if ts:
        j = sum(abs(a - b) for a, b in zip(ts, ts[1:])) / max(1, len(ts) - 1)
        kv("Latency min/avg/max", f"{min(ts):.0f} / {sum(ts) / len(ts):.0f} / {max(ts):.0f} ms"); kv("Jitter", f"{j:.1f} ms", G if j < 20 else Y)
    kv("Loss", f"{lost / 20 * 100:.0f}%", G if not lost else R)
    q = "excellent for gaming & calls" if ts and sum(ts) / len(ts) < 50 and not lost else "ok for streaming" if ts and sum(ts) / len(ts) < 120 else "poor"
    kv("Quality", q)
''', allow_empty=True)
pyfn(N, "DNSLeakTest", "DNS leak test (are your DNS requests private?)", "Press Enter", r'''
def run(s):
    tid = fetch("https://bash.ws/id").strip()
    for i in range(1, 11):
        try:
            socket.gethostbyname(f"{i}.{tid}.bash.ws")
        except Exception:
            pass
    res = jget(f"https://bash.ws/dnsleak/test/{tid}?json")
    for r in res:
        t = r.get("type")
        if t == "ip":
            kv("Your IP", f"{r.get('ip')} {r.get('country_name', '')} {r.get('asn', '')}")
        elif t == "dns":
            kv("DNS server", f"{r.get('ip')} {r.get('country_name', '')} {r.get('asn', '')}", Y)
        elif t == "conclusion":
            kv("Result", r.get("ip"), G if "not" in str(r.get("ip", "")).lower() else R)
''', allow_empty=True)

# ---------------- LAN discovery (your own network)
LAN = r'''
from concurrent.futures import ThreadPoolExecutor


def my_ip():
    so = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        so.connect(("10.255.255.255", 1)); return so.getsockname()[0]
    except Exception:
        return "192.168.1.2"
    finally:
        so.close()
'''
tool(N, "LANDevices", LAN + r'''
PORTS = [80, 443, 22, 445, 139, 8080, 554, 62078, 5353, 53, 8008, 8009, 9100, 631, 3389, 5555, 1900, 49152]
NAMES = {62078: "iPhone/iPad", 8008: "Chromecast/Google TV", 8009: "Chromecast", 9100: "Printer", 631: "Printer (IPP)", 554: "Camera (RTSP)", 445: "Windows/SMB", 3389: "Windows RDP", 5555: "Android ADB", 22: "SSH", 53: "Router (DNS)"}


def probe(ip):
    found = []
    for p in PORTS:
        try:
            socket.create_connection((ip, p), 0.35).close(); found.append(p)
        except ConnectionRefusedError:
            found.append(-1)
        except Exception:
            pass
    return ip, found


def main():
    banner("LAN device finder", "Finds devices on YOUR Wi-Fi (no root, no nmap)")
    me = my_ip(); base = ".".join(me.split(".")[:3])
    info(f"Your IP {me} – scanning {base}.1-254 ...")
    alive = 0
    with ThreadPoolExecutor(64) as ex:
        for ip, ports in ex.map(probe, [f"{base}.{i}" for i in range(1, 255)]):
            if ports:
                alive += 1
                op = [p for p in ports if p > 0]
                try:
                    host = socket.gethostbyaddr(ip)[0]
                except Exception:
                    host = ""
                kind = ", ".join(NAMES[p] for p in op if p in NAMES)
                print(f"  {G}●{W} {ip:<15} {C}{short(host, 24):<24}{W} {Y}{','.join(map(str, op)) or '-'}{W} {kind}{'  ← you' if ip == me else ''}")
    ok(f"{alive} devices answered")
    ask("Enter = back")


main()
''')
tool(N, "UPnPDevices", r'''
def main():
    banner("UPnP / SSDP discovery", "Smart TVs, routers, speakers, consoles on your network")
    msg = "M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\nMAN: \"ssdp:discover\"\r\nMX: 2\r\nST: ssdp:all\r\n\r\n"
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(4); s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
    s.sendto(msg.encode(), ("239.255.255.250", 1900))
    seen = {}
    try:
        while True:
            d, a = s.recvfrom(4096); t = d.decode("utf-8", "replace")
            h = {l.split(":", 1)[0].lower(): l.split(":", 1)[1].strip() for l in t.split("\r\n") if ":" in l}
            seen.setdefault(a[0], set()).add((h.get("server", ""), h.get("location", "")))
    except socket.timeout:
        pass
    for ip, items in seen.items():
        srv, loc = sorted(items)[0]
        name = ""
        try:
            x = fetch(loc, timeout=4); name = (re.search(r"<friendlyName>(.*?)</friendlyName>", x) or [None, ""])[1]
            name += "  " + (re.search(r"<modelName>(.*?)</modelName>", x) or [None, ""])[1]
        except Exception:
            pass
        print(f"  {G}●{W} {ip:<15} {BOLD}{short(name, 40)}{W}  {C}{short(srv, 50)}{W}")
    ok(f"{len(seen)} UPnP devices")
    ask("Enter = back")


main()
''')
tool(N, "MDNSServices", r'''
def q(name):
    p = b"\x00\x00\x00\x00\x00\x01\x00\x00\x00\x00\x00\x00"
    for l in name.split("."):
        p += bytes([len(l)]) + l.encode()
    return p + b"\x00\x00\x0c\x00\x01"


def main():
    banner("mDNS / Bonjour services", "Printers, AirPlay, Chromecast, smart home on your Wi-Fi")
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(3)
    for svc in ("_services._dns-sd._udp.local", "_googlecast._tcp.local", "_airplay._tcp.local", "_ipp._tcp.local", "_printer._tcp.local", "_http._tcp.local", "_spotify-connect._tcp.local", "_hap._tcp.local", "_smb._tcp.local"):
        s.sendto(q(svc), ("224.0.0.251", 5353))
    found = {}
    try:
        while True:
            d, a = s.recvfrom(9000)
            names = set(re.findall(rb"[\x20-\x7e]{4,}", d))
            found.setdefault(a[0], set()).update(n.decode() for n in names)
    except socket.timeout:
        pass
    for ip, ns in found.items():
        print(f"  {G}●{W} {ip:<15} {C}{short(', '.join(sorted(ns)), 120)}{W}")
    ok(f"{len(found)} devices answered")
    ask("Enter = back")


main()
''')
tool(N, "RouterCheck", LAN + r'''
def main():
    banner("Router check", "Your gateway, admin page and risky open ports")
    me = my_ip(); gw = ".".join(me.split(".")[:3]) + ".1"
    try:
        for line in open("/proc/net/route").read().splitlines()[1:]:
            p = line.split()
            if p[1] == "00000000":
                g = p[2]; gw = ".".join(str(int(g[i:i + 2], 16)) for i in (6, 4, 2, 0))
    except Exception:
        pass
    kv("Your IP", me); kv("Router (gateway)", gw)
    for port, name, risky in ((80, "Admin page HTTP", False), (443, "Admin page HTTPS", False), (8080, "Admin alt", False), (23, "Telnet", True), (22, "SSH", False), (53, "DNS", False), (1900, "UPnP", False), (7547, "TR-069 (ISP remote)", True), (21, "FTP", True), (445, "SMB (USB share)", False)):
        try:
            socket.create_connection((gw, port), 1).close()
            print(f"  {G}OPEN{W} {port:<5} {name} {R + '⚠ disable if not needed' + W if risky else ''}")
        except Exception:
            pass
    try:
        h = fetch(f"http://{gw}/", timeout=5)
        kv("Admin page title", short((re.search(r"<title>(.*?)</title>", h, re.I | re.S) or [None, "-"])[1], 60))
    except Exception:
        pass
    print(f"\n  {C}Open in browser: http://{gw}  – change the default admin password!{W}")
    ask("Enter = back")


main()
''')
pyfn(N, "MACTools", "MAC address tools (vendor, format, random)", "MAC address (or 'random')", r'''
def run(s):
    if s.lower() == "random":
        b = [random.randint(0, 255) for _ in range(6)]; b[0] = (b[0] & 0xFC) | 0x02
        kv("Random local MAC", ":".join(f"{x:02X}" for x in b)); return
    h = re.sub(r"[^0-9a-fA-F]", "", s).upper()
    if len(h) < 6:
        err("Need at least 6 hex digits"); return
    kv("Colon", ":".join(h[i:i + 2] for i in range(0, len(h), 2))); kv("Dash", "-".join(h[i:i + 2] for i in range(0, len(h), 2))); kv("Cisco", ".".join(h[i:i + 4] for i in range(0, len(h), 4)).lower())
    first = int(h[:2], 16)
    kv("Type", ("multicast" if first & 1 else "unicast") + " • " + ("locally administered (random / private Wi-Fi MAC)" if first & 2 else "globally unique (from the maker)"))
    try:
        kv("Vendor", fetch("https://api.macvendors.com/" + h[:6]).strip(), G)
    except Exception as e:
        kv("Vendor", "not found")
''')
pyfn(N, "HTTPRequestBuilder", "HTTP request builder (like curl / Postman)", "URL", r'''
def run(u):
    m = (ask("Method [GET]") or "GET").upper()
    hdr = {}
    info("Headers: one per line 'Name: value', empty line to finish")
    while True:
        l = input("  ")
        if not l:
            break
        k, _, v = l.partition(":"); hdr[k.strip()] = v.strip()
    body = ask("Body (JSON / text, Enter = none)").encode() or None
    if body and "Content-Type" not in hdr:
        hdr["Content-Type"] = "application/json" if body[:1] in (b"{", b"[") else "text/plain"
    req = urllib.request.Request(u if u.startswith("http") else "https://" + u, data=body, method=m, headers={"User-Agent": UA, **hdr})
    t = time.time()
    try:
        r = urllib.request.urlopen(req, timeout=30); code = r.status; hs = r.headers.items(); data = r.read()
    except urllib.error.HTTPError as e:
        code = e.code; hs = e.headers.items(); data = e.read()
    print(f"\n  {G if code < 400 else R}{BOLD}HTTP {code}{W}  {(time.time() - t) * 1000:.0f} ms  {human_b(len(data))}")
    for k, v in hs:
        print(f"  {Y}{k}{W}: {v}")
    txt = data.decode("utf-8", "replace")
    try:
        txt = json.dumps(json.loads(txt), indent=2, ensure_ascii=False)
    except Exception:
        pass
    print("\n" + txt[:4000])


def human_b(n):
    return f"{n / 1024:.1f} KB"
''')
pyfn(N, "NetcatClient", "TCP client (netcat-style)", "host:port", r'''
import threading


def run(s):
    h, _, p = s.rpartition(":")
    so = socket.create_connection((h, int(p)), 10)
    ok("Connected – type lines to send, '/q' to close")
    def rd():
        while True:
            try:
                d = so.recv(4096)
            except Exception:
                break
            if not d:
                break
            print(f"\r{C}{d.decode('utf-8', 'replace')}{W}", end="")
    threading.Thread(target=rd, daemon=True).start()
    while True:
        l = input()
        if l == "/q":
            break
        so.sendall((l + "\r\n").encode())
    so.close()
''')
pyfn(N, "PortListener", "Port listener (test port forwarding / firewall)", "Port to listen on", r'''
def run(s):
    p = int(s); srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); srv.bind(("0.0.0.0", p)); srv.listen(5)
    ok(f"Listening on 0.0.0.0:{p} – connect from another device (Ctrl+C to stop)")
    try:
        while True:
            c, a = srv.accept()
            print(f"  {G}connection from {a[0]}:{a[1]}{W}  {time.strftime('%H:%M:%S')}")
            c.sendall(b"M7L TERMUX port test OK\r\n"); c.close()
    except KeyboardInterrupt:
        print()
    srv.close()
''')
pyfn(N, "PTRSweep", "Reverse-DNS sweep of a /24 network", "Network (e.g. 8.8.8.0)", r'''
from concurrent.futures import ThreadPoolExecutor


def run(s):
    base = ".".join(s.split(".")[:3])
    def ptr(i):
        ip = f"{base}.{i}"
        try:
            return ip, socket.gethostbyaddr(ip)[0]
        except Exception:
            return ip, None
    n = 0
    for ip, h in ThreadPoolExecutor(48).map(ptr, range(1, 255)):
        if h:
            n += 1; print(f"  {G}{ip:<15}{W} {h}")
    ok(f"{n} names found")
''')
pyfn(N, "IPRangeInfo", "Country IP ranges (RIR statistics)", "Country code (e.g. OM)", r'''
def run(s):
    d = jget("https://stat.ripe.net/data/country-resource-list/data.json?resource=" + s.strip().upper())["data"]["resources"]
    kv("IPv4 ranges", len(d.get("ipv4", []))); kv("IPv6 ranges", len(d.get("ipv6", []))); kv("ASNs", len(d.get("asn", [])))
    print("  " + ", ".join(d.get("ipv4", [])[:60]))
    if ask("Save all? (y/N)").lower() == "y":
        save(f"ranges_{s.upper()}.txt", "\n".join(d.get("ipv4", []) + d.get("ipv6", [])))
''')

# nmap suite (needs: pkg install nmap)  – scan only networks/devices you own or are allowed to test
NMAP = r'''
def nmap(args):
    if not shutil.which("nmap"):
        err("nmap not installed: Settings → Download basic tools (or pkg install nmap)"); return
    t = ask("Target (IP, domain or 192.168.1.0/24)")
    if not t:
        return
    out = os.path.join(out_dir(), "nmap_" + re.sub(r"\W", "_", t) + time.strftime("_%H%M%S") + ".txt")
    subprocess.run(["nmap"] + args + ["-oN", out, t])
    ok(f"Report saved: {out}")
'''
for nm, title, args in (("NmapQuick", "Quick scan (top 100 ports)", ["-F", "-T4"]), ("NmapServices", "Service & version detection", ["-sV", "-T4", "--top-ports", "200"]),
                        ("NmapPingSweep", "Find live hosts in a network", ["-sn", "-T4"]), ("NmapAllPorts", "Full TCP scan (all 65535 ports)", ["-p-", "-T4", "--min-rate", "800"]),
                        ("NmapSafeScripts", "Default safe scripts (info gathering)", ["-sC", "-sV", "-T4", "--top-ports", "100"]), ("NmapCustomPorts", "Custom ports", None),
                        ("NmapTraceroute", "Traceroute with nmap", ["-sn", "--traceroute"]), ("NmapSSL", "SSL/TLS ciphers & certificate", ["-p", "443", "--script", "ssl-enum-ciphers,ssl-cert"]),
                        ("NmapHTTP", "Web server info (title, headers, methods)", ["-p", "80,443,8080,8443", "--script", "http-title,http-headers,http-methods,http-server-header"])):
    body = f'''
def main():
    banner({title!r}, "nmap • only scan networks you own or have permission to test")
    import shutil
    while True:
        args = {args!r}
        if args is None:
            args = ["-p", ask("Ports (e.g. 22,80,443 or 1-1000)"), "-sV"]
        nmap(args)
        if not again():
            break


main()
'''
    tool(N, nm, "import shutil\n" + NMAP + body)

# ---------------- OSINT extras
pyfn(O, "UsernameHunter", "Username search on 70+ sites (no libraries)", "Username", r'''
from concurrent.futures import ThreadPoolExecutor
SITES = {"GitHub": "https://github.com/{}", "GitLab": "https://gitlab.com/{}", "Instagram": "https://www.instagram.com/{}/", "X / Twitter": "https://x.com/{}", "TikTok": "https://www.tiktok.com/@{}",
         "YouTube": "https://www.youtube.com/@{}", "Reddit": "https://www.reddit.com/user/{}/about.json", "Telegram": "https://t.me/{}", "Snapchat": "https://www.snapchat.com/add/{}",
         "Pinterest": "https://www.pinterest.com/{}/", "Twitch": "https://www.twitch.tv/{}", "Medium": "https://medium.com/@{}", "Dev.to": "https://dev.to/{}", "Behance": "https://www.behance.net/{}",
         "Dribbble": "https://dribbble.com/{}", "SoundCloud": "https://soundcloud.com/{}", "Spotify": "https://open.spotify.com/user/{}", "Steam": "https://steamcommunity.com/id/{}",
         "Keybase": "https://keybase.io/{}", "HackerNews": "https://hacker-news.firebaseio.com/v0/user/{}.json", "Patreon": "https://www.patreon.com/{}", "Vimeo": "https://vimeo.com/{}",
         "Flickr": "https://www.flickr.com/people/{}", "Tumblr": "https://{}.tumblr.com", "WordPress": "https://{}.wordpress.com", "Blogger": "https://{}.blogspot.com", "Linktree": "https://linktr.ee/{}",
         "About.me": "https://about.me/{}", "Gravatar": "https://en.gravatar.com/{}", "Chess.com": "https://api.chess.com/pub/player/{}", "Lichess": "https://lichess.org/api/user/{}",
         "Kaggle": "https://www.kaggle.com/{}", "HackerOne": "https://hackerone.com/{}", "Bugcrowd": "https://bugcrowd.com/{}", "TryHackMe": "https://tryhackme.com/p/{}", "LeetCode": "https://leetcode.com/u/{}/",
         "Codeforces": "https://codeforces.com/profile/{}", "Replit": "https://replit.com/@{}", "npm": "https://www.npmjs.com/~{}", "PyPI": "https://pypi.org/user/{}/", "DockerHub": "https://hub.docker.com/v2/users/{}",
         "Bitbucket": "https://bitbucket.org/{}/", "SourceForge": "https://sourceforge.net/u/{}/", "Codepen": "https://codepen.io/{}", "Mastodon.social": "https://mastodon.social/@{}",
         "Bluesky": "https://bsky.app/profile/{}.bsky.social", "Threads": "https://www.threads.net/@{}", "Quora": "https://www.quora.com/profile/{}", "VK": "https://vk.com/{}", "OK.ru": "https://ok.ru/{}",
         "Imgur": "https://imgur.com/user/{}", "Giphy": "https://giphy.com/{}", "DeviantArt": "https://www.deviantart.com/{}", "ArtStation": "https://www.artstation.com/{}", "500px": "https://500px.com/p/{}",
         "Unsplash": "https://unsplash.com/@{}", "Last.fm": "https://www.last.fm/user/{}", "Mixcloud": "https://www.mixcloud.com/{}/", "Bandcamp": "https://{}.bandcamp.com", "Discogs": "https://www.discogs.com/user/{}",
         "Goodreads": "https://www.goodreads.com/{}", "Letterboxd": "https://letterboxd.com/{}/", "MyAnimeList": "https://myanimelist.net/profile/{}", "Roblox": "https://www.roblox.com/user.aspx?username={}",
         "Xbox": "https://xboxgamertag.com/search/{}", "Etsy": "https://www.etsy.com/shop/{}", "eBay": "https://www.ebay.com/usr/{}", "Fiverr": "https://www.fiverr.com/{}", "Freelancer": "https://www.freelancer.com/u/{}",
         "ProductHunt": "https://www.producthunt.com/@{}", "Slideshare": "https://www.slideshare.net/{}", "Wattpad": "https://www.wattpad.com/user/{}", "Duolingo": "https://www.duolingo.com/profile/{}"}
NOT_FOUND = ("page not found", "user not found", "doesn't exist", "isn't available", "not available", "no such user", "this account doesn", "sorry, this page", "\"error\"", "404")


def check(item, user):
    name, url = item
    u = url.format(user)
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124 Safari/537.36", "Accept-Language": "en"})
        with urllib.request.urlopen(req, timeout=12) as r:
            body = r.read(60000).decode("utf-8", "replace").lower()
            if r.status == 200 and body.strip() not in ("null", "") and not any(x in body[:6000] for x in NOT_FOUND[:8]):
                return name, u, True
    except urllib.error.HTTPError:
        return name, u, False
    except Exception:
        return name, u, None
    return name, u, False


def run(user):
    user = user.strip().lstrip("@")
    found = []
    with ThreadPoolExecutor(24) as ex:
        for name, u, st in ex.map(lambda it: check(it, user), SITES.items()):
            if st:
                found.append(f"{name}: {u}"); print(f"  {G}✔ {name:<16}{W} {u}")
    ok(f"Found on {len(found)} of {len(SITES)} sites (always verify manually)")
    if found and ask("Save results? (y/N)").lower() == "y":
        save(f"username_{user}.txt", "\n".join(found))
''')
EXIF = r'''
import struct
TAGS = {0x010F: "Make", 0x0110: "Model", 0x0131: "Software", 0x0132: "DateTime", 0x9003: "DateTimeOriginal", 0x829A: "ExposureTime", 0x829D: "FNumber",
        0x8827: "ISO", 0x920A: "FocalLength", 0xA002: "Width", 0xA003: "Height", 0x013B: "Artist", 0x8298: "Copyright", 0xA434: "LensModel", 0x0112: "Orientation"}


def read_exif(path):
    d = open(path, "rb").read()
    i = d.find(b"Exif\x00\x00")
    if i < 0:
        return {}, {}
    t = d[i + 6:]
    e = "<" if t[:2] == b"II" else ">"
    def u16(o): return struct.unpack(e + "H", t[o:o + 2])[0]
    def u32(o): return struct.unpack(e + "I", t[o:o + 4])[0]
    def val(typ, cnt, off_field):
        size = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 7: 1, 9: 4, 10: 8}.get(typ, 1) * cnt
        o = off_field if size <= 4 else u32(off_field)
        if typ == 2:
            return t[o:o + cnt].split(b"\x00")[0].decode("utf-8", "replace")
        if typ == 3:
            return u16(o) if cnt == 1 else [u16(o + 2 * k) for k in range(cnt)]
        if typ == 4:
            return u32(o)
        if typ in (5, 10):
            r = [(struct.unpack(e + ("I" if typ == 5 else "i"), t[o + 8 * k:o + 8 * k + 4])[0], struct.unpack(e + ("I" if typ == 5 else "i"), t[o + 8 * k + 4:o + 8 * k + 8])[0]) for k in range(cnt)]
            r = [a / b if b else 0 for a, b in r]
            return r[0] if cnt == 1 else r
        return t[o:o + min(cnt, 32)]
    def ifd(o):
        out = {}
        for k in range(u16(o)):
            ent = o + 2 + 12 * k
            out[u16(ent)] = val(u16(ent + 2), u32(ent + 4), ent + 8)
        return out
    main = ifd(u32(4))
    if 0x8769 in main:
        main.update(ifd(main[0x8769]))
    gps = ifd(main[0x8825]) if 0x8825 in main else {}
    return main, gps


def gps_coords(g):
    if 2 not in g or 4 not in g:
        return None
    dm = lambda v: v[0] + v[1] / 60 + v[2] / 3600
    lat = dm(g[2]) * (-1 if g.get(1) == "S" else 1); lon = dm(g[4]) * (-1 if g.get(3) == "W" else 1)
    return lat, lon
'''
pyfn(O, "PhotoMetadata", "Photo EXIF & GPS location reader", "Photo path (JPG)", EXIF + r'''
def run(s):
    p = os.path.expanduser(s.strip().strip('"'))
    m, g = read_exif(p)
    if not m:
        info("No EXIF data (WhatsApp/Telegram/Instagram remove it)"); return
    for k, v in m.items():
        if k in TAGS:
            kv(TAGS[k], v if not isinstance(v, float) else f"{v:.4g}")
    c = gps_coords(g)
    if c:
        kv("GPS", f"{c[0]:.6f}, {c[1]:.6f}", R); kv("Altitude", f"{g.get(6, 0):.0f} m" if isinstance(g.get(6), float) else "-")
        print(f"  {C}https://maps.google.com/?q={c[0]:.6f},{c[1]:.6f}{W}")
        err("This photo reveals where it was taken – use MetadataRemover before sharing")
    else:
        ok("No GPS location inside")
''')
pyfn(O, "MetadataRemover", "Remove EXIF / GPS from photos (privacy)", "Photo path (JPG)", r'''
def strip(d):
    if d[:2] != b"\xff\xd8":
        raise ValueError("Not a JPEG (convert first)")
    out, i = bytearray(b"\xff\xd8"), 2
    while i < len(d):
        if d[i] != 0xFF:
            out += d[i:]; break
        marker = d[i + 1]
        if marker == 0xDA:
            out += d[i:]; break
        ln = int.from_bytes(d[i + 2:i + 4], "big")
        if not (0xE1 <= marker <= 0xEF or marker == 0xFE):
            out += d[i:i + 2 + ln]
        i += 2 + ln
    return bytes(out)


def run(s):
    p = os.path.expanduser(s.strip().strip('"'))
    d = open(p, "rb").read(); c = strip(d)
    q = os.path.join(out_dir(), os.path.splitext(os.path.basename(p))[0] + "_clean.jpg")
    open(q, "wb").write(c); ok(f"Clean copy (no EXIF/GPS): {q}  ({len(d) - len(c)} bytes removed)")
''')
pyfn(O, "ReverseImageLinks", "Reverse image search links", "Image URL", r'''
def run(s):
    q = urllib.parse.quote(s, safe="")
    for n, u in (("Google Lens", f"https://lens.google.com/uploadbyurl?url={q}"), ("Bing Visual", f"https://www.bing.com/images/search?view=detailv2&iss=sbi&q=imgurl:{q}"),
                 ("Yandex", f"https://yandex.com/images/search?rpt=imageview&url={q}"), ("TinEye", f"https://tineye.com/search?url={q}"), ("SauceNAO (anime/art)", f"https://saucenao.com/search.php?url={q}")):
        print(f"  {Y}{n:<20}{W} {u}")
    if ask("Open Google Lens now? (y/N)").lower() == "y":
        subprocess.run(["termux-open-url", f"https://lens.google.com/uploadbyurl?url={q}"])
''')
pyfn(O, "WaybackURLs", "All archived URLs of a domain (Wayback)", "Domain", r'''
def run(s):
    s = re.sub(r"^https?://", "", s).split("/")[0]
    info("Asking the Wayback Machine (can take a while) ...")
    rows = jget(f"https://web.archive.org/cdx/search/cdx?url={s}/*&output=json&fl=original,timestamp,statuscode,mimetype&collapse=urlkey&limit=5000", timeout=90)
    urls = rows[1:]
    exts = {}
    for u in urls:
        e = os.path.splitext(urllib.parse.urlsplit(u[0]).path)[1].lower() or "(page)"
        exts[e] = exts.get(e, 0) + 1
    ok(f"{len(urls)} unique URLs")
    for e, n in sorted(exts.items(), key=lambda x: -x[1])[:15]:
        print(f"  {Y}{e:<10}{W} {n}")
    for u in urls[:40]:
        print(f"  {C}{u[1][:8]}{W} {short(u[0], 100)}")
    if urls and ask("Save all? (y/N)").lower() == "y":
        save(f"wayback_{s}.txt", "\n".join(u[0] for u in urls))
''')
pyfn(O, "WebRecon", "Website recon (passive page analysis)", "Website URL", r'''
TECH = {"WordPress": "wp-content", "Shopify": "cdn.shopify", "Wix": "wix.com", "Squarespace": "squarespace", "Joomla": "joomla", "Drupal": "drupal", "React": "react", "Vue.js": "vue",
        "Angular": "ng-version", "Next.js": "__next", "Nuxt": "__nuxt", "jQuery": "jquery", "Bootstrap": "bootstrap", "Tailwind": "tailwind", "Google Analytics": "googletagmanager",
        "Facebook Pixel": "fbevents.js", "Cloudflare": "cloudflare", "reCAPTCHA": "recaptcha", "Laravel": "laravel", "Magento": "magento", "Ghost": "ghost"}


def run(s):
    u = s if s.startswith("http") else "https://" + s
    req = urllib.request.Request(u, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        h = r.read().decode("utf-8", "replace"); hdr = dict(r.headers.items()); final = r.geturl()
    low = h.lower()
    kv("Final URL", final); kv("Server", hdr.get("Server", "-")); kv("Powered by", hdr.get("X-Powered-By", "-"))
    kv("Title", short((re.search(r"<title[^>]*>(.*?)</title>", h, re.I | re.S) or [None, "-"])[1], 80))
    kv("Technologies", ", ".join(k for k, v in TECH.items() if v in low) or "-")
    gen = re.search(r'<meta[^>]+name=["\']generator["\'][^>]+content=["\'](.*?)["\']', h, re.I)
    kv("Generator", gen.group(1) if gen else "-")
    js = sorted({urllib.parse.urljoin(final, x) for x in re.findall(r'<script[^>]+src=["\'](.*?)["\']', h, re.I)})
    kv("JS files", len(js))
    for j in js[:15]:
        print(f"     {C}{short(j, 100)}{W}")
    links = {urllib.parse.urljoin(final, x) for x in re.findall(r'href=["\'](https?://[^"\']+)', h)}
    ext = sorted({urllib.parse.urlsplit(l).netloc for l in links if urllib.parse.urlsplit(l).netloc != urllib.parse.urlsplit(final).netloc})
    kv("External domains", f"{len(ext)}: " + ", ".join(ext[:15]))
    kv("Emails", ", ".join(sorted(set(re.findall(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", h)))[:10]) or "-")
    com = [c.strip() for c in re.findall(r"<!--(.*?)-->", h, re.S) if len(c.strip()) > 5]
    kv("HTML comments", len(com))
    for c in com[:5]:
        print(f"     {Y}{short(c, 100)}{W}")
    kv("Forms", len(re.findall(r"<form", low))); kv("Iframes", len(re.findall(r"<iframe", low)))
''')
pyfn(O, "CVELookup", "CVE vulnerability details (NVD + EPSS + CISA KEV)", "CVE ID (e.g. CVE-2024-3400)", r'''
KEV = {}


def run(s):
    c = s.strip().upper()
    d = jget("https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=" + c)
    v = d["vulnerabilities"][0]["cve"]
    kv("CVE", v["id"]); kv("Published", v.get("published", "")[:10]); kv("Status", v.get("vulnStatus"))
    m = v.get("metrics", {})
    for k in ("cvssMetricV31", "cvssMetricV30", "cvssMetricV2"):
        if m.get(k):
            cv = m[k][0]["cvssData"]; sc = cv.get("baseScore")
            kv("CVSS " + cv.get("version", ""), f"{sc} {cv.get('baseSeverity', m[k][0].get('baseSeverity', ''))}", R if sc and sc >= 7 else Y); break
    print("\n  " + short(next((x["value"] for x in v["descriptions"] if x["lang"] == "en"), ""), 600) + "\n")
    try:
        e = jget("https://api.first.org/data/v1/epss?cve=" + c)["data"][0]
        kv("EPSS (exploit chance 30d)", f"{float(e['epss']) * 100:.2f}%  (percentile {float(e['percentile']) * 100:.0f})")
    except Exception:
        pass
    try:
        if not KEV:
            KEV.update({x["cveID"]: x for x in jget("https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json", timeout=60)["vulnerabilities"]})
        k = KEV.get(c)
        kv("Exploited in the wild (CISA KEV)", f"YES – {k['vendorProject']} {k['product']}, added {k['dateAdded']}" if k else "no", R if k else G)
    except Exception:
        pass
    for r in v.get("references", [])[:6]:
        print(f"  {C}{r['url']}{W}")
''')
api(O, "CVESearch", "Search vulnerabilities by product", "https://services.nvd.nist.gov/rest/json/cves/2.0?resultsPerPage=20&keywordSearch={q}", "Product / keyword (e.g. wordpress plugin, openssh)",
    items="vulnerabilities", item_fields=[("CVE", "cve.id"), ("Published", "cve.published"), ("Score", "cve.metrics.cvssMetricV31.0.cvssData.baseScore"), ("Description", "cve.descriptions.0.value")])
pyfn(O, "IPReport", "Full IP report (saved to file)", "IP address", r'''
def run(ip):
    ip = ip.strip(); out = [f"M7L TERMUX – IP report for {ip}  ({time.strftime('%Y-%m-%d %H:%M')})", ""]
    def add(k, v):
        kv(k, short(v, 90)); out.append(f"{k}: {v}")
    try:
        g = jget("https://ipwho.is/" + ip)
        add("Location", f"{g.get('city')}, {g.get('region')}, {g.get('country')}"); add("ISP", g.get("connection", {}).get("isp")); add("ASN", g.get("connection", {}).get("asn"))
    except Exception:
        pass
    try:
        add("Reverse DNS", socket.gethostbyaddr(ip)[0])
    except Exception:
        add("Reverse DNS", "-")
    try:
        r = jget("https://stat.ripe.net/data/prefix-overview/data.json?resource=" + ip)["data"]; add("Prefix", r.get("resource")); add("Holder", (r.get("asns") or [{}])[0].get("holder"))
    except Exception:
        pass
    try:
        s = jget("https://internetdb.shodan.io/" + ip); add("Open ports (passive)", s.get("ports")); add("Known CVEs", len(s.get("vulns", []))); add("Tags", s.get("tags"))
    except Exception:
        add("Open ports (passive)", "no data")
    try:
        a = jget("https://stat.ripe.net/data/abuse-contact-finder/data.json?resource=" + ip)["data"]; add("Abuse contact", a.get("abuse_contacts"))
    except Exception:
        pass
    try:
        add("Tor exit node", ip in fetch("https://check.torproject.org/torbulkexitlist").split())
    except Exception:
        pass
    save(f"ip_report_{ip}.txt", "\n".join(out))
''')
pyfn(O, "DomainReport", "Full domain report (saved to file)", "Domain", r'''
def doh(n, t):
    d = jget(f"https://dns.google/resolve?name={n}&type={t}")
    return [a["data"] for a in d.get("Answer", []) or []]


def run(s):
    s = re.sub(r"^https?://", "", s).split("/")[0].lower(); out = [f"M7L TERMUX – domain report for {s}  ({time.strftime('%Y-%m-%d %H:%M')})", ""]
    def add(k, v):
        kv(k, short(v, 90)); out.append(f"{k}: {v}")
    try:
        r = jget("https://rdap.org/domain/" + s); ev = {e["eventAction"]: e["eventDate"][:10] for e in r.get("events", [])}
        add("Registered", ev.get("registration")); add("Expires", ev.get("expiration")); add("Status", ", ".join(r.get("status", [])))
    except Exception:
        add("RDAP", "not available")
    for t in ("A", "AAAA", "MX", "NS", "TXT", "CAA"):
        add(f"DNS {t}", ", ".join(doh(s, t)) or "-")
    add("DMARC", ", ".join(doh("_dmarc." + s, "TXT")) or "missing")
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((s, 443), 10) as so, ctx.wrap_socket(so, server_hostname=s) as tl:
            c = tl.getpeercert()
        add("TLS issuer", dict(x[0] for x in c["issuer"]).get("organizationName")); add("TLS expires", c["notAfter"])
    except Exception as e:
        add("TLS", f"error {e}")
    try:
        with urllib.request.urlopen(urllib.request.Request("https://" + s, headers={"User-Agent": UA}), timeout=15) as r:
            h = {k.lower(): v for k, v in r.headers.items()}
        add("Server", h.get("server", "-")); add("Security headers", ", ".join(k for k in ("strict-transport-security", "content-security-policy", "x-frame-options", "x-content-type-options") if k in h) or "none")
    except Exception:
        pass
    try:
        rows = jget("https://crt.sh/?output=json&q=" + urllib.parse.quote("%." + s), timeout=60)
        subs = sorted({n.lower().lstrip("*.") for r in rows for n in r["name_value"].split("\n") if n.lower().endswith(s)})
        add("Subdomains (cert logs)", f"{len(subs)}: " + ", ".join(subs[:25]))
    except Exception:
        pass
    try:
        w = jget(f"https://web.archive.org/cdx/search/cdx?url={s}&output=json&limit=1&fl=timestamp")
        add("First archived", w[1][0][:8] if len(w) > 1 else "never")
    except Exception:
        pass
    save(f"domain_report_{s}.txt", "\n".join(out))
''')
pyfn(O, "EmailReport", "Email address report (public info only)", "Email address", r'''
def run(e):
    e = e.strip().lower(); dom = e.split("@")[-1]
    d = json.loads(fetch(f"https://dns.google/resolve?name={dom}&type=MX"))
    mx = [a["data"] for a in d.get("Answer", []) or []]
    kv("Domain", dom); kv("Mail servers", ", ".join(mx) or "NONE – cannot receive mail", G if mx else R)
    prov = next((p for k, p in (("google", "Google Workspace / Gmail"), ("outlook", "Microsoft 365 / Outlook"), ("zoho", "Zoho"), ("yahoo", "Yahoo"), ("icloud", "Apple iCloud"), ("proton", "Proton Mail"), ("yandex", "Yandex")) if k in " ".join(mx).lower()), "other / self-hosted")
    kv("Provider", prov)
    try:
        dis = jget("https://www.disify.com/api/email/" + e); kv("Disposable", dis.get("disposable"), R if dis.get("disposable") else G)
    except Exception:
        pass
    h = hashlib.md5(e.encode()).hexdigest()
    try:
        g = jget(f"https://en.gravatar.com/{h}.json")["entry"][0]; kv("Gravatar name", g.get("displayName")); kv("Gravatar profile", g.get("profileUrl"))
    except Exception:
        kv("Gravatar", "no public profile")
    try:
        b = jget("https://haveibeenpwned.com/api/v3/breaches?domain=" + dom)
        kv("Breaches of this domain", ", ".join(x["Title"] for x in b) or "none known")
    except Exception:
        pass
''')
pyfn(O, "PasswordLeakCheck2", "Is my password leaked? (safe k-anonymity)", "Password (only 5 hash characters leave the phone)", r'''
import getpass


def run(s):
    h = hashlib.sha1(s.encode()).hexdigest().upper()
    for line in fetch("https://api.pwnedpasswords.com/range/" + h[:5]).splitlines():
        suf, _, n = line.partition(":")
        if suf == h[5:]:
            err(f"LEAKED {int(n):,} times – change it everywhere!"); return
    ok("Not found in known leaks")
''')
