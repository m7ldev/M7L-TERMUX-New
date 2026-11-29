#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - DomainIntel
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(TLD may not support RDAP)": "(الامتداد ممكن ما يدعم RDAP)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "Age": "العمر", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Answer": "الجواب", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Certificate transparency history": "سجل شفافية الشهادات", "Checking": "جاري فحص", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "Country": "الدولة", "Date": "التاريخ", "Domain": "الدومين", "Domain (e.g. example.com)": "الدومين (مثل example.com)", "Domain (e.g. myidea.com)": "الدومين (مثل myidea.com)", "Domain age": "عمر الدومين", "Domain or URL": "دومين أو رابط", "Domain registration (RDAP)": "تسجيل الدومين (RDAP)", "Emails": "الإيميلات", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Event 2": "حدث 2", "Event 3": "حدث 3", "Every TLS certificate ever issued for a domain": "كل شهادات TLS اللي انصدرت لدومين", "Exit": "خروج", "Extract emails, phones & social links from a website": "استخراج الإيميلات والأرقام وروابط التواصل من موقع", "Fetching": "جاري جلب", "Find subdomains by trying common names (DNS)": "لقى الدومينات الفرعية بتجربة الأسماء الشائعة (DNS)", "First capture": "أول لقطة", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "Free tier: ~50 lookups/day": "المجاني: تقريباً 50 بحث باليوم", "From": "من", "IP": "IP", "IP or domain": "IP أو دومين", "Instagram:": "انستقرام:", "Is this domain free to register?": "هل هذا الدومين متاح للتسجيل؟", "Issuer": "المُصدر", "Last capture": "آخر لقطة", "Look-alike domain finder (brand protection)": "البحث عن دومينات مشابهة (حماية العلامة)", "Name": "الاسم", "Nameservers": "سيرفرات الأسماء", "Never archived": "ما تأرشف أبداً", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "Phones": "الأرقام", "Press Enter": "اضغط Enter", "RDAP error": "خطأ RDAP", "REGISTERED": "مسجّل", "Raw WHOIS (port 43)": "WHOIS خام (منفذ 43)", "Registered": "تاريخ التسجيل", "Registrar": "المسجّل", "Save list? (y/N)": "تحفظ القائمة؟ (y/N)", "Save? (y/N)": "تحفظ؟ (y/N)", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Screenshot": "لقطة الشاشة", "Searching crt.sh (can take ~20s) ...": "جاري البحث في crt.sh (ممكن ياخذ 20 ثانية) ...", "Server": "السيرفر", "Sites hosted on the same IP": "مواقع مستضافة على نفس الـ IP", "Status": "الحالة", "Subdomain finder (certificate logs)": "البحث عن الدومينات الفرعية (سجلات الشهادات)", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram:": "تيليجرام:", "URL": "الرابط", "Units:": "الوحدات:", "Until": "لين", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "Very new domain – be careful (common for scams/phishing)": "دومين جديد جداً – انتبه (شائع في الاحتيال)", "Wayback Machine timeline": "خط زمني لأرشيف Wayback", "Website URL": "رابط الموقع", "Wildcard DNS: every name answers – results may be false": "DNS شامل: كل اسم يرد – النتائج ممكن تكون غلط", "Your domain (e.g. mybrand.com)": "دومينك (مثل mybrand.com)", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "common names": "اسم شائع", "days)": "يوم)", "file": "الملف", "folder": "المجلد", "is TAKEN": "محجوز", "logo image (PNG)": "صورة الشعار (PNG)", "look-alike domains resolve": "دومين مشابه شغال", "looks AVAILABLE (no registration found)": "شكله متاح (ما فيه تسجيل)", "month(s)": "شهر", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "music (optional)": "الموسيقى (اختياري)", "online": "متصل", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "resolve": "شغال", "result(s)": "نتيجة", "subdomains found from": "دومين فرعي من أصل", "subdomains,": "دومين فرعي،", "subtitle": "ترجمة", "tools  •  type a number": "أداة  •  اكتب رقم", "urlscan.io public scans": "فحوصات urlscan.io العامة", "variants ...": "احتمال ...", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "years (": "سنة (", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'Domain intelligence  |  معلومات الدومين'
SUBS = [('WhoisRaw', 'Raw WHOIS (port 43)', "def whois(server, q):\n    s = socket.create_connection((server, 43), 15)\n    s.sendall((q + '\\r\\n').encode())\n    out = b''\n    while True:\n        b = s.recv(4096)\n        if not b:\n            break\n        out += b\n    s.close()\n    return out.decode('utf-8', 'replace')\n\ndef run(s):\n    s = re.sub('^https?://', '', s).split('/')[0]\n    first = whois('whois.iana.org', s.split('.')[-1])\n    srv = (re.search('whois:\\\\s*(\\\\S+)', first) or [None, 'whois.verisign-grs.com'])[1]\n    t = whois(srv, s)\n    ref = re.search('Registrar WHOIS Server:\\\\s*(\\\\S+)', t)\n    if ref and ref.group(1) != srv:\n        try:\n            t += '\\n' + whois(ref.group(1), s)\n        except Exception:\n            pass\n    print(t[:6000])\n    if ask(_t('Save? (y/N)')).lower() == 'y':\n        save('whois_' + s + '.txt', t)\n\ndef main():\n    banner(_t('Raw WHOIS (port 43)'), '')\n    loop('Domain', run, False)\nmain()\n"), ('RDAPDomain', 'Domain registration (RDAP)', 'URL = \'https://rdap.org/domain/{q}\'\nFIELDS = [(_t(\'Domain\'), \'ldhName\'), (_t(\'Status\'), \'status\'), (_t(\'Registered\'), \'events.0.eventDate\'), (_t(\'Event 2\'), \'events.1.eventDate\'), (_t(\'Event 3\'), \'events.2.eventDate\'), (_t(\'Registrar\'), \'entities.0.vcardArray.1.1.3\'), (_t(\'Nameservers\'), \'nameservers.0.ldhName\'), (\'NS 2\', \'nameservers.1.ldhName\'), (\'DNSSEC\', \'secureDNS.delegationSigned\')]\nITEMS = None\nITEM_FIELDS = []\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = "re.sub(r\'^https?://\', \'\', q).split(\'/\')[0].strip()"\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Domain registration (RDAP)\'), \'\')\n    while True:\n        q = ask(_t(\'Domain\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'RDAPDomain\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('DomainAge', 'Domain age', 'def run(s):\n    s = re.sub(\'^https?://\', \'\', s).split(\'/\')[0]\n    d = jget(\'https://rdap.org/domain/\' + s)\n    ev = {e[\'eventAction\']: e[\'eventDate\'] for e in d.get(\'events\', [])}\n    reg = ev.get(\'registration\')\n    if reg:\n        t = time.mktime(time.strptime(reg[:10], \'%Y-%m-%d\'))\n        days = (time.time() - t) / 86400\n        kv(_t(\'Registered\'), reg[:10])\n        kv(_t(\'Age\'), f"{days / 365.25:.1f}{_t(\' years (\')}{days:.0f}{_t(\' days)\')}", R if days < 90 else G)\n        if days < 90:\n            err(_t(\'Very new domain – be careful (common for scams/phishing)\'))\n    for k, v in ev.items():\n        kv(k, v[:10])\n\ndef main():\n    banner(_t(\'Domain age\'), \'\')\n    loop(\'Domain\', run, False)\nmain()\n'), ('DomainAvailability', 'Is this domain free to register?', 'def run(s):\n    s = re.sub(\'^https?://\', \'\', s).split(\'/\')[0].lower()\n    try:\n        d = json.loads(fetch(\'https://rdap.org/domain/\' + s))\n        err(f"{s}{_t(\' is TAKEN\')}")\n        for e in d.get(\'events\', []):\n            kv(e.get(\'eventAction\'), e.get(\'eventDate\'))\n    except urllib.error.HTTPError as e:\n        if e.code == 404:\n            ok(f"{s}{_t(\' looks AVAILABLE (no registration found)\')}")\n        else:\n            err(f"{_t(\'RDAP error \')}{e.code}{_t(\' (TLD may not support RDAP)\')}")\n\ndef main():\n    banner(_t(\'Is this domain free to register?\'), \'\')\n    loop(\'Domain (e.g. myidea.com)\', run, False)\nmain()\n'), ('Subdomains', 'Subdomain finder (certificate logs)', 'def run(s):\n    s = re.sub(\'^https?://\', \'\', s).split(\'/\')[0].lower()\n    info(_t(\'Searching crt.sh (can take ~20s) ...\'))\n    rows = jget(\'https://crt.sh/?output=json&q=\' + urllib.parse.quote(\'%.\' + s), timeout=60)\n    subs = sorted({n.strip().lower().lstrip(\'*.\') for r in rows for n in r.get(\'name_value\', \'\').split(\'\\n\') if n.strip().lower().endswith(s)})\n    alive = 0\n    for d in subs:\n        try:\n            ip = socket.gethostbyname(d)\n            alive += 1\n            print(f\'  {G}●{W} {d:<45} {C}{ip}{W}\')\n        except Exception:\n            print(f\'  {R}○{W} {d}\')\n    ok(f"{len(subs)}{_t(\' subdomains, \')}{alive}{_t(\' resolve\')}")\n    if subs and ask(_t(\'Save list? (y/N)\')).lower() == \'y\':\n        save(\'subdomains_\' + s + \'.txt\', \'\\n\'.join(subs))\n\ndef main():\n    banner(_t(\'Subdomain finder (certificate logs)\'), \'\')\n    loop(\'Domain\', run, False)\nmain()\n'), ('CertHistory', 'Certificate transparency history', 'URL = \'https://crt.sh/?output=json&q={q}\'\nFIELDS = []\nITEMS = \'\'\nITEM_FIELDS = [(_t(\'Name\'), \'name_value\'), (_t(\'Issuer\'), \'issuer_name\'), (_t(\'From\'), \'not_before\'), (_t(\'Until\'), \'not_after\')]\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 40\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Certificate transparency history\'), _t(\'Every TLS certificate ever issued for a domain\'))\n    while True:\n        q = ask(_t(\'Domain\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'CertHistory\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('WaybackTimeline', 'Wayback Machine timeline', 'def run(s):\n    rows = jget(\'https://web.archive.org/cdx/search/cdx?output=json&fl=timestamp&collapse=timestamp:6&url=\' + urllib.parse.quote(s))\n    years = {}\n    for r in rows[1:]:\n        years[r[0][:4]] = years.get(r[0][:4], 0) + 1\n    if not years:\n        err(_t(\'Never archived\'))\n        return\n    for y in sorted(years):\n        print(f"  {Y}{y}{W} {G}{\'█\' * years[y]}{W} {years[y]}{_t(\' month(s)\')}")\n    kv(_t(\'First capture\'), rows[1][0][:8])\n    kv(_t(\'Last capture\'), rows[-1][0][:8])\n    print(f\'  {C}https://web.archive.org/web/*/{s}{W}\')\n\ndef main():\n    banner(_t(\'Wayback Machine timeline\'), \'\')\n    loop(\'Domain or URL\', run, False)\nmain()\n'), ('URLScanSearch', 'urlscan.io public scans', 'URL = \'https://urlscan.io/api/v1/search/?size=20&q=domain:{q}\'\nFIELDS = []\nITEMS = \'results\'\nITEM_FIELDS = [(_t(\'URL\'), \'page.url\'), (_t(\'Date\'), \'task.time\'), (_t(\'IP\'), \'page.ip\'), (_t(\'Country\'), \'page.country\'), (_t(\'Server\'), \'page.server\'), (_t(\'Screenshot\'), \'screenshot\')]\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'urlscan.io public scans\'), \'\')\n    while True:\n        q = ask(_t(\'Domain\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'URLScanSearch\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('ReverseIPLookup', 'Sites hosted on the same IP', 'URL = \'https://api.hackertarget.com/reverseiplookup/?q={q}\'\nFIELDS = []\nITEMS = None\nITEM_FIELDS = []\nTEXT = True\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Sites hosted on the same IP\'), _t(\'Free tier: ~50 lookups/day\'))\n    while True:\n        q = ask(_t(\'IP or domain\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'ReverseIPLookup\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('ContactExtractor', 'Extract emails, phones & social links from a website', 'SOC = (\'facebook.com\', \'instagram.com\', \'twitter.com\', \'x.com\', \'linkedin.com\', \'youtube.com\', \'tiktok.com\', \'t.me\', \'github.com\', \'snapchat.com\', \'wa.me\', \'pinterest.com\')\n\ndef run(s):\n    u = s if s.startswith(\'http\') else \'https://\' + s\n    pages = [u] + [urllib.parse.urljoin(u, p) for p in (\'/contact\', \'/contact-us\', \'/about\', \'/about-us\')]\n    emails, phones, socials = (set(), set(), set())\n    for p in pages:\n        try:\n            h = fetch(p, timeout=15)\n        except Exception:\n            continue\n        emails |= {e for e in re.findall(\'[\\\\w.+-]+@[\\\\w-]+\\\\.[\\\\w.-]+\', h) if not e.endswith((\'.png\', \'.jpg\', \'.webp\', \'.svg\'))}\n        phones |= {re.sub(\'[^\\\\d+]\', \'\', t) for t in re.findall(\'tel:([+\\\\d\\\\s().-]{7,})\', h)}\n        socials |= {l for l in re.findall(\'href=["\\\\\\\'](https?://[^"\\\\\\\']+)\', h) if any((x in l for x in SOC))}\n    for title, data in ((\'Emails\', emails), (\'Phones\', phones), (\'Social links\', socials)):\n        print(f\'\\n  {BOLD}{title} ({len(data)}){W}\')\n        for d in sorted(data):\n            print(f\'   {G}{d}{W}\')\n\ndef main():\n    banner(_t(\'Extract emails, phones & social links from a website\'), \'\')\n    loop(\'Website URL\', run, False)\nmain()\n'), ('TyposquatFinder', 'Look-alike domain finder (brand protection)', 'def variants(d):\n    name, _, tld = d.partition(\'.\')\n    out = set()\n    for i in range(len(name)):\n        out.add(name[:i] + name[i + 1:])\n        out.add(name[:i] + name[i] + name[i:])\n        if i < len(name) - 1:\n            out.add(name[:i] + name[i + 1] + name[i] + name[i + 2:])\n    for a, b in ((\'o\', \'0\'), (\'l\', \'1\'), (\'i\', \'1\'), (\'e\', \'3\'), (\'a\', \'4\'), (\'s\', \'5\'), (\'m\', \'rn\'), (\'w\', \'vv\')):\n        if a in name:\n            out.add(name.replace(a, b, 1))\n    out.discard(name)\n    doms = {v + \'.\' + tld for v in out if v}\n    doms |= {name + \'.\' + t for t in (\'com\', \'net\', \'org\', \'co\', \'info\', \'io\', \'app\', \'xyz\', \'online\', \'site\') if t != tld}\n    return sorted(doms)\n\ndef run(s):\n    s = re.sub(\'^https?://\', \'\', s).split(\'/\')[0].lower()\n    vs = variants(s)\n    info(f"{_t(\'Checking \')}{len(vs)}{_t(\' variants ...\')}")\n    from concurrent.futures import ThreadPoolExecutor\n\n    def chk(v):\n        try:\n            return (v, socket.gethostbyname(v))\n        except Exception:\n            return (v, None)\n    live = [(v, ip) for v, ip in ThreadPoolExecutor(24).map(chk, vs) if ip]\n    for v, ip in live:\n        print(f"  {R}{_t(\'REGISTERED\')}{W} {v:<34} {ip}")\n    ok(f"{len(live)}{_t(\' look-alike domains resolve\')}")\n\ndef main():\n    banner(_t(\'Look-alike domain finder (brand protection)\'), \'\')\n    loop(\'Your domain (e.g. mybrand.com)\', run, False)\nmain()\n'), ('SubdomainBrute', 'Find subdomains by trying common names (DNS)', 'WORDS = \'www mail webmail smtp pop imap ftp vpn remote api dev test staging beta app apps admin portal secure login m mobile shop store blog news cdn static img images media files docs wiki support help status monitor git gitlab jenkins ci jira confluence intranet internal ns1 ns2 dns mx autodiscover cpanel whm webdisk server cloud office owa exchange sso auth id accounts pay billing crm erp hr sandbox demo old new v1 v2 assets download forum community chat meet video stream live tv radio map maps gw gateway proxy firewall router db sql mysql backup\'.split()\n\ndef run(s):\n    dom = s.strip().lower().removeprefix(\'https://\').removeprefix(\'http://\').split(\'/\')[0]\n    try:\n        wild = jget(f\'https://dns.google/resolve?name=m7l-nope-{random.randint(1000, 9999)}.{dom}&type=A\').get(\'Answer\')\n    except Exception:\n        wild = None\n    if wild:\n        info(_t(\'Wildcard DNS: every name answers – results may be false\'))\n    from concurrent.futures import ThreadPoolExecutor\n\n    def one(w):\n        try:\n            a = jget(f\'https://dns.google/resolve?name={w}.{dom}&type=A\', timeout=8).get(\'Answer\') or []\n            return (w, [x[\'data\'] for x in a if x.get(\'type\') in (1, 5)])\n        except Exception:\n            return (w, [])\n    found = 0\n    with ThreadPoolExecutor(12) as ex:\n        for w, ips in ex.map(one, WORDS):\n            if ips:\n                found += 1\n                print(f"  {G}{w}.{dom:<34}{W} {\', \'.join(ips[:3])}")\n    (ok if found else err)(f\'{found} subdomains found from {len(WORDS)} common names\')\n\ndef main():\n    banner(_t(\'Find subdomains by trying common names (DNS)\'), \'\')\n    loop(\'Domain (e.g. example.com)\', run, False)\nmain()\n')]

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
