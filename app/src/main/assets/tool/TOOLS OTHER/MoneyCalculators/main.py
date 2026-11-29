#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - MoneyCalculators
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "After discount": "بعد الخصم", "Already saved": "المدّخر حالياً", "Annual interest rate %": "نسبة الفائدة السنوية %", "Annual return %": "العائد السنوي %", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Base": "الأساس", "Base currency (e.g. USD, OMR not in ECB → use USD)": "العملة الأساسية (مثل USD، الريال العماني مو في ECB ← استخدم USD)", "Bill split & tip": "تقسيم الفاتورة والإكرامية", "Bill total": "مجموع الفاتورة", "Butter (cups→g)": "زبدة (كوب←غرام)", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "Coin": "العملة", "Coin ids (Enter = top 25; e.g. bitcoin,ethereum)": "معرّفات العملات (Enter = أعلى 25؛ مثل bitcoin,ethereum)", "Compound interest & savings": "الفائدة المركبة والادخار", "Cooking converter": "محوّل الطبخ", "Cost": "التكلفة", "Credits 1": "الساعات 1", "Credits 2": "الساعات 2", "Credits 3": "الساعات 3", "Credits 4": "الساعات 4", "Crypto fear & greed index": "مؤشر الخوف والطمع للعملات الرقمية", "Crypto prices (CoinGecko)": "أسعار العملات الرقمية (CoinGecko)", "Cups": "أكواب", "Cups in mL": "أكواب بالـ mL", "Daily (5-day week)": "يومي (5 أيام بالأسبوع)", "Date": "التاريخ", "Discount %": "الخصم %", "Discount & VAT calculator": "حاسبة الخصم والضريبة", "Discount amount": "قيمة الخصم", "Doubling time (rule of 72)": "وقت التضاعف (قاعدة 72)", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Exchange rate table (ECB)": "جدول أسعار الصرف (ECB)", "Exit": "خروج", "Fetching": "جاري جلب", "Final balance": "الرصيد النهائي", "Final price": "السعر النهائي", "Flour (cups→g)": "طحين (كوب←غرام)", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "Goal amount": "المبلغ المستهدف", "Grade 1": "الدرجة 1", "Grade 2": "الدرجة 2", "Grade 3": "الدرجة 3", "Grade 4": "الدرجة 4", "Hourly": "بالساعة", "Instagram:": "انستقرام:", "Loan / installment calculator": "حاسبة القروض / الأقساط", "Loan amount": "مبلغ القرض", "Margin": "هامش الربح", "Market cap": "القيمة السوقية", "Markup": "نسبة الزيادة", "Monthly deposit": "الإيداع الشهري", "Monthly payment": "القسط الشهري", "Monthly salary": "الراتب الشهري", "Months to reach it": "كم شهر للوصول", "Mood": "المزاج", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "Oven": "الفرن", "Oven °F (0 = skip)": "الفرن °F (0 = تخطي)", "People": "الأشخاص", "Per person": "للشخص", "Press Enter": "اضغط Enter", "Price": "السعر", "Price $": "السعر $", "Price without VAT (if price incl.)": "السعر بدون ضريبة (إذا السعر شامل)", "Profit": "الربح", "Profit margin & markup": "هامش الربح ونسبة الزيادة", "Rank": "الترتيب", "Rates": "الأسعار", "Salary converter": "محوّل الراتب", "Save per day": "ادخر باليوم", "Save per month": "ادخر بالشهر", "Save per week": "ادخر بالأسبوع", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Savings goal planner": "مخطط هدف الادخار", "Selling price": "سعر البيع", "Starting amount": "المبلغ الأولي", "Sugar (cups→g)": "سكر (كوب←غرام)", "Tablespoons": "ملاعق كبيرة", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Tbsp in mL": "ملعقة كبيرة بالـ mL", "Telegram:": "تيليجرام:", "Timestamp": "الطابع الزمني", "Tip": "الإكرامية", "Tip %": "الإكرامية %", "Total": "المجموع", "Total deposited": "مجموع الإيداعات", "Total interest": "مجموع الفوائد", "Total paid": "المجموع المدفوع", "Units:": "الوحدات:", "VAT": "الضريبة", "VAT %": "الضريبة %", "Value": "القيمة", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "Weekly": "أسبوعي", "Weighted average": "المتوسط الموزون", "Weighted grade / GPA": "المعدل الموزون / GPA", "Work hours per week": "ساعات العمل بالأسبوع", "Yearly": "سنوي", "Years": "السنوات", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "file": "الملف", "folder": "المجلد", "logo image (PNG)": "صورة الشعار (PNG)", "max": "أعلى", "min": "دقيقة", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "music (optional)": "الموسيقى (اختياري)", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "result(s)": "نتيجة", "subtitle": "ترجمة", "sum": "مجموع", "tools  •  type a number": "أداة  •  اكتب رقم", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'Money & everyday calculators  |  حاسبات مالية ويومية'
SUBS = [('LoanCalculator', 'Loan / installment calculator', "INPUTS = [('P', _t('Loan amount')), ('rate', _t('Annual interest rate %')), ('years', _t('Years'))]\nOUTPUTS = [(_t('Monthly payment'), 'P*(rate/1200)/(1 - (1 + rate/1200)**(-years*12)) if rate else P/(years*12)', ''), (_t('Total paid'), '(P*(rate/1200)/(1 - (1 + rate/1200)**(-years*12)) if rate else P/(years*12))*years*12', ''), (_t('Total interest'), '(P*(rate/1200)/(1 - (1 + rate/1200)**(-years*12)) if rate else P/(years*12))*years*12 - P', '')]\n\ndef main():\n    banner(_t('Loan / installment calculator'), '')\n    while True:\n        v = {}\n        for it in INPUTS:\n            v[it[0]] = num(it[1], it[2] if len(it) > 2 else None)\n        print()\n        env = dict(vars(math))\n        env.update(v)\n        for label, expr, unit in OUTPUTS:\n            try:\n                r = eval(expr, dict(env, __builtins__={'abs': abs, 'min': min, 'max': max, 'round': round, 'sum': sum, 'int': int, 'float': float, 'range': range}))\n                print(f'  {Y}{label}{W} = {G}{BOLD}{fmt(r)}{W} {unit}')\n            except Exception as e:\n                err(f'{label}: {e}')\n        print()\n        if not again():\n            break\nmain()\n"), ('CompoundInterest', 'Compound interest & savings', "INPUTS = [('P', _t('Starting amount')), ('pm', _t('Monthly deposit'), 0), ('rate', _t('Annual return %'), 5), ('years', _t('Years'), 10)]\nOUTPUTS = [(_t('Final balance'), 'P*(1 + rate/1200)**(years*12) + (pm*(((1 + rate/1200)**(years*12) - 1)/(rate/1200)) if rate else pm*years*12)', ''), (_t('Total deposited'), 'P + pm*years*12', ''), (_t('Profit'), 'P*(1 + rate/1200)**(years*12) + (pm*(((1 + rate/1200)**(years*12) - 1)/(rate/1200)) if rate else pm*years*12) - P - pm*years*12', ''), (_t('Doubling time (rule of 72)'), '72/rate if rate else 0', 'years')]\n\ndef main():\n    banner(_t('Compound interest & savings'), '')\n    while True:\n        v = {}\n        for it in INPUTS:\n            v[it[0]] = num(it[1], it[2] if len(it) > 2 else None)\n        print()\n        env = dict(vars(math))\n        env.update(v)\n        for label, expr, unit in OUTPUTS:\n            try:\n                r = eval(expr, dict(env, __builtins__={'abs': abs, 'min': min, 'max': max, 'round': round, 'sum': sum, 'int': int, 'float': float, 'range': range}))\n                print(f'  {Y}{label}{W} = {G}{BOLD}{fmt(r)}{W} {unit}')\n            except Exception as e:\n                err(f'{label}: {e}')\n        print()\n        if not again():\n            break\nmain()\n"), ('SavingsGoal', 'Savings goal planner', "INPUTS = [('goal', _t('Goal amount')), ('have', _t('Already saved'), 0), ('months', _t('Months to reach it'))]\nOUTPUTS = [(_t('Save per month'), '(goal - have)/months', ''), (_t('Save per week'), '(goal - have)/months*12/52', ''), (_t('Save per day'), '(goal - have)/months*12/365', '')]\n\ndef main():\n    banner(_t('Savings goal planner'), '')\n    while True:\n        v = {}\n        for it in INPUTS:\n            v[it[0]] = num(it[1], it[2] if len(it) > 2 else None)\n        print()\n        env = dict(vars(math))\n        env.update(v)\n        for label, expr, unit in OUTPUTS:\n            try:\n                r = eval(expr, dict(env, __builtins__={'abs': abs, 'min': min, 'max': max, 'round': round, 'sum': sum, 'int': int, 'float': float, 'range': range}))\n                print(f'  {Y}{label}{W} = {G}{BOLD}{fmt(r)}{W} {unit}')\n            except Exception as e:\n                err(f'{label}: {e}')\n        print()\n        if not again():\n            break\nmain()\n"), ('TipSplitter', 'Bill split & tip', "INPUTS = [('bill', _t('Bill total')), ('tip', _t('Tip %'), 10), ('people', _t('People'), 2)]\nOUTPUTS = [(_t('Tip'), 'bill*tip/100', ''), (_t('Total'), 'bill*(1 + tip/100)', ''), (_t('Per person'), 'bill*(1 + tip/100)/people', '')]\n\ndef main():\n    banner(_t('Bill split & tip'), '')\n    while True:\n        v = {}\n        for it in INPUTS:\n            v[it[0]] = num(it[1], it[2] if len(it) > 2 else None)\n        print()\n        env = dict(vars(math))\n        env.update(v)\n        for label, expr, unit in OUTPUTS:\n            try:\n                r = eval(expr, dict(env, __builtins__={'abs': abs, 'min': min, 'max': max, 'round': round, 'sum': sum, 'int': int, 'float': float, 'range': range}))\n                print(f'  {Y}{label}{W} = {G}{BOLD}{fmt(r)}{W} {unit}')\n            except Exception as e:\n                err(f'{label}: {e}')\n        print()\n        if not again():\n            break\nmain()\n"), ('DiscountCalc', 'Discount & VAT calculator', "INPUTS = [('price', _t('Price')), ('disc', _t('Discount %'), 0), ('vat', _t('VAT %'), 5)]\nOUTPUTS = [(_t('Discount amount'), 'price*disc/100', ''), (_t('After discount'), 'price*(1 - disc/100)', ''), (_t('VAT'), 'price*(1 - disc/100)*vat/100', ''), (_t('Final price'), 'price*(1 - disc/100)*(1 + vat/100)', ''), (_t('Price without VAT (if price incl.)'), 'price/(1 + vat/100)', '')]\n\ndef main():\n    banner(_t('Discount & VAT calculator'), '')\n    while True:\n        v = {}\n        for it in INPUTS:\n            v[it[0]] = num(it[1], it[2] if len(it) > 2 else None)\n        print()\n        env = dict(vars(math))\n        env.update(v)\n        for label, expr, unit in OUTPUTS:\n            try:\n                r = eval(expr, dict(env, __builtins__={'abs': abs, 'min': min, 'max': max, 'round': round, 'sum': sum, 'int': int, 'float': float, 'range': range}))\n                print(f'  {Y}{label}{W} = {G}{BOLD}{fmt(r)}{W} {unit}')\n            except Exception as e:\n                err(f'{label}: {e}')\n        print()\n        if not again():\n            break\nmain()\n"), ('SalaryConverter', 'Salary converter', "INPUTS = [('monthly', _t('Monthly salary')), ('hours', _t('Work hours per week'), 40)]\nOUTPUTS = [(_t('Yearly'), 'monthly*12', ''), (_t('Weekly'), 'monthly*12/52', ''), (_t('Daily (5-day week)'), 'monthly*12/260', ''), (_t('Hourly'), 'monthly*12/(52*hours)', '')]\n\ndef main():\n    banner(_t('Salary converter'), '')\n    while True:\n        v = {}\n        for it in INPUTS:\n            v[it[0]] = num(it[1], it[2] if len(it) > 2 else None)\n        print()\n        env = dict(vars(math))\n        env.update(v)\n        for label, expr, unit in OUTPUTS:\n            try:\n                r = eval(expr, dict(env, __builtins__={'abs': abs, 'min': min, 'max': max, 'round': round, 'sum': sum, 'int': int, 'float': float, 'range': range}))\n                print(f'  {Y}{label}{W} = {G}{BOLD}{fmt(r)}{W} {unit}')\n            except Exception as e:\n                err(f'{label}: {e}')\n        print()\n        if not again():\n            break\nmain()\n"), ('ProfitMargin', 'Profit margin & markup', "INPUTS = [('cost', _t('Cost')), ('price', _t('Selling price'))]\nOUTPUTS = [(_t('Profit'), 'price - cost', ''), (_t('Margin'), '(price - cost)/price*100', '%'), (_t('Markup'), '(price - cost)/cost*100', '%')]\n\ndef main():\n    banner(_t('Profit margin & markup'), '')\n    while True:\n        v = {}\n        for it in INPUTS:\n            v[it[0]] = num(it[1], it[2] if len(it) > 2 else None)\n        print()\n        env = dict(vars(math))\n        env.update(v)\n        for label, expr, unit in OUTPUTS:\n            try:\n                r = eval(expr, dict(env, __builtins__={'abs': abs, 'min': min, 'max': max, 'round': round, 'sum': sum, 'int': int, 'float': float, 'range': range}))\n                print(f'  {Y}{label}{W} = {G}{BOLD}{fmt(r)}{W} {unit}')\n            except Exception as e:\n                err(f'{label}: {e}')\n        print()\n        if not again():\n            break\nmain()\n"), ('GPACalculator', 'Weighted grade / GPA', "INPUTS = [('g1', _t('Grade 1')), ('w1', _t('Credits 1'), 3), ('g2', _t('Grade 2')), ('w2', _t('Credits 2'), 3), ('g3', _t('Grade 3'), 0), ('w3', _t('Credits 3'), 0), ('g4', _t('Grade 4'), 0), ('w4', _t('Credits 4'), 0)]\nOUTPUTS = [(_t('Weighted average'), '(g1*w1 + g2*w2 + g3*w3 + g4*w4)/(w1 + w2 + w3 + w4)', '')]\n\ndef main():\n    banner(_t('Weighted grade / GPA'), '')\n    while True:\n        v = {}\n        for it in INPUTS:\n            v[it[0]] = num(it[1], it[2] if len(it) > 2 else None)\n        print()\n        env = dict(vars(math))\n        env.update(v)\n        for label, expr, unit in OUTPUTS:\n            try:\n                r = eval(expr, dict(env, __builtins__={'abs': abs, 'min': min, 'max': max, 'round': round, 'sum': sum, 'int': int, 'float': float, 'range': range}))\n                print(f'  {Y}{label}{W} = {G}{BOLD}{fmt(r)}{W} {unit}')\n            except Exception as e:\n                err(f'{label}: {e}')\n        print()\n        if not again():\n            break\nmain()\n"), ('CookingConverter', 'Cooking converter', "INPUTS = [('cups', _t('Cups'), 1), ('tbsp', _t('Tablespoons'), 0), ('oven', _t('Oven °F (0 = skip)'), 350)]\nOUTPUTS = [(_t('Cups in mL'), 'cups*236.588', 'mL'), (_t('Tbsp in mL'), 'tbsp*14.787', 'mL'), (_t('Flour (cups→g)'), 'cups*120', 'g'), (_t('Sugar (cups→g)'), 'cups*200', 'g'), (_t('Butter (cups→g)'), 'cups*227', 'g'), (_t('Oven'), '(oven - 32)*5/9', '°C')]\n\ndef main():\n    banner(_t('Cooking converter'), '')\n    while True:\n        v = {}\n        for it in INPUTS:\n            v[it[0]] = num(it[1], it[2] if len(it) > 2 else None)\n        print()\n        env = dict(vars(math))\n        env.update(v)\n        for label, expr, unit in OUTPUTS:\n            try:\n                r = eval(expr, dict(env, __builtins__={'abs': abs, 'min': min, 'max': max, 'round': round, 'sum': sum, 'int': int, 'float': float, 'range': range}))\n                print(f'  {Y}{label}{W} = {G}{BOLD}{fmt(r)}{W} {unit}')\n            except Exception as e:\n                err(f'{label}: {e}')\n        print()\n        if not again():\n            break\nmain()\n"), ('ExchangeRates', 'Exchange rate table (ECB)', 'URL = \'https://api.frankfurter.app/latest?from={q}\'\nFIELDS = [(_t(\'Base\'), \'base\'), (_t(\'Date\'), \'date\'), (_t(\'Rates\'), \'rates\')]\nITEMS = None\nITEM_FIELDS = []\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = \'q.upper()\'\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Exchange rate table (ECB)\'), \'\')\n    while True:\n        q = ask(_t(\'Base currency (e.g. USD, OMR not in ECB → use USD)\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'ExchangeRates\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('CryptoPrices', 'Crypto prices (CoinGecko)', 'URL = \'https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&per_page=25&order=market_cap_desc&ids={q}\'\nFIELDS = []\nITEMS = \'\'\nITEM_FIELDS = [(_t(\'Coin\'), \'name\'), (_t(\'Price $\'), \'current_price\'), (\'24h %\', \'price_change_percentage_24h\'), (_t(\'Market cap\'), \'market_cap\'), (_t(\'Rank\'), \'market_cap_rank\')]\nTEXT = False\nHEADERS = {}\nQUOTE = False\nLIMIT = 25\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Crypto prices (CoinGecko)\'), \'\')\n    while True:\n        q = ask(_t(\'Coin ids (Enter = top 25; e.g. bitcoin,ethereum)\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'CryptoPrices\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('FearGreedIndex', 'Crypto fear & greed index', 'URL = \'https://api.alternative.me/fng/?limit=7{q}\'\nFIELDS = []\nITEMS = \'data\'\nITEM_FIELDS = [(_t(\'Value\'), \'value\'), (_t(\'Mood\'), \'value_classification\'), (_t(\'Timestamp\'), \'timestamp\')]\nTEXT = False\nHEADERS = {}\nQUOTE = False\nLIMIT = 15\nTRANSFORM = "\'\'"\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Crypto fear & greed index\'), \'\')\n    while True:\n        q = ask(_t(\'Press Enter\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'FearGreedIndex\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n')]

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
