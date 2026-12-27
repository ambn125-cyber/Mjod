"""«كيف تشارك» explainer pass: a phone mock-up springs up over a dimmed/blurred background and plays the client's
screen recordings step by step (gold numbered step header, tap ripples on the buttons, slide transitions), then
flies away and an optional end card (e.g. live-draw date) pops in. Frames outside [A, B] pass through untouched.

usage: python3 -I howto_phone.py in.mp4 out.mp4 cfg.json [preview_t1,preview_t2]
cfg = {"A":35.0, "B":53.4, "fonts":"kit/fonts", "gold":[240,190,60],
       "title":{"t0":35.1,"t1":36.2,"text":"كيف تدخل السحب؟"},
       "steps":[{"t0":36.2,"t1":39.6,"n":1,"text":"...","clips":[{"src":"r1.mp4","from":0,"to":3.4,"speed":1,
                 "rot":0}], "taps":[[x_norm,y_norm,t_video], ...]}, ...],
       "card":{"t0":48,"t1":53.2,"live":"بث مباشر","big":"21 يناير","small":["الساعة 10 مساءً","على حسابهم في تيك توك"],
               "head":"السحب"}}
"""
import json, math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, OUT, CFG = sys.argv[1:4]
PREVIEW = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
cfg = json.load(open(CFG, encoding="utf-8"))
W, H, FPS = 1080, 1920, 30
A, B = cfg["A"], cfg["B"]
GOLD = tuple(cfg.get("gold", (240, 190, 60)))
FD = cfg.get("fonts", "kit/fonts")
SW = cfg.get("screen_w", 500)                      # phone screen width
SH = int(SW * cfg.get("aspect", 2868 / 1320))
CX, CY = cfg.get("cx", 540), cfg.get("cy", 1010)
BEZ = 16
font = lambda n, s: ImageFont.truetype(f"{FD}/{n}", s)


def ease(x):
    x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3


def spring(x):
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    return 1 - math.exp(-6 * x) * math.cos(9 * x)


def rr_mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return m


# ---------- phone body (static) ----------
PW, PH = SW + 2 * BEZ, SH + 2 * BEZ
PAD = 60
body = Image.new("RGBA", (PW + 2 * PAD, PH + 2 * PAD), (0, 0, 0, 0))
glow = Image.new("L", body.size, 0)
ImageDraw.Draw(glow).rounded_rectangle((PAD - 6, PAD - 6, PAD + PW + 6, PAD + PH + 6), 78, fill=200)
glow = glow.filter(ImageFilter.GaussianBlur(26))
body.paste(Image.new("RGBA", body.size, GOLD + (255,)), (0, 0), glow.point(lambda v: v * 0.75))
sh = Image.new("L", body.size, 0)
ImageDraw.Draw(sh).rounded_rectangle((PAD, PAD + 24, PAD + PW, PAD + PH + 24), 74, fill=170)
body.paste(Image.new("RGBA", body.size, (0, 0, 0, 255)), (0, 0), sh.filter(ImageFilter.GaussianBlur(22)))
d = ImageDraw.Draw(body)
d.rounded_rectangle((PAD, PAD, PAD + PW, PAD + PH), 72, fill=(18, 18, 20, 255), outline=GOLD + (255,), width=5)
d.rounded_rectangle((PAD + 7, PAD + 7, PAD + PW - 7, PAD + PH - 7), 66, outline=(70, 60, 40, 255), width=2)
SMASK = rr_mask(SW, SH, 54)


# ---------- clip readers ----------
class Clip:
    """sequential reader of a screen recording, already time-mapped (speed) and scaled to the screen size"""

    def __init__(self, c):
        self.c = c; self.p = None; self.i = -1; self.cur = None
        self.n = int(round((c["to"] - c["from"]) / c.get("speed", 1) * FPS))

    def frame(self, k):                      # k = output-frame index inside the clip
        k = min(max(k, 0), self.n - 1)
        if self.p is None:
            c = self.c; sp = c.get("speed", 1)
            vf = f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale={SW}:{SH}:force_original_aspect_ratio=increase,crop={SW}:{SH}"
            self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(c["from"]), "-t", str(c["to"] - c["from"]),
                                       "-i", c["src"], "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                      stdout=subprocess.PIPE)
        while self.i < k:
            buf = self.p.stdout.read(SW * SH * 3)
            if len(buf) < SW * SH * 3: break
            self.cur = Image.frombuffer("RGB", (SW, SH), buf); self.i += 1
        return self.cur if self.cur is not None else Image.new("RGB", (SW, SH), (0, 0, 0))


steps = cfg["steps"]
for s in steps:
    t = s["t0"]
    for c in s["clips"]:
        c["_clip"] = Clip(c); c["_t0"] = t; t += c["_clip"].n / FPS
        c["_t1"] = t


def screen_at(t):
    """screen image + step for video time t (holds the last frame of the last clip until the step ends)"""
    for si, s in enumerate(steps):
        if s["t0"] <= t < s["t1"] or (si == len(steps) - 1 and t >= s["t1"]):
            for c in s["clips"]:
                if t < c["_t1"] or c is s["clips"][-1]:
                    img = c["_clip"].frame(int((t - c["_t0"]) * FPS))
                    flash = c.get("flash")
                    if flash is not None and 0 <= t - c["_t0"] - flash < 0.35:      # camera shutter
                        a = 1 - (t - c["_t0"] - flash) / 0.35
                        img = Image.blend(img, Image.new("RGB", img.size, (255, 255, 255)), a * 0.9)
                    return img, si
    return steps[0]["clips"][0]["_clip"].frame(0), 0


# ---------- text sprites ----------
CACHE = {}


def header(n, text):
    key = ("h", n, text)
    if key in CACHE: return CACHE[key]
    f = font("Tajawal-ExtraBold.ttf", 54); fn = font("Lalezar-Regular.ttf", 66)
    tw = int(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=f, direction="rtl", language="ar"))
    while tw > 800:
        f = font("Tajawal-ExtraBold.ttf", f.size - 3)
        tw = int(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=f, direction="rtl", language="ar"))
    h = 112; w = tw + 60 + h
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle((20, 28, 20 + w, 28 + h), h // 2, fill=150)
    im.paste(Image.new("RGBA", im.size, (0, 0, 0, 255)), (0, 0), sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), h // 2, fill=(20, 18, 14, 235), outline=GOLD + (255,), width=4)
    d.ellipse((20 + w - h + 8, 28, 20 + w - 8, 12 + h), fill=GOLD + (255,))
    d.text((20 + w - h / 2, 20 + h / 2 + 4), str(n), font=fn, fill=(25, 18, 5, 255), anchor="mm")
    d.text((20 + w - h - 22, 20 + h / 2 + 2), text, font=f, fill=(255, 255, 255, 255), anchor="rm",
           direction="rtl", language="ar")
    CACHE[key] = im; return im


def title(text):
    key = ("t", text)
    if key in CACHE: return CACHE[key]
    f = font("Lalezar-Regular.ttf", 140)
    im = Image.new("RGBA", (1080, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((540, 130), text, font=f, fill=(60, 35, 0, 255), anchor="mm", direction="rtl", language="ar",
           stroke_width=10, stroke_fill=(60, 35, 0, 255))
    g = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).text((540, 130), text, font=f, fill=GOLD + (255,), anchor="mm", direction="rtl", language="ar")
    im = Image.alpha_composite(im.filter(ImageFilter.GaussianBlur(2)), g)
    CACHE[key] = im; return im


def end_card(c, t):
    """live-draw card: header, blinking red LIVE pill, huge gold date, two white lines"""
    key = ("card",)
    if key not in CACHE:
        w, h = 860, 760
        im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
        sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle((40, 60, 40 + w, 60 + h), 60, fill=170)
        im.paste(Image.new("RGBA", im.size, (0, 0, 0, 255)), (0, 0), sh.filter(ImageFilter.GaussianBlur(24)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((40, 40, 40 + w, 40 + h), 60, fill=(18, 16, 12, 240), outline=GOLD + (255,), width=6)
        d.text((40 + w / 2, 150), c["head"], font=font("Lalezar-Regular.ttf", 110), fill=(255, 255, 255, 255),
               anchor="mm", direction="rtl", language="ar")
        d.text((40 + w / 2, 430), c["big"], font=font("Lalezar-Regular.ttf", 190), fill=GOLD + (255,), anchor="mm",
               direction="rtl", language="ar", stroke_width=4, stroke_fill=(70, 45, 0, 255))
        for i, s in enumerate(c["small"]):
            d.text((40 + w / 2, 610 + i * 82), s, font=font("Tajawal-ExtraBold.ttf", 58), fill=(255, 255, 255, 255),
                   anchor="mm", direction="rtl", language="ar")
        CACHE[key] = im
        f = font("Tajawal-Black.ttf", 50); tw = d.textlength(c["live"], font=f, direction="rtl", language="ar")
        lw = int(tw + 120); live = Image.new("RGBA", (lw, 90), (0, 0, 0, 0)); dl = ImageDraw.Draw(live)
        dl.rounded_rectangle((0, 0, lw - 1, 89), 45, fill=(225, 30, 45, 255))
        dl.text((lw - 34, 47), c["live"], font=f, fill=(255, 255, 255, 255), anchor="rm", direction="rtl", language="ar")
        CACHE[("live",)] = live
    im = CACHE[key].copy(); live = CACHE[("live",)].copy()
    if (t * 2) % 1 < 0.6:
        ImageDraw.Draw(live).ellipse((26, 29, 58, 61), fill=(255, 255, 255, 255))
    im.alpha_composite(live, ((im.width - live.width) // 2, 225))
    return im


def place(canvas, im, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    if alpha <= 0.01 or scale <= 0.01: return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if rot: im = im.rotate(rot, Image.BILINEAR, expand=True)
    if alpha < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def tap_layer(screen, t, taps):
    """press ripple on the screen at each tap (x_norm, y_norm, t): attention ring 0.35 s before, press + ripple after"""
    d = None
    for x, y, tt in taps:
        dt = t - tt
        if -0.45 < dt < 0.6:
            if d is None:
                screen = screen.convert("RGBA"); ov = Image.new("RGBA", screen.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
            px, py = x * SW, y * SH
            if dt < 0:
                r = 34 + 8 * math.sin((dt + 0.45) * 22)
                d.ellipse((px - r, py - r, px + r, py + r), outline=GOLD + (255,), width=6)
            else:
                q = dt / 0.6; r = 30 + 70 * ease(q); a = int(255 * (1 - q))
                d.ellipse((px - r, py - r, px + r, py + r), outline=(255, 255, 255, a), width=7)
                if dt < 0.25:
                    d.ellipse((px - 28, py - 28, px + 28, py + 28), fill=GOLD + (200,))
    if d is not None:
        screen = Image.alpha_composite(screen, ov).convert("RGB")
    return screen


def compose(bg, t):
    T0 = cfg["title"]["t0"] if "title" in cfg else steps[0]["t0"]
    card = cfg.get("card")
    tend = card["t0"] if card else B
    fade = min(ease((t - A) / 0.3), ease((B - t) / 0.3), ease((tend + 0.35 - t) / 0.35))   # no dim under the end card
    im = bg
    if fade > 0:
        bl = bg.filter(ImageFilter.GaussianBlur(9 * fade))
        im = Image.blend(bl, Image.new("RGB", bg.size, (0, 0, 0)), 0.5 * fade)
    can = im.convert("RGBA")
    # phone in / out
    pin = spring((t - T0) / 0.9)
    pout = ease((t - tend) / 0.45) if t >= tend else 0.0
    if pin > 0 and pout < 1:
        scr, si = screen_at(max(t, steps[0]["t0"]))
        s = steps[si]
        scr = tap_layer(scr, t, s.get("taps", []))
        # slide transition between steps / clips
        if si > 0 and t - s["t0"] < 0.35:
            q = ease((t - s["t0"]) / 0.35)
            prev, _ = screen_at(s["t0"] - 0.02)
            comb = Image.new("RGB", (SW, SH)); off = int(SW * q)
            comb.paste(prev, (-off, 0)); comb.paste(scr, (SW - off, 0)); scr = comb
        ph = body.copy(); scr = scr.convert("RGBA"); scr.putalpha(SMASK)
        ph.alpha_composite(scr, (PAD + BEZ, PAD + BEZ))
        y = CY + (1 - pin) * 1100 - pout * 260
        place(can, ph, CX, y, scale=1 - 0.35 * pout, alpha=1 - pout, rot=(1 - min(pin, 1)) * -9)
    # title
    if "title" in cfg:
        tc = cfg["title"]
        if tc["t0"] <= t < tc["t1"] + 0.3:
            a = min(1.0, (t - tc["t0"]) / 0.2) * (1 - ease((t - tc["t1"]) / 0.3) if t > tc["t1"] else 1)
            place(can, title(tc["text"]), 540, 390, scale=0.6 + 0.4 * spring((t - tc["t0"]) / 0.6), alpha=a)
    # step header
    for s in steps:
        if s["t0"] <= t < s["t1"]:
            q = spring((t - s["t0"]) / 0.5)
            a = 1 - ease((t - (s["t1"] - 0.2)) / 0.2) if t > s["t1"] - 0.2 else 1
            place(can, header(s["n"], s["text"]), 540 + (1 - q) * 300, 395, scale=0.85 + 0.15 * q, alpha=min(1, q * 2) * a)
    # end card
    if card and card["t0"] <= t < card["t1"] + 0.3:
        q = spring((t - card["t0"]) / 0.8)
        a = 1 - ease((t - card["t1"]) / 0.3) if t > card["t1"] else 1
        sc = card.get("scale", 1.0)
        place(can, end_card(card, t), 540, card.get("cy", 900), scale=sc * (0.5 + 0.5 * q), alpha=min(1, q * 1.5) * a)
    return can.convert("RGB")


def frames(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
    while True:
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        yield buf


if PREVIEW:
    for tp in PREVIEW:
        bg = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(tp), "-i", SRC, "-frames:v", "1", "-f", "rawvideo",
                             "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        for s in steps:                      # fresh readers per preview
            for c in s["clips"]: c["_clip"] = Clip(c)
        compose(Image.frombuffer("RGB", (W, H), bg), tp).save(f"{OUT}_{tp:.2f}.png")
    sys.exit()

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt",
                        "yuv420p", OUT], stdin=subprocess.PIPE)
for i, buf in enumerate(frames(SRC)):
    t = i / FPS
    if A <= t <= B:
        enc.stdin.write(compose(Image.frombuffer("RGB", (W, H), buf), t).tobytes())
    else:
        enc.stdin.write(buf)
enc.stdin.close(); enc.wait()
print("done", i + 1, "frames")
