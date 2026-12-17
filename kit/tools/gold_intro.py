# «ذهب ذهب» gold-prize intro (copied from the Hawl Al-Enaya TikTok the user sent): gold words left/right,
# darken pulses + falling gold flakes + cyan grid flash, jewellery-set cut-outs pop in high, light-leak flash at the cut,
# white captions. usage: python3 -I gold_intro.py src out.mp4 cfg.json [preview_t,..]
import sys, json, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, out, cfgp = sys.argv[1:4]
C = json.load(open(cfgp)); W, H, FPS = 1080, 1920, 30
FONTS = C.get("fonts", "kit/fonts"); END = C["end"]
def font(n, s): return ImageFont.truetype(f"{FONTS}/{n}", s, layout_engine=ImageFont.Layout.RAQM)
def ease_back(x):
    x = min(max(x, 0), 1); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def gold_word(text, size):
    f = font("Lalezar-Regular.ttf", size); bb = f.getbbox(text); w, h = bb[2] - bb[0] + 80, bb[3] - bb[1] + 80
    m = Image.new("L", (w, h)); ImageDraw.Draw(m).text((40 - bb[0], 40 - bb[1]), text, font=f, fill=255)
    o = Image.new("L", (w, h)); ImageDraw.Draw(o).text((40 - bb[0], 40 - bb[1]), text, font=f, fill=255, stroke_width=10)
    grad = np.zeros((h, w, 4), np.uint8); t = np.linspace(0, 1, h)[:, None]
    top, bot = np.array([255, 245, 160]), np.array([250, 160, 20])
    grad[..., :3] = (top * (1 - t[..., None]) + bot * t[..., None]).astype(np.uint8); grad[..., 3] = np.asarray(m)
    img = Image.new("RGBA", (w, h))
    glow = Image.new("RGBA", (w, h), (255, 150, 20, 0)); glow.putalpha(o.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.9)))
    img.alpha_composite(glow)
    ol = Image.new("RGBA", (w, h), (70, 28, 0, 0)); ol.putalpha(o); img.alpha_composite(ol)
    img.alpha_composite(Image.fromarray(grad, "RGBA")); return img
def caption(text, size=74):
    f = font("Tajawal-ExtraBold.ttf", size); bb = f.getbbox(text); w, h = bb[2] - bb[0] + 60, bb[3] - bb[1] + 60
    m = Image.new("L", (w, h)); ImageDraw.Draw(m).text((30 - bb[0], 30 - bb[1]), text, font=f, fill=255, stroke_width=4)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.85)))
    img.alpha_composite(sh); t = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(t)
    d.text((30 - bb[0], 30 - bb[1]), text, font=f, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(20, 20, 20, 255)); img.alpha_composite(t); return img
WORDS = [(gold_word(w["text"], w.get("size", 190)), w) for w in C["words"]]
SETS = []
for s in C["sets"]:
    im = Image.open(s["png"]).convert("RGBA"); r = s["h"] / im.height; im = im.resize((int(im.width * r), s["h"]), Image.LANCZOS)
    sh = Image.new("RGBA", (im.width + 60, im.height + 60), (0, 0, 0, 0)); a = im.getchannel("A").point(lambda v: int(v * 0.55))
    blk = Image.new("RGBA", im.size, (0, 0, 0, 255)); blk.putalpha(a); sh.alpha_composite(blk, (30, 42)); sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(im, (30, 30))
    SETS.append((sh, s))
CAPS = [(caption(c["text"], c.get("size", 74)), c) for c in C["caps"]]
random.seed(7)
FL = [dict(x=random.uniform(0, W), y0=random.uniform(-1900, 200), v=random.uniform(900, 1600), w=random.uniform(26, 62), h=random.uniform(16, 36),
           a0=random.uniform(0, 360), av=random.uniform(-500, 500), c=random.choice([(255, 205, 60), (245, 175, 30), (255, 230, 120), (230, 150, 20)]), z=random.random()) for _ in range(90)]
def pulse(t, a, b, peak):
    if t < a or t > b: return 0
    m = (a + b) / 2; return peak * max(0.0, 1 - abs(t - m) / (m - a)) ** 0.6
def frame(img, t):
    fr = img.convert("RGBA")
    dk = max(pulse(t, *p) for p in C["dark"]) if C["dark"] else 0
    if dk > 0: fr = Image.blend(fr, Image.new("RGBA", fr.size, (8, 6, 4, 255)), dk)
    g = max(pulse(t, *p) for p in C["grid"]) if C["grid"] else 0
    if g > 0:
        lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); hz = 1250; col = (60, 230, 255, int(255 * g))
        for i in range(-12, 13): d.line([(W / 2 + i * 40, hz), (W / 2 + i * 260, H)], fill=col, width=3)
        for k in range(1, 12): y = hz + (H - hz) * (k / 11) ** 1.8; d.line([(0, y), (W, y)], fill=col, width=3)
        lay = Image.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)), lay); fr.alpha_composite(lay)
    f0, f1 = C["flakes"]
    if f0 <= t <= f1:
        lay = Image.new("RGBA", (W, H)); fa = min(1, (t - f0) / 0.15, (f1 - t) / 0.25)
        for p in FL:
            y = p["y0"] + p["v"] * (t - f0)
            if -80 < y < H + 80:
                fl = Image.new("RGBA", (int(p["w"]), int(p["h"])), p["c"] + (int(235 * fa),))
                ImageDraw.Draw(fl).rectangle([0, 0, fl.width - 1, fl.height // 3], fill=(255, 245, 190, int(235 * fa)))
                fl = fl.rotate(p["a0"] + p["av"] * (t - f0), expand=True, resample=Image.BICUBIC)
                if p["z"] < 0.35: fl = fl.filter(ImageFilter.GaussianBlur(3))
                lay.alpha_composite(fl, (int(p["x"]), int(y)))
        fr.alpha_composite(lay)
    for im, s in SETS:
        if s["t0"] <= t <= s["t1"]:
            k = ease_back((t - s["t0"]) / 0.3) * min(1, max(0, (s["t1"] - t) / 0.15)); k = max(k, 0.01)
            fy = math.sin((t - s["t0"]) * 3) * 8; im2 = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.BICUBIC)
            fr.alpha_composite(im2, (int(s["cx"] - im2.width / 2), int(s["cy"] - im2.height / 2 + fy)))
    for im, w in WORDS:
        if w["t0"] <= t <= w["t1"]:
            k = ease_back((t - w["t0"]) / 0.22) * 1.0; k = max(k, 0.01) * min(1, max(0, (w["t1"] - t) / 0.12))
            k = max(k, 0.01); im2 = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.BICUBIC)
            fr.alpha_composite(im2, (int(w["cx"] - im2.width / 2), int(w["cy"] - im2.height / 2)))
    for im, c in CAPS:
        if c["t0"] <= t <= c["t1"]:
            a = min(1, (t - c["t0"]) / 0.12, (c["t1"] - t) / 0.1); k = 0.85 + 0.15 * ease_back((t - c["t0"]) / 0.2)
            im2 = im.resize((int(im.width * k), int(im.height * k)), Image.BICUBIC); im2.putalpha(im2.getchannel("A").point(lambda v: int(v * a)))
            fr.alpha_composite(im2, (int(c.get("cx", W / 2) - im2.width / 2), int(c["cy"] - im2.height / 2)))
    lk = max(pulse(t, *p) for p in C["leak"]) if C["leak"] else 0
    if lk > 0:
        yy, xx = np.mgrid[0:H:8, 0:W:8]; ang = np.arctan2(yy - H * 0.4, xx - W * 0.3)
        rgb = np.stack([np.sin(ang * 2 + 0) * 0.5 + 0.5, np.sin(ang * 2 + 2.1) * 0.5 + 0.5, np.sin(ang * 2 + 4.2) * 0.5 + 0.5], -1) * 120 + 135
        leak = Image.fromarray(rgb.astype(np.uint8)).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(30)).convert("RGBA")
        fr = Image.blend(fr, leak, min(0.92, lk))
    return fr.convert("RGB")
if len(sys.argv) > 4:
    for t in map(float, sys.argv[4].split(",")):
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(t), "-i", src, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        frame(Image.frombytes("RGB", (W, H), raw), t).save(f"{out}_{t:.2f}.png")
    sys.exit()
rd = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-t", str(END), "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-r", str(FPS), "-"], stdout=subprocess.PIPE)
wr = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
n = 0
while True:
    b = rd.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    wr.stdin.write(frame(Image.frombytes("RGB", (W, H), b), n / FPS).tobytes()); n += 1
wr.stdin.close(); wr.wait(); print("frames", n)
