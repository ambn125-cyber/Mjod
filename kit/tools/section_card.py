"""Black section title card (from the «5 أساليب موشن» reel, Dec 2026): dark vignette, slow orange sparks, one big word that
lands (scale + unblur), optional orange second word and a small tag pill — splits an ad into parts («العرض» / «الأسعار» / «الموقع»).

usage: python3 -I kit/tools/section_card.py out.mp4 "كلمة" [--word2 "ثانية"] [--tag "الجزء الأول"] [--dur 1.6]
       [--col 255,255,255] [--accent 245,140,30] [--font Lalezar-Regular.ttf]
Splice it between shots with ffmpeg concat (it carries a silent stereo 48 kHz track, 1080x1920, 30 fps)."""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT, WORD = sys.argv[1:3]; a = sys.argv[3:]
def g(k, d):
    return a[a.index(k) + 1] if k in a else d
W2 = g("--word2", ""); TAG = g("--tag", ""); DUR = float(g("--dur", "1.6"))
COL = tuple(int(x) for x in g("--col", "255,255,255").split(",")); ACC = tuple(int(x) for x in g("--accent", "245,140,30").split(","))
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts"); FONT = os.path.join(FD, g("--font", "Lalezar-Regular.ttf"))
W, H, FPS = 1080, 1920, 30
ease = lambda x: 1 - (1 - max(0, min(1, x))) ** 3

def text_img(s, size, col, maxw=940):
    f = ImageFont.truetype(FONT, size)
    while f.getlength(s) > maxw and size > 40:
        size -= 6; f = ImageFont.truetype(FONT, size)
    b = f.getbbox(s); im = Image.new("RGBA", (b[2] - b[0] + 40, b[3] - b[1] + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20 - b[0], 20 - b[1]), s, font=f, fill=col + (255,)); return im

yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.45) / H) ** 2)
bg = Image.fromarray(np.clip(26 * np.exp(-r * r * 5) + 6, 0, 255).astype(np.uint8)).convert("RGB")
rng = np.random.default_rng(7); N = 26
sp = [(rng.uniform(80, W - 80), rng.uniform(300, H - 300), rng.uniform(2, 6), rng.uniform(-14, 14), rng.uniform(-40, -12), rng.uniform(0, 6)) for _ in range(N)]
w1 = text_img(WORD, 230, COL); w2 = text_img(W2, 200, ACC) if W2 else None
tg = None
if TAG:
    t_ = text_img(TAG, 46, (235, 235, 235)); tg = Image.new("RGBA", (t_.width + 30, t_.height + 6), (0, 0, 0, 0))
    ImageDraw.Draw(tg).rounded_rectangle((0, 0, tg.width - 1, tg.height - 1), 14, outline=ACC + (230,), width=3); tg.alpha_composite(t_, (15, 3))

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{DUR}", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-shortest", OUT], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    t = i / FPS; fin = ease(t / 0.25); fout = min(1, (DUR - t) / 0.2)
    c = bg.copy().convert("RGBA"); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x, y, s, vx, vy, ph in sp:
        a_ = int(200 * (0.5 + 0.5 * math.sin(t * 3 + ph)) * fout); px, py = x + vx * t, y + vy * t
        d.ellipse((px - s, py - s, px + s, py + s), fill=ACC + (a_,))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.5))); c.alpha_composite(lay)
    cy = H * 0.45 - (90 if w2 else 0)
    def put(im, cx, cy, sc, al, blur=0):
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
        if blur > 0.3: im = im.filter(ImageFilter.GaussianBlur(blur))
        if al < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * al)))
        c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
    if tg: put(tg, W / 2, cy - w1.height / 2 - 60, 1, fin * fout)
    q = ease(t / 0.32); put(w1, W / 2, cy, 1.18 - 0.18 * q, min(1, t / 0.18) * fout, 10 * (1 - q))
    if w2 and t > 0.22:
        q2 = ease((t - 0.22) / 0.3); put(w2, W / 2, cy + w1.height * 0.78 + 30 * (1 - q2), 1, min(1, (t - 0.22) / 0.18) * fout)
    ff.stdin.write(np.asarray(c.convert("RGB")).tobytes())
ff.stdin.close(); ff.wait(); print("ok", OUT)
