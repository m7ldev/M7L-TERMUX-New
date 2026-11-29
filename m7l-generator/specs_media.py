# MEDIA (ffmpeg) + TOOL DOWNLOAD (yt-dlp, gallery-dl, web images)
MD = "MEDIA"
TD = "TOOL DOWNLOAD"

MEDIA = r'''
import shutil, glob
VIDEO_EXT = (".mp4", ".mkv", ".avi", ".mov", ".webm", ".flv", ".3gp", ".3g2", ".wmv", ".ts", ".m2ts", ".mts", ".m4v", ".mpeg", ".mpg", ".vob", ".ogv", ".asf", ".mxf", ".f4v", ".divx", ".rm", ".rmvb", ".nut", ".y4m", ".dv", ".gif", ".hevc", ".h264", ".mjpeg")
AUDIO_EXT = (".mp3", ".m4a", ".aac", ".wav", ".flac", ".ogg", ".oga", ".opus", ".wma", ".amr", ".m4r", ".aiff", ".aif", ".ac3", ".eac3", ".mp2", ".au", ".caf", ".mka", ".wv", ".tta", ".dts", ".ape", ".3ga", ".weba")
IMAGE_EXT = (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".tif", ".gif", ".heic", ".heif", ".avif", ".ico", ".tga", ".ppm", ".pgm", ".pcx", ".jp2", ".jxl", ".psd", ".svg", ".dng", ".cr2", ".nef", ".arw")
LOOK = ["/sdcard/Download", "/sdcard/Download/M7L TERMUX", "/sdcard/DCIM/Camera", "/sdcard/DCIM", "/sdcard/Movies", "/sdcard/Music", "/sdcard/Pictures",
        "/sdcard/Pictures/Screenshots", "/sdcard/DCIM/Screenshots", "/sdcard/Android/media/com.whatsapp/WhatsApp/Media/WhatsApp Video",
        "/sdcard/Android/media/com.whatsapp/WhatsApp/Media/WhatsApp Images", "/sdcard/Telegram/Telegram Video", "/sdcard/Recordings"]


def askn(prompt):
    # numeric prompts: 0 is the number zero here; ⬅ button or b = back
    while True:
        v = globals().get("_menu_ask", ask)(prompt + "  (b = back)").strip()
        if v.lower() in ("b", "back", "@@m7l_back"):
            raise globals().get("BackToMenu", SystemExit)()
        if v == "@@M7L_FOLDER":
            m7l_take_folder(); continue
        if v == "" or re.fullmatch(r"[-+0-9.:x*]+", v):
            return v
        err("Numbers only please")


def need(cmd, pkg=None, pip=None):
    if shutil.which(cmd):
        return True
    info(f"Installing {cmd} (one time) ...")
    if pip:
        subprocess.run([sys.executable, "-m", "pip", "install", "-U", pip])
    else:
        subprocess.run(["pkg", "install", "-y", pkg or cmd])
    if not shutil.which(cmd):
        err(f"{cmd} is not available – open Settings → Download basic tools"); return False
    return True


def human(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {u}"
        n /= 1024
    return f"{n:.1f} TB"


def media_dirs():
    here = os.path.abspath(os.getcwd())
    return [here] if here != os.path.dirname(os.path.abspath(__file__)) else LOOK


def where():
    d = media_dirs()
    return d[0] if len(d) == 1 else "Download, DCIM, Movies, Music, WhatsApp, Telegram"


def pick(exts, what="file"):
    while True:
        files = []
        for d in media_dirs():
            try:
                for f in os.listdir(d):
                    fp = os.path.join(d, f)
                    if f.lower().endswith(exts) and os.path.isfile(fp) and fp not in files:
                        files.append(fp)
            except Exception:
                pass
        files.sort(key=lambda p: -os.path.getmtime(p))
        files = files[:60]
        print(f"\n  {Y}📁 {where()}{W}")
        print(f"  {C}To use another folder: tap 📁 at the top → choose the folder → 'Use here'{W}\n")
        for i, p in enumerate(files, 1):
            print(f"  {R}{i:>2}{W}) {short(os.path.basename(p), 46):<46} {C}{human(os.path.getsize(p))}{W}")
        if not files:
            err(_t("Nothing here (allow storage permission, or pick another folder with 📁)"))
        print(f"  {Y} 0{W}) ⬅ Back")
        PICKING[0] = True
        try:
            c = ask(_t("Number of the") + " " + _t(what)).strip().strip("'\"")
        except FolderChanged:
            continue
        finally:
            PICKING[0] = False
        if c.isdigit() and 0 < int(c) <= len(files):
            return files[int(c) - 1]
        p = os.path.expanduser(c)
        if c and os.path.isfile(p):
            return p
        if c and os.path.isdir(p):
            os.chdir(p); continue
        if not files:
            return None
        err("Choose a number from the list")


def pick_folder():
    while True:
        d = media_dirs()
        folder = d[0] if len(d) == 1 else "/sdcard/Download"
        print(f"\n  {Y}📁 Folder: {folder}{W}")
        print(f"  {C}Another folder? tap 📁 at the top → choose → 'Use here'{W}")
        PICKING[0] = True
        try:
            ask("Enter = use this folder")
        except FolderChanged:
            continue
        finally:
            PICKING[0] = False
        if os.path.isdir(folder):
            return folder
        err("Folder not found"); return None


def outp(src, ext, tag=""):
    base = os.path.splitext(os.path.basename(src))[0]
    p = os.path.join(out_dir(), f"{base}{tag}{ext}")
    if os.path.abspath(p) == os.path.abspath(src):
        p = os.path.join(out_dir(), f"{base}{tag}_m7l{ext}")
    return p


def ff(args, out=None, quiet=False):
    if not need("ffmpeg"):
        return False
    cmd = ["ffmpeg", "-hide_banner", "-y", "-loglevel", "error", "-stats"] + args + ([out] if out else [])
    t = time.time()
    r = subprocess.run(cmd)
    if r.returncode == 0 and (not out or os.path.exists(out)):
        if not quiet:
            ok(f"Done in {time.time() - t:.0f}s → {out or ''}" + (f"  ({human(os.path.getsize(out))})" if out and os.path.isfile(out) else ""))
        return True
    if not quiet:
        err("ffmpeg failed (see the message above)")
    return False


def probe(p):
    if not need("ffprobe", "ffmpeg"):
        return {}
    r = subprocess.run(["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", p], capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {}


def duration(p):
    try:
        return float(probe(p)["format"]["duration"])
    except Exception:
        return 0.0


def codecs_for(ext):
    return {".webm": ["-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "33", "-c:a", "libopus"], ".ogv": ["-c:v", "libtheora", "-q:v", "7", "-c:a", "libvorbis"],
            ".wmv": ["-c:v", "wmv2", "-b:v", "2M", "-c:a", "wmav2"], ".flv": ["-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac"],
            ".avi": ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-c:a", "libmp3lame"], ".mpeg": ["-c:v", "mpeg2video", "-q:v", "3", "-c:a", "mp2"],
            ".mpg": ["-c:v", "mpeg2video", "-q:v", "3", "-c:a", "mp2"], ".vob": ["-c:v", "mpeg2video", "-q:v", "3", "-c:a", "ac3"],
            ".asf": ["-c:v", "wmv2", "-b:v", "2M", "-c:a", "wmav2"], ".mxf": ["-c:v", "mpeg2video", "-q:v", "3", "-c:a", "pcm_s16le", "-ar", "48000"],
            ".y4m": ["-pix_fmt", "yuv420p", "-an"], ".3g2": ["-c:v", "libx264", "-preset", "veryfast", "-vf", "scale=-2:480", "-c:a", "aac", "-ar", "44100"],
            ".gif": ["-vf", "fps=12,scale=480:-2:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse", "-an"],
            ".webp": ["-c:v", "libwebp", "-loop", "0", "-vf", "fps=15,scale=480:-2", "-an"], ".apng": ["-plays", "0", "-f", "apng", "-vf", "fps=12,scale=480:-2", "-an"],
            ".3gp": ["-c:v", "libx264", "-preset", "veryfast", "-vf", "scale=-2:480", "-c:a", "aac", "-ar", "44100"]
            }.get(ext, ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-c:a", "aac", "-b:a", "160k"])


def choose(title, options):
    for i, o in enumerate(options, 1):
        print(f"  {R}{i:>2}{W}) {_t(o)}")
    print(f"  {Y} 0{W}) ⬅ Back")
    c = ask(title)
    return options[int(c) - 1] if c.isdigit() and 0 < int(c) <= len(options) else None
'''

VFMT = [".mp4", ".mkv", ".avi", ".mov", ".webm", ".flv", ".3gp", ".3g2", ".wmv", ".ts", ".m2ts", ".m4v", ".mpeg", ".mpg", ".vob", ".ogv", ".asf", ".mxf", ".f4v", ".nut", ".y4m", ".gif", ".webp (animated)", ".apng (animated)"]
AFMT = [".mp3", ".m4a", ".aac", ".wav", ".flac", ".ogg", ".oga", ".opus", ".wma", ".ac3", ".eac3", ".aiff", ".alac (lossless m4a)", ".amr", ".mp2", ".au", ".caf", ".mka", ".wv", ".tta", ".m4r (iPhone ringtone)", ".dts"]
IFMT = [".jpg", ".png", ".webp", ".bmp", ".tiff", ".gif"]


def media(cat, name, title, body, sub=""):
    tool(cat, name, MEDIA + "\n" + textwrap.dedent(body).strip() + f'''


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


A_CODEC = {".mp3": ["-c:a", "libmp3lame"], ".m4a": ["-c:a", "aac"], ".aac": ["-c:a", "aac"], ".wav": ["-c:a", "pcm_s16le"], ".flac": ["-c:a", "flac"],
           ".ogg": ["-c:a", "libvorbis"], ".opus": ["-c:a", "libopus"], ".wma": ["-c:a", "wmav2"], ".ac3": ["-c:a", "ac3"], ".aiff": ["-c:a", "pcm_s16be"],
           ".oga": ["-c:a", "libvorbis"], ".eac3": ["-c:a", "eac3"], ".alac": ["-c:a", "alac"], ".amr": ["-c:a", "libopencore_amrnb", "-ar", "8000", "-ac", "1"],
           ".mp2": ["-c:a", "mp2"], ".au": ["-c:a", "pcm_s16be"], ".caf": ["-c:a", "alac"], ".mka": ["-c:a", "libopus"], ".wv": ["-c:a", "wavpack"],
           ".tta": ["-c:a", "tta"], ".m4r": ["-c:a", "aac", "-t", "40"], ".dts": ["-c:a", "dca", "-strict", "-2"]}

# ================================================================ VIDEO
media(MD, "V-Convert", "Video: convert to any format", f'''
FORMATS = {VFMT!r}


def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    ext = choose("Convert to", FORMATS)
    if not ext:
        return
    ext = ext.split()[0]
    out = outp(src, ext)
    info("Trying fast mode (no quality loss) ...")
    if ext in (".mp4", ".mkv", ".mov", ".m4v", ".ts", ".m2ts", ".nut", ".f4v", ".flv", ".avi") and ff(["-i", src, "-map", "0", "-c", "copy"], out, quiet=True):
        ok(f"Done (fast copy) → {{out}}  ({{human(os.path.getsize(out))}})"); return
    info("Re-encoding (slower) ...")
    ff(["-i", src] + codecs_for(ext), out)
''')
media(MD, "V-Mp4Mkv", "MP4 ⇄ MKV (instant, no quality loss)", r'''
def work():
    src = pick((".mp4", ".mkv", ".m4v", ".mov"), "MP4 or MKV video")
    if not src:
        return
    ext = ".mkv" if not src.lower().endswith(".mkv") else ".mp4"
    out = outp(src, ext)
    if not ff(["-i", src, "-map", "0", "-c", "copy"] + (["-map", "-0:s", "-map", "-0:d"] if ext == ".mp4" else []), out, quiet=True):
        info("Some streams don't fit MP4 – re-encoding audio/subtitles ...")
        ff(["-i", src, "-map", "0:v", "-map", "0:a?", "-c:v", "copy", "-c:a", "aac"], out)
    else:
        ok(f"Done → {out}  ({human(os.path.getsize(out))})")
''')
media(MD, "V-BatchConvert", "Batch convert a whole folder of videos", f'''
FORMATS = {VFMT!r}


def work():
    d = pick_folder()
    if not d:
        return
    ext = choose("Convert all to", FORMATS)
    if not ext:
        return
    ext = ext.split()[0]
    files = [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith(VIDEO_EXT) and not f.lower().endswith(ext)]
    if not files:
        err("No videos in this folder"); return
    ok(f"{{len(files)}} videos")
    for i, f in enumerate(files, 1):
        print(f"\\n{{Y}}[{{i}}/{{len(files)}}]{{W}} {{os.path.basename(f)}}")
        out = outp(f, ext)
        if not (ext in (".mp4", ".mkv", ".mov", ".m4v", ".ts") and ff(["-i", f, "-map", "0", "-c", "copy"], out, quiet=True)):
            ff(["-i", f] + codecs_for(ext), out)
''')
media(MD, "V-Compress", "Compress video (smaller size)", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    lvl = choose("Compression", ["Light  (best quality)", "Medium (recommended)", "Strong (small file)", "Extreme (very small)"])
    crf = {"L": 23, "M": 28, "S": 32, "E": 36}[lvl[0]] if lvl else 28
    res = choose("Max height", ["Keep", "1080p", "720p", "480p", "360p"]) or "Keep"
    vf = [] if res == "Keep" else ["-vf", f"scale=-2:'min({res[:-1]},ih)'"]
    out = outp(src, ".mp4", "_small")
    before = os.path.getsize(src)
    if ff(["-i", src] + vf + ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart"], out):
        kv("Before → after", f"{human(before)} → {human(os.path.getsize(out))}  (-{(1 - os.path.getsize(out) / before) * 100:.0f}%)")
''')
media(MD, "V-Resize", "Change resolution", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    r = choose("Height", ["2160 (4K)", "1440", "1080", "720", "480", "360", "240", "Custom W:H"])
    if not r:
        return
    scale = askn("Size like 1280:720") if r.startswith("Custom") else f"-2:{r.split()[0]}"
    ff(["-i", src, "-vf", f"scale={scale}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-c:a", "copy"], outp(src, ".mp4", "_" + scale.split(":")[-1] + "p"))
''')
media(MD, "V-Trim", "Cut / trim a part of a video", r'''
def work():
    src = pick(VIDEO_EXT + AUDIO_EXT, "video or audio")
    if not src:
        return
    kv("Duration", time.strftime("%H:%M:%S", time.gmtime(duration(src))))
    a = askn("Start (e.g. 00:01:10 or 70)") or "0"
    b = askn("End (e.g. 00:02:00, Enter = to the end)")
    exact = ask("Exact cut? slower (y/N)").lower() == "y"
    ext = os.path.splitext(src)[1]
    secs = lambda t: sum(float(x) * m for x, m in zip(reversed(t.split(":")), (1, 60, 3600)))
    args = ["-ss", str(secs(a)), "-i", src] + (["-t", str(secs(b) - secs(a))] if b else [])
    ff(args + (codecs_for(ext) if exact else ["-c", "copy", "-avoid_negative_ts", "make_zero"]), outp(src, ext, "_cut"))
''')
media(MD, "V-Split", "Split video into equal parts (WhatsApp status 30s)", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    sec = askn("Part length in seconds [30]") or "30"
    base = os.path.splitext(os.path.basename(src))[0]
    pat = os.path.join(out_dir(), base + "_part%03d.mp4")
    ff(["-i", src, "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-c:a", "aac", "-force_key_frames", f"expr:gte(t,n_forced*{sec})",
           "-f", "segment", "-segment_time", sec, "-reset_timestamps", "1"], pat, quiet=True)
    if True:
        ok(f"Saved parts: {len(glob.glob(glob.escape(os.path.join(out_dir(), base)) + '_part*.mp4'))} files in {out_dir()}")
''')
media(MD, "V-Merge", "Merge / join videos", r'''
def work():
    files = []
    info("Add the videos in order")
    while True:
        p = pick(VIDEO_EXT, f"video #{len(files) + 1}") if not files or ask("Add another? (Y/n)").lower() != "n" else None
        if not p:
            break
        files.append(p)
    if len(files) < 2:
        err("Need at least 2 videos"); return
    lst = os.path.join(out_dir(), ".m7l_concat.txt")
    open(lst, "w").write("".join("file '" + f.replace("'", "'\\''") + "'\n" for f in files))
    out = outp(files[0], ".mp4", "_merged")
    if not ff(["-f", "concat", "-safe", "0", "-i", lst, "-c", "copy"], out, quiet=True):
        info("Videos differ – re-encoding to join ...")
        inputs = sum((["-i", f] for f in files), [])
        n = len(files)
        filt = "".join(f"[{i}:v]scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30[v{i}];" for i in range(n))
        filt += "".join(f"[v{i}][{i}:a]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
        ff(inputs + ["-filter_complex", filt, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac"], out)
    else:
        ok(f"Done → {out}")
    os.remove(lst)
''')
media(MD, "V-Mute", "Remove audio (mute video)", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if src:
        ff(["-i", src, "-an", "-c:v", "copy"], outp(src, os.path.splitext(src)[1], "_muted"))
''')
media(MD, "V-AddAudio", "Replace / add music to a video", r'''
def work():
    v = pick(VIDEO_EXT, "video")
    a = pick(AUDIO_EXT, "audio / music") if v else None
    if not a:
        return
    mode = choose("Mode", ["Replace original sound", "Mix music with original sound"])
    out = outp(v, ".mp4", "_music")
    if mode and mode.startswith("Mix"):
        vol = askn("Music volume 0.1-1.0 [0.4]") or "0.4"
        ff(["-i", v, "-i", a, "-filter_complex", f"[1:a]volume={vol}[m];[0:a][m]amix=inputs=2:duration=first[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-shortest"], out)
    else:
        ff(["-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-shortest"], out)
''')
media(MD, "V-ToGIF", "Video → GIF", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    a = askn("Start second [0]") or "0"; d = askn("Length seconds [5]") or "5"; w = askn("Width px [480]") or "480"; fps = askn("FPS [12]") or "12"
    ff(["-ss", a, "-t", d, "-i", src, "-vf", f"fps={fps},scale={w}:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse", "-loop", "0"], outp(src, ".gif"))
''')
media(MD, "V-Frames", "Extract pictures from a video", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    m = choose("Mode", ["One picture every N seconds", "One picture at a time (e.g. 00:00:12)", "All frames (many files!)"])
    base = os.path.join(out_dir(), os.path.splitext(os.path.basename(src))[0])
    if not m:
        return
    if m.startswith("One picture every"):
        n = askn("Every N seconds [2]") or "2"
        ff(["-i", src, "-vf", f"fps=1/{n}", "-q:v", "2"], base + "_%04d.jpg", quiet=True)
    elif m.startswith("One picture at"):
        t = ask("Time"); ff(["-ss", t, "-i", src, "-frames:v", "1", "-q:v", "1"], base + "_" + t.replace(":", "-") + ".jpg"); return
    else:
        ff(["-i", src, "-q:v", "2"], base + "_%05d.jpg", quiet=True)
    ok(f"Saved {len(glob.glob(glob.escape(base) + '_*.jpg'))} pictures in {out_dir()}")
''')
media(MD, "V-Speed", "Speed up / slow motion", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    s = float(askn("Speed (0.25 = slow motion, 2 = double) [2]") or 2)
    at, x = [], s
    while x > 2:
        at.append("atempo=2.0"); x /= 2
    while x < 0.5:
        at.append("atempo=0.5"); x /= 0.5
    at.append(f"atempo={x}")
    ff(["-i", src, "-filter_complex", f"[0:v]setpts={1 / s}*PTS[v];[0:a]{','.join(at)}[a]", "-map", "[v]", "-map", "[a]?", "-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac"], outp(src, ".mp4", f"_x{s:g}"))
''')
media(MD, "V-Rotate", "Rotate / flip video", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    r = choose("Rotate", ["90° right", "90° left", "180°", "Flip horizontal (mirror)", "Flip vertical"])
    if not r:
        return
    f = "transpose=1" if r.startswith("90° r") else "transpose=2" if r.startswith("90° l") else "transpose=1,transpose=1" if r.startswith("180") else "hflip" if "horiz" in r else "vflip"
    ff(["-i", src, "-vf", f, "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-c:a", "copy"], outp(src, ".mp4", "_rot"))
''')
media(MD, "V-Subtitles", "Subtitles: add / burn / extract", r'''
def work():
    m = choose("Mode", ["Add subtitle track (MKV, can turn on/off)", "Burn subtitles into the picture", "Extract subtitles from a video (SRT)"])
    if not m:
        return
    v = pick(VIDEO_EXT, "video")
    if not v:
        return
    if m.startswith("Extract"):
        ff(["-i", v, "-map", "0:s:0"], outp(v, ".srt")); return
    s = pick((".srt", ".ass", ".vtt"), "subtitle file (.srt)")
    if not s:
        return
    if m.startswith("Add"):
        ff(["-i", v, "-i", s, "-map", "0", "-map", "1", "-c", "copy", "-c:s", "srt", "-metadata:s:s:0", "language=ara"], outp(v, ".mkv", "_subs"))
    else:
        ff(["-i", v, "-vf", "subtitles='" + s.replace("'", "\\'") + "':force_style='FontSize=22'", "-c:v", "libx264", "-preset", "veryfast", "-c:a", "copy"], outp(v, ".mp4", "_hardsub"))
''')
media(MD, "V-Watermark", "Add logo / watermark", r'''
def work():
    v = pick(VIDEO_EXT, "video")
    logo = pick(IMAGE_EXT, "logo image (PNG)") if v else None
    if not logo:
        return
    pos = choose("Position", ["top-right", "top-left", "bottom-right", "bottom-left", "center"]) or "top-right"
    xy = {"top-right": "W-w-20:20", "top-left": "20:20", "bottom-right": "W-w-20:H-h-20", "bottom-left": "20:H-h-20", "center": "(W-w)/2:(H-h)/2"}[pos]
    size = askn("Logo width px [200]") or "200"
    ff(["-i", v, "-i", logo, "-filter_complex", f"[1]scale={size}:-1[l];[0][l]overlay={xy}", "-c:v", "libx264", "-preset", "veryfast", "-c:a", "copy"], outp(v, ".mp4", "_logo"))
''')
media(MD, "V-Reverse", "Reverse video (play backwards)", r'''
def work():
    src = pick(VIDEO_EXT, "video (short clips are best)")
    if src:
        ff(["-i", src, "-vf", "reverse", "-af", "areverse", "-c:v", "libx264", "-preset", "veryfast"], outp(src, ".mp4", "_reverse"))
''')
media(MD, "V-FPS", "Change frame rate (FPS)", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if src:
        f = askn("New FPS (24 / 30 / 60) [30]") or "30"
        ff(["-i", src, "-filter:v", f"fps={f}", "-c:v", "libx264", "-preset", "veryfast", "-c:a", "copy"], outp(src, ".mp4", f"_{f}fps"))
''')
media(MD, "V-Slideshow", "Pictures → video slideshow", r'''
def work():
    d = pick_folder()
    if not d:
        return
    imgs = [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith(IMAGE_EXT)]
    if not imgs:
        err("No pictures in this folder"); return
    sec = askn("Seconds per picture [3]") or "3"
    music = pick(AUDIO_EXT, "music (optional)") if ask("Add music? (y/N)").lower() == "y" else None
    lst = os.path.join(out_dir(), ".m7l_imgs.txt")
    open(lst, "w").write("".join(f"file '{p}'\nduration {sec}\n" for p in imgs) + f"file '{imgs[-1]}'\n")
    out = os.path.join(out_dir(), "slideshow_" + time.strftime("%H%M%S") + ".mp4")
    args = ["-f", "concat", "-safe", "0", "-i", lst] + (["-i", music, "-shortest"] if music else [])
    ff(args + ["-vf", "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,format=yuv420p", "-r", "30", "-c:v", "libx264", "-preset", "veryfast"] + (["-c:a", "aac"] if music else []), out)
    os.remove(lst)
''')
media(MD, "V-ContactSheet", "Video thumbnails sheet (preview grid)", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    d = duration(src) or 60
    ff(["-i", src, "-vf", f"fps=16/{d:.2f},scale=320:-1,tile=4x4", "-frames:v", "1", "-q:v", "3"], outp(src, ".jpg", "_sheet"))
''')
media(MD, "V-Info", "Media file info", r'''
def work():
    src = pick(VIDEO_EXT + AUDIO_EXT + IMAGE_EXT, "media file")
    if not src:
        return
    d = probe(src); f = d.get("format", {})
    kv("File", os.path.basename(src)); kv("Size", human(int(f.get("size", 0) or 0))); kv("Container", f.get("format_long_name"))
    kv("Duration", time.strftime("%H:%M:%S", time.gmtime(float(f.get("duration", 0) or 0)))); kv("Bitrate", f"{int(f.get('bit_rate', 0) or 0) // 1000} kb/s")
    for s in d.get("streams", []):
        t = s.get("codec_type")
        if t == "video":
            fr = s.get("r_frame_rate", "0/1").split("/")
            kv("Video", f"{s.get('codec_name')} {s.get('width')}x{s.get('height')} {float(fr[0]) / max(1, float(fr[1])):.2f} fps")
        elif t == "audio":
            kv("Audio", f"{s.get('codec_name')} {s.get('sample_rate')} Hz {s.get('channels')} ch {s.get('tags', {}).get('language', '')}")
        elif t == "subtitle":
            kv("Subtitle", f"{s.get('codec_name')} {s.get('tags', {}).get('language', '')}")
    for k, v in (f.get("tags") or {}).items():
        kv("  " + k, short(v, 60))
''')

# ================================================================ AUDIO
media(MD, "A-VideoToMP3", "Video → MP3", r'''
def work():
    src = pick(VIDEO_EXT + AUDIO_EXT, "video")
    if not src:
        return
    br = choose("Quality", ["320 kbps (best)", "192 kbps (good)", "128 kbps (small)"]) or "192"
    ff(["-i", src, "-vn", "-c:a", "libmp3lame", "-b:a", br.split()[0] + "k", "-map_metadata", "0"], outp(src, ".mp3"))
''')
media(MD, "A-Convert", "Audio / video → any audio format", f'''
FORMATS = {AFMT!r}
CODEC = {A_CODEC!r}


def work():
    src = pick(VIDEO_EXT + AUDIO_EXT, "audio or video")
    if not src:
        return
    ext = choose("Convert to", FORMATS)
    if ext:
        ext = ext.split()[0]
        a = CODEC[ext] + (["-b:a", "192k"] if ext in (".mp3", ".m4a", ".aac", ".ogg", ".oga", ".opus", ".wma", ".ac3", ".eac3", ".mp2", ".mka", ".m4r") else [])
        ff(["-i", src, "-vn"] + a + (["-f", "ipod"] if ext == ".m4r" else []), outp(src, ".m4a" if ext == ".alac" else ext, "_alac" if ext == ".alac" else ""))
''')
media(MD, "A-BatchMP3", "Batch: whole folder → MP3", r'''
def work():
    d = pick_folder()
    if not d:
        return
    files = [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith(VIDEO_EXT + AUDIO_EXT) and not f.lower().endswith(".mp3")]
    if not files:
        err("No audio / video files in this folder"); return
    ok(f"{len(files)} files")
    for i, f in enumerate(files, 1):
        print(f"{Y}[{i}/{len(files)}]{W} {os.path.basename(f)}")
        ff(["-i", f, "-vn", "-c:a", "libmp3lame", "-b:a", "192k"], outp(f, ".mp3"))
''')
media(MD, "A-Ringtone", "Ringtone maker (cut + fade)", r'''
def work():
    src = pick(AUDIO_EXT + VIDEO_EXT, "song")
    if not src:
        return
    a = askn("Start (e.g. 0:45) [0]") or "0"; d = askn("Length seconds [30]") or "30"
    ext = choose("Format", [".mp3", ".m4a", ".ogg"]) or ".mp3"
    fade = f"afade=t=in:d=1,afade=t=out:st={float(d) - 2}:d=2"
    ff(["-ss", a, "-t", d, "-i", src, "-vn", "-af", fade, "-b:a", "192k"], outp(src, ext, "_ringtone"))
''')
media(MD, "A-Volume", "Volume boost / reduce", r'''
def work():
    src = pick(AUDIO_EXT + VIDEO_EXT, "audio or video")
    if not src:
        return
    db = askn("Change in dB (+6 louder, -6 quieter) [+6]") or "6"
    ext = os.path.splitext(src)[1]
    ff(["-i", src, "-af", f"volume={db}dB,alimiter=limit=0.95", "-c:v", "copy"], outp(src, ext, "_vol"))
''')
media(MD, "A-Normalize", "Normalize loudness (same volume everywhere)", r'''
def work():
    src = pick(AUDIO_EXT + VIDEO_EXT, "audio or video")
    if src:
        ff(["-i", src, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy"], outp(src, os.path.splitext(src)[1], "_normal"))
''')
media(MD, "A-Merge", "Join audio files", r'''
def work():
    files = []
    while True:
        p = pick(AUDIO_EXT, f"audio #{len(files) + 1}")
        if not p:
            break
        files.append(p)
        if ask("Add another? (Y/n)").lower() == "n":
            break
    if len(files) < 2:
        return
    inputs = sum((["-i", f] for f in files), [])
    ff(inputs + ["-filter_complex", "".join(f"[{i}:a]" for i in range(len(files))) + f"concat=n={len(files)}:v=0:a=1[a]", "-map", "[a]", "-b:a", "192k"], outp(files[0], ".mp3", "_joined"))
''')
media(MD, "A-Effects", "Audio effects (bass, 8D, echo, speed, pitch...)", r'''
FX = {"Bass boost": "bass=g=10", "Treble boost": "treble=g=6", "8D audio (rotating)": "apulsator=hz=0.08", "Echo": "aecho=0.8:0.88:60:0.4",
      "Speed 1.25x": "atempo=1.25", "Speed 1.5x": "atempo=1.5", "Slow 0.8x": "atempo=0.8", "Pitch up (chipmunk)": "asetrate=44100*1.25,aresample=44100,atempo=0.8",
      "Pitch down (deep voice)": "asetrate=44100*0.8,aresample=44100,atempo=1.25", "Reverse": "areverse", "Noise reduction": "afftdn=nf=-25",
      "Remove silence": "silenceremove=stop_periods=-1:stop_duration=0.5:stop_threshold=-45dB", "Mono": "pan=mono|c0=.5*c0+.5*c1", "Radio / phone voice": "highpass=f=300,lowpass=f=3400"}


def work():
    src = pick(AUDIO_EXT + VIDEO_EXT, "audio")
    if not src:
        return
    k = choose("Effect", list(FX))
    if k:
        ff(["-i", src, "-vn", "-af", FX[k], "-b:a", "192k"], outp(src, ".mp3", "_" + re.sub(r"\W+", "", k.split()[0]).lower()))
''')
media(MD, "A-ToVideo", "Audio + picture → video (for YouTube / status)", r'''
def work():
    a = pick(AUDIO_EXT, "audio")
    img = pick(IMAGE_EXT, "picture") if a else None
    if img:
        ff(["-loop", "1", "-i", img, "-i", a, "-vf", "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
            "-c:v", "libx264", "-tune", "stillimage", "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k", "-shortest"], outp(a, ".mp4"))
''')
media(MD, "A-Record", "Record from microphone", r'''
def work():
    sec = askn("Seconds [10]") or "10"
    out = os.path.join(out_dir(), "record_" + time.strftime("%Y%m%d_%H%M%S") + ".m4a")
    info("Recording ... (needs Termux:API)")
    subprocess.run(["termux-microphone-record", "-f", out, "-l", sec]); time.sleep(int(sec) + 1)
    subprocess.run(["termux-microphone-record", "-q"], capture_output=True)
    ok(f"Saved {out}") if os.path.exists(out) else err("Recording failed – install the Termux:API app")
''')

# ================================================================ IMAGES
media(MD, "I-Convert", "Image: convert format", f'''
FORMATS = {IFMT!r}


def work():
    src = pick(IMAGE_EXT, "picture")
    if not src:
        return
    ext = choose("Convert to", FORMATS)
    if ext:
        ff(["-i", src] + (["-q:v", "2"] if ext == ".jpg" else ["-quality", "90"] if ext == ".webp" else []), outp(src, ext))
''')
media(MD, "I-Batch", "Images: batch convert / resize a folder", f'''
FORMATS = {IFMT!r}


def work():
    d = pick_folder()
    if not d:
        return
    ext = choose("Convert all to", FORMATS)
    if not ext:
        return
    w = askn("Max width px (Enter = keep size)")
    files = [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith(IMAGE_EXT)]
    if not files:
        err("No pictures in this folder"); return
    n = 0
    for i, f in enumerate(files, 1):
        print(f"{{Y}}[{{i}}/{{len(files)}}]{{W}} {{os.path.basename(f)}}")
        n += bool(ff(["-i", f] + (["-vf", f"scale='min({{w}},iw)':-2"] if w else []) + (["-q:v", "3"] if ext == ".jpg" else []), outp(f, ext, "_m7l"), quiet=True))
    (ok if n else err)(f"Saved {{n}} of {{len(files)}} pictures in {{out_dir()}}")
''')
media(MD, "I-Resize", "Image: resize / compress", r'''
def work():
    src = pick(IMAGE_EXT, "picture")
    if not src:
        return
    w = askn("New width px (e.g. 1080)") or "1080"
    q = askn("JPG quality 2(best)-31 [4]") or "4"
    out = outp(src, ".jpg", f"_{w}")
    if ff(["-i", src, "-vf", f"scale={w}:-2", "-q:v", q], out):
        kv("Before → after", f"{human(os.path.getsize(src))} → {human(os.path.getsize(out))}")
''')
media(MD, "I-Edit", "Image: rotate, flip, crop, effects", r'''
OPS = {"Rotate 90° right": "transpose=1", "Rotate 90° left": "transpose=2", "Flip / mirror": "hflip", "Black & white": "format=gray", "Negative": "negate",
       "Blur": "boxblur=6:1", "Sharpen": "unsharp=5:5:1.2", "Brighter": "eq=brightness=0.08:contrast=1.1", "More colors": "eq=saturation=1.6",
       "Square crop (center)": "crop='min(iw,ih)':'min(iw,ih)'", "Sepia": "colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131",
       "Circle-ready 1:1 512px": "crop='min(iw,ih)':'min(iw,ih)',scale=512:512", "Custom crop W:H:X:Y": None}


def work():
    src = pick(IMAGE_EXT, "picture")
    if not src:
        return
    k = choose("Edit", list(OPS))
    if not k:
        return
    f = OPS[k] or "crop=" + ask("W:H:X:Y (e.g. 800:800:100:50)")
    ff(["-i", src, "-vf", f, "-q:v", "2"], outp(src, os.path.splitext(src)[1] if src.lower().endswith((".png", ".jpg", ".jpeg", ".webp")) else ".png", "_edit"))
''')
media(MD, "I-StripMetadata", "Remove hidden data (EXIF / GPS) from photos", r'''
def work():
    src = pick(IMAGE_EXT, "photo")
    if src:
        ff(["-i", src, "-map_metadata", "-1", "-q:v", "2"], outp(src, os.path.splitext(src)[1], "_clean"))
        info("The new copy has no camera, date or GPS location data")
''')
media(MD, "I-ToGIF", "Pictures → animated GIF", r'''
def work():
    d = pick_folder()
    if not d:
        return
    imgs = [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith(IMAGE_EXT)]
    if not imgs:
        err("No pictures in this folder"); return
    fps = askn("Pictures per second [2]") or "2"
    lst = os.path.join(out_dir(), ".m7l_gif.txt")
    open(lst, "w").write("".join(f"file '{p}'\nduration {1 / float(fps)}\n" for p in imgs))
    ff(["-f", "concat", "-safe", "0", "-i", lst, "-vf", "scale=480:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse", "-loop", "0"],
       os.path.join(out_dir(), "animation_" + time.strftime("%H%M%S") + ".gif"))
    os.remove(lst)
''')

# ================================================================ DOWNLOADERS (yt-dlp)
YT = r'''
_M7L_SITES = (("instagram.com", "instagram"), ("instagr.am", "instagram"), ("facebook.com", "facebook"), ("fb.watch", "facebook"),
              ("fb.com", "facebook"), ("tiktok.com", "tiktok"), ("x.com", "x"), ("twitter.com", "x"), ("snapchat.com", "snapchat"),
              ("youtube.com", "youtube"), ("youtu.be", "youtube"))


def _m7l_say(en, ar):
    return ar if globals().get("_AR") else en


def _m7l_site(args):
    for a in args:
        a = str(a).lower()
        if "://" not in a and not a.startswith("www."):
            continue
        for host, site in _M7L_SITES:
            if host in a:
                return site
    return None


def _m7l_cookies(site):
    """The login saved with the app's 🔑 sign-in screen (or a cookies.txt you put there yourself)."""
    for d in (os.path.expanduser("~/.m7l/cookies"), "/sdcard/Download/M7L TERMUX/cookies"):
        for n in (site + ".txt", "cookies.txt"):
            p = os.path.join(d, n)
            try:
                if os.path.isfile(p) and os.path.getsize(p) > 40:
                    return p
            except Exception:
                pass
    return None


_M7L_OLD_YTDLP = "2026.6.9"   # last yt-dlp that reads public Instagram posts without curl_cffi


def _m7l_has_curl_cffi():
    try:
        r = subprocess.run([sys.executable, "-c", "import curl_cffi"], capture_output=True, timeout=30)
        return r.returncode == 0
    except Exception:
        return False


def _m7l_instagram_ready():
    """New yt-dlp needs curl_cffi for public Instagram posts. Try to add it once; tell the caller if it is there."""
    if _m7l_has_curl_cffi():
        return True
    flag = os.path.expanduser("~/.m7l/curl_cffi.tried")
    if not os.path.exists(flag):
        info(_m7l_say("Adding curl_cffi for Instagram (one time) ...", "إضافة curl_cffi لانستقرام (مرة وحدة) ..."))
        subprocess.run([sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "-q", "curl_cffi"])
        try:
            os.makedirs(os.path.dirname(flag), exist_ok=True)
            open(flag, "w").close()
        except Exception:
            pass
    return _m7l_has_curl_cffi()


def _m7l_old_ytdlp():
    """A private copy of the older yt-dlp, used for Instagram when curl_cffi cannot be installed."""
    d = os.path.expanduser("~/.m7l/yt-dlp-" + _M7L_OLD_YTDLP)
    if not os.path.isdir(os.path.join(d, "yt_dlp")):
        info(_m7l_say("Getting yt-dlp " + _M7L_OLD_YTDLP + " for Instagram (one time) ...",
                      "تحميل yt-dlp " + _M7L_OLD_YTDLP + " لانستقرام (مرة وحدة) ..."))
        subprocess.run([sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "-q", "--no-deps",
                        "--upgrade", "--target", d, "yt-dlp==" + _M7L_OLD_YTDLP])
    return d if os.path.isdir(os.path.join(d, "yt_dlp")) else None


def _m7l_run(cmd, env=None):
    """Runs yt-dlp showing its output live; returns (exit code, last part of the output)."""
    tail = b""
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
    try:
        while True:
            chunk = os.read(p.stdout.fileno(), 4096)
            if not chunk:
                break
            try:
                sys.stdout.buffer.write(chunk)
                sys.stdout.flush()
            except Exception:
                pass
            tail = (tail + chunk)[-6000:]
        return p.wait(), tail.decode("utf-8", "replace").lower()
    except KeyboardInterrupt:
        p.terminate()
        raise


def _m7l_login_error(low):
    return any(k in low for k in ("login", "log in", "logged-in", "--cookies", "rate-limit", "rate limit", "sign in",
                                  "not granting access", "requested content is not available", "empty media response"))


_M7L_KINDS = (
    ("video", ("mp4", "mkv", "mov", "webm", "avi", "3gp", "m4v", "flv", "ts", "wmv", "mpg", "mpeg", "gif")),
    ("images", ("jpg", "jpeg", "png", "webp", "bmp", "heic", "heif", "tif", "tiff", "svg")),
    ("music", ("mp3", "m4a", "wav", "aac", "ogg", "opus", "flac", "amr", "wma", "mid", "midi")),
    ("apk", ("apk", "apks", "xapk", "aab", "apkm")),
)


def _m7l_kind(name):
    e = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    for k, exts in _M7L_KINDS:
        if e in exts:
            return k
    return "file"


def _m7l_snap(d):
    out = {}
    try:
        for n in os.listdir(d):
            try:
                out[n] = os.path.getmtime(os.path.join(d, n))
            except Exception:
                pass
    except Exception:
        pass
    return out


def _m7l_sort(root, before):
    """Download/M7L TERMUX/<video|music|images|apk|file>, like the rest of the app. A folder picked with 📁 is left as is."""
    if os.path.basename(os.path.normpath(root)) != "M7L TERMUX":
        return [root]
    used = []
    now = _m7l_snap(root)
    for n in sorted(k for k, t in now.items() if before.get(k) != t):   # new, or rewritten by this download
        src = os.path.join(root, n)
        if n.startswith(".") or not os.path.isfile(src) or n.endswith((".part", ".ytdl", ".temp", ".tmp")):
            continue
        dd = os.path.join(root, _m7l_kind(n))
        try:
            os.makedirs(dd, exist_ok=True)
            dst = os.path.join(dd, n)        # same name = same video id, so the newer copy replaces it
            if os.path.isfile(dst):
                os.remove(dst)
            shutil.move(src, dst)
            if dd not in used:
                used.append(dd)
        except Exception:
            if root not in used:
                used.append(root)
    return used or [root]


def ytdlp(args):
    if not need("yt-dlp", pip="yt-dlp"):
        return False
    need("ffmpeg")
    site = _m7l_site(args)
    ck = _m7l_cookies(site) if site else None
    root = out_dir()
    before = _m7l_snap(root)
    head = ["--no-mtime", "-P", root, "-o", "%(title).80s [%(id)s].%(ext)s"]
    if ck:
        head += ["--cookies", ck]
        info(_m7l_say("Using your saved " + site + " login", "باستخدام دخولك المحفوظ في " + site))
    old = None
    if site == "instagram" and not ck and not _m7l_instagram_ready():
        old = _m7l_old_ytdlp()          # no curl_cffi on this phone: the older yt-dlp still works without it
    if old:
        env = dict(os.environ, PYTHONPATH=old + os.pathsep + os.environ.get("PYTHONPATH", ""))
        rc, low = _m7l_run([sys.executable, "-m", "yt_dlp"] + head + args, env)
    else:
        rc, low = _m7l_run(["yt-dlp"] + head + args)
        if rc != 0 and site == "instagram" and not ck and _m7l_login_error(low):
            old = _m7l_old_ytdlp()
            if old:
                info(_m7l_say("Trying again with yt-dlp " + _M7L_OLD_YTDLP + " ...", "محاولة ثانية بـ yt-dlp " + _M7L_OLD_YTDLP + " ..."))
                env = dict(os.environ, PYTHONPATH=old + os.pathsep + os.environ.get("PYTHONPATH", ""))
                rc, low = _m7l_run([sys.executable, "-m", "yt_dlp"] + head + args, env)
    where = _m7l_sort(root, before)
    if rc == 0:
        ok(_m7l_say("Saved in ", "انحفظ في ") + "  •  ".join(where))
        return True
    if site and _m7l_login_error(low):
        name = {"x": "X", "tiktok": "TikTok", "youtube": "YouTube"}.get(site, site.capitalize())
        if ck:
            err(_m7l_say(name + " did not accept the saved login (it may have expired).",
                         "ما قبل " + name + " الدخول المحفوظ (ممكن انتهى)."))
        else:
            err(_m7l_say(name + " refused the download right now. Wait a little or switch between Wi-Fi and mobile data, "
                         "then try again. Private posts need a login.",
                         "رفض " + name + " التحميل الحين. انتظر شوي أو بدّل بين الواي فاي وبيانات الجوال وجرب مرة ثانية. "
                         "المنشورات الخاصة تحتاج تسجيل دخول."))
        if globals().get("_UI"):
            _ui("cookies", site=site, have=bool(ck))
    else:
        err(_m7l_say("Download failed – try 'Update downloader' or check the link",
                     "فشل التحميل – جرب 'تحديث المحمّل' أو تأكد من الرابط"))
    return False


def url():
    u = ask("Paste the link (YouTube, TikTok, Instagram, X, Facebook, Snapchat, 1000+ sites)").strip()
    return u or None
'''
media(TD, "DL-BestVideo", "Download video (best quality, MP4)", YT + r'''
def work():
    u = url()
    if u:
        ytdlp(["-f", "bv*[ext=mp4]+ba[ext=m4a]/bv*+ba/b", "--merge-output-format", "mp4", "--embed-metadata", u])
''')
media(TD, "DL-ChooseQuality", "Download video – choose quality", YT + r'''
def work():
    u = url()
    if not u:
        return
    h = choose("Quality", ["2160 (4K)", "1440", "1080 (Full HD)", "720 (HD)", "480", "360", "240 (data saver)"])
    if h:
        h = h.split()[0]
        ytdlp(["-f", f"bv*[height<={h}]+ba/b[height<={h}]", "--merge-output-format", "mp4", u])
''')
media(TD, "DL-MP3", "Download as MP3 (music / audio)", YT + r'''
def work():
    u = url()
    if u:
        q = choose("Quality", ["320 kbps", "192 kbps", "128 kbps"]) or "192 kbps"
        ytdlp(["-x", "--audio-format", "mp3", "--audio-quality", q.split()[0] + "K", "--embed-thumbnail", "--embed-metadata", u])
''')
media(TD, "DL-AudioFormat", "Download audio as M4A / OPUS / WAV / FLAC", YT + r'''
def work():
    u = url()
    f = choose("Format", ["m4a", "opus", "wav", "flac", "ogg", "aac"]) if u else None
    if f:
        ytdlp(["-x", "--audio-format", f, u])
''')
media(TD, "DL-Playlist", "Download a whole playlist / channel", YT + r'''
def work():
    u = url()
    if not u:
        return
    m = choose("As", ["Videos (MP4 720p)", "MP3 audio"])
    lim = askn("Max items (Enter = all)")
    extra = (["-I", f"1:{lim}"] if lim else []) + ["--yes-playlist", "-o", "%(playlist_title).60s/%(playlist_index)03d - %(title).70s.%(ext)s"]
    ytdlp(extra + (["-x", "--audio-format", "mp3"] if m and m.startswith("MP3") else ["-f", "bv*[height<=720]+ba/b[height<=720]", "--merge-output-format", "mp4"]) + [u])
''')
media(TD, "DL-YouTubeSearch", "Search YouTube and download", YT + r'''
def work():
    q = ask("Search words")
    if not q or not need("yt-dlp", pip="yt-dlp"):
        return
    info("Searching ...")
    r = subprocess.run(["yt-dlp", "--flat-playlist", "-J", f"ytsearch15:{q}"], capture_output=True, text=True)
    items = (json.loads(r.stdout or "{}").get("entries") or [])
    for i, e in enumerate(items, 1):
        d = int(e.get("duration") or 0)
        print(f"  {R}{i:>2}{W}) {short(e.get('title'), 60)}  {C}{d // 60}:{d % 60:02d}{W}  {Y}{short(e.get('channel') or e.get('uploader') or '', 20)}{W}")
    c = ask("Number to download")
    if c.isdigit() and 0 < int(c) <= len(items):
        u = "https://www.youtube.com/watch?v=" + items[int(c) - 1]["id"]
        m = choose("As", ["Video MP4", "MP3"])
        ytdlp((["-x", "--audio-format", "mp3"] if m == "MP3" else ["-f", "bv*[height<=1080]+ba/b", "--merge-output-format", "mp4"]) + [u])
''')
media(TD, "DL-Part", "Download only a part of a video (time range)", YT + r'''
def work():
    u = url()
    if u:
        a = askn("From (e.g. 1:20)"); b = askn("To (e.g. 2:05)")
        ytdlp(["--download-sections", f"*{a}-{b}", "--force-keyframes-at-cuts", "-f", "bv*+ba/b", "--merge-output-format", "mp4", u])
''')
media(TD, "DL-Subtitles", "Download subtitles (Arabic / English)", YT + r'''
def work():
    u = url()
    if u:
        langs = ask("Languages [ar,en]") or "ar,en"
        ytdlp(["--write-subs", "--write-auto-subs", "--sub-langs", langs, "--convert-subs", "srt", "--skip-download", u])
''')
media(TD, "DL-Thumbnail", "Download thumbnail / cover picture", YT + r'''
def work():
    u = url()
    if u:
        ytdlp(["--write-thumbnail", "--convert-thumbnails", "jpg", "--skip-download", u])
''')
media(TD, "DL-Info", "Video info (title, views, likes, formats)", YT + r'''
def work():
    u = url()
    if not u or not need("yt-dlp", pip="yt-dlp"):
        return
    r = subprocess.run(["yt-dlp", "-J", "--no-playlist", u], capture_output=True, text=True)
    d = json.loads(r.stdout or "{}")
    if not d:
        err(r.stderr[-300:]); return
    for lab, k in (("Title", "title"), ("Channel", "uploader"), ("Uploaded", "upload_date"), ("Duration (s)", "duration"), ("Views", "view_count"), ("Likes", "like_count"),
                   ("Comments", "comment_count"), ("Site", "extractor_key"), ("Tags", "tags"), ("Description", "description")):
        if d.get(k) not in (None, "", []):
            kv(lab, short(d[k], 90))
    hs = sorted({f.get("height") for f in d.get("formats", []) if f.get("height")})
    kv("Qualities", ", ".join(f"{h}p" for h in hs))
''')
media(TD, "DL-Batch", "Download many links from a text file", YT + r'''
def work():
    p = pick((".txt",), "text file with one link per line")
    if not p:
        return
    m = choose("As", ["Video MP4", "MP3"])
    ytdlp(["-a", os.path.expanduser(p)] + (["-x", "--audio-format", "mp3"] if m == "MP3" else ["-f", "bv*+ba/b", "--merge-output-format", "mp4"]))
''')
media(TD, "DL-Update", "Update downloader (fixes most errors)", YT + r'''
def work():
    subprocess.run([sys.executable, "-m", "pip", "install", "-U", "yt-dlp", "gallery-dl"])
    subprocess.run(["yt-dlp", "--version"])
''')

# ================================================================ IMAGE DOWNLOADERS
media(TD, "IMG-Gallery", "Download pictures from Instagram / Pinterest / X / Reddit / Imgur (gallery-dl)", r'''
def work():
    u = ask("Post / board / profile link")
    if u and need("gallery-dl", pip="gallery-dl"):
        r = subprocess.run(["gallery-dl", "-D", out_dir(), u])
        ok(f"Saved in {out_dir()}") if r.returncode == 0 else err("Failed – private posts need login; try DL-Update")
''')
media(TD, "IMG-FromPage", "Download all pictures from a web page", r'''
def work():
    u = ask("Page URL")
    if not u:
        return
    u = u if u.startswith("http") else "https://" + u
    h = fetch(u)
    srcs = re.findall(r'(?:src|data-src|content)=["\']([^"\']+\.(?:jpe?g|png|webp|gif|bmp|svg)(?:\?[^"\']*)?)["\']', h, re.I)
    srcs += [m.split()[0] for s in re.findall(r'srcset=["\']([^"\']+)', h) for m in s.split(",")]
    srcs = list(dict.fromkeys(urllib.parse.urljoin(u, s.strip()) for s in srcs if s.strip()))
    ok(f"{len(srcs)} pictures found")
    minkb = float(ask("Skip pictures smaller than KB [10]") or 10)
    d = os.path.join(out_dir(), re.sub(r"\W+", "_", urllib.parse.urlsplit(u).netloc))
    os.makedirs(d, exist_ok=True); n = 0
    for s in srcs:
        try:
            b = fetch(s, raw=True, timeout=30)
            if len(b) / 1024 < minkb:
                continue
            name = re.sub(r"[^\w.-]", "_", os.path.basename(urllib.parse.urlsplit(s).path))[-80:] or f"img{n}.jpg"
            open(os.path.join(d, name), "wb").write(b); n += 1
            print(f"  {G}✔{W} {name}  {human(len(b))}")
        except Exception:
            pass
    ok(f"Saved {n} pictures in {d}")
''')
media(TD, "IMG-YouTubeThumb", "YouTube thumbnail in max quality", r'''
def work():
    u = ask("YouTube link or video id")
    m = re.search(r"(?:v=|youtu\.be/|shorts/|embed/)([\w-]{11})", u) or re.match(r"^([\w-]{11})$", u.strip())
    if not m:
        err("No video id found"); return
    vid = m.group(1)
    for q in ("maxresdefault", "sddefault", "hqdefault"):
        try:
            b = fetch(f"https://img.youtube.com/vi/{vid}/{q}.jpg", raw=True)
            if len(b) > 2000:
                p = os.path.join(out_dir(), f"thumb_{vid}_{q}.jpg"); open(p, "wb").write(b); ok(f"Saved {p} ({human(len(b))})"); return
        except Exception:
            pass
    err("Thumbnail not found")
''')
media(TD, "IMG-FreePhotos", "Free photos search & download (Openverse, CC licensed)", r'''
def work():
    q = ask("Search words (English)")
    if not q:
        return
    d = jget("https://api.openverse.org/v1/images/?page_size=20&q=" + urllib.parse.quote(q))
    res = d.get("results", [])
    for i, r in enumerate(res, 1):
        print(f"  {R}{i:>2}{W}) {short(r.get('title'), 50)}  {C}{r.get('width')}x{r.get('height')}{W}  {Y}{r.get('license')}{W}")
    c = ask("Numbers to download (e.g. 1 3 5, 'a' = all)")
    pick_ = range(1, len(res) + 1) if c == "a" else [int(x) for x in c.split() if x.isdigit()]
    for i in pick_:
        r = res[i - 1]
        try:
            b = fetch(r["url"], raw=True, timeout=60)
            p = os.path.join(out_dir(), re.sub(r"\W+", "_", q) + f"_{i}" + (os.path.splitext(urllib.parse.urlsplit(r['url']).path)[1] or ".jpg"))
            open(p, "wb").write(b); ok(f"{p}  by {r.get('creator')} ({r.get('license')})")
        except Exception as e:
            err(str(e))
''')
media(TD, "IMG-Wallpaper", "Random HD wallpaper", r'''
def work():
    w = askn("Width [1080]") or "1080"; h = askn("Height [2400]") or "2400"; n = int(askn("How many [3]") or 3)
    for i in range(n):
        b = fetch(f"https://picsum.photos/{w}/{h}?random={random.randint(1, 10 ** 6)}", raw=True, timeout=60)
        p = os.path.join(out_dir(), f"wallpaper_{time.strftime('%H%M%S')}_{i + 1}.jpg"); open(p, "wb").write(b); ok(p)
''')
media(TD, "IMG-Wikimedia", "Wikimedia Commons pictures (free, high resolution)", r'''
def work():
    q = ask("Search")
    if not q:
        return
    d = jget("https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=20&prop=imageinfo&iiprop=url|size&gsrsearch=" + urllib.parse.quote(q))
    pages = list((d.get("query") or {}).get("pages", {}).values())
    for i, p in enumerate(pages, 1):
        ii = p["imageinfo"][0]; print(f"  {R}{i:>2}{W}) {short(p['title'][5:], 55)}  {C}{ii.get('width')}x{ii.get('height')}{W}")
    c = ask("Numbers to download (e.g. 1 2, 'a' = all)")
    for i in (range(1, len(pages) + 1) if c == "a" else [int(x) for x in c.split() if x.isdigit()]):
        u = pages[i - 1]["imageinfo"][0]["url"]
        b = fetch(u, raw=True, timeout=90); p = os.path.join(out_dir(), urllib.parse.unquote(u.split("/")[-1])[-90:]); open(p, "wb").write(b); ok(f"{p} ({human(len(b))})")
''')
media(TD, "FILE-Download", "Download any file link (with progress)", r'''
def work():
    u = ask("Direct link")
    if not u:
        return
    req = urllib.request.Request(u, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        name = re.findall(r'filename\*?=(?:UTF-8\'\')?"?([^";]+)', r.headers.get("Content-Disposition", "")) or [os.path.basename(urllib.parse.urlsplit(r.geturl()).path) or "download.bin"]
        p = os.path.join(out_dir(), urllib.parse.unquote(name[0])[-120:]); total = int(r.headers.get("Content-Length") or 0); got = 0; t = time.time()
        with open(p, "wb") as f:
            while True:
                b = r.read(256 * 1024)
                if not b:
                    break
                f.write(b); got += len(b)
                sp = got / max(0.1, time.time() - t)
                print(f"\r  {G}{human(got)}{W}" + (f" / {human(total)} {got * 100 // total}%" if total else "") + f"  {C}{human(sp)}/s{W}   ", end="", flush=True)
    print(); ok(f"Saved {p}")
''')
