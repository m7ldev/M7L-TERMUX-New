# M7L i18n: wraps the visible English text of every tool with _t("..."),
# and embeds the Arabic dictionary the file needs. Arabic is used when the
# app language is Arabic (~/.m7l/lang = ar, written by the app) or M7L_LANG=ar.
import ast, json, os, re
MISSING = set()

HERE = os.path.dirname(os.path.abspath(__file__))
TR = json.load(open(os.path.join(HERE, "tr", "dict.json"), encoding="utf-8"))

# texts of the shared helpers (KIT, suite menu, media helper)
EXTRA = {
    "Enter = again, 0 = back": "Enter = مرة ثانية، 0 = رجوع",
    "(0 = back)": "(0 = رجوع)",
    "(b = back)": "(b = رجوع)",
    "(s = save, 0 = back)": "(s = حفظ، 0 = رجوع)",
    "(Enter = pick from 📁 folder, 0 = back)": "(Enter = اختر من مجلد 📁، 0 = رجوع)",
    "Enter a number (you can use pi, e, sqrt(2), 2e3 ...)": "اكتب رقم (تقدر تستخدم pi، e، sqrt(2)، 2e3 ...)",
    "⬅ Back": "⬅ رجوع",
    "Number (0 = back)": "الرقم (0 = رجوع)",
    "(showing Download for now)": "(يعرض مجلد Download حالياً)",
    "(this folder)": "(هذا المجلد)",
    "tools  •  type a number": "أداة  •  اكتب رقم",
    "Exit": "خروج",
    "(inside a tool: 0 or the ⬅ button = back to this menu)": "(داخل الأداة: 0 أو زر ⬅ = رجوع لهذي القائمة)",
    "Choose": "اختر",
    "Enter = back to menu": "Enter = رجوع للقائمة",
    "Choose a number from the list": "اختر رقم من القائمة",
    "Folder not found": "المجلد غير موجود",
    "Another folder? tap 📁 at the top → choose → 'Use here'": "مجلد ثاني؟ اضغط 📁 فوق ← اختر ← 'Use here'",
    "Enter = use this folder": "Enter = استخدم هذا المجلد",
    "Number of the": "رقم",
    "Format: <number> <unit>": "الصيغة: <رقم> <وحدة>",
    "Value and unit, e.g. 12": "القيمة والوحدة، مثل 12",
    "('q' to quit)": "('q' للخروج)",
    "Units:": "الوحدات:",
    "result(s)": "نتيجة",
    "Fetching": "جاري جلب",
    "Saved": "تم الحفظ",
    "Saving to:": "الحفظ في:",
    "Choose (0 = back)": "اختر (0 = رجوع)",
    "Press Enter": "اضغط Enter",
    "Folder:": "المجلد:",
    "Tap the folder button at the top and choose the folder of your files": "اضغط زر المجلد فوق واختر مجلد ملفاتك",
    "Nothing here – tap 📁 and choose another folder": "ما فيه شي هنا – اضغط 📁 واختر مجلد ثاني",
    "Nothing here (allow storage permission, or pick another folder with 📁)": "ما فيه شي هنا (اسمح بصلاحية التخزين، أو اختر مجلد ثاني بـ 📁)",
    "file": "الملف", "video": "الفيديو", "picture": "الصورة", "audio": "الصوت", "folder": "المجلد",
    "audio / video": "صوت / فيديو", "audio / music": "الصوت / الموسيقى", "music (optional)": "الموسيقى (اختياري)",
    "logo image (PNG)": "صورة الشعار (PNG)", "photo": "الصورة", "video (short clips are best)": "الفيديو (المقاطع القصيرة أفضل)", "picture / video": "صورة / فيديو", "subtitle": "ترجمة",
}
ALWAYS = set(EXTRA)          # helper texts: put in every file
for f in ("extra2.json", "extra3.json", "extra4.json"):
    EXTRA.update(json.load(open(os.path.join(HERE, "tr", f), encoding="utf-8")))
for k, v in EXTRA.items():
    TR.setdefault(k.strip(), v.strip())

UI = {"banner", "ask", "askn", "kv", "ok", "err", "info", "print", "choose", "num",
      "save_note", "flag", "add", "_ask_plain", "_menu_ask", "warn"}
FIRST_ONLY = {"choose"}
TABLES = {"FIELDS": 0, "ITEM_FIELDS": 0, "INPUTS": 1, "OUTPUTS": 0}


def _has(s):
    return isinstance(s, str) and s.strip() in TR


def _call(s):
    return ast.Call(func=ast.Name(id="_t", ctx=ast.Load()), args=[ast.Constant(s)], keywords=[])


class _X(ast.NodeTransformer):
    def __init__(self):
        self.used = set()

    def wrap(self, n):
        if isinstance(n, ast.Constant) and _has(n.value):
            self.used.add(n.value.strip())
            return _call(n.value)
        if isinstance(n, ast.JoinedStr):
            vals = []
            for v in n.values:
                if isinstance(v, ast.Constant) and _has(v.value):
                    self.used.add(v.value.strip())
                    vals.append(ast.FormattedValue(value=_call(v.value), conversion=-1, format_spec=None))
                elif isinstance(v, ast.FormattedValue):
                    v.value = self.wrap(v.value)
                    vals.append(v)
                else:
                    vals.append(v)
            n.values = vals
            return n
        if isinstance(n, ast.BinOp):
            n.left = self.wrap(n.left); n.right = self.wrap(n.right); return n
        if isinstance(n, ast.IfExp):
            n.body = self.wrap(n.body); n.orelse = self.wrap(n.orelse); return n
        if isinstance(n, (ast.Tuple, ast.List)):
            n.elts = [self.wrap(e) for e in n.elts]; return n
        return n

    def visit_Call(self, n):
        self.generic_visit(n)
        fn = n.func.id if isinstance(n.func, ast.Name) else (n.func.attr if isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) and n.func.value.id in ("sys",) else "")
        if fn in UI:
            args = n.args[:1] if fn in FIRST_ONLY else n.args
            for i, a in enumerate(args):
                n.args[i] = self.wrap(a)
        return n

    def visit_Assign(self, n):
        self.generic_visit(n)
        if len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id in TABLES and isinstance(n.value, (ast.List, ast.Tuple)):
            idx = TABLES[n.targets[0].id]
            for row in n.value.elts:
                if isinstance(row, (ast.Tuple, ast.List)) and len(row.elts) > idx:
                    row.elts[idx] = self.wrap(row.elts[idx])
        return n


def transform(code):
    """Return (new_code, used_keys)."""
    tree = ast.parse(code)
    x = _X()
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and _has(n.value):
            x.used.add(n.value.strip())
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            fn = n.func.id if isinstance(n.func, ast.Name) else ""
            if fn in UI or fn == "loop":
                for a in (n.args[:1] if fn in FIRST_ONLY or fn == "loop" else n.args):
                    for m in ast.walk(a):
                        if isinstance(m, ast.Constant) and isinstance(m.value, str) and not _has(m.value) and re.search(r"[A-Za-z]{2,}", m.value) and not re.match(r"^\s*(https?:|/|-)", m.value):
                            MISSING.add(m.value)
    tree = x.visit(tree)
    ast.fix_missing_locations(tree)
    return ast.unparse(tree) + "\n", x.used


def header(used):
    d = {k: TR[k] for k in sorted(used) if k in TR}
    return HEADER_TPL.replace("@@TR@@", json.dumps(d, ensure_ascii=False))


HEADER_TPL = r'''

def _m7l_lang():
    try:
        return open(os.path.expanduser("~/.m7l/lang"), encoding="utf-8").read().strip().lower().startswith("ar")
    except Exception:
        return os.environ.get("M7L_LANG", "").lower().startswith("ar")


_AR = _m7l_lang()
_TR = @@TR@@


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

'''
