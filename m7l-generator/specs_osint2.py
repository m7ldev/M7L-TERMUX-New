# OSINT part 2: more public-data lookups (no API keys), merged into suites in suites.py
O = "OSINT"

# ---------------------------------------------------------------- profiles / gaming
pyfn(O, "SteamProfile", "Steam public profile", "Steam custom name or 17-digit ID", r'''
def run(s):
    u = f"https://steamcommunity.com/profiles/{s}?xml=1" if s.isdigit() and len(s) == 17 else f"https://steamcommunity.com/id/{urllib.parse.quote(s)}?xml=1"
    x = fetch(u)
    if "<error>" in x:
        err("Profile not found"); return
    g = lambda t: (re.search(rf"<{t}>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</{t}>", x, re.S) or [None, ""])[1].strip()
    for label, t in (("Name", "steamID"), ("Steam ID", "steamID64"), ("Online", "onlineState"), ("Member since", "memberSince"), ("Location", "location"),
                     ("Real name", "realname"), ("Summary", "summary"), ("VAC banned", "vacBanned"), ("Privacy", "privacyState"), ("Avatar", "avatarFull")):
        v = re.sub(r"<[^>]+>", " ", g(t)).strip()
        if v:
            kv(label, short(v, 90))
    kv("Profile", u.split("?")[0])
''')
api(O, "RobloxUser", "Roblox user", "https://users.roblox.com/v1/users/search?keyword={q}&limit=10", "Roblox username",
    items="data", item_fields=[("Name", "name"), ("Display name", "displayName"), ("ID", "id"), ("Verified badge", "hasVerifiedBadge")])
api(O, "MinecraftPlayer", "Minecraft player (Mojang)", "https://api.mojang.com/users/profiles/minecraft/{q}", "Minecraft username",
    fields=[("Name", "name"), ("UUID", "id")], sub="Skin: https://mc-heads.net/body/<name>")
api(O, "DuolingoUser", "Duolingo public profile", "https://www.duolingo.com/2017-06-30/users?username={q}&fields=users%7Bname,username,streak,totalXp,creationDate,courses,learningLanguage,hasPlus%7D",
    "Duolingo username", items="users", item_fields=[("Username", "username"), ("Name", "name"), ("Streak days", "streak"), ("Total XP", "totalXp"),
    ("Learning", "learningLanguage"), ("Created (unix)", "creationDate"), ("Plus", "hasPlus")])
api(O, "DevToUser", "DEV.to developer profile", "https://dev.to/api/users/by_username?url={q}", "DEV.to username",
    fields=[("Name", "name"), ("Username", "username"), ("Summary", "summary"), ("Location", "location"), ("Website", "website_url"),
            ("GitHub", "github_username"), ("Twitter", "twitter_username"), ("Joined", "joined_at")])
api(O, "CodebergUser", "Codeberg / Gitea user", "https://codeberg.org/api/v1/users/{q}", "Codeberg username",
    fields=[("Login", "login"), ("Full name", "full_name"), ("Email (public)", "email"), ("Location", "location"), ("Website", "website"),
            ("Description", "description"), ("Followers", "followers_count"), ("Created", "created")])

# ---------------------------------------------------------------- GitHub deep
pyfn(O, "GitHubEmails", "Emails a GitHub user used in public commits", "GitHub username", r'''
def run(s):
    seen = {}
    try:
        ev = jget(f"https://api.github.com/users/{urllib.parse.quote(s)}/events/public?per_page=100")
    except urllib.error.HTTPError as e:
        err("User not found" if e.code == 404 else f"GitHub: HTTP {e.code} (limit 60 requests / hour)"); return
    for e in ev if isinstance(ev, list) else []:
        for c in (e.get("payload") or {}).get("commits") or []:
            a = c.get("author") or {}
            if a.get("email"):
                seen.setdefault(a["email"], set()).add(a.get("name", ""))
    if not seen:
        info("No emails in recent public commits – checking repositories ...")
        for r in (jget(f"https://api.github.com/users/{urllib.parse.quote(s)}/repos?per_page=10&sort=pushed") or [])[:6]:
            if r.get("fork"):
                continue
            try:
                for c in jget(f"https://api.github.com/repos/{r['full_name']}/commits?per_page=20&author={urllib.parse.quote(s)}"):
                    a = (c.get("commit") or {}).get("author") or {}
                    if a.get("email"):
                        seen.setdefault(a["email"], set()).add(a.get("name", ""))
            except Exception:
                pass
    if not seen:
        err("No public commit emails found"); return
    for e, names in seen.items():
        tag = f"{Y}(hidden by GitHub){W}" if e.endswith("noreply.github.com") else ""
        print(f"  {G}{e}{W}  {C}{', '.join(n for n in names if n)}{W} {tag}")
''')
pyfn(O, "GitHubKeys", "Public SSH / GPG keys of a GitHub user", "GitHub username", r'''
def run(s):
    k = fetch(f"https://github.com/{urllib.parse.quote(s)}.keys").strip()
    print(f"  {BOLD}SSH keys{W}")
    for line in k.splitlines() or ["(none)"]:
        print("   " + short(line, 100))
    g = fetch(f"https://github.com/{urllib.parse.quote(s)}.gpg")
    ids = re.findall(r"BEGIN PGP PUBLIC KEY", g)
    kv("GPG keys", len(ids))
    if ids:
        info("GPG keys can show real names and emails: open github.com/<user>.gpg")
''')

# ---------------------------------------------------------------- email & people
pyfn(O, "EmailBreach", "Was this email in a data breach? (XposedOrNot)", "Email address", r'''
def run(s):
    try:
        d = jget("https://api.xposedornot.com/v1/check-email/" + urllib.parse.quote(s.strip()))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            ok("Not found in known breaches"); return
        raise
    b = (d.get("breaches") or [[]])[0]
    if not b:
        ok("Not found in known breaches"); return
    err(f"Found in {len(b)} breach(es)")
    for x in b:
        print(f"   {R}•{W} {x}")
    try:
        a = jget("https://api.xposedornot.com/v1/breach-analytics?email=" + urllib.parse.quote(s.strip()))
        det = (a.get("ExposedBreaches") or {}).get("breaches_details") or []
        for x in det[:15]:
            print(f"\n  {BOLD}{x.get('breach')}{W}  {C}{x.get('xposed_date', '')}{W}")
            print(f"   {Y}Leaked data{W}: {short(x.get('xposed_data', ''), 100)}")
    except Exception:
        pass
''', sub="Free public service, only breach names are shown – never passwords")
pyfn(O, "EmailPermutator", "Guess a person's work email (name + company domain)", "First name", r'''
def run(s):
    last = ask("Last name").strip().lower()
    dom = ask("Company domain (e.g. company.com)").strip().lower()
    f = s.strip().lower()
    if not (f and dom):
        return
    l = last
    pats = [f"{f}", f"{f}.{l}", f"{f}{l}", f"{f[0]}{l}", f"{f[0]}.{l}", f"{f}_{l}", f"{l}.{f}", f"{l}{f}", f"{l}", f"{f}{l[:1]}", f"{f[0]}{l[:1]}", f"{f}-{l}"]
    pats = [p for p in dict.fromkeys(pats) if p and not p.endswith((".", "_", "-"))]
    try:
        mx = [a["data"] for a in jget(f"https://dns.google/resolve?name={dom}&type=MX").get("Answer", [])]
    except Exception:
        mx = []
    kv("Mail server", ", ".join(mx[:2]) or "none (domain can't receive mail)")
    print()
    for p in pats:
        e = f"{p}@{dom}"
        h = hashlib.md5(e.encode()).hexdigest()
        try:
            urllib.request.urlopen(urllib.request.Request(f"https://www.gravatar.com/avatar/{h}?d=404", headers={"User-Agent": UA}), timeout=8)
            g = f"{G}✔ has Gravatar (exists){W}"
        except Exception:
            g = ""
        print(f"  {e:<42} {g}")
    info("Tip: send nothing – check the address in ContactOSINT → Email check")
''')
api(O, "WikiSummary", "Wikipedia summary of a person / place / company", "https://en.wikipedia.org/api/rest_v1/page/summary/{q}", "Name (English)",
    transform="q.strip().replace(' ', '_')", fields=[("Title", "title"), ("Description", "description"), ("Summary", "extract"), ("Link", "content_urls.desktop.page"),
    ("Picture", "originalimage.source"), ("Coordinates", "coordinates")])
api(O, "WikiSummaryAR", "Wikipedia Arabic summary (ويكيبيديا)", "https://ar.wikipedia.org/api/rest_v1/page/summary/{q}", "الاسم بالعربي",
    transform="q.strip().replace(' ', '_')", fields=[("Title", "title"), ("Description", "description"), ("Summary", "extract"), ("Link", "content_urls.desktop.page")])
api(O, "ORCIDSearch", "Researchers search (ORCID)", "https://pub.orcid.org/v3.0/expanded-search/?rows=15&q={q}", "Name or keyword",
    headers={"Accept": "application/json"}, items="expanded-result", item_fields=[("Name", "given-names"), ("Family name", "family-names"), ("ORCID", "orcid-id"),
    ("Institutions", "institution-name"), ("Emails", "email")])
api(O, "ArchiveSearch", "Internet Archive search (books, videos, old sites)", "https://archive.org/advancedsearch.php?q={q}&fl[]=identifier&fl[]=title&fl[]=creator&fl[]=year&fl[]=mediatype&rows=20&output=json",
    "Search words", items="response.docs", item_fields=[("Title", "title"), ("Creator", "creator"), ("Year", "year"), ("Type", "mediatype"), ("ID (archive.org/details/…)", "identifier")])

# ---------------------------------------------------------------- IP intel
pyfn(O, "IPGeoCompare", "IP location from 3 sources side by side", "IP address (Enter = mine)", r'''
SRC = [("ipwho.is", "https://ipwho.is/{q}", ("country", "region", "city", "connection.isp", "connection.org")),
       ("ipapi.co", "https://ipapi.co/{q}/json/", ("country_name", "region", "city", "org", "asn")),
       ("freeipapi", "https://freeipapi.com/api/json/{q}", ("countryName", "regionName", "cityName", "ipVersion", "timeZone"))]


def run(s):
    for name, url, keys in SRC:
        try:
            d = jget(url.format(q=s.strip()))
            kv(name, " | ".join(str(dig(d, k) or "-") for k in keys))
        except Exception as e:
            kv(name, f"{R}{e}{W}")
    info("If the cities differ a lot the IP may be a VPN, mobile network or cloud server")
''', allow_empty=True)
pyfn(O, "IPProxyDetect", "Is this IP a VPN / proxy / hosting / mobile?", "IP address (Enter = mine)", r'''
def run(s):
    d = jget(f"http://ip-api.com/json/{s.strip()}?fields=status,message,country,city,isp,org,as,mobile,proxy,hosting,query")
    if d.get("status") != "success":
        err(d.get("message", "failed")); return
    for k in ("query", "country", "city", "isp", "org", "as"):
        kv(k.upper() if k in ("as",) else k.capitalize(), d.get(k))
    for k, label in (("proxy", "VPN / proxy / Tor"), ("hosting", "Hosting / data center"), ("mobile", "Mobile network")):
        kv(label, f"{R}YES{W}" if d.get(k) else f"{G}no{W}")
''', allow_empty=True)

# ---------------------------------------------------------------- web / domain deep
pyfn(O, "SiteCrawlerContacts", "Crawl a website (30 pages) for emails, phones & social accounts", "Website URL", r'''
SOC = ("facebook.com", "instagram.com", "twitter.com", "x.com", "linkedin.com", "youtube.com", "tiktok.com", "t.me", "github.com", "snapchat.com", "wa.me", "pinterest.com", "threads.net")


def run(s):
    start = s if s.startswith("http") else "https://" + s
    host = urllib.parse.urlparse(start).netloc
    todo, done = [start], set()
    emails, phones, socials = {}, set(), set()
    while todo and len(done) < 30:
        u = todo.pop(0)
        if u in done:
            continue
        done.add(u)
        try:
            h = fetch(u, timeout=12)
        except Exception:
            continue
        print(f"  {C}[{len(done):>2}]{W} {short(u, 80)}")
        for e in re.findall(r"[\w.+-]+@[\w-]+\.[a-z]{2,}(?:\.[a-z]{2,})?", h, re.I):
            if not e.lower().endswith((".png", ".jpg", ".webp", ".svg", ".gif")):
                emails.setdefault(e.lower(), u)
        phones |= {re.sub(r"[^\d+]", "", t) for t in re.findall(r'tel:([+\d\s().-]{7,})', h)}
        for l in re.findall(r'href=["\']([^"\'#]+)', h):
            full = urllib.parse.urljoin(u, l)
            if any(x in full for x in SOC):
                socials.add(full.split("?")[0])
            elif urllib.parse.urlparse(full).netloc == host and not re.search(r"\.(jpg|png|gif|pdf|zip|css|js|svg|webp|mp4)$", full, re.I) and full not in done:
                todo.append(full.split("#")[0])
    print()
    ok(f"{len(done)} pages")
    for title, data in (("Emails", [f"{e}  {C}← {short(p, 50)}{W}" for e, p in emails.items()]), ("Phones", sorted(phones)), ("Social accounts", sorted(socials))):
        print(f"\n  {BOLD}{title} ({len(data)}){W}")
        for d in data:
            print(f"   {G}{d}{W}")
''')
pyfn(O, "SubdomainBrute", "Find subdomains by trying common names (DNS)", "Domain (e.g. example.com)", r'''
WORDS = ("www mail webmail smtp pop imap ftp vpn remote api dev test staging beta app apps admin portal secure login m mobile shop store blog news cdn static "
         "img images media files docs wiki support help status monitor git gitlab jenkins ci jira confluence intranet internal ns1 ns2 dns mx autodiscover "
         "cpanel whm webdisk server cloud office owa exchange sso auth id accounts pay billing crm erp hr sandbox demo old new v1 v2 assets download "
         "forum community chat meet video stream live tv radio map maps gw gateway proxy firewall router db sql mysql backup").split()


def run(s):
    dom = s.strip().lower().removeprefix("https://").removeprefix("http://").split("/")[0]
    try:
        wild = jget(f"https://dns.google/resolve?name=m7l-nope-{random.randint(1000, 9999)}.{dom}&type=A").get("Answer")
    except Exception:
        wild = None
    if wild:
        info("Wildcard DNS: every name answers – results may be false")
    from concurrent.futures import ThreadPoolExecutor

    def one(w):
        try:
            a = jget(f"https://dns.google/resolve?name={w}.{dom}&type=A", timeout=8).get("Answer") or []
            return w, [x["data"] for x in a if x.get("type") in (1, 5)]
        except Exception:
            return w, []
    found = 0
    with ThreadPoolExecutor(12) as ex:
        for w, ips in ex.map(one, WORDS):
            if ips:
                found += 1
                print(f"  {G}{w}.{dom:<34}{W} {', '.join(ips[:3])}")
    (ok if found else err)(f"{found} subdomains found from {len(WORDS)} common names")
''')
pyfn(O, "CommonCrawlURLs", "Old URLs of a site from Common Crawl", "Domain (e.g. example.com)", r'''
def run(s):
    dom = s.strip().removeprefix("https://").removeprefix("http://").split("/")[0]
    idx = jget("https://index.commoncrawl.org/collinfo.json")[0]["cdx-api"]
    info("Index: " + idx.split("/")[-1])
    t = fetch(f"{idx}?url={urllib.parse.quote('*.' + dom)}&output=json&limit=300&fl=url,status,mime", timeout=60)
    urls = []
    for line in t.splitlines():
        try:
            d = json.loads(line)
            urls.append(f"{d.get('status', ''):>3}  {d.get('url')}")
        except Exception:
            pass
    for u in urls[:120]:
        print("  " + short(u, 110))
    ok(f"{len(urls)} URLs")
''')

# ---------------------------------------------------------------- files / threats / crypto
pyfn(O, "DocMetadata", "Hidden info inside documents (PDF, Word, Excel, PowerPoint)", "File path", r'''
def run(s):
    p = os.path.expanduser(s.strip().strip("'\""))
    if not os.path.isfile(p):
        err("File not found"); return
    kv("File", os.path.basename(p))
    kv("Size", f"{os.path.getsize(p) / 1024:.0f} KB")
    if p.lower().endswith(".pdf"):
        b = open(p, "rb").read()
        for k in ("Title", "Author", "Creator", "Producer", "Subject", "Keywords", "CreationDate", "ModDate", "Company"):
            m = re.search(rb"/" + k.encode() + rb"\s*\((.*?)\)", b, re.S) or re.search(rb"/" + k.encode() + rb"\s*<([0-9A-Fa-f]+)>", b)
            if m:
                v = m.group(1)
                try:
                    v = bytes.fromhex(v.decode()) if re.fullmatch(rb"[0-9A-Fa-f]+", v) else v
                    v = v.decode("utf-16", "ignore") if v[:2] in (b"\xfe\xff", b"\xff\xfe") else v.decode("utf-8") if not re.search(rb"[\x80-\xff]", v) else v.decode("latin-1")
                except Exception:
                    v = str(v)
                kv(k, short(v.replace("\x00", ""), 90))
        for k in (b"xmp:CreatorTool", b"pdf:Producer", b"dc:creator"):
            m = re.search(k + rb"[^>]*>(?:<[^>]+>)*([^<]{2,120})<", b)
            if m:
                kv(k.decode(), m.group(1).decode("utf-8", "ignore"))
        kv("Pages (approx)", len(re.findall(rb"/Type\s*/Page[^s]", b)))
        return
    import zipfile
    try:
        z = zipfile.ZipFile(p)
    except Exception:
        err("Not a PDF / Office file"); return
    for part in ("docProps/core.xml", "docProps/app.xml", "meta.xml"):
        if part in z.namelist():
            x = z.read(part).decode("utf-8", "ignore")
            for tag, val in re.findall(r"<(?:\w+:)?(\w+)[^>]*>([^<]{1,200})</", x):
                if tag.lower() not in ("vt", "lpstr", "i4", "variant"):
                    kv(tag, short(val, 90))
    media_ = [n for n in z.namelist() if "/media/" in n or n.startswith("Pictures/")]
    kv("Pictures inside", len(media_))
''', sub="Author names, software, dates and company often stay inside documents")
pyfn(O, "HashLookup", "Is this file known? (hash lookup – CIRCL)", "MD5 / SHA1 / SHA256 hash or file path", r'''
def run(s):
    p = os.path.expanduser(s.strip().strip("'\""))
    if os.path.isfile(p):
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        kv("SHA256", h)
    else:
        h = s.strip().lower()
    kind = {32: "md5", 40: "sha1", 64: "sha256"}.get(len(h))
    if not kind:
        err("Need an MD5, SHA1 or SHA256 hash"); return
    try:
        d = jget(f"https://hashlookup.circl.lu/lookup/{kind}/{h}")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            info("Unknown hash (not in the known-files database – not good or bad)"); return
        raise
    for k in ("FileName", "FileSize", "ProductCode", "OpSystemCode", "source", "KnownMalicious", "hashlookup:trust", "mimetype"):
        if d.get(k) not in (None, ""):
            kv(k, short(d[k], 90))
    ok("Known file")
''')
pyfn(O, "CryptoAddressDetect", "Which crypto is this address? (BTC, ETH, TRX, LTC, DOGE, XMR, SOL ...)", "Wallet address", r'''
PAT = [("Bitcoin (legacy)", r"^1[1-9A-HJ-NP-Za-km-z]{25,34}$", "https://mempool.space/address/"), ("Bitcoin (P2SH)", r"^3[1-9A-HJ-NP-Za-km-z]{25,34}$", "https://mempool.space/address/"),
       ("Bitcoin (bech32)", r"^bc1[02-9ac-hj-np-z]{11,71}$", "https://mempool.space/address/"), ("Ethereum / BSC / Polygon (EVM)", r"^0x[0-9a-fA-F]{40}$", "https://etherscan.io/address/"),
       ("Tron (TRX / USDT-TRC20)", r"^T[1-9A-HJ-NP-Za-km-z]{33}$", "https://tronscan.org/#/address/"), ("Litecoin", r"^(L|M)[1-9A-HJ-NP-Za-km-z]{26,33}$|^ltc1[02-9ac-hj-np-z]{11,71}$", "https://blockchair.com/litecoin/address/"),
       ("Dogecoin", r"^D[5-9A-HJ-NP-U][1-9A-HJ-NP-Za-km-z]{32}$", "https://blockchair.com/dogecoin/address/"), ("Monero", r"^[48][0-9AB][1-9A-HJ-NP-Za-km-z]{93}$", ""),
       ("Ripple (XRP)", r"^r[1-9A-HJ-NP-Za-km-z]{24,34}$", "https://xrpscan.com/account/"), ("Solana", r"^[1-9A-HJ-NP-Za-km-z]{32,44}$", "https://solscan.io/account/"),
       ("TON", r"^(EQ|UQ)[A-Za-z0-9_-]{46}$", "https://tonviewer.com/"), ("Cardano", r"^addr1[0-9a-z]{50,120}$", "https://cardanoscan.io/address/")]


def run(s):
    a = s.strip()
    hits = [(n, l) for n, r, l in PAT if re.match(r, a)]
    if not hits:
        err("Not a known address format"); return
    for n, l in hits:
        kv(n, (l + a) if l else "private chain – no public explorer")
    if a.startswith("0x"):
        try:
            d = jget(f"https://api.blockchair.com/ethereum/dashboards/address/{a.lower()}")
            ad = d["data"][a.lower()]["address"]
            kv("ETH balance", f"{int(ad.get('balance') or 0) / 1e18:.6f} ETH")
            kv("Transactions", ad.get("transaction_count"))
            kv("First seen", ad.get("first_seen_receiving"))
        except Exception:
            pass
''', sub="Solana also matches many random strings – check the explorer link")
