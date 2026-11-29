# OTHER: text, files, crypto-utilities, device | TOOLS OTHER: daily life, finance, Islamic tools, games
X = "OTHER"
D = "TOOLS OTHER"

# ---------------- text tools
pyfn(X, "TextStats", "Text statistics", "Text (or a file path)", r'''
def run(s):
    t = open(os.path.expanduser(s), encoding="utf-8", errors="replace").read() if os.path.isfile(os.path.expanduser(s)) else s
    words = re.findall(r"\w+", t)
    kv("Characters", len(t)); kv("Without spaces", len(re.sub(r"\s", "", t))); kv("Words", len(words)); kv("Lines", t.count("\n") + 1)
    kv("Sentences", len(re.findall(r"[.!?؟]+", t)) or 1); kv("Arabic letters", len(re.findall(r"[؀-ۿ]", t)))
    kv("Reading time", f"{len(words) / 230:.1f} min"); kv("Speaking time", f"{len(words) / 140:.1f} min")
    if words:
        kv("Avg word length", f"{sum(map(len, words)) / len(words):.2f}")
''')
pyfn(X, "WordFrequency", "Word frequency counter", "Text or file path", r'''
from collections import Counter


def run(s):
    t = open(os.path.expanduser(s), encoding="utf-8", errors="replace").read() if os.path.isfile(os.path.expanduser(s)) else s
    c = Counter(w.lower() for w in re.findall(r"\w{2,}", t))
    top = c.most_common(30)
    for w, n in top:
        print(f"  {Y}{w:<20}{W} {G}{'█' * max(1, int(n / top[0][1] * 40))}{W} {n}")
''')
pyfn(X, "CaseConverter", "Text case converter", "Text", r'''
def run(s):
    words = re.findall(r"[A-Za-z0-9]+", s)
    kv("UPPER", s.upper()); kv("lower", s.lower()); kv("Title", s.title()); kv("Sentence", s[:1].upper() + s[1:].lower())
    kv("camelCase", words[0].lower() + "".join(w.title() for w in words[1:]) if words else "")
    kv("PascalCase", "".join(w.title() for w in words)); kv("snake_case", "_".join(w.lower() for w in words))
    kv("kebab-case", "-".join(w.lower() for w in words)); kv("CONSTANT", "_".join(w.upper() for w in words)); kv("aLtErNaTe", "".join(c.upper() if i % 2 else c.lower() for i, c in enumerate(s)))
    kv("Reversed", s[::-1])
''')
pyfn(X, "SlugGenerator", "URL slug generator", "Title text", r'''
import unicodedata


def run(s):
    t = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    kv("Slug", re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-"))
    kv("Unicode slug", re.sub(r"[^\w]+", "-", s.lower()).strip("-"))
''')
pyfn(X, "LoremIpsum", "Placeholder text generator", "Number of paragraphs", r'''
WORDS = "lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore et dolore magna aliqua enim ad minim veniam quis nostrud exercitation ullamco laboris nisi aliquip ex ea commodo consequat duis aute irure in reprehenderit voluptate velit esse cillum fugiat nulla pariatur excepteur sint occaecat cupidatat non proident sunt culpa qui officia deserunt mollit anim id est laborum".split()


def run(s):
    out = []
    for _ in range(int(s)):
        sents = []
        for _ in range(random.randint(4, 7)):
            w = random.sample(WORDS, random.randint(8, 14)); sents.append(" ".join(w).capitalize() + ".")
        out.append(" ".join(sents))
    print("\n\n".join(out))
''')
pyfn(X, "LineTools", "Line tools: sort / unique / shuffle / number", "File path", r'''
def run(s):
    p = os.path.expanduser(s)
    lines = open(p, encoding="utf-8", errors="replace").read().splitlines()
    op = ask("sort, rsort, unique, shuffle, number, trim, nonempty, count").lower()
    f = {"sort": sorted, "rsort": lambda l: sorted(l, reverse=True), "unique": lambda l: list(dict.fromkeys(l)), "shuffle": lambda l: random.sample(l, len(l)),
         "number": lambda l: [f"{i}. {x}" for i, x in enumerate(l, 1)], "trim": lambda l: [x.strip() for x in l], "nonempty": lambda l: [x for x in l if x.strip()]}
    if op == "count":
        kv("Lines", len(lines)); kv("Unique", len(set(lines))); return
    out = f[op](lines)
    q = os.path.splitext(p)[0] + f"_{op}.txt"
    open(q, "w", encoding="utf-8").write("\n".join(out) + "\n"); ok(f"{len(lines)} → {len(out)} lines  saved {q}")
''')
pyfn(X, "FindReplace", "Find & replace in a file (regex)", "File path", r'''
def run(s):
    p = os.path.expanduser(s); t = open(p, encoding="utf-8", errors="replace").read()
    a = ask("Find (regex)"); b = ask("Replace with")
    new, n = re.subn(a, b, t)
    if n and ask(f"{n} matches. Write to new file? (Y/n)").lower() != "n":
        q = os.path.splitext(p)[0] + "_replaced" + os.path.splitext(p)[1]
        open(q, "w", encoding="utf-8").write(new); ok(f"Saved {q}")
    elif not n:
        info("No matches")
''')
pyfn(X, "FileDiff", "Compare two text files", "First file path", r'''
import difflib


def run(s):
    a = open(os.path.expanduser(s), encoding="utf-8", errors="replace").read().splitlines()
    b = open(os.path.expanduser(ask("Second file path")), encoding="utf-8", errors="replace").read().splitlines()
    for l in difflib.unified_diff(a, b, "first", "second", lineterm=""):
        print((G if l.startswith("+") else R if l.startswith("-") else C if l.startswith("@") else "") + l + W)
    kv("Similarity", f"{difflib.SequenceMatcher(None, a, b).ratio() * 100:.1f}%")
''')
pyfn(X, "RegexTester", "Regex tester", "Pattern", r'''
def run(p):
    rx = re.compile(p)
    t = ask("Text to test")
    ms = list(rx.finditer(t))
    ok(f"{len(ms)} match(es)")
    for m in ms[:50]:
        print(f"  {G}{m.group(0)!r}{W} at {m.start()}-{m.end()}  groups={m.groups()}")
    print("  " + rx.sub(lambda m: f"{R}{BOLD}{m.group(0)}{W}", t))
''')
pyfn(X, "JSONFormatter", "JSON formatter / validator", "JSON text or file path", r'''
def run(s):
    p = os.path.expanduser(s)
    raw = open(p, encoding="utf-8").read() if os.path.isfile(p) else s
    try:
        d = json.loads(raw)
    except json.JSONDecodeError as e:
        err(f"Invalid JSON: {e}"); return
    out = json.dumps(d, indent=2, ensure_ascii=False)
    print(out[:5000]); ok("Valid JSON")
    if os.path.isfile(p) and ask("Save pretty version? (y/N)").lower() == "y":
        q = os.path.splitext(p)[0] + "_pretty.json"; open(q, "w", encoding="utf-8").write(out); ok(q)
''')
pyfn(X, "JSONtoCSV", "JSON ↔ CSV converter", "File path (.json or .csv)", r'''
import csv


def run(s):
    p = os.path.expanduser(s)
    if p.endswith(".csv"):
        rows = list(csv.DictReader(open(p, encoding="utf-8", errors="replace")))
        q = p[:-4] + ".json"; open(q, "w", encoding="utf-8").write(json.dumps(rows, indent=2, ensure_ascii=False))
    else:
        d = json.load(open(p, encoding="utf-8"))
        d = d if isinstance(d, list) else next((v for v in d.values() if isinstance(v, list)), [d])
        keys = list(dict.fromkeys(k for r in d for k in r))
        q = os.path.splitext(p)[0] + ".csv"
        with open(q, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, keys); w.writeheader()
            for r in d:
                w.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for k, v in r.items()})
    ok(f"Saved {q}")
''')
pyfn(X, "CSVViewer", "CSV viewer & column stats", "CSV file path", r'''
import csv, statistics


def run(s):
    rows = list(csv.reader(open(os.path.expanduser(s), encoding="utf-8", errors="replace")))
    head, data = rows[0], rows[1:]
    widths = [min(18, max(len(str(r[i])) if i < len(r) else 0 for r in rows[:30])) for i in range(len(head))]
    for r in rows[:25]:
        print("  " + " │ ".join(f"{str(r[i]) if i < len(r) else '':<{widths[i]}.{widths[i]}}" for i in range(len(head))))
    kv("Rows", len(data)); kv("Columns", len(head))
    for i, h in enumerate(head):
        vals = []
        for r in data:
            try:
                vals.append(float(r[i]))
            except Exception:
                pass
        if len(vals) > 1:
            kv(h[:20], f"min {fmt(min(vals))}  max {fmt(max(vals))}  mean {fmt(statistics.mean(vals))}  sum {fmt(sum(vals))}")
''')
pyfn(X, "HTMLtoText", "Web page → clean text", "URL", r'''
import html as H


def run(s):
    t = fetch(s if s.startswith("http") else "https://" + s)
    t = re.sub(r"(?is)<(script|style|noscript|svg).*?</\1>", " ", t)
    t = re.sub(r"(?i)<br\s*/?>|</p>|</h\d>|</li>|</div>", "\n", t)
    t = H.unescape(re.sub(r"<[^>]+>", " ", t))
    t = "\n".join(l.strip() for l in t.splitlines() if len(l.strip()) > 2)
    print(t[:4000])
    if ask("Save full text? (y/N)").lower() == "y":
        save("page_" + time.strftime("%H%M%S") + ".txt", t)
''')
pyfn(X, "MarkdownToHTML", "Markdown → HTML file", "Markdown file path", r'''
import html as H


def conv(md):
    out, inlist = [], False
    for line in md.splitlines():
        l = H.escape(line)
        l = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", l); l = re.sub(r"\*(.+?)\*", r"<i>\1</i>", l); l = re.sub(r"`(.+?)`", r"<code>\1</code>", l)
        l = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', l)
        m = re.match(r"^(#{1,6})\s+(.*)", l)
        if re.match(r"^\s*[-*]\s+", l):
            if not inlist:
                out.append("<ul>"); inlist = True
            out.append("<li>" + re.sub(r"^\s*[-*]\s+", "", l) + "</li>"); continue
        if inlist:
            out.append("</ul>"); inlist = False
        out.append(f"<h{len(m.group(1))}>{m.group(2)}</h{len(m.group(1))}>" if m else (f"<p>{l}</p>" if l.strip() else ""))
    return "<!doctype html><meta charset=utf-8><style>body{font-family:sans-serif;max-width:760px;margin:auto;padding:16px}</style>" + "\n".join(out)


def run(s):
    p = os.path.expanduser(s); q = os.path.splitext(p)[0] + ".html"
    open(q, "w", encoding="utf-8").write(conv(open(p, encoding="utf-8").read())); ok(f"Saved {q}")
''')
pyfn(X, "MorseCode", "Morse code translator", "Text or Morse (.-)", r'''
M = {"A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.", "G": "--.", "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---",
     "P": ".--.", "Q": "--.-", "R": ".-.", "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--", "Z": "--..", "0": "-----", "1": ".----", "2": "..---",
     "3": "...--", "4": "....-", "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.", ".": ".-.-.-", ",": "--..--", "?": "..--..", "!": "-.-.--", "/": "-..-.", "@": ".--.-.", " ": "/"}
R_ = {v: k for k, v in M.items()}


def run(s):
    if set(s) <= set(".-/ "):
        kv("Text", "".join(R_.get(c, "?") for c in s.split(" ")))
    else:
        kv("Morse", " ".join(M.get(c, "?") for c in s.upper()))
''')
pyfn(X, "ClassicCiphers", "Classic ciphers (Caesar, ROT13, Atbash, Vigenère)", "Text", r'''
def caesar(t, k):
    return "".join(chr((ord(c) - b + k) % 26 + b) if c.isalpha() and c.isascii() else c for c in t for b in [65 if c.isupper() else 97])


def vig(t, key, d=1):
    out, i = "", 0
    for c in t:
        if c.isascii() and c.isalpha():
            b = 65 if c.isupper() else 97; out += chr((ord(c) - b + d * (ord(key[i % len(key)].lower()) - 97)) % 26 + b); i += 1
        else:
            out += c
    return out


def run(s):
    kv("ROT13", caesar(s, 13)); kv("Atbash", "".join(chr(155 - ord(c)) if c.isupper() and c.isascii() else chr(219 - ord(c)) if c.islower() and c.isascii() else c for c in s))
    k = ask("Caesar shift (Enter = show all 25)")
    if k:
        kv(f"Caesar {k}", caesar(s, int(k)))
    else:
        for i in range(1, 26):
            print(f"  {Y}{i:>2}{W} {caesar(s, i)}")
    key = ask("Vigenère key (Enter = skip)")
    if key:
        kv("Vigenère encrypt", vig(s, key)); kv("Vigenère decrypt", vig(s, key, -1))
''')
pyfn(X, "TextHasher", "Hash text (all algorithms)", "Text", r'''
import zlib


def run(s):
    b = s.encode()
    for a in ("md5", "sha1", "sha224", "sha256", "sha384", "sha512", "sha3_256", "sha3_512", "blake2b", "blake2s"):
        kv(a, hashlib.new(a, b).hexdigest())
    kv("crc32", f"{zlib.crc32(b):08x}"); kv("adler32", f"{zlib.adler32(b):08x}")
''')
pyfn(X, "HMACGenerator", "HMAC generator / verifier", "Message", r'''
import hmac


def run(s):
    k = ask("Secret key").encode()
    for a in ("sha256", "sha512", "sha1", "md5"):
        kv("HMAC-" + a.upper(), hmac.new(k, s.encode(), a).hexdigest())
''')
pyfn(X, "UUIDGenerator", "UUID / random token generator", "How many (Enter = 5)", r'''
import uuid, secrets


def run(s):
    n = int(s or 5)
    for _ in range(n):
        print(f"  {G}{uuid.uuid4()}{W}   {C}{secrets.token_urlsafe(16)}{W}   {Y}{secrets.token_hex(16)}{W}")
''', allow_empty=True)
pyfn(X, "JWTDecoder", "JWT token decoder", "JWT token", r'''
def b64(x):
    return base64.urlsafe_b64decode(x + "=" * (-len(x) % 4))


def run(s):
    p = s.strip().split(".")
    h, b = json.loads(b64(p[0])), json.loads(b64(p[1]))
    print(f"  {BOLD}Header{W}"); [kv(k, v) for k, v in h.items()]
    print(f"  {BOLD}Payload{W}")
    for k, v in b.items():
        if k in ("exp", "iat", "nbf") and isinstance(v, (int, float)):
            v = f"{v}  ({time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(v))})"
        kv(k, v)
    if "exp" in b:
        kv("Expired", "YES" if b["exp"] < time.time() else "no", R if b["exp"] < time.time() else G)
    info("Signature is NOT verified (decode only)")
''')
pyfn(X, "TOTPGenerator", "2FA code generator (TOTP)", "Base32 secret from the QR/setup page", r'''
import hmac, struct


def totp(secret, t=None, step=30, digits=6):
    key = base64.b32decode(secret.upper().replace(" ", "") + "=" * (-len(secret.replace(" ", "")) % 8))
    c = int((t or time.time()) // step)
    h = hmac.new(key, struct.pack(">Q", c), "sha1").digest()
    o = h[-1] & 15
    return str((struct.unpack(">I", h[o:o + 4])[0] & 0x7FFFFFFF) % 10 ** digits).zfill(digits)


def run(s):
    info("Ctrl+C to stop")
    try:
        while True:
            left = 30 - int(time.time()) % 30
            print(f"\r  {G}{BOLD}{totp(s)}{W}   {Y}{left:>2}s{W} {'▇' * left}{' ' * (30 - left)}", end="", flush=True)
            time.sleep(1)
    except KeyboardInterrupt:
        print()
''')
pyfn(X, "PasswordStrength", "Password strength checker (offline)", "Password (stays on this phone)", r'''
COMMON = {"123456", "password", "123456789", "qwerty", "12345678", "111111", "1234567", "iloveyou", "admin", "welcome", "abc123", "000000", "password1", "qwerty123", "1q2w3e4r"}


def run(p):
    pool = (26 if re.search("[a-z]", p) else 0) + (26 if re.search("[A-Z]", p) else 0) + (10 if re.search("[0-9]", p) else 0) + (33 if re.search(r"[^\w]", p) else 0) + (40 if re.search(r"[^\x00-\x7f]", p) else 0)
    bits = len(p) * math.log2(pool) if pool else 0
    if p.lower() in COMMON or re.fullmatch(r"(.)\1+", p):
        bits = min(bits, 5)
    secs = 2 ** bits / 1e10
    kv("Length", len(p)); kv("Entropy", f"{bits:.0f} bits")
    for lab, s in (("Crack time (fast GPU rig)", secs),):
        t = "instantly" if s < 1 else f"{s / 60:.0f} min" if s < 3600 else f"{s / 3600:.0f} hours" if s < 86400 else f"{s / 86400:.0f} days" if s < 3.15e7 else f"{s / 3.15e7:,.0f} years"
        kv(lab, t, G if bits > 70 else Y if bits > 50 else R)
    kv("Rating", "STRONG" if bits > 75 else "good" if bits > 60 else "weak" if bits > 40 else "VERY WEAK", G if bits > 60 else R)
''')
pyfn(X, "PassphraseGenerator", "Memorable passphrase generator", "Words per passphrase (Enter = 5)", r'''
import secrets
WL = ("acid acorn actor adopt agent alarm album alert alien alpha amber angle apple april arena armor arrow atlas audio aunt autumn avoid awake badge baker bamboo banjo barrel basil beach beard berry bison blade blank blaze bloom board bonus boost brave bread brick bridge brisk broom brush bucket buddy bugle cabin cactus camel candy canoe canyon carbon cargo carpet castle cedar chalk charm cheese cherry chess chief chili cider cinema circle citrus civic clamp clay cliff clock cloud clover coast cobra cocoa comet coral cotton couch cougar crane crisp crown crystal cube cupid curry cycle daisy dance delta denim desert diesel dingo dolphin donut dragon drift drum eagle earth eclipse elbow ember emerald engine epoch fable falcon fancy feather fiber field fiesta flame flute focus forest fossil fox frost fudge galaxy garden garlic gecko giant ginger glacier globe gold gorilla grape gravel guitar hammer harbor hazel helmet hero honey hornet humble igloo indigo iron island ivory jacket jade jaguar jelly jungle kayak kernel kettle kiwi koala ladder lagoon lemon lily lion lizard lotus lunar magnet mango maple marble meadow melon meteor mint mirror monkey mosaic motor muffin nectar needle neon noble nugget oasis ocean olive omega onion orbit orchid otter oyster panda paper parrot pepper piano pickle pilot pixel planet plum polar pony puzzle quartz quest rabbit radar radio raven reef rhino ribbon river robot rocket ruby saddle salmon sapphire satin scout shadow shark silver sketch slate snake solar sonic spice spider spring squid stone storm sugar summit sunset swan tango tiger toast topaz torch tower tulip turtle ultra umbrella unicorn valley velvet violet volcano waffle walnut wave whale willow wizard wolf yacht yogurt zebra zenith").split()


def run(s):
    n = int(s or 5)
    for _ in range(6):
        w = [secrets.choice(WL) for _ in range(n)]
        print(f"  {G}{'-'.join(w)}{W}  {C}{'-'.join(x.capitalize() for x in w)}{secrets.randbelow(100)}{W}")
    kv("Entropy", f"{n * math.log2(len(WL)):.0f} bits")
''', allow_empty=True)
pyfn(X, "Base64Tool", "Base64 / Base32 / Hex / binary text", "Text (or 'file:<path>' to encode a file)", r'''
def run(s):
    if s.startswith("file:"):
        p = os.path.expanduser(s[5:]); b = open(p, "rb").read()
        q = p + ".b64.txt"; open(q, "w").write(base64.b64encode(b).decode()); ok(f"Saved {q}"); return
    b = s.encode()
    kv("Base64", base64.b64encode(b).decode()); kv("Base64 URL", base64.urlsafe_b64encode(b).decode()); kv("Base32", base64.b32encode(b).decode())
    kv("Hex", b.hex()); kv("Binary", " ".join(f"{x:08b}" for x in b)[:300]); kv("Decimal bytes", " ".join(map(str, b))[:300])
    for name, f in (("from Base64", base64.b64decode), ("from Base32", base64.b32decode), ("from Hex", bytes.fromhex)):
        try:
            kv(name, f(s.strip()).decode("utf-8"))
        except Exception:
            pass
''')
pyfn(X, "ColorConverter", "Color converter (HEX / RGB / HSL)", "#hex or r,g,b", r'''
import colorsys


def run(s):
    s = s.strip()
    if s.startswith("#") or re.fullmatch(r"[0-9a-fA-F]{6}", s):
        h = s.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    else:
        r, g, b = (int(x) for x in re.split(r"[\s,]+", s)[:3])
    hh, l, ss = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    kv("HEX", f"#{r:02X}{g:02X}{b:02X}"); kv("RGB", f"rgb({r}, {g}, {b})"); kv("HSL", f"hsl({hh * 360:.0f}, {ss * 100:.0f}%, {l * 100:.0f}%)")
    kv("Android int", f"0xFF{r:02X}{g:02X}{b:02X}"); kv("Complementary", f"#{255 - r:02X}{255 - g:02X}{255 - b:02X}")
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    kv("Best text color", "black" if lum > 140 else "white")
    print(f"  \033[48;2;{r};{g};{b}m{' ' * 30}\033[0m")
''')
pyfn(X, "BigText", "Big ASCII banner text", "Text (A-Z 0-9)", r'''
F = {"A": ["  █  ", " █ █ ", "█████", "█   █", "█   █"], "B": ["████ ", "█   █", "████ ", "█   █", "████ "], "C": [" ████", "█    ", "█    ", "█    ", " ████"], "D": ["████ ", "█   █", "█   █", "█   █", "████ "],
     "E": ["█████", "█    ", "████ ", "█    ", "█████"], "F": ["█████", "█    ", "████ ", "█    ", "█    "], "G": [" ████", "█    ", "█  ██", "█   █", " ████"], "H": ["█   █", "█   █", "█████", "█   █", "█   █"],
     "I": ["█████", "  █  ", "  █  ", "  █  ", "█████"], "J": ["█████", "   █ ", "   █ ", "█  █ ", " ██  "], "K": ["█   █", "█  █ ", "███  ", "█  █ ", "█   █"], "L": ["█    ", "█    ", "█    ", "█    ", "█████"],
     "M": ["█   █", "██ ██", "█ █ █", "█   █", "█   █"], "N": ["█   █", "██  █", "█ █ █", "█  ██", "█   █"], "O": [" ███ ", "█   █", "█   █", "█   █", " ███ "], "P": ["████ ", "█   █", "████ ", "█    ", "█    "],
     "Q": [" ███ ", "█   █", "█ █ █", "█  █ ", " ██ █"], "R": ["████ ", "█   █", "████ ", "█  █ ", "█   █"], "S": [" ████", "█    ", " ███ ", "    █", "████ "], "T": ["█████", "  █  ", "  █  ", "  █  ", "  █  "],
     "U": ["█   █", "█   █", "█   █", "█   █", " ███ "], "V": ["█   █", "█   █", "█   █", " █ █ ", "  █  "], "W": ["█   █", "█   █", "█ █ █", "██ ██", "█   █"], "X": ["█   █", " █ █ ", "  █  ", " █ █ ", "█   █"],
     "Y": ["█   █", " █ █ ", "  █  ", "  █  ", "  █  "], "Z": ["█████", "   █ ", "  █  ", " █   ", "█████"], "0": [" ███ ", "█  ██", "█ █ █", "██  █", " ███ "], "1": ["  █  ", " ██  ", "  █  ", "  █  ", " ███ "],
     "2": [" ███ ", "█   █", "  ██ ", " █   ", "█████"], "3": ["████ ", "    █", " ███ ", "    █", "████ "], "4": ["█   █", "█   █", "█████", "    █", "    █"], "5": ["█████", "█    ", "████ ", "    █", "████ "],
     "6": [" ███ ", "█    ", "████ ", "█   █", " ███ "], "7": ["█████", "   █ ", "  █  ", " █   ", "█    "], "8": [" ███ ", "█   █", " ███ ", "█   █", " ███ "], "9": [" ███ ", "█   █", " ████", "    █", " ███ "],
     " ": ["  ", "  ", "  ", "  ", "  "], "!": ["█", "█", "█", " ", "█"], "-": ["     ", "     ", "█████", "     ", "     "]}


def run(s):
    cols = [R, Y, G, C, B, M]
    rows = ["  ".join(F.get(c, F[" "])[i] for c in s.upper()) for i in range(5)]
    for i, r in enumerate(rows):
        print(cols[i % len(cols)] + r + W)
    if ask("Save to file? (y/N)").lower() == "y":
        save("banner.txt", "\n".join(rows))
''')
api(X, "Translator", "Translator (MyMemory)", "https://api.mymemory.translated.net/get?{q}", "Text  (then pick languages)", quote=False,
    transform="urllib.parse.urlencode({'q': q, 'langpair': (input('  from|to [en|ar]: ').strip() or 'en|ar')})",
    fields=[("Translation", "responseData.translatedText"), ("Match", "responseData.match"), ("Alt 1", "matches.1.translation"), ("Alt 2", "matches.2.translation")])
api(X, "URLShortener", "URL shortener (is.gd)", "https://is.gd/create.php?format=json&url={q}", "Long URL", fields=[("Short URL", "shorturl"), ("Error", "errormessage")])
pyfn(X, "PasteShare", "Share text / file online (dpaste)", "Text or file path", r'''
def run(s):
    p = os.path.expanduser(s)
    content = open(p, encoding="utf-8", errors="replace").read() if os.path.isfile(p) else s
    exp = ask("Expire after days [7]") or "7"
    url = fetch("https://dpaste.com/api/v2/", data={"content": content, "expiry_days": exp}, method="POST").strip()
    ok(f"Link: {url}"); info("Anyone with the link can read it – don't paste secrets")
''')
pyfn(X, "QRCodeOnline", "QR code image maker (no library)", "Text / URL (Wi-Fi: WIFI:T:WPA;S:name;P:pass;;)", r'''
def run(s):
    b = fetch("https://api.qrserver.com/v1/create-qr-code/?size=800x800&margin=20&data=" + urllib.parse.quote(s), raw=True)
    p = os.path.join(out_dir(), "qr_" + time.strftime("%H%M%S") + ".png"); open(p, "wb").write(b); ok(f"Saved {p}")
''')

# ---------------- files
pyfn(X, "FileFinder", "Find files by name / extension", "Name part or *.ext", r'''
import fnmatch


def run(s):
    root = os.path.expanduser(ask("Search in [/sdcard]") or "/sdcard")
    pat = s if any(c in s for c in "*?") else f"*{s}*"
    n = 0
    for d, _, fs in os.walk(root):
        for f in fs:
            if fnmatch.fnmatch(f.lower(), pat.lower()):
                p = os.path.join(d, f); n += 1
                print(f"  {G}{os.path.getsize(p) / 1024:9.1f} KB{W}  {p}")
                if n >= 300:
                    info("first 300"); return
    ok(f"{n} found")
''')
pyfn(X, "LargeFileFinder", "Largest files (free up space)", "Folder", r'''
def run(s):
    root = os.path.expanduser(s or "/sdcard"); L = []
    for d, _, fs in os.walk(root):
        for f in fs:
            try:
                p = os.path.join(d, f); L.append((os.path.getsize(p), p))
            except Exception:
                pass
    L.sort(reverse=True)
    for n, p in L[:40]:
        print(f"  {R if n > 5e8 else Y if n > 1e8 else G}{n / 1048576:9.1f} MB{W}  {p}")
    kv("Total scanned", f"{sum(n for n, _ in L) / 1073741824:.2f} GB in {len(L)} files")
''', allow_empty=True)
pyfn(X, "DuplicateFinder", "Duplicate file finder", "Folder", r'''
def run(s):
    root = os.path.expanduser(s or "/sdcard/Download"); by = {}
    for d, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(d, f)
            try:
                by.setdefault(os.path.getsize(p), []).append(p)
            except Exception:
                pass
    dup, waste = {}, 0
    for size, ps in by.items():
        if len(ps) > 1 and size > 0:
            for p in ps:
                h = hashlib.md5(open(p, "rb").read(1 << 20)).hexdigest() + str(size)
                dup.setdefault(h, []).append(p)
    for h, ps in dup.items():
        if len(ps) > 1:
            waste += os.path.getsize(ps[0]) * (len(ps) - 1)
            print(f"\n  {Y}{os.path.getsize(ps[0]) / 1048576:.2f} MB × {len(ps)}{W}")
            for p in ps:
                print("    " + p)
    ok(f"Wasted space: {waste / 1048576:.1f} MB")
''', allow_empty=True)
pyfn(X, "DiskUsage", "Folder size breakdown", "Folder", r'''
def size(p):
    t = 0
    for d, _, fs in os.walk(p):
        for f in fs:
            try:
                t += os.path.getsize(os.path.join(d, f))
            except Exception:
                pass
    return t


def run(s):
    root = os.path.expanduser(s or "/sdcard")
    st = os.statvfs(root)
    kv("Storage free", f"{st.f_bavail * st.f_frsize / 1073741824:.2f} GB of {st.f_blocks * st.f_frsize / 1073741824:.2f} GB")
    rows = sorted(((size(os.path.join(root, e)) if os.path.isdir(os.path.join(root, e)) else os.path.getsize(os.path.join(root, e)), e) for e in os.listdir(root)), reverse=True)
    top = rows[0][0] if rows and rows[0][0] else 1
    for n, e in rows[:30]:
        print(f"  {G}{n / 1048576:10.1f} MB{W} {'▇' * int(n / top * 30):<30} {e}")
''', allow_empty=True)
pyfn(X, "FolderTree", "Folder tree view", "Folder", r'''
def tree(p, pre="", depth=0, maxd=3):
    try:
        es = sorted(os.listdir(p))
    except Exception:
        return
    for i, e in enumerate(es[:60]):
        last = i == len(es[:60]) - 1; full = os.path.join(p, e)
        print(pre + ("└── " if last else "├── ") + (B + e + "/" + W if os.path.isdir(full) else e))
        if os.path.isdir(full) and depth < maxd:
            tree(full, pre + ("    " if last else "│   "), depth + 1, maxd)


def run(s):
    tree(os.path.expanduser(s), maxd=int(ask("Depth [3]") or 3))
''')
pyfn(X, "BulkRename", "Bulk file renamer", "Folder", r'''
def run(s):
    d = os.path.expanduser(s); files = sorted(f for f in os.listdir(d) if os.path.isfile(os.path.join(d, f)))
    mode = ask("Mode: 1) prefix  2) number sequence  3) replace text  4) lower-case").strip()
    plan = []
    if mode == "1":
        p = ask("Prefix"); plan = [(f, p + f) for f in files]
    elif mode == "2":
        base = ask("Base name [file]") or "file"; plan = [(f, f"{base}_{i:03d}{os.path.splitext(f)[1]}") for i, f in enumerate(files, 1)]
    elif mode == "3":
        a, b = ask("Find"), ask("Replace with"); plan = [(f, f.replace(a, b)) for f in files if a in f]
    elif mode == "4":
        plan = [(f, f.lower()) for f in files]
    plan = [(a, b) for a, b in plan if a != b]
    for a, b in plan[:20]:
        print(f"  {a}  {Y}→{W}  {G}{b}{W}")
    if plan and ask(f"Rename {len(plan)} files? (y/N)").lower() == "y":
        for a, b in plan:
            os.rename(os.path.join(d, a), os.path.join(d, b))
        ok("Done")
''')
pyfn(X, "ZipTool", "ZIP create / extract / list", "File or folder path", r'''
import zipfile


def run(s):
    p = os.path.expanduser(s.rstrip("/"))
    if zipfile.is_zipfile(p):
        z = zipfile.ZipFile(p)
        a = ask("l = list, x = extract").lower()
        if a == "l":
            for i in z.infolist()[:200]:
                print(f"  {i.file_size / 1024:9.1f} KB  {i.filename}")
        else:
            dst = os.path.splitext(p)[0]; z.extractall(dst); ok(f"Extracted to {dst}")
    else:
        dst = p + ".zip"
        with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
            if os.path.isdir(p):
                for d, _, fs in os.walk(p):
                    for f in fs:
                        full = os.path.join(d, f); z.write(full, os.path.relpath(full, os.path.dirname(p)))
            else:
                z.write(p, os.path.basename(p))
        ok(f"Created {dst} ({os.path.getsize(dst) / 1048576:.2f} MB)")
''')
pyfn(X, "FileSplitter", "Split / join big files", "File path (join: give the .part001 file)", r'''
import glob


def run(s):
    p = os.path.expanduser(s)
    if p.endswith(".part001"):
        base = p[:-8]; parts = sorted(glob.glob(glob.escape(base) + ".part*"))
        with open(base, "wb") as o:
            for q in parts:
                o.write(open(q, "rb").read())
        ok(f"Joined {len(parts)} parts → {base}"); return
    mb = float(ask("Part size MB [50]") or 50); n = 0
    with open(p, "rb") as f:
        while True:
            b = f.read(int(mb * 1048576))
            if not b:
                break
            n += 1; open(f"{p}.part{n:03d}", "wb").write(b)
    ok(f"{n} parts created next to the file")
''')
pyfn(X, "FileTypeDetector", "Real file type detector (magic bytes)", "File path", r'''
SIG = [(b"\x89PNG", "PNG image"), (b"\xff\xd8\xff", "JPEG image"), (b"GIF8", "GIF image"), (b"%PDF", "PDF document"), (b"PK\x03\x04", "ZIP / APK / DOCX / XLSX / JAR"),
       (b"Rar!", "RAR archive"), (b"7z\xbc\xaf", "7-Zip archive"), (b"\x1f\x8b", "GZIP"), (b"BZh", "BZIP2"), (b"\x7fELF", "ELF executable (Linux/Android)"), (b"MZ", "Windows EXE/DLL"),
       (b"RIFF", "RIFF (WAV / AVI / WEBP)"), (b"ID3", "MP3 audio"), (b"OggS", "OGG"), (b"fLaC", "FLAC"), (b"\x00\x00\x00", "MP4 / MOV / 3GP (ftyp)"), (b"SQLite format 3", "SQLite database"),
       (b"dex\n", "Android DEX"), (b"\xca\xfe\xba\xbe", "Java class / Mach-O"), (b"{", "JSON / text"), (b"<", "XML / HTML")]


def run(s):
    p = os.path.expanduser(s); h = open(p, "rb").read(32)
    t = next((n for sig, n in SIG if h.startswith(sig) or (sig == b"\x00\x00\x00" and h[4:8] == b"ftyp")), "unknown / plain data")
    kv("Detected", t, G); kv("Extension", os.path.splitext(p)[1] or "-"); kv("Size", f"{os.path.getsize(p):,} bytes"); kv("First bytes", h[:16].hex(" "))
''')
pyfn(X, "FileEncryptor", "Encrypt / decrypt files (AES-256 via openssl)", "File path", r'''
import getpass


def run(s):
    p = os.path.expanduser(s)
    pw = getpass.getpass(f"{M}➜ Password: {W}")
    if p.endswith(".enc"):
        out = p[:-4]; cmd = ["openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-iter", "200000", "-in", p, "-out", out, "-pass", "fd:0"]
    else:
        if getpass.getpass(f"{M}➜ Repeat: {W}") != pw:
            err("Passwords differ"); return
        out = p + ".enc"; cmd = ["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-iter", "200000", "-salt", "-in", p, "-out", out, "-pass", "fd:0"]
    r = subprocess.run(cmd, input=pw.encode(), capture_output=True)
    (ok(f"Saved {out}") if r.returncode == 0 else err(r.stderr.decode() or "wrong password?"))
''')
pyfn(X, "SecureDelete", "Secure file shredder", "File path", r'''
def run(s):
    p = os.path.expanduser(s)
    if ask(f"Permanently overwrite and delete {p}? type YES").strip() != "YES":
        return
    n = os.path.getsize(p)
    with open(p, "r+b") as f:
        for _ in range(3):
            f.seek(0); left = n
            while left:
                k = min(left, 1 << 20); f.write(os.urandom(k)); left -= k
            f.flush(); os.fsync(f.fileno())
    os.remove(p); ok("Shredded (note: flash storage may keep old blocks)")
''')
pyfn(X, "FileChecksumVerify", "Verify a download checksum", "File path", r'''
def run(s):
    p = os.path.expanduser(s); want = ask("Expected hash (md5/sha1/sha256/sha512)").strip().lower()
    algo = {32: "md5", 40: "sha1", 64: "sha256", 128: "sha512"}.get(len(want), "sha256")
    h = hashlib.new(algo)
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    kv(algo, h.hexdigest()); (ok("MATCH – file is authentic") if h.hexdigest() == want else err("DOES NOT MATCH"))
''')

# ---------------- device (Termux:API)
for nm, title, cmd in (("BatteryStatus", "Battery status", "termux-battery-status"), ("DeviceLocation", "GPS location", "termux-location"),
                       ("ClipboardView", "Clipboard contents", "termux-clipboard-get"), ("TelephonyInfo", "SIM / telephony info", "termux-telephony-deviceinfo"),
                       ("SensorList", "Phone sensors list", "termux-sensor -l"), ("AudioInfo", "Audio device info", "termux-audio-info")):
    tool(X, nm, f'''
def main():
    banner({title!r}, "Needs the Termux:API app + pkg install termux-api")
    out = subprocess.run({cmd.split()!r}, capture_output=True, text=True, timeout=60).stdout.strip()
    try:
        d = json.loads(out)
        show(d) if not isinstance(d, str) else print(d)
    except Exception:
        print(out or "(no output – is Termux:API installed?)")
    if {nm!r} == "DeviceLocation":
        try:
            print(f"  {{C}}https://maps.google.com/?q={{d['latitude']}},{{d['longitude']}}{{W}}")
        except Exception:
            pass
    ask("Enter to exit")


main()
''')
pyfn(X, "TextToSpeech", "Text to speech", "Text to speak", r'''
def run(s):
    subprocess.run(["termux-tts-speak", s]); ok("Spoken (needs Termux:API)")
''')
pyfn(X, "Flashlight", "Flashlight on/off", "on / off", r'''
def run(s):
    subprocess.run(["termux-torch", "on" if s.lower().startswith("on") else "off"]); ok("Done (needs Termux:API)")
''')
pyfn(X, "PhoneNotify", "Send a notification to this phone", "Notification text", r'''
def run(s):
    subprocess.run(["termux-notification", "--title", "M7L TERMUX", "--content", s]); ok("Sent (needs Termux:API)")
''')

# ================================================================ TOOLS OTHER: daily life
pyfn(D, "UnixTimeConverter", "Unix timestamp converter", "Timestamp or date YYYY-MM-DD HH:MM", r'''
def run(s):
    if re.fullmatch(r"\d{9,13}", s):
        t = int(s) / (1000 if len(s) == 13 else 1)
        kv("Local", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t))); kv("UTC", time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(t)))
    else:
        fmt_ = "%Y-%m-%d %H:%M" if ":" in s else "%Y-%m-%d"
        t = time.mktime(time.strptime(s, fmt_)); kv("Unix", int(t)); kv("Unix ms", int(t * 1000))
    kv("Now", int(time.time()))
''')
pyfn(D, "DateCalculator", "Date difference / add days", "Date YYYY-MM-DD", r'''
import datetime as dt


def run(s):
    a = dt.date.fromisoformat(s)
    b = ask("Second date YYYY-MM-DD (or +N / -N days)")
    if b[:1] in "+-":
        r = a + dt.timedelta(days=int(b)); kv("Result", f"{r}  ({r.strftime('%A')})")
    else:
        b = dt.date.fromisoformat(b); d = (b - a).days
        kv("Days", d); kv("Weeks", f"{d / 7:.2f}"); kv("Months (≈)", f"{d / 30.4375:.2f}"); kv("Years (≈)", f"{d / 365.25:.2f}")
        kv("Working days", sum(1 for i in range(abs(d)) if (min(a, b) + dt.timedelta(i)).weekday() < 5))
''')
pyfn(D, "AgeCalculator", "Exact age calculator", "Birth date YYYY-MM-DD", r'''
import datetime as dt


def run(s):
    b = dt.date.fromisoformat(s); t = dt.date.today()
    y = t.year - b.year - ((t.month, t.day) < (b.month, b.day))
    m = (t.month - b.month - (t.day < b.day)) % 12
    last = b.replace(year=b.year + y)
    try:
        nm = dt.date(last.year + (last.month + m - 1) // 12, (last.month + m - 1) % 12 + 1, b.day)
    except ValueError:
        nm = last
    kv("Age", f"{y} years, {m} months, {(t - nm).days if t >= nm else 0} days")
    kv("Total days", (t - b).days); kv("Total hours", f"{(t - b).days * 24:,}"); kv("Born on", b.strftime("%A"))
    nb = b.replace(year=t.year) if b.replace(year=t.year) >= t else b.replace(year=t.year + 1)
    kv("Next birthday in", f"{(nb - t).days} days")
''')
pyfn(D, "HijriConverter", "Hijri ⇄ Gregorian converter (التقويم الهجري)", "Gregorian YYYY-MM-DD or Hijri h1446-09-01", r'''
import datetime as dt
MONTHS = ["Muharram محرم", "Safar صفر", "Rabi I ربيع الأول", "Rabi II ربيع الآخر", "Jumada I جمادى الأولى", "Jumada II جمادى الآخرة", "Rajab رجب", "Shaban شعبان", "Ramadan رمضان", "Shawwal شوال", "Dhul-Qadah ذو القعدة", "Dhul-Hijjah ذو الحجة"]


def g2h(d):
    jd = d.toordinal() + 1721424.5
    jd = int(jd + 0.5)
    l = jd - 1948440 + 10632; n = (l - 1) // 10631; l = l - 10631 * n + 354
    j = ((10985 - l) // 5316) * ((50 * l) // 17719) + (l // 5670) * ((43 * l) // 15238)
    l = l - ((30 - j) // 15) * ((17719 * j) // 50) - (j // 16) * ((15238 * j) // 43) + 29
    m = (24 * l) // 709; day = l - (709 * m) // 24; y = 30 * n + j - 30
    return y, m, day


def h2g(y, m, d):
    jd = (11 * y + 3) // 30 + 354 * y + 30 * m - (m - 1) // 2 + d + 1948440 - 385
    return dt.date.fromordinal(jd - 1721425)


def run(s):
    if s.lower().startswith("h"):
        y, m, d = map(int, s[1:].split("-")); g = h2g(y, m, d)
        kv("Gregorian", f"{g}  ({g.strftime('%A')})")
    else:
        g = dt.date.fromisoformat(s) if s else dt.date.today(); y, m, d = g2h(g)
        kv("Hijri", f"{d} {MONTHS[m - 1]} {y} AH")
    info("Arithmetic calendar – may differ ±1 day from moon sighting")
''', allow_empty=True)
api(D, "PrayerTimes", "Prayer times (مواقيت الصلاة)", "https://api.aladhan.com/v1/timingsByCity?{q}", "City,Country (e.g. Muscat,Oman)", quote=False,
    transform="urllib.parse.urlencode({'city': q.split(',')[0].strip(), 'country': (q.split(',') + [''])[1].strip(), 'method': 8 if 'oman' in q.lower() else 4})",
    fields=[("Fajr الفجر", "data.timings.Fajr"), ("Sunrise الشروق", "data.timings.Sunrise"), ("Dhuhr الظهر", "data.timings.Dhuhr"), ("Asr العصر", "data.timings.Asr"),
            ("Maghrib المغرب", "data.timings.Maghrib"), ("Isha العشاء", "data.timings.Isha"), ("Hijri", "data.date.hijri.date"), ("Hijri month", "data.date.hijri.month.ar"), ("Timezone", "data.meta.timezone")])
api(D, "QiblaDirection", "Qibla direction (اتجاه القبلة)", "https://api.aladhan.com/v1/qibla/{q}", "lat,lon", quote=False,
    transform="'/'.join(x.strip() for x in q.split(','))", fields=[("Qibla bearing (° from North)", "data.direction")])
api(D, "QuranAyah", "Quran verse (القرآن الكريم)", "https://api.alquran.cloud/v1/ayah/{q}/editions/quran-uthmani,en.sahih", "surah:ayah (e.g. 2:255)", quote=False,
    fields=[("Surah", "data.0.surah.name"), ("Ayah (Arabic)", "data.0.text"), ("Translation (Sahih Intl.)", "data.1.text"), ("Juz", "data.0.juz"), ("Page", "data.0.page")])
calc(D, "ZakatCalculator", "Zakat calculator (حاسبة الزكاة)", [("cash", "Cash & savings"), ("gold", "Gold value", 0), ("trade", "Trade goods value", 0), ("debts", "Debts due now", 0), ("nisab", "Nisab value in your currency (85g gold)")],
     [("Zakatable wealth", "cash + gold + trade - debts", ""), ("Above nisab", "(cash + gold + trade - debts) >= nisab", ""), ("Zakat due (2.5%)", "(cash + gold + trade - debts)*0.025 if (cash + gold + trade - debts) >= nisab else 0", "")])
pyfn(D, "TasbihCounter", "Tasbih counter (مسبحة)", "Dhikr name (Enter = سبحان الله)", r'''
def run(s):
    name = s or "سبحان الله"; n = 0; goal = int(ask("Target [33]") or 33)
    info("Press Enter to count, q + Enter to stop")
    while True:
        if input().strip().lower() == "q":
            break
        n += 1
        print(f"\033[A  {G}{BOLD}{name}  {n}{W}{'  ✔ target reached' if n == goal else ''}")
        if n == goal:
            subprocess.run(["termux-vibrate", "-d", "300"], capture_output=True)
    kv("Total", n)
''', allow_empty=True)
pyfn(D, "MoonPhase", "Moon phase", "Date YYYY-MM-DD (Enter = today)", r'''
import datetime as dt


def run(s):
    d = dt.date.fromisoformat(s) if s else dt.date.today()
    days = (dt.datetime(d.year, d.month, d.day) - dt.datetime(2000, 1, 6, 18, 14)).total_seconds() / 86400
    age = days % 29.530588853; frac = age / 29.530588853
    names = ["🌑 New moon", "🌒 Waxing crescent", "🌓 First quarter", "🌔 Waxing gibbous", "🌕 Full moon", "🌖 Waning gibbous", "🌗 Last quarter", "🌘 Waning crescent"]
    kv("Phase", names[int(frac * 8 + 0.5) % 8]); kv("Moon age", f"{age:.1f} days"); kv("Illumination", f"{(1 - math.cos(2 * math.pi * frac)) / 2 * 100:.0f}%")
    kv("Next full moon", str(d + dt.timedelta(days=round((0.5 - frac) % 1 * 29.53)))); kv("Next new moon", str(d + dt.timedelta(days=round((1 - frac) % 1 * 29.53))))
''', allow_empty=True)
api(D, "PublicHolidays", "Public holidays", "https://date.nager.at/api/v3/PublicHolidays/{q}", "YEAR/COUNTRY (e.g. 2026/US)", quote=False,
    items="", item_fields=[("Holiday", "localName"), ("Date", "date"), ("English", "name"), ("Type", "types.0")], limit=40)
api(D, "WorldClock", "Time in any city", "https://timeapi.io/api/time/current/zone?timeZone={q}", "Time zone (e.g. Asia/Muscat, Europe/London)", quote=False,
    fields=[("Time", "dateTime"), ("Day", "dayOfWeek"), ("Zone", "timeZone"), ("DST", "dstActive")])
api(D, "WeatherASCII", "Weather forecast (wttr.in)", "https://wttr.in/{q}?m&lang=en&F", "City (e.g. Muscat)", text=True)
api(D, "CryptoPrices", "Crypto prices (CoinGecko)", "https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&per_page=25&order=market_cap_desc&ids={q}", "Coin ids (Enter = top 25; e.g. bitcoin,ethereum)", quote=False,
    items="", item_fields=[("Coin", "name"), ("Price $", "current_price"), ("24h %", "price_change_percentage_24h"), ("Market cap", "market_cap"), ("Rank", "market_cap_rank")], limit=25)
api(D, "FearGreedIndex", "Crypto fear & greed index", "https://api.alternative.me/fng/?limit=7{q}", "Press Enter", quote=False, transform="''",
    items="data", item_fields=[("Value", "value"), ("Mood", "value_classification"), ("Timestamp", "timestamp")])
api(D, "ExchangeRates", "Exchange rate table (ECB)", "https://api.frankfurter.app/latest?from={q}", "Base currency (e.g. USD, OMR not in ECB → use USD)", transform="q.upper()",
    fields=[("Base", "base"), ("Date", "date"), ("Rates", "rates")])
calc(D, "LoanCalculator", "Loan / installment calculator", [("P", "Loan amount"), ("rate", "Annual interest rate %"), ("years", "Years")],
     [("Monthly payment", "P*(rate/1200)/(1 - (1 + rate/1200)**(-years*12)) if rate else P/(years*12)", ""), ("Total paid", "(P*(rate/1200)/(1 - (1 + rate/1200)**(-years*12)) if rate else P/(years*12))*years*12", ""),
      ("Total interest", "(P*(rate/1200)/(1 - (1 + rate/1200)**(-years*12)) if rate else P/(years*12))*years*12 - P", "")])
calc(D, "CompoundInterest", "Compound interest & savings", [("P", "Starting amount"), ("pm", "Monthly deposit", 0), ("rate", "Annual return %", 5), ("years", "Years", 10)],
     [("Final balance", "P*(1 + rate/1200)**(years*12) + (pm*(((1 + rate/1200)**(years*12) - 1)/(rate/1200)) if rate else pm*years*12)", ""), ("Total deposited", "P + pm*years*12", ""),
      ("Profit", "P*(1 + rate/1200)**(years*12) + (pm*(((1 + rate/1200)**(years*12) - 1)/(rate/1200)) if rate else pm*years*12) - P - pm*years*12", ""), ("Doubling time (rule of 72)", "72/rate if rate else 0", "years")])
calc(D, "SavingsGoal", "Savings goal planner", [("goal", "Goal amount"), ("have", "Already saved", 0), ("months", "Months to reach it")],
     [("Save per month", "(goal - have)/months", ""), ("Save per week", "(goal - have)/months*12/52", ""), ("Save per day", "(goal - have)/months*12/365", "")])
calc(D, "TipSplitter", "Bill split & tip", [("bill", "Bill total"), ("tip", "Tip %", 10), ("people", "People", 2)],
     [("Tip", "bill*tip/100", ""), ("Total", "bill*(1 + tip/100)", ""), ("Per person", "bill*(1 + tip/100)/people", "")])
calc(D, "DiscountCalc", "Discount & VAT calculator", [("price", "Price"), ("disc", "Discount %", 0), ("vat", "VAT %", 5)],
     [("Discount amount", "price*disc/100", ""), ("After discount", "price*(1 - disc/100)", ""), ("VAT", "price*(1 - disc/100)*vat/100", ""), ("Final price", "price*(1 - disc/100)*(1 + vat/100)", ""),
      ("Price without VAT (if price incl.)", "price/(1 + vat/100)", "")])
calc(D, "SalaryConverter", "Salary converter", [("monthly", "Monthly salary"), ("hours", "Work hours per week", 40)],
     [("Yearly", "monthly*12", ""), ("Weekly", "monthly*12/52", ""), ("Daily (5-day week)", "monthly*12/260", ""), ("Hourly", "monthly*12/(52*hours)", "")])
calc(D, "ProfitMargin", "Profit margin & markup", [("cost", "Cost"), ("price", "Selling price")],
     [("Profit", "price - cost", ""), ("Margin", "(price - cost)/price*100", "%"), ("Markup", "(price - cost)/cost*100", "%")])
calc(D, "GPACalculator", "Weighted grade / GPA", [("g1", "Grade 1"), ("w1", "Credits 1", 3), ("g2", "Grade 2"), ("w2", "Credits 2", 3), ("g3", "Grade 3", 0), ("w3", "Credits 3", 0), ("g4", "Grade 4", 0), ("w4", "Credits 4", 0)],
     [("Weighted average", "(g1*w1 + g2*w2 + g3*w3 + g4*w4)/(w1 + w2 + w3 + w4)", "")])
calc(D, "CookingConverter", "Cooking converter", [("cups", "Cups", 1), ("tbsp", "Tablespoons", 0), ("oven", "Oven °F (0 = skip)", 350)],
     [("Cups in mL", "cups*236.588", "mL"), ("Tbsp in mL", "tbsp*14.787", "mL"), ("Flour (cups→g)", "cups*120", "g"), ("Sugar (cups→g)", "cups*200", "g"), ("Butter (cups→g)", "cups*227", "g"), ("Oven", "(oven - 32)*5/9", "°C")])
calc(D, "SleepCalculator", "Sleep cycle calculator", [("h", "Wake-up hour (0-23)", 6), ("m", "Wake-up minute", 30)],
     [("Bed for 6 cycles (9h)", "((h*60 + m - 9*60 - 15) % 1440)/60", "h (decimal)"), ("Bed for 5 cycles (7.5h)", "((h*60 + m - 450 - 15) % 1440)/60", "h (decimal)"), ("Bed for 4 cycles (6h)", "((h*60 + m - 360 - 15) % 1440)/60", "h (decimal)")],
     sub="Results include 15 min to fall asleep (e.g. 22.75 = 22:45)")
tool(D, "Stopwatch", r'''
def main():
    banner("Stopwatch", "Enter = lap • q + Enter = stop")
    t0 = time.time(); last = t0; n = 0
    while True:
        s = input()
        now = time.time(); n += 1
        print(f"\033[A  {Y}Lap {n:>2}{W}  {G}{now - last:8.2f}s{W}   total {now - t0:8.2f}s")
        last = now
        if s.strip().lower() == "q":
            break


main()
''')
tool(D, "CountdownTimer", r'''
def main():
    banner("Countdown timer / Pomodoro")
    s = ask("Minutes (or 'p' for 25/5 Pomodoro)")
    plan = [(25, "Focus"), (5, "Break")] * 4 if s.lower() == "p" else [(float(s), "Timer")]
    try:
        for mins, lab in plan:
            end = time.time() + mins * 60
            while time.time() < end:
                left = int(end - time.time())
                print(f"\r  {R if lab == 'Focus' else G}{BOLD}{lab}{W}  {left // 60:02d}:{left % 60:02d}  ", end="", flush=True)
                time.sleep(0.5)
            print(f"\n  {G}✔ {lab} done{W}\a")
            subprocess.run(["termux-notification", "--title", "M7L Timer", "--content", f"{lab} finished"], capture_output=True)
            subprocess.run(["termux-vibrate", "-d", "800"], capture_output=True)
    except KeyboardInterrupt:
        print()


main()
''')
tool(D, "NotesApp", r'''
NOTES = os.path.expanduser("~/.m7l/notes.json")


def load():
    try:
        return json.load(open(NOTES, encoding="utf-8"))
    except Exception:
        return []


def store(n):
    os.makedirs(os.path.dirname(NOTES), exist_ok=True); json.dump(n, open(NOTES, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def main():
    banner("Notes", "a = add • <n> = read • d<n> = delete • s = search • e = export • 0 = back")
    while True:
        n = load()
        for i, x in enumerate(n, 1):
            print(f"  {R}{i:>2}.{W} {BOLD}{short(x['title'], 40)}{W}  {C}{x['date']}{W}")
        c = ask("Command")
        if c == "q":
            break
        if c == "a":
            t = ask("Title"); print(f"{Y}Body (END on its own line):{W}"); body = []
            while True:
                l = input()
                if l == "END":
                    break
                body.append(l)
            n.append({"title": t, "body": "\n".join(body), "date": time.strftime("%Y-%m-%d %H:%M")}); store(n)
        elif c.isdigit() and 0 < int(c) <= len(n):
            print(f"\n{BOLD}{n[int(c) - 1]['title']}{W}\n{n[int(c) - 1]['body']}\n")
        elif c.startswith("d") and c[1:].isdigit():
            n.pop(int(c[1:]) - 1); store(n); ok("Deleted")
        elif c == "s":
            k = ask("Search").lower()
            for i, x in enumerate(n, 1):
                if k in (x["title"] + x["body"]).lower():
                    print(f"  {G}{i}. {x['title']}{W}")
        elif c == "e":
            save("notes.txt", "\n\n".join(f"# {x['title']} ({x['date']})\n{x['body']}" for x in n))


main()
''')
tool(D, "TodoList", r'''
F = os.path.expanduser("~/.m7l/todo.json")


def load():
    try:
        return json.load(open(F))
    except Exception:
        return []


def main():
    banner("To-do list", "text = add • <n> = done/undo • d<n> = delete • c = clear done • 0 = back")
    while True:
        t = load()
        for i, x in enumerate(t, 1):
            print(f"  {R}{i:>2}.{W} {G + '✔' if x['done'] else Y + '○'}{W} {C if x['done'] else ''}{x['text']}{W}")
        c = ask("")
        if c == "q":
            break
        if c.isdigit() and 0 < int(c) <= len(t):
            t[int(c) - 1]["done"] ^= True
        elif c.startswith("d") and c[1:].isdigit():
            t.pop(int(c[1:]) - 1)
        elif c == "c":
            t = [x for x in t if not x["done"]]
        elif c:
            t.append({"text": c, "done": False})
        os.makedirs(os.path.dirname(F), exist_ok=True); json.dump(t, open(F, "w"), ensure_ascii=False)
        os.system("clear")


main()
''')
tool(D, "ExpenseTracker", r'''
import csv
F = os.path.expanduser("~/.m7l/expenses.csv")


def rows():
    try:
        return list(csv.reader(open(F, encoding="utf-8")))
    except Exception:
        return []


def main():
    banner("Expense tracker", "a = add • r = report • l = list • e = export • 0 = back")
    while True:
        c = ask("Command")
        if c == "q":
            break
        if c == "a":
            amt = num("Amount"); cat = ask("Category (food, transport, bills...)") or "other"; note = ask("Note")
            os.makedirs(os.path.dirname(F), exist_ok=True)
            with open(F, "a", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow([time.strftime("%Y-%m-%d"), f"{amt:.3f}", cat.lower(), note])
            ok("Saved")
        elif c == "l":
            for r in rows()[-30:]:
                print(f"  {C}{r[0]}{W} {G}{float(r[1]):>10.3f}{W} {Y}{r[2]:<12}{W} {r[3]}")
        elif c == "r":
            m = ask("Month YYYY-MM [this month]") or time.strftime("%Y-%m"); by = {}
            for r in rows():
                if r[0].startswith(m):
                    by[r[2]] = by.get(r[2], 0) + float(r[1])
            tot = sum(by.values()) or 1
            for k, v in sorted(by.items(), key=lambda x: -x[1]):
                print(f"  {Y}{k:<14}{W} {G}{v:>10.3f}{W} {'▇' * int(v / tot * 30)} {v / tot * 100:.0f}%")
            kv("TOTAL", f"{sum(by.values()):.3f}")
        elif c == "e":
            save("expenses.csv", open(F, encoding="utf-8").read())


main()
''')
tool(D, "HabitTracker", r'''
F = os.path.expanduser("~/.m7l/habits.json")


def main():
    banner("Habit tracker", "Mark today's habits and watch your streaks")
    try:
        h = json.load(open(F))
    except Exception:
        h = {}
    today = time.strftime("%Y-%m-%d")
    while True:
        for i, (name, days) in enumerate(h.items(), 1):
            streak, d = 0, time.time()
            while time.strftime("%Y-%m-%d", time.localtime(d)) in days:
                streak += 1; d -= 86400
            last7 = "".join("■" if time.strftime("%Y-%m-%d", time.localtime(time.time() - k * 86400)) in days else "□" for k in range(6, -1, -1))
            print(f"  {R}{i}.{W} {name:<20} {G}{last7}{W}  🔥{streak}")
        c = ask("<n> = done today • a = add habit • 0 = back")
        if c == "q":
            break
        if c == "a":
            h[ask("Habit name")] = []
        elif c.isdigit() and 0 < int(c) <= len(h):
            k = list(h)[int(c) - 1]
            h[k] = sorted(set(h[k]) ^ {today})
        os.makedirs(os.path.dirname(F), exist_ok=True); json.dump(h, open(F, "w"), ensure_ascii=False)
        os.system("clear")


main()
''')
api(D, "RandomQuote", "Inspirational quote", "https://zenquotes.io/api/random{q}", "Press Enter", quote=False, transform="''", fields=[("Quote", "0.q"), ("Author", "0.a")])
api(D, "RandomJoke", "Random joke", "https://official-joke-api.appspot.com/random_joke{q}", "Press Enter", quote=False, transform="''", fields=[("Setup", "setup"), ("Punchline", "punchline")])
api(D, "RandomFact", "Random useless fact", "https://uselessfacts.jsph.pl/api/v2/facts/random?language=en{q}", "Press Enter", quote=False, transform="''", fields=[("Fact", "text"), ("Source", "source_url")])
api(D, "AdviceSlip", "Random advice", "https://api.adviceslip.com/advice{q}", "Press Enter", quote=False, transform="''", fields=[("Advice", "slip.advice")])
tool(D, "TriviaQuiz", r'''
import html as H


def main():
    banner("Trivia quiz", "Questions from Open Trivia DB")
    d = jget("https://opentdb.com/api.php?amount=10&type=multiple")
    score = 0
    for i, q in enumerate(d["results"], 1):
        opts = q["incorrect_answers"] + [q["correct_answer"]]; random.shuffle(opts)
        print(f"\n {Y}{i}. [{H.unescape(q['category'])}]{W} {BOLD}{H.unescape(q['question'])}{W}")
        for j, o in enumerate(opts, 1):
            print(f"    {j}) {H.unescape(o)}")
        a = ask("Answer 1-4")
        if a.isdigit() and 0 < int(a) <= 4 and opts[int(a) - 1] == q["correct_answer"]:
            score += 1; ok("Correct!")
        else:
            err("Answer: " + H.unescape(q["correct_answer"]))
    print(f"\n {G}{BOLD}Score: {score}/10{W}")


main()
''')
tool(D, "TypingTest", r'''
TEXTS = ["the quick brown fox jumps over the lazy dog while the sun sets slowly behind the hills",
         "practice makes progress and small steps every day lead to big results over time",
         "a terminal is a powerful tool when you learn the commands and use them with care",
         "never share your passwords and always enable two factor authentication on accounts"]


def main():
    banner("Typing speed test")
    while True:
        t = random.choice(TEXTS)
        print(f"\n  {C}{t}{W}\n"); input(f"{Y}Press Enter, then type the text...{W}")
        t0 = time.time(); s = input("> "); dt_ = time.time() - t0
        correct = sum(1 for a, b in zip(s, t) if a == b)
        kv("Speed", f"{len(s.split()) / dt_ * 60:.0f} WPM"); kv("Accuracy", f"{correct / len(t) * 100:.0f}%")
        if not again():
            break


main()
''')
tool(D, "MathPractice", r'''
def main():
    banner("Mental math practice", "10 questions – how fast are you?")
    lvl = int(ask("Level 1-3 [1]") or 1); good = 0; t0 = time.time()
    for i in range(10):
        a, b = random.randint(2, 10 ** lvl), random.randint(2, 10 ** lvl); op = random.choice("+-*")
        if op == "*":
            b = random.randint(2, 12 * lvl)
        r = eval(f"{a}{op}{b}")
        x = ask(f"{i + 1}) {a} {op} {b} =")
        if x.lstrip("-").isdigit() and int(x) == r:
            good += 1; ok("✔")
        else:
            err(f"{r}")
    kv("Score", f"{good}/10 in {time.time() - t0:.0f}s")


main()
''')
tool(D, "NumberGuess", r'''
def main():
    banner("Guess the number")
    n = random.randint(1, 100); tries = 0
    while True:
        g = ask("Guess 1-100")
        if not g.isdigit():
            continue
        tries += 1; g = int(g)
        if g == n:
            ok(f"Correct in {tries} tries!"); break
        print(f"  {Y}{'Higher ↑' if g < n else 'Lower ↓'}{W}")


main()
''')
tool(D, "TicTacToe", r'''
WINS = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]


def win(b, p):
    return any(all(b[i] == p for i in w) for w in WINS)


def best(b, p):
    o = "O" if p == "X" else "X"
    if win(b, "O"):
        return 1, None
    if win(b, "X"):
        return -1, None
    if " " not in b:
        return 0, None
    res = []
    for i in range(9):
        if b[i] == " ":
            b[i] = p; s, _ = best(b, o); b[i] = " "; res.append((s, i))
    return max(res) if p == "O" else min(res)


def draw(b):
    os.system("clear")
    for r in range(3):
        print("   " + " │ ".join((G if c == "X" else R if c == "O" else C) + (c if c != " " else str(r * 3 + j + 1)) + W for j, c in enumerate(b[r * 3:r * 3 + 3])))
        if r < 2:
            print("  ───┼───┼───")


def main():
    b = [" "] * 9
    while True:
        draw(b)
        m = ask("Your move 1-9 (you are X)")
        if not m.isdigit() or not 1 <= int(m) <= 9 or b[int(m) - 1] != " ":
            continue
        b[int(m) - 1] = "X"
        if win(b, "X") or " " not in b:
            break
        b[best(b, "O")[1]] = "O"
        if win(b, "O"):
            break
    draw(b)
    print(f"\n  {BOLD}{'You win!' if win(b, 'X') else 'M7L AI wins!' if win(b, 'O') else 'Draw!'}{W}")


main()
''')
tool(D, "SnakeGame", r'''
import curses


def game(s):
    curses.curs_set(0); s.timeout(110); h, w = s.getmaxyx()
    snake = [(h // 2, w // 4 + i) for i in range(3, 0, -1)]; d = (0, 1); food = (h // 2, w // 2); score = 0
    keys = {curses.KEY_UP: (-1, 0), curses.KEY_DOWN: (1, 0), curses.KEY_LEFT: (0, -1), curses.KEY_RIGHT: (0, 1), ord("w"): (-1, 0), ord("s"): (1, 0), ord("a"): (0, -1), ord("d"): (0, 1)}
    while True:
        k = s.getch()
        if k == ord("q"):
            break
        if k in keys and (keys[k][0] != -d[0] or keys[k][1] != -d[1]):
            d = keys[k]
        head = (snake[0][0] + d[0], snake[0][1] + d[1])
        if head in snake or not (1 <= head[0] < h - 1 and 0 <= head[1] < w - 1):
            break
        snake.insert(0, head)
        if head == food:
            score += 1
            while food in snake:
                food = (random.randint(1, h - 2), random.randint(0, w - 2))
        else:
            snake.pop()
        s.erase(); s.addstr(0, 0, f" M7L SNAKE  score {score}  (w a s d / arrows, q quit) "[:w - 1])
        s.addstr(food[0], food[1], "●")
        for y, x in snake:
            s.addstr(y, x, "█")
        s.refresh()
    return score


def main():
    sc = curses.wrapper(game)
    print(f"\n  {G}{BOLD}Game over – score {sc}{W}")


main()
''')
tool(D, "Game2048", r'''
def move(b):
    out, sc = [], 0
    for r in b:
        t = [x for x in r if x]; i = 0; n = []
        while i < len(t):
            if i + 1 < len(t) and t[i] == t[i + 1]:
                n.append(t[i] * 2); sc += t[i] * 2; i += 2
            else:
                n.append(t[i]); i += 1
        out.append(n + [0] * (4 - len(n)))
    return out, sc


def rot(b):
    return [list(r) for r in zip(*b[::-1])]


def add(b):
    e = [(i, j) for i in range(4) for j in range(4) if not b[i][j]]
    if e:
        i, j = random.choice(e); b[i][j] = 4 if random.random() < 0.1 else 2


def main():
    b = [[0] * 4 for _ in range(4)]; add(b); add(b); score = 0
    cols = {0: C, 2: W, 4: Y, 8: G, 16: G, 32: B, 64: M, 128: R, 256: R, 512: R, 1024: Y, 2048: G}
    while True:
        os.system("clear"); print(f"  {BOLD}M7L 2048{W}   score {score}\n")
        for r in b:
            print("  " + " ".join(f"{cols.get(x, R)}{(str(x) if x else '·'):>5}{W}" for x in r) + "\n")
        k = ask("w a s d (0 = back)").lower()
        if k == "q":
            break
        n = {"a": 0, "s": 1, "d": 2, "w": 3}.get(k)
        if n is None:
            continue
        t = b
        for _ in range(n):
            t = rot(t)
        t, sc = move(t)
        for _ in range((4 - n) % 4):
            t = rot(t)
        if t != b:
            b = t; score += sc; add(b)
        if any(2048 in r for r in b):
            ok("2048! You win"); break


main()
''')
pyfn(D, "DiceCoin", "Dice, coin & random picker", "d6 / 2d20 / coin / pick a,b,c", r'''
def run(s):
    sr = random.SystemRandom(); s = s.lower().strip()
    if s == "coin":
        kv("Coin", sr.choice(["Heads / ملك", "Tails / كتابة"]))
    elif s.startswith("pick"):
        kv("Picked", sr.choice([x.strip() for x in s[4:].split(",") if x.strip()]))
    else:
        n, _, f = s.partition("d"); r = [sr.randint(1, int(f)) for _ in range(int(n or 1))]
        kv("Rolls", r); kv("Total", sum(r))
''')
pyfn(D, "UserAgentParser", "User-Agent parser", "User-Agent string", r'''
def run(s):
    os_ = next((n for p, n in ((r"Android ([\d.]+)", "Android"), (r"iPhone OS ([\d_]+)", "iOS"), (r"Windows NT ([\d.]+)", "Windows"), (r"Mac OS X ([\d_]+)", "macOS"), (r"Linux", "Linux")) if re.search(p, s)), "?")
    br = next((f"{n} {re.search(p, s).group(1)}" for p, n in ((r"Edg/([\d.]+)", "Edge"), (r"OPR/([\d.]+)", "Opera"), (r"SamsungBrowser/([\d.]+)", "Samsung Internet"), (r"Chrome/([\d.]+)", "Chrome"), (r"Firefox/([\d.]+)", "Firefox"), (r"Version/([\d.]+).*Safari", "Safari")) if re.search(p, s)), "?")
    kv("OS", os_); kv("Browser", br); kv("Mobile", "yes" if "Mobile" in s else "no"); kv("Bot", "yes" if re.search(r"bot|crawl|spider", s, re.I) else "no")
    m = re.search(r";\s*([^;)]+)\s+Build/", s)
    if m:
        kv("Device model", m.group(1))
''')
pyfn(D, "LuhnChecker", "Luhn checksum (IMEI / card number format)", "Digits", r'''
def run(s):
    d = [int(c) for c in re.sub(r"\D", "", s)]
    tot = sum(x if i % 2 == 0 else (x * 2 - 9 if x * 2 > 9 else x * 2) for i, x in enumerate(reversed(d)))
    kv("Digits", len(d)); kv("Luhn valid", tot % 10 == 0, G if tot % 10 == 0 else R)
    body = d[:-1]; t2 = sum(x if i % 2 else (x * 2 - 9 if x * 2 > 9 else x * 2) for i, x in enumerate(reversed(body)))
    kv("Correct check digit", (10 - t2 % 10) % 10)
''')
pyfn(D, "IBANValidator", "IBAN validator", "IBAN", r'''
L = {"OM": 23, "AE": 23, "SA": 24, "KW": 30, "QA": 29, "BH": 22, "JO": 30, "EG": 29, "GB": 22, "DE": 22, "FR": 27, "TR": 26, "NL": 18, "ES": 24, "IT": 27}


def run(s):
    i = re.sub(r"\s", "", s).upper()
    n = int("".join(str(int(c, 36)) for c in i[4:] + i[:4]))
    good = n % 97 == 1
    kv("Country", i[:2]); kv("Length", f"{len(i)} (expected {L.get(i[:2], '?')})"); kv("Checksum", "VALID" if good else "INVALID", G if good else R)
    kv("Formatted", " ".join(i[k:k + 4] for k in range(0, len(i), 4)))
''')
