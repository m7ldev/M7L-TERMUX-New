#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - PlacesCompanies
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "17-character VIN": "VIN من 17 حرف", "Address": "العنوان", "Address / place": "عنوان / مكان", "Address → coordinates (OpenStreetMap)": "عنوان ← إحداثيات (OpenStreetMap)", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Body": "المحتوى", "Book by ISBN": "كتاب بالـ ISBN", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "City": "المدينة", "City info (population, timezone, coordinates)": "معلومات المدينة (السكان، المنطقة الزمنية، الإحداثيات)", "City name": "اسم المدينة", "Company name": "اسم الشركة", "Company registry (GLEIF LEI)": "سجل الشركات (GLEIF LEI)", "Coordinates → address": "إحداثيات ← عنوان", "Country": "الدولة", "Cylinders": "الأسطوانات", "Date": "التاريخ", "Description": "الوصف", "Drive": "الدفع", "Elevation": "الارتفاع", "Engine": "المحرك", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Errors": "الأخطاء", "Exit": "خروج", "Fetching": "جاري جلب", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "Fuel": "الوقود", "Global news search (GDELT)": "بحث أخبار عالمي (GDELT)", "ID": "المعرّف", "Instagram:": "انستقرام:", "Label": "التسمية", "Language": "اللغة", "Languages": "اللغات", "Lat": "خط العرض", "Legal form": "الشكل القانوني", "Lon": "خط الطول", "Make": "الشركة المصنعة", "Manufacturer": "المصنّع", "Model": "الموديل", "Name": "الاسم", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "Pages": "الصفحات", "Person / org / thing": "شخص / منظمة / شيء", "Place": "المكان", "Plant country": "بلد المصنع", "Population": "السكان", "Postcode": "الرمز البريدي", "Press Enter": "اضغط Enter", "Publish date": "تاريخ النشر", "Publishers": "الناشرين", "Region": "المنطقة", "Registered": "تاريخ التسجيل", "Road": "الشارع", "Save links? (y/N)": "تحفظ الروابط؟ (y/N)", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Search everywhere links": "روابط البحث في كل مكان", "Search query": "كلمات البحث", "Source": "المصدر", "State": "الولاية", "Status": "الحالة", "Subtitle": "الترجمة", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram:": "تيليجرام:", "Timezone": "المنطقة الزمنية", "Title": "العنوان", "Topic / name": "موضوع / اسم", "Type": "النوع", "URL": "الرابط", "Units:": "الوحدات:", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "Vehicle VIN decoder": "فك رقم هيكل السيارة VIN", "Wikidata entity search": "بحث كيانات Wikidata", "Year": "السنة", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "file": "الملف", "folder": "المجلد", "logo image (PNG)": "صورة الشعار (PNG)", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "music (optional)": "الموسيقى (اختياري)", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "result(s)": "نتيجة", "subtitle": "ترجمة", "tools  •  type a number": "أداة  •  اكتب رقم", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'Places, companies & news  |  أماكن وشركات وأخبار'
SUBS = [('GeocodeAddress', 'Address → coordinates (OpenStreetMap)', 'URL = \'https://nominatim.openstreetmap.org/search?format=json&limit=8&addressdetails=1&q={q}\'\nFIELDS = []\nITEMS = \'\'\nITEM_FIELDS = [(_t(\'Place\'), \'display_name\'), (_t(\'Lat\'), \'lat\'), (_t(\'Lon\'), \'lon\'), (_t(\'Type\'), \'type\'), (_t(\'Country\'), \'address.country\')]\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Address → coordinates (OpenStreetMap)\'), \'\')\n    while True:\n        q = ask(_t(\'Address / place\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'GeocodeAddress\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('ReverseGeocode', 'Coordinates → address', 'URL = \'https://nominatim.openstreetmap.org/reverse?format=json&{q}\'\nFIELDS = [(_t(\'Address\'), \'display_name\'), (_t(\'Road\'), \'address.road\'), (_t(\'City\'), \'address.city\'), (_t(\'State\'), \'address.state\'), (_t(\'Country\'), \'address.country\'), (_t(\'Postcode\'), \'address.postcode\')]\nITEMS = None\nITEM_FIELDS = []\nTEXT = False\nHEADERS = {}\nQUOTE = False\nLIMIT = 15\nTRANSFORM = "\'lat=%s&lon=%s\' % tuple(x.strip() for x in q.split(\',\'))"\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Coordinates → address\'), \'\')\n    while True:\n        q = ask(\'lat,lon\' + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'ReverseGeocode\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('CityInfo', 'City info (population, timezone, coordinates)', 'URL = \'https://geocoding-api.open-meteo.com/v1/search?count=8&name={q}\'\nFIELDS = []\nITEMS = \'results\'\nITEM_FIELDS = [(_t(\'Name\'), \'name\'), (_t(\'Country\'), \'country\'), (_t(\'Region\'), \'admin1\'), (_t(\'Population\'), \'population\'), (_t(\'Timezone\'), \'timezone\'), (_t(\'Lat\'), \'latitude\'), (_t(\'Lon\'), \'longitude\'), (_t(\'Elevation\'), \'elevation\')]\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'City info (population, timezone, coordinates)\'), \'\')\n    while True:\n        q = ask(_t(\'City name\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'CityInfo\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('CompanyLEI', 'Company registry (GLEIF LEI)', 'URL = \'https://api.gleif.org/api/v1/lei-records?page[size]=10&filter[fulltext]={q}\'\nFIELDS = []\nITEMS = \'data\'\nITEM_FIELDS = [(_t(\'Name\'), \'attributes.entity.legalName.name\'), (\'LEI\', \'attributes.lei\'), (_t(\'Country\'), \'attributes.entity.legalAddress.country\'), (_t(\'City\'), \'attributes.entity.legalAddress.city\'), (_t(\'Status\'), \'attributes.entity.status\'), (_t(\'Legal form\'), \'attributes.entity.legalForm.id\'), (_t(\'Registered\'), \'attributes.registration.initialRegistrationDate\')]\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Company registry (GLEIF LEI)\'), \'\')\n    while True:\n        q = ask(_t(\'Company name\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'CompanyLEI\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('WikidataSearch', 'Wikidata entity search', 'URL = \'https://www.wikidata.org/w/api.php?action=wbsearchentities&format=json&language=en&limit=15&search={q}\'\nFIELDS = []\nITEMS = \'search\'\nITEM_FIELDS = [(_t(\'Label\'), \'label\'), (_t(\'ID\'), \'id\'), (_t(\'Description\'), \'description\'), (_t(\'URL\'), \'concepturi\')]\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Wikidata entity search\'), \'\')\n    while True:\n        q = ask(_t(\'Person / org / thing\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'WikidataSearch\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('NewsSearch', 'Global news search (GDELT)', 'URL = \'https://api.gdeltproject.org/api/v2/doc/doc?mode=artlist&format=json&maxrecords=25&sort=datedesc&query={q}\'\nFIELDS = []\nITEMS = \'articles\'\nITEM_FIELDS = [(_t(\'Title\'), \'title\'), (_t(\'Source\'), \'domain\'), (_t(\'Date\'), \'seendate\'), (_t(\'Language\'), \'language\'), (_t(\'URL\'), \'url\')]\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Global news search (GDELT)\'), \'\')\n    while True:\n        q = ask(_t(\'Topic / name\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'NewsSearch\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('VINDecoder', 'Vehicle VIN decoder', 'URL = \'https://vpic.nhtsa.dot.gov/api/vehicles/decodevinvalues/{q}?format=json\'\nFIELDS = [(_t(\'Make\'), \'Results.0.Make\'), (_t(\'Model\'), \'Results.0.Model\'), (_t(\'Year\'), \'Results.0.ModelYear\'), (_t(\'Body\'), \'Results.0.BodyClass\'), (_t(\'Engine\'), \'Results.0.DisplacementL\'), (_t(\'Cylinders\'), \'Results.0.EngineCylinders\'), (_t(\'Fuel\'), \'Results.0.FuelTypePrimary\'), (_t(\'Plant country\'), \'Results.0.PlantCountry\'), (_t(\'Manufacturer\'), \'Results.0.Manufacturer\'), (_t(\'Drive\'), \'Results.0.DriveType\'), (_t(\'Errors\'), \'Results.0.ErrorText\')]\nITEMS = None\nITEM_FIELDS = []\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Vehicle VIN decoder\'), \'\')\n    while True:\n        q = ask(_t(\'17-character VIN\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'VINDecoder\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('ISBNLookup', 'Book by ISBN', 'URL = \'https://openlibrary.org/isbn/{q}.json\'\nFIELDS = [(_t(\'Title\'), \'title\'), (_t(\'Subtitle\'), \'subtitle\'), (_t(\'Publishers\'), \'publishers\'), (_t(\'Publish date\'), \'publish_date\'), (_t(\'Pages\'), \'number_of_pages\'), (_t(\'Languages\'), \'languages.0.key\')]\nITEMS = None\nITEM_FIELDS = []\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Book by ISBN\'), \'\')\n    while True:\n        q = ask(\'ISBN\' + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'ISBNLookup\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('SearchEngineLinks', 'Search everywhere links', "E = {'Google': 'https://www.google.com/search?q=', 'Bing': 'https://www.bing.com/search?q=', 'DuckDuckGo': 'https://duckduckgo.com/?q=', 'Yandex': 'https://yandex.com/search/?text=', 'Brave': 'https://search.brave.com/search?q=', 'Startpage': 'https://www.startpage.com/do/search?q=', 'Baidu': 'https://www.baidu.com/s?wd=', 'Google Scholar': 'https://scholar.google.com/scholar?q=', 'GitHub': 'https://github.com/search?q=', 'Reddit': 'https://www.reddit.com/search/?q=', 'YouTube': 'https://www.youtube.com/results?search_query=', 'X': 'https://x.com/search?q=', 'Wayback': 'https://web.archive.org/web/*/', 'Google Images': 'https://www.google.com/search?tbm=isch&q=', 'Google News': 'https://news.google.com/search?q='}\n\ndef run(s):\n    q = urllib.parse.quote(s)\n    lines = []\n    for n, u in E.items():\n        print(f'  {Y}{n:<15}{W} {u}{q}')\n        lines.append(f'{n}: {u}{q}')\n    if ask(_t('Save links? (y/N)')).lower() == 'y':\n        save('search_links.txt', '\\n'.join(lines))\n\ndef main():\n    banner(_t('Search everywhere links'), '')\n    loop('Search query', run, False)\nmain()\n")]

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
