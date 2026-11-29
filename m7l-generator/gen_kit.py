# M7L TEAM - toolkit generator (part 2): 300+ ready tools, standard library only.
# Every tool is a stand-alone main.py: it needs only Python (installed by
# Settings -> "Download basic tools"), no extra pip packages, no git clone.
import os, sys, json, textwrap

KIT = r'''
import json, math, time, socket, ssl, re, random, hashlib, base64, urllib.request, urllib.parse, urllib.error
UA = "Mozilla/5.0 (Linux; Android 14) M7L-Termux"


def _drop_dead_proxy():
    """A proxy variable points to a proxy that is not running -> remove it, so requests go direct."""
    p = os.environ.get("https_proxy") or os.environ.get("http_proxy") or os.environ.get("HTTPS_PROXY")
    m = re.match(r"^\w+://([^:/]+):(\d+)", p or "")
    if not m:
        return
    try:
        socket.create_connection((m.group(1), int(m.group(2))), 1.5).close()
    except Exception:
        for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "all_proxy", "M7L_TOR"):
            os.environ.pop(k, None)


_drop_dead_proxy()


def fetch(url, data=None, headers=None, timeout=25, raw=False, method=None):
    h = {"User-Agent": UA, "Accept": "*/*"}
    h.update(headers or {})
    if isinstance(data, dict):
        data = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        b = r.read()
    return b if raw else b.decode("utf-8", "replace")


def jget(url, **k):
    k.setdefault("headers", {})["Accept"] = "application/json"
    return json.loads(fetch(url, **k))


def save(name, text):
    p = os.path.join(out_dir(), name)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)
    ok(f"Saved: {p}")
    return p


def dig(o, path):
    for part in str(path).split("."):
        if part == "":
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
    v = re.sub(r"<[^>]+>", "", str(v)).replace("\n", " ").strip()
    return v if len(v) <= n else v[:n - 1] + "…"


def flat(o, pre="", out=None, depth=0):
    out = [] if out is None else out
    if isinstance(o, dict) and depth < 4:
        for k, v in o.items():
            flat(v, f"{pre}.{k}" if pre else str(k), out, depth + 1)
    elif isinstance(o, list) and depth < 4 and o and isinstance(o[0], (dict, list)):
        for i, v in enumerate(o[:5]):
            flat(v, f"{pre}[{i}]", out, depth + 1)
    else:
        out.append((pre or "value", o))
    return out


def show(o, limit=70):
    rows = [r for r in flat(o) if r[1] not in (None, "", [], {})]
    for k, v in rows[:limit]:
        print(f"  {Y}{k}{W}: {short(v)}")
    if len(rows) > limit:
        info(f"... {len(rows) - limit} more fields (save to see all)")


def kv(label, value, col=None):
    print(f"  {Y}{label:<22}{W} {col or G}{value}{W}")


_ask_plain = ask   # numbers: "0" stays a number here


def m7l_take_folder():
    """📁 button on the top bar: the app saved the chosen folder -> work there."""
    try:
        d = open(os.path.expanduser("~/.m7l/picked_folder"), encoding="utf-8").read().strip()
        os.chdir(d)
        print(f"\n  {G}📁 Folder: {d}{W}")
    except Exception as e:
        err(f"Folder: {e}")


def num(prompt, default=None):
    while True:
        s = _ask_plain(prompt + (f" [{default}]" if default is not None else ""))
        if s == "@@M7L_FOLDER":
            m7l_take_folder(); continue
        if s.lower() in ("q", "b", "exit", "quit", "back", "@@m7l_back"):
            sys.exit(0)
        if s == "" and default is not None:
            return float(default)
        try:
            return float(eval(s.replace("^", "**"), {"__builtins__": {}}, vars(math)))
        except Exception:
            err("Enter a number (you can use pi, e, sqrt(2), 2e3 ...)")


def fmt(x):
    if isinstance(x, bool):
        return str(x)
    if isinstance(x, (int, float)):
        if x != 0 and (abs(x) >= 1e9 or abs(x) < 1e-4):
            return f"{x:.6g}"
        return f"{x:,.6f}".rstrip("0").rstrip(".")
    return str(x)


def again():
    return ask("Enter = again, 0 = back").lower() not in ("q", "n", "exit", "quit")


def chosen_dir():
    """The folder picked with the 📁 button at the top (the tool restarts inside it)."""
    here = os.path.dirname(os.path.abspath(globals().get("__file__", ".")))
    cwd = os.getcwd()
    return cwd if os.path.abspath(cwd) != here and os.path.isdir(cwd) else None


def browse(exts=None, what="file", folders=False):
    """Numbered list of files (or sub-folders) in the 📁 folder. Returns a path or None."""
    d = chosen_dir()
    if not d:
        print(f"  {Y}📁 {_t('Tap the folder button at the top and choose the folder of your files')}{W}")
        print(f"  {C}   (showing Download for now){W}")
        d = "/sdcard/Download" if os.path.isdir("/sdcard/Download") else os.path.expanduser("~")
    else:
        print(f"  {G}📁 {d}{W}")
    try:
        names = os.listdir(d)
    except Exception as e:
        err(f"Can't open the folder ({e}) – allow storage permission in Settings"); return None
    if folders:
        items = [os.path.join(d, n) for n in names if os.path.isdir(os.path.join(d, n)) and not n.startswith(".")]
        items.sort(key=lambda p: p.lower())
        items = [d] + items
    else:
        items = [os.path.join(d, n) for n in names if os.path.isfile(os.path.join(d, n)) and not n.startswith(".")
                 and (not exts or n.lower().endswith(exts))]
        items.sort(key=lambda p: -os.path.getmtime(p))
    if not items:
        err(_t("Nothing here – tap 📁 and choose another folder")); return None
    for i, p in enumerate(items[:60], 1):
        if folders:
            print(f"  {R}{i:>2}{W}) {'(this folder) ' if p == d else ''}{os.path.basename(p) or p}/")
        else:
            size = os.path.getsize(p)
            sz = f"{size / 1048576:.1f} MB" if size > 1048576 else f"{size / 1024:.0f} KB"
            print(f"  {R}{i:>2}{W}) {short(os.path.basename(p), 52):<52} {C}{sz}{W}")
    c = ask("Number (0 = back)").strip().strip("'\"")
    if c.isdigit() and 0 < int(c) <= len(items[:60]):
        return items[int(c) - 1]
    p = os.path.expanduser(c)
    if c and os.path.exists(p):
        return p
    return None


def loop(prompt, fn, allow_empty=False):
    wants_file = any(w in prompt.lower() for w in ("file path", "photo path", "csv file", "markdown file", "path"))
    wants_dir = "folder" in prompt.lower() and not wants_file
    hint = "  (Enter = pick from 📁 folder, 0 = back)" if (wants_file or wants_dir) else "  (0 = back)"
    while True:
        s = ask(_t(prompt) + _t(hint))
        if s.lower() in ("q", "exit", "quit"):
            break
        if not s and wants_file:
            s = browse(None, "file") or ""
        elif not s and wants_dir:
            s = browse(None, "folder", folders=True) or ""
        if not s and not allow_empty:
            continue
        try:
            fn(s)
        except KeyboardInterrupt:
            print()
        except urllib.error.HTTPError as e:
            err(f"HTTP {e.code}: {e.reason}")
        except Exception as e:
            err(str(e))
        print()
'''

TOOLS = {}


def tool(cat, name, body):
    TOOLS[(cat, name)] = textwrap.dedent(body).strip() + "\n"


# ---------------------------------------------------------------- engines
def calc(cat, name, title, inputs, outputs, sub=""):
    """Formula tool. inputs: [(var, label[, default])]; outputs: [(label, python-expr, unit)]."""
    tool(cat, name, f'''
INPUTS = {inputs!r}
OUTPUTS = {outputs!r}


def main():
    banner({title!r}, {sub!r})
    while True:
        v = {{}}
        for it in INPUTS:
            v[it[0]] = num(it[1], it[2] if len(it) > 2 else None)
        print()
        env = dict(vars(math))
        env.update(v)
        for label, expr, unit in OUTPUTS:
            try:
                r = eval(expr, dict(env, __builtins__={{"abs": abs, "min": min, "max": max, "round": round, "sum": sum, "int": int, "float": float, "range": range}}))
                print(f"  {{Y}}{{label}}{{W}} = {{G}}{{BOLD}}{{fmt(r)}}{{W}} {{unit}}")
            except Exception as e:
                err(f"{{label}}: {{e}}")
        print()
        if not again():
            break


main()
''')


def conv(cat, name, title, units, temp=False):
    """Unit converter. units: {unit: factor_to_base}."""
    tool(cat, name, f'''
UNITS = {units!r}
TEMP = {temp!r}


def to_base(v, u):
    if TEMP:
        return {{"C": v, "F": (v - 32) * 5 / 9, "K": v - 273.15, "R": (v - 491.67) * 5 / 9}}[u]
    return v * UNITS[u]


def from_base(v, u):
    if TEMP:
        return {{"C": v, "F": v * 9 / 5 + 32, "K": v + 273.15, "R": (v + 273.15) * 9 / 5}}[u]
    return v / UNITS[u]


def main():
    banner({title!r}, "Units: " + ", ".join(UNITS))
    keys = {{k.lower(): k for k in UNITS}}
    while True:
        s = ask("Value and unit, e.g. 12 " + list(UNITS)[1] + "  ('q' to quit)")
        if s.lower() in ("q", "exit"):
            break
        m = re.match(r"^\\s*([-+0-9.eE]+)\\s*(.+?)\\s*$", s)
        if not m or m.group(2).lower() not in keys:
            err("Format: <number> <unit>")
            continue
        v, u = float(m.group(1)), keys[m.group(2).lower()]
        b = to_base(v, u)
        print()
        for k in UNITS:
            print(f"  {{G}}{{fmt(from_base(b, k)):>22}}{{W}}  {{Y}}{{k}}{{W}}")
        print()


main()
''')


def api(cat, name, title, url, prompt="Query", fields=None, items=None, item_fields=None,
        text=False, sub="", headers=None, quote=True, limit=15, transform=None):
    """JSON / text web lookup. url contains {q}. fields: [(label, path)]. items: path to a list."""
    tool(cat, name, f'''
URL = {url!r}
FIELDS = {fields or []!r}
ITEMS = {items!r}
ITEM_FIELDS = {item_fields or []!r}
TEXT = {text!r}
HEADERS = {headers or {}!r}
QUOTE = {quote!r}
LIMIT = {limit!r}
TRANSFORM = {transform!r}
last = {{"data": None}}


def run(q):
    if TRANSFORM:
        q = eval(TRANSFORM, {{"q": q, "hashlib": hashlib, "re": re, "urllib": urllib}})
    url = URL.format(q=urllib.parse.quote(q, safe="") if QUOTE else q)
    info("Fetching " + url.split("?")[0] + " ...")
    if TEXT:
        t = fetch(url, headers=HEADERS)
        last["data"] = t
        print(t[:6000])
        return
    d = jget(url, headers=dict(HEADERS))
    last["data"] = d
    print()
    shown = False
    for label, path in FIELDS:
        v = dig(d, path.replace("{{q}}", q))
        if v not in (None, "", []):
            kv(label, short(v, 90))
            shown = True
    if ITEMS is not None:
        lst = dig(d, ITEMS) if ITEMS else d
        if isinstance(lst, list):
            ok(f"{{len(lst)}} result(s)")
            for i, it in enumerate(lst[:LIMIT], 1):
                parts = []
                for label, path in ITEM_FIELDS:
                    v = dig(it, path)
                    if v not in (None, "", []):
                        parts.append((label, v))
                if parts:
                    print(f"\\n {{R}}{{i:>2}}.{{W}} {{BOLD}}{{short(parts[0][1], 100)}}{{W}}")
                    for label, v in parts[1:]:
                        print(f"     {{Y}}{{label}}{{W}}: {{short(v, 100)}}")
                else:
                    print(f" {{R}}{{i:>2}}.{{W}} {{short(it)}}")
            shown = True
    if not shown:
        show(d)


def main():
    banner({title!r}, {sub!r})
    while True:
        q = ask({prompt!r} + "  (s = save, 0 = back)")
        if q.lower() in ("q", "exit"):
            break
        if q.lower() == "s":
            if last["data"] is not None:
                save({name!r} + time.strftime("_%Y%m%d_%H%M%S") + (".txt" if TEXT else ".json"),
                     last["data"] if TEXT else json.dumps(last["data"], indent=2, ensure_ascii=False))
            continue
        if not q:
            continue
        try:
            run(q)
        except urllib.error.HTTPError as e:
            err(f"HTTP {{e.code}}: {{e.reason}}")
        except Exception as e:
            err(str(e))
        print()


main()
''')


def pyfn(cat, name, title, prompt, code, sub="", allow_empty=False):
    """Text-in -> result tool: code defines `def run(s):` that prints."""
    tool(cat, name, textwrap.dedent(code).strip() + f'''


def main():
    banner({title!r}, {sub!r})
    loop({prompt!r}, run, {allow_empty!r})


main()
''')


for f in ("specs_network.py", "specs_osint.py", "specs_other.py", "specs_extra.py", "specs_media.py", "specs_media2.py", "specs_more.py", "specs_net2.py", "specs_osint2.py", "suites.py"):
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), encoding="utf-8").read())

SUITE_RUNNER = r'''
class BackToMenu(Exception):
    pass


_menu_ask = ask
IN_SUB = [False]


class FolderChanged(Exception):
    pass


PICKING = [False]


def ask(prompt):
    if IN_SUB[0] and "back" not in prompt.lower() and "رجوع" not in prompt:
        prompt += _t("  (0 = back)")
    while True:
        s = _menu_ask(prompt)
        if s == "@@M7L_FOLDER":
            m7l_take_folder()
            if PICKING[0]:
                raise FolderChanged()
            continue
        if IN_SUB[0] and s.strip() in ("0", "@@M7L_BACK"):
            raise BackToMenu()
        return s


BASE = dict(globals())


LAST = os.path.expanduser("~/.m7l/last_tool.json")


def run_sub(code, name):
    try:
        os.makedirs(os.path.dirname(LAST), exist_ok=True)
        json.dump({"suite": SUITE_TITLE, "name": name, "t": time.time()}, open(LAST, "w"))
    except Exception:
        pass
    ns = dict(BASE)
    ns["__name__"] = "__m7l_sub__"
    IN_SUB[0] = True
    try:
        exec(compile(code, name, "exec"), ns)
    except (SystemExit, BackToMenu):
        pass
    except KeyboardInterrupt:
        print()
    except Exception as e:
        IN_SUB[0] = False
        err(f"{name}: {e}")
        ask("Enter = back to menu")
    IN_SUB[0] = False


def resume():
    """After choosing a folder with 📁 the tool restarts: reopen the tool you were using."""
    try:
        d = json.load(open(LAST))
        if d.get("suite") == SUITE_TITLE and time.time() - d.get("t", 0) < 600 and chosen_dir():
            for n, t, c in SUBS:
                if n == d.get("name"):
                    run_sub(c, n)
                    return
    except Exception:
        pass


def _stitle():
    p = [x.strip() for x in SUITE_TITLE.split("|")]
    return (p[1] if _AR and len(p) > 1 else p[0]) if len(p) > 1 else SUITE_TITLE


def menu():
    resume()
    while True:
        banner(_stitle(), f"{len(SUBS)} tools  •  type a number")
        half = (len(SUBS) + 1) // 2
        for i, (n, t, c) in enumerate(SUBS, 1):
            print(f"  {R}{BOLD}{i:>2}{W}) {_t(t)}")
        print(f"\n  {Y} 0{W}) {_t('Exit')}   {C}{_t('(inside a tool: 0 or the ⬅ button = back to this menu)')}{W}")
        print(f"\033]0;M7L SUITE {SUITE_TITLE.split('|')[0].strip()}\007", end="", flush=True)
        s = ask("Choose")
        if s.lower() in ("0", "q", "exit", "00", "@@m7l_back"):
            break
        if s.isdigit() and 1 <= int(s) <= len(SUBS):
            n, t, c = SUBS[int(s) - 1]
            run_sub(c, n)
        else:
            hits = [i for i, (n, t, c) in enumerate(SUBS) if s.lower() and s.lower() in (n + t + _t(t)).lower()]
            if len(hits) == 1:
                run_sub(SUBS[hits[0]][2], SUBS[hits[0]][0])
    print("\033]0;\007", end="", flush=True)


menu()
'''


def title_of(code, name):
    m = re.search(r"banner\((['\"])(.+?)\1", code)
    return m.group(2) if m else name


if __name__ == "__main__":
    import fnmatch, shutil, re
    ROOT = sys.argv[1]
    from gen_tools import PRELUDE  # also (re)writes the older single tools into ROOT
    import gen_tools as _gt
    for cat, names in REPLACED.items():
        for n in names:
            shutil.rmtree(os.path.join(ROOT, cat, n), ignore_errors=True)
    for _k in [k for k in TOOLS if k[1] in DROP]:
        del TOOLS[_k]
    import i18n
    SUITE_USED = {}
    used = set()
    total_subs = 0
    for cat, folder, title, pats in SUITES:
        subs = []
        for p in pats:
            if p.startswith("orig:"):
                body = _gt.TOOLS[(cat, p[5:])][0]
                code_t, u = i18n.transform(body)
                SUITE_USED.setdefault(folder, set()).update(u)
                subs.append((p[5:], title_of(body, p[5:]), code_t))
                continue
            hit = [k for k in TOOLS if k[0] == cat and fnmatch.fnmatchcase(k[1], p)] or [k for k in TOOLS if fnmatch.fnmatchcase(k[1], p)]
            assert hit, (folder, p)
            for k in hit:
                if k in used:
                    continue
                used.add(k)
                code_t, u = i18n.transform(TOOLS[k])
                SUITE_USED.setdefault(folder, set()).update(u)
                subs.append((k[1], title_of(TOOLS[k], k[1]), code_t))
        need = sorted({x.strip('"') for _, _, c in subs for x in re.findall(r'termux-[a-z-]+|openssl|"ffmpeg"|"yt-dlp"|"gallery-dl"|"nmap"', c)})
        req = ("# m7l-requires: " + " ".join(sorted({("termux-battery-status" if x.startswith("termux-") else x) for x in need})) + "\n") if need else ""
        d = os.path.join(ROOT, cat, folder)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "main.py"), "w", encoding="utf-8") as fh:
            fh.write(PRELUDE.format(name=folder) + req + KIT + f"\nSUITE_TITLE = {title!r}\nSUBS = {subs!r}\n" + SUITE_RUNNER)
        total_subs += len(subs)
        print(f"  {cat:<18} {folder:<22} {len(subs):>3} tools")
    left = [k for k in TOOLS if k not in used]
    assert not left, left
    print("suites:", len(SUITES), "sub-tools:", total_subs)
    # ---- Arabic: wrap the visible text of every main.py and embed its dictionary
    nfiles = 0
    for dp, dn, fn in os.walk(ROOT):
        if "main.py" not in fn:
            continue
        p = os.path.join(dp, "main.py")
        src = open(p, encoding="utf-8").read()
        keep = [l for l in src.splitlines()[:2] if l.startswith("#")] + sorted({l.strip() for l in src.splitlines() if l.strip().startswith("# m7l-")})
        code, u = i18n.transform(src)
        u |= SUITE_USED.get(os.path.basename(dp), set())
        for t in re.findall(r"^SUITE_TITLE = .*$", code, re.M):
            pass
        u |= i18n.ALWAYS
        mark = "import os, sys, shutil, subprocess\n"
        assert mark in code, p
        code = code.replace(mark, mark + i18n.header(u), 1)
        compile(code, p, "exec")
        open(p, "w", encoding="utf-8").write("\n".join(keep) + "\n" + code)
        nfiles += 1
    print("arabic-ready files:", nfiles)
    json.dump(sorted(i18n.MISSING), open("/tmp/missing.json", "w"), ensure_ascii=False, indent=0)
    print("missing:", len(i18n.MISSING))
