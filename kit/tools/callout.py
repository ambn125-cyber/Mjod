#!/usr/bin/env python3
"""35 «خط من الزجاجة»: a glowing line grows out of the product itself, curves up to a frosted name pill in the product's
colour, then a big gradient price rises digit by digit under it. The dot stays glued to the product (optical flow).
  python3 -I kit/tools/callout.py in.mp4 out.mp4 fonts_dir cfg.json [t,t,..]      (times = preview PNGs only)
cfg {"items":[{"t0","t1", "x","y" (point on the product at t0), "name","tn" (name time), "price","tp", "unit":"ريال",
     "a":[light rgb], "b":[deep rgb], "py":pill y, "cy":price y, "size":230, "side":"r|l", "reach":940}],
 "caps":[{"t0","t1","top":small line in the same pill,"tt","big":"خصوم~ات" (~ = where the kashida stretches),"tb","a","b","y","size"}],
 "whip":[t,..] zoom-blur on shot cuts}"""
import json, math, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

src, out, FD, cfg = sys.argv[1:5]
PRE = [float(v) for v in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
CFG = json.load(open(cfg)); ITEMS = CFG["items"]; CAPS = CFG.get("caps", []); WHIP = CFG.get("whip", [])
W, H, FPS = 1080, 1920, 30
clamp = lambda v: max(0.0, min(1.0, v))
eo = lambda p: 1 - (1 - clamp(p)) ** 3
back = lambda p: 1 + 2.2 * (clamp(p) - 1) ** 3 + 1.2 * (clamp(p) - 1) ** 2
F = lambda n, s: ImageFont.truetype(f"{FD}/{n}", s)


def tmask(txt, f, pad=30):
    b = ImageDraw.Draw(Image.new("L", (8, 8))).textbbox((0, 0), txt, font=f)
    m = Image.new("L", (b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad), 0)
    ImageDraw.Draw(m).text((pad - b[0], pad - b[1]), txt, font=f, fill=255)
    return m


def fat(txt, f, a, b, stroke=9, sweep=None):
    """gradient a→b text, white outline, thin dark rim, soft shadow"""
    m = tmask(txt, f, stroke + 24)
    ol = m.filter(ImageFilter.MaxFilter(stroke * 2 + 1)).filter(ImageFilter.GaussianBlur(0.8))
    rim = m.filter(ImageFilter.MaxFilter(stroke * 2 + 5)).filter(ImageFilter.GaussianBlur(1))
    sh = ol.filter(ImageFilter.GaussianBlur(11)).point(lambda v: v * 165 // 255)
    o = Image.new("RGBA", m.size, (0, 0, 0, 0))
    for mk, c, dy in ((sh, (10, 6, 4), 9), (rim, (45, 28, 20), 0), (ol, (255, 255, 255), 0)):
        l = Image.new("RGBA", m.size, c + (0,)); l.putalpha(mk); o.alpha_composite(l, (0, dy)) if not dy else o.alpha_composite(l.crop((0, 0, m.width, m.height - dy)), (0, dy))
    g = np.linspace(0, 1, m.height)[:, None, None]; g = np.clip((g - 0.22) / 0.56, 0, 1)
    arr = np.broadcast_to(np.array(a)[None, None] * (1 - g) + np.array(b)[None, None] * g, (m.height, m.width, 3)).astype(np.uint8)
    l = Image.fromarray(arr.copy(), "RGB").convert("RGBA"); l.putalpha(m); o.alpha_composite(l)
    return o


def shine(sp, m_alpha, p):
    """one diagonal light sweep over a sprite"""
    a = np.asarray(sp).astype(np.float32); h, w = a.shape[:2]
    x = np.arange(w)[None, :] + np.arange(h)[:, None] * 0.35
    k = np.exp(-((x - (-0.2 + 1.7 * p) * w) / (0.07 * w)) ** 2)[..., None] * 0.85
    a[..., :3] = a[..., :3] * (1 - k) + 255 * k
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def put(c, sp, cx, cy, al=1.0, sc=1.0):
    if al <= 0.01 or sc <= 0.02: return
    if abs(sc - 1) > 0.004: sp = sp.resize((max(1, int(sp.width * sc)), max(1, int(sp.height * sc))), Image.LANCZOS)
    if al < 0.99: sp = sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * al)))
    x, y = int(round(cx - sp.width / 2)), int(round(cy - sp.height / 2))
    t = Image.new("RGBA", c.size, (0, 0, 0, 0)); t.paste(sp, (x, y)); c.alpha_composite(t)


def build(e):
    a, b = e["a"], e["b"]; s = e.get("size", 230)
    nm = tmask(e["name"], F("Tajawal-ExtraBold.ttf", e.get("nsize", 76)), 4)
    if nm.width > 660: nm = nm.resize((660, int(nm.height * 660 / nm.width)), Image.LANCZOS)
    e["nm"] = nm; e["pw"], e["ph"] = nm.width + 96, max(nm.height + 52, 124)
    e["dig"] = [fat(ch, F("Lalezar-Regular.ttf", s), a, b) for ch in e["price"]]
    f = F("Lalezar-Regular.ttf", s); e["adv"] = [f.getlength(ch) for ch in e["price"]]
    e["un"] = fat(e.get("unit", "ريال"), F("Lalezar-Regular.ttf", int(s * 0.42)), a, b, 6)


def bez(p0, p1, p2, p3, n=90):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 3 * np.array(p0) + 3 * (1 - t) ** 2 * t * np.array(p1) + 3 * (1 - t) * t ** 2 * np.array(p2) + t ** 3 * np.array(p3)


def draw(im, e, t, pt):
    if "dig" not in e: build(e)
    a, b = tuple(e["a"]), tuple(e["b"]); c = im.convert("RGBA")
    out_ = clamp((e["t1"] - t) / 0.2); s = 1 if e.get("side", "r") == "r" else -1
    pw, ph, py = e["pw"], e["ph"], e["py"]; ex = 540 + s * (pw / 2)
    # --- line
    L = eo((t - e["t0"]) / max(0.25, e["tn"] - e["t0"])) if t < e["tn"] else 1.0
    reach = e.get("reach", 940); reach = max(reach, ex + 60) if s > 0 else min(1080 - reach, ex - 60)
    P = bez(pt, (reach + s * 30, pt[1] - 10), (reach + s * 40, py + 10), (ex, py)); n = max(2, int(len(P) * L)); P = P[:n]
    S = 2; x0, y0 = int(max(0, P[:, 0].min() - 50)), int(max(0, P[:, 1].min() - 50)); x1, y1 = int(min(W, P[:, 0].max() + 50)), int(min(H, P[:, 1].max() + 50))
    m = Image.new("L", ((x1 - x0) * S, (y1 - y0) * S), 0); d = ImageDraw.Draw(m); q = [((x - x0) * S, (y - y0) * S) for x, y in P]
    d.line(q, fill=255, width=7 * S, joint="curve")
    m = m.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    for mk, col in ((m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(7)).point(lambda v: min(255, int(v * 0.9 * out_))), (25, 14, 8)),
                    (m.filter(ImageFilter.MaxFilter(5)).point(lambda v: int(v * out_)), b), (m.filter(ImageFilter.GaussianBlur(0.4)).point(lambda v: int(v * out_)), (255, 255, 255))):
        l = Image.new("RGBA", m.size, col + (0,)); l.putalpha(mk); c.alpha_composite(l, (x0, y0))
    # travelling light on the line, then the dot on the product
    r0 = max(3, 15 * back((t - e["t0"]) / 0.3)); D = Image.new("RGBA", (200, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(D)
    ph_ = ((t - e["t0"]) % 1.1) / 1.1; rr = 18 + 44 * ph_
    d.ellipse((100 - rr, 100 - rr, 100 + rr, 100 + rr), outline=(255, 255, 255, int(210 * (1 - ph_) * out_)), width=4)
    d.ellipse((100 - r0 - 5, 100 - r0 - 5, 100 + r0 + 5, 100 + r0 + 5), fill=(255, 255, 255, int(255 * out_)))
    d.ellipse((100 - r0 + 2, 100 - r0 + 2, 100 + r0 - 2, 100 + r0 - 2), fill=b + (int(255 * out_),))
    put(c, D, pt[0], pt[1])
    # --- name pill: opens from the line's end
    p = eo((t - e["tn"] + 0.05) / 0.32)
    if p > 0.02:
        w = max(ph, int(pw * p)); bx0 = int(ex - w) if s > 0 else int(ex); by0 = int(py - ph / 2); box = (bx0, by0, bx0 + w, by0 + ph)
        bg = c.crop(box).filter(ImageFilter.GaussianBlur(14)); tint = Image.new("RGBA", bg.size, tuple(int(v * 0.42) for v in b) + (255,))
        bg = Image.blend(bg, tint, 0.78); mk = Image.new("L", (w * 2, ph * 2), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, w * 2 - 1, ph * 2 - 1), ph, fill=255)
        mk = mk.resize((w, ph), Image.LANCZOS)
        sh = Image.new("L", (w + 60, ph + 60), 0); sh.paste(mk, (30, 38)); sh = sh.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * 0.45 * out_))
        sl = Image.new("RGBA", sh.size, (0, 0, 0, 0)); sl.putalpha(sh); put(c, sl, bx0 + w / 2, py)
        bd = Image.new("RGBA", (w * 2, ph * 2), (0, 0, 0, 0)); ImageDraw.Draw(bd).rounded_rectangle((2, 2, w * 2 - 3, ph * 2 - 3), ph - 2, outline=a + (255,), width=6)
        bg.alpha_composite(bd.resize((w, ph), Image.LANCZOS)); bg.putalpha(mk.point(lambda v: int(v * out_)))
        ta = eo((t - e["tn"] - 0.1) / 0.25)
        if ta > 0:
            nm = e["nm"]; tl = Image.new("RGBA", (w, ph), (255, 255, 255, 0)); al = Image.new("L", (w, ph), 0)
            al.paste(nm.point(lambda v: int(v * ta)), ((w - nm.width) // 2, (ph - nm.height) // 2 + int(14 * (1 - ta)))); tl.putalpha(al)
            keep = bg.getchannel("A"); bg.alpha_composite(tl); bg.putalpha(keep)
        t2 = Image.new("RGBA", c.size, (0, 0, 0, 0)); t2.paste(bg, box[:2]); c.alpha_composite(t2)
    # --- price: digits rise one by one, unit follows, one light sweep
    if t >= e["tp"]:
        tot = sum(e["adv"]); uw = e["un"].width - 60; gap = 22; full = tot + gap + uw
        x = 540 + full / 2 - tot; k = t - e["tp"]; cy = e["cy"]
        for i, (dg, ad) in enumerate(zip(e["dig"], e["adv"])):
            q_ = (k - i * 0.07) / 0.3
            if q_ > 0:
                sp = dg; g = (k - 0.55 - i * 0.05) / 0.45
                if 0 < g < 1: sp = shine(dg, None, g)
                put(c, sp, x + ad / 2, cy + 90 * (1 - eo(q_)), clamp(q_ * 2.2) * out_, (0.6 + 0.4 * back(q_)) * (0.9 + 0.1 * out_))
            x += ad
        q_ = (k - 0.28) / 0.3
        if q_ > 0: put(c, e["un"], 540 - full / 2 + uw / 2, cy + e.get("size", 230) * 0.1, clamp(q_ * 2) * out_, 0.7 + 0.3 * back(q_))
    return c.convert("RGB")


def caption(im, e, t):
    """small line in a tinted pill + big gradient keyword whose kashida pulls out as it lands"""
    c = im.convert("RGBA"); a, b = tuple(e["a"]), tuple(e["b"]); y = e.get("y", 430); s = e.get("size", 190)
    al = clamp((e["t1"] - t) / 0.18) if not e.get("hold") else 1.0
    if e.get("top"):
        if "tp_" not in e:
            nm = tmask(e["top"], F("Tajawal-ExtraBold.ttf", 66), 4); w, h = nm.width + 84, max(nm.height + 44, 108)
            mk = Image.new("L", (w * 2, h * 2), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), h, fill=255); mk = mk.resize((w, h), Image.LANCZOS)
            bg = Image.new("RGBA", (w, h), tuple(int(v * 0.42) for v in b) + (255,)); bd = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
            ImageDraw.Draw(bd).rounded_rectangle((2, 2, w * 2 - 3, h * 2 - 3), h - 2, outline=a + (255,), width=6); bg.alpha_composite(bd.resize((w, h), Image.LANCZOS))
            tl = Image.new("RGBA", (w, h), (255, 255, 255, 0)); ta = Image.new("L", (w, h), 0); ta.paste(nm, ((w - nm.width) // 2, (h - nm.height) // 2)); tl.putalpha(ta); bg.alpha_composite(tl)
            bg.putalpha(mk.point(lambda v: int(v * 0.9))); e["tp_"] = bg
        p = (t - e["tt"]) / 0.3
        if p > 0: put(c, e["tp_"], 540, y + 26 * (1 - eo(p)), clamp(p * 2) * al, 0.8 + 0.2 * back(p))
    p = (t - e["tb"]) / 0.32
    if p > 0:
        if "bg_" not in e:
            n = e.get("n", 3); f = F("Lalezar-Regular.ttf", s); mx = [k for k in range(0, n + 1)]
            e["bg_"] = [fat(e["big"].replace("~", "ـ" * k), f, a, b, 8) for k in mx]
            sc = min(1, 960 / e["bg_"][-1].width); e["bg_"] = [q.resize((int(q.width * sc), int(q.height * sc)), Image.LANCZOS) if sc < 1 else q for q in e["bg_"]]
        k = clamp((t - e["tb"] - 0.05) / 0.3) * (len(e["bg_"]) - 1); sp = e["bg_"][int(k)]; nx = e["bg_"][min(int(k) + 1, len(e["bg_"]) - 1)]
        wd = sp.width + (nx.width - sp.width) * (k - int(k))
        if wd - sp.width > 1: sp = sp.resize((int(wd), sp.height), Image.LANCZOS)
        g = (t - e["tb"] - 0.6) / 0.6
        if 0 < g < 1: sp = shine(sp, None, g)
        put(c, sp, 540, y + (e.get("dy", 165) if e.get("top") else 0) + 60 * (1 - eo(p)), clamp(p * 2.2) * al, 0.7 + 0.3 * back(p))
    return c.convert("RGB")


def whip(fr, t):
    for w in WHIP:
        d = abs(t + 0.5 / FPS - w)
        if d < 0.13:
            k = 0.30 * (1 - d / 0.13); acc = np.zeros(fr.shape, np.float32); N = 24
            for i in range(N):
                M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1 + k * (i + 1) / N); acc += cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR)
            return (acc / N).astype(np.uint8)
    return fr


cap = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-r", str(FPS), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = None if PRE else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a?",
                                         "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p", "-c:a", "copy", out], stdin=subprocess.PIPE)
want = {round(t * FPS) for t in PRE} if PRE else set(); n = 0
while True:
    raw = cap.stdout.read(W * H * 3)
    if len(raw) < W * H * 3: break
    t = n / FPS; fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
    for e in ITEMS:
        if e["t0"] <= t < e["t1"]:
            g = cv2.cvtColor(cv2.resize(fr, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
            if "g" not in e:
                e["pt"] = np.array([e["x"], e["y"]], float)
                mk = np.zeros_like(g); r = e.get("r", 130) // 2; cv2.circle(mk, (int(e.get("tx", e["x"])) // 2, int(e.get("ty", e["y"])) // 2), r, 255, -1)
                e["f"] = cv2.goodFeaturesToTrack(g, 60, 0.02, 6, mask=mk)
            else:   # median flow of a cloud of points on the product = steady glue
                nx, ok, _ = cv2.calcOpticalFlowPyrLK(e["g"], g, e["f"], None, winSize=(31, 31), maxLevel=3); ok = ok[:, 0] == 1
                mv = (nx - e["f"])[ok][:, 0]; md = np.median(mv, 0); e["pt"] += md * 2
                good = ok.copy(); good[ok] = np.abs(mv - md).max(1) < 2.5; e["f"] = nx[good] if good.sum() > 8 else nx[ok]
            e["g"] = g
            if not PRE or n in want: fr = np.asarray(draw(Image.fromarray(fr), e, t, tuple(e["pt"])))
    need = not PRE or n in want
    if need: fr = whip(fr, t)
    if need:
        for e in CAPS:
            if e["t0"] <= t < e["t1"]: fr = np.asarray(caption(Image.fromarray(fr), e, t))
    if n in want: Image.fromarray(fr).save(f"{out}_{t:.1f}.png")
    if enc: enc.stdin.write(fr.tobytes())
    n += 1
    if PRE and n > max(want): break
cap.kill() if PRE else cap.wait()
if enc: enc.stdin.close(); enc.wait()
print("done", n)
