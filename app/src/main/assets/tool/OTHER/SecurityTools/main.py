#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - SecurityTools
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "2FA code generator (TOTP)": "مولّد رموز التحقق الثنائي (TOTP)", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Base32 secret from the QR/setup page": "المفتاح السري Base32 من صفحة الإعداد / QR", "Caesar": "قيصر", "Caesar shift (Enter = show all 25)": "إزاحة قيصر (Enter = اعرض الـ 25 كلها)", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "Classic ciphers (Caesar, ROT13, Atbash, Vigenère)": "تشفيرات كلاسيكية (قيصر، ROT13، أتباش، فيجنير)", "Ctrl+C to stop": "Ctrl+C للإيقاف", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Entropy": "العشوائية", "Exit": "خروج", "Expired": "منتهي", "Fetching": "جاري جلب", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "HMAC generator / verifier": "مولّد / مدقق HMAC", "Hash text (all algorithms)": "hash للنص (كل الخوارزميات)", "Header": "الترويسة", "How many (Enter = 5)": "كم واحد (Enter = 5)", "Instagram:": "انستقرام:", "JWT token": "توكن JWT", "JWT token decoder": "فك توكن JWT", "Length": "الطول", "Memorable passphrase generator": "مولّد عبارة سر سهلة الحفظ", "Message": "الرسالة", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "Password (stays on this phone)": "كلمة السر (تبقى في جوالك)", "Password strength checker (offline)": "فاحص قوة كلمة السر (بدون نت)", "Payload": "البيانات", "Press Enter": "اضغط Enter", "Rating": "التقييم", "STRONG": "قوية", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Secret key": "المفتاح السري", "Signature is NOT verified (decode only)": "التوقيع مو متحقق منه (فك بس)", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram:": "تيليجرام:", "Text": "النص", "UUID / random token generator": "مولّد UUID / رموز عشوائية", "Units:": "الوحدات:", "VERY WEAK": "ضعيفة جداً", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "Vigenère decrypt": "فك تشفير فيجنير", "Vigenère encrypt": "تشفير فيجنير", "Vigenère key (Enter = skip)": "مفتاح فيجنير (Enter = تخطي)", "Words per passphrase (Enter = 5)": "كلمات لكل عبارة (Enter = 5)", "YES": "نعم", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "bits": "بت", "days": "يوم", "file": "الملف", "folder": "المجلد", "good": "جيدة", "logo image (PNG)": "صورة الشعار (PNG)", "min": "دقيقة", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "music (optional)": "الموسيقى (اختياري)", "no": "لا", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "result(s)": "نتيجة", "subtitle": "ترجمة", "tools  •  type a number": "أداة  •  اكتب رقم", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "weak": "ضعيفة", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'Security & passwords  |  الأمان وكلمات السر'
SUBS = [('PasswordStrength', 'Password strength checker (offline)', 'COMMON = {\'123456\', \'password\', \'123456789\', \'qwerty\', \'12345678\', \'111111\', \'1234567\', \'iloveyou\', \'admin\', \'welcome\', \'abc123\', \'000000\', \'password1\', \'qwerty123\', \'1q2w3e4r\'}\n\ndef run(p):\n    pool = (26 if re.search(\'[a-z]\', p) else 0) + (26 if re.search(\'[A-Z]\', p) else 0) + (10 if re.search(\'[0-9]\', p) else 0) + (33 if re.search(\'[^\\\\w]\', p) else 0) + (40 if re.search(\'[^\\\\x00-\\\\x7f]\', p) else 0)\n    bits = len(p) * math.log2(pool) if pool else 0\n    if p.lower() in COMMON or re.fullmatch(\'(.)\\\\1+\', p):\n        bits = min(bits, 5)\n    secs = 2 ** bits / 10000000000.0\n    kv(_t(\'Length\'), len(p))\n    kv(_t(\'Entropy\'), f"{bits:.0f}{_t(\' bits\')}")\n    for lab, s in ((\'Crack time (fast GPU rig)\', secs),):\n        t = \'instantly\' if s < 1 else f\'{s / 60:.0f} min\' if s < 3600 else f\'{s / 3600:.0f} hours\' if s < 86400 else f\'{s / 86400:.0f} days\' if s < 31500000.0 else f\'{s / 31500000.0:,.0f} years\'\n        kv(lab, t, G if bits > 70 else Y if bits > 50 else R)\n    kv(_t(\'Rating\'), _t(\'STRONG\') if bits > 75 else _t(\'good\') if bits > 60 else _t(\'weak\') if bits > 40 else _t(\'VERY WEAK\'), G if bits > 60 else R)\n\ndef main():\n    banner(_t(\'Password strength checker (offline)\'), \'\')\n    loop(\'Password (stays on this phone)\', run, False)\nmain()\n'), ('PassphraseGenerator', 'Memorable passphrase generator', 'import secrets\nWL = \'acid acorn actor adopt agent alarm album alert alien alpha amber angle apple april arena armor arrow atlas audio aunt autumn avoid awake badge baker bamboo banjo barrel basil beach beard berry bison blade blank blaze bloom board bonus boost brave bread brick bridge brisk broom brush bucket buddy bugle cabin cactus camel candy canoe canyon carbon cargo carpet castle cedar chalk charm cheese cherry chess chief chili cider cinema circle citrus civic clamp clay cliff clock cloud clover coast cobra cocoa comet coral cotton couch cougar crane crisp crown crystal cube cupid curry cycle daisy dance delta denim desert diesel dingo dolphin donut dragon drift drum eagle earth eclipse elbow ember emerald engine epoch fable falcon fancy feather fiber field fiesta flame flute focus forest fossil fox frost fudge galaxy garden garlic gecko giant ginger glacier globe gold gorilla grape gravel guitar hammer harbor hazel helmet hero honey hornet humble igloo indigo iron island ivory jacket jade jaguar jelly jungle kayak kernel kettle kiwi koala ladder lagoon lemon lily lion lizard lotus lunar magnet mango maple marble meadow melon meteor mint mirror monkey mosaic motor muffin nectar needle neon noble nugget oasis ocean olive omega onion orbit orchid otter oyster panda paper parrot pepper piano pickle pilot pixel planet plum polar pony puzzle quartz quest rabbit radar radio raven reef rhino ribbon river robot rocket ruby saddle salmon sapphire satin scout shadow shark silver sketch slate snake solar sonic spice spider spring squid stone storm sugar summit sunset swan tango tiger toast topaz torch tower tulip turtle ultra umbrella unicorn valley velvet violet volcano waffle walnut wave whale willow wizard wolf yacht yogurt zebra zenith\'.split()\n\ndef run(s):\n    n = int(s or 5)\n    for _ in range(6):\n        w = [secrets.choice(WL) for _ in range(n)]\n        print(f"  {G}{\'-\'.join(w)}{W}  {C}{\'-\'.join((x.capitalize() for x in w))}{secrets.randbelow(100)}{W}")\n    kv(_t(\'Entropy\'), f"{n * math.log2(len(WL)):.0f}{_t(\' bits\')}")\n\ndef main():\n    banner(_t(\'Memorable passphrase generator\'), \'\')\n    loop(\'Words per passphrase (Enter = 5)\', run, True)\nmain()\n'), ('TOTPGenerator', '2FA code generator (TOTP)', 'import hmac, struct\n\ndef totp(secret, t=None, step=30, digits=6):\n    key = base64.b32decode(secret.upper().replace(\' \', \'\') + \'=\' * (-len(secret.replace(\' \', \'\')) % 8))\n    c = int((t or time.time()) // step)\n    h = hmac.new(key, struct.pack(\'>Q\', c), \'sha1\').digest()\n    o = h[-1] & 15\n    return str((struct.unpack(\'>I\', h[o:o + 4])[0] & 2147483647) % 10 ** digits).zfill(digits)\n\ndef run(s):\n    info(_t(\'Ctrl+C to stop\'))\n    try:\n        while True:\n            left = 30 - int(time.time()) % 30\n            print(f"\\r  {G}{BOLD}{totp(s)}{W}   {Y}{left:>2}s{W} {\'▇\' * left}{\' \' * (30 - left)}", end=\'\', flush=True)\n            time.sleep(1)\n    except KeyboardInterrupt:\n        print()\n\ndef main():\n    banner(_t(\'2FA code generator (TOTP)\'), \'\')\n    loop(\'Base32 secret from the QR/setup page\', run, False)\nmain()\n'), ('TextHasher', 'Hash text (all algorithms)', "import zlib\n\ndef run(s):\n    b = s.encode()\n    for a in ('md5', 'sha1', 'sha224', 'sha256', 'sha384', 'sha512', 'sha3_256', 'sha3_512', 'blake2b', 'blake2s'):\n        kv(a, hashlib.new(a, b).hexdigest())\n    kv('crc32', f'{zlib.crc32(b):08x}')\n    kv('adler32', f'{zlib.adler32(b):08x}')\n\ndef main():\n    banner(_t('Hash text (all algorithms)'), '')\n    loop('Text', run, False)\nmain()\n"), ('HMACGenerator', 'HMAC generator / verifier', "import hmac\n\ndef run(s):\n    k = ask(_t('Secret key')).encode()\n    for a in ('sha256', 'sha512', 'sha1', 'md5'):\n        kv('HMAC-' + a.upper(), hmac.new(k, s.encode(), a).hexdigest())\n\ndef main():\n    banner(_t('HMAC generator / verifier'), '')\n    loop('Message', run, False)\nmain()\n"), ('UUIDGenerator', 'UUID / random token generator', "import uuid, secrets\n\ndef run(s):\n    n = int(s or 5)\n    for _ in range(n):\n        print(f'  {G}{uuid.uuid4()}{W}   {C}{secrets.token_urlsafe(16)}{W}   {Y}{secrets.token_hex(16)}{W}')\n\ndef main():\n    banner(_t('UUID / random token generator'), '')\n    loop('How many (Enter = 5)', run, True)\nmain()\n"), ('JWTDecoder', 'JWT token decoder', 'def b64(x):\n    return base64.urlsafe_b64decode(x + \'=\' * (-len(x) % 4))\n\ndef run(s):\n    p = s.strip().split(\'.\')\n    h, b = (json.loads(b64(p[0])), json.loads(b64(p[1])))\n    print(f"  {BOLD}{_t(\'Header\')}{W}")\n    [kv(k, v) for k, v in h.items()]\n    print(f"  {BOLD}{_t(\'Payload\')}{W}")\n    for k, v in b.items():\n        if k in (\'exp\', \'iat\', \'nbf\') and isinstance(v, (int, float)):\n            v = f"{v}  ({time.strftime(\'%Y-%m-%d %H:%M:%S\', time.localtime(v))})"\n        kv(k, v)\n    if \'exp\' in b:\n        kv(_t(\'Expired\'), _t(\'YES\') if b[\'exp\'] < time.time() else _t(\'no\'), R if b[\'exp\'] < time.time() else G)\n    info(_t(\'Signature is NOT verified (decode only)\'))\n\ndef main():\n    banner(_t(\'JWT token decoder\'), \'\')\n    loop(\'JWT token\', run, False)\nmain()\n'), ('ClassicCiphers', 'Classic ciphers (Caesar, ROT13, Atbash, Vigenère)', 'def caesar(t, k):\n    return \'\'.join((chr((ord(c) - b + k) % 26 + b) if c.isalpha() and c.isascii() else c for c in t for b in [65 if c.isupper() else 97]))\n\ndef vig(t, key, d=1):\n    out, i = (\'\', 0)\n    for c in t:\n        if c.isascii() and c.isalpha():\n            b = 65 if c.isupper() else 97\n            out += chr((ord(c) - b + d * (ord(key[i % len(key)].lower()) - 97)) % 26 + b)\n            i += 1\n        else:\n            out += c\n    return out\n\ndef run(s):\n    kv(\'ROT13\', caesar(s, 13))\n    kv(\'Atbash\', \'\'.join((chr(155 - ord(c)) if c.isupper() and c.isascii() else chr(219 - ord(c)) if c.islower() and c.isascii() else c for c in s)))\n    k = ask(_t(\'Caesar shift (Enter = show all 25)\'))\n    if k:\n        kv(f"{_t(\'Caesar \')}{k}", caesar(s, int(k)))\n    else:\n        for i in range(1, 26):\n            print(f\'  {Y}{i:>2}{W} {caesar(s, i)}\')\n    key = ask(_t(\'Vigenère key (Enter = skip)\'))\n    if key:\n        kv(_t(\'Vigenère encrypt\'), vig(s, key))\n        kv(_t(\'Vigenère decrypt\'), vig(s, key, -1))\n\ndef main():\n    banner(_t(\'Classic ciphers (Caesar, ROT13, Atbash, Vigenère)\'), \'\')\n    loop(\'Text\', run, False)\nmain()\n')]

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
