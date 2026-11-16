"""Build the narrated video: TTS per step -> slide frame per step -> segment mp4s -> concat.
Outputs in out/: rv1106_sbc_pcb_design.mp4, .srt, chapters.txt, thumbnail.png"""
import json, os, re, subprocess, sys, textwrap
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "src"))
from script import SLIDES  # noqa: E402

OUT = ROOT / "out"; WORK = ROOT / "work"
for p in (OUT, WORK / "wav", WORK / "png", WORK / "seg"):
    p.mkdir(parents=True, exist_ok=True)
FD = ROOT / ".pixi/envs/default/fonts"
F = lambda s, w="R": ImageFont.truetype(str(FD / f"Ubuntu-{w}.ttf"), s)
W, H, SR = 1920, 1080, 24000
BG = (15, 20, 25); PANEL = (24, 30, 38); TXT = (232, 235, 239); SUB = (150, 160, 172); COP = (240, 180, 41); DIM = (120, 128, 138)
VOICE, SPEED = os.environ.get("VOICE", "af_heart"), float(os.environ.get("SPEED", "1.09"))
GAP_STEP, GAP_SLIDE = 0.35, 0.8
CHAPTER_TOTAL = sum(1 for s in SLIDES if s.get("chapter"))


# ------------------------------------------------------------------ audio
SAY = [(r"\bGPIO\b", "G P I O"), (r"\bPHY\b", "fy"), (r"\bQFN\b", "Q F N"), (r"\bPLL\b", "P L L"),
       (r"\b3D\b", "three D"), (r"\bDDR\b", "D D R"), (r"\bUART\b", "you-art"), (r"\bSoC's\b", "S O C's"),
       (r"\bSoC\b", "S O C"), (r"\bMIPI\b", "mippy"), (r"\bTOPS\b", "tops")]


def say(t):
    for a, b in SAY:
        t = re.sub(a, b, t)
    return t


def tts_all():
    from kokoro_onnx import Kokoro
    k = Kokoro("models/kokoro-v1.0.onnx", "models/voices-v1.0.bin")
    jobs = []
    for si, s in enumerate(SLIDES):
        for ti, st in enumerate(s["steps"]):
            jobs.append((si, ti, say(st[1])))
    def one(j):
        si, ti, text = j
        p = WORK / "wav" / f"{si:02d}_{ti:02d}.wav"
        meta = p.with_suffix(".json")
        key = {"t": text, "v": VOICE, "s": SPEED}
        if p.exists() and meta.exists() and json.loads(meta.read_text()) == key:
            return
        a, sr = k.create(text, voice=VOICE, speed=SPEED, lang="en-us")
        gap = GAP_SLIDE if ti == len(SLIDES[si]["steps"]) - 1 else GAP_STEP
        a = np.concatenate([np.zeros(int(0.15 * sr), np.float32), a.astype(np.float32), np.zeros(int(gap * sr), np.float32)])
        sf.write(p, a, sr); meta.write_text(json.dumps(key))
    with ThreadPoolExecutor(int(os.environ.get("TTS_JOBS", "8"))) as ex:
        list(ex.map(one, jobs))


# ------------------------------------------------------------------ frames
def fit(im, bw, bh):
    im = im.convert("RGB"); r = min(bw / im.width, bh / im.height)
    return im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)


def wrap(d, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def chrome(img, d, s, si):
    d.rectangle((0, 0, W, 118), fill=PANEL)
    d.rectangle((0, 116, W, 120), fill=COP)
    d.text((60, 60), s["title"], font=F(52, "M"), fill=TXT, anchor="lm")
    chap = current_chapter(si)
    d.text((W - 60, 60), chap, font=F(26), fill=SUB, anchor="rm")
    d.rectangle((0, H - 8, W, H), fill=(35, 42, 52))
    d.rectangle((0, H - 8, int(W * (si + 1) / len(SLIDES)), H), fill=COP)
    d.text((60, H - 34), "RV1106 SBC  |  KiCad 4-layer design walkthrough", font=F(22), fill=DIM, anchor="lm")


def current_chapter(si):
    for j in range(si, -1, -1):
        if SLIDES[j].get("chapter"):
            return SLIDES[j]["chapter"]
    return ""


def step_image(s, ti):
    img = s.get("image")
    for st in s["steps"][: ti + 1]:
        if len(st) > 2 and st[2]:
            img = st[2]
    return img


def frame(si, ti):
    s = SLIDES[si]; lay = s.get("layout", "default")
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    if lay == "hero":
        src = Image.open(s["image"]).convert("RGB"); r = max(W / src.width, H / src.height)
        bg = src.resize((int(src.width * r) + 1, int(src.height * r) + 1), Image.LANCZOS)
        bgc = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
        img = Image.blend(bgc, Image.new("RGB", (W, H), BG), 0.15)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        for y in range(H):
            a = int(225 * max(0, (y - H * 0.45) / (H * 0.55)))
            od.line([(0, y), (W, y)], fill=(10, 14, 18, a))
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"); d = ImageDraw.Draw(img)
        d.text((90, H - 260), s["title"], font=F(92, "B"), fill=TXT)
        d.text((92, H - 150), s.get("sub", ""), font=F(42), fill=COP)
        d.text((92, H - 90), "Rockchip RV1106G3  ·  KiCad  ·  4 layers  ·  65 x 50 mm", font=F(30), fill=SUB)
        return img
    chrome(img, d, s, si)
    if lay == "text":
        y = 230
        for k, st in enumerate(s["steps"]):
            if k > ti:
                break
            col = COP if k == ti else TXT
            for li, line in enumerate(wrap(d, st[0], F(48, "M"), 1500)):
                if li == 0:
                    d.ellipse((150, y + 18, 170, y + 38), fill=col)
                d.text((200, y), line, font=F(48, "M"), fill=col); y += 62
            y += 50
        return img
    if lay == "wide":
        im = fit(Image.open(step_image(s, ti)), W - 120, H - 230)
        img.paste(im, ((W - im.width) // 2, 140 + (H - 230 - 140 - im.height) // 2 + 40))
        return img
    # default: bullets left, image right
    LX, LW = 60, 700
    bx, by, bw, bh = 800, 150, W - 800 - 50, H - 150 - 70
    im = fit(Image.open(step_image(s, ti)), bw, bh)
    px, py = bx + (bw - im.width) // 2, by + (bh - im.height) // 2
    d.rounded_rectangle((px - 8, py - 8, px + im.width + 8, py + im.height + 8), 10, fill=(40, 48, 58))
    img.paste(im, (px, py))
    y = 175
    for k, st in enumerate(s["steps"]):
        if k > ti or not st[0]:
            continue
        cur = k == ti
        font = F(36, "M" if cur else "R")
        lines = wrap(d, st[0], font, LW - 50)
        h = len(lines) * 46
        if cur:
            d.rounded_rectangle((LX - 14, y - 12, LX + LW, y + h + 4), 12, fill=(44, 38, 20))
            d.rectangle((LX - 14, y - 12, LX - 8, y + h + 4), fill=COP)
        d.ellipse((LX + 4, y + 14, LX + 18, y + 28), fill=COP if cur else DIM)
        for line in lines:
            d.text((LX + 34, y), line, font=font, fill=TXT if cur else (190, 196, 204)); y += 46
        y += 30
    return img


# ------------------------------------------------------------------ video
def seg(si, ti):
    wav = WORK / "wav" / f"{si:02d}_{ti:02d}.wav"
    png = WORK / "png" / f"{si:02d}_{ti:02d}.png"
    mp4 = WORK / "seg" / f"{si:02d}_{ti:02d}.mp4"
    frame(si, ti).save(png)
    dur = sf.info(str(wav)).duration
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-i", str(png), "-i", str(wav),
                    "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "medium", "-tune", "stillimage", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
                    "-threads", "2", str(mp4)], check=True)
    return mp4, dur


def fmt(t, srt=True):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    if srt:
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s % 1) * 1000):03d}"
    return f"{int(m)}:{int(s):02d}" if h < 1 else f"{int(h)}:{int(m):02d}:{int(s):02d}"


def build():
    tts_all()
    jobs = [(si, ti) for si, s in enumerate(SLIDES) for ti in range(len(s["steps"]))]
    with ThreadPoolExecutor(36) as ex:
        res = list(ex.map(lambda j: seg(*j), jobs))
    lst = WORK / "concat.txt"
    lst.write_text("".join(f"file '{m}'\n" for m, _ in res))
    final = OUT / "rv1106_sbc_pcb_design.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    "-movflags", "+faststart", str(WORK / "raw.mp4")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(WORK / "raw.mp4"), "-c:v", "copy", "-af",
                    "loudnorm=I=-15:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", str(final)], check=True)
    # subtitles + chapters
    t, srt, chapters, n = 0.0, [], [], 1
    for (si, ti), (_, dur) in zip(jobs, res):
        s = SLIDES[si]
        if ti == 0 and s.get("chapter"):
            chapters.append(f"{fmt(t, False)} {s['chapter']}")
        text = s["steps"][ti][1]
        sents = [x for x in re.split(r"(?<=[.!?])\s+", text) if x]
        speech = dur - 0.15 - (GAP_SLIDE if ti == len(s["steps"]) - 1 else GAP_STEP)
        tot = sum(len(x) for x in sents); c = t + 0.15
        for x in sents:
            dd = speech * len(x) / tot
            for part in textwrap.wrap(x, 84 * 2 // 2) if len(x) > 84 else [x]:
                pd = dd * len(part) / len(x)
                srt.append(f"{n}\n{fmt(c)} --> {fmt(c + pd)}\n{part}\n"); n += 1; c += pd
        t += dur
    (OUT / "rv1106_sbc_pcb_design.srt").write_text("\n".join(srt))
    (OUT / "chapters.txt").write_text("\n".join(chapters) + "\n")
    print("duration", fmt(t, False), "segments", len(res))


def thumbnail():
    bg = fit(Image.open("assets/pcb_3d_iso.png"), 1280 * 1.15, 720 * 1.15)
    img = Image.new("RGB", (1280, 720), BG); img.paste(bg, (1280 - bg.width + 60, (720 - bg.height) // 2 + 40))
    ov = Image.new("RGBA", (1280, 720)); od = ImageDraw.Draw(ov)
    for x in range(1280):
        od.line([(x, 0), (x, 720)], fill=(10, 14, 18, int(245 * max(0, 1 - x / 760))))
    img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"); d = ImageDraw.Draw(img)
    d.text((50, 70), "Design a", font=F(70, "B"), fill=TXT)
    d.text((50, 150), "LINUX SBC", font=F(104, "B"), fill=COP)
    d.text((50, 270), "RV1106 · 4-layer PCB", font=F(56, "M"), fill=TXT)
    d.text((50, 350), "schematic → placement → layout", font=F(36), fill=SUB)
    d.rounded_rectangle((50, 600, 340, 670), 12, fill=COP)
    d.text((195, 635), "KiCad", font=F(44, "B"), fill=BG, anchor="mm")
    img.save(OUT / "thumbnail.png")


if __name__ == "__main__":
    if "frames" in sys.argv:   # preview only: last step of each slide
        for si, s in enumerate(SLIDES):
            frame(si, len(s["steps"]) - 1).save(WORK / "png" / f"preview_{si:02d}.png")
        thumbnail(); sys.exit()
    if "tts" in sys.argv:
        tts_all(); sys.exit()
    thumbnail(); build()
