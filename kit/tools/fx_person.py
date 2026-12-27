"""Person-aware video effects learned from the «17 video effects» reel the user sent (Dec 2026).
Post pass over a (captioned or raw) 1080x1920 video; each effect runs in its own time window.
usage: python3 -I fx_person.py in.mp4 out.mp4 cfg.json [preview_times]     (fonts from kit/fonts next to this file)

cfg = {"fx": [ {"k": "<kind>", "t0": a, "t1": b, ...}, ... ]}
  behind     big text BEHIND the person («cover story» / «headline wall»): text, y=420, size=230, col=[r,g,b],
             font "lalezar"|"amiri"|"tajawal", glass=false (frosted 3D glass letters), sub="small line" (under, in front)
  sticker    «doodle boil»: white hand-drawn outline around the person that boils (re-jitters every 0.12 s)
             + doodles (heart / star / spark / swirl) at doodles=[[x,y,"heart"],..], col=[255,255,255]
  papercut   «paper cut»: room replaced by a paper collage (torn kraft + yellow scraps + grid), the person as a
             white-bordered sticker, ransom-note letters title=["ورق","قص"] falling in one by one
  vertigo    dolly zoom: the room zooms in (or out: amount<0) while the person stays the same size, amount=0.25
  window     «pull-back reveal»: the shot shrinks into a rounded app window on a backdrop bg=[r,g,b], scale=0.62,
             break=true lets the person's head pop out over the window frame («frame break»)
  chart      «chart grow»: glowing line chart draws across, pts=[[x,y],..] (0..1), col=[r,g,b], y0/y1 area
  zoomthru   «zoom-through cut»: punch fast into point cx,cy (0..1) and fade to black over the last 0.25 s
  orbit      «orbit»: PNG cards (imgs=[paths]) circle around the person, passing behind on the far side, w=230
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, OUT, CFG = sys.argv[1:4]
PREV = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
W, H = 1080, 1920
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")
FX = json.load(open(CFG))["fx"]
CFG_DIR = os.path.dirname(os.path.abspath(CFG))
fps = eval(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", SRC], capture_output=True, text=True).stdout.strip() or "30")
MASK_KINDS = {"behind", "sticker", "papercut", "vertigo", "window", "orbit"}
_ses = None


def person(im):
    global _ses
    if _ses is None:
        from rembg import new_session
        _ses = new_session("u2net_human_seg")
    from rembg import remove
    return remove(im, session=_ses, only_mask=True).filter(ImageFilter.GaussianBlur(1.2))


def ease(p):
    p = min(max(p, 0.0), 1.0); return 1 - (1 - p) ** 3


def font(kind, size):
    f = {"lalezar": "Lalezar-Regular.ttf", "amiri": "Amiri-Bold.ttf", "tajawal": "Tajawal-Black.ttf"}.get(kind, kind)
    return ImageFont.truetype(os.path.join(FONTS, f), size)


def text_mask(txt, f):
    d = "rtl" if any("\u0600" <= c <= "\u06ff" for c in txt) else "ltr"
    bb = f.getbbox(txt, direction=d); pad = 40
    m = Image.new("L", (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), 0)
    ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), txt, font=f, fill=255, direction=d)
    return m


def fit_mask(txt, kind, size, maxw=1000):
    m = text_mask(txt, font(kind, size))
    while m.width - 80 > maxw and size > 40:
        size = int(size * 0.92); m = text_mask(txt, font(kind, size))
    return m


_C = {}
def cache(key, make):
    if key not in _C: _C[key] = make()
    return _C[key]


def colour(m, col, shadow=150):
    out = Image.new("RGBA", m.size, (0, 0, 0, 0))
    s = Image.new("RGBA", m.size, (0, 0, 0, 255)); s.putalpha(m.filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * shadow // 255))
    out.alpha_composite(s, (0, 0))
    c = Image.new("RGBA", m.size, tuple(col) + (255,)); c.putalpha(m); out.alpha_composite(c)
    return out


def glass_text(m):
    """frosted 3D glass letters: light body, bright top rim, darker lower bevel, soft shadow"""
    a = np.asarray(m).astype(np.float32) / 255
    up = np.roll(a, 6, 0); dn = np.roll(a, -6, 0)
    rim = np.clip(a - up, 0, 1); bev = np.clip(a - dn, 0, 1)
    rgb = np.zeros(a.shape + (3,), np.float32) + 235
    rgb -= bev[..., None] * 110; rgb += rim[..., None] * 20
    alpha = np.clip(a * 0.55 + rim * 0.45 + bev * 0.3, 0, 1)
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8), "RGBA")
    out = Image.new("RGBA", m.size, (0, 0, 0, 0))
    s = Image.new("RGBA", m.size, (0, 0, 0, 255)); s.putalpha(m.filter(ImageFilter.GaussianBlur(16)).point(lambda v: v * 90 // 255))
    out.alpha_composite(s); out.alpha_composite(im)
    return out


def put(c, sp, cx, cy, a=1.0, s=1.0):
    if a <= 0: return
    if s != 1: sp = sp.resize((max(1, int(sp.width * s)), max(1, int(sp.height * s))), Image.BILINEAR)
    if a < 1: sp = sp.copy(); sp.putalpha(sp.split()[3].point(lambda v: int(v * a)))
    c.alpha_composite(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)))


def over_person(base, layer, pm):
    """layer drawn on base, then the person (pm mask) put back on top -> layer sits behind the person"""
    out = base.convert("RGBA"); out.alpha_composite(layer)
    return Image.composite(base, out.convert("RGB"), pm)


def doodle(kind, s, col, seed):
    rng = np.random.default_rng(seed)
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    j = lambda: rng.uniform(-s * 0.025, s * 0.025)
    w = max(4, s // 22); c = tuple(col) + (255,)
    if kind == "heart":
        pts = [((s / 2) + 16 * math.sin(t) ** 3 * s / 40 + j(), s / 2 - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * s / 40 + j()) for t in np.linspace(0, 2 * math.pi, 40)]
        d.line(pts, fill=c, width=w, joint="curve")
    elif kind == "star":
        pts = []
        for i in range(11):
            r = (s * 0.45 if i % 2 == 0 else s * 0.18); a = -math.pi / 2 + i * math.pi / 5
            pts.append((s / 2 + r * math.cos(a) + j(), s / 2 + r * math.sin(a) + j()))
        d.line(pts, fill=c, width=w, joint="curve")
    elif kind == "spark":
        for a in range(0, 360, 45):
            r0, r1 = s * 0.12, s * (0.45 if a % 90 == 0 else 0.3)
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            d.line([(s / 2 + r0 * ca + j(), s / 2 + r0 * sa + j()), (s / 2 + r1 * ca + j(), s / 2 + r1 * sa + j())], fill=c, width=w)
    else:  # swirl
        pts = [(s / 2 + (s * 0.42 * t / 12) * math.cos(t) + j(), s / 2 + (s * 0.42 * t / 12) * math.sin(t) + j()) for t in np.linspace(0, 12, 60)]
        d.line(pts, fill=c, width=w, joint="curve")
    return im


def outline_ring(pm, width, seed):
    """hand-drawn ring around the mask; seed changes the wobble (boil)"""
    rng = np.random.default_rng(seed)
    m = pm.point(lambda v: 255 if v > 110 else 0)
    big = m.filter(ImageFilter.MaxFilter(2 * width + 1))
    ring = np.asarray(big).astype(np.int16) - np.asarray(m.filter(ImageFilter.MaxFilter(2 * (width // 3) + 1))).astype(np.int16)
    ring = Image.fromarray(np.clip(ring, 0, 255).astype(np.uint8))
    dx, dy = rng.integers(-4, 5, 2)
    return ring.transform(ring.size, Image.AFFINE, (1, 0, dx, 0, 1, dy))


def paper_bg(seed=3):
    rng = np.random.default_rng(seed)
    bg = Image.new("RGB", (W, H), (238, 232, 218)); d = ImageDraw.Draw(bg)
    for x in range(0, W, 54): d.line([(x, 0), (x, H)], fill=(214, 222, 232), width=2)
    for y in range(0, H, 54): d.line([(0, y), (W, y)], fill=(214, 222, 232), width=2)
    def torn(box, col):
        x0, y0, x1, y1 = box; pts = []
        for i in range(24): pts.append((x0 + (x1 - x0) * i / 23, y0 + rng.uniform(-18, 18)))
        for i in range(24): pts.append((x1 - (x1 - x0) * i / 23, y1 + rng.uniform(-18, 18)))
        sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).polygon([(x + 8, y + 10) for x, y in pts], fill=90)
        bg.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(10)))
        ImageDraw.Draw(bg).polygon(pts, fill=col)
    torn((-40, 1150, 760, 1700), (196, 160, 110))
    torn((520, 820, 1140, 1350), (250, 222, 90))
    torn((-60, 300, 560, 640), (250, 246, 236))
    n = np.asarray(bg).astype(np.float32) + rng.normal(0, 6, (H, W, 1))
    return Image.fromarray(np.clip(n, 0, 255).astype(np.uint8))


RANSOM = [((30, 60, 160), (255, 255, 255)), ((250, 215, 40), (20, 20, 20)), ((20, 20, 20), (255, 255, 255)), ((255, 255, 255), (20, 20, 20)), ((215, 35, 45), (255, 255, 255))]


def ransom_tile(ch, i, size=150):
    bgc, fgc = RANSOM[i % len(RANSOM)]
    f = font("lalezar" if any("\u0600" <= c <= "\u06ff" for c in ch) else "Fraunces.ttf", size)
    m = text_mask(ch, f).crop(text_mask(ch, f).getbbox())
    pad = 22; t = Image.new("RGBA", (m.width + 2 * pad, m.height + 2 * pad), bgc + (255,))
    fg = Image.new("RGBA", m.size, fgc + (255,)); fg.putalpha(m); t.alpha_composite(fg, (pad, pad))
    t = t.rotate([-6, 4, -3, 7, -5][i % 5], expand=True, resample=Image.BICUBIC)
    out = Image.new("RGBA", (t.width + 20, t.height + 20), (0, 0, 0, 0))
    sh = Image.new("RGBA", t.size, (0, 0, 0, 255)); sh.putalpha(t.split()[3].point(lambda v: v * 110 // 255))
    out.alpha_composite(sh, (12, 14)); out = out.filter(ImageFilter.GaussianBlur(4)); out.alpha_composite(t, (4, 4))
    return out


def rounded(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    o = im.convert("RGBA"); o.putalpha(m); return o


def scaled_about(img, s, cx, cy):
    """zoom img by s about pixel (cx, cy), output same size"""
    return img.transform(img.size, Image.AFFINE, (1 / s, 0, cx - cx / s, 0, 1 / s, cy - cy / s), resample=Image.BILINEAR)


def apply(im, t, pm_get):
    for e in FX:
        if not (e["t0"] <= t < e["t1"]): continue
        k = e["k"]; dt = t - e["t0"]; dur = e["t1"] - e["t0"]
        fin = ease(dt / 0.35); fout = min(1.0, (e["t1"] - t) / 0.3)
        if k == "behind":
            kind = e.get("font", "lalezar"); size = e.get("size", 230); y = e.get("y", 420)
            m = cache(("bm", e["text"], kind, size), lambda: fit_mask(e["text"], kind, size))
            sp = cache(("b", e["text"], kind, size, e.get("glass", False)), lambda: glass_text(m) if e.get("glass") else colour(m, e.get("col", [255, 255, 255])))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            put(lay, sp, W / 2, y + 60 * (1 - fin), fin * fout, 1.12 - 0.12 * fin)
            im = over_person(im, lay, pm_get())
            if e.get("sub"):
                ss = cache(("bs", e["sub"]), lambda: colour(fit_mask(e["sub"], "tajawal", 62), (255, 255, 255), 220))
                c = im.convert("RGBA"); put(c, ss, W / 2, y + m.height / 2 + 20, ease((dt - 0.35) / 0.3) * fout); im = c.convert("RGB")
        elif k == "sticker":
            pm = pm_get(); seed = int(t / 0.12)
            ring = outline_ring(pm, e.get("width", 14), seed)
            c = im.convert("RGBA"); col = tuple(e.get("col", [255, 255, 255]))
            rl = Image.new("RGBA", (W, H), col + (0,)); rl.putalpha(ring.point(lambda v: int(v * fin * fout)))
            c.alpha_composite(rl)
            for i, (x, y, kd) in enumerate(e.get("doodles", [])):
                if dt < 0.15 * (i + 1): continue
                dd = doodle(kd, e.get("dsize", 170), col, seed * 7 + i)
                put(c, dd, x, y, fout, ease((dt - 0.15 * (i + 1)) / 0.25))
            im = c.convert("RGB")
        elif k == "papercut":
            pm = pm_get(); bg = cache("paper", paper_bg).copy().convert("RGBA")
            ring = pm.point(lambda v: 255 if v > 110 else 0).filter(ImageFilter.MaxFilter(25))
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 255)); sh.putalpha(ring.filter(ImageFilter.GaussianBlur(12)).point(lambda v: v * 120 // 255))
            bg.alpha_composite(sh, (10, 14))
            wl = Image.new("RGBA", (W, H), (255, 255, 255, 255)); wl.putalpha(ring); bg.alpha_composite(wl)
            bg = Image.composite(im, bg.convert("RGB"), pm.point(lambda v: 255 if v > 110 else int(v * 0.6)))
            c = bg.convert("RGBA"); x = W - 80
            for wi, word in enumerate(e.get("title", [])):
                parts = [word] if any("\u0600" <= c <= "\u06ff" for c in word) else list(word)   # Arabic letters must stay joined: one tile per word
                tiles = [cache(("rt", ch, wi, j), lambda ch=ch, j=j: ransom_tile(ch, wi * 3 + j, e.get("size", 150))) for j, ch in enumerate(parts)]
                tw = sum(t_.width - 18 for t_ in tiles); x = W / 2 + tw / 2; yy = e.get("y", 360) + wi * 190
                for j, tl in enumerate(tiles):
                    tj = 0.08 * (sum(len(w) for w in e["title"][:wi]) + j) if len(parts) > 1 else 0.25 * wi
                    if dt >= tj:
                        p = ease((dt - tj) / 0.22); put(c, tl, x - tl.width / 2, yy - 120 * (1 - p), min(1, (dt - tj) / 0.1) * fout, 1.4 - 0.4 * p)
                    x -= tl.width - 18
            im = Image.blend(im, c.convert("RGB"), fin) if fin < 1 else c.convert("RGB")
        elif k == "vertigo":
            pm = pm_get(); amt = e.get("amount", 0.25); p = (dt / dur)
            bb = pm.point(lambda v: 255 if v > 128 else 0).getbbox() or (0, 0, W, H)
            cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
            import cv2   # fill the person out of the room first, else the zoomed room shows a bigger ghost copy of them
            sm = np.asarray(pm.resize((W // 4, H // 4)).point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(9)))
            room = cv2.inpaint(np.asarray(im.resize((W // 4, H // 4))), sm, 7, cv2.INPAINT_TELEA)
            room = Image.composite(Image.fromarray(room).resize((W, H), Image.BILINEAR), im, Image.fromarray(sm).resize((W, H)).filter(ImageFilter.GaussianBlur(6)))
            bgz = scaled_about(room, 1 + amt * p if amt > 0 else 1 / (1 - amt * p), cx, cy)
            im = Image.composite(im, bgz, pm)
        elif k == "window":
            sc = 1 - (1 - e.get("scale", 0.62)) * fin * (fout if e.get("back", True) else 1)
            bgc = tuple(e.get("bg", [242, 238, 228]))
            canvas = Image.new("RGBA", (W, H), bgc + (255,))
            ww, hh = int(W * sc), int(H * sc); x0, y0 = (W - ww) // 2, int((H - hh) / 2 + e.get("dy", 0) * fin)
            frame = rounded(im.resize((ww, hh), Image.BILINEAR), int(40 * fin) + 1)
            sh = Image.new("RGBA", (ww + 120, hh + 120), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((60, 70, ww + 60, hh + 70), 40, fill=(0, 0, 0, int(110 * fin)))
            canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(28)), (x0 - 60, y0 - 60))
            if sc < 0.995:
                bar = Image.new("RGBA", (ww, 46), (250, 250, 250, 255)); bd = ImageDraw.Draw(bar)
                for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]): bd.ellipse((18 + i * 30, 15, 34 + i * 30, 31), fill=col)
                frame.alpha_composite(bar.crop((0, 0, ww, 46)), (0, 0)); frame = rounded(frame.convert("RGB"), int(40 * fin) + 1)
            canvas.alpha_composite(frame, (x0, y0))
            if e.get("break"):   # person breaks out of the frame: full-size person above the window top edge
                pm = pm_get().resize((ww, hh)); pim = im.resize((ww, hh))
                cut = Image.new("L", (ww, hh), 0); ImageDraw.Draw(cut).rectangle((0, 0, ww, int(hh * 0.45)), fill=255)
                pl = pim.convert("RGBA"); pl.putalpha(Image.fromarray(np.minimum(np.asarray(pm), np.asarray(cut))))
                big = pl.resize((int(ww * 1.06), int(hh * 1.06)))
                canvas.alpha_composite(big, (x0 - int(ww * 0.03), y0 - int(hh * 0.06)))
            im = canvas.convert("RGB")
        elif k == "chart":
            pts = e.get("pts", [[0.08, 0.5], [0.3, 0.48], [0.5, 0.5], [0.68, 0.4], [0.92, 0.15]])
            y0, y1 = e.get("y0", 450), e.get("y1", 900); col = tuple(e.get("col", [255, 230, 90]))
            P = [(x * W, y0 + y * (y1 - y0)) for x, y in pts]
            seg = [math.dist(P[i], P[i + 1]) for i in range(len(P) - 1)]; L = sum(seg) * ease(dt / e.get("draw", 1.2))
            drawn = [P[0]]
            for i, sl in enumerate(seg):
                if L >= sl: drawn.append(P[i + 1]); L -= sl
                else: q = L / sl; drawn.append((P[i][0] + (P[i + 1][0] - P[i][0]) * q, P[i][1] + (P[i + 1][1] - P[i][1]) * q)); break
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            for gx in range(0, W, 120): d.line([(gx, y0 - 60), (gx, y1 + 60)], fill=(255, 255, 255, int(28 * fout)), width=1)
            d.line(drawn, fill=col + (int(255 * fout),), width=9, joint="curve")
            glow = lay.filter(ImageFilter.GaussianBlur(14))
            for p_ in P[:len(drawn) - 1]: d.ellipse((p_[0] - 11, p_[1] - 11, p_[0] + 11, p_[1] + 11), fill=(255, 255, 255, int(255 * fout)))
            hx, hy = drawn[-1]; d.ellipse((hx - 18, hy - 18, hx + 18, hy + 18), fill=col + (int(255 * fout),))
            c = im.convert("RGBA"); c.alpha_composite(glow); c.alpha_composite(glow); c.alpha_composite(lay); im = c.convert("RGB")
        elif k == "zoomthru":
            p = dt / dur; s = 1 + 3.5 * p ** 2.4
            im = scaled_about(im, s, e.get("cx", 0.5) * W, e.get("cy", 0.45) * H)
            dark = max(0, (t - (e["t1"] - 0.25)) / 0.25)
            if dark > 0: im = Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), min(1, dark))
        elif k == "orbit":
            pm = pm_get(); bb = pm.point(lambda v: 255 if v > 128 else 0).getbbox() or (300, 300, 780, 1500)
            cx, cy = (bb[0] + bb[2]) / 2, bb[1] + (bb[3] - bb[1]) * e.get("cy", 0.32)
            back = Image.new("RGBA", (W, H), (0, 0, 0, 0)); front = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            imgs = e["imgs"]
            for i, pth in enumerate(imgs):
                card = cache(("oc", pth, e.get("w", 230)), lambda pth=pth: rounded(Image.open(os.path.join(CFG_DIR, pth)).convert("RGB").resize((e.get("w", 230), int(e.get("w", 230) * Image.open(os.path.join(CFG_DIR, pth)).height / Image.open(os.path.join(CFG_DIR, pth)).width))), 22))
                a = dt * e.get("speed", 1.6) + i * 2 * math.pi / len(imgs)
                x = cx + e.get("rx", 380) * math.cos(a); y = cy + e.get("ry", 120) * math.sin(a); depth = math.sin(a)
                put(front if depth > 0 else back, card, x, y, fin * fout, 0.75 + 0.25 * depth)
            im = over_person(im, back, pm); c = im.convert("RGBA"); c.alpha_composite(front); im = c.convert("RGB")
    return im


def needs_mask(t):
    return any(e["t0"] <= t < e["t1"] and e["k"] in MASK_KINDS for e in FX)


def grab(t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", SRC, "-frames:v", "1", "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (W, H), raw)


if PREV:
    for t in PREV:
        im = grab(t); box = {}
        apply(im, t, lambda: box.setdefault("m", person(im))).save(f"{OUT}_{t:.2f}.png")
    sys.exit()

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-i", SRC, "-map", "0:v", "-map", "1:a?",
                        "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", OUT], stdin=subprocess.PIPE)
n = 0; fs = W * H * 3
while True:
    raw = dec.stdout.read(fs)
    if len(raw) < fs: break
    t = n / fps; n += 1
    if any(e["t0"] <= t < e["t1"] for e in FX):
        im = Image.frombytes("RGB", (W, H), raw); box = {}
        raw = apply(im, t, lambda: box.setdefault("m", person(im))).tobytes()
    enc.stdin.write(raw)
enc.stdin.close(); enc.wait()
print("frames", n)
