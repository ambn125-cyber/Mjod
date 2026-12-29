#!/usr/bin/env python3
"""36 «حبة كاش حبة بلاش»: the product splits in two on screen when he says «ببلاش» — the free copy slides out of the paid one
(ghost trail, squash, white die-cut edge) and a red starburst «ببلاش» lands on it. Offer words in the client's poster colours.
  python3 -I kit/tools/clone_free.py in.mp4 out.mp4 fonts_dir cfg.json [t,t,..]     (times = preview PNGs only)
cfg {"col":{"name":[[top rgb],[bottom rgb],[outline rgb],[rim rgb]]},
 "text":[{"t0","t1","lines":[{"y","runs":[[word,colour,size,t],..]}]}]      runs laid right→left on one straight line; line "x","max" = centre / max width
 "clone":[{"png","t0","t1","from":[x,y,w],"to":[x,y,w],"tb":burst time,"burst":"ببلاش","bs":190,"bx","by" offset}]   out of his hands
 "pair":[{"png","part":"whole|half|quarter","t0","tc" copy time,"tb" burst time,"t1","xr","xl","y","w","plus":1}]
 "whip":[t,..]}   env PART="a,b" = render only a–b s without audio (run parts side by side, concat, mux the audio)"""
import json, math, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

src, out, FD, cfg = sys.argv[1:5]
PART = [float(v) for v in os.environ["PART"].split(",")] if os.environ.get("PART") else None
PRE = [float(v) for v in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
C = json.load(open(cfg)); COL = C["col"]; WHIP = C.get("whip", [])
W, H, FPS = 1080, 1920, 30
clamp = lambda v: max(0.0, min(1.0, v))
eo = lambda p: 1 - (1 - clamp(p)) ** 3
back = lambda p: 1 + 2.4 * (clamp(p) - 1) ** 3 + 1.4 * (clamp(p) - 1) ** 2
_f = {}
def F(s, n="Lalezar-Regular.ttf"): return _f.setdefault((n, s), ImageFont.truetype(f"{FD}/{n}", s))
_w = {}


def word(txt, col, s):
    k = (txt, col, s)
    if k in _w: return _w[k]
    a, b, ol, rim = [tuple(v) for v in COL[col]]; f = F(s); st = max(4, s // 20); P = st * 2 + 26
    asc, desc = f.getmetrics(); w = int(f.getlength(txt)) + 2 * P; h = asc + desc + 2 * P; S = 2; f2 = F(s * S)
    m = Image.new("L", (w * S, h * S), 0); ImageDraw.Draw(m).text((P * S, P * S), txt, font=f2, fill=255)
    g = lambda r: (lambda q: q)(m.filter(ImageFilter.MaxFilter(2 * r + 1)))
    o1 = g(st * S // 2 * 2).resize((w, h), Image.LANCZOS); o2 = g(int(st * 1.75) * S // 2 * 2).resize((w, h), Image.LANCZOS); m = m.resize((w, h), Image.LANCZOS)
    o = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    def lay(mk, c, dy=0):
        l = Image.new("RGBA", (w, h), c + (0,)); q = Image.new("L", (w, h), 0); q.paste(mk, (0, dy)); l.putalpha(q); o.alpha_composite(l)
    lay(o2.filter(ImageFilter.GaussianBlur(9)).point(lambda v: v * 150 // 255), (8, 5, 4), 8)
    lay(o2, rim, max(3, s // 32)); lay(o2, rim); lay(o1, ol)
    y = np.clip((np.arange(h) - P - asc * 0.30) / (asc * 0.75), 0, 1)[:, None, None]
    arr = np.broadcast_to(np.array(a) * (1 - y) + np.array(b) * y, (h, w, 3)).astype(np.uint8)
    l = Image.fromarray(arr.copy()).convert("RGBA"); l.putalpha(m); o.alpha_composite(l)
    _w[k] = (o, f.getlength(txt), P, asc); return _w[k]


def put(c, sp, cx, cy, al=1.0, sx=1.0, sy=None):
    sy = sx if sy is None else sy
    if al <= 0.01 or sx <= 0.02 or sy <= 0.02: return
    if abs(sx - 1) > 0.003 or abs(sy - 1) > 0.003: sp = sp.resize((max(1, int(sp.width * sx)), max(1, int(sp.height * sy))), Image.LANCZOS)
    if al < 0.99: sp = sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * al)))
    x, y = int(round(cx - sp.width / 2)), int(round(cy - sp.height / 2)); x0, y0 = max(0, x), max(0, y)
    q = sp.crop((x0 - x, y0 - y, min(sp.width, W - x), min(sp.height, H - y)))
    if q.width > 0 and q.height > 0: c.alpha_composite(q, (x0, y0))


def text(c, e, t):
    al = 1.0 if e.get("hold") else clamp((e["t1"] - t) / 0.12)
    for ln in e["lines"]:
        R = [(word(w, col, s), s, tt) for w, col, s, tt in ln["runs"]]; gap = max(r[1] for r in R) * 0.24
        tot = sum(r[0][1] for r in R) + gap * (len(R) - 1); k = min(1, ln.get("max", 960) / tot); x = ln.get("x", 540) + tot * k / 2
        for (sp, adv, P, asc), s, tt in R:     # one shared baseline per line
            cx = x - adv * k / 2; x -= (adv + gap) * k; p = (t - tt) / 0.26
            if p > 0: put(c, sp, cx, ln["y"] + 34 * (1 - eo(p)), clamp(p * 2.5) * al, k * (0.72 + 0.28 * back(p)))


_im = {}
def cut(png, w, part="whole"):
    k = (png, w, part)
    if k in _im: return _im[k]
    im = Image.open(png).convert("RGBA"); a = np.asarray(im).copy(); h_, w_ = a.shape[:2]
    if part != "whole": a[:, : int(w_ * 0.485)] = 0
    if part == "quarter": a[int(h_ * 0.52):] = 0
    im = Image.fromarray(a).resize((w, int(h_ * w / w_)), Image.LANCZOS); im = im.crop(im.getbbox()); P = 34
    b = Image.new("RGBA", (im.width + 2 * P, im.height + 2 * P), (0, 0, 0, 0)); m = Image.new("L", b.size, 0); m.paste(im.getchannel("A"), (P, P))
    e = m.point(lambda v: 255 if v > 90 else 0).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1.6)).point(lambda v: min(255, int(v * 1.35)))
    sh = e.filter(ImageFilter.GaussianBlur(12)).point(lambda v: v * 150 // 255); s = Image.new("RGBA", b.size, (0, 0, 0, 0)); q = Image.new("L", b.size, 0); q.paste(sh, (0, 10)); s.putalpha(q); b.alpha_composite(s)
    l = Image.new("RGBA", b.size, (255, 255, 255, 0)); l.putalpha(e); b.alpha_composite(l); t = Image.new("RGBA", b.size, (0, 0, 0, 0)); t.paste(im, (P, P)); b.alpha_composite(t)
    _im[k] = b; return b


_b = {}
def burst(txt, s):
    if (txt, s) in _b: return _b[(txt, s)]
    wd = word(txt, "burst", int(s * 0.40))[0]; w, h = int(s * 1.42), s; S = 3; o = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(o); n = 18
    def star(k, c): d.polygon([(w * S / 2 + math.cos(i * math.pi / n) * w * S / 2 * k * (1 if i % 2 else 0.84), h * S / 2 + math.sin(i * math.pi / n) * h * S / 2 * k * (1 if i % 2 else 0.80)) for i in range(2 * n)], fill=c)
    star(1.0, (40, 16, 12, 255)); star(0.96, (255, 255, 255, 255)); star(0.88, (222, 28, 34, 255)); o = o.resize((w, h), Image.LANCZOS)
    box = wd.crop(wd.getbbox()); k = min(1, w * 0.80 / box.width)
    if k < 1: box = box.resize((int(box.width * k), int(box.height * k)), Image.LANCZOS)
    o.alpha_composite(box, ((w - box.width) // 2, (h - box.height) // 2 + 4)); _b[(txt, s)] = o; return o


def fly(c, sp, a, b, t, t0, al, w1):
    """the copy leaves a, trails ghosts, lands on b with a squash"""
    D = 0.34; p = (t - t0) / D
    if p <= 0: return
    pos = lambda q: (a[0] + (b[0] - a[0]) * eo(q), a[1] + (b[1] - a[1]) * eo(q) - math.sin(math.pi * clamp(q)) * a[3], (a[2] + (b[2] - a[2]) * eo(q)) / w1)
    if p < 1.25:
        for g in (3, 2, 1):
            q = p - g * 0.16
            if q > 0: x, y, s = pos(q); put(c, sp, x, y, 0.16 * (4 - g) * al * clamp(1.6 - p), s)
    x, y, s = pos(p); z = (t - t0 - D * 0.8) / 0.35; k = 0.10 * math.sin(z * 2 * math.pi) * (1 - z) if 0 < z < 1 else 0
    fl = 3.0 * math.sin((t - t0) * 3.1) if p > 1 else 0
    put(c, sp, x, y + fl, al, s * (1 + k), s * (1 - k))


def stamp(c, txt, s, x, y, t, tb, al):
    p = (t - tb) / 0.2
    if p > 0 and s > 9: put(c, burst(txt, s), x, y, clamp(p * 3) * al, 1 + 0.75 * (1 - eo(p)) + (0.03 * math.sin((t - tb) * 7) if p > 1 else 0))


def clone(c, e, t):
    al = 1.0 if e.get("cut") else clamp((e["t1"] - t) / 0.12); a, b = e["from"], e["to"]; sp = cut(e["png"], b[2])
    d = t - e["t0"]
    if 0 <= d < 0.3:      # ring of light where it splits
        r = int(a[2] * (0.4 + 0.7 * eo(d / 0.3))); g = Image.new("L", (2 * r + 60, 2 * r + 60), 0); ImageDraw.Draw(g).ellipse((30, 30, 2 * r + 30, 2 * r + 30), outline=int(230 * (1 - d / 0.3)), width=14)
        l = Image.new("RGBA", g.size, (255, 225, 90, 0)); l.putalpha(g.filter(ImageFilter.GaussianBlur(5))); put(c, l, a[0], a[1])
    fly(c, sp, (a[0], a[1], a[2], 0), b, t, e["t0"], al, b[2])
    stamp(c, e.get("burst", "ببلاش"), e.get("bs", 200), b[0] + e.get("bx", -b[2] * 0.42), b[1] + e.get("by", -110), t, e["tb"], al)


def pair(c, e, t):
    al = clamp((e["t1"] - t) / 0.1); sp = cut(e["png"], e["w"], e.get("part", "whole")); y = e["y"]; p = (t - e["t0"]) / 0.24
    if t > e["tc"]: fly(c, sp, (e["xr"], y, e["w"], 46), (e["xl"], y, e["w"]), t, e["tc"], al, e["w"])
    if p > 0: put(c, sp, e["xr"], y + 2 * math.sin(t * 3), clamp(p * 3) * al, 0.6 + 0.4 * back(p))
    if e.get("plus", 1) and t > e["tc"] + 0.12: q = (t - e["tc"] - 0.12) / 0.2; put(c, word("+", "white", 150)[0], (e["xr"] + e["xl"]) / 2, y, clamp(q * 2) * al, 0.5 + 0.5 * back(q))
    stamp(c, "ببلاش", e.get("bs", 170), e["xl"] - e.get("bx", 105), y + e.get("by", -92), t, e["tb"], al)


def whip(fr, t):
    for w in WHIP:
        d = abs(t + 0.5 / FPS - w)
        if d < 0.12:
            k = 0.26 * (1 - d / 0.12); acc = np.zeros(fr.shape, np.float32); N = 20
            for i in range(N): acc += cv2.warpAffine(fr, cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1 + k * (i + 1) / N), (W, H), flags=cv2.INTER_LINEAR)
            return (acc / N).astype(np.uint8)
    return fr


EV = [(clone, e) for e in C.get("clone", [])] + [(pair, e) for e in C.get("pair", [])] + [(text, e) for e in C.get("text", [])]
cap = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-r", str(FPS), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = None if PRE else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", src, "-map", "0:v", *(["-an"] if PART else ["-map", "1:a?"]),
                                         "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p", "-c:a", "copy", out], stdin=subprocess.PIPE)
P0, P1 = [round(v * FPS) for v in PART] if PART else (0, 10 ** 9)
want = {round(t * FPS) for t in PRE} if PRE else set(); n = 0
while True:
    raw = cap.stdout.read(W * H * 3)
    if len(raw) < W * H * 3: break
    t = n / FPS
    if n >= P1: break
    if (not PRE and n >= P0) or n in want:
        fr = whip(np.frombuffer(raw, np.uint8).reshape(H, W, 3), t); on = [(f, e) for f, e in EV if e["t0"] <= t < e["t1"]]
        if on:
            im = Image.fromarray(fr).convert("RGBA")
            for f, e in on: f(im, e, t)
            fr = np.asarray(im.convert("RGB"))
        if PRE: Image.fromarray(fr).save(f"{out}_{t:.1f}.png")
        else: enc.stdin.write(fr.tobytes())
    n += 1
    if PRE and n > max(want): break
cap.kill() if PRE or PART else cap.wait()
if enc: enc.stdin.close(); enc.wait()
print("done", n)
