#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - TextTools
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Arabic letters": "حروف عربية", "Avg word length": "متوسط طول الكلمة", "Big ASCII banner text": "نص كبير ASCII", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Characters": "الحروف", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "Compare two text files": "مقارنة ملفين نصيين", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Exit": "خروج", "Fetching": "جاري جلب", "File path": "مسار الملف", "Find & replace in a file (regex)": "بحث واستبدال في ملف (regex)", "Find (regex)": "بحث (regex)", "First file path": "مسار الملف الأول", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "Instagram:": "انستقرام:", "Line tools: sort / unique / shuffle / number": "أدوات الأسطر: ترتيب / بدون تكرار / خلط / ترقيم", "Lines": "الأسطر", "Morse": "مورس", "Morse code translator": "مترجم شفرة مورس", "No matches": "ما فيه تطابق", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of paragraphs": "عدد الفقرات", "Number of the": "رقم", "Pattern": "النمط", "Placeholder text generator": "مولّد نص تجريبي", "Press Enter": "اضغط Enter", "Reading time": "وقت القراءة", "Regex tester": "تجربة regex", "Replace with": "استبدل بـ", "Reversed": "معكوس", "Save to file? (y/N)": "تحفظ في ملف؟ (y/N)", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Second file path": "مسار الملف الثاني", "Sentence": "جملة", "Sentences": "الجمل", "Similarity": "التشابه", "Slug": "الرابط المختصر (slug)", "Speaking time": "وقت الإلقاء", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram:": "تيليجرام:", "Text": "النص", "Text (A-Z 0-9)": "النص (A-Z 0-9)", "Text (or a file path)": "النص (أو مسار ملف)", "Text case converter": "محوّل حالة الحروف", "Text or Morse (.-)": "نص أو مورس (.-)", "Text or file path": "نص أو مسار ملف", "Text statistics": "إحصائيات النص", "Text to test": "النص للتجربة", "Title": "العنوان", "Title text": "نص العنوان", "UPPER": "كبيرة", "URL slug generator": "مولّد slug للروابط", "Unicode slug": "slug بالحروف الأصلية", "Unique": "بدون تكرار", "Units:": "الوحدات:", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "Without spaces": "بدون مسافات", "Word frequency counter": "عداد تكرار الكلمات", "Words": "الكلمات", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "file": "الملف", "folder": "المجلد", "lines  saved": "سطر  تم الحفظ", "logo image (PNG)": "صورة الشعار (PNG)", "lower": "صغيرة", "match(es)": "تطابق", "matches. Write to new file? (Y/n)": "تطابق. أكتبها في ملف جديد؟ (Y/n)", "min": "دقيقة", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "music (optional)": "الموسيقى (اختياري)", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "result(s)": "نتيجة", "sort, rsort, unique, shuffle, number, trim, nonempty, count": "sort, rsort, unique, shuffle, number, trim, nonempty, count", "subtitle": "ترجمة", "tools  •  type a number": "أداة  •  اكتب رقم", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'Text tools  |  أدوات النصوص'
SUBS = [('TextStats', 'Text statistics', 'def run(s):\n    t = open(os.path.expanduser(s), encoding=\'utf-8\', errors=\'replace\').read() if os.path.isfile(os.path.expanduser(s)) else s\n    words = re.findall(\'\\\\w+\', t)\n    kv(_t(\'Characters\'), len(t))\n    kv(_t(\'Without spaces\'), len(re.sub(\'\\\\s\', \'\', t)))\n    kv(_t(\'Words\'), len(words))\n    kv(_t(\'Lines\'), t.count(\'\\n\') + 1)\n    kv(_t(\'Sentences\'), len(re.findall(\'[.!?؟]+\', t)) or 1)\n    kv(_t(\'Arabic letters\'), len(re.findall(\'[\\u0600-ۿ]\', t)))\n    kv(_t(\'Reading time\'), f"{len(words) / 230:.1f}{_t(\' min\')}")\n    kv(_t(\'Speaking time\'), f"{len(words) / 140:.1f}{_t(\' min\')}")\n    if words:\n        kv(_t(\'Avg word length\'), f\'{sum(map(len, words)) / len(words):.2f}\')\n\ndef main():\n    banner(_t(\'Text statistics\'), \'\')\n    loop(\'Text (or a file path)\', run, False)\nmain()\n'), ('WordFrequency', 'Word frequency counter', 'from collections import Counter\n\ndef run(s):\n    t = open(os.path.expanduser(s), encoding=\'utf-8\', errors=\'replace\').read() if os.path.isfile(os.path.expanduser(s)) else s\n    c = Counter((w.lower() for w in re.findall(\'\\\\w{2,}\', t)))\n    top = c.most_common(30)\n    for w, n in top:\n        print(f"  {Y}{w:<20}{W} {G}{\'█\' * max(1, int(n / top[0][1] * 40))}{W} {n}")\n\ndef main():\n    banner(_t(\'Word frequency counter\'), \'\')\n    loop(\'Text or file path\', run, False)\nmain()\n'), ('CaseConverter', 'Text case converter', "def run(s):\n    words = re.findall('[A-Za-z0-9]+', s)\n    kv(_t('UPPER'), s.upper())\n    kv(_t('lower'), s.lower())\n    kv(_t('Title'), s.title())\n    kv(_t('Sentence'), s[:1].upper() + s[1:].lower())\n    kv('camelCase', words[0].lower() + ''.join((w.title() for w in words[1:])) if words else '')\n    kv('PascalCase', ''.join((w.title() for w in words)))\n    kv('snake_case', '_'.join((w.lower() for w in words)))\n    kv('kebab-case', '-'.join((w.lower() for w in words)))\n    kv('CONSTANT', '_'.join((w.upper() for w in words)))\n    kv('aLtErNaTe', ''.join((c.upper() if i % 2 else c.lower() for i, c in enumerate(s))))\n    kv(_t('Reversed'), s[::-1])\n\ndef main():\n    banner(_t('Text case converter'), '')\n    loop('Text', run, False)\nmain()\n"), ('SlugGenerator', 'URL slug generator', "import unicodedata\n\ndef run(s):\n    t = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()\n    kv(_t('Slug'), re.sub('[^a-z0-9]+', '-', t.lower()).strip('-'))\n    kv(_t('Unicode slug'), re.sub('[^\\\\w]+', '-', s.lower()).strip('-'))\n\ndef main():\n    banner(_t('URL slug generator'), '')\n    loop('Title text', run, False)\nmain()\n"), ('LoremIpsum', 'Placeholder text generator', "WORDS = 'lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore et dolore magna aliqua enim ad minim veniam quis nostrud exercitation ullamco laboris nisi aliquip ex ea commodo consequat duis aute irure in reprehenderit voluptate velit esse cillum fugiat nulla pariatur excepteur sint occaecat cupidatat non proident sunt culpa qui officia deserunt mollit anim id est laborum'.split()\n\ndef run(s):\n    out = []\n    for _ in range(int(s)):\n        sents = []\n        for _ in range(random.randint(4, 7)):\n            w = random.sample(WORDS, random.randint(8, 14))\n            sents.append(' '.join(w).capitalize() + '.')\n        out.append(' '.join(sents))\n    print('\\n\\n'.join(out))\n\ndef main():\n    banner(_t('Placeholder text generator'), '')\n    loop('Number of paragraphs', run, False)\nmain()\n"), ('LineTools', 'Line tools: sort / unique / shuffle / number', 'def run(s):\n    p = os.path.expanduser(s)\n    lines = open(p, encoding=\'utf-8\', errors=\'replace\').read().splitlines()\n    op = ask(_t(\'sort, rsort, unique, shuffle, number, trim, nonempty, count\')).lower()\n    f = {\'sort\': sorted, \'rsort\': lambda l: sorted(l, reverse=True), \'unique\': lambda l: list(dict.fromkeys(l)), \'shuffle\': lambda l: random.sample(l, len(l)), \'number\': lambda l: [f\'{i}. {x}\' for i, x in enumerate(l, 1)], \'trim\': lambda l: [x.strip() for x in l], \'nonempty\': lambda l: [x for x in l if x.strip()]}\n    if op == \'count\':\n        kv(_t(\'Lines\'), len(lines))\n        kv(_t(\'Unique\'), len(set(lines)))\n        return\n    out = f[op](lines)\n    q = os.path.splitext(p)[0] + f\'_{op}.txt\'\n    open(q, \'w\', encoding=\'utf-8\').write(\'\\n\'.join(out) + \'\\n\')\n    ok(f"{len(lines)} → {len(out)}{_t(\' lines  saved \')}{q}")\n\ndef main():\n    banner(_t(\'Line tools: sort / unique / shuffle / number\'), \'\')\n    loop(\'File path\', run, False)\nmain()\n'), ('FindReplace', 'Find & replace in a file (regex)', 'def run(s):\n    p = os.path.expanduser(s)\n    t = open(p, encoding=\'utf-8\', errors=\'replace\').read()\n    a = ask(_t(\'Find (regex)\'))\n    b = ask(_t(\'Replace with\'))\n    new, n = re.subn(a, b, t)\n    if n and ask(f"{n}{_t(\' matches. Write to new file? (Y/n)\')}").lower() != \'n\':\n        q = os.path.splitext(p)[0] + \'_replaced\' + os.path.splitext(p)[1]\n        open(q, \'w\', encoding=\'utf-8\').write(new)\n        ok(f"{_t(\'Saved \')}{q}")\n    elif not n:\n        info(_t(\'No matches\'))\n\ndef main():\n    banner(_t(\'Find & replace in a file (regex)\'), \'\')\n    loop(\'File path\', run, False)\nmain()\n'), ('FileDiff', 'Compare two text files', "import difflib\n\ndef run(s):\n    a = open(os.path.expanduser(s), encoding='utf-8', errors='replace').read().splitlines()\n    b = open(os.path.expanduser(ask(_t('Second file path'))), encoding='utf-8', errors='replace').read().splitlines()\n    for l in difflib.unified_diff(a, b, 'first', 'second', lineterm=''):\n        print((G if l.startswith('+') else R if l.startswith('-') else C if l.startswith('@') else '') + l + W)\n    kv(_t('Similarity'), f'{difflib.SequenceMatcher(None, a, b).ratio() * 100:.1f}%')\n\ndef main():\n    banner(_t('Compare two text files'), '')\n    loop('First file path', run, False)\nmain()\n"), ('RegexTester', 'Regex tester', 'def run(p):\n    rx = re.compile(p)\n    t = ask(_t(\'Text to test\'))\n    ms = list(rx.finditer(t))\n    ok(f"{len(ms)}{_t(\' match(es)\')}")\n    for m in ms[:50]:\n        print(f\'  {G}{m.group(0)!r}{W} at {m.start()}-{m.end()}  groups={m.groups()}\')\n    print(\'  \' + rx.sub(lambda m: f\'{R}{BOLD}{m.group(0)}{W}\', t))\n\ndef main():\n    banner(_t(\'Regex tester\'), \'\')\n    loop(\'Pattern\', run, False)\nmain()\n'), ('MorseCode', 'Morse code translator', "M = {'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.', 'F': '..-.', 'G': '--.', 'H': '....', 'I': '..', 'J': '.---', 'K': '-.-', 'L': '.-..', 'M': '--', 'N': '-.', 'O': '---', 'P': '.--.', 'Q': '--.-', 'R': '.-.', 'S': '...', 'T': '-', 'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-', 'Y': '-.--', 'Z': '--..', '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-', '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.', '.': '.-.-.-', ',': '--..--', '?': '..--..', '!': '-.-.--', '/': '-..-.', '@': '.--.-.', ' ': '/'}\nR_ = {v: k for k, v in M.items()}\n\ndef run(s):\n    if set(s) <= set('.-/ '):\n        kv(_t('Text'), ''.join((R_.get(c, '?') for c in s.split(' '))))\n    else:\n        kv(_t('Morse'), ' '.join((M.get(c, '?') for c in s.upper())))\n\ndef main():\n    banner(_t('Morse code translator'), '')\n    loop('Text or Morse (.-)', run, False)\nmain()\n"), ('BigText', 'Big ASCII banner text', "F = {'A': ['  █  ', ' █ █ ', '█████', '█   █', '█   █'], 'B': ['████ ', '█   █', '████ ', '█   █', '████ '], 'C': [' ████', '█    ', '█    ', '█    ', ' ████'], 'D': ['████ ', '█   █', '█   █', '█   █', '████ '], 'E': ['█████', '█    ', '████ ', '█    ', '█████'], 'F': ['█████', '█    ', '████ ', '█    ', '█    '], 'G': [' ████', '█    ', '█  ██', '█   █', ' ████'], 'H': ['█   █', '█   █', '█████', '█   █', '█   █'], 'I': ['█████', '  █  ', '  █  ', '  █  ', '█████'], 'J': ['█████', '   █ ', '   █ ', '█  █ ', ' ██  '], 'K': ['█   █', '█  █ ', '███  ', '█  █ ', '█   █'], 'L': ['█    ', '█    ', '█    ', '█    ', '█████'], 'M': ['█   █', '██ ██', '█ █ █', '█   █', '█   █'], 'N': ['█   █', '██  █', '█ █ █', '█  ██', '█   █'], 'O': [' ███ ', '█   █', '█   █', '█   █', ' ███ '], 'P': ['████ ', '█   █', '████ ', '█    ', '█    '], 'Q': [' ███ ', '█   █', '█ █ █', '█  █ ', ' ██ █'], 'R': ['████ ', '█   █', '████ ', '█  █ ', '█   █'], 'S': [' ████', '█    ', ' ███ ', '    █', '████ '], 'T': ['█████', '  █  ', '  █  ', '  █  ', '  █  '], 'U': ['█   █', '█   █', '█   █', '█   █', ' ███ '], 'V': ['█   █', '█   █', '█   █', ' █ █ ', '  █  '], 'W': ['█   █', '█   █', '█ █ █', '██ ██', '█   █'], 'X': ['█   █', ' █ █ ', '  █  ', ' █ █ ', '█   █'], 'Y': ['█   █', ' █ █ ', '  █  ', '  █  ', '  █  '], 'Z': ['█████', '   █ ', '  █  ', ' █   ', '█████'], '0': [' ███ ', '█  ██', '█ █ █', '██  █', ' ███ '], '1': ['  █  ', ' ██  ', '  █  ', '  █  ', ' ███ '], '2': [' ███ ', '█   █', '  ██ ', ' █   ', '█████'], '3': ['████ ', '    █', ' ███ ', '    █', '████ '], '4': ['█   █', '█   █', '█████', '    █', '    █'], '5': ['█████', '█    ', '████ ', '    █', '████ '], '6': [' ███ ', '█    ', '████ ', '█   █', ' ███ '], '7': ['█████', '   █ ', '  █  ', ' █   ', '█    '], '8': [' ███ ', '█   █', ' ███ ', '█   █', ' ███ '], '9': [' ███ ', '█   █', ' ████', '    █', ' ███ '], ' ': ['  ', '  ', '  ', '  ', '  '], '!': ['█', '█', '█', ' ', '█'], '-': ['     ', '     ', '█████', '     ', '     ']}\n\ndef run(s):\n    cols = [R, Y, G, C, B, M]\n    rows = ['  '.join((F.get(c, F[' '])[i] for c in s.upper())) for i in range(5)]\n    for i, r in enumerate(rows):\n        print(cols[i % len(cols)] + r + W)\n    if ask(_t('Save to file? (y/N)')).lower() == 'y':\n        save('banner.txt', '\\n'.join(rows))\n\ndef main():\n    banner(_t('Big ASCII banner text'), '')\n    loop('Text (A-Z 0-9)', run, False)\nmain()\n")]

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
