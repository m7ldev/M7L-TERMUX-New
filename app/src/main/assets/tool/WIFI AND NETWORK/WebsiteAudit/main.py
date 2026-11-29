#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - WebsiteAudit
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(outdated!)": "(قديم!)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "Age": "العمر", "Alt names": "أسماء بديلة", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Audit your own web server": "افحص سيرفر الويب حقك", "Body (JSON or text, Enter = none)": "المحتوى (JSON أو نص، Enter = بدون)", "Broken link checker": "فاحص الروابط المعطلة", "Bulk": "جماعي", "Bytes": "بايت", "CDN / host": "CDN / الاستضافة", "CDN / hosting detector": "كاشف CDN / الاستضافة", "CORS configuration check": "فحص إعدادات CORS", "Cache": "الكاش", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Certificate expiry checker (many domains)": "فاحص انتهاء الشهادات (دومينات كثيرة)", "Check every N seconds": "افحص كل N ثانية", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "Cipher": "التشفير", "Common name": "الاسم الشائع", "Cookie security inspector": "فاحص أمان الكوكيز", "Ctrl+C to stop": "Ctrl+C للإيقاف", "DOWN –": "متوقف –", "Days left": "الأيام المتبقية", "Disallow rules": "قواعد المنع", "Domain": "الدومين", "Domains separated by space/comma": "دومينات مفصولة بمسافة/فاصلة", "Done. Broken:": "تم. المعطلة:", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Exit": "خروج", "Expiry": "الانتهاء", "Fetching": "جاري جلب", "Final URL": "الرابط النهائي", "Find what makes a page heavy": "اعرف وش اللي يثقل الصفحة", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Follow short links / redirects step by step": "تتبع الروابط المختصرة / التحويلات خطوة بخطوة", "For your own APIs": "لواجهات API حقتك", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "Grade": "التقييم", "H1 count": "عدد H1", "H2 count": "عدد H2", "HSTS preload status": "حالة HSTS preload", "HTTP methods check": "فحص طرق HTTP", "HTTP request builder (like curl / Postman)": "منشئ طلبات HTTP (مثل curl / Postman)", "HTTP response headers": "ترويسات رد HTTP", "HTTP timing breakdown": "تفصيل توقيت HTTP", "Header 'Name: value' (Enter = done)": "ترويسة 'Name: value' (Enter = خلاص)", "Host (domain[:port])": "المضيف (domain[:port])", "How to report a vulnerability to a website": "طريقة الإبلاغ عن ثغرة لموقع", "IP": "IP", "Images without alt": "صور بدون alt", "Include subdomains": "يشمل الدومينات الفرعية", "Instagram:": "انستقرام:", "Is a website up?": "هل الموقع شغال؟", "Issuer": "المُصدر", "Lang attribute": "خاصية اللغة", "Links": "الروابط", "List every page a site publishes": "اعرض كل الصفحات اللي ينشرها الموقع", "Location": "الموقع", "MISSING": "مفقود", "Meta description": "الوصف التعريفي", "Method [GET]": "الطريقة [GET]", "NO": "لا", "No cookies set on first response": "ما فيه كوكيز في أول رد", "No permissive CORS for this origin": "ما فيه CORS متساهل لهذا الأصل", "No security.txt found": "ما لقيت security.txt", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "Open Graph tags": "وسوم Open Graph", "Origin reflected (no credentials)": "يعكس الأصل (بدون بيانات دخول)", "Page URL": "رابط الصفحة", "Page size": "حجم الصفحة", "Page weight analyzer": "محلل وزن الصفحة", "Press Enter": "اضغط Enter", "Redirect chain tracer": "تتبع سلسلة التحويلات", "Reflects any Origin – review your CORS config": "يعكس أي أصل – راجع إعدادات CORS", "Resources": "الموارد", "SEO quick audit": "فحص SEO سريع", "SSL/TLS certificate details": "تفاصيل شهادة SSL/TLS", "Save all to file? (y/N)": "تحفظ الكل في ملف؟ (y/N)", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Security headers check": "فحص ترويسات الأمان", "Serial": "الرقم التسلسلي", "Server": "السيرفر", "Sitemap reader": "قارئ خريطة الموقع", "Sitemaps": "خرائط الموقع", "Size": "الحجم", "Status": "الحالة", "Supported TLS versions": "إصدارات TLS المدعومة", "TLS version": "إصدار TLS", "TOTAL": "المجموع", "TRACE / PUT / DELETE answering 2xx on a public site may be a misconfiguration": "TRACE / PUT / DELETE لو ترد 2xx في موقع عام ممكن تكون إعدادات غلط", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram:": "تيليجرام:", "Test Origin [https://evil.example]": "أصل الاختبار [https://evil.example]", "Time": "الوقت", "Title": "العنوان", "Total (approx)": "المجموع (تقريباً)", "UP": "شغال", "URL": "الرابط", "URLs": "روابط", "URLs (space separated)": "روابط (مفصولة بمسافة)", "Units:": "الوحدات:", "Uptime monitor": "مراقبة المواقع", "Valid from": "صالح من", "Valid until": "صالح لين", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "Viewport (mobile)": "متوافق مع الجوال", "Watch websites and beep when one goes down": "راقب المواقع وينبهك لما واحد يطيح", "Website": "الموقع", "Website or sitemap URL": "رابط الموقع أو خريطة الموقع", "Wildcard + credentials (browsers block it, but config is wrong)": "Wildcard + بيانات دخول (المتصفحات تمنعه، بس الإعدادات غلط)", "Word count": "عدد الكلمات", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "bytes": "بايت", "chars": "حرف", "chars)": "حرف)", "days": "يوم", "error:": "خطأ:", "file": "الملف", "folder": "المجلد", "links – checking (max 120)": "رابط – جاري الفحص (حد أقصى 120)", "logo image (PNG)": "صورة الشعار (PNG)", "missing": "مفقود", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "ms": "ms", "music (optional)": "الموسيقى (اختياري)", "no": "لا", "none detected": "ما انكشف شي", "not supported": "غير مدعوم", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "result(s)": "نتيجة", "reveals:": "يكشف:", "robots.txt reader": "قارئ robots.txt", "security.txt finder": "البحث عن security.txt", "session": "الجلسة", "subtitle": "ترجمة", "supported": "مدعوم", "tools  •  type a number": "أداة  •  اكتب رقم", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "yes": "نعم", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'Website & TLS audit  |  فحص المواقع'
SUBS = [('WebsiteStatus', 'Is a website up?', 'def run(s):\n    u = s if s.startswith(\'http\') else \'https://\' + s\n    t = time.time()\n    try:\n        with urllib.request.urlopen(urllib.request.Request(u, headers={\'User-Agent\': UA}), timeout=20) as r:\n            n = len(r.read())\n            st = r.status\n            final = r.geturl()\n        kv(_t(\'Status\'), f"{_t(\'UP \')}{st}", G)\n        kv(_t(\'Time\'), f"{(time.time() - t) * 1000:.0f}{_t(\' ms\')}")\n        kv(_t(\'Size\'), f\'{n / 1024:.1f} KB\')\n        kv(_t(\'Final URL\'), final)\n    except urllib.error.HTTPError as e:\n        kv(_t(\'Status\'), f\'{e.code} {e.reason}\', R)\n    except Exception as e:\n        kv(_t(\'Status\'), f"{_t(\'DOWN – \')}{e}", R)\n\ndef main():\n    banner(_t(\'Is a website up?\'), \'\')\n    loop(\'URL\', run, False)\nmain()\n'), ('HTTPRequest', 'HTTP request builder (like curl / Postman)', 'def run(u):\n    u = u if u.startswith(\'http\') else \'https://\' + u\n    m = (ask(_t(\'Method [GET]\')) or \'GET\').upper()\n    hdr = {\'User-Agent\': UA}\n    while True:\n        h = ask(_t("Header \'Name: value\' (Enter = done)"))\n        if not h:\n            break\n        k, _, v = h.partition(\':\')\n        hdr[k.strip()] = v.strip()\n    body = ask(_t(\'Body (JSON or text, Enter = none)\')) if m in (\'POST\', \'PUT\', \'PATCH\') else \'\'\n    if body.strip().startswith((\'{\', \'[\')):\n        hdr.setdefault(\'Content-Type\', \'application/json\')\n    t = time.time()\n    try:\n        with urllib.request.urlopen(urllib.request.Request(u, data=body.encode() if body else None, headers=hdr, method=m), timeout=30) as r:\n            st, hs, data = (r.status, r.headers, r.read())\n    except urllib.error.HTTPError as e:\n        st, hs, data = (e.code, e.headers, e.read())\n    print(f"\\n  {(G if st < 400 else R)}{BOLD}HTTP {st}{W}  {(time.time() - t) * 1000:.0f}{_t(\' ms  \')}{len(data)}{_t(\' bytes\')}")\n    for k, v in hs.items():\n        print(f\'  {Y}{k}{W}: {v}\')\n    txt = data.decode(\'utf-8\', \'replace\')\n    try:\n        txt = json.dumps(json.loads(txt), indent=2, ensure_ascii=False)\n    except Exception:\n        pass\n    print(\'\\n\' + txt[:5000])\n\ndef main():\n    banner(_t(\'HTTP request builder (like curl / Postman)\'), \'\')\n    loop(\'URL\', run, False)\nmain()\n'), ('HTTPHeaders', 'HTTP response headers', "import http.client\n\ndef norm_url(u):\n    return u if re.match('^https?://', u) else 'https://' + u\n\ndef request(u, method='GET', headers=None, body=None, timeout=20):\n    p = urllib.parse.urlsplit(norm_url(u))\n    C = http.client.HTTPSConnection if p.scheme == 'https' else http.client.HTTPConnection\n    c = C(p.hostname, p.port, timeout=timeout)\n    h = {'User-Agent': UA}\n    h.update(headers or {})\n    c.request(method, (p.path or '/') + ('?' + p.query if p.query else ''), body=body, headers=h)\n    r = c.getresponse()\n    data = r.read() if method != 'HEAD' else b''\n    c.close()\n    return (r, data)\n\ndef run(u):\n    r, d = request(u)\n    print(f'  {G}{BOLD}HTTP {r.status} {r.reason}{W}\\n')\n    for k, v in r.getheaders():\n        print(f'  {Y}{k}{W}: {v}')\n\ndef main():\n    banner(_t('HTTP response headers'))\n    loop('URL', run)\nmain()\n"), ('SecurityHeaders', 'Security headers check', 'import http.client\nWANT = {\'strict-transport-security\': \'HSTS\', \'content-security-policy\': \'CSP\', \'x-frame-options\': \'Clickjacking\', \'x-content-type-options\': \'MIME sniffing\', \'referrer-policy\': \'Referrer\', \'permissions-policy\': \'Permissions\'}\n\ndef run(s):\n    u = s if s.startswith(\'http\') else \'https://\' + s\n    req = urllib.request.Request(u, headers={\'User-Agent\': UA}, method=\'GET\')\n    with urllib.request.urlopen(req, timeout=20) as r:\n        h = {k.lower(): v for k, v in r.headers.items()}\n        kv(_t(\'Status\'), r.status)\n    score = 0\n    for k, lab in WANT.items():\n        has = k in h\n        score += has\n        print(f"  {(G + \'✔\' if has else R + \'✖\')} {lab:<14}{W} {short(h.get(k, \'missing\'), 70)}")\n    for k in (\'server\', \'x-powered-by\'):\n        if k in h:\n            print(f"  {Y}⚠ {k}{_t(\' reveals: \')}{h[k]}{W}")\n    grade = \'A\' if score >= 6 else \'B\' if score >= 4 else \'C\' if score >= 2 else \'F\'\n    kv(_t(\'Grade\'), grade, G if grade in \'AB\' else R)\n\ndef main():\n    banner(_t(\'Security headers check\'), \'\')\n    loop(\'URL\', run, False)\nmain()\n'), ('SSLCertInfo', 'SSL/TLS certificate details', 'def run(s):\n    h = re.sub(\'^https?://\', \'\', s).split(\'/\')[0]\n    ctx = ssl.create_default_context()\n    with socket.create_connection((h, 443), 10) as so, ctx.wrap_socket(so, server_hostname=h) as t:\n        c = t.getpeercert()\n        ver = t.version()\n        ciph = t.cipher()\n    sub = dict((x[0] for x in c[\'subject\']))\n    iss = dict((x[0] for x in c[\'issuer\']))\n    days = (ssl.cert_time_to_seconds(c[\'notAfter\']) - time.time()) / 86400\n    kv(_t(\'Common name\'), sub.get(\'commonName\'))\n    kv(_t(\'Issuer\'), f"{iss.get(\'organizationName\')} ({iss.get(\'commonName\')})")\n    kv(_t(\'Valid from\'), c[\'notBefore\'])\n    kv(_t(\'Valid until\'), c[\'notAfter\'])\n    kv(_t(\'Days left\'), f\'{days:.0f}\', G if days > 30 else R)\n    kv(_t(\'TLS version\'), ver)\n    kv(_t(\'Cipher\'), ciph[0])\n    kv(_t(\'Serial\'), c.get(\'serialNumber\'))\n    alt = [v for k, v in c.get(\'subjectAltName\', []) if k == \'DNS\']\n    kv(_t(\'Alt names\'), f\'{len(alt)}: \' + \', \'.join(alt[:12]))\n\ndef main():\n    banner(_t(\'SSL/TLS certificate details\'), \'\')\n    loop(\'Domain\', run, False)\nmain()\n'), ('TLSVersions', 'Supported TLS versions', 'def run(s):\n    host, _, port = re.sub(\'^https?://\', \'\', s).split(\'/\')[0].partition(\':\')\n    port = int(port or 443)\n    for name, v in ((\'TLS 1.0\', ssl.TLSVersion.TLSv1), (\'TLS 1.1\', ssl.TLSVersion.TLSv1_1), (\'TLS 1.2\', ssl.TLSVersion.TLSv1_2), (\'TLS 1.3\', ssl.TLSVersion.TLSv1_3)):\n        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)\n        ctx.check_hostname = False\n        ctx.verify_mode = ssl.CERT_NONE\n        try:\n            ctx.set_ciphers(\'ALL:@SECLEVEL=0\')\n        except Exception:\n            pass\n        ctx.minimum_version = v\n        ctx.maximum_version = v\n        try:\n            with socket.create_connection((host, port), 8) as so, ctx.wrap_socket(so, server_hostname=host) as t:\n                good = v >= ssl.TLSVersion.TLSv1_2\n                print(f"  {Y}{name}{W}  {(G if good else R)}{_t(\'supported\')}{W}  {t.cipher()[0]}" + (\'\' if good else f"  {R}{_t(\'(outdated!)\')}{W}"))\n        except Exception:\n            print(f"  {Y}{name}{W}  {C}{_t(\'not supported\')}{W}")\n    ctx = ssl.create_default_context()\n    ctx.set_alpn_protocols([\'h2\', \'http/1.1\'])\n    with socket.create_connection((host, port), 8) as so, ctx.wrap_socket(so, server_hostname=host) as t:\n        kv(\'HTTP/2 (ALPN)\', _t(\'yes\') if t.selected_alpn_protocol() == \'h2\' else _t(\'no\'))\n\ndef main():\n    banner(_t(\'Supported TLS versions\'), \'\')\n    loop(\'Host (domain[:port])\', run, False)\nmain()\n'), ('CertExpiryBatch', 'Certificate expiry checker (many domains)', 'def days(host):\n    ctx = ssl.create_default_context()\n    with socket.create_connection((host, 443), 10) as s, ctx.wrap_socket(s, server_hostname=host) as t:\n        c = t.getpeercert()\n    exp = ssl.cert_time_to_seconds(c[\'notAfter\'])\n    issuer = dict((x[0] for x in c[\'issuer\'])).get(\'organizationName\', \'?\')\n    return ((exp - time.time()) / 86400, c[\'notAfter\'], issuer)\n\ndef run(s):\n    for h in re.split(\'[\\\\s,]+\', s.strip()):\n        h = re.sub(\'^https?://\', \'\', h).split(\'/\')[0]\n        try:\n            d, when, iss = days(h)\n            col = G if d > 30 else Y if d > 7 else R\n            print(f"  {Y}{h:<32}{W} {col}{d:6.0f}{_t(\' days\')}{W}  {when}  {C}{iss}{W}")\n        except Exception as e:\n            print(f"  {Y}{h:<32}{W} {R}{_t(\'error: \')}{short(e, 60)}{W}")\n\ndef main():\n    banner(_t(\'Certificate expiry checker (many domains)\'), \'\')\n    loop(\'Domains separated by space/comma\', run, False)\nmain()\n'), ('HSTSPreload', 'HSTS preload status', 'URL = \'https://hstspreload.org/api/v2/status?domain={q}\'\nFIELDS = [(_t(\'Domain\'), \'name\'), (_t(\'Status\'), \'status\'), (_t(\'Include subdomains\'), \'include_subdomains\'), (_t(\'Bulk\'), \'bulk\')]\nITEMS = None\nITEM_FIELDS = []\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = "re.sub(r\'^https?://\', \'\', q).split(\'/\')[0].strip()"\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'HSTS preload status\'), \'\')\n    while True:\n        q = ask(_t(\'Domain\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'HSTSPreload\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('RedirectTracer', 'Redirect chain tracer', 'import http.client\n\ndef norm_url(u):\n    return u if re.match(\'^https?://\', u) else \'https://\' + u\n\ndef request(u, method=\'GET\', headers=None, body=None, timeout=20):\n    p = urllib.parse.urlsplit(norm_url(u))\n    C = http.client.HTTPSConnection if p.scheme == \'https\' else http.client.HTTPConnection\n    c = C(p.hostname, p.port, timeout=timeout)\n    h = {\'User-Agent\': UA}\n    h.update(headers or {})\n    c.request(method, (p.path or \'/\') + (\'?\' + p.query if p.query else \'\'), body=body, headers=h)\n    r = c.getresponse()\n    data = r.read() if method != \'HEAD\' else b\'\'\n    c.close()\n    return (r, data)\n\ndef run(u):\n    u = norm_url(u)\n    for hop in range(15):\n        t = time.time()\n        r, _ = request(u, \'GET\')\n        ms = (time.time() - t) * 1000\n        col = G if r.status < 300 else Y if r.status < 400 else R\n        print(f"  {R}{hop + 1:>2}.{W} {col}{r.status}{W} {ms:6.0f}{_t(\' ms  \')}{u}")\n        loc = r.getheader(\'Location\')\n        if r.status in (301, 302, 303, 307, 308) and loc:\n            u = urllib.parse.urljoin(u, loc)\n        else:\n            break\n\ndef main():\n    banner(_t(\'Redirect chain tracer\'), _t(\'Follow short links / redirects step by step\'))\n    loop(\'URL\', run)\nmain()\n'), ('HTTPTiming', 'HTTP timing breakdown', 'import http.client\n\ndef norm_url(u):\n    return u if re.match(\'^https?://\', u) else \'https://\' + u\n\ndef request(u, method=\'GET\', headers=None, body=None, timeout=20):\n    p = urllib.parse.urlsplit(norm_url(u))\n    C = http.client.HTTPSConnection if p.scheme == \'https\' else http.client.HTTPConnection\n    c = C(p.hostname, p.port, timeout=timeout)\n    h = {\'User-Agent\': UA}\n    h.update(headers or {})\n    c.request(method, (p.path or \'/\') + (\'?\' + p.query if p.query else \'\'), body=body, headers=h)\n    r = c.getresponse()\n    data = r.read() if method != \'HEAD\' else b\'\'\n    c.close()\n    return (r, data)\n\ndef run(u):\n    p = urllib.parse.urlsplit(norm_url(u))\n    port = p.port or (443 if p.scheme == \'https\' else 80)\n    t0 = time.time()\n    ip = socket.gethostbyname(p.hostname)\n    t1 = time.time()\n    s = socket.create_connection((ip, port), 15)\n    t2 = time.time()\n    if p.scheme == \'https\':\n        s = ssl.create_default_context().wrap_socket(s, server_hostname=p.hostname)\n    t3 = time.time()\n    s.sendall(f"GET {p.path or \'/\'} HTTP/1.1\\r\\nHost: {p.hostname}\\r\\nUser-Agent: {UA}\\r\\nConnection: close\\r\\n\\r\\n".encode())\n    first = s.recv(1)\n    t4 = time.time()\n    n = 1\n    while True:\n        b = s.recv(65536)\n        if not b:\n            break\n        n += len(b)\n    t5 = time.time()\n    s.close()\n    for lab, a, b in ((\'DNS lookup\', t0, t1), (\'TCP connect\', t1, t2), (\'TLS handshake\', t2, t3), (\'Time to first byte\', t3, t4), (\'Download\', t4, t5), (\'TOTAL\', t0, t5)):\n        ms = (b - a) * 1000\n        print(f"  {Y}{lab:<20}{W} {G}{ms:8.1f}{_t(\' ms\')}{W} {\'▇\' * min(50, int(ms / 20))}")\n    kv(_t(\'IP\'), ip)\n    kv(_t(\'Bytes\'), f\'{n:,}\')\n\ndef main():\n    banner(_t(\'HTTP timing breakdown\'), \'DNS • TCP • TLS • TTFB • download\')\n    loop(\'URL\', run)\nmain()\n'), ('HTTPMethodsCheck', 'HTTP methods check', "import http.client\n\ndef norm_url(u):\n    return u if re.match('^https?://', u) else 'https://' + u\n\ndef request(u, method='GET', headers=None, body=None, timeout=20):\n    p = urllib.parse.urlsplit(norm_url(u))\n    C = http.client.HTTPSConnection if p.scheme == 'https' else http.client.HTTPConnection\n    c = C(p.hostname, p.port, timeout=timeout)\n    h = {'User-Agent': UA}\n    h.update(headers or {})\n    c.request(method, (p.path or '/') + ('?' + p.query if p.query else ''), body=body, headers=h)\n    r = c.getresponse()\n    data = r.read() if method != 'HEAD' else b''\n    c.close()\n    return (r, data)\n\ndef run(u):\n    for m in ('GET', 'HEAD', 'OPTIONS', 'POST', 'PUT', 'DELETE', 'PATCH', 'TRACE'):\n        try:\n            r, _ = request(u, m, body=b'' if m in ('POST', 'PUT', 'PATCH') else None)\n            col = G if r.status < 300 else Y if r.status < 500 else R\n            extra = r.getheader('Allow') or ''\n            print(f'  {Y}{m:<8}{W} {col}{r.status} {r.reason}{W} {extra}')\n        except Exception as e:\n            print(f'  {Y}{m:<8}{W} {R}{short(e, 60)}{W}')\n    info(_t('TRACE / PUT / DELETE answering 2xx on a public site may be a misconfiguration'))\n\ndef main():\n    banner(_t('HTTP methods check'), _t('Audit your own web server'))\n    loop('URL', run)\nmain()\n"), ('CookieInspector', 'Cookie security inspector', 'import http.client\n\ndef norm_url(u):\n    return u if re.match(\'^https?://\', u) else \'https://\' + u\n\ndef request(u, method=\'GET\', headers=None, body=None, timeout=20):\n    p = urllib.parse.urlsplit(norm_url(u))\n    C = http.client.HTTPSConnection if p.scheme == \'https\' else http.client.HTTPConnection\n    c = C(p.hostname, p.port, timeout=timeout)\n    h = {\'User-Agent\': UA}\n    h.update(headers or {})\n    c.request(method, (p.path or \'/\') + (\'?\' + p.query if p.query else \'\'), body=body, headers=h)\n    r = c.getresponse()\n    data = r.read() if method != \'HEAD\' else b\'\'\n    c.close()\n    return (r, data)\n\ndef run(u):\n    r, _ = request(u)\n    cs = [v for k, v in r.getheaders() if k.lower() == \'set-cookie\']\n    if not cs:\n        info(_t(\'No cookies set on first response\'))\n        return\n    for c in cs:\n        name = c.split(\'=\', 1)[0]\n        low = c.lower()\n        flags = [(f, f.lower() in low) for f in (\'Secure\', \'HttpOnly\', \'SameSite\')]\n        print(f\'\\n  {BOLD}{name}{W}\')\n        for f, has in flags:\n            print(f"     {(G + \'✔\' if has else R + \'✖\')} {f}{W}")\n        m = re.search(\'expires=([^;]+)\', c, re.I) or re.search(\'max-age=(\\\\d+)\', c, re.I)\n        print(f"     {Y}{_t(\'Expiry\')}{W}: {(m.group(1) if m else _t(\'session\'))}")\n\ndef main():\n    banner(_t(\'Cookie security inspector\'))\n    loop(\'URL\', run)\nmain()\n'), ('CORSCheck', 'CORS configuration check', "import http.client\n\ndef norm_url(u):\n    return u if re.match('^https?://', u) else 'https://' + u\n\ndef request(u, method='GET', headers=None, body=None, timeout=20):\n    p = urllib.parse.urlsplit(norm_url(u))\n    C = http.client.HTTPSConnection if p.scheme == 'https' else http.client.HTTPConnection\n    c = C(p.hostname, p.port, timeout=timeout)\n    h = {'User-Agent': UA}\n    h.update(headers or {})\n    c.request(method, (p.path or '/') + ('?' + p.query if p.query else ''), body=body, headers=h)\n    r = c.getresponse()\n    data = r.read() if method != 'HEAD' else b''\n    c.close()\n    return (r, data)\n\ndef run(u):\n    origin = ask(_t('Test Origin [https://evil.example]')) or 'https://evil.example'\n    r, _ = request(u, 'GET', headers={'Origin': origin})\n    acao = r.getheader('Access-Control-Allow-Origin')\n    acc = r.getheader('Access-Control-Allow-Credentials')\n    kv('Allow-Origin', acao or '-')\n    kv('Allow-Credentials', acc or '-')\n    if acao == '*' and (acc or '').lower() == 'true':\n        err(_t('Wildcard + credentials (browsers block it, but config is wrong)'))\n    elif acao == origin:\n        err(_t('Reflects any Origin – review your CORS config')) if (acc or '').lower() == 'true' else info(_t('Origin reflected (no credentials)'))\n    else:\n        ok(_t('No permissive CORS for this origin'))\n\ndef main():\n    banner(_t('CORS configuration check'), _t('For your own APIs'))\n    loop('URL', run)\nmain()\n"), ('CDNDetect', 'CDN / hosting detector', "import http.client\n\ndef norm_url(u):\n    return u if re.match('^https?://', u) else 'https://' + u\n\ndef request(u, method='GET', headers=None, body=None, timeout=20):\n    p = urllib.parse.urlsplit(norm_url(u))\n    C = http.client.HTTPSConnection if p.scheme == 'https' else http.client.HTTPConnection\n    c = C(p.hostname, p.port, timeout=timeout)\n    h = {'User-Agent': UA}\n    h.update(headers or {})\n    c.request(method, (p.path or '/') + ('?' + p.query if p.query else ''), body=body, headers=h)\n    r = c.getresponse()\n    data = r.read() if method != 'HEAD' else b''\n    c.close()\n    return (r, data)\nSIG = {'cloudflare': 'Cloudflare', 'cf-ray': 'Cloudflare', 'x-amz-cf': 'Amazon CloudFront', 'akamai': 'Akamai', 'x-fastly': 'Fastly', 'fastly': 'Fastly', 'x-azure-ref': 'Azure Front Door', 'x-cdn': 'Generic CDN', 'bunny': 'BunnyCDN', 'x-sucuri': 'Sucuri', 'x-vercel': 'Vercel', 'netlify': 'Netlify', 'gws': 'Google', 'x-served-by': 'Varnish/Fastly'}\n\ndef run(u):\n    r, _ = request(u, 'HEAD')\n    blob = ' '.join((f'{k}: {v}' for k, v in r.getheaders())).lower()\n    hits = sorted({v for k, v in SIG.items() if k in blob})\n    kv(_t('Server'), r.getheader('Server') or '-')\n    kv(_t('CDN / host'), ', '.join(hits) or 'none detected', G if hits else Y)\n    kv(_t('Cache'), r.getheader('Cache-Control') or '-')\n    kv(_t('Age'), r.getheader('Age') or '-')\n\ndef main():\n    banner(_t('CDN / hosting detector'))\n    loop('URL', run)\nmain()\n"), ('RobotsTxt', 'robots.txt reader', "import http.client\n\ndef norm_url(u):\n    return u if re.match('^https?://', u) else 'https://' + u\n\ndef request(u, method='GET', headers=None, body=None, timeout=20):\n    p = urllib.parse.urlsplit(norm_url(u))\n    C = http.client.HTTPSConnection if p.scheme == 'https' else http.client.HTTPConnection\n    c = C(p.hostname, p.port, timeout=timeout)\n    h = {'User-Agent': UA}\n    h.update(headers or {})\n    c.request(method, (p.path or '/') + ('?' + p.query if p.query else ''), body=body, headers=h)\n    r = c.getresponse()\n    data = r.read() if method != 'HEAD' else b''\n    c.close()\n    return (r, data)\n\ndef run(u):\n    p = urllib.parse.urlsplit(norm_url(u))\n    t = fetch(f'{p.scheme}://{p.netloc}/robots.txt')\n    dis = [l for l in t.splitlines() if l.lower().startswith('disallow')]\n    maps = [l for l in t.splitlines() if l.lower().startswith('sitemap')]\n    print(t[:4000])\n    kv(_t('Disallow rules'), len(dis))\n    kv(_t('Sitemaps'), ', '.join((m.split(':', 1)[1].strip() for m in maps)) or '-')\n\ndef main():\n    banner(_t('robots.txt reader'))\n    loop('Website', run)\nmain()\n"), ('SitemapReader', 'Sitemap reader', 'import http.client\n\ndef norm_url(u):\n    return u if re.match(\'^https?://\', u) else \'https://\' + u\n\ndef request(u, method=\'GET\', headers=None, body=None, timeout=20):\n    p = urllib.parse.urlsplit(norm_url(u))\n    C = http.client.HTTPSConnection if p.scheme == \'https\' else http.client.HTTPConnection\n    c = C(p.hostname, p.port, timeout=timeout)\n    h = {\'User-Agent\': UA}\n    h.update(headers or {})\n    c.request(method, (p.path or \'/\') + (\'?\' + p.query if p.query else \'\'), body=body, headers=h)\n    r = c.getresponse()\n    data = r.read() if method != \'HEAD\' else b\'\'\n    c.close()\n    return (r, data)\n\ndef urls(u, depth=0):\n    x = fetch(u)\n    locs = re.findall(\'<loc>\\\\s*(.*?)\\\\s*</loc>\', x)\n    if \'<sitemapindex\' in x and depth < 2:\n        out = []\n        for l in locs[:20]:\n            try:\n                out += urls(l, depth + 1)\n            except Exception:\n                pass\n        return out\n    return locs\n\ndef run(u):\n    u = norm_url(u)\n    if not u.endswith(\'.xml\'):\n        u = u.rstrip(\'/\') + \'/sitemap.xml\'\n    L = urls(u)\n    ok(f"{len(L)}{_t(\' URLs\')}")\n    for l in L[:80]:\n        print(\'  \' + l)\n    if L and ask(_t(\'Save all to file? (y/N)\')).lower() == \'y\':\n        save(\'sitemap_\' + urllib.parse.urlsplit(u).netloc + \'.txt\', \'\\n\'.join(L))\n\ndef main():\n    banner(_t(\'Sitemap reader\'), _t(\'List every page a site publishes\'))\n    loop(\'Website or sitemap URL\', run)\nmain()\n'), ('SecurityTxt', 'security.txt finder', "import http.client\n\ndef norm_url(u):\n    return u if re.match('^https?://', u) else 'https://' + u\n\ndef request(u, method='GET', headers=None, body=None, timeout=20):\n    p = urllib.parse.urlsplit(norm_url(u))\n    C = http.client.HTTPSConnection if p.scheme == 'https' else http.client.HTTPConnection\n    c = C(p.hostname, p.port, timeout=timeout)\n    h = {'User-Agent': UA}\n    h.update(headers or {})\n    c.request(method, (p.path or '/') + ('?' + p.query if p.query else ''), body=body, headers=h)\n    r = c.getresponse()\n    data = r.read() if method != 'HEAD' else b''\n    c.close()\n    return (r, data)\n\ndef run(u):\n    p = urllib.parse.urlsplit(norm_url(u))\n    for path in ('/.well-known/security.txt', '/security.txt'):\n        try:\n            print(fetch(f'https://{p.netloc}{path}')[:3000])\n            return\n        except Exception:\n            pass\n    err(_t('No security.txt found'))\n\ndef main():\n    banner(_t('security.txt finder'), _t('How to report a vulnerability to a website'))\n    loop('Website', run)\nmain()\n"), ('SEOAudit', 'SEO quick audit', 'import http.client\n\ndef norm_url(u):\n    return u if re.match(\'^https?://\', u) else \'https://\' + u\n\ndef request(u, method=\'GET\', headers=None, body=None, timeout=20):\n    p = urllib.parse.urlsplit(norm_url(u))\n    C = http.client.HTTPSConnection if p.scheme == \'https\' else http.client.HTTPConnection\n    c = C(p.hostname, p.port, timeout=timeout)\n    h = {\'User-Agent\': UA}\n    h.update(headers or {})\n    c.request(method, (p.path or \'/\') + (\'?\' + p.query if p.query else \'\'), body=body, headers=h)\n    r = c.getresponse()\n    data = r.read() if method != \'HEAD\' else b\'\'\n    c.close()\n    return (r, data)\n\ndef run(u):\n    r, d = request(u)\n    h = d.decode(\'utf-8\', \'replace\')\n    g = lambda p: (re.search(p, h, re.I | re.S) or [None, None])[1]\n    title = g(\'<title[^>]*>(.*?)</title>\')\n    desc = g(\'<meta[^>]+name=["\\\\\\\']description["\\\\\\\'][^>]+content=["\\\\\\\'](.*?)["\\\\\\\']\')\n    kv(_t(\'Status\'), r.status)\n    kv(_t(\'Title\'), f"{short(title or \'MISSING\', 70)} ({len(title or \'\')}{_t(\' chars)\')}", G if title and 10 < len(title) < 65 else Y)\n    kv(_t(\'Meta description\'), f"{len(desc or \'\')}{_t(\' chars\')}", G if desc and 50 < len(desc) < 165 else Y)\n    kv(_t(\'H1 count\'), len(re.findall(\'<h1\', h, re.I)))\n    kv(_t(\'H2 count\'), len(re.findall(\'<h2\', h, re.I)))\n    imgs = re.findall(\'<img[^>]*>\', h, re.I)\n    kv(_t(\'Images without alt\'), f"{sum((1 for i in imgs if \'alt=\' not in i.lower()))} / {len(imgs)}")\n    kv(\'Canonical\', g(\'<link[^>]+rel=["\\\\\\\']canonical["\\\\\\\'][^>]+href=["\\\\\\\'](.*?)["\\\\\\\']\') or \'-\')\n    kv(_t(\'Viewport (mobile)\'), _t(\'yes\') if \'name="viewport"\' in h.lower() or "name=\'viewport\'" in h.lower() else _t(\'NO\'), G)\n    kv(_t(\'Open Graph tags\'), len(re.findall(\'property=["\\\\\\\']og:\', h)))\n    kv(_t(\'Lang attribute\'), g(\'<html[^>]+lang=[\\\\"\\\']([^\\\\"\\\']+)\') or \'-\')\n    kv(_t(\'Links\'), len(re.findall(\'<a\\\\s\', h, re.I)))\n    kv(_t(\'Page size\'), f\'{len(d) / 1024:.1f} KB\')\n    words = re.sub(\'<script.*?</script>|<style.*?</style>|<[^>]+>\', \' \', h, flags=re.S)\n    kv(_t(\'Word count\'), len(words.split()))\n\ndef main():\n    banner(_t(\'SEO quick audit\'))\n    loop(\'URL\', run)\nmain()\n'), ('BrokenLinkChecker', 'Broken link checker', 'import http.client\n\ndef norm_url(u):\n    return u if re.match(\'^https?://\', u) else \'https://\' + u\n\ndef request(u, method=\'GET\', headers=None, body=None, timeout=20):\n    p = urllib.parse.urlsplit(norm_url(u))\n    C = http.client.HTTPSConnection if p.scheme == \'https\' else http.client.HTTPConnection\n    c = C(p.hostname, p.port, timeout=timeout)\n    h = {\'User-Agent\': UA}\n    h.update(headers or {})\n    c.request(method, (p.path or \'/\') + (\'?\' + p.query if p.query else \'\'), body=body, headers=h)\n    r = c.getresponse()\n    data = r.read() if method != \'HEAD\' else b\'\'\n    c.close()\n    return (r, data)\n\ndef run(u):\n    u = norm_url(u)\n    h = fetch(u)\n    links = sorted({urllib.parse.urljoin(u, l) for l in re.findall(\'href=["\\\\\\\'](.*?)["\\\\\\\']\', h) if not l.startswith((\'#\', \'mailto:\', \'javascript:\', \'tel:\'))})\n    ok(f"{len(links)}{_t(\' links – checking (max 120)\')}")\n    bad = 0\n    for l in links[:120]:\n        try:\n            r, _ = request(l, \'HEAD\', timeout=10)\n            st = r.status\n        except Exception:\n            st = 0\n        if st == 0 or st >= 400:\n            bad += 1\n            print(f"  {R}{st or \'ERR\'}{W} {l}")\n    ok(f"{_t(\'Done. Broken: \')}{bad}")\n\ndef main():\n    banner(_t(\'Broken link checker\'))\n    loop(\'Page URL\', run)\nmain()\n'), ('PageWeight', 'Page weight analyzer', 'import http.client\n\ndef norm_url(u):\n    return u if re.match(\'^https?://\', u) else \'https://\' + u\n\ndef request(u, method=\'GET\', headers=None, body=None, timeout=20):\n    p = urllib.parse.urlsplit(norm_url(u))\n    C = http.client.HTTPSConnection if p.scheme == \'https\' else http.client.HTTPConnection\n    c = C(p.hostname, p.port, timeout=timeout)\n    h = {\'User-Agent\': UA}\n    h.update(headers or {})\n    c.request(method, (p.path or \'/\') + (\'?\' + p.query if p.query else \'\'), body=body, headers=h)\n    r = c.getresponse()\n    data = r.read() if method != \'HEAD\' else b\'\'\n    c.close()\n    return (r, data)\n\ndef run(u):\n    u = norm_url(u)\n    h = fetch(u)\n    res = set(re.findall(\'(?:src|href)=["\\\\\\\']([^"\\\\\\\']+\\\\.(?:js|css|png|jpe?g|gif|webp|svg|woff2?)(?:\\\\?[^"\\\\\\\']*)?)["\\\\\\\']\', h, re.I))\n    total = len(h.encode())\n    rows = []\n    for r_ in list(res)[:60]:\n        full = urllib.parse.urljoin(u, r_)\n        try:\n            n = len(fetch(full, raw=True, timeout=15))\n            total += n\n            rows.append((n, full))\n        except Exception:\n            pass\n    for n, f in sorted(rows, reverse=True)[:20]:\n        print(f\'  {G}{n / 1024:8.1f} KB{W}  {short(f, 80)}\')\n    kv(\'HTML\', f\'{len(h.encode()) / 1024:.1f} KB\')\n    kv(_t(\'Total (approx)\'), f\'{total / 1024 / 1024:.2f} MB\')\n    kv(_t(\'Resources\'), len(res))\n\ndef main():\n    banner(_t(\'Page weight analyzer\'), _t(\'Find what makes a page heavy\'))\n    loop(\'URL\', run)\nmain()\n'), ('UptimeMonitor', 'Uptime monitor', 'import http.client\n\ndef norm_url(u):\n    return u if re.match(\'^https?://\', u) else \'https://\' + u\n\ndef request(u, method=\'GET\', headers=None, body=None, timeout=20):\n    p = urllib.parse.urlsplit(norm_url(u))\n    C = http.client.HTTPSConnection if p.scheme == \'https\' else http.client.HTTPConnection\n    c = C(p.hostname, p.port, timeout=timeout)\n    h = {\'User-Agent\': UA}\n    h.update(headers or {})\n    c.request(method, (p.path or \'/\') + (\'?\' + p.query if p.query else \'\'), body=body, headers=h)\n    r = c.getresponse()\n    data = r.read() if method != \'HEAD\' else b\'\'\n    c.close()\n    return (r, data)\n\ndef run(s):\n    urls = [norm_url(x) for x in re.split(\'[\\\\s,]+\', s.strip())]\n    every = int(num(_t(\'Check every N seconds\'), 30))\n    info(_t(\'Ctrl+C to stop\'))\n    try:\n        while True:\n            line = time.strftime(\'%H:%M:%S \')\n            for u in urls:\n                t = time.time()\n                try:\n                    r, _ = request(u, \'HEAD\', timeout=10)\n                    st = r.status\n                except Exception:\n                    st = 0\n                ms = (time.time() - t) * 1000\n                line += f" {(G if 0 < st < 400 else R)}{(\'UP\' if 0 < st < 400 else \'DOWN\')}{W} {urllib.parse.urlsplit(u).netloc} {ms:.0f}ms |"\n                if not 0 < st < 400:\n                    print(\'\\x07\', end=\'\')\n            print(line)\n            time.sleep(every)\n    except KeyboardInterrupt:\n        print()\n\ndef main():\n    banner(_t(\'Uptime monitor\'), _t(\'Watch websites and beep when one goes down\'))\n    loop(\'URLs (space separated)\', run)\nmain()\n')]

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
