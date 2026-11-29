#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - Games
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "10 questions – how fast are you?": "10 أسئلة – كم سرعتك؟", "2048! You win": "2048! فزت", "Accuracy": "الدقة", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Answer 1-4": "الجواب 1-4", "Answer:": "الجواب:", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "Coin": "العملة", "Correct in": "صح في", "Correct!": "صح!", "Dice, coin & random picker": "نرد، عملة، واختيار عشوائي", "Draw!": "تعادل!", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Exit": "خروج", "Fetching": "جاري جلب", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "Game over – score": "انتهت اللعبة – النتيجة", "Game2048": "لعبة 2048", "Guess 1-100": "خمّن 1-100", "Guess the number": "خمّن الرقم", "Heads / ملك": "ملك", "Higher ↑": "أعلى ↑", "Instagram:": "انستقرام:", "Level 1-3 [1]": "المستوى 1-3 [1]", "Lower ↓": "أقل ↓", "M7L AI wins!": "ذكاء M7L فاز!", "Mental math practice": "تمرين حساب ذهني", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "Picked": "الاختيار", "Press Enter": "اضغط Enter", "Questions from Open Trivia DB": "أسئلة من Open Trivia DB", "Rolls": "الرميات", "Saved": "تم الحفظ", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Score": "النتيجة", "Score:": "النتيجة:", "SnakeGame": "لعبة الثعبان", "Speed": "السرعة", "Tails / كتابة": "كتابة", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram:": "تيليجرام:", "TicTacToe": "إكس أو", "Total": "المجموع", "Trivia quiz": "مسابقة معلومات", "Typing speed test": "اختبار سرعة الكتابة", "Units:": "الوحدات:", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "You win!": "فزت!", "Your move 1-9 (you are X)": "حركتك 1-9 (أنت X)", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "d6 / 2d20 / coin / pick a,b,c": "d6 / 2d20 / coin / pick a,b,c", "file": "الملف", "folder": "المجلد", "logo image (PNG)": "صورة الشعار (PNG)", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "music (optional)": "الموسيقى (اختياري)", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "result(s)": "نتيجة", "score": "النتيجة", "subtitle": "ترجمة", "tools  •  type a number": "أداة  •  اكتب رقم", "tries!": "محاولة!", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "w a s d (0 = back)": "w a s d (0 = رجوع)", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'Games  |  ألعاب'
SUBS = [('SnakeGame', 'SnakeGame', 'import curses\n\ndef game(s):\n    curses.curs_set(0)\n    s.timeout(110)\n    h, w = s.getmaxyx()\n    snake = [(h // 2, w // 4 + i) for i in range(3, 0, -1)]\n    d = (0, 1)\n    food = (h // 2, w // 2)\n    score = 0\n    keys = {curses.KEY_UP: (-1, 0), curses.KEY_DOWN: (1, 0), curses.KEY_LEFT: (0, -1), curses.KEY_RIGHT: (0, 1), ord(\'w\'): (-1, 0), ord(\'s\'): (1, 0), ord(\'a\'): (0, -1), ord(\'d\'): (0, 1)}\n    while True:\n        k = s.getch()\n        if k == ord(\'q\'):\n            break\n        if k in keys and (keys[k][0] != -d[0] or keys[k][1] != -d[1]):\n            d = keys[k]\n        head = (snake[0][0] + d[0], snake[0][1] + d[1])\n        if head in snake or not (1 <= head[0] < h - 1 and 0 <= head[1] < w - 1):\n            break\n        snake.insert(0, head)\n        if head == food:\n            score += 1\n            while food in snake:\n                food = (random.randint(1, h - 2), random.randint(0, w - 2))\n        else:\n            snake.pop()\n        s.erase()\n        s.addstr(0, 0, f\' M7L SNAKE  score {score}  (w a s d / arrows, q quit) \'[:w - 1])\n        s.addstr(food[0], food[1], \'●\')\n        for y, x in snake:\n            s.addstr(y, x, \'█\')\n        s.refresh()\n    return score\n\ndef main():\n    sc = curses.wrapper(game)\n    print(f"\\n  {G}{BOLD}{_t(\'Game over – score \')}{sc}{W}")\nmain()\n'), ('Game2048', 'Game2048', 'def move(b):\n    out, sc = ([], 0)\n    for r in b:\n        t = [x for x in r if x]\n        i = 0\n        n = []\n        while i < len(t):\n            if i + 1 < len(t) and t[i] == t[i + 1]:\n                n.append(t[i] * 2)\n                sc += t[i] * 2\n                i += 2\n            else:\n                n.append(t[i])\n                i += 1\n        out.append(n + [0] * (4 - len(n)))\n    return (out, sc)\n\ndef rot(b):\n    return [list(r) for r in zip(*b[::-1])]\n\ndef add(b):\n    e = [(i, j) for i in range(4) for j in range(4) if not b[i][j]]\n    if e:\n        i, j = random.choice(e)\n        b[i][j] = 4 if random.random() < 0.1 else 2\n\ndef main():\n    b = [[0] * 4 for _ in range(4)]\n    add(b)\n    add(b)\n    score = 0\n    cols = {0: C, 2: W, 4: Y, 8: G, 16: G, 32: B, 64: M, 128: R, 256: R, 512: R, 1024: Y, 2048: G}\n    while True:\n        os.system(\'clear\')\n        print(f"  {BOLD}M7L 2048{W}{_t(\'   score \')}{score}\\n")\n        for r in b:\n            print(\'  \' + \' \'.join((f"{cols.get(x, R)}{(str(x) if x else \'·\'):>5}{W}" for x in r)) + \'\\n\')\n        k = ask(_t(\'w a s d (0 = back)\')).lower()\n        if k == \'q\':\n            break\n        n = {\'a\': 0, \'s\': 1, \'d\': 2, \'w\': 3}.get(k)\n        if n is None:\n            continue\n        t = b\n        for _ in range(n):\n            t = rot(t)\n        t, sc = move(t)\n        for _ in range((4 - n) % 4):\n            t = rot(t)\n        if t != b:\n            b = t\n            score += sc\n            add(b)\n        if any((2048 in r for r in b)):\n            ok(_t(\'2048! You win\'))\n            break\nmain()\n'), ('TicTacToe', 'TicTacToe', 'WINS = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]\n\ndef win(b, p):\n    return any((all((b[i] == p for i in w)) for w in WINS))\n\ndef best(b, p):\n    o = \'O\' if p == \'X\' else \'X\'\n    if win(b, \'O\'):\n        return (1, None)\n    if win(b, \'X\'):\n        return (-1, None)\n    if \' \' not in b:\n        return (0, None)\n    res = []\n    for i in range(9):\n        if b[i] == \' \':\n            b[i] = p\n            s, _ = best(b, o)\n            b[i] = \' \'\n            res.append((s, i))\n    return max(res) if p == \'O\' else min(res)\n\ndef draw(b):\n    os.system(\'clear\')\n    for r in range(3):\n        print(\'   \' + \' │ \'.join(((G if c == \'X\' else R if c == \'O\' else C) + (c if c != \' \' else str(r * 3 + j + 1)) + W for j, c in enumerate(b[r * 3:r * 3 + 3]))))\n        if r < 2:\n            print(\'  ───┼───┼───\')\n\ndef main():\n    b = [\' \'] * 9\n    while True:\n        draw(b)\n        m = ask(_t(\'Your move 1-9 (you are X)\'))\n        if not m.isdigit() or not 1 <= int(m) <= 9 or b[int(m) - 1] != \' \':\n            continue\n        b[int(m) - 1] = \'X\'\n        if win(b, \'X\') or \' \' not in b:\n            break\n        b[best(b, \'O\')[1]] = \'O\'\n        if win(b, \'O\'):\n            break\n    draw(b)\n    print(f"\\n  {BOLD}{(_t(\'You win!\') if win(b, \'X\') else _t(\'M7L AI wins!\') if win(b, \'O\') else _t(\'Draw!\'))}{W}")\nmain()\n'), ('TriviaQuiz', 'Trivia quiz', 'import html as H\n\ndef main():\n    banner(_t(\'Trivia quiz\'), _t(\'Questions from Open Trivia DB\'))\n    d = jget(\'https://opentdb.com/api.php?amount=10&type=multiple\')\n    score = 0\n    for i, q in enumerate(d[\'results\'], 1):\n        opts = q[\'incorrect_answers\'] + [q[\'correct_answer\']]\n        random.shuffle(opts)\n        print(f"\\n {Y}{i}. [{H.unescape(q[\'category\'])}]{W} {BOLD}{H.unescape(q[\'question\'])}{W}")\n        for j, o in enumerate(opts, 1):\n            print(f\'    {j}) {H.unescape(o)}\')\n        a = ask(_t(\'Answer 1-4\'))\n        if a.isdigit() and 0 < int(a) <= 4 and (opts[int(a) - 1] == q[\'correct_answer\']):\n            score += 1\n            ok(_t(\'Correct!\'))\n        else:\n            err(_t(\'Answer: \') + H.unescape(q[\'correct_answer\']))\n    print(f"\\n {G}{BOLD}{_t(\'Score: \')}{score}/10{W}")\nmain()\n'), ('TypingTest', 'Typing speed test', "TEXTS = ['the quick brown fox jumps over the lazy dog while the sun sets slowly behind the hills', 'practice makes progress and small steps every day lead to big results over time', 'a terminal is a powerful tool when you learn the commands and use them with care', 'never share your passwords and always enable two factor authentication on accounts']\n\ndef main():\n    banner(_t('Typing speed test'))\n    while True:\n        t = random.choice(TEXTS)\n        print(f'\\n  {C}{t}{W}\\n')\n        input(f'{Y}Press Enter, then type the text...{W}')\n        t0 = time.time()\n        s = input('> ')\n        dt_ = time.time() - t0\n        correct = sum((1 for a, b in zip(s, t) if a == b))\n        kv(_t('Speed'), f'{len(s.split()) / dt_ * 60:.0f} WPM')\n        kv(_t('Accuracy'), f'{correct / len(t) * 100:.0f}%')\n        if not again():\n            break\nmain()\n"), ('MathPractice', 'Mental math practice', "def main():\n    banner(_t('Mental math practice'), _t('10 questions – how fast are you?'))\n    lvl = int(ask(_t('Level 1-3 [1]')) or 1)\n    good = 0\n    t0 = time.time()\n    for i in range(10):\n        a, b = (random.randint(2, 10 ** lvl), random.randint(2, 10 ** lvl))\n        op = random.choice('+-*')\n        if op == '*':\n            b = random.randint(2, 12 * lvl)\n        r = eval(f'{a}{op}{b}')\n        x = ask(f'{i + 1}) {a} {op} {b} =')\n        if x.lstrip('-').isdigit() and int(x) == r:\n            good += 1\n            ok('✔')\n        else:\n            err(f'{r}')\n    kv(_t('Score'), f'{good}/10 in {time.time() - t0:.0f}s')\nmain()\n"), ('NumberGuess', 'Guess the number', 'def main():\n    banner(_t(\'Guess the number\'))\n    n = random.randint(1, 100)\n    tries = 0\n    while True:\n        g = ask(_t(\'Guess 1-100\'))\n        if not g.isdigit():\n            continue\n        tries += 1\n        g = int(g)\n        if g == n:\n            ok(f"{_t(\'Correct in \')}{tries}{_t(\' tries!\')}")\n            break\n        print(f"  {Y}{(_t(\'Higher ↑\') if g < n else _t(\'Lower ↓\'))}{W}")\nmain()\n'), ('DiceCoin', 'Dice, coin & random picker', "def run(s):\n    sr = random.SystemRandom()\n    s = s.lower().strip()\n    if s == 'coin':\n        kv(_t('Coin'), sr.choice(['Heads / ملك', 'Tails / كتابة']))\n    elif s.startswith('pick'):\n        kv(_t('Picked'), sr.choice([x.strip() for x in s[4:].split(',') if x.strip()]))\n    else:\n        n, _, f = s.partition('d')\n        r = [sr.randint(1, int(f)) for _ in range(int(n or 1))]\n        kv(_t('Rolls'), r)\n        kv(_t('Total'), sum(r))\n\ndef main():\n    banner(_t('Dice, coin & random picker'), '')\n    loop('d6 / 2d20 / coin / pick a,b,c', run, False)\nmain()\n")]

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
