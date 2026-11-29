# Replacements (stdlib) for older single tools that are now inside suites
api(O, "GitHubUser", "GitHub user profile", "https://api.github.com/users/{q}", "GitHub username",
    fields=[("Name", "name"), ("Login", "login"), ("Bio", "bio"), ("Company", "company"), ("Location", "location"), ("Blog", "blog"), ("Email (public)", "email"),
            ("Twitter", "twitter_username"), ("Public repos", "public_repos"), ("Followers", "followers"), ("Following", "following"), ("Created", "created_at"), ("Updated", "updated_at"), ("Profile", "html_url")])
pyfn(O, "Subdomains", "Subdomain finder (certificate logs)", "Domain", r'''
def run(s):
    s = re.sub(r"^https?://", "", s).split("/")[0].lower()
    info("Searching crt.sh (can take ~20s) ...")
    rows = jget("https://crt.sh/?output=json&q=" + urllib.parse.quote("%." + s), timeout=60)
    subs = sorted({n.strip().lower().lstrip("*.") for r in rows for n in r.get("name_value", "").split("\n") if n.strip().lower().endswith(s)})
    alive = 0
    for d in subs:
        try:
            ip = socket.gethostbyname(d); alive += 1
            print(f"  {G}●{W} {d:<45} {C}{ip}{W}")
        except Exception:
            print(f"  {R}○{W} {d}")
    ok(f"{len(subs)} subdomains, {alive} resolve")
    if subs and ask("Save list? (y/N)").lower() == "y":
        save("subdomains_" + s + ".txt", "\n".join(subs))
''')
pyfn(N, "SSLCertInfo", "SSL/TLS certificate details", "Domain", r'''
def run(s):
    h = re.sub(r"^https?://", "", s).split("/")[0]
    ctx = ssl.create_default_context()
    with socket.create_connection((h, 443), 10) as so, ctx.wrap_socket(so, server_hostname=h) as t:
        c = t.getpeercert(); ver = t.version(); ciph = t.cipher()
    sub = dict(x[0] for x in c["subject"]); iss = dict(x[0] for x in c["issuer"])
    days = (ssl.cert_time_to_seconds(c["notAfter"]) - time.time()) / 86400
    kv("Common name", sub.get("commonName")); kv("Issuer", f"{iss.get('organizationName')} ({iss.get('commonName')})")
    kv("Valid from", c["notBefore"]); kv("Valid until", c["notAfter"]); kv("Days left", f"{days:.0f}", G if days > 30 else R)
    kv("TLS version", ver); kv("Cipher", ciph[0]); kv("Serial", c.get("serialNumber"))
    alt = [v for k, v in c.get("subjectAltName", []) if k == "DNS"]
    kv("Alt names", f"{len(alt)}: " + ", ".join(alt[:12]))
''')
pyfn(N, "SecurityHeaders", "Security headers check", "URL", r'''
import http.client
WANT = {"strict-transport-security": "HSTS", "content-security-policy": "CSP", "x-frame-options": "Clickjacking", "x-content-type-options": "MIME sniffing",
        "referrer-policy": "Referrer", "permissions-policy": "Permissions"}


def run(s):
    u = s if s.startswith("http") else "https://" + s
    req = urllib.request.Request(u, headers={"User-Agent": UA}, method="GET")
    with urllib.request.urlopen(req, timeout=20) as r:
        h = {k.lower(): v for k, v in r.headers.items()}
        kv("Status", r.status)
    score = 0
    for k, lab in WANT.items():
        has = k in h; score += has
        print(f"  {G + '✔' if has else R + '✖'} {lab:<14}{W} {short(h.get(k, 'missing'), 70)}")
    for k in ("server", "x-powered-by"):
        if k in h:
            print(f"  {Y}⚠ {k} reveals: {h[k]}{W}")
    grade = "A" if score >= 6 else "B" if score >= 4 else "C" if score >= 2 else "F"
    kv("Grade", grade, G if grade in "AB" else R)
''')
pyfn(N, "WebsiteStatus", "Is a website up?", "URL", r'''
def run(s):
    u = s if s.startswith("http") else "https://" + s
    t = time.time()
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=20) as r:
            n = len(r.read()); st = r.status; final = r.geturl()
        kv("Status", f"UP {st}", G); kv("Time", f"{(time.time() - t) * 1000:.0f} ms"); kv("Size", f"{n / 1024:.1f} KB"); kv("Final URL", final)
    except urllib.error.HTTPError as e:
        kv("Status", f"{e.code} {e.reason}", R)
    except Exception as e:
        kv("Status", f"DOWN – {e}", R)
''')
