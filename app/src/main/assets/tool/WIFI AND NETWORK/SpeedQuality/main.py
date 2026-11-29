#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - SpeedQuality
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "Android blocks this counter on your phone (": "أندرويد يمنع هذا العداد في جوالك (", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "DNS leak test (are your DNS requests private?)": "فحص تسريب DNS (هل طلبات DNS خاصة؟)", "DNS server": "سيرفر DNS", "Download (": "التحميل (", "Download speed test (Cloudflare)": "اختبار سرعة التحميل (Cloudflare)", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Exit": "خروج", "Fetching": "جاري جلب", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "Host [1.1.1.1]": "المضيف [1.1.1.1]", "Instagram:": "انستقرام:", "Internet speed test (Cloudflare)": "اختبار سرعة الإنترنت (Cloudflare)", "Jitter": "التقطّع", "Latency min/avg/max": "التأخير أقل/متوسط/أعلى", "Latency, jitter & packet loss": "التأخير والتقطع وفقد الحزم", "Live data usage monitor": "مراقبة استهلاك البيانات مباشر", "Loss": "الفقد", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "Press Enter": "اضغط Enter", "Press Enter (Ctrl+C to stop)": "اضغط Enter (Ctrl+C للإيقاف)", "Press Enter to start": "اضغط Enter للبدء", "Quality": "الجودة", "Result": "النتيجة", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram:": "تيليجرام:", "Units:": "الوحدات:", "Upload (5 MB)": "الرفع (5 MB)", "Upload speed test (Cloudflare)": "اختبار سرعة الرفع (Cloudflare)", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "Your IP": "IP حقك", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "file": "الملف", "folder": "المجلد", "logo image (PNG)": "صورة الشعار (PNG)", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "ms": "ms", "music (optional)": "الموسيقى (اختياري)", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "probe": "فحص", "result(s)": "نتيجة", "subtitle": "ترجمة", "tools  •  type a number": "أداة  •  اكتب رقم", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'Internet speed & quality  |  سرعة وجودة الإنترنت'
SUBS = [('CloudflareSpeed', 'Internet speed test (Cloudflare)', 'def run(s):\n    lat = []\n    for _ in range(6):\n        t = time.time()\n        fetch(\'https://speed.cloudflare.com/__down?bytes=0\', raw=True)\n        lat.append((time.time() - t) * 1000)\n    kv(\'Ping\', f"{min(lat):.0f}{_t(\' ms\')}")\n    kv(_t(\'Jitter\'), f"{sum((abs(a - b) for a, b in zip(lat, lat[1:]))) / 5:.0f}{_t(\' ms\')}")\n    for mb in (10, 25):\n        t = time.time()\n        n = len(fetch(f\'https://speed.cloudflare.com/__down?bytes={mb * 1000000}\', raw=True, timeout=120))\n        dt = time.time() - t\n        kv(f"{_t(\'Download (\')}{mb} MB)", f\'{n * 8 / dt / 1000000.0:.1f} Mbps\', G)\n    data = os.urandom(5 * 1000000)\n    t = time.time()\n    fetch(\'https://speed.cloudflare.com/__up\', data=data, timeout=120, method=\'POST\')\n    dt = time.time() - t\n    kv(_t(\'Upload (5 MB)\'), f\'{len(data) * 8 / dt / 1000000.0:.1f} Mbps\', G)\n\ndef main():\n    banner(_t(\'Internet speed test (Cloudflare)\'), \'\')\n    loop(\'Press Enter\', run, True)\nmain()\n'), ('SpeedDownload', 'Download speed test (Cloudflare)', "def run(s):\n    for mb in (1, 10, 25):\n        t = time.time()\n        b = fetch(f'https://speed.cloudflare.com/__down?bytes={mb * 1000000}', raw=True, timeout=120)\n        dt = time.time() - t\n        print(f'  {Y}{mb:>3} MB{W}  {G}{len(b) * 8 / dt / 1000000.0:7.2f} Mbit/s{W}  ({dt:.1f}s)')\n\ndef main():\n    banner(_t('Download speed test (Cloudflare)'), '')\n    loop('Press Enter to start', run, True)\nmain()\n"), ('SpeedUpload', 'Upload speed test (Cloudflare)', "def run(s):\n    for mb in (1, 5, 10):\n        data = os.urandom(mb * 1000000)\n        t = time.time()\n        fetch('https://speed.cloudflare.com/__up', data=data, method='POST', timeout=120, headers={'Content-Type': 'application/octet-stream'})\n        dt = time.time() - t\n        print(f'  {Y}{mb:>3} MB{W}  {G}{mb * 8 / dt:7.2f} Mbit/s{W}  ({dt:.1f}s)')\n\ndef main():\n    banner(_t('Upload speed test (Cloudflare)'), '')\n    loop('Press Enter to start', run, True)\nmain()\n"), ('LatencyJitter', 'Latency, jitter & packet loss', 'def run(s):\n    h = s or \'1.1.1.1\'\n    ts = []\n    lost = 0\n    for i in range(20):\n        t = time.time()\n        try:\n            socket.create_connection((h, 443 if h != \'8.8.8.8\' else 53), 3).close()\n            ts.append((time.time() - t) * 1000)\n        except Exception:\n            lost += 1\n        print(f"{_t(\'\\r  probe \')}{i + 1}/20", end=\'\', flush=True)\n        time.sleep(0.2)\n    print()\n    if ts:\n        j = sum((abs(a - b) for a, b in zip(ts, ts[1:]))) / max(1, len(ts) - 1)\n        kv(_t(\'Latency min/avg/max\'), f"{min(ts):.0f} / {sum(ts) / len(ts):.0f} / {max(ts):.0f}{_t(\' ms\')}")\n        kv(_t(\'Jitter\'), f"{j:.1f}{_t(\' ms\')}", G if j < 20 else Y)\n    kv(_t(\'Loss\'), f\'{lost / 20 * 100:.0f}%\', G if not lost else R)\n    q = \'excellent for gaming & calls\' if ts and sum(ts) / len(ts) < 50 and (not lost) else \'ok for streaming\' if ts and sum(ts) / len(ts) < 120 else \'poor\'\n    kv(_t(\'Quality\'), q)\n\ndef main():\n    banner(_t(\'Latency, jitter & packet loss\'), \'\')\n    loop(\'Host [1.1.1.1]\', run, True)\nmain()\n'), ('DNSLeakTest', 'DNS leak test (are your DNS requests private?)', 'def run(s):\n    tid = fetch(\'https://bash.ws/id\').strip()\n    for i in range(1, 11):\n        try:\n            socket.gethostbyname(f\'{i}.{tid}.bash.ws\')\n        except Exception:\n            pass\n    res = jget(f\'https://bash.ws/dnsleak/test/{tid}?json\')\n    for r in res:\n        t = r.get(\'type\')\n        if t == \'ip\':\n            kv(_t(\'Your IP\'), f"{r.get(\'ip\')} {r.get(\'country_name\', \'\')} {r.get(\'asn\', \'\')}")\n        elif t == \'dns\':\n            kv(_t(\'DNS server\'), f"{r.get(\'ip\')} {r.get(\'country_name\', \'\')} {r.get(\'asn\', \'\')}", Y)\n        elif t == \'conclusion\':\n            kv(_t(\'Result\'), r.get(\'ip\'), G if \'not\' in str(r.get(\'ip\', \'\')).lower() else R)\n\ndef main():\n    banner(_t(\'DNS leak test (are your DNS requests private?)\'), \'\')\n    loop(\'Press Enter\', run, True)\nmain()\n'), ('BandwidthMonitor', 'Live data usage monitor', 'def read():\n    out = {}\n    for l in readsys(\'/proc/net/dev\').splitlines()[2:]:\n        n, d = l.split(\':\', 1)\n        v = d.split()\n        out[n.strip()] = (int(v[0]), int(v[8]))\n    return out\n\ndef run(s):\n    prev = read()\n    try:\n        while True:\n            time.sleep(1)\n            cur = read()\n            line = []\n            for n, (rx, tx) in cur.items():\n                if n == \'lo\' or n not in prev:\n                    continue\n                dr, dt = (rx - prev[n][0], tx - prev[n][1])\n                if dr or dt or rx:\n                    line.append(f\'{Y}{n}{W} ↓{G}{dr / 1024:7.1f}{W} ↑{C}{dt / 1024:7.1f}{W} KB/s\')\n            print(\'\\r  \' + \'   \'.join(line) + \'   \', end=\'\', flush=True)\n            prev = cur\n    except KeyboardInterrupt:\n        print()\n    except Exception as e:\n        err(f"{_t(\'Android blocks this counter on your phone (\')}{e})")\n\ndef main():\n    banner(_t(\'Live data usage monitor\'), \'\')\n    loop(\'Press Enter (Ctrl+C to stop)\', run, True)\nmain()\n')]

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
