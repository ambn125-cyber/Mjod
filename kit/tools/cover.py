"""TikTok / Snap cover (profile-grid thumbnail) for a delivered video.

usage: python3 -I kit/tools/cover.py video.mp4 out.png cfg.json
cfg = {
  "t": 12.4,                      # frame time; omit -> sharpest frame with a face (YuNet) among 40 candidates
  "title": "عروض نهاية السنة",     # big line (Lalezar)
  "top": "العين الثالثة",          # optional small line above (white)
  "sub": "جوائز نقدية 3000 ريال",  # optional pill under the title
  "col": [240,190,60], "ol": [60,35,0],   # title fill + outline (brand colours)
  "pill": [240,190,60], "pill_fg": [30,20,0],
  "logo": "kit/brands/x/logo_card.png", "logo_w": 260,   # optional, top-centre
  "y": 1180,                      # title centre; keep inside the 3:4 grid crop (y 240-1680) — the face is avoided automatically
  "fix": true,                    # keep "y" as given (you checked that the title clears the head)
  "size": 230,                    # title size
  "grade": true                   # slight contrast/saturation lift + dark bottom gradient for legibility
}
Writes out.png (1080x1920) and out_grid.png (the 3:4 crop TikTok shows in the profile grid) to check.
"""
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VID, OUT, CFG = sys.argv[1:4]; C = json.load(open(CFG)); W, H = 1080, 1920
LRM = "\u200e"
font = lambda n, s: ImageFont.truetype(os.path.join(ROOT, "kit", "fonts", n), s)

def frame(t):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", VID, "-frames:v", "1", "-vf", f"scale={W}:{H}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(H, W, 3) if len(b) == W * H * 3 else None

dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VID],
                           capture_output=True, text=True).stdout)
det = None
try:
    import cv2
    yn = os.path.join(ROOT, "kit", "models", "face_detection_yunet_2023mar.onnx")
    if os.path.exists(yn): det = cv2.FaceDetectorYN.create(yn, "", (W // 2, H // 2), 0.75, 0.3, 50)
except Exception: cv2 = None
def faces(a):
    if det is None: return []
    _, f = det.detect(cv2.resize(cv2.cvtColor(a, cv2.COLOR_RGB2BGR), (W // 2, H // 2)))
    return [(x[0] * 2, x[1] * 2, x[2] * 2, x[3] * 2) for x in (f if f is not None else []) if x[3] * 2 > 60]

if "t" in C: t = C["t"]; img = frame(t)
else:
    best = (-1, None, 0)
    for t in np.linspace(0.8, dur - 0.8, 40):
        a = frame(t)
        if a is None: continue
        g = a.mean(2); sharp = np.var(np.diff(g, axis=0)) + np.var(np.diff(g, axis=1))
        fs = faces(a); big = max([f[3] for f in fs], default=0)
        score = sharp * (1.6 if 120 < big < 520 else 1.0) * (0.7 if not fs else 1.0) * (0.6 if g.mean() < 60 else 1.0)
        if score > best[0]: best = (score, a, t)
    _, img, t = best
print(f"cover frame {t:.2f}s", file=sys.stderr)
fs = faces(img)
im = Image.fromarray(img).convert("RGBA")
if C.get("grade", True):
    im = ImageEnhance.Contrast(ImageEnhance.Color(im.convert("RGB")).enhance(1.15)).enhance(1.06).convert("RGBA")
    gr = Image.new("L", (1, H)); gr.putdata([int(max(0, (y - H * 0.45) / (H * 0.55)) ** 1.4 * 170) for y in range(H)])
    im.alpha_composite(Image.merge("RGBA", [Image.new("L", (W, H), 0)] * 3 + [gr.resize((W, H))]))

def txt_mask(s, f, pad=40):
    s = re.sub(r"(\d[\d.,%:/\-–]*)", LRM + r"\1" + LRM, s); d = "rtl" if re.search(r"[؀-ۿ]", s) else "ltr"
    bb = f.getbbox(s, direction=d); m = Image.new("L", (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), 0)
    ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), s, font=f, fill=255, direction=d); return m
def fitted(s, fn, size, maxw=940):
    m = txt_mask(s, font(fn, size))
    while m.width - 80 > maxw and size > 40: size = int(size * 0.93); m = txt_mask(s, font(fn, size))
    return m
def stamp(m, fill, ol, stroke, cx, cy, shadow=True):
    o = m.filter(ImageFilter.MaxFilter(stroke * 2 + 1)) if stroke else m
    x, y = int(cx - m.width / 2), int(cy - m.height / 2)
    if shadow:
        sh = o.filter(ImageFilter.GaussianBlur(18)); L = Image.new("RGBA", m.size, (0, 0, 0, 0)); L.putalpha(sh.point(lambda v: v * 0.75))
        im.alpha_composite(L, (x + 6, y + 14))
    if stroke: im.alpha_composite(Image.merge("RGBA", [Image.new("L", m.size, c) for c in ol] + [o]), (x, y))
    im.alpha_composite(Image.merge("RGBA", [Image.new("L", m.size, c) for c in fill] + [m]), (x, y))
    return y, y + m.height

col = tuple(C.get("col", (255, 255, 255))); ol = tuple(C.get("ol", (20, 20, 20)))
big = fitted(C["title"], "Lalezar-Regular.ttf", C.get("size", 230))
top = fitted(C["top"], "Tajawal-Black.ttf", 96) if C.get("top") else None
sub = fitted(C["sub"], "Tajawal-ExtraBold.ttf", 70, 860) if C.get("sub") else None
block = big.height + (top.height - 50 if top else 0) + (sub.height + 20 if sub else 0)
y = C.get("y", 1180)
for fx, fy, fw, fh in ([] if C.get("fix") else fs):   # move the block off the face (head + ghutra band)
    a, b = fy - 0.6 * fh, fy + 1.3 * fh
    if y - block / 2 < b and a < y + block / 2:
        y = b + block / 2 + 20 if b + block < 1680 else a - block / 2 - 20
y = min(max(y, 240 + block / 2), 1680 - block / 2)
yy = y - block / 2
if top: stamp(top, (255, 255, 255), (15, 15, 15), 8, W / 2, yy + top.height / 2); yy += top.height - 50
_, b = stamp(big, col, ol, 14, W / 2, yy + big.height / 2); yy = b - 30
if sub:
    s = sub.crop(sub.getbbox()); pw, ph = s.width + 80, s.height + 44
    pl = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); ImageDraw.Draw(pl).rounded_rectangle((0, 0, pw - 1, ph - 1), ph // 2, fill=tuple(C.get("pill", col)) + (255,))
    pl.alpha_composite(Image.merge("RGBA", [Image.new("L", s.size, c) for c in C.get("pill_fg", (20, 20, 20))] + [s]), (40, 22))
    im.alpha_composite(pl, (int(W / 2 - pw / 2), int(yy + 20)))
if C.get("logo"):
    lg = Image.open(C["logo"]).convert("RGBA"); w = C.get("logo_w", 260); lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    ly = 300
    if any(fy - 0.6 * fh < ly + lg.height and ly < fy + fh for fx, fy, fw, fh in fs): ly = 250
    im.alpha_composite(lg, (int(W / 2 - w / 2), ly))
im.convert("RGB").save(OUT, quality=95)
gh = int(W * 4 / 3); im.convert("RGB").crop((0, (H - gh) // 2, W, (H - gh) // 2 + gh)).resize((540, 720)).save(OUT.replace(".png", "_grid.png"))
print("ok", OUT, file=sys.stderr)
