# M7L TEAM - Arabic display fix for Python scripts in the terminal.
# The terminal draws letters left-to-right one by one, so Arabic shows reversed
# and disconnected. This module (loaded automatically by Python through
# m7l_arabic.pth) joins the letters (shaping) and puts Arabic words in the right
# order before they are printed. Turn it off with:  export M7L_ARABIC=0
import builtins
import os
import re
import sys

# letter: (isolated, final, initial, medial)  - initial/medial None = joins only to the right
FORMS = {
    "ء": ("ﺀ", None, None, None), "آ": ("ﺁ", "ﺂ", None, None), "أ": ("ﺃ", "ﺄ", None, None),
    "ؤ": ("ﺅ", "ﺆ", None, None), "إ": ("ﺇ", "ﺈ", None, None), "ئ": ("ﺉ", "ﺊ", "ﺋ", "ﺌ"),
    "ا": ("ﺍ", "ﺎ", None, None), "ب": ("ﺏ", "ﺐ", "ﺑ", "ﺒ"), "ة": ("ﺓ", "ﺔ", None, None),
    "ت": ("ﺕ", "ﺖ", "ﺗ", "ﺘ"), "ث": ("ﺙ", "ﺚ", "ﺛ", "ﺜ"), "ج": ("ﺝ", "ﺞ", "ﺟ", "ﺠ"),
    "ح": ("ﺡ", "ﺢ", "ﺣ", "ﺤ"), "خ": ("ﺥ", "ﺦ", "ﺧ", "ﺨ"), "د": ("ﺩ", "ﺪ", None, None),
    "ذ": ("ﺫ", "ﺬ", None, None), "ر": ("ﺭ", "ﺮ", None, None), "ز": ("ﺯ", "ﺰ", None, None),
    "س": ("ﺱ", "ﺲ", "ﺳ", "ﺴ"), "ش": ("ﺵ", "ﺶ", "ﺷ", "ﺸ"), "ص": ("ﺹ", "ﺺ", "ﺻ", "ﺼ"),
    "ض": ("ﺽ", "ﺾ", "ﺿ", "ﻀ"), "ط": ("ﻁ", "ﻂ", "ﻃ", "ﻄ"), "ظ": ("ﻅ", "ﻆ", "ﻇ", "ﻈ"),
    "ع": ("ﻉ", "ﻊ", "ﻋ", "ﻌ"), "غ": ("ﻍ", "ﻎ", "ﻏ", "ﻐ"), "ف": ("ﻑ", "ﻒ", "ﻓ", "ﻔ"),
    "ق": ("ﻕ", "ﻖ", "ﻗ", "ﻘ"), "ك": ("ﻙ", "ﻚ", "ﻛ", "ﻜ"), "ل": ("ﻝ", "ﻞ", "ﻟ", "ﻠ"),
    "م": ("ﻡ", "ﻢ", "ﻣ", "ﻤ"), "ن": ("ﻥ", "ﻦ", "ﻧ", "ﻨ"), "ه": ("ﻩ", "ﻪ", "ﻫ", "ﻬ"),
    "و": ("ﻭ", "ﻮ", None, None), "ى": ("ﻯ", "ﻰ", None, None), "ي": ("ﻱ", "ﻲ", "ﻳ", "ﻴ"),
    "پ": ("ﭖ", "ﭗ", "ﭘ", "ﭙ"), "چ": ("ﭺ", "ﭻ", "ﭼ", "ﭽ"), "ژ": ("ﮊ", "ﮋ", None, None),
    "ڤ": ("ﭪ", "ﭫ", "ﭬ", "ﭭ"), "گ": ("ﮒ", "ﮓ", "ﮔ", "ﮕ"), "ک": ("ﮎ", "ﮏ", "ﮐ", "ﮑ"),
    "ی": ("ﯼ", "ﯽ", "ﯾ", "ﯿ"), "ـ": ("ـ", "ـ", "ـ", "ـ"),
}
LAM_ALEF = {"آ": ("ﻵ", "ﻶ"), "أ": ("ﻷ", "ﻸ"), "إ": ("ﻹ", "ﻺ"), "ا": ("ﻻ", "ﻼ")}
HARAKAT = set(chr(c) for c in list(range(0x064B, 0x0660)) + [0x0670, 0x06D6, 0x06D7, 0x06D8, 0x06D9, 0x06DA, 0x06DB, 0x06DC])
AR = re.compile(r"[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿]")
ANSI = re.compile(r"(\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07]*\x07|\x1b.)")
MIRROR = str.maketrans("()[]{}<>«»", ")(][}{><»«")


def _joins_left(ch):
    f = FORMS.get(ch)
    return f is not None and f[2] is not None


def _joins(ch):
    return ch in FORMS and ch != "ء"


def shape(text):
    chars = [c for c in text if c not in HARAKAT]
    out, i, n = [], 0, len(chars)
    while i < n:
        c = chars[i]
        if c not in FORMS:
            out.append(c); i += 1; continue
        prev = chars[i - 1] if i > 0 else ""
        connect_prev = _joins_left(prev)
        if c == "ل" and i + 1 < n and chars[i + 1] in LAM_ALEF:
            out.append(LAM_ALEF[chars[i + 1]][1 if connect_prev else 0]); i += 2; continue
        nxt = chars[i + 1] if i + 1 < n else ""
        connect_next = _joins_left(c) and _joins(nxt)
        iso, fin, ini, med = FORMS[c]
        if connect_prev and connect_next:
            out.append(med or fin or iso)
        elif connect_prev:
            out.append(fin or iso)
        elif connect_next:
            out.append(ini or iso)
        else:
            out.append(iso)
        i += 1
    return "".join(out)


_RUN = re.compile(r"[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿](?:[^A-Za-z\x1b\n]*[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿])?")
_TOK = re.compile(r"\d+(?:[.,:/]\d+)*%?|[^\d]")


def _visual(run):
    toks = _TOK.findall(run)
    return "".join(t if t[:1].isdigit() else t.translate(MIRROR) for t in reversed(toks))


def fix_line(line):
    if not AR.search(line):
        return line
    parts = ANSI.split(line)
    for k in range(0, len(parts), 2):
        seg = parts[k]
        if AR.search(seg):
            parts[k] = _RUN.sub(lambda m: _visual(shape(m.group(0))), seg)
    return "".join(parts)


def fix(text):
    if not isinstance(text, str) or not AR.search(text):
        return text
    return "\n".join(fix_line(l) for l in text.split("\n"))


class _Out:
    def __init__(self, raw):
        self._raw = raw

    def write(self, s):
        return self._raw.write(fix(s))

    def writelines(self, lines):
        for l in lines:
            self.write(l)

    def __getattr__(self, name):
        return getattr(self._raw, name)


def install():
    if os.environ.get("M7L_ARABIC", "1") == "0" or getattr(sys, "_m7l_arabic", False):
        return
    try:
        if not sys.stdout or not sys.stdout.isatty():
            return
    except Exception:
        return
    sys._m7l_arabic = True
    sys.stdout = _Out(sys.stdout)
    if sys.stderr and sys.stderr.isatty():
        sys.stderr = _Out(sys.stderr)
    _input = builtins.input

    def _inp(prompt=""):
        return _input(fix(str(prompt)))
    builtins.input = _inp


install()
