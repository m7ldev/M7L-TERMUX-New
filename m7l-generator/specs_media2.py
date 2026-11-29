# MEDIA part 2: aspect ratio (Reels <-> YouTube), remove voice keep music, background
# removal, social sizes, codecs, filters, audio tools and every common format.

IFMT[:] = [".jpg", ".png", ".webp", ".bmp", ".tiff", ".gif", ".ico", ".tga", ".ppm", ".pgm", ".pcx", ".jp2", ".avif", ".heic", ".jxl", ".psd", ".pdf", ".svg (trace)"]

# shared helpers for this part (prepended to each tool below)
M2 = r'''
RATIOS = [("16:9   YouTube / TV (landscape)", 16, 9), ("9:16   Reels / TikTok / Shorts / Story", 9, 16), ("1:1    Instagram square", 1, 1),
          ("4:5    Instagram portrait post", 4, 5), ("4:3    Old TV / iPad", 4, 3), ("3:4    Portrait photo", 3, 4), ("21:9   Cinema ultra-wide", 21, 9),
          ("2.39:1 Movie (cinemascope)", 239, 100), ("1.91:1 Facebook / X / LinkedIn post", 191, 100), ("3:2    Camera photo", 3, 2),
          ("2:3    Pinterest", 2, 3), ("5:4    Monitor", 5, 4), ("2:1    Wide", 2, 1), ("Custom W:H", 0, 0)]
FITS = ["Blurred background (pro look, nothing cut)", "Black bars (fit the whole picture)", "White bars", "Color bars (choose a color)",
        "Crop to fill – center", "Crop to fill – keep left / top", "Crop to fill – keep right / bottom", "Stretch (distorts)"]
COLORS = {"black": "000000", "white": "FFFFFF", "red": "FF0000", "green": "00B140", "blue": "0050FF", "yellow": "FFD400", "gray": "808080", "pink": "FF4FA3", "purple": "8B5CF6"}


def even(x):
    x = int(round(x))
    return x - x % 2


def pick_ratio():
    r = choose("New aspect ratio", [x[0] for x in RATIOS])
    if not r:
        return None
    _, a, b = [x for x in RATIOS if x[0] == r][0]
    if not a:
        s = askn("Ratio like 16:9 or size like 1920:1080")
        m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*[:x*/]\s*(\d+(?:\.\d+)?)\s*$", s or "")
        if not m:
            err("Use the form 16:9"); return None
        a, b = float(m.group(1)), float(m.group(2))
    return a, b


def size_for(a, b, short):
    return (even(short * a / b), even(short)) if a >= b else (even(short), even(short * b / a))


def ask_color(default="black"):
    print(f"  {C}" + ", ".join(COLORS) + f"  {_t('or a hex code like #12AB34')}{W}")
    c = ask("Color") .strip().lstrip("#").lower() or default
    return COLORS.get(c, c if re.fullmatch(r"[0-9a-f]{6}", c) else COLORS[default])


def fit_filter(W, H, fit, color="000000"):
    """filter_complex that turns [0:v] into a WxH picture -> [v]"""
    if fit.startswith("Blurred"):
        return (f"[0:v]split=2[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=24:6,eq=brightness=-0.05[bg];"
                f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1,format=yuv420p[v]")
    if fit.startswith(("Black", "White", "Color")):
        return f"[0:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x{color},setsar=1,format=yuv420p[v]"
    if fit.startswith("Crop"):
        x, y = ("(iw-ow)/2", "(ih-oh)/2") if "center" in fit else ("0", "0") if "left" in fit else ("iw-ow", "ih-oh")
        return f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:{x}:{y},setsar=1,format=yuv420p[v]"
    return f"[0:v]scale={W}:{H},setsar=1,format=yuv420p[v]"


def pick_fit():
    fit = choose("How to fill the new shape", FITS)
    if not fit:
        return None, None
    color = "FFFFFF" if fit.startswith("White") else ask_color() if fit.startswith("Color") else "000000"
    return fit, color


VOCAL = {"Remove vocals, keep music (karaoke, keeps the bass)":
         "[0:a]aformat=channel_layouts=stereo,asplit=2[x][y];[x]pan=stereo|c0=c0-c1|c1=c1-c0[k];[y]lowpass=f=160,pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0+0.5*c1[bass];[k][bass]amix=inputs=2:normalize=0,volume=1.4[aout]",
         "Remove vocals – stronger (removes more voice)":
         "[0:a]aformat=channel_layouts=stereo,pan=stereo|c0=c0-c1|c1=c1-c0,highpass=f=90,volume=1.5[aout]",
         "Keep the voice, lower the music (approx.)":
         "[0:a]aformat=channel_layouts=stereo,pan=mono|c0=0.5*c0+0.5*c1,highpass=f=140,lowpass=f=7000,afftdn=nf=-25,acompressor,volume=1.3[aout]",
         "Clean voice: remove noise / hum / wind":
         "[0:a]highpass=f=80,lowpass=f=12000,afftdn=nf=-28,anlmdn=s=4,loudnorm[aout]"}


def stereo_ok(src):
    st = [s for s in probe(src).get("streams", []) if s.get("codec_type") == "audio"]
    if not st:
        err("This file has no sound"); return False
    if int(st[0].get("channels", 2)) < 2:
        err("The sound is mono – vocal removal needs stereo music (most songs and clips are stereo)"); return False
    return True


def demucs_split(src, keep_video=None):
    """AI separation (best quality) – needs the demucs package (big download)."""
    if not shutil.which("demucs"):
        info("AI mode needs: pkg install python-torch  then  pip install demucs  (≈1 GB, slow on phones)")
        if ask("Try to install it now? (y/N)").lower() != "y":
            return
        subprocess.run(["pkg", "install", "-y", "python-torch", "python-torchaudio"])
        subprocess.run([sys.executable, "-m", "pip", "install", "demucs"])
        if not shutil.which("demucs"):
            err("Could not install demucs on this phone – use the karaoke modes"); return
    wav = os.path.join(out_dir(), "_m7l_ai_in.wav")
    if not ff(["-i", src, "-vn", "-ac", "2", "-ar", "44100"], wav, quiet=True):
        return
    od = os.path.join(out_dir(), "M7L-AI-separated")
    subprocess.run(["demucs", "--two-stems", "vocals", "-o", od, wav])
    music = glob.glob(os.path.join(od, "*", "_m7l_ai_in", "no_vocals.wav"))
    try:
        os.remove(wav)
    except Exception:
        pass
    if not music:
        err("AI separation failed"); return
    if keep_video:
        ff(["-i", keep_video, "-i", music[0], "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest"], outp(keep_video, ".mp4", "_music_only"))
    else:
        ff(["-i", music[0], "-b:a", "256k"], outp(src, ".mp3", "_music_only"))
        ok("Voice track: " + music[0].replace("no_vocals", "vocals"))


def pil():
    try:
        import PIL.Image
        return True
    except Exception:
        info("Installing Pillow (one time) ...")
        subprocess.run(["pkg", "install", "-y", "python-pillow"])
        try:
            import PIL.Image
            return True
        except Exception:
            err("Pillow is not available – open Settings → Download basic tools"); return False


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def font():
    for f in ("/system/fonts/Roboto-Bold.ttf", "/system/fonts/Roboto-Regular.ttf", "/system/fonts/DroidSans-Bold.ttf", "/system/fonts/DroidSans.ttf",
              "/system/fonts/NotoSansArabic-Bold.ttf", "/system/fonts/NotoNaskhArabic-Regular.ttf"):
        if os.path.exists(f):
            return f
    return ""


def esc(t):
    return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")


def venc():
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
'''


def m2(cat, name, title, body, sub=""):
    media(cat, name, title, M2 + "\n" + textwrap.dedent(body).strip(), sub)


# ============================================================ VIDEO: shape & size
m2(MD, "V-AspectRatio", "Change video shape: Reels 9:16 ⇄ YouTube 16:9, 1:1, 4:5 ...", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    st = [s for s in probe(src).get("streams", []) if s.get("codec_type") == "video"]
    if st:
        kv("Now", f"{st[0].get('width')}x{st[0].get('height')}")
    r = pick_ratio()
    if not r:
        return
    q = choose("Quality", ["1080p (Full HD)", "720p (HD, smaller)", "1440p (2K)", "2160p (4K)", "480p (small)"])
    if not q:
        return
    W, H = size_for(r[0], r[1], int(q[:q.index("p")]))
    fit, color = pick_fit()
    if not fit:
        return
    kv("New size", f"{W}x{H}")
    ff(["-i", src, "-filter_complex", fit_filter(W, H, fit, color), "-map", "[v]", "-map", "0:a?"] + venc(), outp(src, ".mp4", f"_{W}x{H}"))
''')
m2(MD, "V-ReelsYouTube", "One tap: Reels/TikTok → YouTube 16:9, or YouTube → Reels 9:16", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    way = choose("Make it", ["YouTube 16:9 (1920x1080)", "Reels / TikTok / Shorts 9:16 (1080x1920)", "Instagram square 1:1 (1080x1080)", "Instagram portrait 4:5 (1080x1350)"])
    if not way:
        return
    W, H = {"Y": (1920, 1080), "R": (1080, 1920), "I": (1080, 1080) if "square" in way else (1080, 1350)}[way[0]]
    fit, color = pick_fit()
    if fit:
        ff(["-i", src, "-filter_complex", fit_filter(W, H, fit, color), "-map", "[v]", "-map", "0:a?"] + venc(), outp(src, ".mp4", "_youtube" if W > H else "_reels" if H > W * 1.5 else "_insta"))
''')
m2(MD, "V-Crop", "Crop video (auto remove black bars, square, custom)", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    k = choose("Crop", ["Auto: remove black bars", "Center square 1:1", "Custom W:H:X:Y"])
    if not k:
        return
    if k.startswith("Auto"):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-ss", "2", "-i", src, "-t", "8", "-vf", "cropdetect=24:2:0", "-f", "null", "-"], capture_output=True, text=True)
        found = re.findall(r"crop=(\d+:\d+:\d+:\d+)", r.stderr)
        if not found:
            err("No black bars found"); return
        f = "crop=" + max(set(found), key=found.count)
        kv("Detected", f)
    elif k.startswith("Center"):
        f = "crop='min(iw,ih)':'min(iw,ih)'"
    else:
        f = "crop=" + askn("W:H:X:Y (e.g. 1080:1080:420:0)")
    ff(["-i", src, "-vf", f + ",setsar=1"] + venc(), outp(src, ".mp4", "_crop"))
''')
m2(MD, "V-CompressToSize", "Compress to an exact size (WhatsApp 16 MB, Discord 25 MB, email ...)", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    d = duration(src)
    if not d:
        err("Could not read the video length"); return
    kv("Now", human(os.path.getsize(src)) + f"  •  {d:.0f}s")
    t = choose("Target size", ["16 MB (WhatsApp)", "25 MB (Discord / email)", "50 MB", "100 MB (WhatsApp document / Telegram)", "10 MB", "8 MB", "Custom MB"])
    if not t:
        return
    mb = float(askn("Size in MB") or 20) if t.startswith("Custom") else float(t.split()[0])
    total = mb * 8192 * 0.96 / d
    ab = 128 if total > 700 else 64 if total > 250 else 32
    vb = int(total - ab)
    if vb < 60:
        err("Too small for this length – cut the video first, or choose a bigger size"); return
    hh = 1080 if vb > 3500 else 720 if vb > 1200 else 480 if vb > 450 else 360
    kv("Video bitrate", f"{vb} kb/s, max {hh}p")
    ff(["-i", src, "-vf", f"scale=-2:'min({hh},ih)'", "-c:v", "libx264", "-preset", "veryfast", "-b:v", f"{vb}k", "-maxrate", f"{int(vb * 1.2)}k",
        "-bufsize", f"{vb * 2}k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", f"{ab}k", "-movflags", "+faststart"], outp(src, ".mp4", f"_{int(mb)}MB"))
''')
m2(MD, "V-Codec", "Change video codec (H.264, H.265/HEVC, VP9, AV1, MPEG-4, ProRes)", r'''
CODECS = {"H.264 (plays everywhere)": (".mp4", ["-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac"]),
          "H.265 / HEVC (half the size)": (".mp4", ["-c:v", "libx265", "-preset", "fast", "-crf", "26", "-tag:v", "hvc1", "-c:a", "aac"]),
          "VP9 (WebM, web)": (".webm", ["-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "33", "-row-mt", "1", "-c:a", "libopus"]),
          "AV1 (smallest, very slow)": (".mkv", ["-c:v", "libaom-av1", "-crf", "34", "-b:v", "0", "-cpu-used", "8", "-c:a", "libopus"]),
          "MPEG-4 Part 2 (old players)": (".avi", ["-c:v", "mpeg4", "-q:v", "4", "-c:a", "libmp3lame"]),
          "ProRes (editing)": (".mov", ["-c:v", "prores_ks", "-profile:v", "2", "-c:a", "pcm_s16le"]),
          "MJPEG (frame by frame)": (".avi", ["-c:v", "mjpeg", "-q:v", "3", "-c:a", "pcm_s16le"])}


def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    k = choose("Codec", list(CODECS))
    if k:
        ext, a = CODECS[k]
        ff(["-i", src] + a, outp(src, ext, "_" + re.sub(r"\W+", "", k.split()[0]).lower()))
''')
m2(MD, "V-Upscale", "Upscale video ×2 (sharper, bigger)", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if src:
        ff(["-i", src, "-vf", "scale=iw*2:ih*2:flags=lanczos,unsharp=5:5:0.8"] + venc(), outp(src, ".mp4", "_x2"))
''')

# ============================================================ VIDEO: sound
m2(MD, "V-RemoveVoice", "Remove voice from a video, keep the music", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    k = choose("Mode", list(VOCAL) + ["AI separation (best quality, big download)"])
    if not k:
        return
    if k.startswith("AI"):
        demucs_split(src, keep_video=src); return
    if not k.startswith("Clean") and not stereo_ok(src):
        return
    ff(["-i", src, "-filter_complex", VOCAL[k], "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k"], outp(src, ".mp4", "_novoice" if "Remove" in k else "_voice"))
''', "Works best on songs and music clips (studio stereo). AI mode = best result.")
m2(MD, "V-CleanAudio", "Clean the sound of a video (noise, hum, wind)", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if src:
        lvl = choose("Strength", ["Light", "Medium", "Strong"])
        nf = {"Light": "-20", "Medium": "-28", "Strong": "-38"}.get(lvl)
        if nf:
            ff(["-i", src, "-af", f"highpass=f=80,afftdn=nf={nf},loudnorm", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k"], outp(src, ".mp4", "_clean"))
''')
m2(MD, "V-Volume", "Video sound louder / quieter", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if src:
        v = choose("Volume", ["×2 louder", "×3 louder", "×1.5", "×0.5 quieter", "×0.25", "Auto level (loudnorm)"])
        if v:
            af = "loudnorm" if v.startswith("Auto") else "volume=" + v.split()[0].strip("×")
            ff(["-i", src, "-af", af, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k"], outp(src, ".mp4", "_vol"))
''')
m2(MD, "V-ExtractAudio", "Extract the original sound (no quality loss)", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    st = [s for s in probe(src).get("streams", []) if s.get("codec_type") == "audio"]
    if not st:
        err("This video has no sound"); return
    c = st[0].get("codec_name", "")
    ext = {"aac": ".m4a", "mp3": ".mp3", "opus": ".opus", "vorbis": ".ogg", "flac": ".flac", "ac3": ".ac3", "eac3": ".eac3"}.get(c, ".mka")
    kv("Audio codec", c)
    ff(["-i", src, "-vn", "-map", "0:a:0", "-c:a", "copy"], outp(src, ext))
''')

# ============================================================ VIDEO: edit & effects
m2(MD, "V-Filters", "Video filters: cinematic, vintage, B&W, vivid, stabilize ...", r'''
FX = {"Cinematic (contrast + teal/orange)": "eq=contrast=1.15:saturation=1.15,colorbalance=rs=.06:bs=-.06:rh=-.04:bh=.06",
      "Vintage": "curves=preset=vintage", "Black & white": "hue=s=0", "Sepia": "colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131",
      "Vivid colors": "eq=saturation=1.6:contrast=1.08", "Brighter": "eq=brightness=0.07:gamma=1.1", "Darker": "eq=brightness=-0.07",
      "Warm": "colorbalance=rs=.1:gs=.03:bs=-.1", "Cool": "colorbalance=rs=-.08:bs=.12", "Sharpen": "unsharp=5:5:1.0",
      "Denoise (clean grainy video)": "hqdn3d=4:3:6:4", "Stabilize (remove shake)": "deshake", "Vignette": "vignette=PI/4", "Negative": "negate",
      "Mirror": "hflip", "Blur": "boxblur=8:2", "Pixelate": "scale=iw/20:-2,scale=iw*20:-2:flags=neighbor", "Old film": "curves=preset=vintage,noise=alls=18:allf=t,vignette"}


def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    k = choose("Filter", list(FX))
    if k:
        ff(["-i", src, "-vf", FX[k] + ",format=yuv420p"] + venc(), outp(src, ".mp4", "_" + re.sub(r"\W+", "", k.split()[0]).lower()))
''')
m2(MD, "V-Text", "Write text on a video (title, name, watermark)", r'''
POS = {"Bottom center": "x=(w-text_w)/2:y=h-text_h-40", "Top center": "x=(w-text_w)/2:y=40", "Center": "x=(w-text_w)/2:y=(h-text_h)/2",
       "Bottom right": "x=w-text_w-30:y=h-text_h-30", "Top left": "x=30:y=30"}


def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    t = ask("Text")
    if not t:
        return
    p = choose("Position", list(POS))
    if not p:
        return
    size = askn("Font size [48]") or "48"
    col = ask_color("white")
    f = font()
    dt = f"drawtext={'fontfile=' + f + ':' if f else ''}text='{esc(t)}':fontsize={size}:fontcolor=0x{col}:box=1:boxcolor=black@0.45:boxborderw=12:{POS[p]}"
    ff(["-i", src, "-vf", dt] + venc(), outp(src, ".mp4", "_text"))
''')
m2(MD, "V-Fade", "Fade in / fade out (picture and sound)", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    d = duration(src)
    s = float(askn("Fade length in seconds [1.5]") or 1.5)
    st = max(0.0, d - s)
    ff(["-i", src, "-vf", f"fade=t=in:st=0:d={s},fade=t=out:st={st:.2f}:d={s}", "-af", f"afade=t=in:st=0:d={s},afade=t=out:st={st:.2f}:d={s}"] + venc(), outp(src, ".mp4", "_fade"))
''')
m2(MD, "V-Loop", "Loop / repeat a video, or make a boomerang", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    k = choose("Choose", ["Repeat N times", "Boomerang (forward + backward)"])
    if not k:
        return
    if k.startswith("Repeat"):
        n = int(askn("How many times [3]") or 3)
        ff(["-stream_loop", str(max(0, n - 1)), "-i", src, "-c", "copy"], outp(src, os.path.splitext(src)[1], f"_x{n}"))
    else:
        ff(["-i", src, "-filter_complex", "[0:v]split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1:a=0,format=yuv420p[v]", "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21"], outp(src, ".mp4", "_boomerang"))
''', "Boomerang works best on short clips (under 15 s)")
m2(MD, "V-Stack", "Two videos side by side / top and bottom", r'''
def work():
    a = pick(VIDEO_EXT, "video")
    b = pick(VIDEO_EXT, "video") if a else None
    if not b:
        return
    k = choose("Layout", ["Side by side", "Top and bottom"])
    if not k:
        return
    f = ("[0:v]scale=-2:720,setsar=1[a];[1:v]scale=-2:720,setsar=1[b];[a][b]hstack=inputs=2,format=yuv420p[v]" if k.startswith("Side") else
         "[0:v]scale=720:-2,setsar=1[a];[1:v]scale=720:-2,setsar=1[b];[a][b]vstack=inputs=2,format=yuv420p[v]")
    ff(["-i", a, "-i", b, "-filter_complex", f, "-map", "[v]", "-map", "0:a?", "-shortest"] + venc(), outp(a, ".mp4", "_stack"))
''')
m2(MD, "V-PiP", "Picture-in-picture (small video in a corner)", r'''
def work():
    a = pick(VIDEO_EXT, "video")
    b = pick(VIDEO_EXT, "video") if a else None
    if not b:
        return
    c = choose("Corner", ["Bottom right", "Bottom left", "Top right", "Top left"])
    if not c:
        return
    xy = {"Bottom right": "W-w-30:H-h-30", "Bottom left": "30:H-h-30", "Top right": "W-w-30:30", "Top left": "30:30"}[c]
    ff(["-i", a, "-i", b, "-filter_complex", f"[1:v]scale=iw*0.3:-2[p];[0:v][p]overlay={xy}:shortest=1,format=yuv420p[v]", "-map", "[v]", "-map", "0:a?"] + venc(), outp(a, ".mp4", "_pip"))
''')
m2(MD, "V-GreenScreen", "Green screen: replace the background (color or picture)", r'''
def work():
    src = pick(VIDEO_EXT, "video")
    if not src:
        return
    key = choose("Screen color", ["Green", "Blue"])
    if not key:
        return
    k = "0x00FF00" if key == "Green" else "0x0000FF"
    bg = choose("New background", ["Picture", "Color"])
    if bg == "Picture":
        img = pick(IMAGE_EXT, "picture")
        if not img:
            return
        ff(["-i", src, "-loop", "1", "-i", img, "-filter_complex", f"[1:v][0:v]scale2ref[b][f];[f]chromakey={k}:0.16:0.08[k];[b][k]overlay=shortest=1,format=yuv420p[v]", "-map", "[v]", "-map", "0:a?"] + venc(), outp(src, ".mp4", "_newbg"))
    elif bg == "Color":
        c = ask_color("white")
        ff(["-i", src, "-f", "lavfi", "-i", f"color=0x{c}:s=16x16", "-filter_complex", f"[1:v][0:v]scale2ref[b][f];[f]chromakey={k}:0.16:0.08[k];[b][k]overlay=shortest=1,format=yuv420p[v]", "-map", "[v]", "-map", "0:a?"] + venc(), outp(src, ".mp4", "_newbg"))
''')
m2(MD, "V-Cover", "Set the cover picture (thumbnail) of an MP4", r'''
def work():
    v = pick((".mp4", ".m4v", ".mov"), "video")
    img = pick(IMAGE_EXT, "picture") if v else None
    if img:
        ff(["-i", v, "-i", img, "-map", "0", "-map", "1", "-c", "copy", "-c:v:1", "mjpeg", "-disposition:v:1", "attached_pic"], outp(v, ".mp4", "_cover"))
''')

# ============================================================ AUDIO
m2(MD, "A-VocalRemover", "Remove vocals from a song, keep the music (karaoke)", r'''
def work():
    src = pick(AUDIO_EXT + VIDEO_EXT, "audio")
    if not src:
        return
    k = choose("Mode", list(VOCAL) + ["AI separation (best quality, big download)"])
    if not k:
        return
    if k.startswith("AI"):
        demucs_split(src); return
    if not k.startswith("Clean") and not stereo_ok(src):
        return
    ff(["-i", src, "-filter_complex", VOCAL[k], "-map", "[aout]", "-b:a", "256k"], outp(src, ".mp3", "_karaoke" if "Remove" in k else "_voice"))
''')
m2(MD, "A-Trim", "Cut a part of an audio file", r'''
def work():
    src = pick(AUDIO_EXT, "audio")
    if not src:
        return
    kv("Length", f"{duration(src):.0f}s")
    a = askn("Start (e.g. 0:45) [0]") or "0"
    b = askn("To (e.g. 2:05)")
    ext = os.path.splitext(src)[1]
    ff(["-i", src, "-ss", a] + (["-to", b] if b else []) + ["-c", "copy"], outp(src, ext, "_cut"))
''')
m2(MD, "A-Fade", "Fade in / fade out a song", r'''
def work():
    src = pick(AUDIO_EXT, "audio")
    if not src:
        return
    d = duration(src)
    s = float(askn("Fade length in seconds [3]") or 3)
    ff(["-i", src, "-af", f"afade=t=in:st=0:d={s},afade=t=out:st={max(0, d - s):.2f}:d={s}", "-b:a", "256k"], outp(src, ".mp3", "_fade"))
''')
m2(MD, "A-Equalizer", "Equalizer presets (bass, vocal, loud, podcast ...)", r'''
EQ = {"Bass boost": "bass=g=8:f=90", "Super bass": "bass=g=14:f=70,volume=-3dB", "Treble / clear": "treble=g=6", "Vocal boost": "equalizer=f=2500:t=q:w=1.5:g=6",
      "Podcast / voice": "highpass=f=90,equalizer=f=3000:t=q:w=1:g=4,acompressor,loudnorm", "Loudness (louder, no distortion)": "loudnorm=I=-12:TP=-1",
      "Car speakers": "bass=g=6,treble=g=4", "Headphones (crossfeed)": "crossfeed", "Wide stereo": "extrastereo=m=2", "Lo-fi": "lowpass=f=3500,aecho=0.6:0.5:40:0.2"}


def work():
    src = pick(AUDIO_EXT + VIDEO_EXT, "audio")
    if not src:
        return
    k = choose("Preset", list(EQ))
    if k:
        ff(["-i", src, "-vn", "-af", EQ[k], "-b:a", "256k"], outp(src, ".mp3", "_" + re.sub(r"\W+", "", k.split()[0]).lower()))
''')
m2(MD, "A-Quality", "Change bitrate, sample rate, channels (stereo / mono)", r'''
def work():
    src = pick(AUDIO_EXT, "audio")
    if not src:
        return
    br = choose("Bitrate", ["320 kbps (best)", "256 kbps", "192 kbps", "128 kbps", "96 kbps", "64 kbps (voice)", "32 kbps (smallest)"])
    if not br:
        return
    sr = choose("Sample rate", ["Keep", "48000 Hz", "44100 Hz", "32000 Hz", "22050 Hz", "16000 Hz"])
    ch = choose("Channels", ["Keep", "Stereo", "Mono"])
    a = ["-b:a", br.split()[0] + "k"] + (["-ar", sr.split()[0]] if sr and sr != "Keep" else []) + (["-ac", "2" if ch == "Stereo" else "1"] if ch and ch != "Keep" else [])
    ff(["-i", src, "-vn"] + a, outp(src, ".mp3", "_" + br.split()[0] + "k"))
''')
m2(MD, "A-SplitParts", "Split audio into equal parts", r'''
def work():
    src = pick(AUDIO_EXT, "audio")
    if not src:
        return
    s = askn("Part length in seconds [60]") or "60"
    ext = os.path.splitext(src)[1]
    base = os.path.splitext(os.path.basename(src))[0]
    out = os.path.join(out_dir(), base + "_part%03d" + ext)
    if ff(["-i", src, "-f", "segment", "-segment_time", s, "-c", "copy", out], quiet=True):
        ok(f"Saved parts: {len(glob.glob(os.path.join(out_dir(), glob.escape(base) + '_part*' + ext)))} → {out_dir()}")
''')
m2(MD, "A-Tags", "Edit song info (title, artist, album) + cover picture", r'''
def work():
    src = pick(AUDIO_EXT, "audio")
    if not src:
        return
    t = ask("Title (Enter = skip)")
    ar = ask("Artist (Enter = skip)")
    al = ask("Album (Enter = skip)")
    meta = sum([["-metadata", f"{k}={v}"] for k, v in (("title", t), ("artist", ar), ("album", al)) if v], [])
    cov = pick(IMAGE_EXT, "picture") if ask("Add a cover picture? (y/N)").lower() == "y" else None
    ext = os.path.splitext(src)[1]
    if cov and ext.lower() in (".mp3", ".m4a", ".flac"):
        ff(["-i", src, "-i", cov, "-map", "0:a", "-map", "1", "-c", "copy", "-c:v", "mjpeg", "-disposition:v", "attached_pic", "-id3v2_version", "3"] + meta, outp(src, ext, "_tagged"))
    else:
        ff(["-i", src, "-map", "0", "-c", "copy", "-id3v2_version", "3"] + meta, outp(src, ext, "_tagged"))
''')
m2(MD, "A-Waveform", "Sound wave picture / visualizer video (for status)", r'''
def work():
    src = pick(AUDIO_EXT, "audio")
    if not src:
        return
    k = choose("Choose", ["Wave picture (PNG)", "Wave video 1080x1920 (status / reels)", "Spectrum video 1920x1080"])
    if not k:
        return
    c = ask_color("purple")
    if k.startswith("Wave picture"):
        ff(["-i", src, "-filter_complex", f"showwavespic=s=1920x480:colors=0x{c}", "-frames:v", "1"], outp(src, ".png", "_wave"))
    elif k.startswith("Wave video"):
        ff(["-i", src, "-filter_complex", f"[0:a]showwaves=s=1080x600:mode=cline:colors=0x{c},pad=1080:1920:0:660:black,format=yuv420p[v]", "-map", "[v]", "-map", "0:a"] + venc(), outp(src, ".mp4", "_wave"))
    else:
        ff(["-i", src, "-filter_complex", "[0:a]showspectrum=s=1920x1080:mode=combined:color=rainbow:slide=scroll,format=yuv420p[v]", "-map", "[v]", "-map", "0:a"] + venc(), outp(src, ".mp4", "_spectrum"))
''')

# ============================================================ IMAGES: size & shape
SIZES = r'''
SIZES = [("Instagram post 1080x1080", 1080, 1080), ("Instagram portrait 1080x1350", 1080, 1350), ("Story / Reels / TikTok 1080x1920", 1080, 1920),
         ("YouTube thumbnail 1280x720", 1280, 720), ("YouTube channel banner 2560x1440", 2560, 1440), ("Facebook cover 820x312", 820, 312),
         ("Facebook post 1200x630", 1200, 630), ("X (Twitter) post 1600x900", 1600, 900), ("X header 1500x500", 1500, 500),
         ("LinkedIn banner 1584x396", 1584, 396), ("WhatsApp / profile picture 640x640", 640, 640), ("Passport photo 35x45 mm (413x531)", 413, 531),
         ("Wallpaper phone 1080x2400", 1080, 2400), ("Wallpaper PC 1920x1080 (Full HD)", 1920, 1080), ("4K 3840x2160", 3840, 2160),
         ("HD 1280x720", 1280, 720), ("A4 print 300dpi (2480x3508)", 2480, 3508), ("Custom width x height", 0, 0)]
'''
m2(MD, "I-SocialSizes", "Resize a picture for Instagram, YouTube, Story, passport ...", SIZES + r'''
def work():
    src = pick(IMAGE_EXT, "picture")
    if not src:
        return
    s = choose("Size", [x[0] for x in SIZES])
    if not s:
        return
    _, W, H = [x for x in SIZES if x[0] == s][0]
    if not W:
        m = re.match(r"^\s*(\d+)\s*[x:*]\s*(\d+)\s*$", askn("Width x height (e.g. 1200x800)") or "")
        if not m:
            err("Use the form 1200x800"); return
        W, H = even(int(m.group(1))), even(int(m.group(2)))
    fit, color = pick_fit()
    if fit:
        ext = ".png" if src.lower().endswith(".png") else ".jpg"
        ff(["-i", src, "-filter_complex", fit_filter(W, H, fit, color).replace(",format=yuv420p", ""), "-map", "[v]", "-frames:v", "1", "-q:v", "2"], outp(src, ext, f"_{W}x{H}"))
''')
m2(MD, "I-AspectRatio", "Change picture shape (16:9, 9:16, 1:1, 4:5, 21:9 ...)", r'''
def work():
    src = pick(IMAGE_EXT, "picture")
    if not src:
        return
    st = [s for s in probe(src).get("streams", []) if s.get("codec_type") == "video"]
    w0, h0 = (int(st[0]["width"]), int(st[0]["height"])) if st else (1080, 1080)
    kv("Now", f"{w0}x{h0}")
    r = pick_ratio()
    if not r:
        return
    W, H = size_for(r[0], r[1], min(w0, h0) if (r[0] >= r[1]) == (w0 >= h0) else max(w0, h0) * min(r) / max(r))
    fit, color = pick_fit()
    if fit:
        kv("New size", f"{W}x{H}")
        ext = ".png" if src.lower().endswith(".png") else ".jpg"
        ff(["-i", src, "-filter_complex", fit_filter(W, H, fit, color).replace(",format=yuv420p", ""), "-map", "[v]", "-frames:v", "1", "-q:v", "2"], outp(src, ext, f"_{W}x{H}"))
''')
m2(MD, "I-ExactSize", "Set exact width / height (keep ratio or not)", r'''
def work():
    src = pick(IMAGE_EXT, "picture")
    if not src:
        return
    k = choose("Mode", ["Width only (height follows)", "Height only (width follows)", "Exact W x H (stretch)", "Scale by percent"])
    if not k:
        return
    if k.startswith("Width"):
        f = f"scale={askn('Width px') or 1080}:-2"
    elif k.startswith("Height"):
        f = f"scale=-2:{askn('Height px') or 1080}"
    elif k.startswith("Exact"):
        f = f"scale={askn('Width px') or 1080}:{askn('Height px') or 1080}"
    else:
        p = float(askn("Percent (e.g. 50 or 200)") or 50) / 100
        f = f"scale=iw*{p}:ih*{p}"
    ff(["-i", src, "-vf", f + ":flags=lanczos", "-q:v", "2"], outp(src, os.path.splitext(src)[1] if src.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".bmp")) else ".png", "_size"))
''')
m2(MD, "I-CompressKB", "Compress a picture to a target size (e.g. under 200 KB)", r'''
def work():
    src = pick(IMAGE_EXT, "picture")
    if not src:
        return
    kv("Now", human(os.path.getsize(src)))
    kb = float(askn("Target size in KB [200]") or 200)
    out = outp(src, ".jpg", f"_{int(kb)}KB")
    scale = 1.0
    for step in range(12):
        for q in (2, 4, 6, 9, 13, 18, 24, 31):
            ff(["-i", src, "-vf", f"scale=iw*{scale:.3f}:-2", "-q:v", str(q)], out, quiet=True)
            if os.path.exists(out) and os.path.getsize(out) <= kb * 1024:
                ok(f"Done → {out}  ({human(os.path.getsize(out))})"); return
        scale *= 0.8
    err("Could not reach that size – try a bigger target")
''')
m2(MD, "I-Upscale", "Upscale a picture ×2 / ×4 (sharper)", r'''
def work():
    src = pick(IMAGE_EXT, "picture")
    if src:
        x = choose("Scale", ["×2", "×4"])
        if x:
            n = x.strip("×")
            ff(["-i", src, "-vf", f"scale=iw*{n}:ih*{n}:flags=lanczos,unsharp=5:5:0.9"], outp(src, ".png", f"_x{n}"))
''')
m2(MD, "I-ConvertAll", "Convert pictures to ANY format (HEIC, AVIF, ICO, PDF, PSD, JXL ...)", r'''
FFOK = (".jpg", ".png", ".webp", ".bmp", ".tiff", ".gif", ".tga", ".ppm", ".pgm", ".pcx")


def work():
    src = pick(IMAGE_EXT, "picture")
    if not src:
        return
    ext = choose("Convert to", FORMATS)
    if not ext:
        return
    ext = ext.split()[0]
    out = outp(src, ext)
    if ext == ".svg":
        if need("potrace") and need("magick", "imagemagick"):
            pbm = out[:-4] + ".pbm"
            subprocess.run(["magick", src, "-colorspace", "gray", "-threshold", "50%", pbm])
            subprocess.run(["potrace", "-s", pbm, "-o", out])
            os.path.exists(pbm) and os.remove(pbm)
            (ok if os.path.exists(out) else err)(f"→ {out}")
        return
    if ext in FFOK and not src.lower().endswith((".heic", ".heif", ".psd", ".svg", ".jxl", ".dng", ".cr2", ".nef", ".arw")):
        if ff(["-i", src] + (["-q:v", "2"] if ext == ".jpg" else []), out, quiet=True):
            ok(f"Done → {out}  ({human(os.path.getsize(out))})"); return
    if ext == ".ico":
        if pil():
            from PIL import Image
            Image.open(src).convert("RGBA").save(out, sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
            ok(f"Done → {out}"); return
    im = shutil.which("magick") or shutil.which("convert") or (need("magick", "imagemagick") and "magick")
    if not im:
        return
    r = subprocess.run([im, src + ("[0]" if src.lower().endswith((".psd", ".gif", ".pdf")) else ""), out], capture_output=True, text=True)
    if r.returncode == 0 and os.path.exists(out):
        ok(f"Done → {out}  ({human(os.path.getsize(out))})")
    else:
        err("Could not convert: " + (r.stderr.strip()[:200] or "format not supported on this phone"))
''')
TOOLS[(MD, "I-ConvertAll")] = TOOLS[(MD, "I-ConvertAll")].replace("FFOK = (", "FORMATS = " + repr(IFMT) + "\nFFOK = (", 1)

# ============================================================ PHOTO EDITOR
m2(MD, "IE-RemoveBG", "Remove the background of a picture (transparent PNG / new color / blur)", r'''
def bg_mask(im, tol):
    from PIL import Image, ImageFilter
    W, H = im.size
    k = min(1.0, 640.0 / max(W, H))
    sm = im.convert("RGB").resize((max(2, int(W * k)), max(2, int(H * k))))
    w, h = sm.size
    px = sm.load()
    border = [px[x, 0] for x in range(w)] + [px[x, h - 1] for x in range(w)] + [px[0, y] for y in range(h)] + [px[w - 1, y] for y in range(h)]
    buckets = {}
    for c in border:
        key = (c[0] // 24, c[1] // 24, c[2] // 24)
        buckets.setdefault(key, []).append(c)
    refs = []
    for key, cs in sorted(buckets.items(), key=lambda kv_: -len(kv_[1]))[:6]:
        if len(cs) >= len(border) * 0.04:
            refs.append(tuple(sum(c[i] for c in cs) // len(cs) for i in range(3)))
    if not refs:
        refs = [border[0]]
    t2 = tol * tol
    near = lambda c: min((c[0] - r[0]) ** 2 + (c[1] - r[1]) ** 2 + (c[2] - r[2]) ** 2 for r in refs) <= t2
    seen = bytearray(w * h)
    stack = []
    for x in range(w):
        stack += [(x, 0), (x, h - 1)]
    for y in range(h):
        stack += [(0, y), (w - 1, y)]
    step = (tol * 0.45) ** 2
    while stack:
        x, y = stack.pop()
        i = y * w + x
        if seen[i]:
            continue
        c = px[x, y]
        if not near(c):
            continue
        seen[i] = 1
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx]:
                d = px[nx, ny]
                if (d[0] - c[0]) ** 2 + (d[1] - c[1]) ** 2 + (d[2] - c[2]) ** 2 <= step or near(d):
                    stack.append((nx, ny))
    m = Image.frombytes("L", (w, h), bytes(0 if s else 255 for s in seen))
    m = m.filter(ImageFilter.MedianFilter(3)).resize((W, H), Image.BILINEAR)
    return m.filter(ImageFilter.GaussianBlur(1.2))


def ai_mask(im):
    try:
        from rembg import remove
    except Exception:
        return None
    info("Using AI (rembg) ...")
    return remove(im).split()[-1]


def work():
    if not pil():
        return
    from PIL import Image, ImageFilter
    src = pick(IMAGE_EXT, "picture")
    if not src:
        return
    k = choose("Method", ["Auto – plain / studio background (fast)", "Auto – stronger (busy background)", "Remove one color (white logo / signature background)"])
    if not k:
        return
    im = Image.open(src)
    im = im.convert("RGBA")
    info("Working ...")
    if k.startswith("Remove one"):
        c = hexrgb(ask_color("white"))
        tol = float(askn("Tolerance 5-120 [40]") or 40)
        rgb = im.convert("RGB")
        m = Image.frombytes("L", im.size, bytes(0 if (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 + (p[2] - c[2]) ** 2 <= tol * tol else 255 for p in rgb.getdata()))
        m = m.filter(ImageFilter.GaussianBlur(0.8))
    else:
        m = ai_mask(im) or bg_mask(im, 42 if "plain" in k else 70)
    if m.getextrema() == (0, 0):
        err("Could not find the subject – try the other method"); return
    out_k = choose("New background", ["Transparent (PNG)", "White", "Black", "Color", "Blurred original", "Another picture"])
    if not out_k:
        return
    if out_k.startswith("Transparent"):
        im.putalpha(m)
        res = im
    else:
        if out_k == "Blurred original":
            bg = im.convert("RGB").filter(ImageFilter.GaussianBlur(max(im.size) // 60 + 4))
        elif out_k == "Another picture":
            p = pick(IMAGE_EXT, "picture")
            if not p:
                return
            bg = Image.open(p).convert("RGB")
            r = max(im.size[0] / bg.size[0], im.size[1] / bg.size[1])
            bg = bg.resize((int(bg.size[0] * r) + 1, int(bg.size[1] * r) + 1))
            l, t = (bg.size[0] - im.size[0]) // 2, (bg.size[1] - im.size[1]) // 2
            bg = bg.crop((l, t, l + im.size[0], t + im.size[1]))
        else:
            bg = Image.new("RGB", im.size, hexrgb({"White": "FFFFFF", "Black": "000000"}.get(out_k) or ask_color("white")))
        bg.paste(im.convert("RGB"), (0, 0), m)
        res = bg
    out = outp(src, ".png", "_nobg")
    res.save(out)
    ok(f"Done → {out}  ({human(os.path.getsize(out))})")
''', "Best on photos with a plain / one-color background (products, people on a wall, logos)")
m2(MD, "IE-Filters", "Photo filters: cartoon, sketch, vintage, pixelate, HDR ...", r'''
FX = {"HDR look": "unsharp=7:7:1.2,eq=contrast=1.15:saturation=1.3", "Vintage": "curves=preset=vintage", "Cinematic": "eq=contrast=1.15,colorbalance=rs=.06:bs=-.06:rh=-.04:bh=.06",
      "Pencil sketch": "format=gray,edgedetect=low=0.08:high=0.3,negate", "Cartoon": "edgedetect=mode=colormix:high=0.15,eq=saturation=1.6",
      "Pixelate": "scale=iw/24:-2,scale=iw*24:-2:flags=neighbor", "Warm": "colorbalance=rs=.12:gs=.03:bs=-.12", "Cool": "colorbalance=rs=-.08:bs=.14",
      "Black & white (high contrast)": "hue=s=0,eq=contrast=1.35", "Vignette": "vignette=PI/4", "Emboss": "convolution='-2 -1 0 -1 1 1 0 1 2:-2 -1 0 -1 1 1 0 1 2:-2 -1 0 -1 1 1 0 1 2:-2 -1 0 -1 1 1 0 1 2'",
      "Glow / soft": "split[a][b];[b]gblur=sigma=12[g];[a][g]blend=all_mode=screen:all_opacity=0.5", "Posterize": "elbg=codebook_length=12",
      "Fix dark photo": "eq=brightness=0.1:gamma=1.35:saturation=1.1", "Denoise": "hqdn3d=6:5:6:5"}


def work():
    src = pick(IMAGE_EXT, "picture")
    if not src:
        return
    k = choose("Filter", list(FX))
    if k:
        ext = ".png" if src.lower().endswith(".png") else ".jpg"
        ff(["-i", src, "-filter_complex", FX[k], "-frames:v", "1", "-q:v", "2"], outp(src, ext, "_" + re.sub(r"\W+", "", k.split()[0]).lower()))
''')
m2(MD, "IE-Text", "Write text / watermark / meme on a picture", r'''
def work():
    if not pil():
        return
    from PIL import Image, ImageDraw, ImageFont
    src = pick(IMAGE_EXT, "picture")
    if not src:
        return
    k = choose("Style", ["Meme (top + bottom, white with outline)", "Watermark (small, bottom right)", "Title (center, with box)"])
    if not k:
        return
    im = Image.open(src).convert("RGB")
    W, H = im.size
    d = ImageDraw.Draw(im)
    f = font()

    def F(px):
        try:
            return ImageFont.truetype(f, int(px)) if f else ImageFont.load_default()
        except Exception:
            return ImageFont.load_default()

    def put(t, y, size, anchor="mt", x=None):
        d.text((W / 2 if x is None else x, y), t, font=F(size), fill="white", anchor=anchor, stroke_width=max(2, int(size / 14)), stroke_fill="black")

    if k.startswith("Meme"):
        top, bottom = ask("Top text"), ask("Bottom text")
        s = W / 11
        if top:
            put(top.upper(), H * 0.03, s)
        if bottom:
            put(bottom.upper(), H * 0.97, s, "md")
    elif k.startswith("Watermark"):
        t = ask("Text (e.g. @m7l.misoz)")
        put(t, H - H * 0.03, W / 28, "rd", W - W * 0.03)
    else:
        t = ask("Text")
        s = W / 14
        fnt = F(s)
        bb = d.textbbox((W / 2, H / 2), t, font=fnt, anchor="mm")
        d.rectangle((bb[0] - s / 2, bb[1] - s / 3, bb[2] + s / 2, bb[3] + s / 3), fill=(0, 0, 0))
        d.text((W / 2, H / 2), t, font=fnt, fill="white", anchor="mm")
    out = outp(src, ".jpg", "_text")
    im.save(out, quality=94)
    ok(f"Done → {out}")
''', "Tip: Arabic text shows best with the meme / title styles")
m2(MD, "IE-Circle", "Round profile picture / rounded corners / border", r'''
def work():
    if not pil():
        return
    from PIL import Image, ImageDraw, ImageOps
    src = pick(IMAGE_EXT, "picture")
    if not src:
        return
    k = choose("Choose", ["Circle (profile picture, transparent PNG)", "Rounded corners", "Add a border / frame"])
    if not k:
        return
    im = Image.open(src).convert("RGBA")
    if k.startswith("Circle"):
        s = min(im.size)
        im = ImageOps.fit(im, (s, s))
        m = Image.new("L", (s * 3, s * 3), 0)
        ImageDraw.Draw(m).ellipse((0, 0, s * 3 - 1, s * 3 - 1), fill=255)
        im.putalpha(m.resize((s, s), Image.LANCZOS))
    elif k.startswith("Rounded"):
        r = int(min(im.size) * float(askn("Corner size % [8]") or 8) / 100)
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), r, fill=255)
        im.putalpha(m)
    else:
        b = int(min(im.size) * float(askn("Border size % [3]") or 3) / 100)
        im = ImageOps.expand(im.convert("RGB"), border=b, fill=hexrgb(ask_color("white")))
    out = outp(src, ".png", "_round" if not k.startswith("Add") else "_border")
    im.save(out)
    ok(f"Done → {out}")
''')
m2(MD, "IE-Collage", "Collage: put several pictures in one grid", r'''
def work():
    if not pil():
        return
    from PIL import Image, ImageOps
    d = pick_folder()
    if not d:
        return
    files = [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".bmp"))][:36]
    if len(files) < 2:
        err("Need at least 2 pictures in the folder"); return
    n = len(files)
    cols = int(askn(f"Columns (Enter = auto, {n} pictures)") or 0) or max(1, round(n ** 0.5))
    rows = -(-n // cols)
    cell = int(askn("Cell size px [600]") or 600)
    gap = int(askn("Gap px [10]") or 10)
    bg = hexrgb(ask_color("white"))
    out_im = Image.new("RGB", (cols * cell + (cols + 1) * gap, rows * cell + (rows + 1) * gap), bg)
    for i, f in enumerate(files):
        try:
            t = ImageOps.fit(Image.open(f).convert("RGB"), (cell, cell))
        except Exception:
            continue
        r, c = divmod(i, cols)
        out_im.paste(t, (gap + c * (cell + gap), gap + r * (cell + gap)))
    out = os.path.join(out_dir(), "M7L_collage_" + time.strftime("%Y%m%d_%H%M%S") + ".jpg")
    out_im.save(out, quality=92)
    ok(f"Done → {out}")
''')
m2(MD, "IE-GridSplit", "Split a picture into a grid (Instagram 3x3 / panorama)", r'''
def work():
    if not pil():
        return
    from PIL import Image
    src = pick(IMAGE_EXT, "picture")
    if not src:
        return
    g = choose("Grid", ["3 x 3 (Instagram grid)", "3 x 1 (panorama, 3 posts)", "2 x 2", "3 x 2", "Custom"])
    if not g:
        return
    if g == "Custom":
        c, r = int(askn("Columns") or 3), int(askn("Rows") or 3)
    else:
        c, r = int(g[0]), int(g[4])
    im = Image.open(src).convert("RGB")
    w, h = im.size[0] // c, im.size[1] // r
    base = os.path.splitext(os.path.basename(src))[0]
    n = 0
    for y in range(r):
        for x in range(c):
            n += 1
            im.crop((x * w, y * h, (x + 1) * w, (y + 1) * h)).save(os.path.join(out_dir(), f"{base}_grid{n:02d}.jpg"), quality=94)
    ok(f"Saved {n} pieces in {out_dir()}  (post them from the last to the first)")
''')
m2(MD, "IE-ToPDF", "Pictures → one PDF file", r'''
def work():
    if not pil():
        return
    from PIL import Image
    d = pick_folder()
    if not d:
        return
    files = [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".bmp"))]
    if not files:
        err("No pictures in this folder"); return
    ims = [Image.open(f).convert("RGB") for f in files]
    out = os.path.join(out_dir(), "M7L_pictures_" + time.strftime("%Y%m%d_%H%M%S") + ".pdf")
    ims[0].save(out, save_all=True, append_images=ims[1:], resolution=150)
    ok(f"Done: {len(ims)} pages → {out}")
''')
m2(MD, "IE-Palette", "Main colors of a picture (color palette + hex codes)", r'''
def work():
    if not pil():
        return
    from PIL import Image, ImageDraw
    src = pick(IMAGE_EXT, "picture")
    if not src:
        return
    im = Image.open(src).convert("RGB")
    im.thumbnail((300, 300))
    q = im.quantize(colors=8)
    pal = q.getpalette()[:24]
    counts = sorted(q.getcolors(), reverse=True)
    sw = Image.new("RGB", (800, 160), "white")
    dr = ImageDraw.Draw(sw)
    tot = sum(c for c, _ in counts)
    for i, (cnt, idx) in enumerate(counts[:8]):
        rgb = tuple(pal[idx * 3: idx * 3 + 3])
        hx = "#%02X%02X%02X" % rgb
        print(f"  \033[48;2;{rgb[0]};{rgb[1]};{rgb[2]}m      {W}  {hx}   {cnt * 100 // tot}%")
        dr.rectangle((i * 100, 0, i * 100 + 99, 159), fill=rgb)
    out = outp(src, ".png", "_palette")
    sw.save(out)
    ok(f"Palette picture → {out}")
''')
m2(MD, "IE-Icon", "App icon / favicon maker (all sizes + .ico)", r'''
def work():
    if not pil():
        return
    from PIL import Image, ImageOps
    src = pick(IMAGE_EXT, "picture")
    if not src:
        return
    im = Image.open(src).convert("RGBA")
    s = min(im.size)
    im = ImageOps.fit(im, (s, s))
    d = os.path.join(out_dir(), os.path.splitext(os.path.basename(src))[0] + "_icons")
    os.makedirs(d, exist_ok=True)
    for n in (16, 32, 48, 64, 96, 128, 180, 192, 256, 512, 1024):
        im.resize((n, n), Image.LANCZOS).save(os.path.join(d, f"icon_{n}.png"))
    im.save(os.path.join(d, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    ok(f"Saved 11 PNG sizes + favicon.ico in {d}")
''')
