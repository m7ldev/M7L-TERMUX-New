#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - ImageOSINT
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "Altitude": "الارتفاع", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Author": "المؤلف", "Author names, software, dates and company often stay inside documents": "أسماء الكتّاب والبرامج والتواريخ والشركة غالباً تبقى داخل الملفات", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "Clean copy (no EXIF/GPS):": "نسخة نظيفة (بدون EXIF/GPS):", "Company": "الشركة", "Creator": "المنشئ", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Exit": "خروج", "Fetching": "جاري جلب", "File": "الملف", "File not found": "الملف غير موجود", "File path": "مسار الملف", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "Height": "الارتفاع", "Hidden info inside documents (PDF, Word, Excel, PowerPoint)": "معلومات مخفية داخل الملفات (PDF، Word، Excel، PowerPoint)", "Image URL (public link)": "رابط الصورة (رابط عام)", "Instagram:": "انستقرام:", "Keywords": "الكلمات", "Make": "الشركة المصنعة", "Model": "الموديل", "No EXIF data (WhatsApp/Telegram/Instagram remove it)": "ما فيه بيانات EXIF (واتساب/تيليجرام/انستقرام تمسحها)", "No GPS location inside": "ما فيه موقع GPS", "Not a PDF / Office file": "مو ملف PDF / Office", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "Pages (approx)": "الصفحات (تقريباً)", "Photo EXIF & GPS location reader": "قارئ EXIF وموقع GPS للصور", "Photo path (JPG)": "مسار الصورة (JPG)", "Pictures inside": "الصور داخل الملف", "Press Enter": "اضغط Enter", "Producer": "المنتج", "Remove EXIF / GPS from photos (privacy)": "حذف EXIF / GPS من الصور (خصوصية)", "Reverse image search links": "روابط البحث العكسي بالصور", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Size": "الحجم", "Subject": "الموضوع", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram:": "تيليجرام:", "This photo reveals where it was taken – use MetadataRemover before sharing": "هذي الصورة تكشف مكان تصويرها – استخدم MetadataRemover قبل المشاركة", "Title": "العنوان", "Units:": "الوحدات:", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "bytes removed)": "بايت انحذفت)", "file": "الملف", "folder": "المجلد", "logo image (PNG)": "صورة الشعار (PNG)", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "music (optional)": "الموسيقى (اختياري)", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "result(s)": "نتيجة", "subtitle": "ترجمة", "tools  •  type a number": "أداة  •  اكتب رقم", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'Photo & document OSINT (EXIF, GPS, authors)  |  تحليل الصور والملفات'
SUBS = [('PhotoMetadata', 'Photo EXIF & GPS location reader', 'import struct\nTAGS = {271: \'Make\', 272: \'Model\', 305: \'Software\', 306: \'DateTime\', 36867: \'DateTimeOriginal\', 33434: \'ExposureTime\', 33437: \'FNumber\', 34855: \'ISO\', 37386: \'FocalLength\', 40962: \'Width\', 40963: \'Height\', 315: \'Artist\', 33432: \'Copyright\', 42036: \'LensModel\', 274: \'Orientation\'}\n\ndef read_exif(path):\n    d = open(path, \'rb\').read()\n    i = d.find(b\'Exif\\x00\\x00\')\n    if i < 0:\n        return ({}, {})\n    t = d[i + 6:]\n    e = \'<\' if t[:2] == b\'II\' else \'>\'\n\n    def u16(o):\n        return struct.unpack(e + \'H\', t[o:o + 2])[0]\n\n    def u32(o):\n        return struct.unpack(e + \'I\', t[o:o + 4])[0]\n\n    def val(typ, cnt, off_field):\n        size = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 7: 1, 9: 4, 10: 8}.get(typ, 1) * cnt\n        o = off_field if size <= 4 else u32(off_field)\n        if typ == 2:\n            return t[o:o + cnt].split(b\'\\x00\')[0].decode(\'utf-8\', \'replace\')\n        if typ == 3:\n            return u16(o) if cnt == 1 else [u16(o + 2 * k) for k in range(cnt)]\n        if typ == 4:\n            return u32(o)\n        if typ in (5, 10):\n            r = [(struct.unpack(e + (\'I\' if typ == 5 else \'i\'), t[o + 8 * k:o + 8 * k + 4])[0], struct.unpack(e + (\'I\' if typ == 5 else \'i\'), t[o + 8 * k + 4:o + 8 * k + 8])[0]) for k in range(cnt)]\n            r = [a / b if b else 0 for a, b in r]\n            return r[0] if cnt == 1 else r\n        return t[o:o + min(cnt, 32)]\n\n    def ifd(o):\n        out = {}\n        for k in range(u16(o)):\n            ent = o + 2 + 12 * k\n            out[u16(ent)] = val(u16(ent + 2), u32(ent + 4), ent + 8)\n        return out\n    main = ifd(u32(4))\n    if 34665 in main:\n        main.update(ifd(main[34665]))\n    gps = ifd(main[34853]) if 34853 in main else {}\n    return (main, gps)\n\ndef gps_coords(g):\n    if 2 not in g or 4 not in g:\n        return None\n    dm = lambda v: v[0] + v[1] / 60 + v[2] / 3600\n    lat = dm(g[2]) * (-1 if g.get(1) == \'S\' else 1)\n    lon = dm(g[4]) * (-1 if g.get(3) == \'W\' else 1)\n    return (lat, lon)\n\ndef run(s):\n    p = os.path.expanduser(s.strip().strip(\'"\'))\n    m, g = read_exif(p)\n    if not m:\n        info(_t(\'No EXIF data (WhatsApp/Telegram/Instagram remove it)\'))\n        return\n    for k, v in m.items():\n        if k in TAGS:\n            kv(TAGS[k], v if not isinstance(v, float) else f\'{v:.4g}\')\n    c = gps_coords(g)\n    if c:\n        kv(\'GPS\', f\'{c[0]:.6f}, {c[1]:.6f}\', R)\n        kv(_t(\'Altitude\'), f\'{g.get(6, 0):.0f} m\' if isinstance(g.get(6), float) else \'-\')\n        print(f\'  {C}https://maps.google.com/?q={c[0]:.6f},{c[1]:.6f}{W}\')\n        err(_t(\'This photo reveals where it was taken – use MetadataRemover before sharing\'))\n    else:\n        ok(_t(\'No GPS location inside\'))\n\ndef main():\n    banner(_t(\'Photo EXIF & GPS location reader\'), \'\')\n    loop(\'Photo path (JPG)\', run, False)\nmain()\n'), ('DocMetadata', 'Hidden info inside documents (PDF, Word, Excel, PowerPoint)', 'def run(s):\n    p = os.path.expanduser(s.strip().strip(\'\\\'"\'))\n    if not os.path.isfile(p):\n        err(_t(\'File not found\'))\n        return\n    kv(_t(\'File\'), os.path.basename(p))\n    kv(_t(\'Size\'), f\'{os.path.getsize(p) / 1024:.0f} KB\')\n    if p.lower().endswith(\'.pdf\'):\n        b = open(p, \'rb\').read()\n        for k in (\'Title\', \'Author\', \'Creator\', \'Producer\', \'Subject\', \'Keywords\', \'CreationDate\', \'ModDate\', \'Company\'):\n            m = re.search(b\'/\' + k.encode() + b\'\\\\s*\\\\((.*?)\\\\)\', b, re.S) or re.search(b\'/\' + k.encode() + b\'\\\\s*<([0-9A-Fa-f]+)>\', b)\n            if m:\n                v = m.group(1)\n                try:\n                    v = bytes.fromhex(v.decode()) if re.fullmatch(b\'[0-9A-Fa-f]+\', v) else v\n                    v = v.decode(\'utf-16\', \'ignore\') if v[:2] in (b\'\\xfe\\xff\', b\'\\xff\\xfe\') else v.decode(\'utf-8\') if not re.search(b\'[\\\\x80-\\\\xff]\', v) else v.decode(\'latin-1\')\n                except Exception:\n                    v = str(v)\n                kv(k, short(v.replace(\'\\x00\', \'\'), 90))\n        for k in (b\'xmp:CreatorTool\', b\'pdf:Producer\', b\'dc:creator\'):\n            m = re.search(k + b\'[^>]*>(?:<[^>]+>)*([^<]{2,120})<\', b)\n            if m:\n                kv(k.decode(), m.group(1).decode(\'utf-8\', \'ignore\'))\n        kv(_t(\'Pages (approx)\'), len(re.findall(b\'/Type\\\\s*/Page[^s]\', b)))\n        return\n    import zipfile\n    try:\n        z = zipfile.ZipFile(p)\n    except Exception:\n        err(_t(\'Not a PDF / Office file\'))\n        return\n    for part in (\'docProps/core.xml\', \'docProps/app.xml\', \'meta.xml\'):\n        if part in z.namelist():\n            x = z.read(part).decode(\'utf-8\', \'ignore\')\n            for tag, val in re.findall(\'<(?:\\\\w+:)?(\\\\w+)[^>]*>([^<]{1,200})</\', x):\n                if tag.lower() not in (\'vt\', \'lpstr\', \'i4\', \'variant\'):\n                    kv(tag, short(val, 90))\n    media_ = [n for n in z.namelist() if \'/media/\' in n or n.startswith(\'Pictures/\')]\n    kv(_t(\'Pictures inside\'), len(media_))\n\ndef main():\n    banner(_t(\'Hidden info inside documents (PDF, Word, Excel, PowerPoint)\'), _t(\'Author names, software, dates and company often stay inside documents\'))\n    loop(\'File path\', run, False)\nmain()\n'), ('MetadataRemover', 'Remove EXIF / GPS from photos (privacy)', 'def strip(d):\n    if d[:2] != b\'\\xff\\xd8\':\n        raise ValueError(\'Not a JPEG (convert first)\')\n    out, i = (bytearray(b\'\\xff\\xd8\'), 2)\n    while i < len(d):\n        if d[i] != 255:\n            out += d[i:]\n            break\n        marker = d[i + 1]\n        if marker == 218:\n            out += d[i:]\n            break\n        ln = int.from_bytes(d[i + 2:i + 4], \'big\')\n        if not (225 <= marker <= 239 or marker == 254):\n            out += d[i:i + 2 + ln]\n        i += 2 + ln\n    return bytes(out)\n\ndef run(s):\n    p = os.path.expanduser(s.strip().strip(\'"\'))\n    d = open(p, \'rb\').read()\n    c = strip(d)\n    q = os.path.join(out_dir(), os.path.splitext(os.path.basename(p))[0] + \'_clean.jpg\')\n    open(q, \'wb\').write(c)\n    ok(f"{_t(\'Clean copy (no EXIF/GPS): \')}{q}  ({len(d) - len(c)}{_t(\' bytes removed)\')}")\n\ndef main():\n    banner(_t(\'Remove EXIF / GPS from photos (privacy)\'), \'\')\n    loop(\'Photo path (JPG)\', run, False)\nmain()\n'), ('ReverseImageLinks', 'Reverse image search links', "def run(s):\n    q = urllib.parse.quote(s, safe='')\n    for n, u in (('Google Lens', f'https://lens.google.com/uploadbyurl?url={q}'), ('Yandex', f'https://yandex.com/images/search?rpt=imageview&url={q}'), ('Bing', f'https://www.bing.com/images/search?view=detailv2&iss=sbi&q=imgurl:{q}'), ('TinEye', f'https://tineye.com/search?url={q}')):\n        print(f'  {Y}{n:<12}{W} {C}{u}{W}')\n\ndef main():\n    banner(_t('Reverse image search links'), '')\n    loop('Image URL (public link)', run, False)\nmain()\n")]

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
