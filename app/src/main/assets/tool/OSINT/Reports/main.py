#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - Reports
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Answer": "الجواب", "Blacklists": "القوائم السوداء", "Breaches of this domain": "تسريبات هذا الدومين", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "City": "المدينة", "Country": "الدولة", "Disposable": "مؤقت", "Domain": "الدومين", "Email address": "عنوان الإيميل", "Email address report (public info only)": "تقرير عنوان إيميل (معلومات عامة بس)", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Exit": "خروج", "Expires": "ينتهي", "Fetching": "جاري جلب", "First archived": "أول أرشفة", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "Full IP report (saved to file)": "تقرير IP كامل (يتحفظ في ملف)", "Full domain report (saved to file)": "تقرير دومين كامل (يتحفظ في ملف)", "Geo": "الموقع", "Gravatar name": "اسم Gravatar", "Gravatar profile": "حساب Gravatar", "Hostnames": "أسماء المضيف", "IP address or domain": "عنوان IP أو دومين", "ISP": "مزوّد الإنترنت", "Instagram:": "انستقرام:", "Known CVEs": "ثغرات CVE معروفة", "Mail servers": "سيرفرات الإيميل", "NONE – cannot receive mail": "لا شي – ما يستقبل إيميلات", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "Open ports (Shodan)": "المنافذ المفتوحة (Shodan)", "Org": "المنظمة", "Press Enter": "اضغط Enter", "Provider": "المزوّد", "RDAP": "RDAP", "Registered": "تاريخ التسجيل", "Reverse DNS": "DNS العكسي", "SSL expires": "انتهاء SSL", "SSL issuer": "مُصدر SSL", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Security headers": "ترويسات الأمان", "Server": "السيرفر", "Status": "الحالة", "Subdomains (crt.sh)": "الدومينات الفرعية (crt.sh)", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram:": "تيليجرام:", "Timezone": "المنطقة الزمنية", "Title": "العنوان", "Tor exit node": "مخرج Tor", "Units:": "الوحدات:", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "Website": "الموقع", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "clean": "نظيف", "error": "خطأ", "file": "الملف", "folder": "المجلد", "logo image (PNG)": "صورة الشعار (PNG)", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "music (optional)": "الموسيقى (اختياري)", "no data": "ما فيه بيانات", "no public profile": "ما فيه حساب عام", "none": "لا شي", "none known": "ما فيه شي معروف", "not available": "غير متاح", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "result(s)": "نتيجة", "subtitle": "ترجمة", "tools  •  type a number": "أداة  •  اكتب رقم", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'One-tap full reports (IP / domain / email)  |  تقارير كاملة'
SUBS = [('IPReport', 'Full IP report (saved to file)', "def run(s):\n    s = re.sub('^https?://', '', s).split('/')[0]\n    ip = socket.gethostbyname(s)\n    rep = [f'# IP report: {ip} ({s})', time.strftime('%Y-%m-%d %H:%M')]\n\n    def add(k, v):\n        kv(k, short(v, 80))\n        rep.append(f'- {k}: {v}')\n    try:\n        g = jget('https://ipwho.is/' + ip)\n        for k, p in (('Country', 'country'), ('City', 'city'), ('ISP', 'connection.isp'), ('ASN', 'connection.asn'), ('Org', 'connection.org'), ('Timezone', 'timezone.id')):\n            add(k, dig(g, p))\n    except Exception as e:\n        add(_t('Geo'), e)\n    try:\n        add(_t('Reverse DNS'), socket.gethostbyaddr(ip)[0])\n    except Exception:\n        add(_t('Reverse DNS'), '-')\n    try:\n        d = jget('https://internetdb.shodan.io/' + ip)\n        add(_t('Open ports (Shodan)'), d.get('ports'))\n        add(_t('Known CVEs'), d.get('vulns') or 'none')\n        add(_t('Hostnames'), d.get('hostnames'))\n    except Exception:\n        add('Shodan', _t('no data'))\n    try:\n        tor = ip in fetch('https://check.torproject.org/torbulkexitlist').split()\n        add(_t('Tor exit node'), tor)\n    except Exception:\n        pass\n    rev = '.'.join(reversed(ip.split('.')))\n    hits = []\n    for l in ('bl.spamcop.net', 'b.barracudacentral.org', 'cbl.abuseat.org', 'dnsbl.sorbs.net'):\n        try:\n            if json.loads(fetch(f'https://dns.google/resolve?type=A&name={rev}.{l}')).get('Answer'):\n                hits.append(l)\n        except Exception:\n            pass\n    add(_t('Blacklists'), ', '.join(hits) or 'clean')\n    save(f'ip_report_{ip}.md', '\\n'.join(rep))\n\ndef main():\n    banner(_t('Full IP report (saved to file)'), '')\n    loop('IP address or domain', run, False)\nmain()\n"), ('DomainReport', 'Full domain report (saved to file)', 'def doh(n, t):\n    return [a[\'data\'] for a in json.loads(fetch(f\'https://dns.google/resolve?name={n}&type={t}\')).get(\'Answer\', []) or []]\n\ndef run(s):\n    s = re.sub(\'^https?://\', \'\', s).split(\'/\')[0].lower()\n    rep = [f\'# Domain report: {s}\', time.strftime(\'%Y-%m-%d %H:%M\')]\n\n    def add(k, v):\n        kv(k, short(v, 85))\n        rep.append(f\'- {k}: {v}\')\n    for t in (\'A\', \'AAAA\', \'MX\', \'NS\', \'TXT\'):\n        try:\n            add(t, \', \'.join(doh(s, t)) or \'-\')\n        except Exception:\n            pass\n    try:\n        d = jget(\'https://rdap.org/domain/\' + s)\n        ev = {e[\'eventAction\']: e[\'eventDate\'][:10] for e in d.get(\'events\', [])}\n        add(_t(\'Registered\'), ev.get(\'registration\'))\n        add(_t(\'Expires\'), ev.get(\'expiration\'))\n        add(_t(\'Status\'), \', \'.join(d.get(\'status\', [])))\n    except Exception:\n        add(_t(\'RDAP\'), _t(\'not available\'))\n    try:\n        ctx = ssl.create_default_context()\n        with socket.create_connection((s, 443), 8) as so, ctx.wrap_socket(so, server_hostname=s) as t:\n            c = t.getpeercert()\n        add(_t(\'SSL issuer\'), dict((x[0] for x in c[\'issuer\'])).get(\'organizationName\'))\n        add(_t(\'SSL expires\'), c[\'notAfter\'])\n    except Exception as e:\n        add(\'SSL\', f"{_t(\'error \')}{e}")\n    try:\n        with urllib.request.urlopen(urllib.request.Request(\'https://\' + s, headers={\'User-Agent\': UA}), timeout=15) as r:\n            h = r.headers\n            body = r.read(300000).decode(\'utf-8\', \'replace\')\n        add(_t(\'Server\'), h.get(\'Server\'))\n        add(_t(\'Title\'), (re.search(\'<title[^>]*>(.*?)</title>\', body, re.S | re.I) or [None, \'-\'])[1].strip())\n        add(_t(\'Security headers\'), sum((1 for k in (\'strict-transport-security\', \'content-security-policy\', \'x-frame-options\', \'x-content-type-options\') if h.get(k))))\n    except Exception as e:\n        add(_t(\'Website\'), e)\n    try:\n        rows = jget(\'https://crt.sh/?output=json&q=%25.\' + s, timeout=60)\n        subs = sorted({n.lower().lstrip(\'*.\') for r in rows for n in r[\'name_value\'].split(\'\\n\') if n.lower().endswith(s)})\n        add(_t(\'Subdomains (crt.sh)\'), f\'{len(subs)}: \' + \', \'.join(subs[:25]))\n    except Exception:\n        pass\n    try:\n        w = jget(\'https://archive.org/wayback/available?timestamp=19900101&url=\' + s)\n        add(_t(\'First archived\'), dig(w, \'archived_snapshots.closest.timestamp\'))\n    except Exception:\n        pass\n    save(f\'domain_report_{s}.md\', \'\\n\'.join(rep))\n\ndef main():\n    banner(_t(\'Full domain report (saved to file)\'), \'\')\n    loop(\'Domain\', run, False)\nmain()\n'), ('EmailReport', 'Email address report (public info only)', "def run(e):\n    e = e.strip().lower()\n    dom = e.split('@')[-1]\n    d = json.loads(fetch(f'https://dns.google/resolve?name={dom}&type=MX'))\n    mx = [a['data'] for a in d.get('Answer', []) or []]\n    kv(_t('Domain'), dom)\n    kv(_t('Mail servers'), ', '.join(mx) or 'NONE – cannot receive mail', G if mx else R)\n    prov = next((p for k, p in (('google', 'Google Workspace / Gmail'), ('outlook', 'Microsoft 365 / Outlook'), ('zoho', 'Zoho'), ('yahoo', 'Yahoo'), ('icloud', 'Apple iCloud'), ('proton', 'Proton Mail'), ('yandex', 'Yandex')) if k in ' '.join(mx).lower()), 'other / self-hosted')\n    kv(_t('Provider'), prov)\n    try:\n        dis = jget('https://www.disify.com/api/email/' + e)\n        kv(_t('Disposable'), dis.get('disposable'), R if dis.get('disposable') else G)\n    except Exception:\n        pass\n    h = hashlib.md5(e.encode()).hexdigest()\n    try:\n        g = jget(f'https://en.gravatar.com/{h}.json')['entry'][0]\n        kv(_t('Gravatar name'), g.get('displayName'))\n        kv(_t('Gravatar profile'), g.get('profileUrl'))\n    except Exception:\n        kv('Gravatar', _t('no public profile'))\n    try:\n        b = jget('https://haveibeenpwned.com/api/v3/breaches?domain=' + dom)\n        kv(_t('Breaches of this domain'), ', '.join((x['Title'] for x in b)) or 'none known')\n    except Exception:\n        pass\n\ndef main():\n    banner(_t('Email address report (public info only)'), '')\n    loop('Email address', run, False)\nmain()\n")]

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
