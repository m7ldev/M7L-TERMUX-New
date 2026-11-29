#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - TimeWeather
# m7l-requires: termux-battery-status
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "Age": "العمر", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Bed for 4 cycles (6h)": "النوم لـ 4 دورات (6 ساعات)", "Bed for 5 cycles (7.5h)": "النوم لـ 5 دورات (7.5 ساعة)", "Bed for 6 cycles (9h)": "النوم لـ 6 دورات (9 ساعات)", "Birth date YYYY-MM-DD": "تاريخ الميلاد YYYY-MM-DD", "Born on": "وُلد يوم", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "City (e.g. Muscat)": "المدينة (مثل مسقط)", "Countdown timer / Pomodoro": "مؤقت تنازلي / بومودورو", "Date": "التاريخ", "Date YYYY-MM-DD": "التاريخ YYYY-MM-DD", "Date YYYY-MM-DD (Enter = today)": "التاريخ YYYY-MM-DD (Enter = اليوم)", "Date difference / add days": "فرق التواريخ / إضافة أيام", "Day": "اليوم", "Days": "الأيام", "English": "إنجليزي", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = lap • q + Enter = stop": "Enter = لفة • q + Enter = إيقاف", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Exact age calculator": "حاسبة العمر بالضبط", "Exit": "خروج", "Fetching": "جاري جلب", "Focus": "تركيز", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "Holiday": "العطلة", "Illumination": "الإضاءة", "Instagram:": "انستقرام:", "Lap": "لفة", "Local": "محلي", "Minutes (or 'p' for 25/5 Pomodoro)": "الدقائق (أو 'p' لبومودورو 25/5)", "Months (≈)": "الشهور (تقريباً)", "Moon age": "عمر القمر", "Moon phase": "طور القمر", "Next birthday in": "عيد الميلاد الجاي بعد", "Next full moon": "البدر الجاي", "Next new moon": "المحاق الجاي", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Now": "الحين", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "Phase": "الطور", "Press Enter": "اضغط Enter", "Public holidays": "العطل الرسمية", "Result": "النتيجة", "Results include 15 min to fall asleep (e.g. 22.75 = 22:45)": "النتائج تحسب 15 دقيقة لين تنام (مثل 22.75 = 22:45)", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Second date YYYY-MM-DD (or +N / -N days)": "التاريخ الثاني YYYY-MM-DD (أو +N / -N يوم)", "Sleep cycle calculator": "حاسبة دورات النوم", "Stopwatch": "ساعة الإيقاف", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram:": "تيليجرام:", "Time": "الوقت", "Time in any city": "الوقت في أي مدينة", "Time zone (e.g. Asia/Muscat, Europe/London)": "المنطقة الزمنية (مثل Asia/Muscat، Europe/London)", "Timestamp or date YYYY-MM-DD HH:MM": "طابع زمني أو تاريخ YYYY-MM-DD HH:MM", "Total days": "مجموع الأيام", "Total hours": "مجموع الساعات", "Type": "النوع", "Units:": "الوحدات:", "Unix timestamp converter": "محوّل الطابع الزمني Unix", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "Wake-up hour (0-23)": "ساعة الصحيان (0-23)", "Wake-up minute": "دقيقة الصحيان", "Weather forecast (wttr.in)": "توقعات الطقس (wttr.in)", "Weeks": "الأسابيع", "Working days": "أيام العمل", "YEAR/COUNTRY (e.g. 2026/US)": "السنة/الدولة (مثل 2026/OM)", "Years (≈)": "السنوات (تقريباً)", "Zone": "المنطقة", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "days": "يوم", "done": "تم", "file": "الملف", "folder": "المجلد", "logo image (PNG)": "صورة الشعار (PNG)", "max": "أعلى", "min": "دقيقة", "months,": "شهر،", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "music (optional)": "الموسيقى (اختياري)", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "result(s)": "نتيجة", "subtitle": "ترجمة", "sum": "مجموع", "tools  •  type a number": "أداة  •  اكتب رقم", "total": "المجموع", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "years,": "سنة،", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'Time, dates & weather  |  الوقت والتاريخ والطقس'
SUBS = [('WeatherASCII', 'Weather forecast (wttr.in)', 'URL = \'https://wttr.in/{q}?m&lang=en&F\'\nFIELDS = []\nITEMS = None\nITEM_FIELDS = []\nTEXT = True\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Weather forecast (wttr.in)\'), \'\')\n    while True:\n        q = ask(_t(\'City (e.g. Muscat)\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'WeatherASCII\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('WorldClock', 'Time in any city', 'URL = \'https://timeapi.io/api/time/current/zone?timeZone={q}\'\nFIELDS = [(_t(\'Time\'), \'dateTime\'), (_t(\'Day\'), \'dayOfWeek\'), (_t(\'Zone\'), \'timeZone\'), (\'DST\', \'dstActive\')]\nITEMS = None\nITEM_FIELDS = []\nTEXT = False\nHEADERS = {}\nQUOTE = False\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Time in any city\'), \'\')\n    while True:\n        q = ask(_t(\'Time zone (e.g. Asia/Muscat, Europe/London)\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'WorldClock\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('UnixTimeConverter', 'Unix timestamp converter', "def run(s):\n    if re.fullmatch('\\\\d{9,13}', s):\n        t = int(s) / (1000 if len(s) == 13 else 1)\n        kv(_t('Local'), time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(t)))\n        kv('UTC', time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime(t)))\n    else:\n        fmt_ = '%Y-%m-%d %H:%M' if ':' in s else '%Y-%m-%d'\n        t = time.mktime(time.strptime(s, fmt_))\n        kv('Unix', int(t))\n        kv('Unix ms', int(t * 1000))\n    kv(_t('Now'), int(time.time()))\n\ndef main():\n    banner(_t('Unix timestamp converter'), '')\n    loop('Timestamp or date YYYY-MM-DD HH:MM', run, False)\nmain()\n"), ('DateCalculator', 'Date difference / add days', 'import datetime as dt\n\ndef run(s):\n    a = dt.date.fromisoformat(s)\n    b = ask(_t(\'Second date YYYY-MM-DD (or +N / -N days)\'))\n    if b[:1] in \'+-\':\n        r = a + dt.timedelta(days=int(b))\n        kv(_t(\'Result\'), f"{r}  ({r.strftime(\'%A\')})")\n    else:\n        b = dt.date.fromisoformat(b)\n        d = (b - a).days\n        kv(_t(\'Days\'), d)\n        kv(_t(\'Weeks\'), f\'{d / 7:.2f}\')\n        kv(_t(\'Months (≈)\'), f\'{d / 30.4375:.2f}\')\n        kv(_t(\'Years (≈)\'), f\'{d / 365.25:.2f}\')\n        kv(_t(\'Working days\'), sum((1 for i in range(abs(d)) if (min(a, b) + dt.timedelta(i)).weekday() < 5)))\n\ndef main():\n    banner(_t(\'Date difference / add days\'), \'\')\n    loop(\'Date YYYY-MM-DD\', run, False)\nmain()\n'), ('AgeCalculator', 'Exact age calculator', 'import datetime as dt\n\ndef run(s):\n    b = dt.date.fromisoformat(s)\n    t = dt.date.today()\n    y = t.year - b.year - ((t.month, t.day) < (b.month, b.day))\n    m = (t.month - b.month - (t.day < b.day)) % 12\n    last = b.replace(year=b.year + y)\n    try:\n        nm = dt.date(last.year + (last.month + m - 1) // 12, (last.month + m - 1) % 12 + 1, b.day)\n    except ValueError:\n        nm = last\n    kv(_t(\'Age\'), f"{y}{_t(\' years, \')}{m}{_t(\' months, \')}{((t - nm).days if t >= nm else 0)}{_t(\' days\')}")\n    kv(_t(\'Total days\'), (t - b).days)\n    kv(_t(\'Total hours\'), f\'{(t - b).days * 24:,}\')\n    kv(_t(\'Born on\'), b.strftime(\'%A\'))\n    nb = b.replace(year=t.year) if b.replace(year=t.year) >= t else b.replace(year=t.year + 1)\n    kv(_t(\'Next birthday in\'), f"{(nb - t).days}{_t(\' days\')}")\n\ndef main():\n    banner(_t(\'Exact age calculator\'), \'\')\n    loop(\'Birth date YYYY-MM-DD\', run, False)\nmain()\n'), ('MoonPhase', 'Moon phase', 'import datetime as dt\n\ndef run(s):\n    d = dt.date.fromisoformat(s) if s else dt.date.today()\n    days = (dt.datetime(d.year, d.month, d.day) - dt.datetime(2000, 1, 6, 18, 14)).total_seconds() / 86400\n    age = days % 29.530588853\n    frac = age / 29.530588853\n    names = [\'🌑 New moon\', \'🌒 Waxing crescent\', \'🌓 First quarter\', \'🌔 Waxing gibbous\', \'🌕 Full moon\', \'🌖 Waning gibbous\', \'🌗 Last quarter\', \'🌘 Waning crescent\']\n    kv(_t(\'Phase\'), names[int(frac * 8 + 0.5) % 8])\n    kv(_t(\'Moon age\'), f"{age:.1f}{_t(\' days\')}")\n    kv(_t(\'Illumination\'), f\'{(1 - math.cos(2 * math.pi * frac)) / 2 * 100:.0f}%\')\n    kv(_t(\'Next full moon\'), str(d + dt.timedelta(days=round((0.5 - frac) % 1 * 29.53))))\n    kv(_t(\'Next new moon\'), str(d + dt.timedelta(days=round((1 - frac) % 1 * 29.53))))\n\ndef main():\n    banner(_t(\'Moon phase\'), \'\')\n    loop(\'Date YYYY-MM-DD (Enter = today)\', run, True)\nmain()\n'), ('PublicHolidays', 'Public holidays', 'URL = \'https://date.nager.at/api/v3/PublicHolidays/{q}\'\nFIELDS = []\nITEMS = \'\'\nITEM_FIELDS = [(_t(\'Holiday\'), \'localName\'), (_t(\'Date\'), \'date\'), (_t(\'English\'), \'name\'), (_t(\'Type\'), \'types.0\')]\nTEXT = False\nHEADERS = {}\nQUOTE = False\nLIMIT = 40\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Public holidays\'), \'\')\n    while True:\n        q = ask(_t(\'YEAR/COUNTRY (e.g. 2026/US)\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'PublicHolidays\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('Stopwatch', 'Stopwatch', 'def main():\n    banner(_t(\'Stopwatch\'), _t(\'Enter = lap • q + Enter = stop\'))\n    t0 = time.time()\n    last = t0\n    n = 0\n    while True:\n        s = input()\n        now = time.time()\n        n += 1\n        print(f"\\x1b[A  {Y}{_t(\'Lap \')}{n:>2}{W}  {G}{now - last:8.2f}s{W}{_t(\'   total \')}{now - t0:8.2f}s")\n        last = now\n        if s.strip().lower() == \'q\':\n            break\nmain()\n'), ('CountdownTimer', 'Countdown timer / Pomodoro', 'def main():\n    banner(_t(\'Countdown timer / Pomodoro\'))\n    s = ask(_t("Minutes (or \'p\' for 25/5 Pomodoro)"))\n    plan = [(25, \'Focus\'), (5, \'Break\')] * 4 if s.lower() == \'p\' else [(float(s), \'Timer\')]\n    try:\n        for mins, lab in plan:\n            end = time.time() + mins * 60\n            while time.time() < end:\n                left = int(end - time.time())\n                print(f"\\r  {(R if lab == \'Focus\' else G)}{BOLD}{lab}{W}  {left // 60:02d}:{left % 60:02d}  ", end=\'\', flush=True)\n                time.sleep(0.5)\n            print(f"\\n  {G}✔ {lab}{_t(\' done\')}{W}\\x07")\n            subprocess.run([\'termux-notification\', \'--title\', \'M7L Timer\', \'--content\', f\'{lab} finished\'], capture_output=True)\n            subprocess.run([\'termux-vibrate\', \'-d\', \'800\'], capture_output=True)\n    except KeyboardInterrupt:\n        print()\nmain()\n'), ('SleepCalculator', 'Sleep cycle calculator', "INPUTS = [('h', _t('Wake-up hour (0-23)'), 6), ('m', _t('Wake-up minute'), 30)]\nOUTPUTS = [(_t('Bed for 6 cycles (9h)'), '((h*60 + m - 9*60 - 15) % 1440)/60', 'h (decimal)'), (_t('Bed for 5 cycles (7.5h)'), '((h*60 + m - 450 - 15) % 1440)/60', 'h (decimal)'), (_t('Bed for 4 cycles (6h)'), '((h*60 + m - 360 - 15) % 1440)/60', 'h (decimal)')]\n\ndef main():\n    banner(_t('Sleep cycle calculator'), _t('Results include 15 min to fall asleep (e.g. 22.75 = 22:45)'))\n    while True:\n        v = {}\n        for it in INPUTS:\n            v[it[0]] = num(it[1], it[2] if len(it) > 2 else None)\n        print()\n        env = dict(vars(math))\n        env.update(v)\n        for label, expr, unit in OUTPUTS:\n            try:\n                r = eval(expr, dict(env, __builtins__={'abs': abs, 'min': min, 'max': max, 'round': round, 'sum': sum, 'int': int, 'float': float, 'range': range}))\n                print(f'  {Y}{label}{W} = {G}{BOLD}{fmt(r)}{W} {unit}')\n            except Exception as e:\n                err(f'{label}: {e}')\n        print()\n        if not again():\n            break\nmain()\n")]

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
