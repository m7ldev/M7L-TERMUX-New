# Generates M7L TEAM tools into app/src/main/assets/tool/<CATEGORY>/<Tool>/main.py
import os, sys, textwrap

ROOT = sys.argv[1]  # .../assets/tool

PRELUDE = '''#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - {name}
import os, sys, shutil, subprocess

R = "\\033[31m"; G = "\\033[32m"; Y = "\\033[33m"; B = "\\033[34m"; M = "\\033[35m"; C = "\\033[36m"; W = "\\033[0m"; BOLD = "\\033[1m"


def banner(title, sub=""):
    os.system("clear")
    print(f"{{R}}{{BOLD}}★ M7L TEAM TOOLS{{W}} {{C}}| {{title}}{{W}}")
    if sub:
        print(f"{{Y}}{{sub}}{{W}}")
    print(f"{{Y}}Instagram:{{W}} {{C}}m7l.misoz{{W}}   {{Y}}Telegram:{{W}} {{C}}m7lmisoz{{W}}")
    print(f"{{G}}" + "-" * 46 + f"{{W}}\\n")


def ask(prompt):
    try:
        return input(f"{{M}}➜ {{prompt}}: {{W}}").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        sys.exit(0)


def out_dir():
    """Where results are saved: the folder chosen with the 📁 button, else Download/M7L TERMUX."""
    here = os.path.dirname(os.path.abspath(__file__))
    cwd = os.getcwd()
    if os.path.abspath(cwd) != here:
        return cwd
    for d in ("/sdcard/Download/M7L TERMUX", os.path.expanduser("~/storage/downloads/M7L TERMUX")):
        try:
            os.makedirs(d, exist_ok=True)
            test = os.path.join(d, ".m7l_test")
            open(test, "w").close(); os.remove(test)
            return d
        except Exception:
            pass
    d = os.path.expanduser("~/M7L TERMUX")
    os.makedirs(d, exist_ok=True)
    return d


def resolver():
    """dnspython resolver that works on Android (no /etc/resolv.conf)."""
    import importlib
    r = importlib.import_module("dns.resolver").Resolver(configure=False)
    r.nameservers = ["8.8.8.8", "1.1.1.1", "9.9.9.9"]
    r.lifetime = 8
    return r


def ok(msg): print(f"{{G}}✔ {{msg}}{{W}}")
def err(msg): print(f"{{R}}✖ {{msg}}{{W}}")
def info(msg): print(f"{{C}}• {{msg}}{{W}}")

'''

TOOLS = {}

def tool(category, name, body, readme=""):
    TOOLS[(category, name)] = (textwrap.dedent(body).strip() + "\n", readme)


# ============================================================== TOOL DOWNLOAD
tool("TOOL DOWNLOAD", "MediaDownloader", r'''
# m7l-requires: yt-dlp ffmpeg
def main():
    banner("Media Downloader (yt-dlp)", "YouTube | TikTok | Instagram | X | Facebook | 1000+ sites")
    dest = out_dir()
    info(f"Saving to: {dest}\n")
    while True:
        url = ask("Link ('exit' to quit)")
        if url.lower() in ("exit", "q", ""):
            if url == "":
                continue
            break
        print(f"\n{Y}[1]{W} Video MP4 (best)\n{Y}[2]{W} Video 720p\n{Y}[3]{W} Video 480p\n{Y}[4]{W} Audio MP3\n{Y}[5]{W} Whole playlist (MP4)")
        c = ask("Choose")
        tpl = os.path.join(dest, "%(title).80s.%(ext)s")
        base = ["yt-dlp", "--no-mtime", "--newline", "-o", tpl]
        if c == "2":
            cmd = base + ["-f", "bv*[height<=720]+ba/b[height<=720]", "--merge-output-format", "mp4", url]
        elif c == "3":
            cmd = base + ["-f", "bv*[height<=480]+ba/b[height<=480]", "--merge-output-format", "mp4", url]
        elif c == "4":
            cmd = base + ["-x", "--audio-format", "mp3", "--audio-quality", "0", url]
        elif c == "5":
            cmd = ["yt-dlp", "--no-mtime", "-o", os.path.join(dest, "%(playlist_title).60s/%(playlist_index)03d - %(title).70s.%(ext)s"),
                   "-f", "bv*+ba/b", "--merge-output-format", "mp4", "--yes-playlist", url]
        else:
            cmd = base + ["-f", "bv*+ba/b", "--merge-output-format", "mp4", url]
        print()
        r = subprocess.call(cmd)
        print()
        ok(f"Done → {dest}") if r == 0 else err("Download failed (check the link or try: pip install -U yt-dlp)")
        print()


main()
''')

tool("TOOL DOWNLOAD", "FileDownloader", r'''
# m7l-requires: aria2c
def main():
    banner("File Downloader", "Fast multi-connection downloads (aria2)")
    dest = out_dir()
    info(f"Saving to: {dest}\n")
    while True:
        url = ask("File URL ('exit' to quit)")
        if url.lower() in ("exit", "q"):
            break
        if not url:
            continue
        name = ask("Save as (Enter = original name)")
        cmd = ["aria2c", "-x", "8", "-s", "8", "--summary-interval=1", "--console-log-level=warn", "-d", dest]
        if name:
            cmd += ["-o", name]
        r = subprocess.call(cmd + [url])
        print()
        ok(f"Saved in {dest}") if r == 0 else err("Download failed")
        print()


main()
''')

tool("TOOL DOWNLOAD", "GitHubCloner", r'''
# m7l-requires: git
def main():
    banner("GitHub Cloner", "Clone any public repository")
    dest = out_dir()
    info(f"Cloning into: {dest}\n")
    while True:
        repo = ask("Repo (user/name or full URL, 'exit' to quit)")
        if repo.lower() in ("exit", "q"):
            break
        if not repo:
            continue
        if not repo.startswith("http"):
            repo = "https://github.com/" + repo.strip("/")
        r = subprocess.call(["git", "clone", "--depth", "1", repo], cwd=dest)
        print()
        ok(f"Cloned into {dest}") if r == 0 else err("Clone failed")
        print()


main()
''')

# ============================================================== OSINT
tool("OSINT", "UsernameSearch", r'''
import requests
from concurrent.futures import ThreadPoolExecutor

SITES = {
    "GitHub": "https://github.com/{}",
    "GitLab": "https://gitlab.com/{}",
    "Instagram": "https://www.instagram.com/{}/",
    "TikTok": "https://www.tiktok.com/@{}",
    "X (Twitter)": "https://x.com/{}",
    "Reddit": "https://www.reddit.com/user/{}/about.json",
    "YouTube": "https://www.youtube.com/@{}",
    "Twitch": "https://www.twitch.tv/{}",
    "Telegram": "https://t.me/{}",
    "Pinterest": "https://www.pinterest.com/{}/",
    "SoundCloud": "https://soundcloud.com/{}",
    "Medium": "https://medium.com/@{}",
    "Dev.to": "https://dev.to/{}",
    "Keybase": "https://keybase.io/{}",
    "Replit": "https://replit.com/@{}",
    "Steam": "https://steamcommunity.com/id/{}",
    "Vimeo": "https://vimeo.com/{}",
    "Behance": "https://www.behance.net/{}",
    "Dribbble": "https://dribbble.com/{}",
    "Patreon": "https://www.patreon.com/{}",
    "Linktree": "https://linktr.ee/{}",
    "Snapchat": "https://www.snapchat.com/add/{}",
    "Spotify": "https://open.spotify.com/user/{}",
    "Chess.com": "https://www.chess.com/member/{}",
    "Duolingo": "https://www.duolingo.com/profile/{}",
    "Facebook": "https://www.facebook.com/{}",
    "Threads": "https://www.threads.net/@{}",
    "Tumblr": "https://{}.tumblr.com",
    "Flickr": "https://www.flickr.com/people/{}",
    "Mastodon (social)": "https://mastodon.social/@{}",
    "Bluesky": "https://bsky.app/profile/{}.bsky.social",
    "Kick": "https://kick.com/{}",
    "Rumble": "https://rumble.com/user/{}",
    "DailyMotion": "https://www.dailymotion.com/{}",
    "Bandcamp": "https://{}.bandcamp.com",
    "Last.fm": "https://www.last.fm/user/{}",
    "Mixcloud": "https://www.mixcloud.com/{}/",
    "Goodreads": "https://www.goodreads.com/{}",
    "Wattpad": "https://www.wattpad.com/user/{}",
    "Quora": "https://www.quora.com/profile/{}",
    "HackerNews": "https://news.ycombinator.com/user?id={}",
    "Product Hunt": "https://www.producthunt.com/@{}",
    "Kaggle": "https://www.kaggle.com/{}",
    "LeetCode": "https://leetcode.com/u/{}/",
    "Codeforces": "https://codeforces.com/profile/{}",
    "HackerOne": "https://hackerone.com/{}",
    "Bugcrowd": "https://bugcrowd.com/{}",
    "TryHackMe": "https://tryhackme.com/p/{}",
    "Docker Hub": "https://hub.docker.com/u/{}",
    "npm": "https://www.npmjs.com/~{}",
    "PyPI": "https://pypi.org/user/{}/",
    "Bitbucket": "https://bitbucket.org/{}/",
    "SourceForge": "https://sourceforge.net/u/{}/profile",
    "About.me": "https://about.me/{}",
    "Gravatar": "https://en.gravatar.com/{}",
    "Imgur": "https://imgur.com/user/{}",
    "DeviantArt": "https://www.deviantart.com/{}",
    "ArtStation": "https://www.artstation.com/{}",
    "500px": "https://500px.com/p/{}",
    "Unsplash": "https://unsplash.com/@{}",
    "Etsy": "https://www.etsy.com/shop/{}",
    "eBay": "https://www.ebay.com/usr/{}",
    "Fiverr": "https://www.fiverr.com/{}",
    "Freelancer": "https://www.freelancer.com/u/{}",
    "Roblox": "https://www.roblox.com/user.aspx?username={}",
    "Lichess": "https://lichess.org/@/{}",
    "Xbox (gamertag)": "https://xboxgamertag.com/search/{}",
    "Trello": "https://trello.com/{}",
    "Slideshare": "https://www.slideshare.net/{}",
    "Scribd": "https://www.scribd.com/{}",
    "Ko-fi": "https://ko-fi.com/{}",
    "BuyMeACoffee": "https://www.buymeacoffee.com/{}",
    "Cash App": "https://cash.app/${}",
    "Venmo": "https://account.venmo.com/u/{}",
}
HEAD = {"User-Agent": "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/124 Mobile Safari/537.36"}


def check(item, user):
    site, url = item
    u = url.format(user)
    try:
        r = requests.get(u, headers=HEAD, timeout=10, allow_redirects=True)
        found = r.status_code == 200 and user.lower() in r.text.lower()
        return site, u.replace("/about.json", ""), found, r.status_code
    except Exception:
        return site, u, None, 0


def main():
    banner("Username Search", "Finds public profiles that use a username")
    user = ask("Username")
    if not user:
        return
    print()
    hits = []
    with ThreadPoolExecutor(max_workers=12) as ex:
        for site, url, found, code in ex.map(lambda i: check(i, user), SITES.items()):
            if found:
                print(f"{G}[+] {site:12}{W} {url}")
                hits.append(f"{site}: {url}")
            elif found is None:
                print(f"{Y}[?] {site:12}{W} no response")
            else:
                print(f"{R}[-] {site:12}{W} not found")
    print()
    ok(f"{len(hits)} profile(s) found")
    if hits and ask("Save results? (y/n)").lower() == "y":
        p = os.path.join(out_dir(), f"username_{user}.txt")
        open(p, "w").write("\n".join(hits) + "\n")
        ok(f"Saved → {p}")
    info("Results are a hint: a match can be a different person with the same name.")


main()
''')

tool("OSINT", "IPLookup", r'''
import requests


def main():
    banner("IP Lookup", "Location, ISP and network of an IP or domain")
    while True:
        target = ask("IP / domain (Enter = my public IP, 'exit' to quit)")
        if target.lower() in ("exit", "q"):
            break
        try:
            r = requests.get(f"http://ip-api.com/json/{target}",
                             params={"fields": "status,message,query,country,regionName,city,zip,lat,lon,timezone,isp,org,as,mobile,proxy,hosting"},
                             timeout=10).json()
        except Exception as e:
            err(f"Request failed: {e}")
            continue
        if r.get("status") != "success":
            err(r.get("message", "lookup failed"))
            continue
        print()
        rows = [("IP", "query"), ("Country", "country"), ("Region", "regionName"), ("City", "city"), ("ZIP", "zip"),
                ("Timezone", "timezone"), ("ISP", "isp"), ("Organization", "org"), ("AS", "as"),
                ("Mobile network", "mobile"), ("Proxy / VPN", "proxy"), ("Hosting / DC", "hosting")]
        for label, k in rows:
            print(f"  {Y}{label:15}{W} {r.get(k, '')}")
        print(f"  {Y}{'Map':15}{W} https://maps.google.com/?q={r.get('lat')},{r.get('lon')}")
        print()


main()
''')

tool("OSINT", "DomainInfo", r'''
# m7l-requires: whois
import socket
import requests
import dns.resolver


def section(t):
    print(f"\n{C}{BOLD}== {t} =={W}")


def main():
    banner("Domain Info", "DNS records, WHOIS, HTTP headers")
    while True:
        d = ask("Domain ('exit' to quit)").replace("https://", "").replace("http://", "").split("/")[0]
        if d.lower() in ("exit", "q"):
            break
        if not d:
            continue
        section("IP")
        try:
            print("  " + ", ".join(sorted({a[4][0] for a in socket.getaddrinfo(d, None)})))
        except Exception as e:
            err(str(e))
        section("DNS records")
        for rt in ("A", "AAAA", "MX", "NS", "TXT", "CNAME"):
            try:
                ans = resolver().resolve(d, rt)
                for a in ans:
                    print(f"  {Y}{rt:6}{W} {a.to_text()[:110]}")
            except Exception:
                pass
        section("HTTP headers")
        try:
            r = requests.get("https://" + d, timeout=10, allow_redirects=True)
            print(f"  {Y}Status{W}  {r.status_code}   {Y}Final URL{W} {r.url}")
            for k in ("Server", "X-Powered-By", "Content-Type", "Strict-Transport-Security", "Content-Security-Policy", "X-Frame-Options"):
                if k in r.headers:
                    print(f"  {Y}{k}{W}: {r.headers[k][:100]}")
        except Exception as e:
            err(str(e))
        section("WHOIS")
        try:
            out = subprocess.run(["whois", d], capture_output=True, text=True, timeout=25).stdout
            keys = ("Registrar:", "Creation Date:", "Registry Expiry Date:", "Updated Date:", "Name Server:", "Registrant Country:")
            shown = [l.strip() for l in out.splitlines() if l.strip().startswith(keys)]
            print("\n".join("  " + l for l in shown[:14]) or "  (no data)")
        except Exception as e:
            err(str(e))
        print()


main()
''')

tool("OSINT", "PhoneInfo", r'''
import phonenumbers
from phonenumbers import carrier, geocoder, timezone


def main():
    banner("Phone Number Info", "Country, carrier, line type (offline)")
    while True:
        n = ask("Number with country code, e.g. +96891234567 ('exit' to quit)")
        if n.lower() in ("exit", "q"):
            break
        try:
            p = phonenumbers.parse(n, None)
        except Exception as e:
            err(f"Invalid number: {e}")
            continue
        types = {0: "Fixed line", 1: "Mobile", 2: "Fixed or mobile", 3: "Toll free", 4: "Premium", 6: "VoIP", 7: "Personal", 10: "Unknown"}
        print()
        print(f"  {Y}Valid{W}        {phonenumbers.is_valid_number(p)}")
        print(f"  {Y}International{W} {phonenumbers.format_number(p, phonenumbers.PhoneNumberFormat.INTERNATIONAL)}")
        print(f"  {Y}Country{W}      {geocoder.description_for_number(p, 'en')} (+{p.country_code})")
        print(f"  {Y}Carrier{W}      {carrier.name_for_number(p, 'en') or '-'}")
        print(f"  {Y}Type{W}         {types.get(phonenumbers.number_type(p), 'Unknown')}")
        print(f"  {Y}Timezone{W}     {', '.join(timezone.time_zones_for_number(p))}")
        print()


main()
''')

tool("OSINT", "EmailCheck", r'''
import re
import dns.resolver

RX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
DISPOSABLE = {"mailinator.com", "10minutemail.com", "guerrillamail.com", "tempmail.com", "yopmail.com",
              "trashmail.com", "temp-mail.org", "getnada.com", "sharklasers.com", "dispostable.com"}


def main():
    banner("Email Check", "Format, mail server (MX) and disposable-domain check")
    while True:
        e = ask("Email ('exit' to quit)")
        if e.lower() in ("exit", "q"):
            break
        print()
        if not RX.match(e):
            err("Invalid format")
            print()
            continue
        ok("Format looks valid")
        dom = e.split("@")[1].lower()
        try:
            mx = sorted(resolver().resolve(dom, "MX"), key=lambda r: r.preference)
            ok("Domain accepts mail:")
            for r in mx[:5]:
                print(f"    {r.preference:3}  {r.exchange.to_text()}")
        except Exception:
            err("No mail server (MX) found for this domain")
        if dom in DISPOSABLE:
            err("Disposable / temporary email domain")
        print()


main()
''')

# ============================================================== WIFI AND NETWORK
tool("WIFI AND NETWORK", "MyNetworkInfo", r'''
import socket
import requests


def local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "-"


def main():
    banner("My Network Info")
    print(f"  {Y}Local IP{W}     {local_ip()}")
    try:
        j = requests.get("http://ip-api.com/json/?fields=query,isp,country,city", timeout=8).json()
        print(f"  {Y}Public IP{W}    {j.get('query')}")
        print(f"  {Y}ISP{W}          {j.get('isp')}")
        print(f"  {Y}Location{W}     {j.get('city')}, {j.get('country')}")
    except Exception:
        err("Public IP: no internet?")
    gp = shutil.which("getprop") or "/system/bin/getprop"
    dns = subprocess.run([gp, "net.dns1"], capture_output=True, text=True).stdout.strip() if os.path.exists(gp) else ""
    print(f"  {Y}DNS{W}          {dns or '-'}")
    print(f"\n{C}Interfaces:{W}")
    ipb = shutil.which("ip") or "/system/bin/ip"
    out = subprocess.run([ipb, "-brief", "addr"], capture_output=True, text=True).stdout if os.path.exists(ipb) else ""
    print("\n".join("  " + l for l in out.splitlines() if l.strip()) or "  -")
    print()
    ask("Press Enter to exit")


main()
''')

tool("WIFI AND NETWORK", "SpeedTest", r'''
# m7l-requires: speedtest-cli
def main():
    banner("Internet Speed Test", "Download / upload / ping")
    print()
    subprocess.call(["speedtest-cli", "--secure", "--simple"])
    print()
    ask("Press Enter to exit")


main()
''')

tool("WIFI AND NETWORK", "PingTrace", r'''
# m7l-requires: traceroute
def main():
    banner("Ping & Traceroute")
    while True:
        h = ask("Host / IP ('exit' to quit)")
        if h.lower() in ("exit", "q"):
            break
        if not h:
            continue
        print(f"\n{Y}[1]{W} Ping   {Y}[2]{W} Traceroute   {Y}[3]{W} Both")
        c = ask("Choose")
        print()
        if c in ("1", "3", ""):
            subprocess.call(["ping", "-c", "6", h])
            print()
        if c in ("2", "3"):
            subprocess.call(["traceroute", "-m", "20", h])
            print()


main()
''')

tool("WIFI AND NETWORK", "LANScanner", r'''
# m7l-requires: nmap
import socket
import ipaddress


def local_net():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    ip = s.getsockname()[0]
    s.close()
    return str(ipaddress.ip_network(ip + "/24", strict=False))


def main():
    banner("LAN Scanner", "Lists devices on YOUR Wi-Fi network")
    try:
        net = local_net()
    except Exception:
        err("Not connected to a network")
        return
    info(f"Your network: {net}")
    custom = ask("Network to scan (Enter = this one)")
    net = custom or net
    print()
    subprocess.call(["nmap", "-sn", "-T4", net])
    print()
    info("Only scan networks you own or have permission to test.")
    ask("Press Enter to exit")


main()
''')

tool("WIFI AND NETWORK", "PortChecker", r'''
import socket
from concurrent.futures import ThreadPoolExecutor

COMMON = {21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS", 80: "HTTP", 110: "POP3", 139: "NetBIOS",
          143: "IMAP", 443: "HTTPS", 445: "SMB", 554: "RTSP", 3306: "MySQL", 3389: "RDP", 5000: "UPnP/Dev",
          5432: "PostgreSQL", 5900: "VNC", 8000: "HTTP-alt", 8080: "HTTP-proxy", 8443: "HTTPS-alt", 8888: "HTTP-alt"}


def probe(host, port):
    try:
        with socket.create_connection((host, port), timeout=1.5):
            return port, True
    except Exception:
        return port, False


def main():
    banner("Port Checker", "Checks which common ports are open on a host")
    info("Use it on your own router / devices / servers.\n")
    while True:
        h = ask("Host / IP ('exit' to quit)")
        if h.lower() in ("exit", "q"):
            break
        if not h:
            continue
        extra = ask("Extra ports, comma separated (Enter = common only)")
        ports = dict(COMMON)
        for p in extra.split(","):
            if p.strip().isdigit():
                ports[int(p)] = "custom"
        print()
        with ThreadPoolExecutor(max_workers=30) as ex:
            res = sorted(ex.map(lambda p: probe(h, p), ports))
        opened = [p for p, o in res if o]
        for p in opened:
            print(f"  {G}OPEN{W}   {p:5}  {ports[p]}")
        print()
        ok(f"{len(opened)} open / {len(ports)} checked")
        print()


main()
''')

# ============================================================== OTHER
tool("OTHER", "VideoConverter", r'''
# m7l-requires: ffmpeg
import glob

VIDEO = (".mp4", ".mkv", ".mov", ".avi", ".webm", ".3gp", ".flv", ".m4v")


def pick(folder):
    files = sorted(f for f in os.listdir(folder) if f.lower().endswith(VIDEO + (".mp3", ".m4a", ".wav", ".aac", ".ogg")))
    if not files:
        return None
    for i, f in enumerate(files, 1):
        print(f"  {Y}[{i}]{W} {f}")
    c = ask("File number (or full path)")
    if c.isdigit() and 1 <= int(c) <= len(files):
        return os.path.join(folder, files[int(c) - 1])
    return c if os.path.isfile(c) else None


def main():
    banner("Video Converter (ffmpeg)", "Tip: press 📁 → 'Use here' to work inside your videos folder")
    folder = out_dir()
    info(f"Folder: {folder}\n")
    src = pick(folder)
    if not src:
        err("No media files here. Choose another folder with the 📁 button, or type a full path.")
        p = ask("Full path to a file (Enter to exit)")
        if not p or not os.path.isfile(p):
            return
        src = p
    name, _ = os.path.splitext(src)
    print(f"\n{Y}[1]{W} Convert to MP4\n{Y}[2]{W} Extract audio MP3\n{Y}[3]{W} Compress video (smaller size)\n"
          f"{Y}[4]{W} Resize to 720p\n{Y}[5]{W} Convert to GIF (first 10 s)\n{Y}[6]{W} Cut a part")
    c = ask("Choose")
    if c == "1":
        cmd = ["ffmpeg", "-y", "-i", src, "-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac", name + "_m7l.mp4"]
    elif c == "2":
        cmd = ["ffmpeg", "-y", "-i", src, "-vn", "-c:a", "libmp3lame", "-q:a", "2", name + ".mp3"]
    elif c == "3":
        cmd = ["ffmpeg", "-y", "-i", src, "-c:v", "libx264", "-preset", "veryfast", "-crf", "30", "-c:a", "aac", "-b:a", "96k", name + "_small.mp4"]
    elif c == "4":
        cmd = ["ffmpeg", "-y", "-i", src, "-vf", "scale=-2:720", "-c:v", "libx264", "-preset", "veryfast", "-c:a", "copy", name + "_720p.mp4"]
    elif c == "5":
        cmd = ["ffmpeg", "-y", "-t", "10", "-i", src, "-vf", "fps=12,scale=480:-1:flags=lanczos", name + ".gif"]
    elif c == "6":
        s = ask("Start (e.g. 00:00:05)")
        e = ask("End   (e.g. 00:00:20)")
        cmd = ["ffmpeg", "-y", "-i", src, "-ss", s, "-to", e, "-c", "copy", name + "_cut" + os.path.splitext(src)[1]]
    else:
        return
    print()
    r = subprocess.call(cmd)
    print()
    ok("Done — saved next to the original file") if r == 0 else err("ffmpeg failed")


main()
''')

tool("OTHER", "ImageTool", r'''
from PIL import Image

IMG = (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif", ".heic")


def main():
    banner("Image Tool", "Convert / resize / compress images")
    folder = out_dir()
    info(f"Folder: {folder}\n")
    files = sorted(f for f in os.listdir(folder) if f.lower().endswith(IMG))
    if not files:
        err("No images here. Use the 📁 button → 'Use here' on your pictures folder.")
        return
    for i, f in enumerate(files, 1):
        print(f"  {Y}[{i}]{W} {f}")
    print(f"  {Y}[A]{W} All images")
    c = ask("Choose")
    chosen = files if c.lower() == "a" else ([files[int(c) - 1]] if c.isdigit() and 1 <= int(c) <= len(files) else [])
    if not chosen:
        return
    print(f"\n{Y}[1]{W} Convert to JPG\n{Y}[2]{W} Convert to PNG\n{Y}[3]{W} Convert to WEBP\n{Y}[4]{W} Resize (width)\n{Y}[5]{W} Compress JPG")
    op = ask("Choose")
    width = int(ask("New width in px") or "1080") if op == "4" else None
    quality = int(ask("Quality 10-95 (Enter = 70)") or "70") if op == "5" else 90
    for f in chosen:
        src = os.path.join(folder, f)
        name = os.path.splitext(src)[0]
        try:
            im = Image.open(src)
            if op in ("1", "5"):
                im.convert("RGB").save(name + ("_small" if op == "5" else "") + ".jpg", quality=quality, optimize=True)
            elif op == "2":
                im.save(name + ".png")
            elif op == "3":
                im.save(name + ".webp", quality=85)
            elif op == "4":
                h = int(im.height * width / im.width)
                im.resize((width, h), Image.LANCZOS).save(name + f"_{width}w" + os.path.splitext(src)[1])
            ok(f)
        except Exception as e:
            err(f"{f}: {e}")


main()
''')

tool("OTHER", "QRCodeMaker", r'''
import qrcode
import PIL  # needed for PNG output


def main():
    banner("QR Code Maker", "Text / link / Wi-Fi → QR image")
    print(f"{Y}[1]{W} Text or link\n{Y}[2]{W} Wi-Fi login")
    c = ask("Choose")
    if c == "2":
        ssid = ask("Wi-Fi name")
        pw = ask("Password")
        data = f"WIFI:T:WPA;S:{ssid};P:{pw};;"
        fname = "wifi_" + "".join(ch for ch in ssid if ch.isalnum())[:20]
    else:
        data = ask("Text / link")
        fname = "qr_" + "".join(ch for ch in data if ch.isalnum())[:20]
    if not data:
        return
    q = qrcode.QRCode(border=1)
    q.add_data(data)
    q.make(fit=True)
    print()
    q.print_ascii(invert=True)
    path = os.path.join(out_dir(), (fname or "qr") + ".png")
    q.make_image(fill_color="black", back_color="white").save(path)
    print()
    ok(f"Saved → {path}")


main()
''')

tool("OTHER", "PasswordGenerator", r'''
import secrets
import string
import math


def strength(pw):
    pool = sum(len(s) for s in (string.ascii_lowercase, string.ascii_uppercase, string.digits, string.punctuation)
               if any(ch in s for ch in pw))
    bits = len(pw) * math.log2(pool or 1)
    return bits, ("Weak" if bits < 50 else "Good" if bits < 80 else "Strong" if bits < 110 else "Very strong")


def main():
    banner("Password Generator", "Cryptographically secure passwords")
    n = ask("Length (Enter = 16)")
    n = int(n) if n.isdigit() and 4 <= int(n) <= 256 else 16
    sym = ask("Include symbols? (Y/n)").lower() != "n"
    count = ask("How many (Enter = 5)")
    count = int(count) if count.isdigit() else 5
    chars = string.ascii_letters + string.digits + ("!@#$%^&*()-_=+[]{}?" if sym else "")
    print()
    for _ in range(count):
        while True:
            pw = "".join(secrets.choice(chars) for _ in range(n))
            if any(c.islower() for c in pw) and any(c.isupper() for c in pw) and any(c.isdigit() for c in pw):
                break
        bits, label = strength(pw)
        print(f"  {G}{pw}{W}   {C}{label} ({bits:.0f} bits){W}")
    print()


main()
''')

tool("OTHER", "FileHasher", r'''
import hashlib


def hashes(path):
    hs = {n: hashlib.new(n) for n in ("md5", "sha1", "sha256")}
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            for h in hs.values():
                h.update(chunk)
    return {n: h.hexdigest() for n, h in hs.items()}


def main():
    banner("File Hasher", "MD5 / SHA1 / SHA256 — verify downloads")
    folder = out_dir()
    files = sorted(f for f in os.listdir(folder) if os.path.isfile(os.path.join(folder, f)))
    for i, f in enumerate(files[:60], 1):
        print(f"  {Y}[{i}]{W} {f}")
    c = ask("File number or full path")
    path = os.path.join(folder, files[int(c) - 1]) if c.isdigit() and 1 <= int(c) <= len(files) else c
    if not os.path.isfile(path):
        err("File not found")
        return
    print()
    res = hashes(path)
    for n, v in res.items():
        print(f"  {Y}{n.upper():7}{W} {v}")
    exp = ask("\nPaste expected hash to compare (Enter to skip)").lower()
    if exp:
        ok("MATCH") if exp in res.values() else err("DOES NOT MATCH")


main()
''')

tool("OTHER", "SystemInfo", r'''
def prop(k):
    gp = shutil.which("getprop") or "/system/bin/getprop"
    try:
        return subprocess.run([gp, k], capture_output=True, text=True).stdout.strip()
    except Exception:
        return "-"


def main():
    banner("System Info")
    rows = [("Brand", prop("ro.product.brand")), ("Model", prop("ro.product.model")),
            ("Device", prop("ro.product.device")), ("Android", prop("ro.build.version.release")),
            ("SDK", prop("ro.build.version.sdk")), ("Security patch", prop("ro.build.version.security_patch")),
            ("CPU ABI", prop("ro.product.cpu.abi")), ("Kernel", os.uname().release),
            ("Hardware", prop("ro.hardware"))]
    for k, v in rows:
        print(f"  {Y}{k:15}{W} {v}")
    try:
        mem = dict(l.split(":", 1) for l in open("/proc/meminfo").read().splitlines() if ":" in l)
        tot = int(mem["MemTotal"].split()[0]) // 1024
        av = int(mem["MemAvailable"].split()[0]) // 1024
        print(f"  {Y}{'RAM':15}{W} {av} MB free / {tot} MB")
    except Exception:
        pass
    print(f"  {Y}{'CPU cores':15}{W} {os.cpu_count()}")
    for label, p in (("Termux storage", os.path.expanduser("~")), ("Phone storage", "/sdcard")):
        try:
            t, u, f = shutil.disk_usage(p)
            print(f"  {Y}{label:15}{W} {f // 2**30} GB free / {t // 2**30} GB")
        except Exception:
            pass
    print()
    ask("Press Enter to exit")


main()
''')

# ============================================================== TOOLS OTHER
tool("TOOLS OTHER", "Weather", r'''
import requests


def main():
    banner("Weather", "Live forecast (wttr.in)")
    while True:
        city = ask("City (Enter = my location, 'exit' to quit)")
        if city.lower() in ("exit", "q"):
            break
        try:
            r = requests.get(f"https://wttr.in/{city.replace(' ', '+')}", params={"m": "", "F": ""},
                             headers={"User-Agent": "curl/8"}, timeout=15)
            print(r.text)
        except Exception as e:
            err(f"Failed: {e}")


main()
''')

tool("TOOLS OTHER", "CurrencyConverter", r'''
import requests


def main():
    banner("Currency Converter", "Live exchange rates")
    try:
        rates = requests.get("https://open.er-api.com/v6/latest/USD", timeout=12).json()["rates"]
    except Exception as e:
        err(f"Could not load rates: {e}")
        return
    info("Examples: USD OMR SAR AED KWD EUR GBP EGP\n")
    while True:
        q = ask("Amount FROM TO, e.g. 100 USD OMR ('exit' to quit)").upper().split()
        if q and q[0] in ("EXIT", "Q"):
            break
        if len(q) != 3:
            err("Format: 100 USD OMR")
            continue
        try:
            amt = float(q[0])
            res = amt / rates[q[1]] * rates[q[2]]
            print(f"  {G}{amt:,.2f} {q[1]} = {res:,.3f} {q[2]}{W}\n")
        except KeyError:
            err("Unknown currency code")
        except ValueError:
            err("Amount must be a number")


main()
''')

tool("TOOLS OTHER", "EncoderDecoder", r'''
import base64
import urllib.parse
import hashlib
import codecs


def main():
    banner("Encoder / Decoder", "Base64, URL, Hex, ROT13, hashes")
    ops = [("Base64 encode", lambda s: base64.b64encode(s.encode()).decode()),
           ("Base64 decode", lambda s: base64.b64decode(s + "=" * (-len(s) % 4)).decode(errors="replace")),
           ("URL encode", urllib.parse.quote),
           ("URL decode", urllib.parse.unquote),
           ("Text → Hex", lambda s: s.encode().hex()),
           ("Hex → Text", lambda s: bytes.fromhex(s).decode(errors="replace")),
           ("ROT13", lambda s: codecs.encode(s, "rot13")),
           ("MD5 / SHA256 of text", lambda s: f"MD5    {hashlib.md5(s.encode()).hexdigest()}\n  SHA256 {hashlib.sha256(s.encode()).hexdigest()}")]
    while True:
        print()
        for i, (n, _) in enumerate(ops, 1):
            print(f"  {Y}[{i}]{W} {n}")
        print(f"  {Y}[0]{W} Exit")
        c = ask("Choose")
        if c in ("0", "exit", "q"):
            break
        if not c.isdigit() or not 1 <= int(c) <= len(ops):
            continue
        s = ask("Input")
        try:
            print(f"\n  {G}{ops[int(c) - 1][1](s)}{W}")
        except Exception as e:
            err(str(e))


main()
''')

tool("TOOLS OTHER", "FolderBackup", r'''
import time


def main():
    banner("Folder Backup", "Zip any folder into Download/M7L TERMUX/Backups")
    default = os.getcwd()
    src = ask(f"Folder to back up (Enter = {default})") or default
    src = os.path.expanduser(src)
    if not os.path.isdir(src):
        err("Folder not found")
        return
    dest = os.path.join(out_dir() if os.path.abspath(out_dir()) != os.path.abspath(src) else os.path.expanduser("~"), "Backups")
    os.makedirs(dest, exist_ok=True)
    name = os.path.basename(os.path.abspath(src)) or "root"
    stamp = time.strftime("%Y%m%d-%H%M%S")
    base = os.path.join(dest, f"{name}_{stamp}")
    info("Compressing...")
    path = shutil.make_archive(base, "zip", src)
    ok(f"Backup saved → {path}  ({os.path.getsize(path) / 2**20:.1f} MB)")


main()
''')


# ============================================================== OSINT (new)
tool("OSINT", "MetadataExtractor", r'''
import exifread
from PIL import Image

IMG = (".jpg", ".jpeg", ".png", ".tiff", ".heic", ".webp")


def to_deg(v):
    d, m, s_ = [float(x.num) / float(x.den or 1) for x in v.values]
    return d + m / 60 + s_ / 3600


def main():
    banner("Metadata Extractor", "Camera, date, GPS location hidden inside photos")
    folder = out_dir()
    files = sorted(f for f in os.listdir(folder) if f.lower().endswith(IMG))
    info(f"Folder: {folder}  (use 📁 → 'Use here' for another folder)\n")
    for i, f in enumerate(files[:80], 1):
        print(f"  {Y}[{i}]{W} {f}")
    c = ask("Photo number or full path")
    path = os.path.join(folder, files[int(c) - 1]) if c.isdigit() and 1 <= int(c) <= len(files) else c
    if not os.path.isfile(path):
        err("File not found")
        return
    with open(path, "rb") as fh:
        tags = exifread.process_file(fh, details=False)
    print()
    if not tags:
        err("No metadata found (many apps strip it when sharing)")
    keys = ["Image Make", "Image Model", "EXIF DateTimeOriginal", "Image Software", "EXIF LensModel",
            "EXIF ExposureTime", "EXIF FNumber", "EXIF ISOSpeedRatings", "EXIF FocalLength", "Image Artist",
            "EXIF ExifImageWidth", "EXIF ExifImageLength"]
    for k in keys:
        if k in tags:
            print(f"  {Y}{k.split(' ', 1)[1]:20}{W} {tags[k]}")
    try:
        lat = to_deg(tags["GPS GPSLatitude"]) * (-1 if str(tags.get("GPS GPSLatitudeRef")) == "S" else 1)
        lon = to_deg(tags["GPS GPSLongitude"]) * (-1 if str(tags.get("GPS GPSLongitudeRef")) == "W" else 1)
        print(f"\n  {R}{BOLD}GPS location found!{W}")
        print(f"  {Y}{'Coordinates':20}{W} {lat:.6f}, {lon:.6f}")
        print(f"  {Y}{'Google Maps':20}{W} https://maps.google.com/?q={lat:.6f},{lon:.6f}")
    except Exception:
        info("No GPS data in this photo")
    try:
        im = Image.open(path)
        print(f"\n  {Y}{'Size':20}{W} {im.width}x{im.height}  {im.format}")
    except Exception:
        pass
    print()
    if ask("Make a copy WITHOUT metadata? (y/n)").lower() == "y":
        im = Image.open(path)
        clean = Image.new(im.mode, im.size)
        clean.putdata(list(im.getdata()))
        out = os.path.splitext(path)[0] + "_clean" + os.path.splitext(path)[1]
        clean.save(out)
        ok(f"Saved → {out}")


main()
''')

tool("OSINT", "SubdomainFinder", r'''
import socket
import requests
from concurrent.futures import ThreadPoolExecutor


def resolve(h):
    try:
        return h, socket.gethostbyname(h)
    except Exception:
        return h, None


def main():
    banner("Subdomain Finder", "Passive search in public certificate logs (crt.sh)")
    d = ask("Domain, e.g. example.com").lower().replace("https://", "").replace("http://", "").strip("/")
    if not d:
        return
    info("Searching certificate transparency logs...")
    subs = set()
    try:
        data = requests.get("https://crt.sh/", params={"q": "%." + d, "output": "json"}, timeout=40).json()
        for row in data:
            for n in row.get("name_value", "").split("\n"):
                n = n.strip().lower().lstrip("*.")
                if n.endswith(d):
                    subs.add(n)
    except Exception as e:
        err(f"crt.sh: {e}")
    try:
        txt = requests.get(f"https://api.hackertarget.com/hostsearch/?q={d}", timeout=20).text
        for line in txt.splitlines():
            h = line.split(",")[0].strip().lower()
            if h.endswith(d):
                subs.add(h)
    except Exception:
        pass
    if not subs:
        err("Nothing found")
        return
    info(f"{len(subs)} names found, checking which are alive...\n")
    alive = []
    with ThreadPoolExecutor(max_workers=25) as ex:
        for h, ip in ex.map(resolve, sorted(subs)):
            if ip:
                alive.append(f"{h}  {ip}")
                print(f"  {G}[+]{W} {h:45} {C}{ip}{W}")
    print()
    ok(f"{len(alive)} alive / {len(subs)} total")
    p = os.path.join(out_dir(), f"subdomains_{d}.txt")
    open(p, "w").write("\n".join(sorted(subs)) + "\n")
    ok(f"Full list saved → {p}")


main()
''')

tool("OSINT", "WaybackLookup", r'''
import requests


def main():
    banner("Wayback Machine Lookup", "Old versions of a website (archive.org)")
    while True:
        u = ask("Website / URL ('exit' to quit)")
        if u.lower() in ("exit", "q"):
            break
        if not u:
            continue
        try:
            rows = requests.get("https://web.archive.org/cdx/search/cdx",
                                params={"url": u, "output": "json", "fl": "timestamp,original,statuscode",
                                        "collapse": "timestamp:6", "limit": "500"}, timeout=40).json()
        except Exception as e:
            err(f"Failed: {e}")
            continue
        rows = rows[1:] if rows else []
        if not rows:
            err("No snapshots")
            continue
        first, last = rows[0][0], rows[-1][0]
        fmt = lambda t: f"{t[:4]}-{t[4:6]}-{t[6:8]}"
        ok(f"{len(rows)} monthly snapshots   first: {fmt(first)}   last: {fmt(last)}")
        for t, orig, code in rows[-15:]:
            print(f"  {Y}{fmt(t)}{W}  https://web.archive.org/web/{t}/{orig}")
        if ask("\nList archived URLs of this site? (y/n)").lower() == "y":
            dom = u.replace("https://", "").replace("http://", "").split("/")[0]
            urls = requests.get("https://web.archive.org/cdx/search/cdx",
                                params={"url": dom + "/*", "fl": "original", "collapse": "urlkey", "limit": "3000"},
                                timeout=60).text.split()
            p = os.path.join(out_dir(), f"wayback_{dom}.txt")
            open(p, "w").write("\n".join(urls) + "\n")
            ok(f"{len(urls)} URLs saved → {p}")
        print()


main()
''')

tool("OSINT", "DNSLookup", r'''
import socket
import dns.reversename


def main():
    banner("DNS Lookup", "Forward + reverse DNS, all record types")
    while True:
        q = ask("Domain or IP ('exit' to quit)")
        if q.lower() in ("exit", "q"):
            break
        if not q:
            continue
        r = resolver()
        try:
            socket.inet_aton(q)
            is_ip = True
        except OSError:
            is_ip = False
        print()
        if is_ip:
            try:
                for a in r.resolve(dns.reversename.from_address(q), "PTR"):
                    ok(f"PTR  {a.to_text()}")
            except Exception:
                err("No reverse DNS (PTR) record")
        else:
            for rt in ("A", "AAAA", "CNAME", "MX", "NS", "TXT", "SOA", "CAA", "SRV"):
                try:
                    for a in r.resolve(q, rt):
                        print(f"  {Y}{rt:6}{W} {a.to_text()[:120]}")
                except Exception:
                    pass
            try:
                for a in r.resolve("_dmarc." + q, "TXT"):
                    print(f"  {Y}DMARC {W} {a.to_text()[:120]}")
            except Exception:
                pass
        print()


main()
''')

tool("OSINT", "WhoisLookup", r'''
import whois


def main():
    banner("WHOIS Lookup", "Owner / registrar / dates of a domain")
    while True:
        d = ask("Domain ('exit' to quit)")
        if d.lower() in ("exit", "q"):
            break
        if not d:
            continue
        try:
            w = whois.whois(d)
        except Exception as e:
            err(str(e))
            continue
        print()
        for k in ("domain_name", "registrar", "creation_date", "expiration_date", "updated_date", "name_servers",
                  "status", "org", "country", "state", "city", "emails", "dnssec"):
            v = w.get(k)
            if v:
                if isinstance(v, (list, tuple)):
                    v = ", ".join(str(x) for x in list(dict.fromkeys(v))[:6])
                print(f"  {Y}{k.replace('_', ' ').title():16}{W} {v}")
        print()


main()
''')

tool("OSINT", "SSLCertInfo", r'''
import ssl
import socket
from datetime import datetime


def main():
    banner("SSL Certificate Info", "Issuer, expiry, and all names in a site's certificate")
    while True:
        h = ask("Domain ('exit' to quit)").replace("https://", "").split("/")[0]
        if h.lower() in ("exit", "q"):
            break
        if not h:
            continue
        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((h, 443), timeout=10) as sock:
                with ctx.wrap_socket(sock, server_hostname=h) as ss:
                    c = ss.getpeercert()
                    proto = ss.version()
        except Exception as e:
            err(str(e))
            continue
        get = lambda part: ", ".join(f"{k}={v}" for t in c.get(part, ()) for k, v in t)
        exp = datetime.strptime(c["notAfter"], "%b %d %H:%M:%S %Y %Z")
        days = (exp - datetime.utcnow()).days
        print()
        print(f"  {Y}Subject{W}   {get('subject')}")
        print(f"  {Y}Issuer{W}    {get('issuer')}")
        print(f"  {Y}Valid{W}     {c['notBefore']}  →  {c['notAfter']}")
        print(f"  {Y}Expires in{W} {(G if days > 20 else R)}{days} days{W}")
        print(f"  {Y}Protocol{W}  {proto}")
        sans = [v for k, v in c.get("subjectAltName", ())]
        print(f"  {Y}Names ({len(sans)}){W}")
        for n in sans[:40]:
            print(f"     {n}")
        print()


main()
''')

tool("OSINT", "WebsiteTechDetect", r'''
import re
import requests

SIGS = {
    "WordPress": [r"wp-content", r"wp-includes"], "Joomla": [r"/media/jui/", r"Joomla!"], "Drupal": [r"Drupal", r"/sites/default/"],
    "Shopify": [r"cdn\.shopify\.com"], "Wix": [r"static\.wixstatic\.com"], "Squarespace": [r"squarespace"],
    "Magento": [r"Mage\.Cookies", r"/static/version"], "Ghost": [r"ghost-(?:url|api)"], "Blogger": [r"blogger\.com"],
    "React": [r"react(?:\.production)?\.min\.js", r"data-reactroot", r"__NEXT_DATA__"], "Next.js": [r"__NEXT_DATA__", r"/_next/"],
    "Vue.js": [r"vue(?:\.min)?\.js", r"data-v-[0-9a-f]{8}"], "Nuxt": [r"__NUXT__"], "Angular": [r"ng-version", r"angular(?:\.min)?\.js"],
    "Svelte": [r"svelte-[a-z0-9]{6}"], "jQuery": [r"jquery[.-]"], "Bootstrap": [r"bootstrap(?:\.min)?\.(?:css|js)"],
    "Tailwind": [r"tailwind"], "Laravel": [r"laravel_session", r"XSRF-TOKEN"], "Django": [r"csrfmiddlewaretoken", r"__admin_media_prefix__"],
    "Google Analytics": [r"googletagmanager\.com|google-analytics\.com"], "Facebook Pixel": [r"connect\.facebook\.net"],
    "Cloudflare": [r"cdnjs\.cloudflare\.com|cf-ray"], "reCAPTCHA": [r"recaptcha"], "Font Awesome": [r"font-?awesome"],
}


def main():
    banner("Website Tech Detector", "What a website is built with")
    while True:
        u = ask("URL ('exit' to quit)")
        if u.lower() in ("exit", "q"):
            break
        if not u:
            continue
        if not u.startswith("http"):
            u = "https://" + u
        try:
            r = requests.get(u, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        except Exception as e:
            err(str(e))
            continue
        html = r.text[:600000]
        blob = html + " " + " ".join(f"{k}: {v}" for k, v in r.headers.items()) + " " + " ".join(r.cookies.keys())
        print(f"\n  {Y}Status{W} {r.status_code}   {Y}Final{W} {r.url}")
        for h in ("Server", "X-Powered-By", "Via", "X-Generator", "CF-RAY"):
            if h in r.headers:
                print(f"  {Y}{h}{W}: {r.headers[h]}")
        m = re.search(r'<meta[^>]+name=["\']generator["\'][^>]+content=["\']([^"\']+)', html, re.I)
        if m:
            print(f"  {Y}Generator{W}: {m.group(1)}")
        found = [name for name, pats in SIGS.items() if any(re.search(p, blob, re.I) for p in pats)]
        print(f"\n  {C}Detected:{W} " + (", ".join(found) if found else "nothing obvious"))
        print()


main()
''')

tool("OSINT", "LinkExtractor", r'''
import re
import requests
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup

SOCIAL = ("facebook.com", "instagram.com", "x.com", "twitter.com", "tiktok.com", "youtube.com", "linkedin.com",
          "t.me", "wa.me", "github.com", "snapchat.com", "pinterest.com", "threads.net")


def main():
    banner("Link & Contact Extractor", "Emails, phones, social profiles and links on a web page")
    u = ask("Page URL")
    if not u:
        return
    if not u.startswith("http"):
        u = "https://" + u
    try:
        r = requests.get(u, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
    except Exception as e:
        err(str(e))
        return
    soup = BeautifulSoup(r.text, "html.parser")
    text = soup.get_text(" ")
    links = sorted({urljoin(r.url, a["href"]) for a in soup.find_all("a", href=True) if not a["href"].startswith("#")})
    emails = sorted(set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", r.text)))
    phones = sorted(set(m.strip() for m in re.findall(r"\+?\d[\d\s().-]{7,}\d", text) if sum(ch.isdigit() for ch in m) >= 8))
    social = [l for l in links if any(s in urlparse(l).netloc for s in SOCIAL)]
    host = urlparse(r.url).netloc
    external = [l for l in links if urlparse(l).netloc and urlparse(l).netloc != host]
    print(f"\n{C}Title:{W} {soup.title.string.strip() if soup.title and soup.title.string else '-'}")
    for label, items in (("Emails", emails), ("Phones", phones[:30]), ("Social profiles", social)):
        print(f"\n{C}{label} ({len(items)}):{W}")
        for i in items:
            print(f"  {G}{i}{W}")
    print(f"\n{C}Links:{W} {len(links)} total, {len(external)} external")
    p = os.path.join(out_dir(), f"links_{host}.txt")
    open(p, "w").write("\n".join(["# emails"] + emails + ["", "# phones"] + phones + ["", "# social"] + social + ["", "# links"] + links) + "\n")
    ok(f"Saved → {p}")


main()
''')

tool("OSINT", "URLExpander", r'''
import requests


def main():
    banner("URL Expander", "See where a short / suspicious link really goes (without opening it)")
    while True:
        u = ask("Short link ('exit' to quit)")
        if u.lower() in ("exit", "q"):
            break
        if not u:
            continue
        if not u.startswith("http"):
            u = "http://" + u
        try:
            r = requests.head(u, allow_redirects=True, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
            chain = [h.url for h in r.history] + [r.url]
        except Exception as e:
            err(str(e))
            continue
        print()
        for i, step in enumerate(chain):
            print(f"  {Y}{i}{W} {step}")
        ok(f"Final destination: {chain[-1]}")
        print()


main()
''')

tool("OSINT", "PasswordLeakCheck", r'''
import hashlib
import getpass
import requests


def main():
    banner("Password Leak Check", "Is a password in known data breaches? (Have I Been Pwned)")
    info("Your password never leaves the phone: only the first 5 characters of its SHA-1 hash are sent.\n")
    while True:
        try:
            pw = getpass.getpass(f"{M}➜ Password to check (hidden, Enter to quit): {W}")
        except (EOFError, KeyboardInterrupt):
            break
        if not pw:
            break
        h = hashlib.sha1(pw.encode()).hexdigest().upper()
        try:
            r = requests.get("https://api.pwnedpasswords.com/range/" + h[:5], timeout=15, headers={"Add-Padding": "true"})
        except Exception as e:
            err(str(e))
            continue
        count = 0
        for line in r.text.splitlines():
            suf, _, n = line.partition(":")
            if suf == h[5:]:
                count = int(n)
                break
        if count:
            err(f"FOUND in {count:,} leaks — do not use this password!")
        else:
            ok("Not found in known leaks")
        print()


main()
''')

tool("OSINT", "MACLookup", r'''
import requests


def main():
    banner("MAC Address Lookup", "Which company made a device (from its MAC address)")
    while True:
        m = ask("MAC address, e.g. 3C:5A:B4:12:34:56 ('exit' to quit)")
        if m.lower() in ("exit", "q"):
            break
        if not m:
            continue
        try:
            r = requests.get("https://api.macvendors.com/" + m.strip(), timeout=10)
            ok(r.text) if r.status_code == 200 else err("Vendor not found")
        except Exception as e:
            err(str(e))
        print()


main()
''')

tool("OSINT", "GitHubUserInfo", r'''
import requests


def main():
    banner("GitHub User Info", "Public profile, repos, activity")
    while True:
        u = ask("GitHub username ('exit' to quit)")
        if u.lower() in ("exit", "q"):
            break
        if not u:
            continue
        r = requests.get(f"https://api.github.com/users/{u}", timeout=15)
        if r.status_code != 200:
            err("User not found (or rate-limited)")
            continue
        j = r.json()
        print()
        for k in ("name", "login", "bio", "company", "location", "blog", "email", "twitter_username",
                  "public_repos", "followers", "following", "created_at", "updated_at"):
            if j.get(k) not in (None, ""):
                print(f"  {Y}{k.replace('_', ' ').title():17}{W} {j[k]}")
        repos = requests.get(f"https://api.github.com/users/{u}/repos", params={"sort": "updated", "per_page": 10}, timeout=15).json()
        if isinstance(repos, list) and repos:
            print(f"\n  {C}Recent repos:{W}")
            for rp in repos:
                print(f"   ★{rp.get('stargazers_count', 0):<5} {rp.get('name')}  {Y}{rp.get('language') or ''}{W}")
        print()


main()
''')

tool("OSINT", "ReverseImageSearch", r'''
from urllib.parse import quote


def main():
    banner("Reverse Image Search", "Find where a picture appears online")
    u = ask("Image URL (public link to the picture)")
    if not u:
        return
    q = quote(u, safe="")
    engines = {
        "Google Lens": f"https://lens.google.com/uploadbyurl?url={q}",
        "Bing Visual": f"https://www.bing.com/images/search?view=detailv2&iss=sbi&q=imgurl:{q}",
        "Yandex": f"https://yandex.com/images/search?rpt=imageview&url={q}",
        "TinEye": f"https://tineye.com/search?url={q}",
    }
    print()
    for name, link in engines.items():
        print(f"  {Y}{name:12}{W} {link}")
    print()
    if ask("Open Google Lens now? (y/n)").lower() == "y":
        subprocess.call(["termux-open-url", engines["Google Lens"]])


main()
''')

tool("OSINT", "DorkBuilder", r'''
from urllib.parse import quote_plus

DORKS = [
    ("Files (pdf/doc/xls)", 'site:{t} (ext:pdf OR ext:doc OR ext:docx OR ext:xls OR ext:xlsx OR ext:ppt)'),
    ("Login / admin pages", 'site:{t} (inurl:login OR inurl:admin OR inurl:signin OR intitle:"login")'),
    ("Exposed directories", 'site:{t} intitle:"index of"'),
    ("Config / log files", 'site:{t} (ext:env OR ext:log OR ext:conf OR ext:ini OR ext:sql)'),
    ("Subdomains", 'site:*.{t} -site:www.{t}'),
    ("Pastebin mentions", 'site:pastebin.com "{t}"'),
    ("GitHub mentions", 'site:github.com "{t}"'),
    ("Social profiles", '"{t}" (site:linkedin.com OR site:facebook.com OR site:instagram.com OR site:x.com)'),
    ("Emails", '"@{t}" -site:{t}'),
]


def main():
    banner("Google Dork Builder", "Ready-made search queries for a domain or name")
    t = ask("Domain or name")
    if not t:
        return
    print()
    lines = []
    for label, d in DORKS:
        q = d.format(t=t)
        url = "https://www.google.com/search?q=" + quote_plus(q)
        print(f"  {Y}{label}{W}\n    {q}\n    {C}{url}{W}\n")
        lines.append(f"{label}\n{q}\n{url}\n")
    p = os.path.join(out_dir(), f"dorks_{''.join(ch for ch in t if ch.isalnum() or ch in '.-')}.txt")
    open(p, "w").write("\n".join(lines))
    ok(f"Saved → {p}")


main()
''')

# ============================================================== WIFI AND NETWORK (new)
tool("WIFI AND NETWORK", "HeadersSecurityCheck", r'''
import requests

CHECKS = [
    ("Strict-Transport-Security", "Forces HTTPS"), ("Content-Security-Policy", "Blocks injected scripts"),
    ("X-Frame-Options", "Stops click-jacking"), ("X-Content-Type-Options", "Stops MIME sniffing"),
    ("Referrer-Policy", "Limits leaked URLs"), ("Permissions-Policy", "Limits camera/mic/geo access"),
]


def main():
    banner("Security Headers Check", "Grades a website's HTTP security headers")
    while True:
        u = ask("Your website URL ('exit' to quit)")
        if u.lower() in ("exit", "q"):
            break
        if not u:
            continue
        if not u.startswith("http"):
            u = "https://" + u
        try:
            r = requests.get(u, timeout=15, allow_redirects=True)
        except Exception as e:
            err(str(e))
            continue
        score = 0
        print()
        for h, why in CHECKS:
            if h in r.headers:
                score += 1
                print(f"  {G}✔ {h}{W}")
            else:
                print(f"  {R}✖ {h}{W}  {Y}({why}){W}")
        for leak in ("Server", "X-Powered-By"):
            if leak in r.headers:
                print(f"  {Y}! {leak} reveals: {r.headers[leak]}{W}")
        grade = "A" if score >= 6 else "B" if score >= 4 else "C" if score >= 3 else "D" if score >= 1 else "F"
        print(f"\n  {C}Grade: {BOLD}{grade}{W}  ({score}/{len(CHECKS)})\n")


main()
''')

tool("WIFI AND NETWORK", "WebsiteStatus", r'''
import time
import requests


def main():
    banner("Website Status", "Is a site up? response time, redirects, status code")
    while True:
        u = ask("URL ('exit' to quit)")
        if u.lower() in ("exit", "q"):
            break
        if not u:
            continue
        if not u.startswith("http"):
            u = "https://" + u
        try:
            t = time.time()
            r = requests.get(u, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
            ms = (time.time() - t) * 1000
            col = G if r.status_code < 400 else R
            print(f"\n  {col}{BOLD}{r.status_code} {r.reason}{W}   {ms:.0f} ms   {len(r.content) / 1024:.1f} KB")
            for h in r.history:
                print(f"  {Y}↪ {h.status_code}{W} {h.url}")
            print(f"  {Y}Final{W} {r.url}\n")
        except Exception as e:
            err(f"DOWN / unreachable: {e}\n")


main()
''')


# (TOOL STORE removed: its catalog now lives in assets/myterm/catalog.json, made by gen_catalog.py,
#  and every tool appears directly inside its category in the app.)

# ------------------------------------------------------------------ write
count = 0
for (cat, name), (body, readme) in TOOLS.items():
    d = os.path.join(ROOT, cat, name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "main.py"), "w", encoding="utf-8") as f:
        f.write(PRELUDE.format(name=name) + "\n" + body)
    count += 1
print(f"wrote {count} tools")
for cat in sorted({c for c, _ in TOOLS}):
    print(" ", cat + ":", ", ".join(n for c, n in TOOLS if c == cat))
