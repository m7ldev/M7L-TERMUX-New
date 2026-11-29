#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - Productivity
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "<n> = done today • a = add habit • 0 = back": "<n> = تم اليوم • a = إضافة عادة • 0 = رجوع", "Amount": "المبلغ", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Body (END on its own line):": "المحتوى (اكتب END في سطر لحاله):", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Category (food, transport, bills...)": "الفئة (أكل، مواصلات، فواتير...)", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "Command": "الأمر", "Deleted": "انحذف", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Exit": "خروج", "Expense tracker": "متتبع المصاريف", "Fetching": "جاري جلب", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "Habit name": "اسم العادة", "Habit tracker": "متتبع العادات", "Instagram:": "انستقرام:", "Mark today's habits and watch your streaks": "علّم عادات اليوم وتابع استمرارك", "Month YYYY-MM [this month]": "الشهر YYYY-MM [هذا الشهر]", "Note": "ملاحظة", "Notes": "الملاحظات", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "Press Enter": "اضغط Enter", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Search": "بحث", "TOTAL": "المجموع", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram:": "تيليجرام:", "Title": "العنوان", "To-do list": "قائمة المهام", "Units:": "الوحدات:", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "a = add • <n> = read • d<n> = delete • s = search • e = export • 0 = back": "a = إضافة • <n> = قراءة • d<n> = حذف • s = بحث • e = تصدير • 0 = رجوع", "a = add • r = report • l = list • e = export • 0 = back": "a = إضافة • r = تقرير • l = قائمة • e = تصدير • 0 = رجوع", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "done": "تم", "file": "الملف", "folder": "المجلد", "logo image (PNG)": "صورة الشعار (PNG)", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "music (optional)": "الموسيقى (اختياري)", "other": "ثاني", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "result(s)": "نتيجة", "subtitle": "ترجمة", "text = add • <n> = done/undo • d<n> = delete • c = clear done • 0 = back": "نص = إضافة • <n> = تم/تراجع • d<n> = حذف • c = مسح المنجز • 0 = رجوع", "tools  •  type a number": "أداة  •  اكتب رقم", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'Notes, to-do & expenses  |  الإنتاجية'
SUBS = [('NotesApp', 'Notes', 'NOTES = os.path.expanduser(\'~/.m7l/notes.json\')\n\ndef load():\n    try:\n        return json.load(open(NOTES, encoding=\'utf-8\'))\n    except Exception:\n        return []\n\ndef store(n):\n    os.makedirs(os.path.dirname(NOTES), exist_ok=True)\n    json.dump(n, open(NOTES, \'w\', encoding=\'utf-8\'), ensure_ascii=False, indent=1)\n\ndef main():\n    banner(_t(\'Notes\'), _t(\'a = add • <n> = read • d<n> = delete • s = search • e = export • 0 = back\'))\n    while True:\n        n = load()\n        for i, x in enumerate(n, 1):\n            print(f"  {R}{i:>2}.{W} {BOLD}{short(x[\'title\'], 40)}{W}  {C}{x[\'date\']}{W}")\n        c = ask(_t(\'Command\'))\n        if c == \'q\':\n            break\n        if c == \'a\':\n            t = ask(_t(\'Title\'))\n            print(f"{Y}{_t(\'Body (END on its own line):\')}{W}")\n            body = []\n            while True:\n                l = input()\n                if l == \'END\':\n                    break\n                body.append(l)\n            n.append({\'title\': t, \'body\': \'\\n\'.join(body), \'date\': time.strftime(\'%Y-%m-%d %H:%M\')})\n            store(n)\n        elif c.isdigit() and 0 < int(c) <= len(n):\n            print(f"\\n{BOLD}{n[int(c) - 1][\'title\']}{W}\\n{n[int(c) - 1][\'body\']}\\n")\n        elif c.startswith(\'d\') and c[1:].isdigit():\n            n.pop(int(c[1:]) - 1)\n            store(n)\n            ok(_t(\'Deleted\'))\n        elif c == \'s\':\n            k = ask(_t(\'Search\')).lower()\n            for i, x in enumerate(n, 1):\n                if k in (x[\'title\'] + x[\'body\']).lower():\n                    print(f"  {G}{i}. {x[\'title\']}{W}")\n        elif c == \'e\':\n            save(\'notes.txt\', \'\\n\\n\'.join((f"# {x[\'title\']} ({x[\'date\']})\\n{x[\'body\']}" for x in n)))\nmain()\n'), ('TodoList', 'To-do list', 'F = os.path.expanduser(\'~/.m7l/todo.json\')\n\ndef load():\n    try:\n        return json.load(open(F))\n    except Exception:\n        return []\n\ndef main():\n    banner(_t(\'To-do list\'), _t(\'text = add • <n> = done/undo • d<n> = delete • c = clear done • 0 = back\'))\n    while True:\n        t = load()\n        for i, x in enumerate(t, 1):\n            print(f"  {R}{i:>2}.{W} {(G + \'✔\' if x[\'done\'] else Y + \'○\')}{W} {(C if x[\'done\'] else \'\')}{x[\'text\']}{W}")\n        c = ask(\'\')\n        if c == \'q\':\n            break\n        if c.isdigit() and 0 < int(c) <= len(t):\n            t[int(c) - 1][\'done\'] ^= True\n        elif c.startswith(\'d\') and c[1:].isdigit():\n            t.pop(int(c[1:]) - 1)\n        elif c == \'c\':\n            t = [x for x in t if not x[\'done\']]\n        elif c:\n            t.append({\'text\': c, \'done\': False})\n        os.makedirs(os.path.dirname(F), exist_ok=True)\n        json.dump(t, open(F, \'w\'), ensure_ascii=False)\n        os.system(\'clear\')\nmain()\n'), ('ExpenseTracker', 'Expense tracker', 'import csv\nF = os.path.expanduser(\'~/.m7l/expenses.csv\')\n\ndef rows():\n    try:\n        return list(csv.reader(open(F, encoding=\'utf-8\')))\n    except Exception:\n        return []\n\ndef main():\n    banner(_t(\'Expense tracker\'), _t(\'a = add • r = report • l = list • e = export • 0 = back\'))\n    while True:\n        c = ask(_t(\'Command\'))\n        if c == \'q\':\n            break\n        if c == \'a\':\n            amt = num(_t(\'Amount\'))\n            cat = ask(_t(\'Category (food, transport, bills...)\')) or \'other\'\n            note = ask(_t(\'Note\'))\n            os.makedirs(os.path.dirname(F), exist_ok=True)\n            with open(F, \'a\', newline=\'\', encoding=\'utf-8\') as f:\n                csv.writer(f).writerow([time.strftime(\'%Y-%m-%d\'), f\'{amt:.3f}\', cat.lower(), note])\n            ok(_t(\'Saved\'))\n        elif c == \'l\':\n            for r in rows()[-30:]:\n                print(f\'  {C}{r[0]}{W} {G}{float(r[1]):>10.3f}{W} {Y}{r[2]:<12}{W} {r[3]}\')\n        elif c == \'r\':\n            m = ask(_t(\'Month YYYY-MM [this month]\')) or time.strftime(\'%Y-%m\')\n            by = {}\n            for r in rows():\n                if r[0].startswith(m):\n                    by[r[2]] = by.get(r[2], 0) + float(r[1])\n            tot = sum(by.values()) or 1\n            for k, v in sorted(by.items(), key=lambda x: -x[1]):\n                print(f"  {Y}{k:<14}{W} {G}{v:>10.3f}{W} {\'▇\' * int(v / tot * 30)} {v / tot * 100:.0f}%")\n            kv(_t(\'TOTAL\'), f\'{sum(by.values()):.3f}\')\n        elif c == \'e\':\n            save(\'expenses.csv\', open(F, encoding=\'utf-8\').read())\nmain()\n'), ('HabitTracker', 'Habit tracker', 'F = os.path.expanduser(\'~/.m7l/habits.json\')\n\ndef main():\n    banner(_t(\'Habit tracker\'), _t("Mark today\'s habits and watch your streaks"))\n    try:\n        h = json.load(open(F))\n    except Exception:\n        h = {}\n    today = time.strftime(\'%Y-%m-%d\')\n    while True:\n        for i, (name, days) in enumerate(h.items(), 1):\n            streak, d = (0, time.time())\n            while time.strftime(\'%Y-%m-%d\', time.localtime(d)) in days:\n                streak += 1\n                d -= 86400\n            last7 = \'\'.join((\'■\' if time.strftime(\'%Y-%m-%d\', time.localtime(time.time() - k * 86400)) in days else \'□\' for k in range(6, -1, -1)))\n            print(f\'  {R}{i}.{W} {name:<20} {G}{last7}{W}  🔥{streak}\')\n        c = ask(_t(\'<n> = done today • a = add habit • 0 = back\'))\n        if c == \'q\':\n            break\n        if c == \'a\':\n            h[ask(_t(\'Habit name\'))] = []\n        elif c.isdigit() and 0 < int(c) <= len(h):\n            k = list(h)[int(c) - 1]\n            h[k] = sorted(set(h[k]) ^ {today})\n        os.makedirs(os.path.dirname(F), exist_ok=True)\n        json.dump(h, open(F, \'w\'), ensure_ascii=False)\n        os.system(\'clear\')\nmain()\n')]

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
