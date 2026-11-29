#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - NetworkScanner
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Best MTU": "أفضل MTU", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "Default logins are printed on the sticker under your router": "بيانات الدخول الافتراضية مكتوبة على الملصق تحت الراوتر", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back": "Enter = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Exit": "خروج", "Fetching": "جاري جلب", "Find best MTU size": "لقى أفضل حجم MTU", "Find devices on my Wi-Fi": "لقى الأجهزة على الواي فاي حقي", "Find my router admin page": "لقى صفحة إدارة الراوتر", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "Host": "المضيف", "Host / IP": "المضيف / IP", "Host [google.com]": "المضيف [google.com]", "Instagram:": "انستقرام:", "Network (e.g. 8.8.8.0)": "الشبكة (مثل 8.8.8.0)", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "OPEN": "مفتوح", "Payload size": "حجم البيانات", "Port scanner (your own devices)": "فاحص المنافذ (لأجهزتك)", "Ports: 'top' (100 common), '1-1024', '1-65535' or list '22,80,443' [top]": "المنافذ: 'top' (أشهر 100)، '1-1024'، '1-65535' أو قائمة '22,80,443' [top]", "Press Enter": "اضغط Enter", "Press Enter to scan (or subnet like 192.168.1)": "اضغط Enter للفحص (أو شبكة مثل 192.168.1)", "Printers, AirPlay, Chromecast, smart home on your Wi-Fi": "الطابعات و AirPlay و Chromecast والبيت الذكي على الواي فاي حقك", "RTSP camera": "كاميرا RTSP", "Reverse-DNS sweep of a /24 network": "فحص DNS العكسي لشبكة /24", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Scanning": "جاري فحص", "Smart TVs, routers, speakers, consoles on your network": "الشاشات الذكية والراوترات والسماعات وأجهزة الألعاب على شبكتك", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram:": "تيليجرام:", "Traceroute (path to a host)": "Traceroute (المسار لمضيف)", "UPnP / SSDP discovery": "اكتشاف UPnP / SSDP", "UPnP devices": "أجهزة UPnP", "Units:": "الوحدات:", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "Web pages / cameras on my network": "صفحات ويب / كاميرات على شبكتي", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "devices answered": "جهاز رد", "devices online": "جهاز متصل", "file": "الملف", "folder": "المجلد", "logo image (PNG)": "صورة الشعار (PNG)", "mDNS / Bonjour services": "خدمات mDNS / Bonjour", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "music (optional)": "الموسيقى (اختياري)", "names found": "اسم تم إيجاده", "open •": "مفتوح •", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "ports) ...": "منفذ) ...", "result(s)": "نتيجة", "subtitle": "ترجمة", "tools  •  type a number": "أداة  •  اكتب رقم", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "web services": "خدمة ويب", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'Network scanner (your Wi-Fi)  |  فحص الشبكة'
SUBS = [('LANDevices', 'Find devices on my Wi-Fi', 'from concurrent.futures import ThreadPoolExecutor\nSERVICES = {21: \'FTP\', 22: \'SSH\', 23: \'Telnet\', 25: \'SMTP\', 53: \'DNS\', 80: \'HTTP\', 110: \'POP3\', 135: \'RPC\', 139: \'NetBIOS\', 143: \'IMAP\', 443: \'HTTPS\', 445: \'SMB\', 548: \'AFP\', 554: \'RTSP camera\', 631: \'Printer IPP\', 1883: \'MQTT\', 1900: \'UPnP\', 3306: \'MySQL\', 3389: \'RDP\', 5000: \'UPnP/NAS\', 5353: \'mDNS\', 5555: \'ADB\', 5900: \'VNC\', 7000: \'AirPlay\', 8000: \'HTTP-alt\', 8008: \'Chromecast\', 8080: \'HTTP-proxy\', 8443: \'HTTPS-alt\', 8888: \'HTTP-alt\', 9100: \'Printer\', 32400: \'Plex\', 49152: \'UPnP\', 62078: \'iPhone sync\'}\n\ndef my_ip():\n    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)\n    try:\n        s.connect((\'10.255.255.255\', 1))\n        return s.getsockname()[0]\n    except Exception:\n        return \'192.168.1.2\'\n    finally:\n        s.close()\n\ndef tcp_open(host, port, t=0.6):\n    try:\n        socket.create_connection((host, port), t).close()\n        return True\n    except ConnectionRefusedError:\n        return \'refused\'\n    except Exception:\n        return False\n\ndef ping(host, t=1):\n    return subprocess.run([\'ping\', \'-c\', \'1\', \'-W\', str(t), host], capture_output=True).returncode == 0\n\ndef run(s):\n    base = s.strip() or \'.\'.join(my_ip().split(\'.\')[:3])\n    info(f"{_t(\'Scanning \')}{base}.1-254 ... (≈20s)")\n\n    def probe(i):\n        h = f\'{base}.{i}\'\n        alive = ping(h)\n        ports = []\n        for p in (80, 443, 22, 445, 8080, 554, 62078, 5555, 8008, 9100):\n            r = tcp_open(h, p, 0.3)\n            if r is True:\n                ports.append(p)\n            if r:\n                alive = True\n        if not alive:\n            return None\n        try:\n            name = socket.gethostbyaddr(h)[0]\n        except Exception:\n            name = \'\'\n        return (h, name, ports)\n    with ThreadPoolExecutor(64) as ex:\n        found = [r for r in ex.map(probe, range(1, 255)) if r]\n    me = my_ip()\n    for h, name, ports in found:\n        tag = \' (this phone)\' if h == me else \' (router?)\' if h.endswith((\'.1\', \'.254\')) else \'\'\n        print(f"  {G}●{W} {h:<16} {Y}{short(name, 28):<28}{W} {C}{\', \'.join((SERVICES.get(p, str(p)) for p in ports))}{W}{R}{tag}{W}")\n    ok(f"{len(found)}{_t(\' devices online\')}")\n\ndef main():\n    banner(_t(\'Find devices on my Wi-Fi\'), \'\')\n    loop(\'Press Enter to scan (or subnet like 192.168.1)\', run, True)\nmain()\n'), ('PortScanner', 'Port scanner (your own devices)', 'from concurrent.futures import ThreadPoolExecutor\nSERVICES = {21: \'FTP\', 22: \'SSH\', 23: \'Telnet\', 25: \'SMTP\', 53: \'DNS\', 80: \'HTTP\', 110: \'POP3\', 135: \'RPC\', 139: \'NetBIOS\', 143: \'IMAP\', 443: \'HTTPS\', 445: \'SMB\', 548: \'AFP\', 554: \'RTSP camera\', 631: \'Printer IPP\', 1883: \'MQTT\', 1900: \'UPnP\', 3306: \'MySQL\', 3389: \'RDP\', 5000: \'UPnP/NAS\', 5353: \'mDNS\', 5555: \'ADB\', 5900: \'VNC\', 7000: \'AirPlay\', 8000: \'HTTP-alt\', 8008: \'Chromecast\', 8080: \'HTTP-proxy\', 8443: \'HTTPS-alt\', 8888: \'HTTP-alt\', 9100: \'Printer\', 32400: \'Plex\', 49152: \'UPnP\', 62078: \'iPhone sync\'}\n\ndef my_ip():\n    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)\n    try:\n        s.connect((\'10.255.255.255\', 1))\n        return s.getsockname()[0]\n    except Exception:\n        return \'192.168.1.2\'\n    finally:\n        s.close()\n\ndef tcp_open(host, port, t=0.6):\n    try:\n        socket.create_connection((host, port), t).close()\n        return True\n    except ConnectionRefusedError:\n        return \'refused\'\n    except Exception:\n        return False\n\ndef ping(host, t=1):\n    return subprocess.run([\'ping\', \'-c\', \'1\', \'-W\', str(t), host], capture_output=True).returncode == 0\n\ndef run(h):\n    rng = ask(_t("Ports: \'top\' (100 common), \'1-1024\', \'1-65535\' or list \'22,80,443\' [top]")) or \'top\'\n    if rng == \'top\':\n        ports = sorted(set(SERVICES) | {20, 69, 111, 161, 389, 465, 587, 993, 995, 1080, 1433, 1521, 2049, 2082, 2083, 2181, 2375, 3000, 4000, 4443, 5432, 5601, 5672, 6379, 6443, 7001, 8001, 8081, 8088, 8181, 8880, 9000, 9001, 9090, 9200, 9300, 10000, 11211, 27017, 50000})\n    elif \'-\' in rng:\n        a, b = map(int, rng.split(\'-\'))\n        ports = range(a, b + 1)\n    else:\n        ports = [int(x) for x in rng.split(\',\')]\n    ip = socket.gethostbyname(h)\n    t = time.time()\n    info(f"{_t(\'Scanning \')}{ip} ({len(ports)}{_t(\' ports) ...\')}")\n    with ThreadPoolExecutor(300) as ex:\n        res = [p for p, r in zip(ports, ex.map(lambda p: tcp_open(ip, p, 0.8), ports)) if r is True]\n    for p in res:\n        try:\n            nm = SERVICES.get(p) or socket.getservbyport(p)\n        except Exception:\n            nm = \'?\'\n        print(f"  {G}{_t(\'OPEN\')}{W}  {p:<6} {nm}")\n    ok(f"{len(res)}{_t(\' open • \')}{time.time() - t:.1f}s")\n\ndef main():\n    banner(_t(\'Port scanner (your own devices)\'), \'\')\n    loop(\'Host / IP\', run, False)\nmain()\n'), ('UPnPDevices', 'UPnP / SSDP discovery', 'def main():\n    banner(_t(\'UPnP / SSDP discovery\'), _t(\'Smart TVs, routers, speakers, consoles on your network\'))\n    msg = \'M-SEARCH * HTTP/1.1\\r\\nHOST: 239.255.255.250:1900\\r\\nMAN: "ssdp:discover"\\r\\nMX: 2\\r\\nST: ssdp:all\\r\\n\\r\\n\'\n    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)\n    s.settimeout(4)\n    s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)\n    s.sendto(msg.encode(), (\'239.255.255.250\', 1900))\n    seen = {}\n    try:\n        while True:\n            d, a = s.recvfrom(4096)\n            t = d.decode(\'utf-8\', \'replace\')\n            h = {l.split(\':\', 1)[0].lower(): l.split(\':\', 1)[1].strip() for l in t.split(\'\\r\\n\') if \':\' in l}\n            seen.setdefault(a[0], set()).add((h.get(\'server\', \'\'), h.get(\'location\', \'\')))\n    except socket.timeout:\n        pass\n    for ip, items in seen.items():\n        srv, loc = sorted(items)[0]\n        name = \'\'\n        try:\n            x = fetch(loc, timeout=4)\n            name = (re.search(\'<friendlyName>(.*?)</friendlyName>\', x) or [None, \'\'])[1]\n            name += \'  \' + (re.search(\'<modelName>(.*?)</modelName>\', x) or [None, \'\'])[1]\n        except Exception:\n            pass\n        print(f\'  {G}●{W} {ip:<15} {BOLD}{short(name, 40)}{W}  {C}{short(srv, 50)}{W}\')\n    ok(f"{len(seen)}{_t(\' UPnP devices\')}")\n    ask(_t(\'Enter = back\'))\nmain()\n'), ('MDNSServices', 'mDNS / Bonjour services', 'def q(name):\n    p = b\'\\x00\\x00\\x00\\x00\\x00\\x01\\x00\\x00\\x00\\x00\\x00\\x00\'\n    for l in name.split(\'.\'):\n        p += bytes([len(l)]) + l.encode()\n    return p + b\'\\x00\\x00\\x0c\\x00\\x01\'\n\ndef main():\n    banner(_t(\'mDNS / Bonjour services\'), _t(\'Printers, AirPlay, Chromecast, smart home on your Wi-Fi\'))\n    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)\n    s.settimeout(3)\n    for svc in (\'_services._dns-sd._udp.local\', \'_googlecast._tcp.local\', \'_airplay._tcp.local\', \'_ipp._tcp.local\', \'_printer._tcp.local\', \'_http._tcp.local\', \'_spotify-connect._tcp.local\', \'_hap._tcp.local\', \'_smb._tcp.local\'):\n        s.sendto(q(svc), (\'224.0.0.251\', 5353))\n    found = {}\n    try:\n        while True:\n            d, a = s.recvfrom(9000)\n            names = set(re.findall(b\'[\\\\x20-\\\\x7e]{4,}\', d))\n            found.setdefault(a[0], set()).update((n.decode() for n in names))\n    except socket.timeout:\n        pass\n    for ip, ns in found.items():\n        print(f"  {G}●{W} {ip:<15} {C}{short(\', \'.join(sorted(ns)), 120)}{W}")\n    ok(f"{len(found)}{_t(\' devices answered\')}")\n    ask(_t(\'Enter = back\'))\nmain()\n'), ('RouterFinder', 'Find my router admin page', "from concurrent.futures import ThreadPoolExecutor\nSERVICES = {21: 'FTP', 22: 'SSH', 23: 'Telnet', 25: 'SMTP', 53: 'DNS', 80: 'HTTP', 110: 'POP3', 135: 'RPC', 139: 'NetBIOS', 143: 'IMAP', 443: 'HTTPS', 445: 'SMB', 548: 'AFP', 554: 'RTSP camera', 631: 'Printer IPP', 1883: 'MQTT', 1900: 'UPnP', 3306: 'MySQL', 3389: 'RDP', 5000: 'UPnP/NAS', 5353: 'mDNS', 5555: 'ADB', 5900: 'VNC', 7000: 'AirPlay', 8000: 'HTTP-alt', 8008: 'Chromecast', 8080: 'HTTP-proxy', 8443: 'HTTPS-alt', 8888: 'HTTP-alt', 9100: 'Printer', 32400: 'Plex', 49152: 'UPnP', 62078: 'iPhone sync'}\n\ndef my_ip():\n    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)\n    try:\n        s.connect(('10.255.255.255', 1))\n        return s.getsockname()[0]\n    except Exception:\n        return '192.168.1.2'\n    finally:\n        s.close()\n\ndef tcp_open(host, port, t=0.6):\n    try:\n        socket.create_connection((host, port), t).close()\n        return True\n    except ConnectionRefusedError:\n        return 'refused'\n    except Exception:\n        return False\n\ndef ping(host, t=1):\n    return subprocess.run(['ping', '-c', '1', '-W', str(t), host], capture_output=True).returncode == 0\n\ndef run(s):\n    base = '.'.join(my_ip().split('.')[:3])\n    for h in (f'{base}.1', f'{base}.254', f'{base}.100', '192.168.0.1', '192.168.1.1', '10.0.0.1', '192.168.8.1', '192.168.100.1'):\n        for port, sch in ((80, 'http'), (443, 'https'), (8080, 'http')):\n            if tcp_open(h, port, 0.7) is True:\n                title = ''\n                try:\n                    ctx = ssl._create_unverified_context()\n                    with urllib.request.urlopen(urllib.request.Request(f'{sch}://{h}:{port}/', headers={'User-Agent': UA}), timeout=4, context=ctx) as r:\n                        title = (re.search('<title>(.*?)</title>', r.read(20000).decode('utf-8', 'replace'), re.S | re.I) or [None, ''])[1].strip()\n                except Exception:\n                    pass\n                print(f'  {G}●{W} {sch}://{h}:{port}/  {Y}{short(title, 50)}{W}')\n    info(_t('Default logins are printed on the sticker under your router'))\n\ndef main():\n    banner(_t('Find my router admin page'), '')\n    loop('Press Enter', run, True)\nmain()\n"), ('LANWebFinder', 'Web pages / cameras on my network', 'from concurrent.futures import ThreadPoolExecutor\nSERVICES = {21: \'FTP\', 22: \'SSH\', 23: \'Telnet\', 25: \'SMTP\', 53: \'DNS\', 80: \'HTTP\', 110: \'POP3\', 135: \'RPC\', 139: \'NetBIOS\', 143: \'IMAP\', 443: \'HTTPS\', 445: \'SMB\', 548: \'AFP\', 554: \'RTSP camera\', 631: \'Printer IPP\', 1883: \'MQTT\', 1900: \'UPnP\', 3306: \'MySQL\', 3389: \'RDP\', 5000: \'UPnP/NAS\', 5353: \'mDNS\', 5555: \'ADB\', 5900: \'VNC\', 7000: \'AirPlay\', 8000: \'HTTP-alt\', 8008: \'Chromecast\', 8080: \'HTTP-proxy\', 8443: \'HTTPS-alt\', 8888: \'HTTP-alt\', 9100: \'Printer\', 32400: \'Plex\', 49152: \'UPnP\', 62078: \'iPhone sync\'}\n\ndef my_ip():\n    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)\n    try:\n        s.connect((\'10.255.255.255\', 1))\n        return s.getsockname()[0]\n    except Exception:\n        return \'192.168.1.2\'\n    finally:\n        s.close()\n\ndef tcp_open(host, port, t=0.6):\n    try:\n        socket.create_connection((host, port), t).close()\n        return True\n    except ConnectionRefusedError:\n        return \'refused\'\n    except Exception:\n        return False\n\ndef ping(host, t=1):\n    return subprocess.run([\'ping\', \'-c\', \'1\', \'-W\', str(t), host], capture_output=True).returncode == 0\n\ndef run(s):\n    base = \'.\'.join(my_ip().split(\'.\')[:3])\n    targets = [(f\'{base}.{i}\', p) for i in range(1, 255) for p in (80, 8080, 8000, 8443, 443, 554, 81, 8888)]\n    with ThreadPoolExecutor(200) as ex:\n        live = [t for t, r in zip(targets, ex.map(lambda t: tcp_open(t[0], t[1], 0.4), targets)) if r is True]\n    for h, p in live:\n        title = \'RTSP camera stream\' if p == 554 else \'\'\n        if p != 554:\n            try:\n                sch = \'https\' if p in (443, 8443) else \'http\'\n                with urllib.request.urlopen(urllib.request.Request(f\'{sch}://{h}:{p}/\', headers={\'User-Agent\': UA}), timeout=3, context=ssl._create_unverified_context()) as r:\n                    title = (re.search(\'<title>(.*?)</title>\', r.read(20000).decode(\'utf-8\', \'replace\'), re.S | re.I) or [None, \'\'])[1].strip()\n            except Exception as e:\n                title = short(e, 30)\n        print(f\'  {G}●{W} {h}:{p:<6} {Y}{short(title, 55)}{W}\')\n    ok(f"{len(live)}{_t(\' web services\')}")\n\ndef main():\n    banner(_t(\'Web pages / cameras on my network\'), \'\')\n    loop(\'Press Enter\', run, True)\nmain()\n'), ('Traceroute', 'Traceroute (path to a host)', "def run(h):\n    import shutil\n    if shutil.which('traceroute'):\n        subprocess.run(['traceroute', '-n', '-w', '2', '-q', '1', '-m', '25', h])\n        return\n    ip = socket.gethostbyname(h)\n    for ttl in range(1, 26):\n        r = subprocess.run(['ping', '-c', '1', '-W', '2', '-t', str(ttl), ip], capture_output=True, text=True).stdout\n        m = re.search('[Ff]rom ([\\\\d.]+)', r) or re.search('bytes from ([\\\\d.]+)', r)\n        hop = m.group(1) if m else '*'\n        print(f'  {Y}{ttl:>2}{W}  {hop}')\n        if hop == ip:\n            break\n\ndef main():\n    banner(_t('Traceroute (path to a host)'), '')\n    loop('Host', run, False)\nmain()\n"), ('MTUFinder', 'Find best MTU size', "def run(h):\n    h = h or 'google.com'\n    lo, hi = (1200, 1500)\n    while lo < hi:\n        mid = (lo + hi + 1) // 2\n        okp = subprocess.run(['ping', '-c', '1', '-W', '2', '-M', 'do', '-s', str(mid - 28), h], capture_output=True).returncode == 0\n        lo, hi = (mid, hi) if okp else (lo, mid - 1)\n    kv(_t('Best MTU'), lo, G)\n    kv(_t('Payload size'), lo - 28)\n\ndef main():\n    banner(_t('Find best MTU size'), '')\n    loop('Host [google.com]', run, True)\nmain()\n"), ('PTRSweep', 'Reverse-DNS sweep of a /24 network', 'from concurrent.futures import ThreadPoolExecutor\n\ndef run(s):\n    base = \'.\'.join(s.split(\'.\')[:3])\n\n    def ptr(i):\n        ip = f\'{base}.{i}\'\n        try:\n            return (ip, socket.gethostbyaddr(ip)[0])\n        except Exception:\n            return (ip, None)\n    n = 0\n    for ip, h in ThreadPoolExecutor(48).map(ptr, range(1, 255)):\n        if h:\n            n += 1\n            print(f\'  {G}{ip:<15}{W} {h}\')\n    ok(f"{n}{_t(\' names found\')}")\n\ndef main():\n    banner(_t(\'Reverse-DNS sweep of a /24 network\'), \'\')\n    loop(\'Network (e.g. 8.8.8.0)\', run, False)\nmain()\n')]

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
