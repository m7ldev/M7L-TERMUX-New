#!/data/data/com.termux/files/usr/bin/python
# M7L TEAM TOOLS - SocialProfiles
import os, sys, shutil, subprocess


def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = {"('q' to quit)": "('q' للخروج)", "(0 = back)": "(0 = رجوع)", "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)", "(b = back)": "(b = رجوع)", "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)", "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)", "(showing Download for now)": "(يعرض مجلد Download حالياً)", "(this folder)": "(هذا المجلد)", ") – allow storage permission in Settings": ") – اسمح بصلاحية التخزين من الإعدادات", "About": "نبذة", "Account": "الحساب", "Active now": "النشطين الحين", "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'", "Author": "المؤلف", "Author URL": "رابط المؤلف", "Bio": "النبذة", "Bluesky profile": "حساب Bluesky", "Bot": "بوت", "Can't open the folder (": "ما قدرت أفتح المجلد (", "Channel username (without @)": "اسم القناة (بدون @)", "Choose": "اختر", "Choose (0 = back)": "اختر (0 = رجوع)", "Choose a number from the list": "اختر رقم من القائمة", "Comment karma": "نقاط التعليقات", "Comments": "التعليقات", "Company": "الشركة", "Created": "تاريخ الإنشاء", "Created (unix)": "الإنشاء (unix)", "DEV.to developer profile": "حساب مطور DEV.to", "DEV.to username": "اسم مستخدم DEV.to", "Date": "التاريخ", "Description": "الوصف", "Display name": "الاسم الظاهر", "Email address": "عنوان الإيميل", "Employee": "موظف", "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع", "Enter = back to menu": "Enter = رجوع للقائمة", "Enter = use this folder": "Enter = استخدم هذا المجلد", "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)", "Exit": "خروج", "Fetching": "جاري جلب", "Finds public profiles that use a username": "يلقى الحسابات العامة اللي تستخدم اسم مستخدم", "Folder not found": "المجلد غير موجود", "Folder:": "المجلد:", "Followers": "المتابِعين", "Following": "يتابِع", "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>", "Found on": "موجود في", "Gravatar public profile from email": "حساب Gravatar العام من الإيميل", "HN username": "اسم مستخدم HN", "Hacker News search": "بحث Hacker News", "Hacker News user": "مستخدم Hacker News", "Handle": "المعرّف", "Handle (e.g. name.bsky.social)": "المعرّف (مثل name.bsky.social)", "ID": "المعرّف", "Instagram:": "انستقرام:", "Joined": "انضم", "Karma": "النقاط", "Keybase identity proofs": "إثباتات هوية Keybase", "Keybase username": "اسم مستخدم Keybase", "Link": "الرابط", "Link karma": "نقاط الروابط", "Location": "الموقع", "Mastodon / Fediverse lookup": "البحث في Mastodon / Fediverse", "Medium": "متوسط", "NSFW": "محتوى +18", "Name": "الاسم", "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)", "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني", "Number (0 = back)": "الرقم (0 = رجوع)", "Number of the": "رقم", "Only shows what the owner made public": "يعرض بس اللي خلاه صاحبه عام", "Photo": "الصورة", "Points": "النقاط", "Posts": "المنشورات", "Press Enter": "اضغط Enter", "Profile": "الحساب", "Profile bio": "نبذة الحساب", "Provider": "المزوّد", "Reddit post search": "بحث منشورات Reddit", "Reddit public profile": "حساب Reddit العام", "Reddit username": "اسم مستخدم Reddit", "Results are a hint: a match can be a different person with the same name.": "النتائج مجرد تلميح: ممكن يكون شخص ثاني بنفس الاسم.", "Save results? (y/N)": "تحفظ النتائج؟ (y/N)", "Save results? (y/n)": "تحفظ النتائج؟ (y/n)", "Saved": "تم الحفظ", "Saved →": "تم الحفظ ←", "Saved:": "تم الحفظ:", "Saving to:": "الحفظ في:", "Score": "النتيجة", "Search words": "كلمات البحث", "Service": "الخدمة", "Size": "الحجم", "Submissions": "المشاركات", "Subreddit info": "معلومات Subreddit", "Subreddit name": "اسم الـ Subreddit", "Subscribers": "المشتركين", "Summary": "الملخص", "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك", "Telegram public channel preview": "معاينة قناة تيليجرام عامة", "Telegram:": "تيليجرام:", "Thumbnail": "الصورة المصغرة", "Title": "العنوان", "Type": "النوع", "URL": "الرابط", "URL (YouTube, Vimeo, X, TikTok, SoundCloud...)": "الرابط (يوتيوب، Vimeo، X، تيك توك، SoundCloud...)", "Units:": "الوحدات:", "Use user@instance (e.g. Gargron@mastodon.social)": "استخدم user@instance (مثل Gargron@mastodon.social)", "Username": "اسم المستخدم", "Username Search": "البحث عن اسم مستخدم", "Username search on 70+ sites (no libraries)": "البحث عن اسم مستخدم في 70+ موقع (بدون مكتبات)", "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12", "Verified": "موثّق", "Video / post info via oEmbed": "معلومات فيديو / منشور عبر oEmbed", "Website": "الموقع", "audio": "الصوت", "audio / music": "الصوت / الموسيقى", "audio / video": "صوت / فيديو", "file": "الملف", "folder": "المجلد", "logo image (PNG)": "صورة الشعار (PNG)", "more fields (save to see all)": "حقول ثانية (احفظ عشان تشوف الكل)", "music (optional)": "الموسيقى (اختياري)", "no response": "ما فيه رد", "not available": "غير متاح", "not found": "غير موجود", "of": "من", "photo": "الصورة", "picture": "الصورة", "picture / video": "صورة / فيديو", "profile(s) found": "حساب تم إيجاده", "result(s)": "نتيجة", "sites (always verify manually)": "موقع (تأكد بنفسك دائماً)", "subtitle": "ترجمة", "tools  •  type a number": "أداة  •  اكتب رقم", "video": "الفيديو", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "⬅ Back": "⬅ رجوع", "📁 Folder:": "📁 المجلد:"}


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
SUITE_TITLE = 'Public social profiles  |  الحسابات العامة'
SUBS = [('UsernameHunter', 'Username search on 70+ sites (no libraries)', 'from concurrent.futures import ThreadPoolExecutor\nSITES = {\'GitHub\': \'https://github.com/{}\', \'GitLab\': \'https://gitlab.com/{}\', \'Instagram\': \'https://www.instagram.com/{}/\', \'X / Twitter\': \'https://x.com/{}\', \'TikTok\': \'https://www.tiktok.com/@{}\', \'YouTube\': \'https://www.youtube.com/@{}\', \'Reddit\': \'https://www.reddit.com/user/{}/about.json\', \'Telegram\': \'https://t.me/{}\', \'Snapchat\': \'https://www.snapchat.com/add/{}\', \'Pinterest\': \'https://www.pinterest.com/{}/\', \'Twitch\': \'https://www.twitch.tv/{}\', \'Medium\': \'https://medium.com/@{}\', \'Dev.to\': \'https://dev.to/{}\', \'Behance\': \'https://www.behance.net/{}\', \'Dribbble\': \'https://dribbble.com/{}\', \'SoundCloud\': \'https://soundcloud.com/{}\', \'Spotify\': \'https://open.spotify.com/user/{}\', \'Steam\': \'https://steamcommunity.com/id/{}\', \'Keybase\': \'https://keybase.io/{}\', \'HackerNews\': \'https://hacker-news.firebaseio.com/v0/user/{}.json\', \'Patreon\': \'https://www.patreon.com/{}\', \'Vimeo\': \'https://vimeo.com/{}\', \'Flickr\': \'https://www.flickr.com/people/{}\', \'Tumblr\': \'https://{}.tumblr.com\', \'WordPress\': \'https://{}.wordpress.com\', \'Blogger\': \'https://{}.blogspot.com\', \'Linktree\': \'https://linktr.ee/{}\', \'About.me\': \'https://about.me/{}\', \'Gravatar\': \'https://en.gravatar.com/{}\', \'Chess.com\': \'https://api.chess.com/pub/player/{}\', \'Lichess\': \'https://lichess.org/api/user/{}\', \'Kaggle\': \'https://www.kaggle.com/{}\', \'HackerOne\': \'https://hackerone.com/{}\', \'Bugcrowd\': \'https://bugcrowd.com/{}\', \'TryHackMe\': \'https://tryhackme.com/p/{}\', \'LeetCode\': \'https://leetcode.com/u/{}/\', \'Codeforces\': \'https://codeforces.com/profile/{}\', \'Replit\': \'https://replit.com/@{}\', \'npm\': \'https://www.npmjs.com/~{}\', \'PyPI\': \'https://pypi.org/user/{}/\', \'DockerHub\': \'https://hub.docker.com/v2/users/{}\', \'Bitbucket\': \'https://bitbucket.org/{}/\', \'SourceForge\': \'https://sourceforge.net/u/{}/\', \'Codepen\': \'https://codepen.io/{}\', \'Mastodon.social\': \'https://mastodon.social/@{}\', \'Bluesky\': \'https://bsky.app/profile/{}.bsky.social\', \'Threads\': \'https://www.threads.net/@{}\', \'Quora\': \'https://www.quora.com/profile/{}\', \'VK\': \'https://vk.com/{}\', \'OK.ru\': \'https://ok.ru/{}\', \'Imgur\': \'https://imgur.com/user/{}\', \'Giphy\': \'https://giphy.com/{}\', \'DeviantArt\': \'https://www.deviantart.com/{}\', \'ArtStation\': \'https://www.artstation.com/{}\', \'500px\': \'https://500px.com/p/{}\', \'Unsplash\': \'https://unsplash.com/@{}\', \'Last.fm\': \'https://www.last.fm/user/{}\', \'Mixcloud\': \'https://www.mixcloud.com/{}/\', \'Bandcamp\': \'https://{}.bandcamp.com\', \'Discogs\': \'https://www.discogs.com/user/{}\', \'Goodreads\': \'https://www.goodreads.com/{}\', \'Letterboxd\': \'https://letterboxd.com/{}/\', \'MyAnimeList\': \'https://myanimelist.net/profile/{}\', \'Roblox\': \'https://www.roblox.com/user.aspx?username={}\', \'Xbox\': \'https://xboxgamertag.com/search/{}\', \'Etsy\': \'https://www.etsy.com/shop/{}\', \'eBay\': \'https://www.ebay.com/usr/{}\', \'Fiverr\': \'https://www.fiverr.com/{}\', \'Freelancer\': \'https://www.freelancer.com/u/{}\', \'ProductHunt\': \'https://www.producthunt.com/@{}\', \'Slideshare\': \'https://www.slideshare.net/{}\', \'Wattpad\': \'https://www.wattpad.com/user/{}\', \'Duolingo\': \'https://www.duolingo.com/profile/{}\'}\nNOT_FOUND = (\'page not found\', \'user not found\', "doesn\'t exist", "isn\'t available", \'not available\', \'no such user\', \'this account doesn\', \'sorry, this page\', \'"error"\', \'404\')\n\ndef check(item, user):\n    name, url = item\n    u = url.format(user)\n    try:\n        req = urllib.request.Request(u, headers={\'User-Agent\': \'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124 Safari/537.36\', \'Accept-Language\': \'en\'})\n        with urllib.request.urlopen(req, timeout=12) as r:\n            body = r.read(60000).decode(\'utf-8\', \'replace\').lower()\n            if r.status == 200 and body.strip() not in (\'null\', \'\') and (not any((x in body[:6000] for x in NOT_FOUND[:8]))):\n                return (name, u, True)\n    except urllib.error.HTTPError:\n        return (name, u, False)\n    except Exception:\n        return (name, u, None)\n    return (name, u, False)\n\ndef run(user):\n    user = user.strip().lstrip(\'@\')\n    found = []\n    with ThreadPoolExecutor(24) as ex:\n        for name, u, st in ex.map(lambda it: check(it, user), SITES.items()):\n            if st:\n                found.append(f\'{name}: {u}\')\n                print(f\'  {G}✔ {name:<16}{W} {u}\')\n    ok(f"{_t(\'Found on \')}{len(found)}{_t(\' of \')}{len(SITES)}{_t(\' sites (always verify manually)\')}")\n    if found and ask(_t(\'Save results? (y/N)\')).lower() == \'y\':\n        save(f\'username_{user}.txt\', \'\\n\'.join(found))\n\ndef main():\n    banner(_t(\'Username search on 70+ sites (no libraries)\'), \'\')\n    loop(\'Username\', run, False)\nmain()\n'), ('UsernameSearch', 'Username Search', 'import requests\nfrom concurrent.futures import ThreadPoolExecutor\nSITES = {\'GitHub\': \'https://github.com/{}\', \'GitLab\': \'https://gitlab.com/{}\', \'Instagram\': \'https://www.instagram.com/{}/\', \'TikTok\': \'https://www.tiktok.com/@{}\', \'X (Twitter)\': \'https://x.com/{}\', \'Reddit\': \'https://www.reddit.com/user/{}/about.json\', \'YouTube\': \'https://www.youtube.com/@{}\', \'Twitch\': \'https://www.twitch.tv/{}\', \'Telegram\': \'https://t.me/{}\', \'Pinterest\': \'https://www.pinterest.com/{}/\', \'SoundCloud\': \'https://soundcloud.com/{}\', \'Medium\': \'https://medium.com/@{}\', \'Dev.to\': \'https://dev.to/{}\', \'Keybase\': \'https://keybase.io/{}\', \'Replit\': \'https://replit.com/@{}\', \'Steam\': \'https://steamcommunity.com/id/{}\', \'Vimeo\': \'https://vimeo.com/{}\', \'Behance\': \'https://www.behance.net/{}\', \'Dribbble\': \'https://dribbble.com/{}\', \'Patreon\': \'https://www.patreon.com/{}\', \'Linktree\': \'https://linktr.ee/{}\', \'Snapchat\': \'https://www.snapchat.com/add/{}\', \'Spotify\': \'https://open.spotify.com/user/{}\', \'Chess.com\': \'https://www.chess.com/member/{}\', \'Duolingo\': \'https://www.duolingo.com/profile/{}\', \'Facebook\': \'https://www.facebook.com/{}\', \'Threads\': \'https://www.threads.net/@{}\', \'Tumblr\': \'https://{}.tumblr.com\', \'Flickr\': \'https://www.flickr.com/people/{}\', \'Mastodon (social)\': \'https://mastodon.social/@{}\', \'Bluesky\': \'https://bsky.app/profile/{}.bsky.social\', \'Kick\': \'https://kick.com/{}\', \'Rumble\': \'https://rumble.com/user/{}\', \'DailyMotion\': \'https://www.dailymotion.com/{}\', \'Bandcamp\': \'https://{}.bandcamp.com\', \'Last.fm\': \'https://www.last.fm/user/{}\', \'Mixcloud\': \'https://www.mixcloud.com/{}/\', \'Goodreads\': \'https://www.goodreads.com/{}\', \'Wattpad\': \'https://www.wattpad.com/user/{}\', \'Quora\': \'https://www.quora.com/profile/{}\', \'HackerNews\': \'https://news.ycombinator.com/user?id={}\', \'Product Hunt\': \'https://www.producthunt.com/@{}\', \'Kaggle\': \'https://www.kaggle.com/{}\', \'LeetCode\': \'https://leetcode.com/u/{}/\', \'Codeforces\': \'https://codeforces.com/profile/{}\', \'HackerOne\': \'https://hackerone.com/{}\', \'Bugcrowd\': \'https://bugcrowd.com/{}\', \'TryHackMe\': \'https://tryhackme.com/p/{}\', \'Docker Hub\': \'https://hub.docker.com/u/{}\', \'npm\': \'https://www.npmjs.com/~{}\', \'PyPI\': \'https://pypi.org/user/{}/\', \'Bitbucket\': \'https://bitbucket.org/{}/\', \'SourceForge\': \'https://sourceforge.net/u/{}/profile\', \'About.me\': \'https://about.me/{}\', \'Gravatar\': \'https://en.gravatar.com/{}\', \'Imgur\': \'https://imgur.com/user/{}\', \'DeviantArt\': \'https://www.deviantart.com/{}\', \'ArtStation\': \'https://www.artstation.com/{}\', \'500px\': \'https://500px.com/p/{}\', \'Unsplash\': \'https://unsplash.com/@{}\', \'Etsy\': \'https://www.etsy.com/shop/{}\', \'eBay\': \'https://www.ebay.com/usr/{}\', \'Fiverr\': \'https://www.fiverr.com/{}\', \'Freelancer\': \'https://www.freelancer.com/u/{}\', \'Roblox\': \'https://www.roblox.com/user.aspx?username={}\', \'Lichess\': \'https://lichess.org/@/{}\', \'Xbox (gamertag)\': \'https://xboxgamertag.com/search/{}\', \'Trello\': \'https://trello.com/{}\', \'Slideshare\': \'https://www.slideshare.net/{}\', \'Scribd\': \'https://www.scribd.com/{}\', \'Ko-fi\': \'https://ko-fi.com/{}\', \'BuyMeACoffee\': \'https://www.buymeacoffee.com/{}\', \'Cash App\': \'https://cash.app/${}\', \'Venmo\': \'https://account.venmo.com/u/{}\'}\nHEAD = {\'User-Agent\': \'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/124 Mobile Safari/537.36\'}\n\ndef check(item, user):\n    site, url = item\n    u = url.format(user)\n    try:\n        r = requests.get(u, headers=HEAD, timeout=10, allow_redirects=True)\n        found = r.status_code == 200 and user.lower() in r.text.lower()\n        return (site, u.replace(\'/about.json\', \'\'), found, r.status_code)\n    except Exception:\n        return (site, u, None, 0)\n\ndef main():\n    banner(_t(\'Username Search\'), _t(\'Finds public profiles that use a username\'))\n    user = ask(_t(\'Username\'))\n    if not user:\n        return\n    print()\n    hits = []\n    with ThreadPoolExecutor(max_workers=12) as ex:\n        for site, url, found, code in ex.map(lambda i: check(i, user), SITES.items()):\n            if found:\n                print(f\'{G}[+] {site:12}{W} {url}\')\n                hits.append(f\'{site}: {url}\')\n            elif found is None:\n                print(f"{Y}[?] {site:12}{W}{_t(\' no response\')}")\n            else:\n                print(f"{R}[-] {site:12}{W}{_t(\' not found\')}")\n    print()\n    ok(f"{len(hits)}{_t(\' profile(s) found\')}")\n    if hits and ask(_t(\'Save results? (y/n)\')).lower() == \'y\':\n        p = os.path.join(out_dir(), f\'username_{user}.txt\')\n        open(p, \'w\').write(\'\\n\'.join(hits) + \'\\n\')\n        ok(f"{_t(\'Saved → \')}{p}")\n    info(_t(\'Results are a hint: a match can be a different person with the same name.\'))\nmain()\n'), ('RedditUser', 'Reddit public profile', 'URL = \'https://www.reddit.com/user/{q}/about.json\'\nFIELDS = [(_t(\'Name\'), \'data.name\'), (_t(\'Created (unix)\'), \'data.created_utc\'), (_t(\'Link karma\'), \'data.link_karma\'), (_t(\'Comment karma\'), \'data.comment_karma\'), (_t(\'Verified\'), \'data.verified\'), (_t(\'Employee\'), \'data.is_employee\'), (_t(\'Profile bio\'), \'data.subreddit.public_description\')]\nITEMS = None\nITEM_FIELDS = []\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Reddit public profile\'), \'\')\n    while True:\n        q = ask(_t(\'Reddit username\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'RedditUser\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('SubredditInfo', 'Subreddit info', 'URL = \'https://www.reddit.com/r/{q}/about.json\'\nFIELDS = [(_t(\'Title\'), \'data.title\'), (_t(\'Subscribers\'), \'data.subscribers\'), (_t(\'Active now\'), \'data.active_user_count\'), (_t(\'Created (unix)\'), \'data.created_utc\'), (_t(\'NSFW\'), \'data.over18\'), (_t(\'Description\'), \'data.public_description\')]\nITEMS = None\nITEM_FIELDS = []\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Subreddit info\'), \'\')\n    while True:\n        q = ask(_t(\'Subreddit name\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'SubredditInfo\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('RedditSearch', 'Reddit post search', 'URL = \'https://www.reddit.com/search.json?limit=20&sort=relevance&q={q}\'\nFIELDS = []\nITEMS = \'data.children\'\nITEM_FIELDS = [(_t(\'Title\'), \'data.title\'), (\'Subreddit\', \'data.subreddit\'), (_t(\'Score\'), \'data.score\'), (_t(\'Comments\'), \'data.num_comments\'), (_t(\'Link\'), \'data.url\')]\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Reddit post search\'), \'\')\n    while True:\n        q = ask(_t(\'Search words\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'RedditSearch\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('HackerNewsUser', 'Hacker News user', 'URL = \'https://hacker-news.firebaseio.com/v0/user/{q}.json\'\nFIELDS = [(_t(\'ID\'), \'id\'), (_t(\'Karma\'), \'karma\'), (_t(\'Created (unix)\'), \'created\'), (_t(\'About\'), \'about\'), (_t(\'Submissions\'), \'submitted\')]\nITEMS = None\nITEM_FIELDS = []\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Hacker News user\'), \'\')\n    while True:\n        q = ask(_t(\'HN username\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'HackerNewsUser\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('HackerNewsSearch', 'Hacker News search', 'URL = \'https://hn.algolia.com/api/v1/search?hitsPerPage=20&query={q}\'\nFIELDS = []\nITEMS = \'hits\'\nITEM_FIELDS = [(_t(\'Title\'), \'title\'), (_t(\'Points\'), \'points\'), (_t(\'Author\'), \'author\'), (_t(\'Date\'), \'created_at\'), (_t(\'URL\'), \'url\')]\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Hacker News search\'), \'\')\n    while True:\n        q = ask(_t(\'Search words\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'HackerNewsSearch\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('BlueskyProfile', 'Bluesky profile', 'URL = \'https://public.api.bsky.app/xrpc/app.bsky.actor.getProfile?actor={q}\'\nFIELDS = [(_t(\'Name\'), \'displayName\'), (_t(\'Handle\'), \'handle\'), (\'DID\', \'did\'), (_t(\'Followers\'), \'followersCount\'), (_t(\'Following\'), \'followsCount\'), (_t(\'Posts\'), \'postsCount\'), (_t(\'Created\'), \'createdAt\'), (_t(\'Bio\'), \'description\')]\nITEMS = None\nITEM_FIELDS = []\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Bluesky profile\'), \'\')\n    while True:\n        q = ask(_t(\'Handle (e.g. name.bsky.social)\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'BlueskyProfile\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('MastodonLookup', 'Mastodon / Fediverse lookup', "def run(q):\n    q = q.lstrip('@')\n    if '@' not in q:\n        err(_t('Use user@instance (e.g. Gargron@mastodon.social)'))\n        return\n    user, inst = q.split('@', 1)\n    d = jget(f'https://{inst}/api/v1/accounts/lookup?acct={urllib.parse.quote(user)}')\n    for lab, k in (('Name', 'display_name'), ('Account', 'acct'), ('Followers', 'followers_count'), ('Following', 'following_count'), ('Posts', 'statuses_count'), ('Created', 'created_at'), ('Last post', 'last_status_at'), ('Bot', 'bot'), ('URL', 'url'), ('Bio', 'note')):\n        kv(lab, short(d.get(k, '-'), 90))\n    for f in d.get('fields', []):\n        kv('  ' + f.get('name', ''), short(f.get('value', ''), 80))\n\ndef main():\n    banner(_t('Mastodon / Fediverse lookup'))\n    loop('user@instance', run)\nmain()\n"), ('TelegramChannel', 'Telegram public channel preview', 'def run(s):\n    h = fetch(\'https://t.me/s/\' + s.strip().lstrip(\'@\'))\n    g = lambda p: (re.search(p, h, re.S) or [None, None])[1]\n    kv(_t(\'Title\'), short(g(\'tgme_channel_info_header_title[^>]*>(?:<span[^>]*>)?(.*?)<\') or \'-\'))\n    kv(_t(\'Description\'), short(g(\'tgme_channel_info_description[^>]*>(.*?)</div>\') or \'-\', 200))\n    for m in re.finditer(\'counter_value">([^<]+)</span>\\\\s*<span class="counter_type">([^<]+)\', h):\n        kv(m.group(2), m.group(1))\n    posts = re.findall(\'tgme_widget_message_text[^>]*>(.*?)</div>\', h, re.S)\n    for p in posts[-5:]:\n        print(f\'  {C}•{W} {short(p, 140)}\')\n\ndef main():\n    banner(_t(\'Telegram public channel preview\'), \'\')\n    loop(\'Channel username (without @)\', run, False)\nmain()\n'), ('KeybaseLookup', 'Keybase identity proofs', 'URL = \'https://keybase.io/_/api/1.0/user/lookup.json?usernames={q}\'\nFIELDS = [(_t(\'Name\'), \'them.0.profile.full_name\'), (_t(\'Bio\'), \'them.0.profile.bio\'), (_t(\'Location\'), \'them.0.profile.location\')]\nITEMS = \'them.0.proofs_summary.all\'\nITEM_FIELDS = [(_t(\'Service\'), \'proof_type\'), (_t(\'Account\'), \'nametag\'), (_t(\'URL\'), \'service_url\')]\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Keybase identity proofs\'), \'\')\n    while True:\n        q = ask(_t(\'Keybase username\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'KeybaseLookup\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('GravatarProfile', 'Gravatar public profile from email', 'URL = \'https://api.gravatar.com/v3/profiles/{q}\'\nFIELDS = [(_t(\'Display name\'), \'display_name\'), (_t(\'Location\'), \'location\'), (\'Job\', \'job_title\'), (_t(\'Company\'), \'company\'), (_t(\'About\'), \'description\'), (_t(\'Profile\'), \'profile_url\'), (_t(\'Photo\'), \'avatar_url\'), (\'Verified accounts\', \'verified_accounts\')]\nITEMS = None\nITEM_FIELDS = []\nTEXT = False\nHEADERS = {}\nQUOTE = False\nLIMIT = 15\nTRANSFORM = \'hashlib.sha256(q.strip().lower().encode()).hexdigest()\'\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Gravatar public profile from email\'), _t(\'Only shows what the owner made public\'))\n    while True:\n        q = ask(_t(\'Email address\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'GravatarProfile\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('DevToUser', 'DEV.to developer profile', 'URL = \'https://dev.to/api/users/by_username?url={q}\'\nFIELDS = [(_t(\'Name\'), \'name\'), (_t(\'Username\'), \'username\'), (_t(\'Summary\'), \'summary\'), (_t(\'Location\'), \'location\'), (_t(\'Website\'), \'website_url\'), (\'GitHub\', \'github_username\'), (\'Twitter\', \'twitter_username\'), (_t(\'Joined\'), \'joined_at\')]\nITEMS = None\nITEM_FIELDS = []\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'DEV.to developer profile\'), \'\')\n    while True:\n        q = ask(_t(\'DEV.to username\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'DevToUser\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n'), ('VideoInfo', 'Video / post info via oEmbed', 'URL = \'https://noembed.com/embed?url={q}\'\nFIELDS = [(_t(\'Title\'), \'title\'), (_t(\'Author\'), \'author_name\'), (_t(\'Author URL\'), \'author_url\'), (_t(\'Provider\'), \'provider_name\'), (_t(\'Type\'), \'type\'), (_t(\'Thumbnail\'), \'thumbnail_url\'), (_t(\'Size\'), \'width\')]\nITEMS = None\nITEM_FIELDS = []\nTEXT = False\nHEADERS = {}\nQUOTE = True\nLIMIT = 15\nTRANSFORM = None\nlast = {\'data\': None}\n\ndef run(q):\n    if TRANSFORM:\n        q = eval(TRANSFORM, {\'q\': q, \'hashlib\': hashlib, \'re\': re, \'urllib\': urllib})\n    url = URL.format(q=urllib.parse.quote(q, safe=\'\') if QUOTE else q)\n    info(_t(\'Fetching \') + url.split(\'?\')[0] + \' ...\')\n    if TEXT:\n        t = fetch(url, headers=HEADERS)\n        last[\'data\'] = t\n        print(t[:6000])\n        return\n    d = jget(url, headers=dict(HEADERS))\n    last[\'data\'] = d\n    print()\n    shown = False\n    for label, path in FIELDS:\n        v = dig(d, path.replace(\'{q}\', q))\n        if v not in (None, \'\', []):\n            kv(label, short(v, 1000 if _UI else 90))\n            shown = True\n    if ITEMS is not None:\n        lst = dig(d, ITEMS) if ITEMS else d\n        if isinstance(lst, list):\n            ok(f"{len(lst)}{_t(\' result(s)\')}")\n            for i, it in enumerate(lst[:LIMIT], 1):\n                parts = []\n                for label, path in ITEM_FIELDS:\n                    v = dig(it, path)\n                    if v not in (None, \'\', []):\n                        parts.append((label, v))\n                if parts:\n                    print(f\'\\n {R}{i:>2}.{W} {BOLD}{short(parts[0][1], 100)}{W}\')\n                    for label, v in parts[1:]:\n                        print(f\'     {Y}{label}{W}: {short(v, 100)}\')\n                else:\n                    print(f\' {R}{i:>2}.{W} {short(it)}\')\n            shown = True\n    if not shown:\n        show(d)\n\ndef main():\n    banner(_t(\'Video / post info via oEmbed\'), \'\')\n    while True:\n        q = ask(_t(\'URL (YouTube, Vimeo, X, TikTok, SoundCloud...)\') + _t(\'  (s = save, 0 = back)\'))\n        if q.lower() in (\'q\', \'exit\'):\n            break\n        if q.lower() == \'s\':\n            if last[\'data\'] is not None:\n                save(\'VideoInfo\' + time.strftime(\'_%Y%m%d_%H%M%S\') + (\'.txt\' if TEXT else \'.json\'), last[\'data\'] if TEXT else json.dumps(last[\'data\'], indent=2, ensure_ascii=False))\n            continue\n        if not q:\n            continue\n        try:\n            run(q)\n        except urllib.error.HTTPError as e:\n            err(f\'HTTP {e.code}: {e.reason}\')\n        except Exception as e:\n            err(str(e))\n        print()\nmain()\n')]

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
