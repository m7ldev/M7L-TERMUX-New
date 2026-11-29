#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - WebOSINT
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "All archived URLs of a domain (Wayback)": "كل الروابط المؤرشفة لدومين (Wayback)", "Analytics / AdSense IDs (find sites of the same owner)": "معرّفات Analytics / AdSense (لقى مواقع لنفس المالك)", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "Crawl a website (30 pages) for emails, phones & social accounts": "زحف على موقع (30 صفحة) لاستخراج الإيميلات والأرقام والحسابات", "Detected": "تم الكشف", "Domain": "الدومين", "Domain (e.g. example.com)": "الدومين (مثل example.com)", "Domain or name": "دومين أو اسم", "Emails": "الإيميلات", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Exit": "خروج", "External (": "خارجي (", "External domains": "دومينات خارجية", "Extract all links from a page": "استخراج كل الروابط من صفحة", "Favicon": "الأيقونة", "Favicon hash (find same servers on Shodan)": "بصمة الأيقونة (لقى سيرفرات مشابهة على Shodan)", "Fetching": "جاري جلب", "Fetching from the Internet Archive ...": "جاري الجلب من أرشيف الإنترنت ...", "Final URL": "الرابط النهائي", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "Forms": "النماذج", "Generator": "المولّد", "Google Dork Builder": "منشئ Google Dork", "HTML comments": "تعليقات HTML", "Index:": "الفهرس:", "Instagram:": "انستقرام:", "Internal (": "داخلي (", "JS files": "ملفات JS", "JS files (": "ملفات JS (", "JavaScript files & API paths (your site / bug bounty)": "ملفات JavaScript ومسارات API (موقعك / bug bounty)", "No tracking IDs in the HTML": "ما فيه معرّفات تتبع في الصفحة", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "Old URLs of a site from Common Crawl": "روابط قديمة لموقع من Common Crawl", "Page URL": "رابط الصفحة", "Paths found (": "المسارات اللي لقيتها (", "Phones": "الأرقام", "Powered by": "مبني على", "Press Enter": "اضغط Enter", "Ready-made search queries for a domain or name": "روابط بحث جاهزة لدومين أو اسم", "Save all? (y/N)": "تحفظ الكل؟ (y/N)", "Save? (y/N)": "تحفظ؟ (y/N)", "Saved": "تم الحفظ", "Saved →": "تم الحفظ ←", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Search dorks for YOUR domain (exposed files, logins)": "روابط بحث لدومينك (ملفات مكشوفة، صفحات دخول)", "Server": "السيرفر", "Social accounts": "الحسابات", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Technologies": "التقنيات", "Telegram:": "تيليجرام:", "Title": "العنوان", "URLs": "روابط", "Units:": "الوحدات:", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "Website": "الموقع", "Website URL": "رابط الموقع", "Website recon (passive page analysis)": "استطلاع موقع (تحليل الصفحة بدون تدخل)", "Website technology detector": "كاشف تقنيات المواقع", "Your domain": "دومينك", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "file": "الملف", "folder": "المجلد", "logo image (PNG)": "صورة الشعار (PNG)", "mmh3 hash": "بصمة mmh3", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "music (optional)": "الموسيقى (اختياري)", "nothing known": "ما فيه شي معروف", "pages": "صفحة", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "result(s)": "نتيجة", "subtitle": "ترجمة", "tools  •  type a number": "أداة  •  اكتب رقم", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


def _t(s):
    """English text -> Arabic when the app language is Arabic."""
    if not _AR or not isinstance(s, str):
        return s
    k = s.strip()
    v = _TR.get(k)
    if v is None:
        return s
    i = len(s) - len(s.lstrip())
    j = len(s.rstrip())
    return s[:i] + v + s[j:]

R = '\x1b[31m'
G = '\x1b[32m'
Y = '\x1b[33m'
B = '\x1b[34m'
M = '\x1b[35m'
C = '\x1b[36m'
W = '\x1b[0m'
BOLD = '\x1b[1m'
_UI = os.environ.get('M7L_UI') == '1'

def _ui(kind, **k):
    import json as _j
    k['t'] = kind
    sys.stdout.write('\n\x1e' + _j.dumps(k, ensure_ascii=False, default=str) + '\n')
    sys.stdout.flush()

def banner(title, sub=''):
    if _UI:
        _ui('banner', title=str(title), sub=str(sub or ''))
        return
    os.system('clear')
    print(f'{R}{BOLD}★ M7L TEAM TOOLS{W} {C}| {title}{W}')
    if sub:
        print(f'{Y}{sub}{W}')
    print(f"{Y}{_t('Instagram:')}{W} {C}m7l.misoz{W}   {Y}{_t('Telegram:')}{W} {C}m7lmisoz{W}")
    print(f'{G}' + '-' * 46 + f'{W}\n')

def ask(prompt):
    try:
        if _UI:
            _ui('ask', p=str(prompt))
            return input().strip()
        return input(f'{M}➜ {prompt}: {W}').strip()
    except (EOFError, KeyboardInterrupt):
        print()
        sys.exit(0)

def out_dir():
    """Where results are saved: the folder chosen with the 📁 button, else Download/M7L TERMUX."""
    here = os.path.dirname(os.path.abspath(__file__))
    cwd = os.getcwd()
    if os.path.abspath(cwd) != here:
        return cwd
    for d in ('/sdcard/Download/M7L TERMUX', os.path.expanduser('~/storage/downloads/M7L TERMUX')):
        try:
            os.makedirs(d, exist_ok=True)
            test = os.path.join(d, '.m7l_test')
            open(test, 'w').close()
            os.remove(test)
            return d
        except Exception:
            pass
    d = os.path.expanduser('~/M7L TERMUX')
    os.makedirs(d, exist_ok=True)
    return d

def resolver():
    """dnspython resolver that works on Android (no /etc/resolv.conf)."""
    import importlib
    r = importlib.import_module('dns.resolver').Resolver(configure=False)
    r.nameservers = ['8.8.8.8', '1.1.1.1', '9.9.9.9']
    r.lifetime = 8
    return r

def readsys(path):
    """Read a /proc or /sys file; Android blocks some for apps -> try root (su)."""
    try:
        return open(path).read()
    except Exception:
        r = subprocess.run(['su', '-c', 'cat ' + path], capture_output=True, text=True, timeout=8)
        if r.returncode == 0 and r.stdout:
            return r.stdout
        raise

def ok(msg):
    _ui('ok', m=str(msg)) if _UI else print(f'{G}✔ {msg}{W}')

def err(msg):
    _ui('err', m=str(msg)) if _UI else print(f'{R}✖ {msg}{W}')

def info(msg):
    _ui('info', m=str(msg)) if _UI else print(f'{C}• {msg}{W}')
import json, math, time, socket, ssl, re, random, hashlib, base64, urllib.request, urllib.parse, urllib.error
UA = 'Mozilla/5.0 (Linux; Android 14) M7L-Termux'

def _drop_dead_proxy():
    """A proxy variable points to a proxy that is not running -> remove it, so requests go direct."""
    p = os.environ.get('https_proxy') or os.environ.get('http_proxy') or os.environ.get('HTTPS_PROXY')
    m = re.match('^\\w+://([^:/]+):(\\d+)', p or '')
    if not m:
        return
    try:
        socket.create_connection((m.group(1), int(m.group(2))), 1.5).close()
    except Exception:
        for k in ('http_proxy', 'https_proxy', 'HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY', 'all_proxy', 'M7L_TOR'):
            os.environ.pop(k, None)
_drop_dead_proxy()

def fetch(url, data=None, headers=None, timeout=25, raw=False, method=None):
    h = {'User-Agent': UA, 'Accept': '*/*'}
    h.update(headers or {})
    if isinstance(data, dict):
        data = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        b = r.read()
    return b if raw else b.decode('utf-8', 'replace')

def jget(url, **k):
    k.setdefault('headers', {})['Accept'] = 'application/json'
    return json.loads(fetch(url, **k))

def save(name, text):
    p = os.path.join(out_dir(), name)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(text)
    ok(f"{_t('Saved: ')}{p}")
    return p

def dig(o, path):
    for part in str(path).split('.'):
        if part == '':
            continue
        if isinstance(o, list):
            try:
                o = o[int(part)]
            except (ValueError, IndexError):
                return None
        elif isinstance(o, dict):
            o = o.get(part)
        else:
            return None
        if o is None:
            return None
    return o

def short(v, n=110):
    if isinstance(v, (dict, list)):
        v = json.dumps(v, ensure_ascii=False)
    v = re.sub('<[^>]+>', '', str(v)).replace('\n', ' ').strip()
    return v if len(v) <= n else v[:n - 1] + '…'

def flat(o, pre='', out=None, depth=0):
    out = [] if out is None else out
    if isinstance(o, dict) and depth < 4:
        for k, v in o.items():
            flat(v, f'{pre}.{k}' if pre else str(k), out, depth + 1)
    elif isinstance(o, list) and depth < 4 and o and isinstance(o[0], (dict, list)):
        for i, v in enumerate(o[:5]):
            flat(v, f'{pre}[{i}]', out, depth + 1)
    else:
        out.append((pre or 'value', o))
    return out

def show(o, limit=70):
    rows = [r for r in flat(o) if r[1] not in (None, '', [], {})]
    for k, v in rows[:limit]:
        if _UI:
            _ui('kv', k=str(k), v=short(v, 400))
            continue
        print(f'  {Y}{k}{W}: {short(v)}')
    if len(rows) > limit:
        info(f"... {len(rows) - limit}{_t(' more fields (save to see all)')}")

def kv(label, value, col=None):
    if _UI:
        _ui('kv', k=str(label), v=str(value))
        return
    print(f'  {Y}{label:<22}{W} {col or G}{value}{W}')
_ask_plain = ask

def m7l_take_folder():
    """📁 button on the top bar: the app saved the chosen folder -> work there."""
    try:
        d = open(os.path.expanduser('~/.m7l/picked_folder'), encoding='utf-8').read().strip()
        os.chdir(d)
        print(f"\n  {G}{_t('📁 Folder: ')}{d}{W}")
    except Exception as e:
        err(f"{_t('Folder: ')}{e}")

def num(prompt, default=None):
    while True:
        s = _ask_plain(prompt + (f' [{default}]' if default is not None else ''))
        if s == '@@M7L_FOLDER':
            m7l_take_folder()
            continue
        if s.lower() in ('q', 'b', 'exit', 'quit', 'back', '@@m7l_back'):
            sys.exit(0)
        if s == '' and default is not None:
            return float(default)
        try:
            return float(eval(s.replace('^', '**'), {'__builtins__': {}}, vars(math)))
        except Exception:
            err(_t('Enter a number (you can use pi, e, sqrt(2), 2e3 ...)'))

def fmt(x):
    if isinstance(x, bool):
        return str(x)
    if isinstance(x, (int, float)):
        if x != 0 and (abs(x) >= 1000000000.0 or abs(x) < 0.0001):
            return f'{x:.6g}'
        return f'{x:,.6f}'.rstrip('0').rstrip('.')
    return str(x)

def again():
    return ask(_t('Enter = again, 0 = back')).lower() not in ('q', 'n', 'exit', 'quit')

def chosen_dir():
    """The folder picked with the 📁 button at the top (the tool restarts inside it)."""
    here = os.path.dirname(os.path.abspath(globals().get('__file__', '.')))
    cwd = os.getcwd()
    return cwd if os.path.abspath(cwd) != here and os.path.isdir(cwd) else None

def browse(exts=None, what='file', folders=False):
    """Numbered list of files (or sub-folders) in the 📁 folder. Returns a path or None."""
    if os.environ.get('M7L_FORM'):
        c = ask(_t('Number (0 = back)')).strip().strip('\'"')
        p = os.path.expanduser(c)
        return p if c and os.path.exists(p) else None
    d = chosen_dir()
    if not d:
        print(f"  {Y}📁 {_t('Tap the folder button at the top and choose the folder of your files')}{W}")
        print(f"  {C}{_t('   (showing Download for now)')}{W}")
        d = '/sdcard/Download' if os.path.isdir('/sdcard/Download') else os.path.expanduser('~')
    else:
        print(f'  {G}📁 {d}{W}')
    try:
        names = os.listdir(d)
    except Exception as e:
        err(f"""{_t("Can't open the folder (")}{e}{_t(') – allow storage permission in Settings')}""")
        return None
    if folders:
        items = [os.path.join(d, n) for n in names if os.path.isdir(os.path.join(d, n)) and (not n.startswith('.'))]
        items.sort(key=lambda p: p.lower())
        items = [d] + items
    else:
        items = [os.path.join(d, n) for n in names if os.path.isfile(os.path.join(d, n)) and (not n.startswith('.')) and (not exts or n.lower().endswith(exts))]
        items.sort(key=lambda p: -os.path.getmtime(p))
    if not items:
        err(_t('Nothing here – tap 📁 and choose another folder'))
        return None
    for i, p in enumerate(items[:60], 1):
        if folders:
            print(f"  {R}{i:>2}{W}) {(_t('(this folder) ') if p == d else '')}{os.path.basename(p) or p}/")
        else:
            size = os.path.getsize(p)
            sz = f'{size / 1048576:.1f} MB' if size > 1048576 else f'{size / 1024:.0f} KB'
            print(f'  {R}{i:>2}{W}) {short(os.path.basename(p), 52):<52} {C}{sz}{W}')
    c = ask(_t('Number (0 = back)')).strip().strip('\'"')
    if c.isdigit() and 0 < int(c) <= len(items[:60]):
        return items[int(c) - 1]
    p = os.path.expanduser(c)
    if c and os.path.exists(p):
        return p
    return None

def loop(prompt, fn, allow_empty=False):
    wants_file = any((w in prompt.lower() for w in ('file path', 'photo path', 'csv file', 'markdown file', 'path')))
    wants_dir = 'folder' in prompt.lower() and (not wants_file)
    hint = '  (Enter = pick from 📁 folder, 0 = back)' if wants_file or wants_dir else '  (0 = back)'
    while True:
        s = ask(_t(prompt) + _t(hint))
        if s.lower() in ('q', 'exit', 'quit'):
            break
        if not s and wants_file:
            s = browse(None, 'file') or ''
        elif not s and wants_dir:
            s = browse(None, 'folder', folders=True) or ''
        if not s and (not allow_empty):
            continue
        try:
            fn(s)
        except KeyboardInterrupt:
            print()
        except urllib.error.HTTPError as e:
            err(f'HTTP {e.code}: {e.reason}')
        except Exception as e:
            err(str(e))
        print()
SUITE_TITLE = 'Website OSINT  |  تحليل المواقع'
SUBS = [('TechDetect', 'Website technology detector', 'def page(u):\n    u = u if u.startswith(\'http\') else \'https://\' + u\n    with urllib.request.urlopen(urllib.request.Request(u, headers={\'User-Agent\': UA}), timeout=20) as r:\n        return (r.geturl(), dict(r.headers), r.read(2000000).decode(\'utf-8\', \'replace\'))\nSIG = {\'WordPress\': \'wp-content|wp-includes\', \'Joomla\': \'/media/jui/|joomla\', \'Drupal\': \'drupal-settings|/sites/default/\', \'Shopify\': \'cdn\\\\.shopify|Shopify\\\\.theme\', \'Wix\': \'wixstatic|_wixCIDX\', \'Squarespace\': \'squarespace\', \'Magento\': \'Mage\\\\.Cookies|/static/version\', \'Laravel\': \'laravel_session|XSRF-TOKEN\', \'Django\': \'csrfmiddlewaretoken\', \'Next.js\': \'__NEXT_DATA__|/_next/\', \'Nuxt\': \'__NUXT__\', \'React\': \'react(-dom)?(\\\\.min)?\\\\.js|data-reactroot\', \'Vue.js\': \'vue(\\\\.min)?\\\\.js|data-v-\', \'Angular\': \'ng-version|angular(\\\\.min)?\\\\.js\', \'jQuery\': \'jquery(\\\\.min)?\\\\.js\', \'Bootstrap\': \'bootstrap(\\\\.min)?\\\\.(css|js)\', \'Tailwind\': \'tailwind\', \'Google Analytics\': \'googletagmanager|google-analytics\', \'Facebook Pixel\': \'connect\\\\.facebook\\\\.net|fbq\\\\(\', \'Cloudflare\': \'cdn-cgi|cloudflare\', \'reCAPTCHA\': \'recaptcha\', \'Font Awesome\': \'font-?awesome\', \'Google Fonts\': \'fonts\\\\.googleapis\', \'Hotjar\': \'hotjar\', \'Stripe\': \'js\\\\.stripe\\\\.com\', \'PHP\': \'\\\\.php\'}\n\ndef run(s):\n    u, h, b = page(s)\n    blob = b + \' \'.join((f\'{k}: {v}\' for k, v in h.items()))\n    for k in (\'Server\', \'X-Powered-By\', \'X-Generator\', \'Via\'):\n        if h.get(k):\n            kv(k, h[k])\n    gen = re.search(\'<meta[^>]+name=["\\\\\\\']generator["\\\\\\\'][^>]+content=["\\\\\\\']([^"\\\\\\\']+)\', b, re.I)\n    if gen:\n        kv(_t(\'Generator\'), gen.group(1))\n    hits = [k for k, p in SIG.items() if re.search(p, blob, re.I)]\n    kv(_t(\'Detected\'), \', \'.join(hits) or \'nothing known\', G)\n\ndef main():\n    banner(_t(\'Website technology detector\'), \'\')\n    loop(\'Website\', run, False)\nmain()\n'), ('WebRecon', 'Website recon (passive page analysis)', 'TECH = {\'WordPress\': \'wp-content\', \'Shopify\': \'cdn.shopify\', \'Wix\': \'wix.com\', \'Squarespace\': \'squarespace\', \'Joomla\': \'joomla\', \'Drupal\': \'drupal\', \'React\': \'react\', \'Vue.js\': \'vue\', \'Angular\': \'ng-version\', \'Next.js\': \'__next\', \'Nuxt\': \'__nuxt\', \'jQuery\': \'jquery\', \'Bootstrap\': \'bootstrap\', \'Tailwind\': \'tailwind\', \'Google Analytics\': \'googletagmanager\', \'Facebook Pixel\': \'fbevents.js\', \'Cloudflare\': \'cloudflare\', \'reCAPTCHA\': \'recaptcha\', \'Laravel\': \'laravel\', \'Magento\': \'magento\', \'Ghost\': \'ghost\'}\n\ndef run(s):\n    u = s if s.startswith(\'http\') else \'https://\' + s\n    req = urllib.request.Request(u, headers={\'User-Agent\': UA})\n    with urllib.request.urlopen(req, timeout=20) as r:\n        h = r.read().decode(\'utf-8\', \'replace\')\n        hdr = dict(r.headers.items())\n        final = r.geturl()\n    low = h.lower()\n    kv(_t(\'Final URL\'), final)\n    kv(_t(\'Server\'), hdr.get(\'Server\', \'-\'))\n    kv(_t(\'Powered by\'), hdr.get(\'X-Powered-By\', \'-\'))\n    kv(_t(\'Title\'), short((re.search(\'<title[^>]*>(.*?)</title>\', h, re.I | re.S) or [None, \'-\'])[1], 80))\n    kv(_t(\'Technologies\'), \', \'.join((k for k, v in TECH.items() if v in low)) or \'-\')\n    gen = re.search(\'<meta[^>]+name=["\\\\\\\']generator["\\\\\\\'][^>]+content=["\\\\\\\'](.*?)["\\\\\\\']\', h, re.I)\n    kv(_t(\'Generator\'), gen.group(1) if gen else \'-\')\n    js = sorted({urllib.parse.urljoin(final, x) for x in re.findall(\'<script[^>]+src=["\\\\\\\'](.*?)["\\\\\\\']\', h, re.I)})\n    kv(_t(\'JS files\'), len(js))\n    for j in js[:15]:\n        print(f\'     {C}{short(j, 100)}{W}\')\n    links = {urllib.parse.urljoin(final, x) for x in re.findall(\'href=["\\\\\\\'](https?://[^"\\\\\\\']+)\', h)}\n    ext = sorted({urllib.parse.urlsplit(l).netloc for l in links if urllib.parse.urlsplit(l).netloc != urllib.parse.urlsplit(final).netloc})\n    kv(_t(\'External domains\'), f\'{len(ext)}: \' + \', \'.join(ext[:15]))\n    kv(_t(\'Emails\'), \', \'.join(sorted(set(re.findall(\'[\\\\w.+-]+@[\\\\w-]+\\\\.[a-z]{2,}\', h)))[:10]) or \'-\')\n    com = [c.strip() for c in re.findall(\'<!--(.*?)-->\', h, re.S) if len(c.strip()) > 5]\n    kv(_t(\'HTML comments\'), len(com))\n    for c in com[:5]:\n        print(f\'     {Y}{short(c, 100)}{W}\')\n    kv(_t(\'Forms\'), len(re.findall(\'<form\', low)))\n    kv(\'Iframes\', len(re.findall(\'<iframe\', low)))\n\ndef main():\n    banner(_t(\'Website recon (passive page analysis)\'), \'\')\n    loop(\'Website URL\', run, False)\nmain()\n'), ('SiteCrawlerContacts', 'Crawl a website (30 pages) for emails, phones & social accounts', 'SOC = (\'facebook.com\', \'instagram.com\', \'twitter.com\', \'x.com\', \'linkedin.com\', \'youtube.com\', \'tiktok.com\', \'t.me\', \'github.com\', \'snapchat.com\', \'wa.me\', \'pinterest.com\', \'threads.net\')\n\ndef run(s):\n    start = s if s.startswith(\'http\') else \'https://\' + s\n    host = urllib.parse.urlparse(start).netloc\n    todo, done = ([start], set())\n    emails, phones, socials = ({}, set(), set())\n    while todo and len(done) < 30:\n        u = todo.pop(0)\n        if u in done:\n            continue\n        done.add(u)\n        try:\n            h = fetch(u, timeout=12)\n        except Exception:\n            continue\n        print(f\'  {C}[{len(done):>2}]{W} {short(u, 80)}\')\n        for e in re.findall(\'[\\\\w.+-]+@[\\\\w-]+\\\\.[a-z]{2,}(?:\\\\.[a-z]{2,})?\', h, re.I):\n            if not e.lower().endswith((\'.png\', \'.jpg\', \'.webp\', \'.svg\', \'.gif\')):\n                emails.setdefault(e.lower(), u)\n        phones |= {re.sub(\'[^\\\\d+]\', \'\', t) for t in re.findall(\'tel:([+\\\\d\\\\s().-]{7,})\', h)}\n        for l in re.findall(\'href=["\\\\\\\']([^"\\\\\\\'#]+)\', h):\n            full = urllib.parse.urljoin(u, l)\n            if any((x in full for x in SOC)):\n                socials.add(full.split(\'?\')[0])\n            elif urllib.parse.urlparse(full).netloc == host and (not re.search(\'\\\\.(jpg|png|gif|pdf|zip|css|js|svg|webp|mp4)$\', full, re.I)) and (full not in done):\n                todo.append(full.split(\'#\')[0])\n    print()\n    ok(f"{len(done)}{_t(\' pages\')}")\n    for title, data in ((\'Emails\', [f\'{e}  {C}← {short(p, 50)}{W}\' for e, p in emails.items()]), (\'Phones\', sorted(phones)), (\'Social accounts\', sorted(socials))):\n        print(f\'\\n  {BOLD}{title} ({len(data)}){W}\')\n        for d in data:\n            print(f\'   {G}{d}{W}\')\n\ndef main():\n    banner(_t(\'Crawl a website (30 pages) for emails, phones & social accounts\'), \'\')\n    loop(\'Website URL\', run, False)\nmain()\n'), ('LinkExtractor', 'Extract all links from a page', 'def page(u):\n    u = u if u.startswith(\'http\') else \'https://\' + u\n    with urllib.request.urlopen(urllib.request.Request(u, headers={\'User-Agent\': UA}), timeout=20) as r:\n        return (r.geturl(), dict(r.headers), r.read(2000000).decode(\'utf-8\', \'replace\'))\n\ndef run(s):\n    u, h, b = page(s)\n    host = urllib.parse.urlsplit(u).netloc\n    links = sorted({urllib.parse.urljoin(u, l) for l in re.findall(\'href=["\\\\\\\']([^"\\\\\\\'#]+)\', b) if not l.startswith((\'javascript:\', \'mailto:\', \'tel:\'))})\n    inner = [l for l in links if urllib.parse.urlsplit(l).netloc == host]\n    outer = [l for l in links if l not in inner]\n    print(f"\\n  {BOLD}{_t(\'Internal (\')}{len(inner)}){W}")\n    [print(\'   \' + l) for l in inner[:60]]\n    print(f"\\n  {BOLD}{_t(\'External (\')}{len(outer)}){W}")\n    [print(\'   \' + l) for l in outer[:60]]\n    if ask(_t(\'Save all? (y/N)\')).lower() == \'y\':\n        save(\'links_\' + host + \'.txt\', \'\\n\'.join(links))\n\ndef main():\n    banner(_t(\'Extract all links from a page\'), \'\')\n    loop(\'Page URL\', run, False)\nmain()\n'), ('JSEndpoints', 'JavaScript files & API paths (your site / bug bounty)', 'def page(u):\n    u = u if u.startswith(\'http\') else \'https://\' + u\n    with urllib.request.urlopen(urllib.request.Request(u, headers={\'User-Agent\': UA}), timeout=20) as r:\n        return (r.geturl(), dict(r.headers), r.read(2000000).decode(\'utf-8\', \'replace\'))\n\ndef run(s):\n    u, h, b = page(s)\n    js = sorted({urllib.parse.urljoin(u, x) for x in re.findall(\'<script[^>]+src=["\\\\\\\']([^"\\\\\\\']+)\', b)})\n    eps = set()\n    for j in js[:25]:\n        try:\n            t = fetch(j, timeout=15)\n            eps |= set(re.findall(\'["\\\\\\\'](/(?:api|v\\\\d|graphql|rest|auth|admin|user)[\\\\w/\\\\-.?=&{}]*)["\\\\\\\']\', t))\n        except Exception:\n            pass\n    eps |= set(re.findall(\'["\\\\\\\'](/(?:api|v\\\\d|graphql)[\\\\w/\\\\-.?=&]*)["\\\\\\\']\', b))\n    print(f"  {BOLD}{_t(\'JS files (\')}{len(js)}){W}")\n    [print(\'   \' + x) for x in js]\n    print(f"\\n  {BOLD}{_t(\'Paths found (\')}{len(eps)}){W}")\n    [print(f\'   {G}{x}{W}\') for x in sorted(eps)[:150]]\n\ndef main():\n    banner(_t(\'JavaScript files & API paths (your site / bug bounty)\'), \'\')\n    loop(\'Website\', run, False)\nmain()\n'), ('TrackingIDs', 'Analytics / AdSense IDs (find sites of the same owner)', 'def page(u):\n    u = u if u.startswith(\'http\') else \'https://\' + u\n    with urllib.request.urlopen(urllib.request.Request(u, headers={\'User-Agent\': UA}), timeout=20) as r:\n        return (r.geturl(), dict(r.headers), r.read(2000000).decode(\'utf-8\', \'replace\'))\nP = {\'Google Analytics UA\': \'UA-\\\\d{4,10}-\\\\d{1,4}\', \'Google Analytics 4\': \'G-[A-Z0-9]{6,12}\', \'Google Tag Manager\': \'GTM-[A-Z0-9]{4,8}\', \'AdSense publisher\': \'ca-pub-\\\\d{10,20}|pub-\\\\d{10,20}\', \'Facebook Pixel\': \'fbq\\\\([\\\'\\\\"]init[\\\'\\\\"],\\\\s*[\\\'\\\\"](\\\\d{10,20})\', \'Yandex Metrika\': \'ym\\\\((\\\\d{5,12})\', \'Hotjar\': \'hjid:(\\\\d+)\', \'TikTok Pixel\': \'ttq\\\\.load\\\\([\\\'\\\\"]([A-Z0-9]+)\'}\n\ndef run(s):\n    u, h, b = page(s)\n    found = 0\n    for k, p in P.items():\n        for m in sorted(set(re.findall(p, b))):\n            found += 1\n            kv(k, m)\n            print(f\'     {C}https://www.google.com/search?q=%22{urllib.parse.quote(m)}%22{W}\')\n    if not found:\n        info(_t(\'No tracking IDs in the HTML\'))\n\ndef main():\n    banner(_t(\'Analytics / AdSense IDs (find sites of the same owner)\'), \'\')\n    loop(\'Website\', run, False)\nmain()\n'), ('WaybackURLs', 'All archived URLs of a domain (Wayback)', 'def run(s):\n    s = re.sub(\'^https?://\', \'\', s).split(\'/\')[0]\n    info(_t(\'Fetching from the Internet Archive ...\'))\n    rows = jget(f\'https://web.archive.org/cdx/search/cdx?url={s}/*&output=json&fl=original&collapse=urlkey&limit=5000\', timeout=90)\n    urls = [r[0] for r in rows[1:]]\n    exts = {}\n    for x in urls:\n        e = os.path.splitext(urllib.parse.urlsplit(x).path)[1].lower() or \'(page)\'\n        exts[e] = exts.get(e, 0) + 1\n    for e, n in sorted(exts.items(), key=lambda x: -x[1])[:15]:\n        kv(e, n)\n    for x in urls[:40]:\n        print(\'   \' + x)\n    ok(f"{len(urls)}{_t(\' URLs\')}")\n    if urls and ask(_t(\'Save all? (y/N)\')).lower() == \'y\':\n        save(f\'wayback_{s}.txt\', \'\\n\'.join(urls))\n\ndef main():\n    banner(_t(\'All archived URLs of a domain (Wayback)\'), \'\')\n    loop(\'Domain\', run, False)\nmain()\n'), ('CommonCrawlURLs', 'Old URLs of a site from Common Crawl', 'def run(s):\n    dom = s.strip().removeprefix(\'https://\').removeprefix(\'http://\').split(\'/\')[0]\n    idx = jget(\'https://index.commoncrawl.org/collinfo.json\')[0][\'cdx-api\']\n    info(_t(\'Index: \') + idx.split(\'/\')[-1])\n    t = fetch(f"{idx}?url={urllib.parse.quote(\'*.\' + dom)}&output=json&limit=300&fl=url,status,mime", timeout=60)\n    urls = []\n    for line in t.splitlines():\n        try:\n            d = json.loads(line)\n            urls.append(f"{d.get(\'status\', \'\'):>3}  {d.get(\'url\')}")\n        except Exception:\n            pass\n    for u in urls[:120]:\n        print(\'  \' + short(u, 110))\n    ok(f"{len(urls)}{_t(\' URLs\')}")\n\ndef main():\n    banner(_t(\'Old URLs of a site from Common Crawl\'), \'\')\n    loop(\'Domain (e.g. example.com)\', run, False)\nmain()\n'), ('FaviconHash', 'Favicon hash (find same servers on Shodan)', "def mmh3(data, seed=0):\n    c1, c2 = (3432918353, 461845907)\n    h = seed\n    n = len(data)\n    r = n & 3\n    for i in range(0, n - r, 4):\n        k = int.from_bytes(data[i:i + 4], 'little')\n        k = k * c1 & 4294967295\n        k = (k << 15 | k >> 17) & 4294967295\n        k = k * c2 & 4294967295\n        h ^= k\n        h = (h << 13 | h >> 19) & 4294967295\n        h = h * 5 + 3864292196 & 4294967295\n    k = 0\n    if r:\n        k = int.from_bytes(data[n - r:], 'little')\n        k = k * c1 & 4294967295\n        k = (k << 15 | k >> 17) & 4294967295\n        k = k * c2 & 4294967295\n        h ^= k\n    h ^= n\n    h ^= h >> 16\n    h = h * 2246822507 & 4294967295\n    h ^= h >> 13\n    h = h * 3266489909 & 4294967295\n    h ^= h >> 16\n    return h - 2 ** 32 if h & 2147483648 else h\n\ndef run(s):\n    u = s if s.startswith('http') else 'https://' + s\n    if not u.endswith(('.ico', '.png')):\n        u = u.rstrip('/') + '/favicon.ico'\n    b = fetch(u, raw=True)\n    h = mmh3(base64.encodebytes(b))\n    kv(_t('Favicon'), u)\n    kv(_t('mmh3 hash'), h, G)\n    print(f'  {C}https://www.shodan.io/search?query=http.favicon.hash%3A{h}{W}')\n\ndef main():\n    banner(_t('Favicon hash (find same servers on Shodan)'), '')\n    loop('Website', run, False)\nmain()\n"), ('DomainDorks', 'Search dorks for YOUR domain (exposed files, logins)', 'D = {\'Exposed documents\': \'site:{d} ext:pdf OR ext:doc OR ext:docx OR ext:xls OR ext:xlsx OR ext:ppt\', \'Config / backup files\': \'site:{d} ext:env OR ext:bak OR ext:sql OR ext:log OR ext:conf OR ext:ini\', \'Login pages\': \'site:{d} inurl:login OR inurl:admin OR inurl:signin OR intitle:login\', \'Directory listing\': \'site:{d} intitle:"index of"\', \'Subdomains\': \'site:*.{d} -www\', \'Error pages\': \'site:{d} "error" OR "warning" OR "stack trace"\', \'Pastes mentioning\': \'site:pastebin.com "{d}"\', \'GitHub code mentioning\': \'site:github.com "{d}"\', \'Emails\': \'"@{d}" -site:{d}\', \'Open redirects\': \'site:{d} inurl:redirect OR inurl:url= OR inurl:next=\'}\n\ndef run(s):\n    d = re.sub(\'^https?://\', \'\', s).split(\'/\')[0]\n    lines = []\n    for k, q in D.items():\n        q = q.format(d=d)\n        link = \'https://www.google.com/search?q=\' + urllib.parse.quote(q)\n        print(f\'\\n  {Y}{k}{W}\\n   {q}\\n   {C}{link}{W}\')\n        lines.append(f\'{k}: {link}\')\n    if ask(_t(\'Save? (y/N)\')).lower() == \'y\':\n        save(f\'dorks_{d}.txt\', \'\\n\'.join(lines))\n\ndef main():\n    banner(_t(\'Search dorks for YOUR domain (exposed files, logins)\'), \'\')\n    loop(\'Your domain\', run, False)\nmain()\n'), ('DorkBuilder', 'Google Dork Builder', 'from urllib.parse import quote_plus\nDORKS = [(\'Files (pdf/doc/xls)\', \'site:{t} (ext:pdf OR ext:doc OR ext:docx OR ext:xls OR ext:xlsx OR ext:ppt)\'), (\'Login / admin pages\', \'site:{t} (inurl:login OR inurl:admin OR inurl:signin OR intitle:"login")\'), (\'Exposed directories\', \'site:{t} intitle:"index of"\'), (\'Config / log files\', \'site:{t} (ext:env OR ext:log OR ext:conf OR ext:ini OR ext:sql)\'), (\'Subdomains\', \'site:*.{t} -site:www.{t}\'), (\'Pastebin mentions\', \'site:pastebin.com "{t}"\'), (\'GitHub mentions\', \'site:github.com "{t}"\'), (\'Social profiles\', \'"{t}" (site:linkedin.com OR site:facebook.com OR site:instagram.com OR site:x.com)\'), (\'Emails\', \'"@{t}" -site:{t}\')]\n\ndef main():\n    banner(_t(\'Google Dork Builder\'), _t(\'Ready-made search queries for a domain or name\'))\n    t = ask(_t(\'Domain or name\'))\n    if not t:\n        return\n    print()\n    lines = []\n    for label, d in DORKS:\n        q = d.format(t=t)\n        url = \'https://www.google.com/search?q=\' + quote_plus(q)\n        print(f\'  {Y}{label}{W}\\n    {q}\\n    {C}{url}{W}\\n\')\n        lines.append(f\'{label}\\n{q}\\n{url}\\n\')\n    p = os.path.join(out_dir(), f"dorks_{\'\'.join((ch for ch in t if ch.isalnum() or ch in \'.-\'))}.txt")\n    open(p, \'w\').write(\'\\n\'.join(lines))\n    ok(f"{_t(\'Saved → \')}{p}")\nmain()\n')]

class BackToMenu(Exception):
    pass
_menu_ask = ask
IN_SUB = [False]

class FolderChanged(Exception):
    pass
PICKING = [False]

def ask(prompt):
    if IN_SUB[0] and (not _UI) and ('back' not in prompt.lower()) and ('رجوع' not in prompt):
        prompt += _t('  (0 = back)')
    while True:
        s = _menu_ask(prompt)
        if s == '@@M7L_FOLDER':
            m7l_take_folder()
            if PICKING[0]:
                raise FolderChanged()
            continue
        if IN_SUB[0] and s.strip() in ('0', '@@M7L_BACK'):
            raise BackToMenu()
        return s
BASE = dict(globals())
LAST = os.path.expanduser('~/.m7l/last_tool.json')

def run_sub(code, name):
    try:
        os.makedirs(os.path.dirname(LAST), exist_ok=True)
        json.dump({'suite': SUITE_TITLE, 'name': name, 't': time.time()}, open(LAST, 'w'))
    except Exception:
        pass
    ns = dict(BASE)
    ns['__name__'] = '__m7l_sub__'
    IN_SUB[0] = True
    try:
        exec(compile(code, name, 'exec'), ns)
    except (SystemExit, BackToMenu):
        pass
    except KeyboardInterrupt:
        print()
    except Exception as e:
        IN_SUB[0] = False
        err(f'{name}: {e}')
        ask(_t('Enter = back to menu'))
    IN_SUB[0] = False

def resume():
    """After choosing a folder with 📁 the tool restarts: reopen the tool you were using."""
    try:
        d = json.load(open(LAST))
        if d.get('suite') == SUITE_TITLE and time.time() - d.get('t', 0) < 600 and chosen_dir():
            for n, t, c in SUBS:
                if n == d.get('name'):
                    run_sub(c, n)
                    return
    except Exception:
        pass

def _stitle():
    p = [x.strip() for x in SUITE_TITLE.split('|')]
    return (p[1] if _AR and len(p) > 1 else p[0]) if len(p) > 1 else SUITE_TITLE

def menu():
    _want = os.environ.get('M7L_SUB', '')
    if _want:
        for n, t, c in SUBS:
            if n == _want:
                run_sub(c, n)
                return
    resume()
    while True:
        banner(_stitle(), f"{len(SUBS)}{_t(' tools  •  type a number')}")
        half = (len(SUBS) + 1) // 2
        for i, (n, t, c) in enumerate(SUBS, 1):
            print(f'  {R}{BOLD}{i:>2}{W}) {_t(t)}')
        print(f"\n  {Y} 0{W}) {_t('Exit')}   {C}{_t('(inside a tool: 0 or the ⬅ button = back to this menu)')}{W}")
        print(f"\x1b]0;M7L SUITE {SUITE_TITLE.split('|')[0].strip()}\x07", end='', flush=True)
        s = ask(_t('Choose'))
        if s.lower() in ('0', 'q', 'exit', '00', '@@m7l_back'):
            break
        if s.isdigit() and 1 <= int(s) <= len(SUBS):
            n, t, c = SUBS[int(s) - 1]
            run_sub(c, n)
        else:
            hits = [i for i, (n, t, c) in enumerate(SUBS) if s.lower() and s.lower() in (n + t + _t(t)).lower()]
            if len(hits) == 1:
                run_sub(SUBS[hits[0]][2], SUBS[hits[0]][0])
    print('\x1b]0;\x07', end='', flush=True)
menu()
