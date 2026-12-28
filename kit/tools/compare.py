"""«استوديو المقارنات» — our own size-comparison video maker (idea from the ikhtiar «Compare Studio» TikTok, Dec 2026; their
skill is a private paid zip, this is written from scratch). Items stand side by side on one ground line at TRUE scale
(tallest towers, biggest burgers, car lengths, TV sizes, prices as bars…); the camera starts on the smallest, glides
item to item (RTL: next item to the left) while each one's name + value pill pops above it, then pulls back to show all.
Optional human figure for scale, metre ticks, header card with title + live scale «1:N», three looks.

usage: python3 -I kit/tools/compare.py cfg.json out.mp4 [preview_t,..]
cfg = {"title": "أطول 8 أبراج عربية", "sub": "المصدر: CTBUH", "unit": "م", "theme": "blueprint" | "sunset" | "museum",
       "items": [{"name": "برج خليفة", "value": 828, "img": "burj.png" (transparent PNG, or any photo → rembg cut-out), "place": "دبي"}, ...],
       "human": 1.75 (metres, draws a person at that height; 0 = none) | "human_img": "man.png",
       "hold": 1.2, "move": 0.7, "end": 2.5, "accent": [255,196,40]}
items are sorted small → big automatically (set "sort": false to keep your order). Paths are relative to the cfg file.
Output 1080x1920 30 fps with a silent track — add his voice / music / sfx after."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CFG, OUT = sys.argv[1:3]; PREV = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
C = json.load(open(CFG)); D = os.path.dirname(os.path.abspath(CFG))
W, H, FPS = 1080, 1920, 30
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")
F_H = os.path.join(FD, "Lalezar-Regular.ttf"); F_S = os.path.join(FD, "Tajawal-ExtraBold.ttf"); F_N = os.path.join(FD, "Oswald.ttf")
THEMES = {"blueprint": dict(bg=(14, 40, 92), bg2=(8, 22, 58), grid=(70, 120, 200), ink=(225, 238, 255), tint=(150, 200, 255)),
          "sunset": dict(bg=(220, 110, 60), bg2=(60, 20, 50), grid=(255, 190, 140), ink=(255, 246, 235), tint=None),
          "museum": dict(bg=(232, 226, 214), bg2=(196, 188, 172), grid=(160, 150, 135), ink=(40, 34, 28), tint=None)}
TH = dict(THEMES[C.get("theme", "blueprint")], **{k: (tuple(v) if v else None) for k, v in C.get("theme_colors", {}).items()}); ACC = tuple(C.get("accent", [255, 196, 40])); UNIT = C.get("unit", "م")
HOLD, MOVE, END = C.get("hold", 1.2), C.get("move", 0.7), C.get("end", 2.5)
GROUND = H * 0.80; TOPY = H * 0.30                 # the tallest item reaches TOPY when the camera is pulled back
ease = lambda x: (lambda p: p * p * (3 - 2 * p))(max(0.0, min(1.0, x)))

def font(p, s): return ImageFont.truetype(p, s)
def text(s, f, col):
    b = f.getbbox(s); im = Image.new("RGBA", (b[2] - b[0] + 24, b[3] - b[1] + 24), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12 - b[0], 12 - b[1]), s, font=f, fill=col); return im
def pill(lines, bg, fg):
    ims = [text(s, f, c) for s, f, c in lines]; w = max(i.width for i in ims) + 40; h = sum(i.height for i in ims) + 16
    p = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(p); d.rounded_rectangle((0, 0, w - 1, h - 1), 14, fill=bg, outline=fg[:3] + (120,), width=2)
    y = 8
    for i in ims: p.alpha_composite(i, ((w - i.width) // 2, y)); y += i.height
    return p
def fmt(v): return f"{v:,.2f}".rstrip("0").rstrip(".") if v != int(v) else f"{int(v):,}"

def load_item(it):
    p = os.path.join(D, it["img"]); im = Image.open(p).convert("RGBA")
    if im.getextrema()[3][0] >= 250:                      # opaque photo → cut it out
        from rembg import remove, new_session
        im = remove(im.convert("RGB"), session=new_session("isnet-general-use"))
    bb = im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox(); im = im.crop(bb)
    if TH["tint"]:                                        # blueprint look: cyan duotone + bright edges
        g = np.asarray(im.convert("L")).astype(np.float32) / 255
        t = np.array(TH["tint"], np.float32); rgb = (np.array(TH["bg"], np.float32) * (1 - g[..., None]) * 0.6 + t * g[..., None] * 1.15).clip(0, 255)
        edge = np.asarray(im.convert("L").filter(ImageFilter.FIND_EDGES)).astype(np.float32)[..., None] / 255
        rgb = (rgb + edge * 180).clip(0, 255); im = Image.fromarray(np.dstack([rgb.astype(np.uint8), np.asarray(im.getchannel("A"))]))
    return im
items = C["items"]
if C.get("sort", True): items = sorted(items, key=lambda i: i["value"])
IMGS = [load_item(i) for i in items]
if C.get("human", 0):
    hp = C.get("human_img")
    if hp: hum = load_item({"img": hp})
    else:                                                 # simple standing figure silhouette
        hum = Image.new("RGBA", (120, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(hum); col = TH["ink"] + (255,)
        d.ellipse((38, 0, 82, 46), fill=col); d.rounded_rectangle((30, 52, 90, 230), 22, fill=col)
        d.rounded_rectangle((32, 220, 56, 400), 10, fill=col); d.rounded_rectangle((64, 220, 88, 400), 10, fill=col)
        d.rounded_rectangle((12, 60, 30, 210), 9, fill=col); d.rounded_rectangle((90, 60, 108, 210), 9, fill=col)
    items = [{"name": "أنت", "value": C["human"], "human": True}] + items; IMGS = [hum] + IMGS
N = len(items); VMAX = max(i["value"] for i in items)
# world layout (pixels at zoom 1 = "full" scale where the tallest fits TOPY..GROUND)
PPU = (GROUND - TOPY) / VMAX
ws = [IMGS[i].width * (items[i]["value"] * PPU) / IMGS[i].height for i in range(N)]
xs = []; x = 0
for i in range(N):
    x -= (ws[i - 1] / 2 if i else 0) + ws[i] / 2 + max(140, 0.6 * max(ws[i], ws[i - 1] if i else 0)); xs.append(x)
xs = [v - xs[0] for v in xs]                              # item 0 at x=0, the rest to the LEFT (Arabic reading order)
SPAN = (max(xs) + ws[0] / 2) - (min(xs) - ws[-1] / 2)

def cam(t):
    """camera = (centre_x in world px, zoom). Step i: frame item i so it fills ~55% of the height; end: everything."""
    seg = HOLD + MOVE; k = min(N - 1, int(t // seg)); lt = t - k * seg
    def z_for(i): return min(600.0, max(1.0, (GROUND - TOPY) * 0.95 / max(1, items[i]["value"] * PPU) * 0.75))
    if t >= N * seg - MOVE:                               # pull back to the whole line-up
        q = ease((t - (N * seg - MOVE)) / 1.0); zall = min(1.0, (W - 80) / SPAN)
        cx_all = (max(xs) + ws[0] / 2 + min(xs) - ws[-1] / 2) / 2
        return xs[-1] + (cx_all - xs[-1]) * q, z_for(N - 1) + (zall - z_for(N - 1)) * q
    q = ease((lt - HOLD) / MOVE) if lt > HOLD and k < N - 1 else 0
    a, b = k, min(N - 1, k + 1)
    return xs[a] + (xs[b] - xs[a]) * q, math.exp(math.log(z_for(a)) + (math.log(z_for(b)) - math.log(z_for(a))) * q)

yy, xx = np.mgrid[0:H, 0:W]
BG = Image.fromarray((np.array(TH["bg"], np.float32) * (1 - yy[..., None] / H) + np.array(TH["bg2"], np.float32) * (yy[..., None] / H)).astype(np.uint8))
HEAD = None
def header(scale_n):
    p = Image.new("RGBA", (W - 60, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.rounded_rectangle((0, 0, p.width - 1, p.height - 1), 18, fill=TH["bg2"] + (215,), outline=TH["ink"] + (90,), width=2)
    t1 = text(C.get("title", ""), font(F_H, 78), TH["ink"] + (255,)); p.alpha_composite(t1, (p.width - t1.width - 24, 20))
    if C.get("sub"): t2 = text(C["sub"], font(F_S, 32), TH["ink"] + (170,)); p.alpha_composite(t2, (p.width - t2.width - 26, 118))
    if not C.get("scale", True): return p
    d.line((250, 26, 250, 164), fill=TH["ink"] + (70,), width=2)
    s1 = text("المقياس", font(F_S, 28), TH["ink"] + (160,)); p.alpha_composite(s1, (125 - s1.width // 2, 30))
    s2 = text(f"1:{scale_n:,}", font(F_N, 54), ACC + (255,)); p.alpha_composite(s2, (125 - s2.width // 2, 76))
    return p

def frame(t):
    cx, z = cam(t); c = BG.copy().convert("RGBA"); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    gs = 90 * z if 90 * z > 40 else 90 * z * 4                               # grid follows the camera
    ox = (W / 2 - cx * z) % gs
    for gx in np.arange(ox - gs, W + gs, gs): d.line((gx, 0, gx, H), fill=TH["grid"] + (40,), width=1)
    for gy in np.arange(GROUND % gs, H, gs): d.line((0, gy, W, gy), fill=TH["grid"] + (40,), width=1)
    d.line((0, GROUND, W, GROUND), fill=TH["ink"] + (200,), width=3)
    vis_max = (GROUND - 330) / (PPU * z)                                     # metre ticks on the left edge
    stp = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000][min(9, max(0, int(np.searchsorted([1, 2, 5, 10, 20, 50, 100, 200, 500, 1000], vis_max / 5))))]
    ft = font(F_N, 26)
    for v in np.arange(stp, vis_max, stp):
        y = GROUND - v * PPU * z; d.line((20, y, 44, y), fill=TH["ink"] + (150,), width=2); d.text((50, y - 16), f"{fmt(v)}", font=ft, fill=TH["ink"] + (150,))
    c.alpha_composite(lay)
    seg = HOLD + MOVE
    for i in range(N):
        sx = W / 2 + (xs[i] - cx) * z; hpx = items[i]["value"] * PPU * z; wpx = ws[i] * z
        if sx + wpx / 2 < -50 or sx - wpx / 2 > W + 50 or hpx < 2: continue
        x0, y0, x1, y1 = sx - wpx / 2, GROUND - hpx, sx + wpx / 2, GROUND          # crop to the visible part before scaling
        vx0, vy0, vx1, vy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if vx1 - vx0 < 1 or vy1 - vy0 < 1: continue
        src = IMGS[i]; fx, fy = src.width / wpx, src.height / hpx
        box = ((vx0 - x0) * fx, (vy0 - y0) * fy, max((vx0 - x0) * fx + 1, (vx1 - x0) * fx), max((vy0 - y0) * fy + 1, (vy1 - y0) * fy))
        im = src.resize((max(1, int(vx1 - vx0)), max(1, int(vy1 - vy0))), Image.LANCZOS, box=box)
        c.alpha_composite(im, (int(vx0), int(vy0)))
        # label: pops when the camera reaches the item, stays after
        ta = i * seg; la = ease((t - ta) / 0.3) if t >= ta else 0
        if la > 0 and GROUND - hpx > 260:
            lb = cache_lbl(i)
            gap_px = min([abs(xs[i] - xs[j]) * z for j in (i - 1, i + 1) if 0 <= j < N] or [W])
            ls = max(0.5, min(1.0, gap_px * 0.95 / lb.width))
            if ls < 1: lb = lb.resize((int(lb.width * ls), int(lb.height * ls)), Image.LANCZOS)
            ly = GROUND - hpx - 40 - lb.height / 2 - 30 * (1 - la)
            dl = ImageDraw.Draw(c); dl.line((sx, GROUND - hpx - 8, sx, ly + lb.height / 2), fill=ACC + (int(220 * la),), width=3)
            l2 = lb.copy(); l2.putalpha(l2.getchannel("A").point(lambda v: int(v * la))); c.alpha_composite(l2, (int(sx - lb.width / 2), int(ly - lb.height / 2)))
    scale_n = max(1, int(round(1 / (PPU * z) / 0.00026, -1)))       # metres per screen pixel / 0.26 mm phone pixel
    c.alpha_composite(header(scale_n), (30, 110))
    return c.convert("RGB")
_lbl = {}
def cache_lbl(i):
    if i not in _lbl:
        it = items[i]; lines = [(it["name"], font(F_S, 40), TH["ink"] + (255,)), (f"{fmt(it['value'])} {UNIT}", font(F_H, 64), ACC + (255,))]
        if it.get("place"): lines.append((it["place"], font(F_S, 28), TH["ink"] + (160,)))
        _lbl[i] = pill(lines, TH["bg2"] + (225,), TH["ink"] + (255,))
    return _lbl[i]

DUR = N * (HOLD + MOVE) - MOVE + END
if PREV:
    for t in PREV: frame(t).save(f"{OUT}_{t:.2f}.png")
    print("preview", DUR); sys.exit()
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{DUR:.2f}", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-shortest", OUT], stdin=subprocess.PIPE)
for f in range(int(DUR * FPS)): ff.stdin.write(np.asarray(frame(f / FPS)).tobytes())
ff.stdin.close(); ff.wait(); print("ok", OUT, f"{DUR:.2f}s")
