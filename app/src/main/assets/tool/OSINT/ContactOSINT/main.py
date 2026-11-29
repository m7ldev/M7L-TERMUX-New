#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - ContactOSINT
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", ") – possible spoofing": ") – احتمال تزوير", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Answer": "الجواب", "Breaches of this domain": "تسريبات هذا الدومين", "Calling code → country": "رمز الاتصال ← الدولة", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Carrier": "شركة الاتصالات", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "Code": "الرمز", "Country": "الدولة", "Country, carrier, line type (offline)": "الدولة، المشغل، نوع الخط (بدون نت)", "Date": "التاريخ", "Delivery path (oldest first)": "مسار التوصيل (الأقدم أول)", "Disposable": "مؤقت", "Disposable / temporary email domain": "دومين إيميل مؤقت", "Domain": "الدومين", "Domain accepts mail:": "الدومين يستقبل إيميلات:", "Email": "الإيميل", "Email ('exit' to quit)": "الإيميل ('exit' للخروج)", "Email Check": "فحص الإيميل", "Email address": "عنوان الإيميل", "Email address check (provider, MX, Gravatar, disposable)": "فحص عنوان إيميل (المزوّد، MX، Gravatar، مؤقت)", "Email header analyzer": "محلل ترويسات الإيميل", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Exit": "خروج", "Fetching": "جاري جلب", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Format looks valid": "الصيغة شكلها صحيحة", "Format, mail server (MX) and disposable-domain check": "فحص الصيغة وسيرفر الإيميل (MX) والدومين المؤقت", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "Found in": "موجود في", "Free public service, only breach names are shown – never passwords": "خدمة عامة مجانية، تعرض أسماء التسريبات بس – أبداً ما تعرض كلمات سر", "From": "من", "From domain (": "دومين المرسل (", "ID": "المعرّف", "IPs:": "العناوين:", "Instagram:": "انستقرام:", "International": "دولي", "Invalid email format": "صيغة الإيميل غير صحيحة", "Invalid format": "صيغة غير صحيحة", "Invalid number:": "رقم غير صالح:", "Leaked data": "البيانات المسرّبة", "Local part": "الجزء المحلي", "Mail hosted by": "الإيميل مستضاف عند", "Mail server": "سيرفر الإيميل", "Mobile": "جوال", "NO": "لا", "NONE – can't receive mail": "لا شي – ما يستقبل إيميلات", "Name": "الاسم", "No mail server (MX) found for this domain": "ما لقيت سيرفر إيميل (MX) لهذا الدومين", "Not found in known breaches": "مو موجود في التسريبات المعروفة", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "Number with country code (e.g. +968 9xxxxxxx)": "الرقم مع رمز الدولة (مثل +968 9xxxxxxx)", "Number with country code, e.g. +96891234567 ('exit' to quit)": "الرقم مع رمز الدولة، مثل +96891234567 ('exit' للخروج)", "Paste headers, then type END on its own line": "ألصق الترويسات، وبعدين اكتب END في سطر لحاله", "Phone Number Info": "معلومات رقم الهاتف", "Phone number: format & quick links (WhatsApp, Telegram)": "رقم الهاتف: الصيغة وروابط سريعة (واتساب، تيليجرام)", "Press Enter": "اضغط Enter", "Provider": "المزوّد", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Status": "الحالة", "Subject": "الموضوع", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram:": "تيليجرام:", "Timezone": "المنطقة الزمنية", "Type": "النوع", "Units:": "الوحدات:", "Unknown": "غير معروف", "Valid": "صالح", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "Was this email in a data breach? (XposedOrNot)": "هل الإيميل هذا في تسريب بيانات؟ (XposedOrNot)", "add the country code": "أضف رمز الدولة", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "breach(es)": "تسريب", "custom / company domain": "دومين خاص / شركة", "file": "الملف", "folder": "المجلد", "logo image (PNG)": "صورة الشعار (PNG)", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "music (optional)": "الموسيقى (اختياري)", "no public profile": "ما فيه حساب عام", "none": "لا شي", "other": "ثاني", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "result(s)": "نتيجة", "subtitle": "ترجمة", "tools  •  type a number": "أداة  •  اكتب رقم", "unknown": "غير معروف", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'Phone & email OSINT  |  الأرقام والإيميلات'
SUBS = [('PhoneInfo', 'Phone Number Info', 'import phonenumbers\nfrom phonenumbers import carrier, geocoder, timezone\n\ndef main():\n    banner(_t(\'Phone Number Info\'), _t(\'Country, carrier, line type (offline)\'))\n    while True:\n        n = ask(_t("Number with country code, e.g. +96891234567 (\'exit\' to quit)"))\n        if n.lower() in (\'exit\', \'q\'):\n            break\n        try:\n            p = phonenumbers.parse(n, None)\n        except Exception as e:\n            err(f"{_t(\'Invalid number: \')}{e}")\n            continue\n        types = {0: \'Fixed line\', 1: \'Mobile\', 2: \'Fixed or mobile\', 3: \'Toll free\', 4: \'Premium\', 6: \'VoIP\', 7: \'Personal\', 10: \'Unknown\'}\n        print()\n        print(f"  {Y}{_t(\'Valid\')}{W}        {phonenumbers.is_valid_number(p)}")\n        print(f"  {Y}{_t(\'International\')}{W} {phonenumbers.format_number(p, phonenumbers.PhoneNumberFormat.INTERNATIONAL)}")\n        print(f"  {Y}{_t(\'Country\')}{W}      {geocoder.description_for_number(p, \'en\')} (+{p.country_code})")\n        print(f"  {Y}{_t(\'Carrier\')}{W}      {carrier.name_for_number(p, \'en\') or \'-\'}")\n        print(f"  {Y}{_t(\'Type\')}{W}         {types.get(phonenumbers.number_type(p), \'Unknown\')}")\n        print(f"  {Y}{_t(\'Timezone\')}{W}     {\', \'.join(timezone.time_zones_for_number(p))}")\n        print()\nmain()\n'), ('PhoneLinks', 'Phone number: format & quick links (WhatsApp, Telegram)', "CC = {'968': 'Oman', '971': 'UAE', '966': 'Saudi Arabia', '965': 'Kuwait', '974': 'Qatar', '973': 'Bahrain', '962': 'Jordan', '20': 'Egypt', '964': 'Iraq', '963': 'Syria', '961': 'Lebanon', '967': 'Yemen', '212': 'Morocco', '213': 'Algeria', '216': 'Tunisia', '218': 'Libya', '249': 'Sudan', '90': 'Turkey', '98': 'Iran', '92': 'Pakistan', '91': 'India', '880': 'Bangladesh', '63': 'Philippines', '62': 'Indonesia', '1': 'USA/Canada', '44': 'UK', '49': 'Germany', '33': 'France', '7': 'Russia', '86': 'China'}\n\ndef run(s):\n    d = re.sub('\\\\D', '', s)\n    cc = next((c for c in sorted(CC, key=len, reverse=True) if d.startswith(c)), None)\n    kv(_t('International'), '+' + d)\n    kv(_t('Country'), CC.get(cc, 'unknown') if cc else _t('add the country code'))\n    if cc:\n        kv(_t('Local part'), d[len(cc):])\n    for n, u in (('WhatsApp chat', f'https://wa.me/{d}'), ('Telegram', f'https://t.me/+{d}'), ('Google', f'https://www.google.com/search?q=%22%2B{d}%22'), ('Sync.me', f'https://sync.me/search/?number={d}')):\n        print(f'  {Y}{n:<14}{W} {C}{u}{W}')\n\ndef main():\n    banner(_t('Phone number: format & quick links (WhatsApp, Telegram)'), '')\n    loop('Number with country code (e.g. +968 9xxxxxxx)', run, False)\nmain()\n"), ('PhoneCountryCodes', 'Calling code → country', 'COLS = [\'Code\', \'Country\', \'الدولة\', \'ISO\']\nROWS = [[\'+968\', \'Oman\', \'عُمان\', \'OM\'], [\'+971\', \'United Arab Emirates\', \'الإمارات\', \'AE\'], [\'+966\', \'Saudi Arabia\', \'السعودية\', \'SA\'], [\'+974\', \'Qatar\', \'قطر\', \'QA\'], [\'+973\', \'Bahrain\', \'البحرين\', \'BH\'], [\'+965\', \'Kuwait\', \'الكويت\', \'KW\'], [\'+967\', \'Yemen\', \'اليمن\', \'YE\'], [\'+964\', \'Iraq\', \'العراق\', \'IQ\'], [\'+962\', \'Jordan\', \'الأردن\', \'JO\'], [\'+963\', \'Syria\', \'سوريا\', \'SY\'], [\'+961\', \'Lebanon\', \'لبنان\', \'LB\'], [\'+970\', \'Palestine\', \'فلسطين\', \'PS\'], [\'+20\', \'Egypt\', \'مصر\', \'EG\'], [\'+249\', \'Sudan\', \'السودان\', \'SD\'], [\'+211\', \'South Sudan\', \'جنوب السودان\', \'SS\'], [\'+218\', \'Libya\', \'ليبيا\', \'LY\'], [\'+216\', \'Tunisia\', \'تونس\', \'TN\'], [\'+213\', \'Algeria\', \'الجزائر\', \'DZ\'], [\'+212\', \'Morocco\', \'المغرب\', \'MA\'], [\'+222\', \'Mauritania\', \'موريتانيا\', \'MR\'], [\'+252\', \'Somalia\', \'الصومال\', \'SO\'], [\'+253\', \'Djibouti\', \'جيبوتي\', \'DJ\'], [\'+269\', \'Comoros\', \'جزر القمر\', \'KM\'], [\'+98\', \'Iran\', \'إيران\', \'IR\'], [\'+90\', \'Turkey\', \'تركيا\', \'TR\'], [\'+972\', \'Israel\', \'إسرائيل\', \'IL\'], [\'+357\', \'Cyprus\', \'قبرص\', \'CY\'], [\'+93\', \'Afghanistan\', \'أفغانستان\', \'AF\'], [\'+92\', \'Pakistan\', \'باكستان\', \'PK\'], [\'+91\', \'India\', \'الهند\', \'IN\'], [\'+880\', \'Bangladesh\', \'بنغلاديش\', \'BD\'], [\'+94\', \'Sri Lanka\', \'سريلانكا\', \'LK\'], [\'+977\', \'Nepal\', \'نيبال\', \'NP\'], [\'+975\', \'Bhutan\', \'بوتان\', \'BT\'], [\'+960\', \'Maldives\', \'جزر المالديف\', \'MV\'], [\'+86\', \'China\', \'الصين\', \'CN\'], [\'+852\', \'Hong Kong\', \'هونغ كونغ\', \'HK\'], [\'+853\', \'Macau\', \'ماكاو\', \'MO\'], [\'+886\', \'Taiwan\', \'تايوان\', \'TW\'], [\'+81\', \'Japan\', \'اليابان\', \'JP\'], [\'+82\', \'South Korea\', \'كوريا الجنوبية\', \'KR\'], [\'+850\', \'North Korea\', \'كوريا الشمالية\', \'KP\'], [\'+976\', \'Mongolia\', \'منغوليا\', \'MN\'], [\'+84\', \'Vietnam\', \'فيتنام\', \'VN\'], [\'+856\', \'Laos\', \'لاوس\', \'LA\'], [\'+855\', \'Cambodia\', \'كمبوديا\', \'KH\'], [\'+66\', \'Thailand\', \'تايلاند\', \'TH\'], [\'+95\', \'Myanmar\', \'ميانمار\', \'MM\'], [\'+60\', \'Malaysia\', \'ماليزيا\', \'MY\'], [\'+65\', \'Singapore\', \'سنغافورة\', \'SG\'], [\'+62\', \'Indonesia\', \'إندونيسيا\', \'ID\'], [\'+673\', \'Brunei\', \'بروناي\', \'BN\'], [\'+63\', \'Philippines\', \'الفلبين\', \'PH\'], [\'+670\', \'Timor-Leste\', \'تيمور الشرقية\', \'TL\'], [\'+7\', \'Russia / Kazakhstan\', \'روسيا / كازاخستان\', \'RU\'], [\'+998\', \'Uzbekistan\', \'أوزبكستان\', \'UZ\'], [\'+992\', \'Tajikistan\', \'طاجيكستان\', \'TJ\'], [\'+993\', \'Turkmenistan\', \'تركمانستان\', \'TM\'], [\'+996\', \'Kyrgyzstan\', \'قيرغيزستان\', \'KG\'], [\'+994\', \'Azerbaijan\', \'أذربيجان\', \'AZ\'], [\'+995\', \'Georgia\', \'جورجيا\', \'GE\'], [\'+374\', \'Armenia\', \'أرمينيا\', \'AM\'], [\'+380\', \'Ukraine\', \'أوكرانيا\', \'UA\'], [\'+375\', \'Belarus\', \'بيلاروسيا\', \'BY\'], [\'+373\', \'Moldova\', \'مولدوفا\', \'MD\'], [\'+44\', \'United Kingdom\', \'المملكة المتحدة\', \'GB\'], [\'+353\', \'Ireland\', \'أيرلندا\', \'IE\'], [\'+33\', \'France\', \'فرنسا\', \'FR\'], [\'+49\', \'Germany\', \'ألمانيا\', \'DE\'], [\'+39\', \'Italy\', \'إيطاليا\', \'IT\'], [\'+34\', \'Spain\', \'إسبانيا\', \'ES\'], [\'+351\', \'Portugal\', \'البرتغال\', \'PT\'], [\'+31\', \'Netherlands\', \'هولندا\', \'NL\'], [\'+32\', \'Belgium\', \'بلجيكا\', \'BE\'], [\'+352\', \'Luxembourg\', \'لوكسمبورغ\', \'LU\'], [\'+41\', \'Switzerland\', \'سويسرا\', \'CH\'], [\'+43\', \'Austria\', \'النمسا\', \'AT\'], [\'+423\', \'Liechtenstein\', \'ليختنشتاين\', \'LI\'], [\'+377\', \'Monaco\', \'موناكو\', \'MC\'], [\'+378\', \'San Marino\', \'سان مارينو\', \'SM\'], [\'+379\', \'Vatican\', \'الفاتيكان\', \'VA\'], [\'+376\', \'Andorra\', \'أندورا\', \'AD\'], [\'+356\', \'Malta\', \'مالطا\', \'MT\'], [\'+30\', \'Greece\', \'اليونان\', \'GR\'], [\'+45\', \'Denmark\', \'الدنمارك\', \'DK\'], [\'+46\', \'Sweden\', \'السويد\', \'SE\'], [\'+47\', \'Norway\', \'النرويج\', \'NO\'], [\'+358\', \'Finland\', \'فنلندا\', \'FI\'], [\'+354\', \'Iceland\', \'آيسلندا\', \'IS\'], [\'+48\', \'Poland\', \'بولندا\', \'PL\'], [\'+420\', \'Czechia\', \'التشيك\', \'CZ\'], [\'+421\', \'Slovakia\', \'سلوفاكيا\', \'SK\'], [\'+36\', \'Hungary\', \'المجر\', \'HU\'], [\'+40\', \'Romania\', \'رومانيا\', \'RO\'], [\'+359\', \'Bulgaria\', \'بلغاريا\', \'BG\'], [\'+381\', \'Serbia\', \'صربيا\', \'RS\'], [\'+385\', \'Croatia\', \'كرواتيا\', \'HR\'], [\'+386\', \'Slovenia\', \'سلوفينيا\', \'SI\'], [\'+387\', \'Bosnia and Herzegovina\', \'البوسنة والهرسك\', \'BA\'], [\'+382\', \'Montenegro\', \'الجبل الأسود\', \'ME\'], [\'+389\', \'North Macedonia\', \'مقدونيا الشمالية\', \'MK\'], [\'+355\', \'Albania\', \'ألبانيا\', \'AL\'], [\'+383\', \'Kosovo\', \'كوسوفو\', \'XK\'], [\'+370\', \'Lithuania\', \'ليتوانيا\', \'LT\'], [\'+371\', \'Latvia\', \'لاتفيا\', \'LV\'], [\'+372\', \'Estonia\', \'إستونيا\', \'EE\'], [\'+1\', \'USA / Canada\', \'أمريكا / كندا\', \'US\'], [\'+52\', \'Mexico\', \'المكسيك\', \'MX\'], [\'+502\', \'Guatemala\', \'غواتيمالا\', \'GT\'], [\'+503\', \'El Salvador\', \'السلفادور\', \'SV\'], [\'+504\', \'Honduras\', \'هندوراس\', \'HN\'], [\'+505\', \'Nicaragua\', \'نيكاراغوا\', \'NI\'], [\'+506\', \'Costa Rica\', \'كوستاريكا\', \'CR\'], [\'+507\', \'Panama\', \'بنما\', \'PA\'], [\'+501\', \'Belize\', \'بليز\', \'BZ\'], [\'+53\', \'Cuba\', \'كوبا\', \'CU\'], [\'+509\', \'Haiti\', \'هايتي\', \'HT\'], [\'+1-809\', \'Dominican Republic\', \'جمهورية الدومينيكان\', \'DO\'], [\'+1-876\', \'Jamaica\', \'جامايكا\', \'JM\'], [\'+1-868\', \'Trinidad and Tobago\', \'ترينيداد وتوباغو\', \'TT\'], [\'+1-242\', \'Bahamas\', \'جزر البهاما\', \'BS\'], [\'+1-246\', \'Barbados\', \'باربادوس\', \'BB\'], [\'+1-787\', \'Puerto Rico\', \'بورتوريكو\', \'PR\'], [\'+55\', \'Brazil\', \'البرازيل\', \'BR\'], [\'+54\', \'Argentina\', \'الأرجنتين\', \'AR\'], [\'+56\', \'Chile\', \'تشيلي\', \'CL\'], [\'+57\', \'Colombia\', \'كولومبيا\', \'CO\'], [\'+58\', \'Venezuela\', \'فنزويلا\', \'VE\'], [\'+51\', \'Peru\', \'بيرو\', \'PE\'], [\'+593\', \'Ecuador\', \'الإكوادور\', \'EC\'], [\'+591\', \'Bolivia\', \'بوليفيا\', \'BO\'], [\'+595\', \'Paraguay\', \'باراغواي\', \'PY\'], [\'+598\', \'Uruguay\', \'الأوروغواي\', \'UY\'], [\'+592\', \'Guyana\', \'غيانا\', \'GY\'], [\'+597\', \'Suriname\', \'سورينام\', \'SR\'], [\'+27\', \'South Africa\', \'جنوب أفريقيا\', \'ZA\'], [\'+234\', \'Nigeria\', \'نيجيريا\', \'NG\'], [\'+233\', \'Ghana\', \'غانا\', \'GH\'], [\'+254\', \'Kenya\', \'كينيا\', \'KE\'], [\'+255\', \'Tanzania\', \'تنزانيا\', \'TZ\'], [\'+256\', \'Uganda\', \'أوغندا\', \'UG\'], [\'+250\', \'Rwanda\', \'رواندا\', \'RW\'], [\'+257\', \'Burundi\', \'بوروندي\', \'BI\'], [\'+251\', \'Ethiopia\', \'إثيوبيا\', \'ET\'], [\'+291\', \'Eritrea\', \'إريتريا\', \'ER\'], [\'+260\', \'Zambia\', \'زامبيا\', \'ZM\'], [\'+263\', \'Zimbabwe\', \'زيمبابوي\', \'ZW\'], [\'+265\', \'Malawi\', \'مالاوي\', \'MW\'], [\'+258\', \'Mozambique\', \'موزمبيق\', \'MZ\'], [\'+261\', \'Madagascar\', \'مدغشقر\', \'MG\'], [\'+230\', \'Mauritius\', \'موريشيوس\', \'MU\'], [\'+248\', \'Seychelles\', \'سيشل\', \'SC\'], [\'+264\', \'Namibia\', \'ناميبيا\', \'NA\'], [\'+267\', \'Botswana\', \'بوتسوانا\', \'BW\'], [\'+266\', \'Lesotho\', \'ليسوتو\', \'LS\'], [\'+268\', \'Eswatini\', \'إسواتيني\', \'SZ\'], [\'+244\', \'Angola\', \'أنغولا\', \'AO\'], [\'+243\', \'DR Congo\', \'الكونغو الديمقراطية\', \'CD\'], [\'+242\', \'Congo\', \'الكونغو\', \'CG\'], [\'+241\', \'Gabon\', \'الغابون\', \'GA\'], [\'+237\', \'Cameroon\', \'الكاميرون\', \'CM\'], [\'+236\', \'Central African Republic\', \'أفريقيا الوسطى\', \'CF\'], [\'+235\', \'Chad\', \'تشاد\', \'TD\'], [\'+227\', \'Niger\', \'النيجر\', \'NE\'], [\'+223\', \'Mali\', \'مالي\', \'ML\'], [\'+226\', \'Burkina Faso\', \'بوركينا فاسو\', \'BF\'], [\'+221\', \'Senegal\', \'السنغال\', \'SN\'], [\'+220\', \'Gambia\', \'غامبيا\', \'GM\'], [\'+224\', \'Guinea\', \'غينيا\', \'GN\'], [\'+245\', \'Guinea-Bissau\', \'غينيا بيساو\', \'GW\'], [\'+232\', \'Sierra Leone\', \'سيراليون\', \'SL\'], [\'+231\', \'Liberia\', \'ليبيريا\', \'LR\'], [\'+225\', "Côte d\'Ivoire", \'ساحل العاج\', \'CI\'], [\'+228\', \'Togo\', \'توغو\', \'TG\'], [\'+229\', \'Benin\', \'بنين\', \'BJ\'], [\'+240\', \'Equatorial Guinea\', \'غينيا الاستوائية\', \'GQ\'], [\'+238\', \'Cape Verde\', \'الرأس الأخضر\', \'CV\'], [\'+239\', \'São Tomé and Príncipe\', \'ساو تومي وبرينسيب\', \'ST\'], [\'+61\', \'Australia\', \'أستراليا\', \'AU\'], [\'+64\', \'New Zealand\', \'نيوزيلندا\', \'NZ\'], [\'+675\', \'Papua New Guinea\', \'بابوا غينيا الجديدة\', \'PG\'], [\'+679\', \'Fiji\', \'فيجي\', \'FJ\'], [\'+685\', \'Samoa\', \'ساموا\', \'WS\'], [\'+676\', \'Tonga\', \'تونغا\', \'TO\'], [\'+678\', \'Vanuatu\', \'فانواتو\', \'VU\'], [\'+677\', \'Solomon Islands\', \'جزر سليمان\', \'SB\'], [\'+686\', \'Kiribati\', \'كيريباتي\', \'KI\'], [\'+691\', \'Micronesia\', \'ميكرونيزيا\', \'FM\'], [\'+692\', \'Marshall Islands\', \'جزر مارشال\', \'MH\'], [\'+680\', \'Palau\', \'بالاو\', \'PW\'], [\'+674\', \'Nauru\', \'ناورو\', \'NR\'], [\'+688\', \'Tuvalu\', \'توفالو\', \'TV\'], [\'+299\', \'Greenland\', \'غرينلاند\', \'GL\'], [\'+298\', \'Faroe Islands\', \'جزر فارو\', \'FO\'], [\'+350\', \'Gibraltar\', \'جبل طارق\', \'GI\']]\n\ndef main():\n    banner(_t(\'Calling code → country\'), \'Works offline – all countries\')\n    while True:\n        q = ask(\'Country name or code (e.g. 968, Oman, عمان)\' + \'  (Enter = all)\').lower()\n        if q in (\'q\', \'exit\'):\n            break\n        hits = [r for r in ROWS if not q or any((q in str(c).lower() for c in r))]\n        if not hits:\n            err(\'No match\')\n            continue\n        for r in hits[:300]:\n            kv(r[0], \' • \'.join((str(c) for c in r[1:])))\nmain()\n'), ('EmailCheck', 'Email Check', 'import re\nimport dns.resolver\nRX = re.compile(\'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\\\.[A-Za-z]{2,}$\')\nDISPOSABLE = {\'mailinator.com\', \'10minutemail.com\', \'guerrillamail.com\', \'tempmail.com\', \'yopmail.com\', \'trashmail.com\', \'temp-mail.org\', \'getnada.com\', \'sharklasers.com\', \'dispostable.com\'}\n\ndef main():\n    banner(_t(\'Email Check\'), _t(\'Format, mail server (MX) and disposable-domain check\'))\n    while True:\n        e = ask(_t("Email (\'exit\' to quit)"))\n        if e.lower() in (\'exit\', \'q\'):\n            break\n        print()\n        if not RX.match(e):\n            err(_t(\'Invalid format\'))\n            print()\n            continue\n        ok(_t(\'Format looks valid\'))\n        dom = e.split(\'@\')[1].lower()\n        try:\n            mx = sorted(resolver().resolve(dom, \'MX\'), key=lambda r: r.preference)\n            ok(_t(\'Domain accepts mail:\'))\n            for r in mx[:5]:\n                print(f\'    {r.preference:3}  {r.exchange.to_text()}\')\n        except Exception:\n            err(_t(\'No mail server (MX) found for this domain\'))\n        if dom in DISPOSABLE:\n            err(_t(\'Disposable / temporary email domain\'))\n        print()\nmain()\n'), ('EmailIntel', 'Email address check (provider, MX, Gravatar, disposable)', 'PROV = {\'gmail.com\': \'Google\', \'googlemail.com\': \'Google\', \'outlook.com\': \'Microsoft\', \'hotmail.com\': \'Microsoft\', \'live.com\': \'Microsoft\', \'yahoo.com\': \'Yahoo\', \'icloud.com\': \'Apple\', \'me.com\': \'Apple\', \'proton.me\': \'Proton (encrypted)\', \'protonmail.com\': \'Proton (encrypted)\', \'yandex.com\': \'Yandex\', \'gmx.com\': \'GMX\'}\n\ndef run(s):\n    s = s.strip().lower()\n    if not re.fullmatch(\'[\\\\w.+-]+@[\\\\w-]+(\\\\.[\\\\w-]+)+\', s):\n        err(_t(\'Invalid email format\'))\n        return\n    dom = s.split(\'@\')[1]\n    kv(_t(\'Provider\'), PROV.get(dom, \'custom / company domain\'))\n    mx = [a[\'data\'] for a in json.loads(fetch(f\'https://dns.google/resolve?name={dom}&type=MX\')).get(\'Answer\', []) or []]\n    kv(\'MX\', \', \'.join(mx) or "NONE – can\'t receive mail", G if mx else R)\n    blob = \' \'.join(mx).lower()\n    kv(_t(\'Mail hosted by\'), \'Google Workspace\' if \'google\' in blob else \'Microsoft 365\' if \'outlook\' in blob else \'Zoho\' if \'zoho\' in blob else _t(\'other\'))\n    try:\n        d = jget(\'https://www.disify.com/api/email/\' + s)\n        kv(_t(\'Disposable\'), d.get(\'disposable\'), R if d.get(\'disposable\') else G)\n    except Exception:\n        pass\n    h = hashlib.md5(s.encode()).hexdigest()\n    try:\n        g = jget(f\'https://en.gravatar.com/{h}.json\')\n        kv(\'Gravatar\', dig(g, \'entry.0.profileUrl\'))\n    except Exception:\n        kv(\'Gravatar\', _t(\'no public profile\'))\n    try:\n        br = jget(\'https://haveibeenpwned.com/api/v3/breaches?domain=\' + dom)\n        kv(_t(\'Breaches of this domain\'), \', \'.join((b[\'Name\'] for b in br)) or \'none\')\n    except Exception:\n        pass\n\ndef main():\n    banner(_t(\'Email address check (provider, MX, Gravatar, disposable)\'), \'\')\n    loop(\'Email\', run, False)\nmain()\n'), ('EmailBreach', 'Was this email in a data breach? (XposedOrNot)', 'def run(s):\n    try:\n        d = jget(\'https://api.xposedornot.com/v1/check-email/\' + urllib.parse.quote(s.strip()))\n    except urllib.error.HTTPError as e:\n        if e.code == 404:\n            ok(_t(\'Not found in known breaches\'))\n            return\n        raise\n    b = (d.get(\'breaches\') or [[]])[0]\n    if not b:\n        ok(_t(\'Not found in known breaches\'))\n        return\n    err(f"{_t(\'Found in \')}{len(b)}{_t(\' breach(es)\')}")\n    for x in b:\n        print(f\'   {R}•{W} {x}\')\n    try:\n        a = jget(\'https://api.xposedornot.com/v1/breach-analytics?email=\' + urllib.parse.quote(s.strip()))\n        det = (a.get(\'ExposedBreaches\') or {}).get(\'breaches_details\') or []\n        for x in det[:15]:\n            print(f"\\n  {BOLD}{x.get(\'breach\')}{W}  {C}{x.get(\'xposed_date\', \'\')}{W}")\n            print(f"   {Y}{_t(\'Leaked data\')}{W}: {short(x.get(\'xposed_data\', \'\'), 100)}")\n    except Exception:\n        pass\n\ndef main():\n    banner(_t(\'Was this email in a data breach? (XposedOrNot)\'), _t(\'Free public service, only breach names are shown – never passwords\'))\n    loop(\'Email address\', run, False)\nmain()\n'), ('EmailValidator', 'Email domain check (MX mail servers)', 'URL = \'https://dns.google/resolve?type=MX&name={q}\'\nFIELDS = [(_t(\'Domain\'), \'Question.0.name\'), (\'DNS status (0 = OK)\', \'Status\')]\nITEMS = \'Answer\'\nITEM_FIELDS = [(_t(\'Mail server\'), \'data\'), (\'TTL\', \'TTL\')]\nTEXT = False\nHEADERS = {}\nQUOTE = False\nLIMIT = 15\nTRANSFORM = "q.strip().split(\'@\')[-1].strip().lower()"\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(\'Email domain check (MX mail servers)\', "Checks that the email\'s domain can receive mail")\n    while True:\n        q = ask(_t(\'Email\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'EmailValidator\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('EmailHeaderAnalyzer', 'Email header analyzer', 'def run(first):\n    lines = [first]\n    while True:\n        l = input()\n        if l.strip() == \'END\':\n            break\n        lines.append(l)\n    raw = \'\\n\'.join(lines)\n    from email.parser import HeaderParser\n    h = HeaderParser().parsestr(raw)\n    for k in (\'From\', \'Reply-To\', \'Return-Path\', \'To\', \'Subject\', \'Date\', \'Message-ID\'):\n        if h.get(k):\n            kv(k, short(h[k], 90))\n    auth = h.get(\'Authentication-Results\', \'\')\n    for t in (\'spf\', \'dkim\', \'dmarc\'):\n        m = re.search(t + \'=(\\\\w+)\', auth)\n        if m:\n            kv(t.upper(), m.group(1), G if m.group(1) == \'pass\' else R)\n    print(f"\\n  {BOLD}{_t(\'Delivery path (oldest first)\')}{W}")\n    for i, r in enumerate(reversed(h.get_all(\'Received\') or []), 1):\n        ips = re.findall(\'\\\\[?(\\\\d{1,3}(?:\\\\.\\\\d{1,3}){3})\\\\]?\', r)\n        print(f"  {R}{i}.{W} {short(r, 120)}\\n     {Y}{_t(\'IPs:\')}{W} {\', \'.join(dict.fromkeys(ips)) or \'-\'}")\n    fr = re.search(\'@([\\\\w.-]+)\', h.get(\'From\', \'\'))\n    rp = re.search(\'@([\\\\w.-]+)\', h.get(\'Return-Path\', \'\'))\n    if fr and rp and (fr.group(1).lower() != rp.group(1).lower()):\n        err(f"{_t(\'From domain (\')}{fr.group(1)}) ≠ Return-Path ({rp.group(1)}{_t(\') – possible spoofing\')}")\n\ndef main():\n    banner(_t(\'Email header analyzer\'), \'\')\n    loop(\'Paste headers, then type END on its own line\', run, False)\nmain()\n')]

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
