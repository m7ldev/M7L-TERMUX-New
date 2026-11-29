# OSINT: public-source research on domains, organisations, public accounts, packages, places
O = "OSINT"

api(O, "GitHubRepoInfo", "GitHub repository info", "https://api.github.com/repos/{q}", "owner/repo", quote=False,
    fields=[("Name", "full_name"), ("Description", "description"), ("Stars", "stargazers_count"), ("Forks", "forks_count"), ("Open issues", "open_issues_count"), ("Language", "language"),
            ("License", "license.name"), ("Created", "created_at"), ("Last push", "pushed_at"), ("Topics", "topics"), ("Homepage", "homepage"), ("Archived", "archived"), ("Clone", "clone_url")])
api(O, "GitHubSearch", "GitHub repository search", "https://api.github.com/search/repositories?per_page=20&sort=stars&q={q}", "Keywords (e.g. osint language:python)",
    items="items", item_fields=[("Repo", "full_name"), ("Stars", "stargazers_count"), ("Language", "language"), ("Description", "description"), ("URL", "html_url")])
api(O, "GitHubUserRepos", "Repositories of a GitHub user", "https://api.github.com/users/{q}/repos?per_page=100&sort=updated", "GitHub username",
    items="", item_fields=[("Repo", "name"), ("Stars", "stargazers_count"), ("Language", "language"), ("Fork", "fork"), ("Updated", "pushed_at"), ("Description", "description")], limit=100)
api(O, "GitHubOrgInfo", "GitHub organisation", "https://api.github.com/orgs/{q}", "Organisation name",
    fields=[("Name", "name"), ("Login", "login"), ("Description", "description"), ("Blog", "blog"), ("Location", "location"), ("Email", "email"), ("Public repos", "public_repos"), ("Followers", "followers"), ("Created", "created_at"), ("Twitter", "twitter_username")])
api(O, "GitLabUser", "GitLab public user", "https://gitlab.com/api/v4/users?username={q}", "GitLab username",
    items="", item_fields=[("Name", "name"), ("Username", "username"), ("State", "state"), ("Profile", "web_url"), ("Avatar", "avatar_url")])
api(O, "RedditUser", "Reddit public profile", "https://www.reddit.com/user/{q}/about.json", "Reddit username",
    fields=[("Name", "data.name"), ("Created (unix)", "data.created_utc"), ("Link karma", "data.link_karma"), ("Comment karma", "data.comment_karma"), ("Verified", "data.verified"), ("Employee", "data.is_employee"), ("Profile bio", "data.subreddit.public_description")])
api(O, "SubredditInfo", "Subreddit info", "https://www.reddit.com/r/{q}/about.json", "Subreddit name",
    fields=[("Title", "data.title"), ("Subscribers", "data.subscribers"), ("Active now", "data.active_user_count"), ("Created (unix)", "data.created_utc"), ("NSFW", "data.over18"), ("Description", "data.public_description")])
api(O, "RedditSearch", "Reddit post search", "https://www.reddit.com/search.json?limit=20&sort=relevance&q={q}", "Search words",
    items="data.children", item_fields=[("Title", "data.title"), ("Subreddit", "data.subreddit"), ("Score", "data.score"), ("Comments", "data.num_comments"), ("Link", "data.url")])
api(O, "HackerNewsUser", "Hacker News user", "https://hacker-news.firebaseio.com/v0/user/{q}.json", "HN username",
    fields=[("ID", "id"), ("Karma", "karma"), ("Created (unix)", "created"), ("About", "about"), ("Submissions", "submitted")])
api(O, "HackerNewsSearch", "Hacker News search", "https://hn.algolia.com/api/v1/search?hitsPerPage=20&query={q}", "Search words",
    items="hits", item_fields=[("Title", "title"), ("Points", "points"), ("Author", "author"), ("Date", "created_at"), ("URL", "url")])
api(O, "KeybaseLookup", "Keybase identity proofs", "https://keybase.io/_/api/1.0/user/lookup.json?usernames={q}", "Keybase username",
    fields=[("Name", "them.0.profile.full_name"), ("Bio", "them.0.profile.bio"), ("Location", "them.0.profile.location")], items="them.0.proofs_summary.all",
    item_fields=[("Service", "proof_type"), ("Account", "nametag"), ("URL", "service_url")])
api(O, "GravatarProfile", "Gravatar public profile from email", "https://en.gravatar.com/{q}.json", "Email address", quote=False,
    transform="hashlib.md5(q.strip().lower().encode()).hexdigest()", fields=[("Display name", "entry.0.displayName"), ("Username", "entry.0.preferredUsername"), ("Location", "entry.0.currentLocation"),
    ("About", "entry.0.aboutMe"), ("Profile", "entry.0.profileUrl"), ("Photo", "entry.0.thumbnailUrl"), ("Accounts", "entry.0.accounts")], sub="Only shows what the owner made public")
api(O, "BlueskyProfile", "Bluesky profile", "https://public.api.bsky.app/xrpc/app.bsky.actor.getProfile?actor={q}", "Handle (e.g. name.bsky.social)",
    fields=[("Name", "displayName"), ("Handle", "handle"), ("DID", "did"), ("Followers", "followersCount"), ("Following", "followsCount"), ("Posts", "postsCount"), ("Created", "createdAt"), ("Bio", "description")])
tool(O, "MastodonLookup", r'''
def run(q):
    q = q.lstrip("@")
    if "@" not in q:
        err("Use user@instance (e.g. Gargron@mastodon.social)"); return
    user, inst = q.split("@", 1)
    d = jget(f"https://{inst}/api/v1/accounts/lookup?acct={urllib.parse.quote(user)}")
    for lab, k in (("Name", "display_name"), ("Account", "acct"), ("Followers", "followers_count"), ("Following", "following_count"), ("Posts", "statuses_count"),
                   ("Created", "created_at"), ("Last post", "last_status_at"), ("Bot", "bot"), ("URL", "url"), ("Bio", "note")):
        kv(lab, short(d.get(k, "-"), 90))
    for f in d.get("fields", []):
        kv("  " + f.get("name", ""), short(f.get("value", ""), 80))


def main():
    banner("Mastodon / Fediverse lookup")
    loop("user@instance", run)


main()
''')
pyfn(O, "TelegramChannel", "Telegram public channel preview", "Channel username (without @)", r'''
def run(s):
    h = fetch("https://t.me/s/" + s.strip().lstrip("@"))
    g = lambda p: (re.search(p, h, re.S) or [None, None])[1]
    kv("Title", short(g(r'tgme_channel_info_header_title[^>]*>(?:<span[^>]*>)?(.*?)<') or "-"))
    kv("Description", short(g(r'tgme_channel_info_description[^>]*>(.*?)</div>') or "-", 200))
    for m in re.finditer(r'counter_value">([^<]+)</span>\s*<span class="counter_type">([^<]+)', h):
        kv(m.group(2), m.group(1))
    posts = re.findall(r'tgme_widget_message_text[^>]*>(.*?)</div>', h, re.S)
    for p in posts[-5:]:
        print(f"  {C}•{W} {short(p, 140)}")
''')
api(O, "VideoInfo", "Video / post info via oEmbed", "https://noembed.com/embed?url={q}", "URL (YouTube, Vimeo, X, TikTok, SoundCloud...)",
    fields=[("Title", "title"), ("Author", "author_name"), ("Author URL", "author_url"), ("Provider", "provider_name"), ("Type", "type"), ("Thumbnail", "thumbnail_url"), ("Size", "width")])
api(O, "ChessPlayer", "Chess.com player", "https://api.chess.com/pub/player/{q}", "Chess.com username", transform="q.lower()",
    fields=[("Name", "name"), ("Username", "username"), ("Country", "country"), ("Joined (unix)", "joined"), ("Last online (unix)", "last_online"), ("Title", "title"), ("Followers", "followers"), ("Status", "status")])
api(O, "LichessUser", "Lichess player", "https://lichess.org/api/user/{q}", "Lichess username",
    fields=[("Username", "username"), ("Created (ms)", "createdAt"), ("Seen (ms)", "seenAt"), ("Games", "count.all"), ("Blitz", "perfs.blitz.rating"), ("Rapid", "perfs.rapid.rating"), ("Bullet", "perfs.bullet.rating"), ("Country", "profile.flag"), ("Bio", "profile.bio")])
api(O, "NPMPackage", "npm package info", "https://registry.npmjs.org/{q}/latest", "Package name", quote=False,
    fields=[("Name", "name"), ("Version", "version"), ("Description", "description"), ("License", "license"), ("Author", "author.name"), ("Homepage", "homepage"), ("Repository", "repository.url"), ("Dependencies", "dependencies")])
api(O, "PyPIPackage", "PyPI package info", "https://pypi.org/pypi/{q}/json", "Package name",
    fields=[("Name", "info.name"), ("Version", "info.version"), ("Summary", "info.summary"), ("Author", "info.author"), ("License", "info.license"), ("Requires Python", "info.requires_python"), ("Home", "info.home_page"), ("Project URLs", "info.project_urls")])
api(O, "DockerHubImage", "Docker Hub image", "https://hub.docker.com/v2/repositories/{q}", "image (e.g. library/nginx)", quote=False,
    fields=[("Name", "name"), ("Namespace", "namespace"), ("Description", "description"), ("Stars", "star_count"), ("Pulls", "pull_count"), ("Updated", "last_updated"), ("Official", "is_official")])
api(O, "CratesPackage", "Rust crate info", "https://crates.io/api/v1/crates/{q}", "Crate name",
    fields=[("Name", "crate.name"), ("Version", "crate.max_version"), ("Downloads", "crate.downloads"), ("Description", "crate.description"), ("Repository", "crate.repository"), ("Updated", "crate.updated_at")])
api(O, "CertHistory", "Certificate transparency history", "https://crt.sh/?output=json&q={q}", "Domain", items="", limit=40,
    item_fields=[("Name", "name_value"), ("Issuer", "issuer_name"), ("From", "not_before"), ("Until", "not_after")], sub="Every TLS certificate ever issued for a domain")
pyfn(O, "WaybackTimeline", "Wayback Machine timeline", "Domain or URL", r'''
def run(s):
    rows = jget("https://web.archive.org/cdx/search/cdx?output=json&fl=timestamp&collapse=timestamp:6&url=" + urllib.parse.quote(s))
    years = {}
    for r in rows[1:]:
        years[r[0][:4]] = years.get(r[0][:4], 0) + 1
    if not years:
        err("Never archived"); return
    for y in sorted(years):
        print(f"  {Y}{y}{W} {G}{'█' * years[y]}{W} {years[y]} month(s)")
    kv("First capture", rows[1][0][:8]); kv("Last capture", rows[-1][0][:8])
    print(f"  {C}https://web.archive.org/web/*/{s}{W}")
''')
api(O, "URLScanSearch", "urlscan.io public scans", "https://urlscan.io/api/v1/search/?size=20&q=domain:{q}", "Domain",
    items="results", item_fields=[("URL", "page.url"), ("Date", "task.time"), ("IP", "page.ip"), ("Country", "page.country"), ("Server", "page.server"), ("Screenshot", "screenshot")])
api(O, "ReverseIPLookup", "Sites hosted on the same IP", "https://api.hackertarget.com/reverseiplookup/?q={q}", "IP or domain", text=True, sub="Free tier: ~50 lookups/day")
api(O, "DomainBreaches", "Known data breaches for a domain/company", "https://haveibeenpwned.com/api/v3/breaches?domain={q}", "Domain (e.g. adobe.com)", items="",
    item_fields=[("Name", "Title"), ("Date", "BreachDate"), ("Accounts", "PwnCount"), ("Data leaked", "DataClasses"), ("Verified", "IsVerified")], sub="From Have I Been Pwned (public list)")
api(O, "LatestBreaches", "Recent public data breaches", "https://haveibeenpwned.com/api/v3/latestbreach{q}", "Press Enter", quote=False, transform="''",
    fields=[("Name", "Title"), ("Domain", "Domain"), ("Breach date", "BreachDate"), ("Added", "AddedDate"), ("Accounts", "PwnCount"), ("Data", "DataClasses")])
api(O, "EmailValidator", "Email validator (syntax, MX, disposable)", "https://www.disify.com/api/email/{q}", "Email", quote=False,
    fields=[("Format valid", "format"), ("Domain", "domain"), ("Disposable", "disposable"), ("DNS / MX ok", "dns"), ("Alias", "alias")])
pyfn(O, "EmailHeaderAnalyzer", "Email header analyzer", "Paste headers, then type END on its own line", r'''
def run(first):
    lines = [first]
    while True:
        l = input()
        if l.strip() == "END":
            break
        lines.append(l)
    raw = "\n".join(lines)
    from email.parser import HeaderParser
    h = HeaderParser().parsestr(raw)
    for k in ("From", "Reply-To", "Return-Path", "To", "Subject", "Date", "Message-ID"):
        if h.get(k):
            kv(k, short(h[k], 90))
    auth = h.get("Authentication-Results", "")
    for t in ("spf", "dkim", "dmarc"):
        m = re.search(t + r"=(\w+)", auth)
        if m:
            kv(t.upper(), m.group(1), G if m.group(1) == "pass" else R)
    print(f"\n  {BOLD}Delivery path (oldest first){W}")
    for i, r in enumerate(reversed(h.get_all("Received") or []), 1):
        ips = re.findall(r"\[?(\d{1,3}(?:\.\d{1,3}){3})\]?", r)
        print(f"  {R}{i}.{W} {short(r, 120)}\n     {Y}IPs:{W} {', '.join(dict.fromkeys(ips)) or '-'}")
    fr = re.search(r"@([\w.-]+)", h.get("From", "")); rp = re.search(r"@([\w.-]+)", h.get("Return-Path", ""))
    if fr and rp and fr.group(1).lower() != rp.group(1).lower():
        err(f"From domain ({fr.group(1)}) ≠ Return-Path ({rp.group(1)}) – possible spoofing")
''')
pyfn(O, "HashIdentifier", "Hash type identifier", "Hash string", r'''
T = [(32, r"^[a-f0-9]{32}$", "MD5 / NTLM / MD4"), (40, r"^[a-f0-9]{40}$", "SHA-1 / RIPEMD-160"), (56, r"^[a-f0-9]{56}$", "SHA-224 / SHA3-224"),
     (64, r"^[a-f0-9]{64}$", "SHA-256 / SHA3-256 / BLAKE2s"), (96, r"^[a-f0-9]{96}$", "SHA-384 / SHA3-384"), (128, r"^[a-f0-9]{128}$", "SHA-512 / SHA3-512 / BLAKE2b / Whirlpool"),
     (8, r"^[a-f0-9]{8}$", "CRC32 / Adler-32"), (16, r"^[a-f0-9]{16}$", "MySQL323 / half-MD5")]


def run(s):
    s = s.strip(); low = s.lower(); found = []
    if s.startswith("$2"):
        found.append("bcrypt")
    if s.startswith("$argon2"):
        found.append("Argon2")
    if s.startswith("$6$"):
        found.append("SHA-512 crypt (Linux)")
    if s.startswith("$5$"):
        found.append("SHA-256 crypt")
    if s.startswith("$1$"):
        found.append("MD5 crypt")
    if s.startswith("pbkdf2"):
        found.append("PBKDF2 (Django etc.)")
    if re.match(r"^\*[A-F0-9]{40}$", s):
        found.append("MySQL 4.1+")
    for n, p, name in T:
        if re.match(p, low):
            found.append(name)
    if re.match(r"^[A-Za-z0-9+/]+=*$", s) and len(s) % 4 == 0 and not found:
        found.append("Base64 data (not a hash?)")
    kv("Length", len(s)); kv("Possible types", ", ".join(found) or "unknown", G if found else Y)
''')
api(O, "VINDecoder", "Vehicle VIN decoder", "https://vpic.nhtsa.dot.gov/api/vehicles/decodevinvalues/{q}?format=json", "17-character VIN",
    fields=[("Make", "Results.0.Make"), ("Model", "Results.0.Model"), ("Year", "Results.0.ModelYear"), ("Body", "Results.0.BodyClass"), ("Engine", "Results.0.DisplacementL"), ("Cylinders", "Results.0.EngineCylinders"),
            ("Fuel", "Results.0.FuelTypePrimary"), ("Plant country", "Results.0.PlantCountry"), ("Manufacturer", "Results.0.Manufacturer"), ("Drive", "Results.0.DriveType"), ("Errors", "Results.0.ErrorText")])
api(O, "ISBNLookup", "Book by ISBN", "https://openlibrary.org/isbn/{q}.json", "ISBN", fields=[("Title", "title"), ("Subtitle", "subtitle"), ("Publishers", "publishers"), ("Publish date", "publish_date"), ("Pages", "number_of_pages"), ("Languages", "languages.0.key")])
api(O, "CompanyLEI", "Company registry (GLEIF LEI)", "https://api.gleif.org/api/v1/lei-records?page[size]=10&filter[fulltext]={q}", "Company name",
    items="data", item_fields=[("Name", "attributes.entity.legalName.name"), ("LEI", "attributes.lei"), ("Country", "attributes.entity.legalAddress.country"), ("City", "attributes.entity.legalAddress.city"),
    ("Status", "attributes.entity.status"), ("Legal form", "attributes.entity.legalForm.id"), ("Registered", "attributes.registration.initialRegistrationDate")])
api(O, "GeocodeAddress", "Address → coordinates (OpenStreetMap)", "https://nominatim.openstreetmap.org/search?format=json&limit=8&addressdetails=1&q={q}", "Address / place",
    items="", item_fields=[("Place", "display_name"), ("Lat", "lat"), ("Lon", "lon"), ("Type", "type"), ("Country", "address.country")])
api(O, "ReverseGeocode", "Coordinates → address", "https://nominatim.openstreetmap.org/reverse?format=json&{q}", "lat,lon", quote=False,
    transform="'lat=%s&lon=%s' % tuple(x.strip() for x in q.split(','))", fields=[("Address", "display_name"), ("Road", "address.road"), ("City", "address.city"), ("State", "address.state"), ("Country", "address.country"), ("Postcode", "address.postcode")])
api(O, "CityInfo", "City info (population, timezone, coordinates)", "https://geocoding-api.open-meteo.com/v1/search?count=8&name={q}", "City name",
    items="results", item_fields=[("Name", "name"), ("Country", "country"), ("Region", "admin1"), ("Population", "population"), ("Timezone", "timezone"), ("Lat", "latitude"), ("Lon", "longitude"), ("Elevation", "elevation")])
api(O, "WikidataSearch", "Wikidata entity search", "https://www.wikidata.org/w/api.php?action=wbsearchentities&format=json&language=en&limit=15&search={q}", "Person / org / thing",
    items="search", item_fields=[("Label", "label"), ("ID", "id"), ("Description", "description"), ("URL", "concepturi")])
api(O, "NewsSearch", "Global news search (GDELT)", "https://api.gdeltproject.org/api/v2/doc/doc?mode=artlist&format=json&maxrecords=25&sort=datedesc&query={q}", "Topic / name",
    items="articles", item_fields=[("Title", "title"), ("Source", "domain"), ("Date", "seendate"), ("Language", "language"), ("URL", "url")])
api(O, "BTCAddressLookup", "Bitcoin address (public ledger)", "https://blockstream.info/api/address/{q}", "BTC address",
    fields=[("Address", "address"), ("Received (sat)", "chain_stats.funded_txo_sum"), ("Spent (sat)", "chain_stats.spent_txo_sum"), ("Transactions", "chain_stats.tx_count"), ("Mempool tx", "mempool_stats.tx_count")])
api(O, "BTCTransaction", "Bitcoin transaction", "https://blockstream.info/api/tx/{q}", "Transaction id",
    fields=[("TXID", "txid"), ("Confirmed", "status.confirmed"), ("Block", "status.block_height"), ("Fee (sat)", "fee"), ("Size", "size"), ("Inputs", "vin"), ("Outputs", "vout")])
pyfn(O, "ContactExtractor", "Extract emails, phones & social links from a website", "Website URL", r'''
SOC = ("facebook.com", "instagram.com", "twitter.com", "x.com", "linkedin.com", "youtube.com", "tiktok.com", "t.me", "github.com", "snapchat.com", "wa.me", "pinterest.com")


def run(s):
    u = s if s.startswith("http") else "https://" + s
    pages = [u] + [urllib.parse.urljoin(u, p) for p in ("/contact", "/contact-us", "/about", "/about-us")]
    emails, phones, socials = set(), set(), set()
    for p in pages:
        try:
            h = fetch(p, timeout=15)
        except Exception:
            continue
        emails |= {e for e in re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", h) if not e.endswith((".png", ".jpg", ".webp", ".svg"))}
        phones |= {re.sub(r"[^\d+]", "", t) for t in re.findall(r'tel:([+\d\s().-]{7,})', h)}
        socials |= {l for l in re.findall(r'href=["\'](https?://[^"\']+)', h) if any(x in l for x in SOC)}
    for title, data in (("Emails", emails), ("Phones", phones), ("Social links", socials)):
        print(f"\n  {BOLD}{title} ({len(data)}){W}")
        for d in sorted(data):
            print(f"   {G}{d}{W}")
''')
pyfn(O, "DNSBLCheck", "IP blacklist check (DNSBL)", "IP address (your mail server / IP)", r'''
LISTS = ["bl.spamcop.net", "b.barracudacentral.org", "dnsbl.sorbs.net", "cbl.abuseat.org", "psbl.surriel.com", "dnsbl-1.uceprotect.net", "spam.dnsbl.anonmails.de", "all.s5h.net", "ix.dnsbl.manitu.net", "dnsbl.dronebl.org"]


def run(ip):
    rev = ".".join(reversed(ip.strip().split(".")))
    hits = 0
    for l in LISTS:
        try:
            d = json.loads(fetch(f"https://dns.google/resolve?type=A&name={rev}.{l}"))
            listed = any(a.get("data", "").startswith("127.") for a in d.get("Answer", []) or [])
        except Exception:
            listed = None
        hits += bool(listed)
        print(f"  {Y}{l:<28}{W} {R + 'LISTED' if listed else G + 'clean' if listed is False else C + 'error'}{W}")
    (err if hits else ok)(f"Listed on {hits}/{len(LISTS)} blacklists")
''')
pyfn(O, "TorExitCheck", "Is an IP a Tor exit node?", "IP address", r'''
CACHE = {}


def run(s):
    if "list" not in CACHE:
        info("Downloading the current Tor exit list ...")
        CACHE["list"] = set(fetch("https://check.torproject.org/torbulkexitlist").split())
    kv(s, "TOR EXIT NODE" if s.strip() in CACHE["list"] else "not a Tor exit", R if s.strip() in CACHE["list"] else G)
    kv("Exit nodes known", len(CACHE["list"]))
''')
pyfn(O, "DomainAge", "Domain age", "Domain", r'''
def run(s):
    s = re.sub(r"^https?://", "", s).split("/")[0]
    d = jget("https://rdap.org/domain/" + s)
    ev = {e["eventAction"]: e["eventDate"] for e in d.get("events", [])}
    reg = ev.get("registration")
    if reg:
        t = time.mktime(time.strptime(reg[:10], "%Y-%m-%d"))
        days = (time.time() - t) / 86400
        kv("Registered", reg[:10]); kv("Age", f"{days / 365.25:.1f} years ({days:.0f} days)", R if days < 90 else G)
        if days < 90:
            err("Very new domain – be careful (common for scams/phishing)")
    for k, v in ev.items():
        kv(k, v[:10])
''')
pyfn(O, "TyposquatFinder", "Look-alike domain finder (brand protection)", "Your domain (e.g. mybrand.com)", r'''
def variants(d):
    name, _, tld = d.partition(".")
    out = set()
    for i in range(len(name)):
        out.add(name[:i] + name[i + 1:])
        out.add(name[:i] + name[i] + name[i:])
        if i < len(name) - 1:
            out.add(name[:i] + name[i + 1] + name[i] + name[i + 2:])
    for a, b in (("o", "0"), ("l", "1"), ("i", "1"), ("e", "3"), ("a", "4"), ("s", "5"), ("m", "rn"), ("w", "vv")):
        if a in name:
            out.add(name.replace(a, b, 1))
    out.discard(name)
    doms = {v + "." + tld for v in out if v}
    doms |= {name + "." + t for t in ("com", "net", "org", "co", "info", "io", "app", "xyz", "online", "site") if t != tld}
    return sorted(doms)


def run(s):
    s = re.sub(r"^https?://", "", s).split("/")[0].lower()
    vs = variants(s)
    info(f"Checking {len(vs)} variants ...")
    from concurrent.futures import ThreadPoolExecutor
    def chk(v):
        try:
            return v, socket.gethostbyname(v)
        except Exception:
            return v, None
    live = [(v, ip) for v, ip in ThreadPoolExecutor(24).map(chk, vs) if ip]
    for v, ip in live:
        print(f"  {R}REGISTERED{W} {v:<34} {ip}")
    ok(f"{len(live)} look-alike domains resolve")
''')
pyfn(O, "PhishingURLCheck", "Suspicious URL analyzer (offline heuristics)", "URL", r'''
BAD_TLD = (".zip", ".mov", ".xyz", ".top", ".tk", ".ml", ".ga", ".cf", ".gq", ".click", ".country", ".kim", ".work", ".rest", ".fit")
BRANDS = ("paypal", "apple", "google", "microsoft", "amazon", "facebook", "instagram", "whatsapp", "netflix", "bank", "binance", "steam")


def run(s):
    u = s if "://" in s else "http://" + s
    p = urllib.parse.urlsplit(u); h = (p.hostname or "").lower(); score = 0
    def flag(msg, w):
        nonlocal score
        score += w; print(f"  {R}⚠{W} {msg}")
    if re.match(r"^\d+\.\d+\.\d+\.\d+$", h):
        flag("Uses a raw IP instead of a domain", 3)
    if h.startswith("xn--") or ".xn--" in h:
        flag("Punycode (possible look-alike letters): " + h.encode().decode("idna", "ignore"), 3)
    if "@" in p.netloc:
        flag("Contains @ – the real host is after it", 3)
    if h.count(".") >= 4:
        flag("Many subdomains", 1)
    if h.endswith(BAD_TLD):
        flag("TLD often used for abuse", 1)
    if len(u) > 100:
        flag("Very long URL", 1)
    for b in BRANDS:
        if b in h and not re.search(rf"(^|\.){b}\.(com|net|org|co\.\w+)$", h):
            flag(f"Mentions '{b}' but is not the official domain", 3)
    if p.scheme != "https":
        flag("Not HTTPS", 1)
    if re.search(r"(login|verify|secure|account|update|wallet|confirm)", u, re.I):
        flag("Credential-style keywords", 1)
    print()
    (err if score >= 4 else info if score else ok)(f"Risk score {score} → {'HIGH' if score >= 4 else 'medium' if score else 'low'}")
''')
pyfn(O, "HomoglyphDetector", "Unicode look-alike detector", "Text / domain / username", r'''
import unicodedata


def run(s):
    bad = 0
    for ch in s:
        if ord(ch) > 127:
            bad += 1
            print(f"  {R}{ch}{W}  U+{ord(ch):04X}  {unicodedata.name(ch, '?')}")
    kv("ASCII-only", "yes" if not bad else f"NO – {bad} non-ASCII chars", G if not bad else R)
    kv("Normalized (NFKC)", unicodedata.normalize("NFKC", s))
    try:
        kv("Punycode", s.encode("idna").decode())
    except Exception:
        pass
''')
pyfn(O, "SearchEngineLinks", "Search everywhere links", "Search query", r'''
E = {"Google": "https://www.google.com/search?q=", "Bing": "https://www.bing.com/search?q=", "DuckDuckGo": "https://duckduckgo.com/?q=", "Yandex": "https://yandex.com/search/?text=",
     "Brave": "https://search.brave.com/search?q=", "Startpage": "https://www.startpage.com/do/search?q=", "Baidu": "https://www.baidu.com/s?wd=",
     "Google Scholar": "https://scholar.google.com/scholar?q=", "GitHub": "https://github.com/search?q=", "Reddit": "https://www.reddit.com/search/?q=",
     "YouTube": "https://www.youtube.com/results?search_query=", "X": "https://x.com/search?q=", "Wayback": "https://web.archive.org/web/*/",
     "Google Images": "https://www.google.com/search?tbm=isch&q=", "Google News": "https://news.google.com/search?q="}


def run(s):
    q = urllib.parse.quote(s)
    lines = []
    for n, u in E.items():
        print(f"  {Y}{n:<15}{W} {u}{q}"); lines.append(f"{n}: {u}{q}")
    if ask("Save links? (y/N)").lower() == "y":
        save("search_links.txt", "\n".join(lines))
''')
pyfn(O, "DomainToNetwork", "Domain → IP → network owner", "Domain", r'''
def run(s):
    s = re.sub(r"^https?://", "", s).split("/")[0]
    ips = sorted({a[4][0] for a in socket.getaddrinfo(s, 443)})
    for ip in ips:
        d = jget("https://stat.ripe.net/data/prefix-overview/data.json?resource=" + ip)["data"]
        a = (d.get("asns") or [{}])[0]
        print(f"  {G}{ip:<40}{W} AS{a.get('asn', '?')}  {a.get('holder', '?')}  {C}{d.get('resource', '')}{W}")
''')
pyfn(O, "WhoisRaw", "Raw WHOIS (port 43)", "Domain", r'''
def whois(server, q):
    s = socket.create_connection((server, 43), 15); s.sendall((q + "\r\n").encode()); out = b""
    while True:
        b = s.recv(4096)
        if not b:
            break
        out += b
    s.close()
    return out.decode("utf-8", "replace")


def run(s):
    s = re.sub(r"^https?://", "", s).split("/")[0]
    first = whois("whois.iana.org", s.split(".")[-1])
    srv = (re.search(r"whois:\s*(\S+)", first) or [None, "whois.verisign-grs.com"])[1]
    t = whois(srv, s)
    ref = re.search(r"Registrar WHOIS Server:\s*(\S+)", t)
    if ref and ref.group(1) != srv:
        try:
            t += "\n" + whois(ref.group(1), s)
        except Exception:
            pass
    print(t[:6000])
    if ask("Save? (y/N)").lower() == "y":
        save("whois_" + s + ".txt", t)
''')
api(O, "PhoneCountryCodes", "Calling code → country", "https://restcountries.com/v3.1/all?fields=name,idd,cca2{q}", "Press Enter (full table)", quote=False, transform="''",
    items="", item_fields=[("Country", "name.common"), ("Code", "idd.root"), ("Suffixes", "idd.suffixes.0"), ("ISO", "cca2")], limit=260)
