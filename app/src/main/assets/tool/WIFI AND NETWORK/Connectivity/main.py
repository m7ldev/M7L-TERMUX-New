#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - Connectivity
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "Am I using Tor?": "هل أنا على Tor؟", "Android only shows Termux's own sockets": "أندرويد يعرض بس اتصالات تيرمكس نفسه", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "Cloudflare trace (IP, location, TLS, HTTP)": "تتبع Cloudflare (IP، الموقع، TLS، HTTP)", "Connected – type lines to send, '/q' to close": "متصل – اكتب أسطر للإرسال، '/q' للإغلاق", "Count": "العدد", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Enter to exit": "Enter للخروج", "Exit": "خروج", "Exit IP": "IP المخرج", "Fetching": "جاري جلب", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "Host / IP you own": "مضيف / IP تملكه", "Hostname": "اسم المضيف", "IP": "IP", "Instagram:": "انستقرام:", "Latency to popular services": "التأخير لخدمات مشهورة", "Listening on 0.0.0.0:": "يستمع على 0.0.0.0:", "Local IP addresses & gateway": "عناوين IP المحلية والبوابة", "NTP server (Enter = pool.ntp.org)": "سيرفر NTP (Enter = pool.ntp.org)", "NTP time check (clock accuracy)": "فحص وقت NTP (دقة الساعة)", "Network connections (this app)": "اتصالات الشبكة (هذا التطبيق)", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "OPEN": "مفتوح", "Origin IP": "IP المصدر", "Phone clock offset": "فرق ساعة الجوال", "Port listener (test port forwarding / firewall)": "مستمع منفذ (اختبار تحويل المنافذ / الجدار الناري)", "Port to listen on": "المنفذ للاستماع", "Press Enter": "اضغط Enter", "Press Enter (or your own hosts space-separated)": "اضغط Enter (أو مضيفاتك مفصولة بمسافة)", "Primary local IP": "IP المحلي الأساسي", "Round trip": "الذهاب والعودة", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Server time (UTC)": "وقت السيرفر (UTC)", "Service banner / version (own hosts)": "لافتة الخدمة / الإصدار (لأجهزتك)", "Service check of your own server": "فحص خدمات سيرفرك", "Stratum": "الطبقة", "TCP client (netcat-style)": "عميل TCP (مثل netcat)", "TCP ping (works where ICMP ping is blocked)": "TCP ping (يشتغل لما ping العادي محظور)", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram:": "تيليجرام:", "Units:": "الوحدات:", "Using Tor": "يستخدم Tor", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "Via / proxy": "Via / بروكسي", "What my requests reveal": "وش تكشف طلباتي", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "checked": "تم فحصها", "connected": "متصل", "connection from": "اتصال من", "failed": "فشل", "file": "الملف", "folder": "المجلد", "jitter": "التقطّع", "logo image (PNG)": "صورة الشعار (PNG)", "min / avg / max": "أقل / متوسط / أعلى", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "ms": "ms", "music (optional)": "الموسيقى (اختياري)", "offline": "غير متصل", "open of": "مفتوح من", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "result(s)": "نتيجة", "sockets": "اتصال", "subtitle": "ترجمة", "tools  •  type a number": "أداة  •  اكتب رقم", "unreachable": "ما يوصل", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "– connect from another device (Ctrl+C to stop)": "– اتصل من جهاز ثاني (Ctrl+C للإيقاف)", "⚠ should not be public": "⚠ لازم ما يكون عام", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'Connectivity & privacy check  |  الاتصال والخصوصية'
SUBS = [('MyLocalIPs', 'Local IP addresses & gateway', "def run(s):\n    so = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)\n    try:\n        so.connect(('8.8.8.8', 80))\n        kv(_t('Primary local IP'), so.getsockname()[0])\n    except Exception:\n        kv(_t('Primary local IP'), _t('offline'))\n    so.close()\n    kv(_t('Hostname'), socket.gethostname())\n    out = subprocess.run(['ip', '-o', 'addr'], capture_output=True, text=True).stdout\n    for line in out.splitlines():\n        p = line.split()\n        if len(p) > 3:\n            kv(p[1], p[3])\n    r = subprocess.run(['ip', 'route'], capture_output=True, text=True).stdout\n    print(f'\\n{C}{r}{W}')\n\ndef main():\n    banner(_t('Local IP addresses & gateway'), '')\n    loop('Press Enter', run, True)\nmain()\n"), ('TCPPing', 'TCP ping (works where ICMP ping is blocked)', 'def run(s):\n    host, _, port = s.partition(\':\')\n    port = int(port or 443)\n    ts = []\n    for i in range(int(num(_t(\'Count\'), 8))):\n        t = time.time()\n        try:\n            socket.create_connection((host, port), 5).close()\n            ms = (time.time() - t) * 1000\n            ts.append(ms)\n            print(f"  {G}{_t(\'connected\')}{W} {host}:{port}  {ms:.1f}{_t(\' ms\')}")\n        except Exception as e:\n            print(f"  {R}{_t(\'failed\')}{W} {e}")\n        time.sleep(0.5)\n    if ts:\n        kv(_t(\'min / avg / max\'), f"{min(ts):.1f} / {sum(ts) / len(ts):.1f} / {max(ts):.1f}{_t(\' ms\')}")\n        kv(_t(\'jitter\'), f"{sum((abs(a - b) for a, b in zip(ts, ts[1:]))) / max(1, len(ts) - 1):.1f}{_t(\' ms\')}")\n\ndef main():\n    banner(_t(\'TCP ping (works where ICMP ping is blocked)\'), \'\')\n    loop(\'host[:port]\', run, False)\nmain()\n'), ('MultiHostPing', 'Latency to popular services', 'DEF = [\'google.com\', \'cloudflare.com\', \'youtube.com\', \'whatsapp.net\', \'instagram.com\', \'x.com\', \'github.com\', \'amazon.com\', \'microsoft.com\', \'telegram.org\', \'tiktok.com\', \'netflix.com\']\n\ndef run(s):\n    for h in s.split() or DEF:\n        t = time.time()\n        try:\n            socket.create_connection((h, 443), 5).close()\n            ms = (time.time() - t) * 1000\n            col = G if ms < 80 else Y if ms < 200 else R\n            print(f"  {Y}{h:<22}{W} {col}{ms:7.1f}{_t(\' ms\')}{W} {\'▇\' * min(40, int(ms / 10))}")\n        except Exception:\n            print(f"  {Y}{h:<22}{W} {R}{_t(\'unreachable\')}{W}")\n\ndef main():\n    banner(_t(\'Latency to popular services\'), \'\')\n    loop(\'Press Enter (or your own hosts space-separated)\', run, True)\nmain()\n'), ('NTPTime', 'NTP time check (clock accuracy)', 'def run(s):\n    s = s or \'pool.ntp.org\'\n    so = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)\n    so.settimeout(5)\n    t0 = time.time()\n    so.sendto(b\'\\x1b\' + 47 * b\'\\x00\', (s, 123))\n    d, _ = so.recvfrom(48)\n    t1 = time.time()\n    secs = int.from_bytes(d[40:44], \'big\') + int.from_bytes(d[44:48], \'big\') / 2 ** 32 - 2208988800\n    off = secs - (t0 + t1) / 2\n    kv(_t(\'Server time (UTC)\'), time.strftime(\'%Y-%m-%d %H:%M:%S\', time.gmtime(secs)))\n    kv(_t(\'Phone clock offset\'), f"{off * 1000:+.1f}{_t(\' ms\')}", G if abs(off) < 1 else R)\n    kv(_t(\'Round trip\'), f"{(t1 - t0) * 1000:.1f}{_t(\' ms\')}")\n    kv(_t(\'Stratum\'), d[1])\n\ndef main():\n    banner(_t(\'NTP time check (clock accuracy)\'), \'\')\n    loop(\'NTP server (Enter = pool.ntp.org)\', run, True)\nmain()\n'), ('ServiceCheck', 'Service check of your own server', 'PORTS = {21: \'FTP\', 22: \'SSH\', 23: \'Telnet\', 25: \'SMTP\', 53: \'DNS\', 80: \'HTTP\', 110: \'POP3\', 143: \'IMAP\', 443: \'HTTPS\', 445: \'SMB\', 465: \'SMTPS\', 587: \'Submission\', 993: \'IMAPS\', 995: \'POP3S\', 1433: \'MSSQL\', 1883: \'MQTT\', 3306: \'MySQL\', 3389: \'RDP\', 5432: \'PostgreSQL\', 5900: \'VNC\', 6379: \'Redis\', 8080: \'HTTP-alt\', 8443: \'HTTPS-alt\', 9200: \'Elasticsearch\', 27017: \'MongoDB\'}\nRISKY = {23, 445, 3389, 5900, 6379, 9200, 27017, 1433, 3306, 5432}\n\ndef run(h):\n    from concurrent.futures import ThreadPoolExecutor\n\n    def probe(p):\n        try:\n            socket.create_connection((h, p), 2).close()\n            return p\n        except Exception:\n            return None\n    with ThreadPoolExecutor(32) as ex:\n        openp = [p for p in ex.map(probe, PORTS) if p]\n    for p in openp:\n        print(f"  {G}{_t(\'OPEN\')}{W} {p:<6} {PORTS[p]:<14} {(R + _t(\'⚠ should not be public\') + W if p in RISKY else \'\')}")\n    ok(f"{len(openp)}{_t(\' open of \')}{len(PORTS)}{_t(\' checked\')}")\n\ndef main():\n    banner(_t(\'Service check of your own server\'), \'\')\n    loop(\'Host / IP you own\', run, False)\nmain()\n'), ('BannerGrab', 'Service banner / version (own hosts)', 'def run(s):\n    h, _, p = s.partition(\':\')\n    p = int(p or 22)\n    so = socket.create_connection((h, p), 6)\n    so.settimeout(4)\n    try:\n        data = so.recv(1024)\n    except socket.timeout:\n        so.sendall(b\'HEAD / HTTP/1.0\\r\\nHost: \' + h.encode() + b\'\\r\\n\\r\\n\')\n        data = so.recv(2048)\n    so.close()\n    print(f"  {G}{data.decode(\'utf-8\', \'replace\')[:1500]}{W}")\n\ndef main():\n    banner(_t(\'Service banner / version (own hosts)\'), \'\')\n    loop(\'host:port\', run, False)\nmain()\n'), ('NetcatClient', 'TCP client (netcat-style)', 'import threading\n\ndef run(s):\n    h, _, p = s.rpartition(\':\')\n    so = socket.create_connection((h, int(p)), 10)\n    ok(_t("Connected – type lines to send, \'/q\' to close"))\n\n    def rd():\n        while True:\n            try:\n                d = so.recv(4096)\n            except Exception:\n                break\n            if not d:\n                break\n            print(f"\\r{C}{d.decode(\'utf-8\', \'replace\')}{W}", end=\'\')\n    threading.Thread(target=rd, daemon=True).start()\n    while True:\n        l = input()\n        if l == \'/q\':\n            break\n        so.sendall((l + \'\\r\\n\').encode())\n    so.close()\n\ndef main():\n    banner(_t(\'TCP client (netcat-style)\'), \'\')\n    loop(\'host:port\', run, False)\nmain()\n'), ('PortListener', 'Port listener (test port forwarding / firewall)', 'def run(s):\n    p = int(s)\n    srv = socket.socket()\n    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)\n    srv.bind((\'0.0.0.0\', p))\n    srv.listen(5)\n    ok(f"{_t(\'Listening on 0.0.0.0:\')}{p}{_t(\' – connect from another device (Ctrl+C to stop)\')}")\n    try:\n        while True:\n            c, a = srv.accept()\n            print(f"  {G}{_t(\'connection from \')}{a[0]}:{a[1]}{W}  {time.strftime(\'%H:%M:%S\')}")\n            c.sendall(b\'M7L TERMUX port test OK\\r\\n\')\n            c.close()\n    except KeyboardInterrupt:\n        print()\n    srv.close()\n\ndef main():\n    banner(_t(\'Port listener (test port forwarding / firewall)\'), \'\')\n    loop(\'Port to listen on\', run, False)\nmain()\n'), ('NetConnections', 'Network connections (this app)', 'STATES = {\'01\': \'ESTABLISHED\', \'02\': \'SYN_SENT\', \'03\': \'SYN_RECV\', \'04\': \'FIN_WAIT1\', \'05\': \'FIN_WAIT2\', \'06\': \'TIME_WAIT\', \'07\': \'CLOSE\', \'08\': \'CLOSE_WAIT\', \'0A\': \'LISTEN\', \'0B\': \'CLOSING\'}\n\ndef addr(h):\n    ip, port = h.split(\':\')\n    if len(ip) == 8:\n        ip = \'.\'.join((str(int(ip[i:i + 2], 16)) for i in (6, 4, 2, 0)))\n    else:\n        ip = \'v6:\' + ip[-8:]\n    return f\'{ip}:{int(port, 16)}\'\n\ndef main():\n    banner(_t(\'Network connections (this app)\'), _t("Android only shows Termux\'s own sockets"))\n    rows = 0\n    for f in (\'/proc/net/tcp\', \'/proc/net/tcp6\', \'/proc/net/udp\', \'/proc/net/udp6\'):\n        try:\n            for line in readsys(f).splitlines()[1:]:\n                p = line.split()\n                st = STATES.get(p[3], p[3]) if \'tcp\' in f else \'UDP\'\n                print(f"  {Y}{f.split(\'/\')[-1]:<5}{W} {addr(p[1]):<24} → {addr(p[2]):<24} {(G if st == \'LISTEN\' else C)}{st}{W}")\n                rows += 1\n        except Exception as e:\n            info(f\'{f}: {e}\')\n    ok(f"{rows}{_t(\' sockets\')}")\n    ask(_t(\'Enter to exit\'))\nmain()\n'), ('TorCheck', 'Am I using Tor?', 'URL = \'https://check.torproject.org/api/ip{q}\'\nFIELDS = [(_t(\'Using Tor\'), \'IsTor\'), (_t(\'Exit IP\'), \'IP\')]\nITEMS = None\nITEM_FIELDS = []\nTEXT = False\nHEADERS = {}\nQUOTE = False\nLIMIT = 15\nTRANSFORM = "\'\'"\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Am I using Tor?\'), \'\')\n    while True:\n        q = ask(_t(\'Press Enter\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'TorCheck\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('CloudflareTrace', 'Cloudflare trace (IP, location, TLS, HTTP)', 'URL = \'https://1.1.1.1/cdn-cgi/trace{q}\'\nFIELDS = []\nITEMS = None\nITEM_FIELDS = []\nTEXT = True\nHEADERS = {}\nQUOTE = False\nLIMIT = 15\nTRANSFORM = "\'\'"\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Cloudflare trace (IP, location, TLS, HTTP)\'), \'\')\n    while True:\n        q = ask(_t(\'Press Enter\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'CloudflareTrace\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('HTTPFingerprint', 'What my requests reveal', 'URL = \'https://httpbin.org/anything{q}\'\nFIELDS = [(_t(\'Origin IP\'), \'origin\'), (\'User-Agent\', \'headers.User-Agent\'), (\'Accept\', \'headers.Accept\'), (_t(\'Via / proxy\'), \'headers.Via\'), (\'Forwarded\', \'headers.X-Forwarded-For\')]\nITEMS = None\nITEM_FIELDS = []\nTEXT = False\nHEADERS = {}\nQUOTE = False\nLIMIT = 15\nTRANSFORM = "\'\'"\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'What my requests reveal\'), \'\')\n    while True:\n        q = ask(_t(\'Press Enter\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'HTTPFingerprint\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n')]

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
