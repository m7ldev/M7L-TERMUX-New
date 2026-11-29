# NETWORK ROOT: home network management for rooted phones (your own network only).
# Device radar + names, intruder alarm (background), join/leave log, outages, speed history,
# Wi-Fi channel advisor, security audit, UPnP control, router control drivers, hotspot control.
NRC = "NETWORK ROOT"

NR = r'''
import glob, threading, struct, xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
NETDIR = os.path.expanduser("~/.m7l/net")
os.makedirs(NETDIR, exist_ok=True)
DEV_DB = os.path.join(NETDIR, "devices.json")
EVENTS = os.path.join(NETDIR, "events.log")
OUTAGES = os.path.join(NETDIR, "outages.log")
SPEEDS = os.path.join(NETDIR, "speed.csv")
PIDF = os.path.join(NETDIR, "monitor.pid")
CFG = os.path.join(NETDIR, "monitor.json")
ROUTER = os.path.join(NETDIR, "router.json")
PREFIX = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
_SU = [None]


def choose(title, options):
    for i, o in enumerate(options, 1):
        print(f"  {R}{i:>2}{W}) {_t(o)}")
    print(f"  {Y} 0{W}) ⬅ Back")
    c = ask(title)
    return options[int(c) - 1] if c.isdigit() and 0 < int(c) <= len(options) else None


def askn(prompt):
    while True:
        v = globals().get("_menu_ask", ask)(_t(prompt) + _t("  (b = back)")).strip()
        if v.lower() in ("b", "back", "@@m7l_back"):
            raise globals().get("BackToMenu", SystemExit)()
        if v == "" or re.fullmatch(r"[-+0-9.:x*]+", v):
            return v
        err("Numbers only please")


def su_bin():
    if _SU[0] is None:
        _SU[0] = ""
        for p in [shutil.which("su") or "", "/system/bin/su", "/system/xbin/su", "/sbin/su", "/debug_ramdisk/su", "/su/bin/su", "/magisk/.core/bin/su"]:
            if p and os.path.exists(p):
                try:
                    r = subprocess.run([p, "-c", "id"], capture_output=True, text=True, timeout=15)
                    if "uid=0" in r.stdout:
                        _SU[0] = p
                        break
                except Exception:
                    pass
    return _SU[0]


def need_root():
    if su_bin():
        return True
    err("Root is needed: allow Termux in Magisk / KernelSU (Superuser) and try again")
    return False


def su(cmd, timeout=90):
    s = su_bin()
    if not s:
        return ""
    try:
        r = subprocess.run([s, "-c", f"export PATH={PREFIX}/bin:/system/bin:/system/xbin:$PATH; {cmd}"], capture_output=True, text=True, timeout=timeout)
        return r.stdout
    except Exception:
        return ""


def jload(p, d):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


def jsave(p, o):
    json.dump(o, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    try:
        os.chmod(p, 0o600)
    except Exception:
        pass


def my_net():
    """(interface, my_ip, prefix_len, gateway)"""
    out = su("ip -4 -o addr show") if su_bin() else ""
    cands = re.findall(r"^\d+:\s+(\S+)\s+inet\s+(\d+\.\d+\.\d+\.\d+)/(\d+)", out, re.M)
    best = None
    for ifc, ip, pl in cands:
        if ifc == "lo" or ifc.startswith(("rmnet", "ccmni", "dummy", "tun", "v4-")):
            continue
        if re.match(r"^(10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)", ip):
            if best is None or ifc.startswith("wlan"):
                best = (ifc, ip, int(pl))
    if not best:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("1.1.1.1", 53)); ip = s.getsockname()[0]; s.close()
            best = ("wlan0", ip, 24)
        except Exception:
            return None
    gw = None
    rt = su("ip route show table all") if su_bin() else ""
    m = re.search(r"default via (\d+\.\d+\.\d+\.\d+) dev " + re.escape(best[0]), rt) or re.search(r"default via (\d+\.\d+\.\d+\.\d+)", rt)
    if m:
        gw = m.group(1)
    if not gw:
        gw = ".".join(best[1].split(".")[:3]) + ".1"
    return best[0], best[1], best[2], gw


def hosts_of(ip, pl):
    import ipaddress
    n = ipaddress.ip_network(f"{ip}/{max(pl, 22)}", strict=False)
    return [str(h) for h in n.hosts()]


_OUI = {}


def vendor(mac):
    mac = mac.upper().replace("-", ":")
    if len(mac) >= 2 and mac[1] in "26AE":
        return "Private (random) MAC – phone / tablet"
    if not _OUI:
        for f in (os.path.join(PREFIX, "share/nmap/nmap-mac-prefixes"), os.path.join(PREFIX, "share/arp-scan/ieee-oui.txt")):
            try:
                for line in open(f, encoding="utf-8", errors="ignore"):
                    p = line.strip().split(None, 1)
                    if len(p) == 2 and len(p[0]) == 6:
                        _OUI[p[0].upper()] = p[1].strip()
            except Exception:
                pass
        _OUI.update(jload(os.path.join(NETDIR, "oui_cache.json"), {}))
    k = mac.replace(":", "")[:6]
    return _OUI.get(k, "")


def vendor_online(mac):
    v = vendor(mac)
    if v:
        return v
    try:
        v = fetch("https://api.macvendors.com/" + urllib.parse.quote(mac[:8]), timeout=6).strip()
        if v and "error" not in v.lower():
            c = jload(os.path.join(NETDIR, "oui_cache.json"), {})
            c[mac.upper().replace(":", "")[:6]] = v
            jsave(os.path.join(NETDIR, "oui_cache.json"), c)
            _OUI[mac.upper().replace(":", "")[:6]] = v
            return v
    except Exception:
        pass
    return ""


KINDS = [(r"apple", "Apple (iPhone / iPad / Mac)"), (r"samsung", "Samsung"), (r"xiaomi|redmi", "Xiaomi"), (r"huawei|honor", "Huawei / Honor"),
         (r"oppo|vivo|realme|oneplus|guangdong", "Android phone"), (r"hikvision|dahua|ezviz|uniview|reolink|imou", "📷 Camera"),
         (r"espressif|tuya|shelly|sonoff|broadlink|lumi|aqara", "🔌 Smart home device"), (r"amazon", "Amazon (Echo / Fire TV)"),
         (r"google", "Google (Chromecast / Nest)"), (r"sony", "Sony (PlayStation / TV)"), (r"nintendo", "Nintendo"), (r"microsoft", "Microsoft (Xbox / PC)"),
         (r"lg electronics|lg innotek", "LG (TV)"), (r"tcl|hisense|roku|skyworth", "📺 Smart TV"), (r"hewlett|hp inc|canon|epson|brother|xerox", "🖨 Printer"),
         (r"intel|realtek|liteon|lite-on|azurewave|cloud network|hon hai|foxconn|dell|lenovo|asustek|micro-star|gigabyte", "💻 PC / laptop"),
         (r"tp-link|tplink|zte|nokia|netgear|d-link|tenda|mikrotik|ubiquiti|cisco|linksys|mercusys|fiberhome|huawei technologies", "📡 Router / access point"),
         (r"raspberry", "Raspberry Pi")]


def kind_of(v, name=""):
    t = (v + " " + name).lower()
    for pat, k in KINDS:
        if re.search(pat, t):
            return k
    if "private" in t:
        return "📱 Phone / tablet (random MAC)"
    return ""


def nbname(ip):
    """Windows / Samba computer name (NetBIOS)."""
    try:
        q = b"\x13\x37\x00\x00\x00\x01\x00\x00\x00\x00\x00\x00\x20CKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA\x00\x00\x21\x00\x01"
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(0.8); s.sendto(q, (ip, 137))
        d = s.recv(1024); s.close()
        return d[57:72].decode("ascii", "ignore").strip() if len(d) > 72 else ""
    except Exception:
        return ""


def rname(ip):
    try:
        return socket.gethostbyaddr(ip)[0]
    except Exception:
        return nbname(ip)


def scan(deep=True, quiet=False):
    """Find every device on the LAN. Returns {mac: {ip, vendor, host}}."""
    net = my_net()
    if not net:
        err("Not connected to a Wi-Fi / LAN"); return {}, None
    ifc, me, pl, gw = net
    hosts = hosts_of(me, pl)
    base = ".".join(me.split(".")[:3])
    if not quiet:
        info(f"{ifc}  {me}/{pl}  •  router {gw}  •  {len(hosts)} addresses")
    found = {}
    arp = shutil.which("arp-scan")
    if arp and su_bin():
        out = su(f"{arp} -l -I {ifc} -q -g -r 2 2>/dev/null", timeout=120)
        for ip, mac in re.findall(r"^(\d+\.\d+\.\d+\.\d+)\s+([0-9a-fA-F:]{17})", out, re.M):
            found[mac.lower()] = {"ip": ip}
    if su_bin():
        # wake every address so the kernel learns its MAC (works even when ping is blocked)
        su(f"for i in $(seq 1 254); do (ping -c1 -W1 {base}.$i >/dev/null 2>&1 &); done; sleep 3", timeout=60)
    else:
        def touch(h):
            try:
                socket.create_connection((h, 80), 0.6).close()
            except Exception:
                pass
        with ThreadPoolExecutor(64) as ex:
            list(ex.map(touch, hosts[:254]))
    neigh = su("ip neigh show") if su_bin() else open("/proc/net/arp").read() if os.access("/proc/net/arp", os.R_OK) else ""
    for ip, mac in re.findall(r"^(\d+\.\d+\.\d+\.\d+)\s+dev\s+" + re.escape(ifc) + r"\s+lladdr\s+([0-9a-f:]{17})", neigh, re.M):
        found.setdefault(mac.lower(), {"ip": ip})
    for ip, mac in re.findall(r"^(\d+\.\d+\.\d+\.\d+)\s+0x\d\s+0x[2-9]\s+([0-9a-f:]{17})\s+\S+\s+" + re.escape(ifc), neigh, re.M):
        found.setdefault(mac.lower(), {"ip": ip})
    found = {m: d for m, d in found.items() if m not in ("00:00:00:00:00:00", "ff:ff:ff:ff:ff:ff")}
    if deep:
        with ThreadPoolExecutor(24) as ex:
            names = dict(zip(found, ex.map(lambda m: rname(found[m]["ip"]), found)))
        for m, d in found.items():
            d["host"] = names.get(m, "")
            d["vendor"] = vendor(m)
    return found, net


def db():
    return jload(DEV_DB, {})


def label(mac, d, known):
    k = known.get(mac, {})
    return k.get("name") or d.get("host") or d.get("vendor") or "?"


def notify(title, text):
    done = False
    if shutil.which("termux-notification"):
        try:
            subprocess.run(["termux-notification", "-t", title, "-c", text, "--priority", "high", "--vibrate", "300,150,300", "--id", "m7lnet"], timeout=15)
            done = True
        except Exception:
            pass
    if not done and su_bin():
        su(f"cmd notification post -S bigtext -t {json.dumps(title)} m7lnet {json.dumps(text)}", timeout=15)


def log_event(kind, mac, ip, name):
    with open(EVENTS, "a", encoding="utf-8") as f:
        f.write(f"{int(time.time())}\t{kind}\t{mac}\t{ip}\t{name}\n")


def monitor_pid():
    try:
        pid = int(open(PIDF).read().strip())
        os.kill(pid, 0)
        return pid
    except Exception:
        return 0


def ago(t):
    s = int(time.time() - t)
    return f"{s // 86400}d" if s >= 86400 else f"{s // 3600}h" if s >= 3600 else f"{s // 60}m" if s >= 60 else f"{s}s"


def table(rows, heads):
    w = [max(len(str(r[i])) for r in rows + [heads]) for i in range(len(heads))]
    w = [min(x, 30) for x in w]
    heads = [_t(h) for h in heads]
    rows = [[_t(str(c)) for c in r] for r in rows]
    w = [min(30, max(len(str(r[i])) for r in rows + [heads])) for i in range(len(heads))]
    print("  " + "  ".join(f"{Y}{h:<{w[i]}}{W}" for i, h in enumerate(heads)))
    for r in rows:
        print("  " + "  ".join(short(str(c), w[i]).ljust(w[i]) for i, c in enumerate(r)))


def ssdp(st="urn:schemas-upnp-org:device:InternetGatewayDevice:1", wait=3):
    msg = ("M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\nMAN: \"ssdp:discover\"\r\nMX: 2\r\nST: " + st + "\r\n\r\n").encode()
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(wait)
    s.sendto(msg, ("239.255.255.250", 1900))
    locs = []
    try:
        while True:
            d, a = s.recvfrom(4096)
            m = re.search(rb"(?i)location:\s*(\S+)", d)
            if m and m.group(1).decode() not in locs:
                locs.append(m.group(1).decode())
    except Exception:
        pass
    return locs


def igd():
    """UPnP router: (description dict, control URL of WAN*Connection service, service type)"""
    for loc in ssdp() or ssdp("ssdp:all"):
        try:
            x = fetch(loc, timeout=6)
        except Exception:
            continue
        x2 = re.sub(r'\sxmlns="[^"]+"', "", x, count=1)
        try:
            root = ET.fromstring(x2)
        except Exception:
            continue
        desc = {k: (root.findtext(".//device/" + k) or "") for k in ("friendlyName", "manufacturer", "modelName", "modelNumber", "modelDescription", "serialNumber")}
        for sv in root.iter("service"):
            t = sv.findtext("serviceType") or ""
            if "WANIPConnection" in t or "WANPPPConnection" in t:
                return desc, urllib.parse.urljoin(loc, sv.findtext("controlURL") or ""), t
        if desc.get("manufacturer"):
            return desc, None, None
    return {}, None, None


def soap(url, st, action, args=None, auth=None):
    body = "".join(f"<{k}>{v}</{k}>" for k, v in (args or {}).items())
    env = (f'<?xml version="1.0"?><s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" s:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/">'
           f'<s:Body><u:{action} xmlns:u="{st}">{body}</u:{action}></s:Body></s:Envelope>')
    req = urllib.request.Request(url, env.encode(), {"Content-Type": 'text/xml; charset="utf-8"', "SOAPAction": f'"{st}#{action}"'})
    op = urllib.request.build_opener(*([auth] if auth else []))
    return op.open(req, timeout=10).read().decode("utf-8", "ignore")


def tagv(x, t):
    m = re.search(rf"<{t}>(.*?)</{t}>", x, re.S)
    return m.group(1) if m else ""


def macfmt(m):
    m = re.sub(r"[^0-9a-fA-F]", "", m or "").lower()
    return ":".join(m[i:i + 2] for i in range(0, 12, 2)) if len(m) == 12 else ""


def pick_device(prompt="Number of the device (or MAC)"):
    found, _ = scan(quiet=True)
    known = db()
    items = sorted(found.items(), key=lambda kv: tuple(int(x) for x in kv[1]["ip"].split(".")))
    for i, (m, d) in enumerate(items, 1):
        print(f"  {R}{i:>2}{W}) {d['ip']:<15} {m}  {G}{label(m, d, known)}{W}")
    s = ask(prompt).strip()
    if s.isdigit() and 0 < int(s) <= len(items):
        m, d = items[int(s) - 1]
        return m, d.get("ip", "")
    m = macfmt(s)
    return (m, "") if m else (None, None)
'''


def nr(name, title, body, sub=""):
    tool(NRC, name, NR + "\n" + textwrap.dedent(body).strip() + f'''


def main():
    banner({title!r}, {sub!r})
    while True:
        try:
            work()
        except KeyboardInterrupt:
            print()
        if not again():
            break


main()
''')


# ======================================================================= RADAR
nr("NR-Scan", "Scan my network: every device, MAC, maker, name (root)", r'''
def work():
    root = bool(su_bin())
    if not root:
        info("No root: results are limited (no MAC addresses)")
    t = time.time()
    found, net = scan()
    if not net:
        return
    known = db()
    rows = []
    for m, d in sorted(found.items(), key=lambda kv: tuple(int(x) for x in kv[1]["ip"].split("."))):
        k = known.get(m, {})
        tag = "✔" if k.get("trusted") else "★ NEW" if not k else "?"
        if d["ip"] == net[3]:
            tag = "ROUTER"
        elif d["ip"] == net[1]:
            tag = "THIS PHONE"
        rows.append((d["ip"], m, label(m, d, known), kind_of(d.get("vendor", ""), d.get("host", "")) or d.get("vendor", ""), tag))
        k.setdefault("first", int(time.time()))
        k["last"], k["ip"] = int(time.time()), d["ip"]
        k.setdefault("vendor", d.get("vendor", ""))
        if d.get("host"):
            k["host"] = d["host"]
        known[m] = k
    jsave(DEV_DB, known)
    print()
    table(rows, ["IP", "MAC", "Name", "Type / maker", "Status"])
    print()
    ok(f"{len(found)} devices in {time.time() - t:.0f}s")
    new = [r for r in rows if r[4] == "★ NEW"]
    if new:
        info(f"{len(new)} new device(s) – name them in 'My devices' and mark the ones you trust")
    if root and not shutil.which("arp-scan"):
        info("Tip: pkg install root-repo && pkg install arp-scan  → even more accurate scans")
''', "Only scan networks you own")
nr("NR-MyDevices", "My devices: name, trust, forget (whitelist)", r'''
def work():
    known = db()
    if not known:
        err("No devices yet – run 'Scan my network' first"); return
    items = sorted(known.items(), key=lambda kv: -kv[1].get("last", 0))
    for i, (m, k) in enumerate(items, 1):
        print(f"  {R}{i:>2}{W}) {(G + '✔ ') if k.get('trusted') else (Y + '? ')}{k.get('name') or k.get('host') or k.get('vendor') or '?'}{W}"
              f"  {C}{m}  {k.get('ip', '')}  {_t('seen')} {ago(k.get('last', 0))}{W}")
    s = ask("Number of the device").strip()
    if not (s.isdigit() and 0 < int(s) <= len(items)):
        return
    m, k = items[int(s) - 1]
    kv("MAC", m)
    kv("Maker", k.get("vendor") or vendor_online(m) or "-")
    kv("First seen", time.strftime("%Y-%m-%d %H:%M", time.localtime(k.get("first", 0))))
    a = choose("Action", ["Give it a name", "Trust it (no alarm)", "Don't trust it", "Trust ALL devices now on the network", "Forget it"])
    if a == "Give it a name":
        k["name"] = ask("Name (e.g. Ahmed phone, Living room TV)")
        k["trusted"] = True
    elif a == "Trust it (no alarm)":
        k["trusted"] = True
    elif a == "Don't trust it":
        k["trusted"] = False
    elif a and a.startswith("Trust ALL"):
        for kk in known.values():
            kk["trusted"] = True
    elif a == "Forget it":
        known.pop(m, None)
    if a:
        jsave(DEV_DB, known)
        ok("Saved")
''')
nr("NR-Monitor", "Intruder alarm & background monitor (alerts when a new device joins)", r'''
DAEMON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "netmon.py")


def work():
    pid = monitor_pid()
    cfg = jload(CFG, {"devices_min": 5, "ping_sec": 30, "speed_min": 0, "alert": "untrusted"})
    kv("Status", f"{G}RUNNING (pid {pid}){W}" if pid else f"{R}stopped{W}")
    kv("Scan every", f"{cfg['devices_min']} min")
    kv("Internet check every", f"{cfg['ping_sec']} s")
    kv("Speed test every", f"{cfg['speed_min']} min" if cfg["speed_min"] else "off")
    kv("Alert for", cfg["alert"])
    a = choose("Action", ["Start monitor", "Stop monitor", "Settings", "Test notification"])
    if a == "Start monitor":
        if pid:
            ok("Already running"); return
        if not need_root():
            return
        if not os.path.exists(DAEMON):
            err("netmon.py is missing – reinstall the tool"); return
        subprocess.run(["termux-wake-lock"], stderr=subprocess.DEVNULL) if shutil.which("termux-wake-lock") else None
        subprocess.Popen([sys.executable, DAEMON], stdout=subprocess.DEVNULL, stderr=open(os.path.join(NETDIR, "monitor.err"), "a"), start_new_session=True,
                         cwd=NETDIR)
        time.sleep(2)
        (ok if monitor_pid() else err)("Monitor started – it keeps working with the screen off" if monitor_pid() else "Could not start (see ~/.m7l/net/monitor.err)")
        info("Tip: Android settings → Battery → M7L Termux → Unrestricted, so the system doesn't stop it")
    elif a == "Stop monitor":
        if pid:
            os.kill(pid, 15)
            ok("Stopped")
        subprocess.run(["termux-wake-unlock"], stderr=subprocess.DEVNULL) if shutil.which("termux-wake-unlock") else None
    elif a == "Settings":
        cfg["devices_min"] = int(askn("Scan devices every N minutes [5]") or cfg["devices_min"])
        cfg["ping_sec"] = int(askn("Check internet every N seconds [30]") or cfg["ping_sec"])
        cfg["speed_min"] = int(askn("Speed test every N minutes (0 = off) [0]") or 0)
        al = choose("Alert me for", ["untrusted devices", "every new device", "no alerts (log only)"])
        cfg["alert"] = al or cfg["alert"]
        jsave(CFG, cfg)
        ok("Saved – restart the monitor to use the new settings" if pid else "Saved")
    elif a == "Test notification":
        notify("M7L Network", _t("Test: alerts work ✔"))
        ok("Sent")
''', "Needs root. Alerts use Termux:API, or Android's own notifications with root")
nr("NR-History", "Join / leave history & time online", r'''
def work():
    known = db()
    try:
        lines = [l.rstrip("\n").split("\t") for l in open(EVENTS, encoding="utf-8")]
    except Exception:
        lines = []
    if not lines:
        err("No history yet – start the monitor (Intruder alarm)"); return
    k = choose("Show", ["Last 40 events", "Today: time online per device", "Only new / unknown devices", "Clear history"])
    if k == "Clear history":
        open(EVENTS, "w").close(); ok("Cleared"); return
    if k == "Last 40 events":
        for t, ev, m, ip, name in [l + [""] * (5 - len(l)) for l in lines[-40:]]:
            col = G if ev == "join" else R if ev == "leave" else Y
            print(f"  {time.strftime('%m-%d %H:%M', time.localtime(int(t)))}  {col}{_t(ev):<8}{W} {ip:<15} {known.get(m, {}).get('name') or name or m}")
    elif k and k.startswith("Today"):
        day0 = time.mktime(time.strptime(time.strftime("%Y-%m-%d"), "%Y-%m-%d"))
        on, total = {}, {}
        for l in lines:
            if len(l) < 3 or int(l[0]) < day0 - 86400:
                continue
            t, ev, m = int(l[0]), l[1], l[2]
            if ev in ("join", "new"):
                on.setdefault(m, max(t, day0))
            elif ev == "leave" and m in on:
                total[m] = total.get(m, 0) + max(0, t - on.pop(m))
        for m, t in on.items():
            total[m] = total.get(m, 0) + time.time() - t
        for m, s in sorted(total.items(), key=lambda kv: -kv[1]):
            print(f"  {G}{s / 3600:5.1f} h{W}  {known.get(m, {}).get('name') or known.get(m, {}).get('host') or m}")
    elif k:
        for l in lines:
            if len(l) >= 3 and l[1] == "new":
                print(f"  {Y}{time.strftime('%Y-%m-%d %H:%M', time.localtime(int(l[0])))}{W}  {l[3] if len(l) > 3 else ''}  {l[2]}  {known.get(l[2], {}).get('vendor', '')}")
''')
nr("NR-Live", "Live watch: see devices join / leave now", r'''
def work():
    if not need_root():
        return
    every = int(askn("Rescan every N seconds [30]") or 30)
    prev = None
    known = db()
    info("Ctrl+C to stop")
    try:
        while True:
            found, net = scan(deep=False, quiet=True)
            now = set(found)
            stamp = time.strftime("%H:%M:%S")
            if prev is None:
                ok(f"{stamp}  {len(now)} devices online")
            else:
                for m in now - prev:
                    print(f"  {G}{stamp}  + {found[m]['ip']:<15} {m}  {label(m, found[m], known) if known.get(m) else vendor(m) or '★ NEW'}{W}")
                for m in prev - now:
                    print(f"  {R}{stamp}  - {m}  {known.get(m, {}).get('name', '')}{W}")
            prev = now
            time.sleep(every)
    except KeyboardInterrupt:
        print()
''')
nr("NR-DeviceInfo", "Device details: open ports, services, OS guess", r'''
def work():
    m, ip = pick_device()
    if not ip:
        if m:
            err("That device is not online now")
        return
    kv("IP", ip); kv("MAC", m); kv("Maker", vendor_online(m) or "-"); kv("Name", rname(ip) or "-")
    if not shutil.which("nmap"):
        err("nmap not installed: Settings → Download basic tools (or pkg install nmap)"); return
    info("Scanning the device (≈1 min) ...")
    out = su(f"nmap -O -sV --version-light --top-ports 200 -T4 {ip}", timeout=300) if su_bin() else subprocess.run(["nmap", "-sV", "--top-ports", "200", "-T4", ip], capture_output=True, text=True).stdout
    for l in out.splitlines():
        if re.match(r"^\d+/(tcp|udp)\s+open", l) or l.startswith(("OS details", "Running", "Device type", "Aggressive OS")):
            print(f"  {G}{l}{W}")
    risky = [p for p in ("23/tcp", "21/tcp", "554/tcp", "5555/tcp", "3389/tcp", "445/tcp", "1900/udp") if re.search(rf"^{p}\s+open", out, re.M)]
    if risky:
        err("Risky open ports: " + ", ".join(risky) + " – change the password / turn that service off")
''')

# ======================================================================= HEALTH
nr("NR-Outages", "Internet outages & ping report", r'''
def work():
    k = choose("Show", ["Outage report (from the monitor)", "Live ping monitor now", "Clear the report"])
    if k == "Clear the report":
        open(OUTAGES, "w").close(); ok("Cleared"); return
    if k and k.startswith("Outage"):
        try:
            rows = [l.split("\t") for l in open(OUTAGES, encoding="utf-8") if l.strip()]
        except Exception:
            rows = []
        if not rows:
            ok("No outages recorded" + ("" if monitor_pid() else " – start the monitor to record them")); return
        tot = 0
        for a, b in rows[-30:]:
            d = int(b) - int(a)
            tot += d
            print(f"  {R}✖{W} {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(int(a)))}  {_t('for')} {d // 60}m {d % 60}s")
        kv("Outages", len(rows)); kv("Total down", f"{tot // 60} min")
        week = [r for r in rows if int(r[0]) > time.time() - 7 * 86400]
        kv("Last 7 days", f"{len(week)}  ({sum(int(b) - int(a) for a, b in week) // 60} min)")
    elif k:
        net = my_net()
        targets = [("Router", net[3] if net else "192.168.1.1"), ("Cloudflare", "1.1.1.1"), ("Google", "8.8.8.8")]
        info("Ctrl+C to stop")
        try:
            while True:
                line = []
                for n, h in targets:
                    t = time.time()
                    try:
                        socket.create_connection((h, 53 if h != targets[0][1] else 80), 2).close()
                        ms = (time.time() - t) * 1000
                        line.append(f"{n} {G if ms < 80 else Y}{ms:4.0f}ms{W}")
                    except Exception:
                        line.append(f"{n} {R}DOWN{W}")
                print("  " + time.strftime("%H:%M:%S") + "  " + "   ".join(line))
                time.sleep(2)
        except KeyboardInterrupt:
            print()
''')
nr("NR-SpeedHistory", "Speed history (chart by hour / day)", r'''
def speed_now():
    t = time.time()
    n = 0
    try:
        r = urllib.request.urlopen(urllib.request.Request("https://speed.cloudflare.com/__down?bytes=25000000", headers={"User-Agent": UA}), timeout=40)
        while time.time() - t < 12:
            b = r.read(65536)
            if not b:
                break
            n += len(b)
    except Exception:
        pass
    dt = time.time() - t
    return n * 8 / dt / 1e6 if dt else 0


def work():
    k = choose("Show", ["Test now and save", "Chart: last 24 hours", "Chart: by day (average)"])
    if k == "Test now and save":
        info("Testing download (≈12 s) ...")
        mb = speed_now()
        open(SPEEDS, "a").write(f"{int(time.time())},{mb:.2f}\n")
        ok(f"{mb:.1f} Mbit/s"); return
    try:
        rows = [(int(a), float(b)) for a, b in (l.strip().split(",") for l in open(SPEEDS) if "," in l)]
    except Exception:
        rows = []
    if not rows:
        err("No data – test now, or turn on 'Speed test every N minutes' in the monitor settings"); return
    if k and "24" in k:
        sel = [(time.strftime("%H:%M", time.localtime(t)), v) for t, v in rows if t > time.time() - 86400]
    else:
        days = {}
        for t, v in rows:
            days.setdefault(time.strftime("%m-%d %a", time.localtime(t)), []).append(v)
        sel = [(d, sum(v) / len(v)) for d, v in list(days.items())[-14:]]
    top = max([v for _, v in sel] or [1])
    for lbl, v in sel:
        print(f"  {lbl:<10} {G}{'█' * int(v / top * 34):<34}{W} {v:6.1f}")
    kv("Average", f"{sum(v for _, v in sel) / max(1, len(sel)):.1f} Mbit/s")
''')
nr("NR-WifiChannel", "Best Wi-Fi channel for my router (less crowded)", r'''
def freq_ch(f):
    f = int(f)
    return (f - 2407) // 5 if f < 3000 else (f - 5000) // 5 if f < 5900 else (f - 5950) // 5


def work():
    nets = []
    if shutil.which("termux-wifi-scaninfo"):
        try:
            for n in json.loads(subprocess.run(["termux-wifi-scaninfo"], capture_output=True, text=True, timeout=40).stdout or "[]"):
                nets.append((n.get("ssid", ""), int(n.get("frequency_mhz", 0)), int(n.get("rssi", -100)), n.get("capabilities", "")))
        except Exception:
            pass
    if not nets and su_bin():
        out = su("cmd wifi start-scan; sleep 4; cmd wifi list-scan-results", timeout=40)
        for l in out.splitlines()[1:]:
            m = re.match(r"\s*([0-9a-f:]{17})\s+(\d{4})\s+(-?\d+)\s+\S+\s+(.*?)\s+(\[.*)$", l)
            if m:
                nets.append((m.group(4), int(m.group(2)), int(m.group(3)), m.group(5)))
    if not nets:
        err("Could not scan Wi-Fi – install Termux:API (or allow root) and turn on location"); return
    for band, lo, hi, best_set in (("2.4 GHz", 2400, 2500, (1, 6, 11)), ("5 GHz", 5000, 5900, (36, 40, 44, 48, 149, 153, 157, 161))):
        b = [n for n in nets if lo <= n[1] < hi]
        if not b:
            continue
        load = {}
        for s, f, r, c in b:
            ch = freq_ch(f)
            w = max(0.1, (r + 100) / 40)
            for d in ((-2, -1, 0, 1, 2) if lo < 3000 else (0,)):
                load[ch + d] = load.get(ch + d, 0) + w * (1 if d == 0 else 0.5)
        print(f"\n  {BOLD}{band}{W}  ({len(b)} {_t('networks')})")
        for ch in best_set:
            print(f"   ch {ch:>3}  {Y}{'▇' * int(load.get(ch, 0) * 3):<30}{W} {load.get(ch, 0):.1f}")
        best = min(best_set, key=lambda c: load.get(c, 0))
        ok(f"{_t('Best channel')} {band}: {best}")
    print()
    for s, f, r, c in sorted(nets, key=lambda n: -n[2])[:15]:
        wps = f"{R}WPS{W}" if "WPS" in c else ""
        open_ = f"{R}OPEN{W}" if not re.search("WPA|WEP|SAE", c) else ""
        print(f"  {r:>4} dBm  ch {freq_ch(f):>3}  {short(s or '(hidden)', 26):<26} {wps}{open_}")
''', "Change the channel from the router's Wi-Fi settings page")
nr("NR-Audit", "Home network security audit (router, Wi-Fi, DNS, risky devices)", r'''
def work():
    net = my_net()
    if not net:
        err("Not connected to a Wi-Fi / LAN"); return
    ifc, me, pl, gw = net
    score, issues = 100, []

    def bad(pts, msg):
        nonlocal score
        score -= pts
        issues.append(msg)
        err(msg)
    print(f"\n  {BOLD}1) {_t('Router')} {gw}{W}")
    for p, nm in ((23, "Telnet"), (21, "FTP"), (22, "SSH"), (80, "Web admin (HTTP)"), (443, "Web admin (HTTPS)"), (7547, "TR-069"), (8080, "Web 8080"), (1900, "UPnP")):
        try:
            socket.create_connection((gw, p), 1.2).close()
            if p in (23, 21):
                bad(15, f"{_t(nm)} {_t('is open on the router – turn it off')}")
            else:
                info(f"{_t(nm)} {_t('open')}")
        except Exception:
            pass
    try:
        h = fetch(f"http://{gw}/", timeout=6)
        if not re.search(r"https://", h[:3000]):
            bad(5, _t("Admin page uses plain HTTP – use a strong admin password"))
    except Exception:
        pass
    print(f"\n  {BOLD}2) UPnP{W}")
    desc, ctl, st = igd()
    if ctl:
        n = 0
        for i in range(60):
            try:
                x = soap(ctl, st, "GetGenericPortMappingEntry", {"NewPortMappingIndex": i})
            except Exception:
                break
            n += 1
            print(f"   {Y}{tagv(x, 'NewProtocol')} {tagv(x, 'NewExternalPort')} → {tagv(x, 'NewInternalClient')}:{tagv(x, 'NewInternalPort')}  {tagv(x, 'NewPortMappingDescription')}{W}")
        if n:
            bad(min(20, n * 4), f"{n} {_t('ports opened to the internet by UPnP – check them in UPnP control')}")
        else:
            ok("UPnP on, no open ports")
    else:
        ok("UPnP off / not found")
    print(f"\n  {BOLD}3) Wi-Fi{W}")
    cap = ""
    if su_bin():
        o = su("dumpsys wifi | grep -m1 -i 'mWifiInfo'", timeout=20)
        cap = o
        m = re.search(r'SSID: "?([^",]+)', o)
        if m:
            kv("Network", m.group(1))
    if shutil.which("termux-wifi-scaninfo") and shutil.which("termux-wifi-connectioninfo"):
        try:
            ci = json.loads(subprocess.run(["termux-wifi-connectioninfo"], capture_output=True, text=True, timeout=20).stdout)
            for n in json.loads(subprocess.run(["termux-wifi-scaninfo"], capture_output=True, text=True, timeout=40).stdout):
                if n.get("bssid") == ci.get("bssid"):
                    cap = n.get("capabilities", "")
        except Exception:
            pass
    if cap:
        if "WPS" in cap:
            bad(15, _t("WPS is ON – turn it off in the router (WPS can be cracked)"))
        if re.search(r"WEP|\[ESS\]$", cap) and "WPA" not in cap:
            bad(30, _t("Weak / no Wi-Fi encryption – use WPA2 or WPA3"))
        elif "SAE" in cap:
            ok("WPA3")
        elif "WPA2" in cap or "RSN" in cap:
            ok("WPA2")
    print(f"\n  {BOLD}4) DNS{W}")
    try:
        sys_ip = socket.gethostbyname("example.com")
        doh = [a["data"] for a in jget("https://dns.google/resolve?name=example.com&type=A").get("Answer", []) if a.get("type") == 1]
        if doh and sys_ip not in doh:
            bad(25, f"{_t('DNS answers differ from Google DNS')} ({sys_ip} ≠ {doh[0]}) – {_t('router DNS may be changed')}")
        else:
            ok("DNS looks normal")
    except Exception:
        info("DNS check skipped (no internet?)")
    print(f"\n  {BOLD}5) {_t('Devices with risky open services')}{W}")
    found, _ = scan(deep=False, quiet=True)
    risky = {23: "Telnet", 554: "RTSP camera", 5555: "Android ADB", 3389: "Remote desktop", 445: "File sharing (SMB)", 21: "FTP"}

    def chk(ip):
        o = []
        for p, nm in risky.items():
            try:
                socket.create_connection((ip, p), 0.7).close()
                o.append(nm)
            except Exception:
                pass
        return ip, o
    with ThreadPoolExecutor(32) as ex:
        for ip, o in ex.map(chk, [d["ip"] for d in found.values() if d["ip"] not in (me,)]):
            if o:
                bad(5, f"{ip}: {', '.join(o)}")
    known = db()
    unk = [m for m in found if not known.get(m, {}).get("trusted")]
    if unk:
        bad(min(15, len(unk) * 3), f"{len(unk)} {_t('devices are not in your trusted list (My devices)')}")
    score = max(0, score)
    print()
    (ok if score >= 80 else err)(f"{_t('Security score')}: {score}/100")
''', "Checks your own home network only")
nr("NR-UPnP", "UPnP control: router info, external IP, open / close ports", r'''
def work():
    info("Looking for the router (UPnP) ...")
    desc, ctl, st = igd()
    for k, v in desc.items():
        if v:
            kv(k, v)
    if not ctl:
        err("The router has UPnP off (that is safer) – nothing to control here"); return
    try:
        kv("External IP", tagv(soap(ctl, st, "GetExternalIPAddress"), "NewExternalIPAddress"))
        x = soap(ctl, st, "GetStatusInfo")
        kv("Connection", tagv(x, "NewConnectionStatus")); kv("Uptime", f"{int(tagv(x, 'NewUptime') or 0) // 3600} h")
    except Exception:
        pass
    maps = []
    for i in range(80):
        try:
            x = soap(ctl, st, "GetGenericPortMappingEntry", {"NewPortMappingIndex": i})
        except Exception:
            break
        maps.append({k: tagv(x, "New" + k) for k in ("Protocol", "ExternalPort", "InternalClient", "InternalPort", "PortMappingDescription", "RemoteHost")})
    print()
    for i, mp in enumerate(maps, 1):
        print(f"  {R}{i:>2}{W}) {mp['Protocol']} {mp['ExternalPort']} → {mp['InternalClient']}:{mp['InternalPort']}  {C}{mp['PortMappingDescription']}{W}")
    if not maps:
        ok("No open ports")
    a = choose("Action", ["Close an open port", "Close ALL UPnP ports", "Open a port to a device"])
    if a == "Close an open port" and maps:
        s = ask("Number")
        if s.isdigit() and 0 < int(s) <= len(maps):
            mp = maps[int(s) - 1]
            soap(ctl, st, "DeletePortMapping", {"NewRemoteHost": mp["RemoteHost"], "NewExternalPort": mp["ExternalPort"], "NewProtocol": mp["Protocol"]})
            ok("Closed")
    elif a == "Close ALL UPnP ports":
        n = 0
        for mp in maps:
            try:
                soap(ctl, st, "DeletePortMapping", {"NewRemoteHost": mp["RemoteHost"], "NewExternalPort": mp["ExternalPort"], "NewProtocol": mp["Protocol"]}); n += 1
            except Exception:
                pass
        ok(f"Closed {n}")
    elif a == "Open a port to a device":
        ip = ask("Device IP")
        p = askn("Port")
        pr = choose("Protocol", ["TCP", "UDP"]) or "TCP"
        soap(ctl, st, "AddPortMapping", {"NewRemoteHost": "", "NewExternalPort": p, "NewProtocol": pr, "NewInternalPort": p, "NewInternalClient": ip,
                                         "NewEnabled": 1, "NewPortMappingDescription": "M7L", "NewLeaseDuration": 0})
        ok(f"{pr} {p} → {ip}")
''')

# ======================================================================= ROUTER CONTROL
ROUTERS = r'''
class Router:
    """Base driver. Every driver: login(), clients() -> [{mac, ip, name, online}], block(mac, on), reboot()."""
    name = "Generic"
    can = ()

    def __init__(self, host, user, pw):
        self.host, self.user, self.pw = host, user, pw
        self.cj = urllib.request.HTTPCookieProcessor()
        self.op = urllib.request.build_opener(self.cj)
        self.base = f"http://{host}"

    def req(self, path, data=None, headers=None, method=None, raw=False):
        h = {"User-Agent": UA, "Referer": self.base + "/"}
        h.update(headers or {})
        if isinstance(data, dict):
            data = urllib.parse.urlencode(data).encode()
        elif isinstance(data, str):
            data = data.encode()
        r = self.op.open(urllib.request.Request(self.base + path, data, h, method=method), timeout=15)
        b = r.read()
        return b if raw else b.decode("utf-8", "ignore")

    def login(self):
        return True


class OpenWrt(Router):
    name = "OpenWrt / LuCI"
    can = ("clients", "block", "reboot")

    def call(self, obj, meth, args=None):
        d = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "call", "params": [self.sid, obj, meth, args or {}]})
        r = json.loads(self.req("/ubus", d, {"Content-Type": "application/json"}))
        res = r.get("result") or [r.get("error")]
        if res[0] not in (0, None):
            raise Exception(f"ubus {obj}.{meth}: {res}")
        return res[1] if len(res) > 1 else {}

    def login(self):
        self.sid = "0" * 32
        self.sid = self.call("session", "login", {"username": self.user or "root", "password": self.pw})["ubus_rpc_session"]
        return True

    def clients(self):
        out = {}
        try:
            for l in self.call("luci-rpc", "getDHCPLeases").get("dhcp_leases", []):
                out[l["macaddr"].lower()] = {"ip": l.get("ipaddr", ""), "name": l.get("hostname", ""), "online": ""}
        except Exception:
            pass
        try:
            for m, h in self.call("luci-rpc", "getHostHints").items():
                d = out.setdefault(m.lower(), {"ip": (h.get("ipaddrs") or [""])[0], "name": h.get("name", ""), "online": ""})
                d["name"] = d["name"] or h.get("name", "")
        except Exception:
            pass
        return [dict(mac=m, **d) for m, d in out.items()]

    def block(self, mac, on=True):
        name = "M7L-block-" + mac.replace(":", "")
        rules = self.call("uci", "get", {"config": "firewall"}).get("values", {})
        for sec, v in rules.items():
            if v.get("name") == name:
                self.call("uci", "delete", {"config": "firewall", "section": sec})
        if on:
            self.call("uci", "add", {"config": "firewall", "type": "rule",
                                     "values": {"name": name, "src": "lan", "dest": "*", "src_mac": mac, "target": "REJECT", "proto": "all"}})
        self.call("uci", "commit", {"config": "firewall"})
        try:
            self.call("file", "exec", {"command": "/etc/init.d/firewall", "params": ["reload"]})
        except Exception:
            self.call("rc", "init", {"name": "firewall", "action": "reload"})
        return True

    def reboot(self):
        self.call("system", "reboot")


class MikroTik(Router):
    name = "MikroTik RouterOS 7 (REST API)"
    can = ("clients", "block", "reboot")

    def api(self, path, data=None, method=None):
        a = base64.b64encode(f"{self.user or 'admin'}:{self.pw}".encode()).decode()
        r = self.req("/rest" + path, json.dumps(data) if data is not None else None, {"Authorization": "Basic " + a, "Content-Type": "application/json"}, method)
        return json.loads(r) if r.strip() else {}

    def login(self):
        self.api("/system/identity")
        return True

    def clients(self):
        out = {}
        for l in self.api("/ip/dhcp-server/lease"):
            out[l.get("mac-address", "").lower()] = {"ip": l.get("address", ""), "name": l.get("host-name", "") or l.get("comment", ""), "online": l.get("status", "")}
        for l in self.api("/ip/arp"):
            m = l.get("mac-address", "").lower()
            if m:
                out.setdefault(m, {"ip": l.get("address", ""), "name": "", "online": "arp"})
        return [dict(mac=m, **d) for m, d in out.items() if m]

    def block(self, mac, on=True):
        for r in self.api("/ip/firewall/filter"):
            if r.get("comment") == "M7L-block" and r.get("src-mac-address", "").lower() == mac:
                self.api("/ip/firewall/filter/" + r[".id"], method="DELETE")
        if on:
            self.api("/ip/firewall/filter", {"chain": "forward", "src-mac-address": mac.upper(), "action": "drop", "comment": "M7L-block"}, "PUT")
        return True

    def reboot(self):
        self.api("/system/reboot", {}, "POST")


class Asus(Router):
    name = "ASUS (Asuswrt / Merlin)"
    can = ("clients", "reboot")

    def login(self):
        a = base64.b64encode(f"{self.user or 'admin'}:{self.pw}".encode()).decode()
        r = json.loads(self.req("/login.cgi", {"login_authorization": a}, {"User-Agent": "asusrouter-Android-DUTUtil-1.0.0.245"}))
        self.token = r.get("asus_token")
        if not self.token:
            raise Exception("login failed")
        return True

    def get(self, hook):
        return json.loads(self.req("/appGet.cgi", {"hook": hook}, {"User-Agent": "asusrouter-Android-DUTUtil-1.0.0.245", "Cookie": "asus_token=" + self.token}))

    def clients(self):
        d = self.get("get_clientlist()").get("get_clientlist", {})
        return [{"mac": m.lower(), "ip": v.get("ip", ""), "name": v.get("nickName") or v.get("name", ""), "online": "online" if str(v.get("isOnline")) == "1" else ""}
                for m, v in d.items() if isinstance(v, dict) and ":" in m]

    def reboot(self):
        self.req("/apply.cgi", {"action_mode": "reboot"}, {"User-Agent": "asusrouter-Android-DUTUtil-1.0.0.245", "Cookie": "asus_token=" + self.token})


class Fritz(Router):
    name = "AVM FRITZ!Box (TR-064)"
    can = ("clients", "block", "reboot")

    def tr(self, url, st, action, args=None):
        pm = urllib.request.HTTPPasswordMgrWithDefaultRealm()
        pm.add_password(None, f"http://{self.host}:49000/", self.user or "admin", self.pw)
        return soap(f"http://{self.host}:49000{url}", st, action, args, urllib.request.HTTPDigestAuthHandler(pm))

    def login(self):
        self.tr("/upnp/control/hosts", "urn:dslforum-org:service:Hosts:1", "GetHostNumberOfEntries")
        return True

    def clients(self):
        n = int(tagv(self.tr("/upnp/control/hosts", "urn:dslforum-org:service:Hosts:1", "GetHostNumberOfEntries"), "NewHostNumberOfEntries") or 0)
        out = []
        for i in range(min(n, 200)):
            x = self.tr("/upnp/control/hosts", "urn:dslforum-org:service:Hosts:1", "GetGenericHostEntry", {"NewIndex": i})
            out.append({"mac": tagv(x, "NewMACAddress").lower(), "ip": tagv(x, "NewIPAddress"), "name": tagv(x, "NewHostName"), "online": "online" if tagv(x, "NewActive") == "1" else ""})
        return out

    def block(self, mac, on=True):
        ip = next((c["ip"] for c in self.clients() if c["mac"] == mac), "")
        if not ip:
            raise Exception("device has no IP now")
        self.tr("/upnp/control/x_hostfilter", "urn:dslforum-org:service:X_AVM-DE_HostFilter:1", "DisallowWANAccessByIP", {"NewIPv4Address": ip, "NewDisallow": 1 if on else 0})
        return True

    def reboot(self):
        self.tr("/upnp/control/deviceconfig", "urn:dslforum-org:service:DeviceConfig:1", "Reboot")


class DDWRT(Router):
    name = "DD-WRT"
    can = ("clients", "reboot")

    def auth(self):
        return {"Authorization": "Basic " + base64.b64encode(f"{self.user or 'root'}:{self.pw}".encode()).decode()}

    def login(self):
        self.req("/Status_Lan.live.asp", headers=self.auth())
        return True

    def clients(self):
        t = self.req("/Status_Lan.live.asp", headers=self.auth())
        out = {}
        m = re.search(r"\{dhcp_leases::(.*?)\}", t, re.S)
        if m:
            v = re.findall(r"'([^']*)'", m.group(1))
            for i in range(0, len(v) - 4, 5):
                out[v[i + 2].lower()] = {"ip": v[i + 1], "name": v[i], "online": ""}
        m = re.search(r"\{arp_table::(.*?)\}", t, re.S)
        if m:
            v = re.findall(r"'([^']*)'", m.group(1))
            for i in range(0, len(v) - 3, 4):
                out.setdefault(v[i + 2].lower(), {"ip": v[i + 1], "name": v[i], "online": "online"})["online"] = "online"
        return [dict(mac=k, **d) for k, d in out.items()]

    def reboot(self):
        self.req("/apply.cgi", {"submit_button": "Management", "action": "Reboot", "change_action": "", "submit_type": ""}, self.auth())


class HuaweiONT(Router):
    name = "Huawei ONT / HG8xxx / EG8xxx (fiber: Awasr, Omantel ...)"
    can = ("clients", "reboot")

    def login(self):
        ck = {"Cookie": "Cookie=body:Language:english:id=-1"}
        tok = self.req("/asp/GetRandCount.asp", "", ck).strip().lstrip("\ufeff")
        r = self.req("/login.cgi", {"UserName": self.user, "PassWord": base64.b64encode(self.pw.encode()).decode(), "Language": "english", "x.X_HW_Token": tok}, ck)
        if re.search(r"(?i)loginfailed|incorrect|locked|errorcode", r) and "index.asp" not in r:
            raise Exception("wrong user / password (or the account is locked for a few minutes)")
        return True

    def clients(self):
        out = []
        for path in ("/html/bbsp/common/GetLanUserDevInfo.asp", "/html/bbsp/userdevinfo/userdevinfo.asp", "/html/bbsp/common/getlanuserdevinfo.asp"):
            try:
                t = self.req(path)
            except Exception:
                continue
            for blk in re.findall(r"new\s+USERDevice\((.*?)\)", t, re.S):
                vals = [bytes(v, "utf-8").decode("unicode_escape", "ignore") for v in re.findall(r'"([^"]*)"', blk)]
                mac = next((macfmt(v) for v in vals if macfmt(v)), "")
                ip = next((v for v in vals if re.fullmatch(r"\d+\.\d+\.\d+\.\d+", v)), "")
                name = next((v for v in vals[::-1] if v and not re.fullmatch(r"[\d.:A-Fa-f-]+|Online|Offline|ETH\d*|SSID\d*|DHCP|Static|Active|Inactive", v) and len(v) < 40), "")
                on = "online" if "Online" in vals else ""
                if mac:
                    out.append({"mac": mac, "ip": ip, "name": name, "online": on})
            if out:
                break
        if not out:
            raise Exception("could not read the device list from this firmware – use 'Open admin page'")
        return out

    def reboot(self):
        t = self.req("/html/ssmp/devmanage/cfgfile.asp")
        m = re.search(r'id="hwonttoken"\s+value="([^"]+)"', t) or re.search(r"hwonttoken.*?value=\"([^\"]+)\"", t, re.S)
        if not m:
            raise Exception("reboot token not found on this firmware")
        self.req("/html/ssmp/devmanage/set.cgi?x=InternetGatewayDevice.X_HW_DEBUG.SMP.DM.ResetBoard&RequestFile=html/ssmp/devmanage/cfgfile.asp", {"x.X_HW_Token": m.group(1)})


DRIVERS = {"openwrt": OpenWrt, "mikrotik": MikroTik, "asus": Asus, "fritz": Fritz, "ddwrt": DDWRT, "huawei": HuaweiONT}
MARKERS = [("openwrt", r"luci|openwrt|/cgi-bin/luci"), ("mikrotik", r"routeros|mikrotik|webfig"), ("asus", r"asus|main_login\.asp|asuswrt"),
           ("fritz", r"fritz!?box|avm"), ("ddwrt", r"dd-wrt"), ("huawei", r"huawei|echolife|getrandcount\.asp|hg8\d{3}|eg8\d{3}|optixstar"),
           ("zte", r"zte|zxhn|f6\d\d"), ("tplink", r"tp-?link|archer|deco|mercusys"), ("nokia", r"nokia|alcatel"), ("netgear", r"netgear|orbi"),
           ("tenda", r"tenda"), ("xiaomi", r"miwifi|xiaomi"), ("dlink", r"d-link|dlink"), ("linksys", r"linksys"), ("ubiquiti", r"ubiquiti|unifi")]
ADMIN_HELP = {"zte": "Advanced → Security → MAC filter", "tplink": "Advanced → Security → Access Control (or the Tether / Deco app)",
              "nokia": "Security → MAC filter", "netgear": "Security → Access Control (or the Nighthawk / Orbi app)", "tenda": "Device management → Blacklist",
              "xiaomi": "Security → Access control / Blacklist", "dlink": "Advanced → MAC address filter", "linksys": "Parental controls / Access control",
              "ubiquiti": "UniFi app → Clients → Block", "huawei": "Security → WLAN MAC filter (block)"}


def detect(gw):
    txt = ""
    for u in (f"http://{gw}/", f"https://{gw}/"):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=6,
                                       context=ssl._create_unverified_context() if u.startswith("https") else None)
            txt += str(r.headers) + r.read(60000).decode("utf-8", "ignore")
            break
        except urllib.error.HTTPError as e:
            txt += str(e.headers) + (e.read(20000).decode("utf-8", "ignore") if e.fp else "")
        except Exception:
            pass
    desc, ctl, st = igd()
    txt += " ".join(desc.values())
    try:
        socket.create_connection((gw, 49000), 1).close()
        txt += " fritz"
    except Exception:
        pass
    low = txt.lower()
    brand = next((k for k, p in MARKERS if re.search(p, low)), "")
    model = (desc.get("modelName", "") + " " + desc.get("modelNumber", "")).strip()
    if not model:
        m = re.search(r"<title>(.*?)</title>", txt, re.S | re.I)
        model = m.group(1).strip()[:60] if m else ""
    return brand, model, desc
'''


def nrr(name, title, body, sub=""):
    nr(name, title, ROUTERS + "\n" + textwrap.dedent(body).strip(), sub)


RCOMMON = r'''
def saved():
    return jload(ROUTER, {})


def connect():
    c = saved()
    if not c.get("brand"):
        net = my_net()
        gw = net[3] if net else "192.168.1.1"
        info(f"Finding the router {gw} ...")
        b, m, _ = detect(gw)
        c.update({"host": gw, "brand": b, "model": m})
    drv = DRIVERS.get(c.get("brand"))
    if not drv:
        err(f"{_t('Direct control is not available for this router')} ({c.get('brand') or '?'} {c.get('model', '')})")
        info(_t("Use: Open admin page") + (" → " + ADMIN_HELP[c["brand"]] if c.get("brand") in ADMIN_HELP else ""))
        return None
    if not c.get("pw"):
        info("Router login is needed (saved only on this phone)")
        c["user"] = ask("Router admin user (Enter = default)") or {"openwrt": "root", "ddwrt": "root", "huawei": "root"}.get(c["brand"], "admin")
        c["pw"] = ask("Router admin password")
    r = drv(c["host"], c.get("user", ""), c.get("pw", ""))
    try:
        r.login()
    except urllib.error.HTTPError as e:
        err(f"Login failed (HTTP {e.code}) – check the user / password in 'Router login'"); return None
    except Exception as e:
        err(f"Login failed: {e}"); return None
    jsave(ROUTER, c)
    return r
'''

nrr("RC-Detect", "Detect my router (brand, model, admin page, what can be controlled)", r'''
def work():
    net = my_net()
    gw = net[3] if net else ask("Router IP [192.168.1.1]") or "192.168.1.1"
    info(f"Checking {gw} ...")
    b, m, desc = detect(gw)
    kv("Router IP", gw)
    for k in ("manufacturer", "modelName", "modelNumber", "friendlyName"):
        if desc.get(k):
            kv(k, desc[k])
    kv("Brand", b or "unknown")
    kv("Model / page", m or "-")
    if b in DRIVERS:
        ok(f"{_t('Direct control supported')}: {DRIVERS[b].name}  ({', '.join(_t(x) for x in DRIVERS[b].can)})")
    else:
        info(_t("Direct control is not available for this router") + " – " + _t("network radar, alarm, audit and UPnP still work"))
        if b in ADMIN_HELP:
            info(f"{_t('To block a device use the admin page')}: {ADMIN_HELP[b]}")
    c = jload(ROUTER, {})
    if c.get("host") != gw or c.get("brand") != b:
        c = {"host": gw, "brand": b, "model": m}
    jsave(ROUTER, c)
''')
nrr("RC-Login", "Router login (save / change / delete – stays on this phone)", RCOMMON + r'''
def work():
    c = saved()
    kv("Router", f"{c.get('host', '-')}  {c.get('brand', '')} {c.get('model', '')}")
    kv("User", c.get("user") or "-")
    kv("Password", "saved ✔" if c.get("pw") else "-")
    a = choose("Action", ["Set user & password", "Choose the router type by hand", "Delete saved login", "Test login"])
    if a == "Set user & password":
        c["user"] = ask("Router admin user")
        c["pw"] = ask("Router admin password")
        jsave(ROUTER, c); ok("Saved (file readable only by Termux)")
    elif a == "Choose the router type by hand":
        k = choose("Router type", [d.name for d in DRIVERS.values()])
        if k:
            c["brand"] = [b for b, d in DRIVERS.items() if d.name == k][0]
            c["host"] = ask(f"Router IP [{c.get('host', '192.168.1.1')}]") or c.get("host", "192.168.1.1")
            jsave(ROUTER, c); ok("Saved")
    elif a == "Delete saved login":
        c.pop("pw", None); c.pop("user", None); jsave(ROUTER, c); ok("Deleted")
    elif a == "Test login":
        if connect():
            ok("Login OK")
''', "Tip: the admin user / password is often on the sticker under the router")
nrr("RC-Clients", "Connected devices (from the router)", RCOMMON + r'''
def work():
    r = connect()
    if not r:
        return
    cl = r.clients()
    known = db()
    rows = [(c["ip"], c["mac"], known.get(c["mac"], {}).get("name") or c.get("name") or vendor(c["mac"]), c.get("online", ""),
             "✔" if known.get(c["mac"], {}).get("trusted") else "★") for c in sorted(cl, key=lambda c: c.get("ip") or "~")]
    table(rows, ["IP", "MAC", "Name", "State", "Trusted"])
    ok(f"{len(cl)} devices")
    for c in cl:
        k = known.setdefault(c["mac"], {"first": int(time.time())})
        if c.get("name") and not k.get("host"):
            k["host"] = c["name"]
    jsave(DEV_DB, known)
''')
nrr("RC-Block", "Block / unblock a device from the internet", RCOMMON + r'''
def work():
    r = connect()
    if not r:
        return
    if "block" not in r.can:
        err(f"{r.name}: " + _t("blocking is not supported by this router's API"))
        info(_t("Use: Open admin page") + (" → " + ADMIN_HELP.get(saved().get("brand"), "") if ADMIN_HELP.get(saved().get("brand")) else ""))
        return
    cl = r.clients()
    known = db()
    for i, c in enumerate(cl, 1):
        print(f"  {R}{i:>2}{W}) {c['ip']:<15} {c['mac']}  {known.get(c['mac'], {}).get('name') or c.get('name', '')}")
    s = ask("Number of the device (or MAC)")
    mac = cl[int(s) - 1]["mac"] if s.isdigit() and 0 < int(s) <= len(cl) else macfmt(s)
    if not mac:
        return
    a = choose("Action", ["Block internet", "Unblock"])
    if a:
        r.block(mac, a.startswith("Block"))
        ok(("Blocked " if a.startswith("Block") else "Unblocked ") + mac)
''')
nrr("RC-Reboot", "Reboot the router", RCOMMON + r'''
def work():
    r = connect()
    if not r:
        return
    if "reboot" not in r.can:
        err("Not supported for this router"); return
    if ask("The internet will stop for 1-3 minutes. Reboot now? (y/N)").lower() == "y":
        try:
            r.reboot()
        except Exception:
            pass
        ok("Reboot sent – wait 2 minutes")
''')
nrr("RC-Admin", "Open the router admin page", r'''
def work():
    c = jload(ROUTER, {})
    net = my_net()
    gw = c.get("host") or (net[3] if net else "192.168.1.1")
    url = f"http://{gw}/"
    kv("Admin page", url)
    if c.get("brand") in ADMIN_HELP:
        kv("Block devices at", ADMIN_HELP[c["brand"]])
    if shutil.which("termux-open-url"):
        subprocess.run(["termux-open-url", url])
    else:
        subprocess.run(["am", "start", "-a", "android.intent.action.VIEW", "-d", url], stderr=subprocess.DEVNULL)
''')
nrr("RC-Supported", "Supported routers list", r'''
def work():
    print(f"\n  {BOLD}{_t('Full control (devices list, block, reboot)')}{W}")
    for b, d in DRIVERS.items():
        print(f"   {G}✔{W} {d.name}  {C}{', '.join(_t(x) for x in d.can)}{W}")
    print(f"\n  {BOLD}{_t('Works on EVERY router')}{W}")
    for x in ("Network radar (root)", "Intruder alarm & join / leave log", "Security audit", "UPnP control (open / close ports)", "Outages & speed history", "Best Wi-Fi channel", "Open admin page"):
        print(f"   {G}✔{W} {_t(x)}")
    print(f"\n  {BOLD}{_t('Other brands (ZTE, TP-Link, Nokia, Netgear, Tenda, Xiaomi ...)')}{W}")
    print("   " + _t("Blocking from the admin page – the tool shows you where"))
''')

# ======================================================================= HOTSPOT (root)
nr("HS-Clients", "My phone hotspot: connected devices & data used (root)", r'''
def hs_ifaces():
    out = su("ip -o link show")
    return [i for i in re.findall(r"^\d+:\s+([\w.-]+)", out, re.M) if re.match(r"(swlan|ap|wlan1|softap|rndis|ncm|bt-pan|wigig)", i)]


def work():
    if not need_root():
        return
    ifs = hs_ifaces()
    if not ifs:
        err("Hotspot is off (or uses an unknown interface)"); return
    kv("Hotspot interface", ", ".join(ifs))
    neigh = su("ip neigh show")
    acct = su("iptables -L M7L_ACCT -n -v -x 2>/dev/null")
    if "Chain M7L_ACCT" not in acct:
        su("iptables -N M7L_ACCT 2>/dev/null; iptables -C FORWARD -j M7L_ACCT 2>/dev/null || iptables -I FORWARD -j M7L_ACCT")
    known = db()
    rows = []
    for ip, ifc, mac, st in re.findall(r"^(\d+\.\d+\.\d+\.\d+) dev (\S+) lladdr ([0-9a-f:]{17}) (\w+)", neigh, re.M):
        if ifc not in ifs or st == "FAILED":
            continue
        if f" {ip} " not in acct:
            su(f"iptables -A M7L_ACCT -s {ip}; iptables -A M7L_ACCT -d {ip}")
        rows.append([ip, mac, known.get(mac, {}).get("name") or rname(ip) or vendor(mac), st])
    acct = su("iptables -L M7L_ACCT -n -v -x")
    for r in rows:
        b = sum(int(m) for m in re.findall(rf"^\s*\d+\s+(\d+)\s+all.*?\b{re.escape(r[0])}\b", acct, re.M))
        r.append(human(b) if b else "-")
    blocked = su("iptables -L M7L_BLOCK -n 2>/dev/null")
    for r in rows:
        r.append("⛔" if r[1].upper() in blocked.upper() else "")
    if rows:
        table([tuple(r) for r in rows], ["IP", "MAC", "Name", "State", "Data", "Blocked"])
    ok(f"{len(rows)} devices on your hotspot")
    info("Data is counted from the first time you opened this tool (resets when the phone restarts)")


def human(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {u}"
        n /= 1024
    return f"{n:.1f} TB"
''')
nr("HS-Block", "Block / unblock a device on my hotspot (root)", r'''
def work():
    if not need_root():
        return
    su("iptables -N M7L_BLOCK 2>/dev/null; iptables -C FORWARD -j M7L_BLOCK 2>/dev/null || iptables -I FORWARD -j M7L_BLOCK; "
       "iptables -C INPUT -j M7L_BLOCK 2>/dev/null || iptables -I INPUT -j M7L_BLOCK")
    cur = re.findall(r"MAC ([0-9A-Fa-f:]{17})", su("iptables -L M7L_BLOCK -n"))
    if cur:
        info(_t("Blocked now") + ": " + ", ".join(cur))
    a = choose("Action", ["Block a device", "Unblock a device", "Unblock all"])
    if a == "Unblock all":
        su("iptables -F M7L_BLOCK"); ok("Done"); return
    if not a:
        return
    neigh = su("ip neigh show")
    devs = [(ip, mac) for ip, ifc, mac in re.findall(r"^(\d+\.\d+\.\d+\.\d+) dev (\S+) lladdr ([0-9a-f:]{17})", neigh, re.M) if not ifc.startswith(("wlan0", "rmnet"))]
    lst = cur if a.startswith("Unblock") else [m for _, m in devs]
    known = db()
    for i, m in enumerate(lst, 1):
        print(f"  {R}{i:>2}{W}) {m}  {known.get(m.lower(), {}).get('name', '')}")
    s = ask("Number (or MAC)")
    mac = lst[int(s) - 1] if s.isdigit() and 0 < int(s) <= len(lst) else macfmt(s)
    if not mac:
        return
    if a.startswith("Block"):
        su(f"iptables -A M7L_BLOCK -m mac --mac-source {mac} -j DROP")
        ok(f"Blocked {mac}")
    else:
        su(f"iptables -D M7L_BLOCK -m mac --mac-source {mac} -j DROP")
        ok(f"Unblocked {mac}")
''', "Blocks only your phone's hotspot, until the phone restarts")


# ======================================================================= background daemon file
NETMON = NR.replace("_drop_dead_proxy()", "") + r'''

def main_loop():
    open(PIDF, "w").write(str(os.getpid()))
    cfg = jload(CFG, {"devices_min": 5, "ping_sec": 30, "speed_min": 0, "alert": "untrusted"})
    ar = _AR
    T = (lambda e, a: a if ar else e)
    last_dev = last_speed = 0
    online = set()
    down_since = None
    first = True
    while True:
        now = time.time()
        # internet up / down
        up = False
        for h in ("1.1.1.1", "8.8.8.8", "9.9.9.9"):
            try:
                socket.create_connection((h, 53), 3).close(); up = True; break
            except Exception:
                pass
        if not up and down_since is None:
            down_since = int(now)
        elif up and down_since is not None:
            if now - down_since >= 10:
                open(OUTAGES, "a").write(f"{down_since}\t{int(now)}\n")
                notify("M7L Network", T(f"Internet was down for {int(now - down_since)} s", f"النت كان فاصل {int(now - down_since)} ثانية"))
            down_since = None
        # devices
        if now - last_dev >= cfg["devices_min"] * 60:
            last_dev = now
            try:
                found, net = scan(deep=True, quiet=True)
            except Exception:
                found, net = {}, None
            if net:
                known = db()
                cur = set(found)
                for m in cur - online:
                    d = found[m]
                    k = known.get(m)
                    name = (k or {}).get("name") or d.get("host") or d.get("vendor") or m
                    if not k:
                        log_event("new", m, d["ip"], name)
                        known[m] = {"first": int(now), "vendor": d.get("vendor", ""), "host": d.get("host", ""), "trusted": False}
                        if cfg["alert"] != "no alerts (log only)":
                            notify(T("⚠ New device on your network", "⚠ جهاز جديد دخل شبكتك"), f"{d['ip']}  {m}  {d.get('vendor') or d.get('host') or ''}")
                    else:
                        if not first:
                            log_event("join", m, d["ip"], name)
                        if not first and cfg["alert"] == "untrusted" and not k.get("trusted"):
                            notify(T("⚠ Untrusted device joined", "⚠ جهاز غير موثوق دخل الشبكة"), f"{name}  {d['ip']}")
                    known[m].update({"last": int(now), "ip": d["ip"]})
                for m in online - cur:
                    log_event("leave", m, "", (known.get(m) or {}).get("name", ""))
                for m in cur & online:
                    known[m]["last"] = int(now)
                jsave(DEV_DB, known)
                online = cur
                first = False
        # speed
        if cfg.get("speed_min") and now - last_speed >= cfg["speed_min"] * 60 and up:
            last_speed = now
            try:
                t0 = time.time(); n = 0
                r = urllib.request.urlopen(urllib.request.Request("https://speed.cloudflare.com/__down?bytes=25000000", headers={"User-Agent": UA}), timeout=40)
                while time.time() - t0 < 10:
                    b = r.read(65536)
                    if not b:
                        break
                    n += len(b)
                open(SPEEDS, "a").write(f"{int(time.time())},{n * 8 / (time.time() - t0) / 1e6:.2f}\n")
            except Exception:
                pass
        time.sleep(max(5, cfg["ping_sec"]))


if monitor_pid() and monitor_pid() != os.getpid():
    sys.exit(0)
try:
    main_loop()
finally:
    try:
        os.remove(PIDF)
    except Exception:
        pass
'''
