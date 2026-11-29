#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - DataFormats
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"#hex or r,g,b": "#hex أو r,g,b", "('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "Android int": "رقم أندرويد", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Base64 / Base32 / Hex / binary text": "نص Base64 / Base32 / Hex / ثنائي", "Best text color": "أفضل لون للنص", "Binary": "ثنائي", "CSV file path": "مسار ملف CSV", "CSV viewer & column stats": "عارض CSV وإحصائيات الأعمدة", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "Color converter (HEX / RGB / HSL)": "محوّل الألوان (HEX / RGB / HSL)", "Columns": "الأعمدة", "Complementary": "اللون المكمّل", "Decimal bytes": "البايتات بالعشري", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Exit": "خروج", "Fetching": "جاري جلب", "File path (.json or .csv)": "مسار الملف (.json أو .csv)", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "Instagram:": "انستقرام:", "Invalid JSON:": "JSON غير صالح:", "JSON formatter / validator": "منسّق / مدقق JSON", "JSON text or file path": "نص JSON أو مسار ملف", "JSON ↔ CSV converter": "محوّل JSON ↔ CSV", "Markdown file path": "مسار ملف Markdown", "Markdown → HTML file": "Markdown ← ملف HTML", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "Press Enter": "اضغط Enter", "Rows": "الصفوف", "Save full text? (y/N)": "تحفظ النص كامل؟ (y/N)", "Save pretty version? (y/N)": "تحفظ النسخة المرتبة؟ (y/N)", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram:": "تيليجرام:", "Text (or 'file:<path>' to encode a file)": "النص (أو 'file:<path>' لترميز ملف)", "URL": "الرابط", "Units:": "الوحدات:", "Valid JSON": "JSON صالح", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "Web page → clean text": "صفحة ويب ← نص نظيف", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "black": "أسود", "file": "الملف", "folder": "المجلد", "logo image (PNG)": "صورة الشعار (PNG)", "max": "أعلى", "mean": "متوسط", "min": "دقيقة", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "music (optional)": "الموسيقى (اختياري)", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "result(s)": "نتيجة", "subtitle": "ترجمة", "sum": "مجموع", "tools  •  type a number": "أداة  •  اكتب رقم", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "white": "أبيض", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'Data formats  |  JSON / CSV / HTML'
SUBS = [('JSONFormatter', 'JSON formatter / validator', 'def run(s):\n    p = os.path.expanduser(s)\n    raw = open(p, encoding=\'utf-8\').read() if os.path.isfile(p) else s\n    try:\n        d = json.loads(raw)\n    except json.JSONDecodeError as e:\n        err(f"{_t(\'Invalid JSON: \')}{e}")\n        return\n    out = json.dumps(d, indent=2, ensure_ascii=False)\n    print(out[:5000])\n    ok(_t(\'Valid JSON\'))\n    if os.path.isfile(p) and ask(_t(\'Save pretty version? (y/N)\')).lower() == \'y\':\n        q = os.path.splitext(p)[0] + \'_pretty.json\'\n        open(q, \'w\', encoding=\'utf-8\').write(out)\n        ok(q)\n\ndef main():\n    banner(_t(\'JSON formatter / validator\'), \'\')\n    loop(\'JSON text or file path\', run, False)\nmain()\n'), ('JSONtoCSV', 'JSON ↔ CSV converter', 'import csv\n\ndef run(s):\n    p = os.path.expanduser(s)\n    if p.endswith(\'.csv\'):\n        rows = list(csv.DictReader(open(p, encoding=\'utf-8\', errors=\'replace\')))\n        q = p[:-4] + \'.json\'\n        open(q, \'w\', encoding=\'utf-8\').write(json.dumps(rows, indent=2, ensure_ascii=False))\n    else:\n        d = json.load(open(p, encoding=\'utf-8\'))\n        d = d if isinstance(d, list) else next((v for v in d.values() if isinstance(v, list)), [d])\n        keys = list(dict.fromkeys((k for r in d for k in r)))\n        q = os.path.splitext(p)[0] + \'.csv\'\n        with open(q, \'w\', newline=\'\', encoding=\'utf-8\') as f:\n            w = csv.DictWriter(f, keys)\n            w.writeheader()\n            for r in d:\n                w.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for k, v in r.items()})\n    ok(f"{_t(\'Saved \')}{q}")\n\ndef main():\n    banner(_t(\'JSON ↔ CSV converter\'), \'\')\n    loop(\'File path (.json or .csv)\', run, False)\nmain()\n'), ('CSVViewer', 'CSV viewer & column stats', 'import csv, statistics\n\ndef run(s):\n    rows = list(csv.reader(open(os.path.expanduser(s), encoding=\'utf-8\', errors=\'replace\')))\n    head, data = (rows[0], rows[1:])\n    widths = [min(18, max((len(str(r[i])) if i < len(r) else 0 for r in rows[:30]))) for i in range(len(head))]\n    for r in rows[:25]:\n        print(\'  \' + \' │ \'.join((f"{(str(r[i]) if i < len(r) else \'\'):<{widths[i]}.{widths[i]}}" for i in range(len(head)))))\n    kv(_t(\'Rows\'), len(data))\n    kv(_t(\'Columns\'), len(head))\n    for i, h in enumerate(head):\n        vals = []\n        for r in data:\n            try:\n                vals.append(float(r[i]))\n            except Exception:\n                pass\n        if len(vals) > 1:\n            kv(h[:20], f"{_t(\'min \')}{fmt(min(vals))}{_t(\'  max \')}{fmt(max(vals))}{_t(\'  mean \')}{fmt(statistics.mean(vals))}{_t(\'  sum \')}{fmt(sum(vals))}")\n\ndef main():\n    banner(_t(\'CSV viewer & column stats\'), \'\')\n    loop(\'CSV file path\', run, False)\nmain()\n'), ('HTMLtoText', 'Web page → clean text', "import html as H\n\ndef run(s):\n    t = fetch(s if s.startswith('http') else 'https://' + s)\n    t = re.sub('(?is)<(script|style|noscript|svg).*?</\\\\1>', ' ', t)\n    t = re.sub('(?i)<br\\\\s*/?>|</p>|</h\\\\d>|</li>|</div>', '\\n', t)\n    t = H.unescape(re.sub('<[^>]+>', ' ', t))\n    t = '\\n'.join((l.strip() for l in t.splitlines() if len(l.strip()) > 2))\n    print(t[:4000])\n    if ask(_t('Save full text? (y/N)')).lower() == 'y':\n        save('page_' + time.strftime('%H%M%S') + '.txt', t)\n\ndef main():\n    banner(_t('Web page → clean text'), '')\n    loop('URL', run, False)\nmain()\n"), ('MarkdownToHTML', 'Markdown → HTML file', 'import html as H\n\ndef conv(md):\n    out, inlist = ([], False)\n    for line in md.splitlines():\n        l = H.escape(line)\n        l = re.sub(\'\\\\*\\\\*(.+?)\\\\*\\\\*\', \'<b>\\\\1</b>\', l)\n        l = re.sub(\'\\\\*(.+?)\\\\*\', \'<i>\\\\1</i>\', l)\n        l = re.sub(\'`(.+?)`\', \'<code>\\\\1</code>\', l)\n        l = re.sub(\'\\\\[(.+?)\\\\]\\\\((.+?)\\\\)\', \'<a href="\\\\2">\\\\1</a>\', l)\n        m = re.match(\'^(#{1,6})\\\\s+(.*)\', l)\n        if re.match(\'^\\\\s*[-*]\\\\s+\', l):\n            if not inlist:\n                out.append(\'<ul>\')\n                inlist = True\n            out.append(\'<li>\' + re.sub(\'^\\\\s*[-*]\\\\s+\', \'\', l) + \'</li>\')\n            continue\n        if inlist:\n            out.append(\'</ul>\')\n            inlist = False\n        out.append(f\'<h{len(m.group(1))}>{m.group(2)}</h{len(m.group(1))}>\' if m else f\'<p>{l}</p>\' if l.strip() else \'\')\n    return \'<!doctype html><meta charset=utf-8><style>body{font-family:sans-serif;max-width:760px;margin:auto;padding:16px}</style>\' + \'\\n\'.join(out)\n\ndef run(s):\n    p = os.path.expanduser(s)\n    q = os.path.splitext(p)[0] + \'.html\'\n    open(q, \'w\', encoding=\'utf-8\').write(conv(open(p, encoding=\'utf-8\').read()))\n    ok(f"{_t(\'Saved \')}{q}")\n\ndef main():\n    banner(_t(\'Markdown → HTML file\'), \'\')\n    loop(\'Markdown file path\', run, False)\nmain()\n'), ('Base64Tool', 'Base64 / Base32 / Hex / binary text', 'def run(s):\n    if s.startswith(\'file:\'):\n        p = os.path.expanduser(s[5:])\n        b = open(p, \'rb\').read()\n        q = p + \'.b64.txt\'\n        open(q, \'w\').write(base64.b64encode(b).decode())\n        ok(f"{_t(\'Saved \')}{q}")\n        return\n    b = s.encode()\n    kv(\'Base64\', base64.b64encode(b).decode())\n    kv(\'Base64 URL\', base64.urlsafe_b64encode(b).decode())\n    kv(\'Base32\', base64.b32encode(b).decode())\n    kv(\'Hex\', b.hex())\n    kv(_t(\'Binary\'), \' \'.join((f\'{x:08b}\' for x in b))[:300])\n    kv(_t(\'Decimal bytes\'), \' \'.join(map(str, b))[:300])\n    for name, f in ((\'from Base64\', base64.b64decode), (\'from Base32\', base64.b32decode), (\'from Hex\', bytes.fromhex)):\n        try:\n            kv(name, f(s.strip()).decode(\'utf-8\'))\n        except Exception:\n            pass\n\ndef main():\n    banner(_t(\'Base64 / Base32 / Hex / binary text\'), \'\')\n    loop("Text (or \'file:<path>\' to encode a file)", run, False)\nmain()\n'), ('ColorConverter', 'Color converter (HEX / RGB / HSL)', 'import colorsys\n\ndef run(s):\n    s = s.strip()\n    if s.startswith(\'#\') or re.fullmatch(\'[0-9a-fA-F]{6}\', s):\n        h = s.lstrip(\'#\')\n        r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))\n    else:\n        r, g, b = (int(x) for x in re.split(\'[\\\\s,]+\', s)[:3])\n    hh, l, ss = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)\n    kv(\'HEX\', f\'#{r:02X}{g:02X}{b:02X}\')\n    kv(\'RGB\', f\'rgb({r}, {g}, {b})\')\n    kv(\'HSL\', f\'hsl({hh * 360:.0f}, {ss * 100:.0f}%, {l * 100:.0f}%)\')\n    kv(_t(\'Android int\'), f\'0xFF{r:02X}{g:02X}{b:02X}\')\n    kv(_t(\'Complementary\'), f\'#{255 - r:02X}{255 - g:02X}{255 - b:02X}\')\n    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b\n    kv(_t(\'Best text color\'), _t(\'black\') if lum > 140 else _t(\'white\'))\n    print(f"  \\x1b[48;2;{r};{g};{b}m{\' \' * 30}\\x1b[0m")\n\ndef main():\n    banner(_t(\'Color converter (HEX / RGB / HSL)\'), \'\')\n    loop(\'#hex or r,g,b\', run, False)\nmain()\n')]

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
