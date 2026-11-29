#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - WiFiRadio
# m7l-requires: termux-battery-status
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(hidden)": "(مخفي)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "1, 6, 11 – pick one of these": "1، 6، 11 – اختر واحد منها", "1st Fresnel radius (mid)": "نصف قطر فرينل الأول (بالنص)", "60% clearance": "خلوص 60%", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Antenna length": "طول الهوائي", "Band": "النطاق", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Center frequency": "التردد المركزي", "Channel": "القناة", "Channel number or frequency MHz": "رقم القناة أو التردد MHz", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "DFS (radar) channel": "قناة DFS (رادار)", "Data per hour at this speed": "البيانات بالساعة بهذي السرعة", "Distance (km)": "المسافة (km)", "Download / transfer time": "وقت التحميل / النقل", "Earth bulge": "انحناء الأرض", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Enter to exit": "Enter للخروج", "Exit": "خروج", "FSPL": "FSPL", "Fetching": "جاري جلب", "File size (MB)": "حجم الملف (MB)", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "Free-space path loss": "فقد المسار في الفضاء", "Frequency (GHz)": "التردد (GHz)", "Frequency (MHz)": "التردد (MHz)", "Fresnel zone clearance": "خلوص منطقة فرينل", "Half-wave dipole": "ثنائي القطب نصف موجة", "Hours browsing/social per day": "ساعات التصفح/التواصل باليوم", "Hours of music per day": "ساعات الموسيقى باليوم", "Hours of video per day": "ساعات الفيديو باليوم", "Instagram:": "انستقرام:", "Link distance (km)": "مسافة الرابط (km)", "Mobile data usage estimate": "تقدير استهلاك بيانات الجوال", "Nearby Wi-Fi networks": "شبكات الواي فاي القريبة", "Needs Termux:API app + location permission. Shows channels to pick the least crowded one": "يحتاج تطبيق Termux:API + صلاحية الموقع. يعرض القنوات عشان تختار الأقل زحمة", "Needs the Termux:API app + 'pkg install termux-api'": "يحتاج تطبيق Termux:API + 'pkg install termux-api'", "Non-overlapping": "غير متداخلة", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "Other losses (dB, walls…)": "فقد ثاني (dB، جدران…)", "Overlaps with": "يتداخل مع", "Per day": "باليوم", "Per month": "بالشهر", "Power": "القدرة", "Power (dBm)": "القدرة (dBm)", "Press Enter": "اضغط Enter", "Quarter-wave": "ربع موجة", "RX antenna gain (dBi)": "كسب هوائي الاستقبال (dBi)", "Received signal": "الإشارة المستلمة", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Signal quality": "جودة الإشارة", "Speed (Mbit/s)": "السرعة (Mbit/s)", "TX antenna gain (dBi)": "كسب هوائي الإرسال (dBi)", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram:": "تيليجرام:", "Time": "الوقت", "Transmit power (dBm)": "قدرة الإرسال (dBm)", "Units:": "الوحدات:", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "Video quality MB/hour (SD 700, HD 2500, 4K 7000)": "جودة الفيديو MB/ساعة (SD 700، HD 2500، 4K 7000)", "Wavelength": "الطول الموجي", "Wi-Fi channel / frequency reference": "مرجع قنوات / ترددات الواي فاي", "Wi-Fi connection info": "معلومات اتصال الواي فاي", "Wi-Fi signal: -30 excellent • -67 good • -70 fair • -80 weak • -90 unusable": "إشارة الواي فاي: -30 ممتازة • -67 جيدة • -70 متوسطة • -80 ضعيفة • -90 ما تنفع", "Wireless link budget": "ميزانية الرابط اللاسلكي", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "dBm ↔ milliwatts": "dBm ↔ ملي واط", "excellent": "ممتازة", "fair": "متوسطة", "file": "الملف", "folder": "المجلد", "good": "جيدة", "logo image (PNG)": "صورة الشعار (PNG)", "max": "أعلى", "min": "دقيقة", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "music (optional)": "الموسيقى (اختياري)", "no": "لا", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "result(s)": "نتيجة", "subtitle": "ترجمة", "sum": "مجموع", "tools  •  type a number": "أداة  •  اكتب رقم", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "weak": "ضعيفة", "yes": "نعم", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'Wi-Fi & radio  |  الواي فاي'
SUBS = [('WifiInfo', 'Wi-Fi connection info', 'def main():\n    banner(_t(\'Wi-Fi connection info\'), _t("Needs the Termux:API app + \'pkg install termux-api\'"))\n    out = subprocess.run([\'termux-wifi-connectioninfo\'], capture_output=True, text=True, timeout=20).stdout\n    d = json.loads(out or \'{}\')\n    for k, v in d.items():\n        kv(k, v)\n    rssi = d.get(\'rssi\')\n    if isinstance(rssi, int):\n        kv(_t(\'Signal quality\'), _t(\'excellent\') if rssi > -55 else _t(\'good\') if rssi > -67 else _t(\'fair\') if rssi > -75 else _t(\'weak\'), G if rssi > -67 else Y)\n    ask(_t(\'Enter to exit\'))\nmain()\n'), ('WifiScan', 'Nearby Wi-Fi networks', 'def main():\n    banner(_t(\'Nearby Wi-Fi networks\'), _t(\'Needs Termux:API app + location permission. Shows channels to pick the least crowded one\'))\n    out = subprocess.run([\'termux-wifi-scaninfo\'], capture_output=True, text=True, timeout=30).stdout\n    nets = json.loads(out or \'[]\')\n    if isinstance(nets, dict):\n        err(str(nets))\n        return\n    chans = {}\n    for n in sorted(nets, key=lambda x: -x.get(\'rssi\', -100)):\n        f = n.get(\'frequency_mhz\', 0)\n        ch = (f - 2407) // 5 if f < 2500 else (f - 5000) // 5\n        chans[ch] = chans.get(ch, 0) + 1\n        rssi = n.get(\'rssi\', -100)\n        print(f"  {(G if rssi > -67 else Y if rssi > -80 else R)}{rssi:>4} dBm{W}  ch {ch:<4} {short(n.get(\'ssid\') or \'(hidden)\', 28):<28} {n.get(\'bssid\', \'\')}")\n    print()\n    for ch in sorted(chans):\n        print(f"  {Y}ch {ch:<4}{W} {\'█\' * chans[ch]} {chans[ch]}")\n    ask(_t(\'Enter to exit\'))\nmain()\n'), ('WifiChannelInfo', 'Wi-Fi channel / frequency reference', "def run(s):\n    v = int(s)\n    if v > 1000:\n        f = v\n        ch = (f - 2407) // 5 if f < 2500 else (f - 5000) // 5 if f < 5900 else (f - 5950) // 5\n    else:\n        ch = v\n        f = 2484 if ch == 14 else 2407 + 5 * ch if ch <= 13 else 5000 + 5 * ch\n    band = '2.4 GHz' if f < 2500 else '5 GHz' if f < 5900 else '6 GHz'\n    kv(_t('Channel'), ch)\n    kv(_t('Center frequency'), f'{f} MHz')\n    kv(_t('Band'), band)\n    if band == '2.4 GHz':\n        kv(_t('Non-overlapping'), _t('1, 6, 11 – pick one of these'))\n        kv(_t('Overlaps with'), ', '.join((str(c) for c in range(max(1, ch - 4), min(13, ch + 4) + 1) if c != ch)))\n    else:\n        kv(_t('DFS (radar) channel'), _t('yes') if 52 <= ch <= 144 else _t('no'))\n\ndef main():\n    banner(_t('Wi-Fi channel / frequency reference'), '')\n    loop('Channel number or frequency MHz', run, False)\nmain()\n"), ('dBmConverter', 'dBm ↔ milliwatts', "INPUTS = [('dbm', _t('Power (dBm)'), 20)]\nOUTPUTS = [(_t('Power'), '10**(dbm/10)', 'mW'), (_t('Power'), '10**(dbm/10)/1000', 'W'), ('dBW', 'dbm - 30', 'dBW')]\n\ndef main():\n    banner(_t('dBm ↔ milliwatts'), _t('Wi-Fi signal: -30 excellent • -67 good • -70 fair • -80 weak • -90 unusable'))\n    while True:\n        v = {}\n        for it in INPUTS:\n            v[it[0]] = num(it[1], it[2] if len(it) > 2 else None)\n        print()\n        env = dict(vars(math))\n        env.update(v)\n        for label, expr, unit in OUTPUTS:\n            try:\n                r = eval(expr, dict(env, __builtins__={'abs': abs, 'min': min, 'max': max, 'round': round, 'sum': sum, 'int': int, 'float': float, 'range': range}))\n                print(f'  {Y}{label}{W} = {G}{BOLD}{fmt(r)}{W} {unit}')\n            except Exception as e:\n                err(f'{label}: {e}')\n        print()\n        if not again():\n            break\nmain()\n"), ('FreeSpacePathLoss', 'Free-space path loss', "INPUTS = [('d', _t('Distance (km)')), ('f', _t('Frequency (MHz)'), 2437)]\nOUTPUTS = [(_t('FSPL'), '20*log10(d) + 20*log10(f) + 32.44', 'dB')]\n\ndef main():\n    banner(_t('Free-space path loss'), '')\n    while True:\n        v = {}\n        for it in INPUTS:\n            v[it[0]] = num(it[1], it[2] if len(it) > 2 else None)\n        print()\n        env = dict(vars(math))\n        env.update(v)\n        for label, expr, unit in OUTPUTS:\n            try:\n                r = eval(expr, dict(env, __builtins__={'abs': abs, 'min': min, 'max': max, 'round': round, 'sum': sum, 'int': int, 'float': float, 'range': range}))\n                print(f'  {Y}{label}{W} = {G}{BOLD}{fmt(r)}{W} {unit}')\n            except Exception as e:\n                err(f'{label}: {e}')\n        print()\n        if not again():\n            break\nmain()\n"), ('LinkBudget', 'Wireless link budget', "INPUTS = [('tx', _t('Transmit power (dBm)'), 20), ('gt', _t('TX antenna gain (dBi)'), 2), ('gr', _t('RX antenna gain (dBi)'), 2), ('d', _t('Distance (km)'), 0.1), ('f', _t('Frequency (MHz)'), 2437), ('loss', _t('Other losses (dB, walls…)'), 10)]\nOUTPUTS = [(_t('Received signal'), 'tx + gt + gr - (20*log10(d) + 20*log10(f) + 32.44) - loss', 'dBm')]\n\ndef main():\n    banner(_t('Wireless link budget'), '')\n    while True:\n        v = {}\n        for it in INPUTS:\n            v[it[0]] = num(it[1], it[2] if len(it) > 2 else None)\n        print()\n        env = dict(vars(math))\n        env.update(v)\n        for label, expr, unit in OUTPUTS:\n            try:\n                r = eval(expr, dict(env, __builtins__={'abs': abs, 'min': min, 'max': max, 'round': round, 'sum': sum, 'int': int, 'float': float, 'range': range}))\n                print(f'  {Y}{label}{W} = {G}{BOLD}{fmt(r)}{W} {unit}')\n            except Exception as e:\n                err(f'{label}: {e}')\n        print()\n        if not again():\n            break\nmain()\n"), ('FresnelZone', 'Fresnel zone clearance', "INPUTS = [('d', _t('Link distance (km)')), ('f', _t('Frequency (GHz)'), 5.8)]\nOUTPUTS = [(_t('1st Fresnel radius (mid)'), '8.657*sqrt(d/f)', 'm'), (_t('60% clearance'), '0.6*8.657*sqrt(d/f)', 'm'), (_t('Earth bulge'), 'd**2/(8*8.5)*1000/1000', 'm')]\n\ndef main():\n    banner(_t('Fresnel zone clearance'), '')\n    while True:\n        v = {}\n        for it in INPUTS:\n            v[it[0]] = num(it[1], it[2] if len(it) > 2 else None)\n        print()\n        env = dict(vars(math))\n        env.update(v)\n        for label, expr, unit in OUTPUTS:\n            try:\n                r = eval(expr, dict(env, __builtins__={'abs': abs, 'min': min, 'max': max, 'round': round, 'sum': sum, 'int': int, 'float': float, 'range': range}))\n                print(f'  {Y}{label}{W} = {G}{BOLD}{fmt(r)}{W} {unit}')\n            except Exception as e:\n                err(f'{label}: {e}')\n        print()\n        if not again():\n            break\nmain()\n"), ('AntennaLength', 'Antenna length', "INPUTS = [('f', _t('Frequency (MHz)'))]\nOUTPUTS = [(_t('Wavelength'), '299.792458/f', 'm'), (_t('Half-wave dipole'), '142.65/f', 'm'), (_t('Quarter-wave'), '71.3/f', 'm')]\n\ndef main():\n    banner(_t('Antenna length'), '')\n    while True:\n        v = {}\n        for it in INPUTS:\n            v[it[0]] = num(it[1], it[2] if len(it) > 2 else None)\n        print()\n        env = dict(vars(math))\n        env.update(v)\n        for label, expr, unit in OUTPUTS:\n            try:\n                r = eval(expr, dict(env, __builtins__={'abs': abs, 'min': min, 'max': max, 'round': round, 'sum': sum, 'int': int, 'float': float, 'range': range}))\n                print(f'  {Y}{label}{W} = {G}{BOLD}{fmt(r)}{W} {unit}')\n            except Exception as e:\n                err(f'{label}: {e}')\n        print()\n        if not again():\n            break\nmain()\n"), ('BandwidthCalc', 'Download / transfer time', "INPUTS = [('size', _t('File size (MB)')), ('speed', _t('Speed (Mbit/s)'))]\nOUTPUTS = [(_t('Time'), 'size*8/speed', 's'), (_t('Time'), 'size*8/speed/60', 'min'), (_t('Data per hour at this speed'), 'speed/8*3600/1000', 'GB')]\n\ndef main():\n    banner(_t('Download / transfer time'), '')\n    while True:\n        v = {}\n        for it in INPUTS:\n            v[it[0]] = num(it[1], it[2] if len(it) > 2 else None)\n        print()\n        env = dict(vars(math))\n        env.update(v)\n        for label, expr, unit in OUTPUTS:\n            try:\n                r = eval(expr, dict(env, __builtins__={'abs': abs, 'min': min, 'max': max, 'round': round, 'sum': sum, 'int': int, 'float': float, 'range': range}))\n                print(f'  {Y}{label}{W} = {G}{BOLD}{fmt(r)}{W} {unit}')\n            except Exception as e:\n                err(f'{label}: {e}')\n        print()\n        if not again():\n            break\nmain()\n"), ('DataUsage', 'Mobile data usage estimate', "INPUTS = [('h', _t('Hours of video per day'), 1), ('q', _t('Video quality MB/hour (SD 700, HD 2500, 4K 7000)'), 2500), ('m', _t('Hours of music per day'), 1), ('web', _t('Hours browsing/social per day'), 2)]\nOUTPUTS = [(_t('Per day'), '(h*q + m*150 + web*300)/1000', 'GB'), (_t('Per month'), '(h*q + m*150 + web*300)*30/1000', 'GB')]\n\ndef main():\n    banner(_t('Mobile data usage estimate'), '')\n    while True:\n        v = {}\n        for it in INPUTS:\n            v[it[0]] = num(it[1], it[2] if len(it) > 2 else None)\n        print()\n        env = dict(vars(math))\n        env.update(v)\n        for label, expr, unit in OUTPUTS:\n            try:\n                r = eval(expr, dict(env, __builtins__={'abs': abs, 'min': min, 'max': max, 'round': round, 'sum': sum, 'int': int, 'float': float, 'range': range}))\n                print(f'  {Y}{label}{W} = {G}{BOLD}{fmt(r)}{W} {unit}')\n            except Exception as e:\n                err(f'{label}: {e}')\n        print()\n        if not again():\n            break\nmain()\n")]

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
