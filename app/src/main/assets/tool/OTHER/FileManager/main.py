#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - FileManager
# m7l-requires: openssl
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "? type YES": "؟ اكتب YES", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Base name [file]": "الاسم الأساسي [file]", "Bulk file renamer": "إعادة تسمية ملفات بالجملة", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "Created": "تاريخ الإنشاء", "DOES NOT MATCH": "غير مطابق", "Depth [3]": "العمق [3]", "Detected": "تم الكشف", "Done": "تم", "Duplicate file finder": "البحث عن الملفات المكررة", "Encrypt / decrypt files (AES-256 via openssl)": "تشفير / فك تشفير ملفات (AES-256 عبر openssl)", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Exit": "خروج", "Expected hash (md5/sha1/sha256/sha512)": "الـ hash المتوقع (md5/sha1/sha256/sha512)", "Extension": "الامتداد", "Extracted to": "تم الاستخراج في", "Fetching": "جاري جلب", "File or folder path": "مسار ملف أو مجلد", "File path": "مسار الملف", "File path (join: give the .part001 file)": "مسار الملف (للدمج: اعطني ملف .part001)", "Find": "بحث", "Find files by name / extension": "بحث عن ملفات بالاسم / الامتداد", "First bytes": "أول البايتات", "Folder": "المجلد", "Folder not found": "المجلد غير موجود", "Folder size breakdown": "تفصيل حجم المجلد", "Folder tree view": "عرض شجرة المجلد", "Folder:": "المجلد:", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "GB in": "GB في", "GB of": "GB من", "Instagram:": "انستقرام:", "Joined": "انضم", "Largest files (free up space)": "أكبر الملفات (فضّي مساحة)", "MATCH – file is authentic": "مطابق – الملف أصلي", "MP3 audio": "صوت MP3", "Mode: 1) prefix  2) number sequence  3) replace text  4) lower-case": "الوضع: 1) بادئة  2) ترقيم  3) استبدال نص  4) حروف صغيرة", "Name part or *.ext": "جزء من الاسم أو *.ext", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "Part size MB [50]": "حجم الجزء MB [50]", "Passwords differ": "كلمات السر مختلفة", "Permanently overwrite and delete": "استبدال وحذف نهائي لـ", "Prefix": "البادئة", "Press Enter": "اضغط Enter", "Real file type detector (magic bytes)": "كاشف نوع الملف الحقيقي (magic bytes)", "Rename": "إعادة تسمية", "Replace with": "استبدل بـ", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Search in [/sdcard]": "البحث في [/sdcard]", "Secure file shredder": "تقطيع الملفات بأمان", "Shredded (note: flash storage may keep old blocks)": "تم التقطيع (ملاحظة: ذاكرة الفلاش ممكن تحتفظ ببقايا)", "Size": "الحجم", "Split / join big files": "تقسيم / دمج ملفات كبيرة", "Storage free": "المساحة الفاضية", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram:": "تيليجرام:", "Total scanned": "مجموع المفحوص", "Units:": "الوحدات:", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "Verify a download checksum": "التحقق من checksum ملف", "Wasted space:": "المساحة الضايعة:", "YES": "نعم", "ZIP create / extract / list": "ZIP إنشاء / استخراج / عرض", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "bytes": "بايت", "file": "الملف", "files": "ملف", "files? (y/N)": "ملف؟ (y/N)", "first 300": "أول 300", "folder": "المجلد", "found": "تم إيجاده", "l = list, x = extract": "l = عرض، x = استخراج", "logo image (PNG)": "صورة الشعار (PNG)", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "music (optional)": "الموسيقى (اختياري)", "parts created next to the file": "جزء انسوى جنب الملف", "parts →": "جزء ←", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "result(s)": "نتيجة", "subtitle": "ترجمة", "tools  •  type a number": "أداة  •  اكتب رقم", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "wrong password?": "كلمة السر غلط؟", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'File manager tools  |  إدارة الملفات'
SUBS = [('FileFinder', 'Find files by name / extension', 'import fnmatch\n\ndef run(s):\n    root = os.path.expanduser(ask(_t(\'Search in [/sdcard]\')) or \'/sdcard\')\n    pat = s if any((c in s for c in \'*?\')) else f\'*{s}*\'\n    n = 0\n    for d, _, fs in os.walk(root):\n        for f in fs:\n            if fnmatch.fnmatch(f.lower(), pat.lower()):\n                p = os.path.join(d, f)\n                n += 1\n                print(f\'  {G}{os.path.getsize(p) / 1024:9.1f} KB{W}  {p}\')\n                if n >= 300:\n                    info(_t(\'first 300\'))\n                    return\n    ok(f"{n}{_t(\' found\')}")\n\ndef main():\n    banner(_t(\'Find files by name / extension\'), \'\')\n    loop(\'Name part or *.ext\', run, False)\nmain()\n'), ('LargeFileFinder', 'Largest files (free up space)', 'def run(s):\n    root = os.path.expanduser(s or \'/sdcard\')\n    L = []\n    for d, _, fs in os.walk(root):\n        for f in fs:\n            try:\n                p = os.path.join(d, f)\n                L.append((os.path.getsize(p), p))\n            except Exception:\n                pass\n    L.sort(reverse=True)\n    for n, p in L[:40]:\n        print(f\'  {(R if n > 500000000.0 else Y if n > 100000000.0 else G)}{n / 1048576:9.1f} MB{W}  {p}\')\n    kv(_t(\'Total scanned\'), f"{sum((n for n, _ in L)) / 1073741824:.2f}{_t(\' GB in \')}{len(L)}{_t(\' files\')}")\n\ndef main():\n    banner(_t(\'Largest files (free up space)\'), \'\')\n    loop(\'Folder\', run, True)\nmain()\n'), ('DuplicateFinder', 'Duplicate file finder', 'def run(s):\n    root = os.path.expanduser(s or \'/sdcard/Download\')\n    by = {}\n    for d, _, fs in os.walk(root):\n        for f in fs:\n            p = os.path.join(d, f)\n            try:\n                by.setdefault(os.path.getsize(p), []).append(p)\n            except Exception:\n                pass\n    dup, waste = ({}, 0)\n    for size, ps in by.items():\n        if len(ps) > 1 and size > 0:\n            for p in ps:\n                h = hashlib.md5(open(p, \'rb\').read(1 << 20)).hexdigest() + str(size)\n                dup.setdefault(h, []).append(p)\n    for h, ps in dup.items():\n        if len(ps) > 1:\n            waste += os.path.getsize(ps[0]) * (len(ps) - 1)\n            print(f\'\\n  {Y}{os.path.getsize(ps[0]) / 1048576:.2f} MB × {len(ps)}{W}\')\n            for p in ps:\n                print(\'    \' + p)\n    ok(f"{_t(\'Wasted space: \')}{waste / 1048576:.1f} MB")\n\ndef main():\n    banner(_t(\'Duplicate file finder\'), \'\')\n    loop(\'Folder\', run, True)\nmain()\n'), ('DiskUsage', 'Folder size breakdown', 'def size(p):\n    t = 0\n    for d, _, fs in os.walk(p):\n        for f in fs:\n            try:\n                t += os.path.getsize(os.path.join(d, f))\n            except Exception:\n                pass\n    return t\n\ndef run(s):\n    root = os.path.expanduser(s or \'/sdcard\')\n    st = os.statvfs(root)\n    kv(_t(\'Storage free\'), f"{st.f_bavail * st.f_frsize / 1073741824:.2f}{_t(\' GB of \')}{st.f_blocks * st.f_frsize / 1073741824:.2f} GB")\n    rows = sorted(((size(os.path.join(root, e)) if os.path.isdir(os.path.join(root, e)) else os.path.getsize(os.path.join(root, e)), e) for e in os.listdir(root)), reverse=True)\n    top = rows[0][0] if rows and rows[0][0] else 1\n    for n, e in rows[:30]:\n        print(f"  {G}{n / 1048576:10.1f} MB{W} {\'▇\' * int(n / top * 30):<30} {e}")\n\ndef main():\n    banner(_t(\'Folder size breakdown\'), \'\')\n    loop(\'Folder\', run, True)\nmain()\n'), ('FolderTree', 'Folder tree view', "def tree(p, pre='', depth=0, maxd=3):\n    try:\n        es = sorted(os.listdir(p))\n    except Exception:\n        return\n    for i, e in enumerate(es[:60]):\n        last = i == len(es[:60]) - 1\n        full = os.path.join(p, e)\n        print(pre + ('└── ' if last else '├── ') + (B + e + '/' + W if os.path.isdir(full) else e))\n        if os.path.isdir(full) and depth < maxd:\n            tree(full, pre + ('    ' if last else '│   '), depth + 1, maxd)\n\ndef run(s):\n    tree(os.path.expanduser(s), maxd=int(ask(_t('Depth [3]')) or 3))\n\ndef main():\n    banner(_t('Folder tree view'), '')\n    loop('Folder', run, False)\nmain()\n"), ('BulkRename', 'Bulk file renamer', 'def run(s):\n    d = os.path.expanduser(s)\n    files = sorted((f for f in os.listdir(d) if os.path.isfile(os.path.join(d, f))))\n    mode = ask(_t(\'Mode: 1) prefix  2) number sequence  3) replace text  4) lower-case\')).strip()\n    plan = []\n    if mode == \'1\':\n        p = ask(_t(\'Prefix\'))\n        plan = [(f, p + f) for f in files]\n    elif mode == \'2\':\n        base = ask(_t(\'Base name [file]\')) or \'file\'\n        plan = [(f, f\'{base}_{i:03d}{os.path.splitext(f)[1]}\') for i, f in enumerate(files, 1)]\n    elif mode == \'3\':\n        a, b = (ask(_t(\'Find\')), ask(_t(\'Replace with\')))\n        plan = [(f, f.replace(a, b)) for f in files if a in f]\n    elif mode == \'4\':\n        plan = [(f, f.lower()) for f in files]\n    plan = [(a, b) for a, b in plan if a != b]\n    for a, b in plan[:20]:\n        print(f\'  {a}  {Y}→{W}  {G}{b}{W}\')\n    if plan and ask(f"{_t(\'Rename \')}{len(plan)}{_t(\' files? (y/N)\')}").lower() == \'y\':\n        for a, b in plan:\n            os.rename(os.path.join(d, a), os.path.join(d, b))\n        ok(_t(\'Done\'))\n\ndef main():\n    banner(_t(\'Bulk file renamer\'), \'\')\n    loop(\'Folder\', run, False)\nmain()\n'), ('ZipTool', 'ZIP create / extract / list', 'import zipfile\n\ndef run(s):\n    p = os.path.expanduser(s.rstrip(\'/\'))\n    if zipfile.is_zipfile(p):\n        z = zipfile.ZipFile(p)\n        a = ask(_t(\'l = list, x = extract\')).lower()\n        if a == \'l\':\n            for i in z.infolist()[:200]:\n                print(f\'  {i.file_size / 1024:9.1f} KB  {i.filename}\')\n        else:\n            dst = os.path.splitext(p)[0]\n            z.extractall(dst)\n            ok(f"{_t(\'Extracted to \')}{dst}")\n    else:\n        dst = p + \'.zip\'\n        with zipfile.ZipFile(dst, \'w\', zipfile.ZIP_DEFLATED) as z:\n            if os.path.isdir(p):\n                for d, _, fs in os.walk(p):\n                    for f in fs:\n                        full = os.path.join(d, f)\n                        z.write(full, os.path.relpath(full, os.path.dirname(p)))\n            else:\n                z.write(p, os.path.basename(p))\n        ok(f"{_t(\'Created \')}{dst} ({os.path.getsize(dst) / 1048576:.2f} MB)")\n\ndef main():\n    banner(_t(\'ZIP create / extract / list\'), \'\')\n    loop(\'File or folder path\', run, False)\nmain()\n'), ('FileSplitter', 'Split / join big files', 'import glob\n\ndef run(s):\n    p = os.path.expanduser(s)\n    if p.endswith(\'.part001\'):\n        base = p[:-8]\n        parts = sorted(glob.glob(glob.escape(base) + \'.part*\'))\n        with open(base, \'wb\') as o:\n            for q in parts:\n                o.write(open(q, \'rb\').read())\n        ok(f"{_t(\'Joined \')}{len(parts)}{_t(\' parts → \')}{base}")\n        return\n    mb = float(ask(_t(\'Part size MB [50]\')) or 50)\n    n = 0\n    with open(p, \'rb\') as f:\n        while True:\n            b = f.read(int(mb * 1048576))\n            if not b:\n                break\n            n += 1\n            open(f\'{p}.part{n:03d}\', \'wb\').write(b)\n    ok(f"{n}{_t(\' parts created next to the file\')}")\n\ndef main():\n    banner(_t(\'Split / join big files\'), \'\')\n    loop(\'File path (join: give the .part001 file)\', run, False)\nmain()\n'), ('FileTypeDetector', 'Real file type detector (magic bytes)', 'SIG = [(b\'\\x89PNG\', \'PNG image\'), (b\'\\xff\\xd8\\xff\', \'JPEG image\'), (b\'GIF8\', \'GIF image\'), (b\'%PDF\', \'PDF document\'), (b\'PK\\x03\\x04\', \'ZIP / APK / DOCX / XLSX / JAR\'), (b\'Rar!\', \'RAR archive\'), (b\'7z\\xbc\\xaf\', \'7-Zip archive\'), (b\'\\x1f\\x8b\', \'GZIP\'), (b\'BZh\', \'BZIP2\'), (b\'\\x7fELF\', \'ELF executable (Linux/Android)\'), (b\'MZ\', \'Windows EXE/DLL\'), (b\'RIFF\', \'RIFF (WAV / AVI / WEBP)\'), (b\'ID3\', \'MP3 audio\'), (b\'OggS\', \'OGG\'), (b\'fLaC\', \'FLAC\'), (b\'\\x00\\x00\\x00\', \'MP4 / MOV / 3GP (ftyp)\'), (b\'SQLite format 3\', \'SQLite database\'), (b\'dex\\n\', \'Android DEX\'), (b\'\\xca\\xfe\\xba\\xbe\', \'Java class / Mach-O\'), (b\'{\', \'JSON / text\'), (b\'<\', \'XML / HTML\')]\n\ndef run(s):\n    p = os.path.expanduser(s)\n    h = open(p, \'rb\').read(32)\n    t = next((n for sig, n in SIG if h.startswith(sig) or (sig == b\'\\x00\\x00\\x00\' and h[4:8] == b\'ftyp\')), \'unknown / plain data\')\n    kv(_t(\'Detected\'), t, G)\n    kv(_t(\'Extension\'), os.path.splitext(p)[1] or \'-\')\n    kv(_t(\'Size\'), f"{os.path.getsize(p):,}{_t(\' bytes\')}")\n    kv(_t(\'First bytes\'), h[:16].hex(\' \'))\n\ndef main():\n    banner(_t(\'Real file type detector (magic bytes)\'), \'\')\n    loop(\'File path\', run, False)\nmain()\n'), ('FileEncryptor', 'Encrypt / decrypt files (AES-256 via openssl)', 'import getpass\n\ndef run(s):\n    p = os.path.expanduser(s)\n    pw = getpass.getpass(f\'{M}➜ Password: {W}\')\n    if p.endswith(\'.enc\'):\n        out = p[:-4]\n        cmd = [\'openssl\', \'enc\', \'-d\', \'-aes-256-cbc\', \'-pbkdf2\', \'-iter\', \'200000\', \'-in\', p, \'-out\', out, \'-pass\', \'fd:0\']\n    else:\n        if getpass.getpass(f\'{M}➜ Repeat: {W}\') != pw:\n            err(_t(\'Passwords differ\'))\n            return\n        out = p + \'.enc\'\n        cmd = [\'openssl\', \'enc\', \'-aes-256-cbc\', \'-pbkdf2\', \'-iter\', \'200000\', \'-salt\', \'-in\', p, \'-out\', out, \'-pass\', \'fd:0\']\n    r = subprocess.run(cmd, input=pw.encode(), capture_output=True)\n    ok(f"{_t(\'Saved \')}{out}") if r.returncode == 0 else err(r.stderr.decode() or \'wrong password?\')\n\ndef main():\n    banner(_t(\'Encrypt / decrypt files (AES-256 via openssl)\'), \'\')\n    loop(\'File path\', run, False)\nmain()\n'), ('SecureDelete', 'Secure file shredder', 'def run(s):\n    p = os.path.expanduser(s)\n    if ask(f"{_t(\'Permanently overwrite and delete \')}{p}{_t(\'? type YES\')}").strip() != \'YES\':\n        return\n    n = os.path.getsize(p)\n    with open(p, \'r+b\') as f:\n        for _ in range(3):\n            f.seek(0)\n            left = n\n            while left:\n                k = min(left, 1 << 20)\n                f.write(os.urandom(k))\n                left -= k\n            f.flush()\n            os.fsync(f.fileno())\n    os.remove(p)\n    ok(_t(\'Shredded (note: flash storage may keep old blocks)\'))\n\ndef main():\n    banner(_t(\'Secure file shredder\'), \'\')\n    loop(\'File path\', run, False)\nmain()\n'), ('FileChecksumVerify', 'Verify a download checksum', "def run(s):\n    p = os.path.expanduser(s)\n    want = ask(_t('Expected hash (md5/sha1/sha256/sha512)')).strip().lower()\n    algo = {32: 'md5', 40: 'sha1', 64: 'sha256', 128: 'sha512'}.get(len(want), 'sha256')\n    h = hashlib.new(algo)\n    with open(p, 'rb') as f:\n        for b in iter(lambda: f.read(1 << 20), b''):\n            h.update(b)\n    kv(algo, h.hexdigest())\n    ok(_t('MATCH – file is authentic')) if h.hexdigest() == want else err(_t('DOES NOT MATCH'))\n\ndef main():\n    banner(_t('Verify a download checksum'), '')\n    loop('File path', run, False)\nmain()\n")]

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
