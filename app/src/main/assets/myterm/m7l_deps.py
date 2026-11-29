# M7L TEAM - auto dependency installer for Python tools.
# Usage: python m7l_deps.py <script.py>
import ast
import importlib.util
import os
import subprocess
import sys

C = "\033[36m"; G = "\033[32m"; Y = "\033[33m"; R = "\033[31m"; N = "\033[0m"

# import name -> pip package name
PIP_NAMES = {
    "cv2": "opencv-python", "PIL": "Pillow", "bs4": "beautifulsoup4", "yaml": "pyyaml",
    "Crypto": "pycryptodome", "Cryptodome": "pycryptodomex", "sklearn": "scikit-learn",
    "dotenv": "python-dotenv", "telebot": "pyTelegramBotAPI", "telegram": "python-telegram-bot",
    "dateutil": "python-dateutil", "magic": "python-magic", "jwt": "PyJWT", "docx": "python-docx",
    "pptx": "python-pptx", "serial": "pyserial", "usb": "pyusb", "socks": "PySocks",
    "OpenSSL": "pyOpenSSL", "nmap": "python-nmap", "whois": "python-whois", "git": "GitPython",
    "Levenshtein": "python-Levenshtein", "skimage": "scikit-image", "fitz": "PyMuPDF",
    "attr": "attrs", "google.protobuf": "protobuf", "websocket": "websocket-client",
    "discord": "discord.py", "speech_recognition": "SpeechRecognition", "pyfiglet": "pyfiglet",
    "termcolor": "termcolor", "dns": "dnspython", "qrcode": "qrcode", "phonenumbers": "phonenumbers", "colorama": "colorama", "requests": "requests", "rich": "rich",
}

# packages that are better installed from Termux repo (pip often fails to build them on Android)
PKG_NAMES = {
    "numpy": "python-numpy", "PIL": "python-pillow", "cryptography": "python-cryptography",
    "lxml": "python-lxml", "scipy": "python-scipy", "cv2": "opencv-python",
    "psutil": "python-psutil", "tkinter": "python-tkinter",
}


def stdlib_names():
    names = set(getattr(sys, "stdlib_module_names", ())) | set(sys.builtin_module_names)
    names |= {"__future__"}
    return names


def collect_imports(path):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            tree = ast.parse(f.read(), filename=path)
    except Exception:
        return set()
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                mods.add(a.name)
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0 and node.module:
                mods.add(node.module)
    return mods



# shell commands a tool runs (os.system / subprocess / os.popen) -> how to install them
# value: ("pip", name) or ("pkg", name)
CMD_SOURCES = {
    "yt-dlp": ("pip", "yt-dlp"), "youtube-dl": ("pip", "youtube-dl"), "gallery-dl": ("pip", "gallery-dl"),
    "spotdl": ("pip", "spotdl"), "instaloader": ("pip", "instaloader"), "speedtest-cli": ("pip", "speedtest-cli"),
    "sherlock": ("pip", "sherlock-project"), "holehe": ("pip", "holehe"), "maigret": ("pip", "maigret"),
    "ffmpeg": ("pkg", "ffmpeg"), "ffprobe": ("pkg", "ffmpeg"), "aria2c": ("pkg", "aria2"),
    "nmap": ("pkg", "nmap"), "curl": ("pkg", "curl"), "wget": ("pkg", "wget"), "git": ("pkg", "git"),
    "php": ("pkg", "php"), "node": ("pkg", "nodejs"), "npm": ("pkg", "nodejs"), "figlet": ("pkg", "figlet"),
    "toilet": ("pkg", "toilet"), "whois": ("pkg", "whois"), "dig": ("pkg", "dnsutils"), "nslookup": ("pkg", "dnsutils"),
    "ssh": ("pkg", "openssh"), "openssl": ("pkg", "openssl-tool"), "zip": ("pkg", "zip"), "unzip": ("pkg", "unzip"),
    "jq": ("pkg", "jq"), "traceroute": ("pkg", "traceroute"), "speedtest-cli": ("pip", "speedtest-cli"), "tor": ("pkg", "tor"), "cloudflared": ("pkg", "cloudflared"), "hydra": ("pkg", "hydra"),
}
# commands that need a companion to fully work
CMD_COMPANIONS = {"yt-dlp": ["ffmpeg"], "youtube-dl": ["ffmpeg"], "spotdl": ["ffmpeg"]}
# shell builtins / always-present commands to ignore
SHELL_IGNORE = {"cd", "echo", "clear", "cls", "ls", "rm", "mv", "cp", "mkdir", "cat", "exit", "sleep", "export",
                "python", "python3", "pip", "pip3", "bash", "sh", "chmod", "pkg", "apt", "termux-open", "am",
                "termux-setup-storage", "printf", "read", "test", "true", "false", "kill", "pwd", "touch", "sudo"}


def _leading_text(node):
    """Best-effort: the literal text at the start of a command argument."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        out = ""
        for v in node.values:
            if isinstance(v, ast.Constant) and isinstance(v.value, str):
                out += v.value
            else:
                break
        return out
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod)):
        return _leading_text(node.left)
    if isinstance(node, (ast.List, ast.Tuple)) and node.elts:
        return _leading_text(node.elts[0])
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "format":
        return _leading_text(node.func.value)
    return ""


def collect_commands(path):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            tree = ast.parse(f.read(), filename=path)
    except Exception:
        return set()
    cmds = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not node.args:
            continue
        fn = node.func
        name = ""
        if isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name):
            name = fn.value.id + "." + fn.attr
        if name not in ("os.system", "os.popen", "subprocess.run", "subprocess.call", "subprocess.Popen",
                        "subprocess.check_call", "subprocess.check_output", "subprocess.getoutput",
                        "subprocess.getstatusoutput"):
            continue
        text = _leading_text(node.args[0]).strip()
        # split on shell separators and take the first word of each part
        for part in __import__("re").split(r"&&|\|\||;|\|", text):
            words = part.strip().split()
            while words and "=" in words[0]:   # VAR=value cmd
                words.pop(0)
            if words:
                w = words[0].strip("'\"")
                if w and w not in SHELL_IGNORE and not w.startswith(("-", "/", ".", "$", "{")):
                    cmds.add(w)
    return cmds


def collect_declared(path):
    """Commands declared by the tool author:  # m7l-requires: yt-dlp ffmpeg
    plus list literals that start with a known command, e.g. cmd = ["yt-dlp", ...]."""
    cmds = set()
    try:
        src = open(path, "r", encoding="utf-8", errors="ignore").read()
    except Exception:
        return cmds
    import re
    for m in re.finditer(r"#\s*m7l-requires:\s*(.+)", src):
        cmds |= {w for w in re.split(r"[\s,]+", m.group(1).strip()) if w}
    try:
        for node in ast.walk(ast.parse(src)):
            if isinstance(node, (ast.List, ast.Tuple)) and node.elts:
                first = node.elts[0]
                if isinstance(first, ast.Constant) and isinstance(first.value, str) and first.value in CMD_SOURCES:
                    cmds.add(first.value)
    except Exception:
        pass
    return cmds


def has_command(cmd):
    import shutil
    return shutil.which(cmd) is not None


def pkg_for_command(cmd):
    """Ask Termux which package provides a command."""
    cnf = os.path.join(os.environ.get("PREFIX", "/data/data/com.termux/files/usr"), "libexec/termux/command-not-found")
    try:
        r = subprocess.run([cnf, cmd], capture_output=True, text=True)
        out = (r.stdout or "") + (r.stderr or "")
        import re
        m = re.search(r"pkg install ([A-Za-z0-9.+_-]+)", out)
        if m:
            return m.group(1)
    except Exception:
        pass
    return None


def is_installed(mod):
    try:
        return importlib.util.find_spec(mod) is not None
    except Exception:
        return False


def run(cmd):
    print(f"{C}[M7L] $ {' '.join(cmd)}{N}", flush=True)
    return subprocess.call(cmd)


def pip_install(pkgs):
    base = [sys.executable, "-m", "pip", "install", "--disable-pip-version-check"]
    if run(base + pkgs) == 0:
        return True
    return run(base + ["--break-system-packages"] + pkgs) == 0


def line():
    print(f"{C}" + "─" * 44 + f"{N}", flush=True)


def main():
    """Exit code: 0 = all libraries ready, 1 = something could not be installed."""
    if len(sys.argv) < 2:
        return 0
    script = os.path.abspath(sys.argv[1])
    folder = os.path.dirname(script)

    # local modules (files/folders next to the script) are not dependencies
    local = set()
    for e in os.listdir(folder):
        if e.endswith(".py"):
            local.add(e[:-3])
        elif os.path.isdir(os.path.join(folder, e)):
            local.add(e)

    mods = collect_imports(script)
    for e in os.listdir(folder):
        if e.endswith(".py") and os.path.join(folder, e) != script:
            mods |= collect_imports(os.path.join(folder, e))

    try:
        no_auto = "m7l-no-autodeps" in open(script, encoding="utf-8", errors="ignore").read()
    except Exception:
        no_auto = False
    cmds = set() if no_auto else (collect_commands(script) | collect_declared(script))
    for e in os.listdir(folder):
        if not no_auto and e.endswith(".py") and os.path.join(folder, e) != script:
            cmds |= collect_commands(os.path.join(folder, e)) | collect_declared(os.path.join(folder, e))
    for c in list(cmds):
        cmds |= set(CMD_COMPANIONS.get(c, []))

    std = stdlib_names()
    needed = []
    for m in sorted(mods):
        top = m.split(".")[0]
        if top in std or top in local or top in needed:
            continue
        needed.append(m if m in PIP_NAMES else top)

    req = os.path.join(folder, "requirements.txt")
    has_req = os.path.exists(req)

    line()
    print(f"{Y}  M7L • Checking libraries{N}", flush=True)
    line()
    if not needed and not has_req and not cmds:
        print(f"{G}  ✔ No external libraries needed{N}", flush=True)
        return 0

    missing = []
    for m in needed:
        ok = is_installed(m.split(".")[0])
        print(f"  {G + '✔' if ok else R + '✖'}{N} {m}" + ("" if ok else f"  {Y}(missing){N}"), flush=True)
        if not ok:
            missing.append(m)

    if missing:
        print(f"\n{Y}[M7L] Installing {len(missing)} library(s): {', '.join(missing)}{N}\n", flush=True)
        pkg_list = [PKG_NAMES[m] for m in missing if m in PKG_NAMES]
        pip_list = [PIP_NAMES.get(m, m) for m in missing if m not in PKG_NAMES]
        if pkg_list:
            run(["pkg", "install", "-y"] + pkg_list)
            # anything pkg could not provide -> try pip
            for m in missing:
                if m in PKG_NAMES and not is_installed(m.split(".")[0]):
                    pip_list.append(PIP_NAMES.get(m, m))
        for name in pip_list:       # one by one: a bad name must not block the others
            pip_install([name])
        importlib.invalidate_caches()

    if has_req:
        print(f"\n{Y}[M7L] Installing requirements.txt{N}\n", flush=True)
        pip_install(["-r", req])
        importlib.invalidate_caches()

    # ---- commands the tool runs through the shell
    missing_cmds = []
    if cmds:
        print(f"\n{C}  Commands used by the tool:{N}", flush=True)
        for c in sorted(cmds):
            ok = has_command(c)
            print(f"  {G + '✔' if ok else R + '✖'}{N} {c}" + ("" if ok else f"  {Y}(missing){N}"), flush=True)
            if not ok:
                missing_cmds.append(c)
    if missing_cmds:
        pip_c, pkg_c = [], []
        for c in missing_cmds:
            how = CMD_SOURCES.get(c)
            if how is None:
                p = pkg_for_command(c)
                how = ("pkg", p) if p else ("pip", c)
            (pip_c if how[0] == "pip" else pkg_c).append(how[1])
        pkg_c = sorted(set(pkg_c)); pip_c = sorted(set(pip_c))
        print(f"\n{Y}[M7L] Installing commands: {', '.join(pkg_c + pip_c)}{N}\n", flush=True)
        if pkg_c:
            run(["pkg", "install", "-y"] + pkg_c)
        for name in pip_c:          # one by one: a bad name must not block the others
            pip_install([name])

    still_cmds = [c for c in missing_cmds if not has_command(c)]
    still = [m for m in missing if not is_installed(m.split(".")[0])] + still_cmds
    print("", flush=True)
    line()
    if still:
        print(f"{R}  ✖ Could not install: {', '.join(still)}{N}", flush=True)
        line()
        return 1
    print(f"{G}  ✔ All libraries ready{N}", flush=True)
    line()
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(1)
