#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - ThreatCheck
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"%  (percentile": "%  (المئين", "' but is not the official domain": "' بس مو الدومين الرسمي", "('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", ", added": "، أُضيف", "ASCII-only": "إنجليزي فقط", "Accounts": "الحسابات", "Added": "أُضيف", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Answer": "الجواب", "Breach date": "تاريخ التسريب", "CVE ID (e.g. CVE-2024-3400)": "رقم CVE (مثل CVE-2024-3400)", "CVE vulnerability details (NVD + EPSS + CISA KEV)": "تفاصيل ثغرة CVE (NVD + EPSS + CISA KEV)", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "Contains @ – the real host is after it": "فيه @ – الموقع الحقيقي بعده", "Credential-style keywords": "كلمات تشبه طلب بيانات الدخول", "Data": "البيانات", "Data leaked": "البيانات المسرّبة", "Date": "التاريخ", "Description": "الوصف", "Domain": "الدومين", "Domain (e.g. adobe.com)": "الدومين (مثل adobe.com)", "Downloading the current Tor exit list ...": "جاري تحميل قائمة مخارج Tor الحالية ...", "EPSS (exploit chance 30d)": "EPSS (احتمال الاستغلال 30 يوم)", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Exit": "خروج", "Exit nodes known": "المخارج المعروفة", "Exploited in the wild (CISA KEV)": "مستغلة فعلياً (CISA KEV)", "Fetching": "جاري جلب", "Final destination:": "الوجهة النهائية:", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "From Have I Been Pwned (public list)": "من Have I Been Pwned (قائمة عامة)", "Hash string": "نص الـ hash", "Hash type identifier": "معرفة نوع الـ hash", "IP address": "عنوان IP", "IP address (your mail server / IP)": "عنوان IP (سيرفر إيميلك / IP حقك)", "IP blacklist check (DNSBL)": "فحص القوائم السوداء لـ IP (DNSBL)", "Instagram:": "انستقرام:", "Is an IP a Tor exit node?": "هل الـ IP مخرج Tor؟", "Is my password leaked? (safe k-anonymity)": "هل كلمة سري مسرّبة؟ (آمن k-anonymity)", "Is this file known? (hash lookup – CIRCL)": "هل هذا الملف معروف؟ (بحث البصمة – CIRCL)", "Known data breaches for a domain/company": "تسريبات بيانات معروفة لدومين/شركة", "Known file": "ملف معروف", "LEAKED": "مسرّبة", "LISTED": "موجود في القائمة", "Length": "الطول", "MD5 / SHA1 / SHA256 hash or file path": "بصمة MD5 / SHA1 / SHA256 أو مسار ملف", "Many subdomains": "دومينات فرعية كثيرة", "Mentions '": "يذكر '", "NO –": "لا –", "Name": "الاسم", "Need an MD5, SHA1 or SHA256 hash": "يحتاج بصمة MD5 أو SHA1 أو SHA256", "Normalized (NFKC)": "بعد التوحيد (NFKC)", "Not HTTPS": "مو HTTPS", "Not found in known leaks": "مو موجود في التسريبات المعروفة", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "Password (only 5 hash characters leave the phone)": "كلمة السر (بس 5 حروف من الـ hash تطلع من الجوال)", "Possible types": "الأنواع المحتملة", "Press Enter": "اضغط Enter", "Product / keyword (e.g. wordpress plugin, openssh)": "المنتج / كلمة (مثل wordpress plugin، openssh)", "Published": "منشور", "Punycode (possible look-alike letters):": "Punycode (ممكن حروف مشابهة):", "Recent public data breaches": "تسريبات بيانات عامة حديثة", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Score": "النتيجة", "Search vulnerabilities by product": "البحث عن ثغرات حسب المنتج", "See where a short / suspicious link really goes (without opening it)": "شوف وين يروح الرابط المختصر / المشبوه فعلاً (بدون ما تفتحه)", "Short link ('exit' to quit)": "رابط مختصر ('exit' للخروج)", "Status": "الحالة", "Suspicious URL analyzer (offline heuristics)": "محلل الروابط المشبوهة (بدون نت)", "TLD often used for abuse": "امتداد يُستخدم كثير في الاحتيال", "TOR EXIT NODE": "مخرج TOR", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram:": "تيليجرام:", "Text / domain / username": "نص / دومين / اسم مستخدم", "Title": "العنوان", "URL": "الرابط", "URL Expander": "فك الروابط المختصرة", "Unicode look-alike detector": "كاشف الحروف المتشابهة (Unicode)", "Units:": "الوحدات:", "Unknown hash (not in the known-files database – not good or bad)": "بصمة غير معروفة (مو في قاعدة الملفات المعروفة – لا زين ولا سيء)", "Uses a raw IP instead of a domain": "يستخدم IP بدل الدومين", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "Verified": "موثّق", "Very long URL": "رابط طويل جداً", "YES –": "نعم –", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "clean": "نظيف", "error": "خطأ", "file": "الملف", "folder": "المجلد", "logo image (PNG)": "صورة الشعار (PNG)", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "music (optional)": "الموسيقى (اختياري)", "no": "لا", "non-ASCII chars": "حرف غير إنجليزي", "not a Tor exit": "مو مخرج Tor", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "result(s)": "نتيجة", "subtitle": "ترجمة", "times – change it everywhere!": "مرة – غيّرها في كل مكان!", "tools  •  type a number": "أداة  •  اكتب رقم", "unknown": "غير معروف", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "yes": "نعم", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'Threat & scam check  |  كشف الاحتيال'
SUBS = [('PhishingURLCheck', 'Suspicious URL analyzer (offline heuristics)', 'BAD_TLD = (\'.zip\', \'.mov\', \'.xyz\', \'.top\', \'.tk\', \'.ml\', \'.ga\', \'.cf\', \'.gq\', \'.click\', \'.country\', \'.kim\', \'.work\', \'.rest\', \'.fit\')\nBRANDS = (\'paypal\', \'apple\', \'google\', \'microsoft\', \'amazon\', \'facebook\', \'instagram\', \'whatsapp\', \'netflix\', \'bank\', \'binance\', \'steam\')\n\ndef run(s):\n    u = s if \'://\' in s else \'http://\' + s\n    p = urllib.parse.urlsplit(u)\n    h = (p.hostname or \'\').lower()\n    score = 0\n\n    def flag(msg, w):\n        nonlocal score\n        score += w\n        print(f\'  {R}⚠{W} {msg}\')\n    if re.match(\'^\\\\d+\\\\.\\\\d+\\\\.\\\\d+\\\\.\\\\d+$\', h):\n        flag(_t(\'Uses a raw IP instead of a domain\'), 3)\n    if h.startswith(\'xn--\') or \'.xn--\' in h:\n        flag(_t(\'Punycode (possible look-alike letters): \') + h.encode().decode(\'idna\', \'ignore\'), 3)\n    if \'@\' in p.netloc:\n        flag(_t(\'Contains @ – the real host is after it\'), 3)\n    if h.count(\'.\') >= 4:\n        flag(_t(\'Many subdomains\'), 1)\n    if h.endswith(BAD_TLD):\n        flag(_t(\'TLD often used for abuse\'), 1)\n    if len(u) > 100:\n        flag(_t(\'Very long URL\'), 1)\n    for b in BRANDS:\n        if b in h and (not re.search(f\'(^|\\\\.){b}\\\\.(com|net|org|co\\\\.\\\\w+)$\', h)):\n            flag(f"""{_t("Mentions \'")}{b}{_t("\' but is not the official domain")}""", 3)\n    if p.scheme != \'https\':\n        flag(_t(\'Not HTTPS\'), 1)\n    if re.search(\'(login|verify|secure|account|update|wallet|confirm)\', u, re.I):\n        flag(_t(\'Credential-style keywords\'), 1)\n    print()\n    (err if score >= 4 else info if score else ok)(f"Risk score {score} → {(\'HIGH\' if score >= 4 else \'medium\' if score else \'low\')}")\n\ndef main():\n    banner(_t(\'Suspicious URL analyzer (offline heuristics)\'), \'\')\n    loop(\'URL\', run, False)\nmain()\n'), ('HomoglyphDetector', 'Unicode look-alike detector', 'import unicodedata\n\ndef run(s):\n    bad = 0\n    for ch in s:\n        if ord(ch) > 127:\n            bad += 1\n            print(f"  {R}{ch}{W}  U+{ord(ch):04X}  {unicodedata.name(ch, \'?\')}")\n    kv(_t(\'ASCII-only\'), _t(\'yes\') if not bad else f"{_t(\'NO – \')}{bad}{_t(\' non-ASCII chars\')}", G if not bad else R)\n    kv(_t(\'Normalized (NFKC)\'), unicodedata.normalize(\'NFKC\', s))\n    try:\n        kv(\'Punycode\', s.encode(\'idna\').decode())\n    except Exception:\n        pass\n\ndef main():\n    banner(_t(\'Unicode look-alike detector\'), \'\')\n    loop(\'Text / domain / username\', run, False)\nmain()\n'), ('DNSBLCheck', 'IP blacklist check (DNSBL)', 'LISTS = [\'bl.spamcop.net\', \'b.barracudacentral.org\', \'dnsbl.sorbs.net\', \'cbl.abuseat.org\', \'psbl.surriel.com\', \'dnsbl-1.uceprotect.net\', \'spam.dnsbl.anonmails.de\', \'all.s5h.net\', \'ix.dnsbl.manitu.net\', \'dnsbl.dronebl.org\']\n\ndef run(ip):\n    rev = \'.\'.join(reversed(ip.strip().split(\'.\')))\n    hits = 0\n    for l in LISTS:\n        try:\n            d = json.loads(fetch(f\'https://dns.google/resolve?type=A&name={rev}.{l}\'))\n            listed = any((a.get(\'data\', \'\').startswith(\'127.\') for a in d.get(\'Answer\', []) or []))\n        except Exception:\n            listed = None\n        hits += bool(listed)\n        print(f"  {Y}{l:<28}{W} {(R + _t(\'LISTED\') if listed else G + _t(\'clean\') if listed is False else C + _t(\'error\'))}{W}")\n    (err if hits else ok)(f\'Listed on {hits}/{len(LISTS)} blacklists\')\n\ndef main():\n    banner(_t(\'IP blacklist check (DNSBL)\'), \'\')\n    loop(\'IP address (your mail server / IP)\', run, False)\nmain()\n'), ('TorExitCheck', 'Is an IP a Tor exit node?', "CACHE = {}\n\ndef run(s):\n    if 'list' not in CACHE:\n        info(_t('Downloading the current Tor exit list ...'))\n        CACHE['list'] = set(fetch('https://check.torproject.org/torbulkexitlist').split())\n    kv(s, _t('TOR EXIT NODE') if s.strip() in CACHE['list'] else _t('not a Tor exit'), R if s.strip() in CACHE['list'] else G)\n    kv(_t('Exit nodes known'), len(CACHE['list']))\n\ndef main():\n    banner(_t('Is an IP a Tor exit node?'), '')\n    loop('IP address', run, False)\nmain()\n"), ('DomainBreaches', 'Known data breaches for a domain/company', 'URL = \'https://haveibeenpwned.com/api/v3/breaches?domain={q}\'\nFIELDS = []\nITEMS = \'\'\nITEM_FIELDS = [(_t(\'Name\'), \'Title\'), (_t(\'Date\'), \'BreachDate\'), (_t(\'Accounts\'), \'PwnCount\'), (_t(\'Data leaked\'), \'DataClasses\'), (_t(\'Verified\'), \'IsVerified\')]\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Known data breaches for a domain/company\'), _t(\'From Have I Been Pwned (public list)\'))\n    while True:\n        q = ask(_t(\'Domain (e.g. adobe.com)\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'DomainBreaches\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('LatestBreaches', 'Recent public data breaches', 'URL = \'https://haveibeenpwned.com/api/v3/latestbreach{q}\'\nFIELDS = [(_t(\'Name\'), \'Title\'), (_t(\'Domain\'), \'Domain\'), (_t(\'Breach date\'), \'BreachDate\'), (_t(\'Added\'), \'AddedDate\'), (_t(\'Accounts\'), \'PwnCount\'), (_t(\'Data\'), \'DataClasses\')]\nITEMS = None\nITEM_FIELDS = []\nTEXT = False\nHEADERS = {}\nQUOTE = False\nLIMIT = 15\nTRANSFORM = "\'\'"\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Recent public data breaches\'), \'\')\n    while True:\n        q = ask(_t(\'Press Enter\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'LatestBreaches\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('HashIdentifier', 'Hash type identifier', "T = [(32, '^[a-f0-9]{32}$', 'MD5 / NTLM / MD4'), (40, '^[a-f0-9]{40}$', 'SHA-1 / RIPEMD-160'), (56, '^[a-f0-9]{56}$', 'SHA-224 / SHA3-224'), (64, '^[a-f0-9]{64}$', 'SHA-256 / SHA3-256 / BLAKE2s'), (96, '^[a-f0-9]{96}$', 'SHA-384 / SHA3-384'), (128, '^[a-f0-9]{128}$', 'SHA-512 / SHA3-512 / BLAKE2b / Whirlpool'), (8, '^[a-f0-9]{8}$', 'CRC32 / Adler-32'), (16, '^[a-f0-9]{16}$', 'MySQL323 / half-MD5')]\n\ndef run(s):\n    s = s.strip()\n    low = s.lower()\n    found = []\n    if s.startswith('$2'):\n        found.append('bcrypt')\n    if s.startswith('$argon2'):\n        found.append('Argon2')\n    if s.startswith('$6$'):\n        found.append('SHA-512 crypt (Linux)')\n    if s.startswith('$5$'):\n        found.append('SHA-256 crypt')\n    if s.startswith('$1$'):\n        found.append('MD5 crypt')\n    if s.startswith('pbkdf2'):\n        found.append('PBKDF2 (Django etc.)')\n    if re.match('^\\\\*[A-F0-9]{40}$', s):\n        found.append('MySQL 4.1+')\n    for n, p, name in T:\n        if re.match(p, low):\n            found.append(name)\n    if re.match('^[A-Za-z0-9+/]+=*$', s) and len(s) % 4 == 0 and (not found):\n        found.append('Base64 data (not a hash?)')\n    kv(_t('Length'), len(s))\n    kv(_t('Possible types'), ', '.join(found) or 'unknown', G if found else Y)\n\ndef main():\n    banner(_t('Hash type identifier'), '')\n    loop('Hash string', run, False)\nmain()\n"), ('HashLookup', 'Is this file known? (hash lookup – CIRCL)', 'def run(s):\n    p = os.path.expanduser(s.strip().strip(\'\\\'"\'))\n    if os.path.isfile(p):\n        h = hashlib.sha256(open(p, \'rb\').read()).hexdigest()\n        kv(\'SHA256\', h)\n    else:\n        h = s.strip().lower()\n    kind = {32: \'md5\', 40: \'sha1\', 64: \'sha256\'}.get(len(h))\n    if not kind:\n        err(_t(\'Need an MD5, SHA1 or SHA256 hash\'))\n        return\n    try:\n        d = jget(f\'https://hashlookup.circl.lu/lookup/{kind}/{h}\')\n    except urllib.error.HTTPError as e:\n        if e.code == 404:\n            info(_t(\'Unknown hash (not in the known-files database – not good or bad)\'))\n            return\n        raise\n    for k in (\'FileName\', \'FileSize\', \'ProductCode\', \'OpSystemCode\', \'source\', \'KnownMalicious\', \'hashlookup:trust\', \'mimetype\'):\n        if d.get(k) not in (None, \'\'):\n            kv(k, short(d[k], 90))\n    ok(_t(\'Known file\'))\n\ndef main():\n    banner(_t(\'Is this file known? (hash lookup – CIRCL)\'), \'\')\n    loop(\'MD5 / SHA1 / SHA256 hash or file path\', run, False)\nmain()\n'), ('PasswordLeakCheck2', 'Is my password leaked? (safe k-anonymity)', 'import getpass\n\ndef run(s):\n    h = hashlib.sha1(s.encode()).hexdigest().upper()\n    for line in fetch(\'https://api.pwnedpasswords.com/range/\' + h[:5]).splitlines():\n        suf, _, n = line.partition(\':\')\n        if suf == h[5:]:\n            err(f"{_t(\'LEAKED \')}{int(n):,}{_t(\' times – change it everywhere!\')}")\n            return\n    ok(_t(\'Not found in known leaks\'))\n\ndef main():\n    banner(_t(\'Is my password leaked? (safe k-anonymity)\'), \'\')\n    loop(\'Password (only 5 hash characters leave the phone)\', run, False)\nmain()\n'), ('URLExpander', 'URL Expander', 'import requests\n\ndef main():\n    banner(_t(\'URL Expander\'), _t(\'See where a short / suspicious link really goes (without opening it)\'))\n    while True:\n        u = ask(_t("Short link (\'exit\' to quit)"))\n        if u.lower() in (\'exit\', \'q\'):\n            break\n        if not u:\n            continue\n        if not u.startswith(\'http\'):\n            u = \'http://\' + u\n        try:\n            r = requests.head(u, allow_redirects=True, timeout=15, headers={\'User-Agent\': \'Mozilla/5.0\'})\n            chain = [h.url for h in r.history] + [r.url]\n        except Exception as e:\n            err(str(e))\n            continue\n        print()\n        for i, step in enumerate(chain):\n            print(f\'  {Y}{i}{W} {step}\')\n        ok(f"{_t(\'Final destination: \')}{chain[-1]}")\n        print()\nmain()\n'), ('CVELookup', 'CVE vulnerability details (NVD + EPSS + CISA KEV)', 'KEV = {}\n\ndef run(s):\n    c = s.strip().upper()\n    d = jget(\'https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=\' + c)\n    v = d[\'vulnerabilities\'][0][\'cve\']\n    kv(\'CVE\', v[\'id\'])\n    kv(_t(\'Published\'), v.get(\'published\', \'\')[:10])\n    kv(_t(\'Status\'), v.get(\'vulnStatus\'))\n    m = v.get(\'metrics\', {})\n    for k in (\'cvssMetricV31\', \'cvssMetricV30\', \'cvssMetricV2\'):\n        if m.get(k):\n            cv = m[k][0][\'cvssData\']\n            sc = cv.get(\'baseScore\')\n            kv(\'CVSS \' + cv.get(\'version\', \'\'), f"{sc} {cv.get(\'baseSeverity\', m[k][0].get(\'baseSeverity\', \'\'))}", R if sc and sc >= 7 else Y)\n            break\n    print(\'\\n  \' + short(next((x[\'value\'] for x in v[\'descriptions\'] if x[\'lang\'] == \'en\'), \'\'), 600) + \'\\n\')\n    try:\n        e = jget(\'https://api.first.org/data/v1/epss?cve=\' + c)[\'data\'][0]\n        kv(_t(\'EPSS (exploit chance 30d)\'), f"{float(e[\'epss\']) * 100:.2f}{_t(\'%  (percentile \')}{float(e[\'percentile\']) * 100:.0f})")\n    except Exception:\n        pass\n    try:\n        if not KEV:\n            KEV.update({x[\'cveID\']: x for x in jget(\'https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json\', timeout=60)[\'vulnerabilities\']})\n        k = KEV.get(c)\n        kv(_t(\'Exploited in the wild (CISA KEV)\'), f"{_t(\'YES – \')}{k[\'vendorProject\']} {k[\'product\']}{_t(\', added \')}{k[\'dateAdded\']}" if k else _t(\'no\'), R if k else G)\n    except Exception:\n        pass\n    for r in v.get(\'references\', [])[:6]:\n        print(f"  {C}{r[\'url\']}{W}")\n\ndef main():\n    banner(_t(\'CVE vulnerability details (NVD + EPSS + CISA KEV)\'), \'\')\n    loop(\'CVE ID (e.g. CVE-2024-3400)\', run, False)\nmain()\n'), ('CVESearch', 'Search vulnerabilities by product', 'URL = \'https://services.nvd.nist.gov/rest/json/cves/2.0?resultsPerPage=20&keywordSearch={q}\'\nFIELDS = []\nITEMS = \'vulnerabilities\'\nITEM_FIELDS = [(\'CVE\', \'cve.id\'), (_t(\'Published\'), \'cve.published\'), (_t(\'Score\'), \'cve.metrics.cvssMetricV31.0.cvssData.baseScore\'), (_t(\'Description\'), \'cve.descriptions.0.value\')]\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Search vulnerabilities by product\'), \'\')\n    while True:\n        q = ask(_t(\'Product / keyword (e.g. wordpress plugin, openssh)\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'CVESearch\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n')]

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
