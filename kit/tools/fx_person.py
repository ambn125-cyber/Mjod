"""Person-aware video effects learned from the «17 video effects» reel the user sent (Dec 2026).
Post pass over a (captioned or raw) 1080x1920 video; each effect runs in its own time window.
usage: python3 -I fx_person.py in.mp4 out.mp4 cfg.json [preview_times]     (fonts from kit/fonts next to this file)

cfg = {"fx": [ {"k": "<kind>", "t0": a, "t1": b, ...}, ... ]}
  behind     big text BEHIND the person («cover story» / «headline wall»): text, y=auto (head covers the middle of the
             letters), size=560 (1 word) / 400 per line (2+ words are stacked, never a gap at the head), col=[r,g,b], ol,
             enter="rise"|"slide"|"pop"|"wipe", exit="sink"|"zoom"|"slide"|"fade"; depth look (gradient, rim, drop shadow);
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
 --- added after the «33 effects» reel (Dec 2026) ---
  slider     before/after wipe: a glowing line + round handle sweeps right->left; right side = «before».
             before="grade" (dull, grey copy of the live shot, default) | path to a video (bt0= start time in it) | image;
             labels=["قبل","بعد"], col=[r,g,b] handle/pill colour, hold=0.6 (s still at the start), x_end=0.5 (stop point 0..1)
  label      tracked label: pill text + line + ring that follows a point (optical flow) from x,y (pixels at t0);
             text, col=[r,g,b], fg=[r,g,b], dy=-230 (pill above the point), size=64
  rip        paper-rip transition: the frame at t0 freezes and tears down a jagged line, halves fly apart and
             reveal the live shot (put t0 right on the shot cut, t1 = t0+0.7)
  wordmask   person inside a word: solid bg col=[r,g,b], huge word whose letters show the scene (tint=0.6 grey, dark=0.55),
             the person on top; text, font, size=760, y=640, top="small line" (above, in fg colour)
  tunnel     type tunnel: the room becomes a tunnel of the repeated word scrolling toward a vanishing point
             behind the person; text, col=[r,g,b] letters, bg=[r,g,b], speed=1.0, vy=0.42 (vanish y 0..1)
  wall       «VLOG wall» (@iaz.199 Chino reel): the word repeated in rows BEHIND the person; middle row solid col, the other
             rows soft accent gradient + glow; letters fade in one by one; text="VLOG", rows=3, col, accent, y=330, size=260,
             font="bebas"|"anton"|"lalezar"…, sub="اليوم" (small white word in front, over the middle row)
  swoosh     glowing brush line that draws itself across the frame behind the person: pts=[[x,y],..] (0..1), col, width=34
  pixel      attention on a sign / product: box=[x0,y0,x1,y1] turns into big pixels that resolve back to sharp + a soft glow
  crack      glass crack: white cracks spread from cx,cy (0..1) at t0 (impact), hold, then at brk (s after t0) the frame
             breaks into shards that fall away and show the live shot (put brk right on the next shot)
  frontpage  front page: the shot shrinks into a newspaper front page (photo in black & white),
             name="جريدة تبوك", head="headline", sub="small line", date="الأحد ٢٨ ديسمبر"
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
MASK_KINDS = {"wall", "swoosh", "behind", "sticker", "papercut", "vertigo", "window", "orbit", "wordmask", "tunnel"}
STATE = {}   # per-effect state across frames (tracking, frozen frame, before-video reader)
LAST = {"im": None}
_ses = None


def person(im):
    global _ses
    if _ses is None:
        from rembg import new_session
        _ses = new_session("u2net_human_seg")
    from rembg import remove
    m = np.asarray(remove(im, session=_ses, only_mask=True)).astype(np.float32)
    m = np.clip((m - 50) * 255 / 150, 0, 255)            # firmer edge: rembg's soft fringe made a halo through the text
    prev = STATE.get("pm_prev")
    if prev is not None and prev.shape == m.shape and not PREV:
        m = np.where(np.abs(m - prev) < 90, 0.55 * m + 0.45 * prev, m)   # calm the edge flicker, keep real motion
    STATE["pm_prev"] = m
    return Image.fromarray(m.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))


def ease(p):
    p = min(max(p, 0.0), 1.0); return 1 - (1 - p) ** 3


def font(kind, size):
    f = {"lalezar": "Lalezar-Regular.ttf", "amiri": "Amiri-Bold.ttf", "tajawal": "Tajawal-Black.ttf", "bebas": "BebasNeue.ttf",
         "anton": "Anton.ttf", "badeen": "BadeenDisplay-Regular.ttf", "ruqaa": "ArefRuqaa-Bold.ttf"}.get(kind, kind)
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


def depth_text(m, col, ol=None):
    """big word with depth: vertical gradient fill, light top edge, thin dark rim, soft drop shadow falling down-right"""
    a = np.asarray(m).astype(np.float32) / 255; hh = a.shape[0]
    g = np.linspace(1.0, 0.8, hh)[:, None]
    rgb = np.dstack([np.clip(np.full(a.shape, c_) * g + (255 - c_) * 0.12 * (1 - g) * 5, 0, 255) for c_ in col])
    up = np.roll(a, 5, 0); rim = np.clip(a - up, 0, 1)[..., None]
    rgb = rgb * (1 - rim * 0.5) + 255 * rim * 0.5
    body = Image.fromarray(np.dstack([rgb, a * 255]).astype(np.uint8), "RGBA")
    pad = 40; out = Image.new("RGBA", (m.width + 2 * pad, m.height + 2 * pad), (0, 0, 0, 0))
    big = Image.new("L", out.size, 0); big.paste(m, (pad, pad))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 255)); sh.putalpha(big.filter(ImageFilter.GaussianBlur(16)).point(lambda v: v * 150 // 255))
    out.alpha_composite(sh, (10, 18))
    oc = tuple(ol) if ol else tuple(int(c_ * 0.35) for c_ in col)
    o = Image.new("RGBA", out.size, oc + (255,)); o.putalpha(big.filter(ImageFilter.MaxFilter(5))); out.alpha_composite(o)
    out.alpha_composite(body, (pad, pad))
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


def pill(txt, bg, fg, size):
    f = font("tajawal", size); m = text_mask(txt, f)
    w, h = m.width + 30, m.height - 10
    sp = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(sp)
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((8, 14, w - 8, h - 2), h // 2, fill=(0, 0, 0, 110))
    sp.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d.rounded_rectangle((4, 4, w - 6, h - 10), (h - 14) // 2, fill=tuple(bg) + (255,))
    t = Image.new("RGBA", m.size, tuple(fg) + (255,)); t.putalpha(m); sp.alpha_composite(t, (15, -8))
    return sp


def tunnel_tex(txt, col, bg):
    f = font("lalezar", 210); m = text_mask(txt + "  ", f)
    rows = []
    for r in range(4):
        row = Image.new("RGB", (m.width * 3, m.height - 60), bg)
        tc = Image.new("RGB", m.size, col if r % 2 == 0 else tuple(int(v * 0.55 + b * 0.45) for v, b in zip(col, bg)))
        for k in range(3): row.paste(tc, (k * m.width - (m.width // 2 if r % 2 else 0), -30), m)
        rows.append(row)
    tex = Image.new("RGB", (rows[0].width, sum(r_.height for r_ in rows)), bg); y = 0
    for r_ in rows: tex.paste(r_, (0, y)); y += r_.height
    return tex


def front_page(e):
    pg = Image.new("RGB", (W, H), (242, 236, 222)); d = ImageDraw.Draw(pg)
    def ctext(txt, kind, size, y, col=(25, 22, 20), maxw=900):
        m = fit_mask(txt, kind, size, maxw); c = Image.new("RGB", m.size, col); pg.paste(c, (int(W / 2 - m.width / 2), int(y)), m); return m.height
    ctext(e.get("name", "جريدة تبوك"), "amiri", 170, 120)
    d.line([(70, 365), (W - 70, 365)], fill=(25, 22, 20), width=6); d.line([(70, 378), (W - 70, 378)], fill=(25, 22, 20), width=2)
    ctext(e.get("date", ""), "tajawal", 40, 372, (90, 80, 70))
    ctext(e.get("head", ""), "lalezar", 120, 420, (25, 22, 20), 920)
    d.rectangle((105, 615, W - 105, 620 + int(860 * H / W * 0.62) + 5), outline=(25, 22, 20), width=3)
    yb = 620 + int(860 * H / W * 0.62) + 30
    if e.get("sub"): yb += ctext(e["sub"], "tajawal", 58, yb, (60, 50, 45), 900) - 40
    rng = np.random.default_rng(3)
    for col_x in (110, 400, 690):
        for i in range(14):
            y = yb + 30 + i * 34
            if y > H - 90: break
            d.rectangle((col_x, y, col_x + int(rng.uniform(200, 280)), y + 12), fill=(150, 140, 128))
    return pg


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
            pm = pm_get(); kind = e.get("font", "lalezar"); col = tuple(e.get("col", [255, 255, 255]))
            words = e["text"].split(); lines = words if (len(words) > 1 and e.get("stack", True)) else [e["text"]]
            bb = pm.point(lambda v: 255 if v > 128 else 0).getbbox() or (W // 3, H // 4, 2 * W // 3, H)
            ph = bb[3] - bb[1]
            if ph < 0.42 * H and not STATE.get(("warn", id(e))):
                STATE[("warn", id(e))] = 1; print(f"behind {e['t0']:.2f}: person is small ({ph}px) — the text-behind trick reads weak here", file=sys.stderr)
            size = e.get("size", 560 if len(lines) == 1 else 400)
            ms = [cache(("bm", ln, kind, size, len(lines)), lambda ln=ln: fit_mask(ln, kind, size, e.get("maxw", 1040))) for ln in lines]
            lh = min(m_.height for m_ in ms) * e.get("lead", 0.74)
            # head covers the MIDDLE of the letters: block centre ~ head bottom (auto), never a gap between words
            yc = e.get("y") if e.get("y") is not None else bb[1] + min(ph * 0.13, 300)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            for i, (ln, m_) in enumerate(zip(lines, ms)):
                sp = cache(("b3", ln, kind, size, col, len(lines), e.get("glass", False)), lambda m_=m_: glass_text(m_) if e.get("glass") else depth_text(m_, col, e.get("ol")))
                di = dt - 0.1 * i; fi = ease(di / 0.4) if di > 0 else 0
                yy = yc + (i - (len(lines) - 1) / 2) * lh; xx = W / 2 + e.get("dx", 0); a_ = fi; sc_ = 1.0
                en = e.get("enter", "rise"); ex_ = e.get("exit", "sink"); fo = 1 - fout   # 0 -> 1 while leaving
                if en == "rise": yy += 140 * (1 - fi); sc_ = 1.06 - 0.06 * fi
                elif en == "slide": xx += (1 if i % 2 == 0 else -1) * W * (1 - fi)          # lines come from opposite sides
                elif en == "pop": sc_ = 0.4 + 0.6 * fi + (0.06 * math.sin((di - 0.4) * 14) * math.exp(-(di - 0.4) * 6) if di > 0.4 else 0); a_ = min(1, di * 6) if di > 0 else 0
                elif en == "wipe":                                                             # letters uncover right -> left
                    sp = sp.copy(); cut = int(sp.width * (1 - fi)); sp.paste((0, 0, 0, 0), (0, 0, cut, sp.height)); a_ = 1 if di > 0 else 0
                if ex_ == "sink": yy += 120 * fo
                elif ex_ == "zoom": sc_ *= 1 + 0.6 * fo
                elif ex_ == "slide": xx -= (1 if i % 2 == 0 else -1) * W * fo
                put(lay, sp, xx, yy, a_ * (fout if ex_ != "slide" else 1), sc_)
            im = over_person(im, lay, pm)
            if e.get("sub"):
                ss = cache(("bs", e["sub"]), lambda: colour(fit_mask(e["sub"], "tajawal", 62), (255, 255, 255), 220))
                c = im.convert("RGBA"); put(c, ss, W / 2, yc + len(lines) * lh / 2 + 70, ease((dt - 0.35) / 0.3) * fout); im = c.convert("RGB")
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
                def _oc(pth=pth):
                    src = Image.open(os.path.join(CFG_DIR, pth)); w_ = e.get("w", 230); sz = (w_, int(w_ * src.height / src.width))
                    if src.mode == "RGBA" and src.getextrema()[3][0] < 250:   # transparent cut-out: keep its shape + soft shadow
                        cut = src.resize(sz, Image.LANCZOS); sh = Image.new("RGBA", (sz[0] + 40, sz[1] + 40), (0, 0, 0, 0))
                        a = Image.new("L", sh.size, 0); a.paste(cut.getchannel("A").point(lambda v: int(v * 0.55)), (20, 28)); a = a.filter(ImageFilter.GaussianBlur(10))
                        sh = Image.new("RGBA", sh.size, (0, 0, 0, 0)); sh.putalpha(a); sh.alpha_composite(cut, (20, 20)); return sh
                    return rounded(src.convert("RGB").resize(sz), 22)
                card = cache(("oc", pth, e.get("w", 230)), _oc)
                a = dt * e.get("speed", 1.6) + i * 2 * math.pi / len(imgs)
                x = cx + e.get("rx", 380) * math.cos(a); y = cy + e.get("ry", 120) * math.sin(a); depth = math.sin(a)
                put(front if depth > 0 else back, card, x, y, fin * fout, 0.75 + 0.25 * depth)
            im = over_person(im, back, pm); c = im.convert("RGBA"); c.alpha_composite(front); im = c.convert("RGB")
        elif k == "slider":
            col = tuple(e.get("col", [255, 210, 40])); hold = e.get("hold", 0.6)
            before = e.get("before", "grade")
            if before == "grade":
                g = im.convert("L").convert("RGB"); b_im = Image.blend(g, im, 0.25)
                b_im = Image.eval(b_im, lambda v: int(v * 0.82 + 10))
            elif before.lower().endswith((".png", ".jpg", ".jpeg")):
                b_im = cache(("sb", before), lambda: Image.open(os.path.join(CFG_DIR, before)).convert("RGB").resize((W, H)))
            else:
                import cv2
                st = STATE.setdefault(id(e), {})
                if "cap" not in st:
                    st["cap"] = cv2.VideoCapture(os.path.join(CFG_DIR, before)); st["cap"].set(cv2.CAP_PROP_POS_MSEC, 1000 * (e.get("bt0", 0) + dt))
                ok, fr = st["cap"].read()
                if ok: st["last"] = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).resize((W, H))
                b_im = st.get("last", im)
            p = ease(max(0.0, dt - hold) / max(0.3, dur - hold - 0.5)) if dur > hold else 1
            xe = e.get("x_end", 0.5); x = int(W * (1 - (1 - xe) * p)) if e.get("x_start") is None else int(W * (e["x_start"] + (xe - e["x_start"]) * p))
            out = im.copy(); out.paste(b_im.crop((x, 0, W, H)), (x, 0))
            c = out.convert("RGBA"); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rectangle((x - 3, 0, x + 3, H), fill=(255, 255, 255, int(255 * fout)))
            glow = lay.filter(ImageFilter.GaussianBlur(10)); c.alpha_composite(glow)
            hy = e.get("hy", H * 0.55); d.ellipse((x - 46, hy - 46, x + 46, hy + 46), fill=col + (int(255 * fout),), outline=(255, 255, 255, int(255 * fout)), width=6)
            for sgn in (-1, 1): d.polygon([(x + sgn * 30, hy), (x + sgn * 12, hy - 14), (x + sgn * 12, hy + 14)], fill=(20, 20, 20, int(255 * fout)))
            c.alpha_composite(lay)
            lb = e.get("labels", ["قبل", "بعد"]); ly = e.get("ly", 400)
            for txt, cx_, show in ((lb[0], (x + W) / 2, x < W - 160), (lb[1], x / 2, x > 160)):
                if not show: continue
                sp = cache(("sl", txt, col), lambda txt=txt: pill(txt, col, (20, 20, 20), 70))
                put(c, sp, cx_, ly, fin * fout)
            im = c.convert("RGB")
        elif k == "label":
            import cv2
            st = STATE.setdefault(id(e), {})
            g = cv2.cvtColor(np.asarray(im.resize((W // 2, H // 2))), cv2.COLOR_RGB2GRAY)
            if "pt" not in st: st["pt"] = np.array([[[e["x"] / 2, e["y"] / 2]]], np.float32)
            elif "g" in st:
                nxt, ok, _ = cv2.calcOpticalFlowPyrLK(st["g"], g, st["pt"], None, winSize=(41, 41), maxLevel=3)
                if ok is not None and ok[0][0] == 1: st["pt"] = 0.6 * nxt + 0.4 * st["pt"]
            st["g"] = g; px, py = float(st["pt"][0][0][0]) * 2, float(st["pt"][0][0][1]) * 2
            col = tuple(e.get("col", [255, 210, 40])); fg = tuple(e.get("fg", [20, 20, 20])); dy = e.get("dy", -230)
            sp = cache(("lb", e["text"], col, fg), lambda: pill(e["text"], col, fg, e.get("size", 64)))
            c = im.convert("RGBA"); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            a = int(255 * fin * fout); ty = py + dy * fin
            d.line([(px, py - 22), (px, ty + sp.height / 2 - 8)], fill=(255, 255, 255, a), width=5)
            d.ellipse((px - 22, py - 22, px + 22, py + 22), outline=(255, 255, 255, a), width=6)
            c.alpha_composite(lay); put(c, sp, min(max(px, sp.width / 2 + 20), W - sp.width / 2 - 20), ty, fin * fout, 0.6 + 0.4 * fin)
            im = c.convert("RGB")
        elif k == "rip":
            st = STATE.setdefault(id(e), {})
            if "frz" not in st: st["frz"] = (LAST["im"] if LAST["im"] is not None and not PREV else grab(max(0, e["t0"] - 1 / fps))).copy()
            frz = st["frz"]; p = ease(dt / dur) if dt > 0.08 else 0
            rng = np.random.default_rng(7); ys = np.linspace(0, H, 40); xs = W / 2 + rng.uniform(-55, 55, 40)
            edge = [(float(x_), float(y_)) for x_, y_ in zip(xs, ys)]
            c = im.convert("RGBA")
            for side in (-1, 1):
                m = Image.new("L", (W, H), 0); poly = ([(0, 0)] + edge + [(0, H)]) if side < 0 else ([(W, 0)] + edge + [(W, H)])
                ImageDraw.Draw(m).polygon(poly, fill=255)
                white = m.filter(ImageFilter.MaxFilter(15))
                half = Image.new("RGBA", (W, H), (250, 247, 240, 255)); half.putalpha(white)
                ph = frz.convert("RGBA"); ph.putalpha(m); half.alpha_composite(ph)
                ang = side * 14 * p; sh_x = side * W * 0.75 * p
                half = half.rotate(ang, resample=Image.BILINEAR, center=(W / 2, H)).transform((W, H), Image.AFFINE, (1, 0, -sh_x, 0, 1, 0), resample=Image.BILINEAR)
                shd = Image.new("RGBA", (W, H), (0, 0, 0, 255)); shd.putalpha(half.split()[3].filter(ImageFilter.GaussianBlur(22)).point(lambda v: v * 120 // 255))
                c.alpha_composite(shd, (int(side * 12), 18)); c.alpha_composite(half)
            im = c.convert("RGB")
        elif k == "wordmask":
            pm = pm_get(); bgc = tuple(e.get("col", [255, 210, 40])); kind = e.get("font", "lalezar")
            m = cache(("wm", e["text"], kind, e.get("size", 520)), lambda: fit_mask(e["text"], kind, e.get("size", 760), 1060))
            letters = Image.new("L", (W, H), 0); s_ = 1.25 - 0.25 * fin
            mm = m.resize((int(m.width * s_), int(m.height * s_)))
            letters.paste(mm, (int(W / 2 - mm.width / 2), int(e.get("y", 640) - mm.height / 2)))
            inside = Image.eval(Image.blend(im, im.convert("L").convert("RGB"), e.get("tint", 0.6)), lambda v: int(v * e.get("dark", 0.55)))
            bg = Image.new("RGB", (W, H), bgc); bg = Image.composite(inside, bg, letters)
            if e.get("top"):
                tsp = cache(("wt", e["top"]), lambda: colour(fit_mask(e["top"], "tajawal", 80), tuple(e.get("fg", [20, 20, 20])), 0))
                bc = bg.convert("RGBA"); put(bc, tsp, W / 2, e.get("ty", 380), fin); bg = bc.convert("RGB")
            scene = Image.composite(im, bg, pm)
            im = Image.blend(im, scene, fin * fout) if fin * fout < 1 else scene
        elif k == "tunnel":
            import cv2
            pm = pm_get(); col = tuple(e.get("col", [255, 210, 40])); bgc = tuple(e.get("bg", [12, 12, 12]))
            tex = cache(("tt", e["text"], col, bgc), lambda: tunnel_tex(e["text"], col, bgc))
            sh = int((dt * e.get("speed", 1.0) * 380) % tex.width)
            strip = np.asarray(tex.transform(tex.size, Image.AFFINE, (1, 0, -sh, 0, 1, 0), resample=Image.NEAREST, fillcolor=bgc))
            strip = np.concatenate([np.roll(np.asarray(tex), sh, 1)], 1)
            vx, vy = W / 2, H * e.get("vy", 0.42); hw, hh = 150, 170
            out = np.zeros((H, W, 3), np.uint8); out[:] = bgc
            th, tw = strip.shape[:2]; src = np.float32([[0, 0], [tw, 0], [tw, th], [0, th]])
            walls = [[(0, 0), (W, 0), (vx + hw, vy - hh), (vx - hw, vy - hh)],
                     [(W, 0), (W, H), (vx + hw, vy + hh), (vx + hw, vy - hh)],
                     [(W, H), (0, H), (vx - hw, vy + hh), (vx + hw, vy + hh)],
                     [(0, H), (0, 0), (vx - hw, vy - hh), (vx - hw, vy + hh)]]
            for q in walls:
                Mx = cv2.getPerspectiveTransform(src, np.float32(q))
                wimg = cv2.warpPerspective(strip, Mx, (W, H), flags=cv2.INTER_LINEAR)
                wm = cv2.warpPerspective(np.full((th, tw), 255, np.uint8), Mx, (W, H))
                out[wm > 0] = wimg[wm > 0]
            yy, xx = np.mgrid[0:H, 0:W]; dist = np.hypot((xx - vx) / W, (yy - vy) / H)
            fog = np.clip(1.2 - dist * 2.2, 0, 1)[..., None]
            out = (out * (1 - fog * 0.75) + np.array(bgc) * fog * 0.75).astype(np.uint8)
            scene = Image.composite(im, Image.fromarray(out), pm)
            im = Image.blend(im, scene, fin * fout) if fin * fout < 1 else scene
        elif k == "wall":
            pm = pm_get(); kind = e.get("font", "bebas"); size = e.get("size", 260); txt = e.get("text", "VLOG")
            col = tuple(e.get("col", [255, 255, 255])); acc = tuple(e.get("accent", [70, 215, 140])); rows = e.get("rows", 3)
            n_on = len(txt) if dt > 0.12 * len(txt) else int(dt / 0.12) + 1
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); y0 = e.get("y", 330); gap = e.get("gap", size * 0.95)
            for r in range(rows):
                mid = r == rows // 2; part = txt[:n_on] + " " * (len(txt) - n_on)
                m = cache(("wl", part, kind, size), lambda part=part: fit_mask(part, kind, size, 1060))
                if mid: sp = cache(("wls", part, col), lambda m=m: colour(m, col, 120))
                else:
                    def mk(m=m):
                        a = np.asarray(m).astype(np.float32) / 255; hh = a.shape[0]
                        g = np.linspace(0, 1, hh)[:, None]
                        rgb = np.dstack([np.full(a.shape, c_) * (0.75 + 0.25 * g) for c_ in acc])
                        im_ = Image.fromarray(np.dstack([rgb, a * 255 * (0.35 + 0.45 * g)]).astype(np.uint8), "RGBA")
                        gl = Image.new("RGBA", m.size, acc + (255,)); gl.putalpha(m.filter(ImageFilter.GaussianBlur(18)).point(lambda v: v * 110 // 255))
                        gl.alpha_composite(im_); return gl
                    sp = cache(("wlg", part, acc), mk)
                put(lay, sp, W / 2, y0 + r * gap, fout * min(1, dt / 0.2))
            im = over_person(im, lay, pm)
            if e.get("sub") and dt > 0.12 * len(txt):
                ss = cache(("wsub", e["sub"]), lambda: colour(fit_mask(e["sub"], "tajawal", e.get("sub_size", 90)), (255, 255, 255), 200))
                c = im.convert("RGBA"); put(c, ss, e.get("sub_x", 0.6) * W, y0 + (rows // 2) * gap, fout, 1.3 - 0.3 * ease((dt - 0.12 * len(txt)) / 0.2)); im = c.convert("RGB")
        elif k == "swoosh":
            pm = pm_get(); col = tuple(e.get("col", [80, 225, 150])); wd = e.get("width", 34)
            pts = [(x * W, y * H) for x, y in e.get("pts", [[-0.05, 0.2], [0.15, 0.35], [0.3, 0.42], [0.5, 0.36], [0.7, 0.42], [0.95, 0.38], [1.05, 0.3]])]
            # smooth with Catmull-Rom
            P = []
            for i in range(len(pts) - 1):
                p0 = pts[max(0, i - 1)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(len(pts) - 1, i + 2)]
                for u in np.linspace(0, 1, 16, endpoint=False):
                    P.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in (0, 1)))
            P.append(pts[-1]); nshow = max(2, int(len(P) * ease(dt / e.get("draw", 0.6))))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.line(P[:nshow], fill=col + (int(235 * fout),), width=wd, joint="curve")
            for q in (P[0], P[nshow - 1]): d.ellipse((q[0] - wd / 2, q[1] - wd / 2, q[0] + wd / 2, q[1] + wd / 2), fill=col + (int(235 * fout),))
            gl = lay.filter(ImageFilter.GaussianBlur(16)); out_ = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out_.alpha_composite(gl); out_.alpha_composite(lay)
            im = over_person(im, out_, pm)
        elif k == "pixel":
            x0, y0, x1, y1 = [int(v) for v in e["box"]]; p = dt / dur
            blk = int(max(1, 46 * (1 - ease(min(1, max(0, (p - 0.15) / 0.55))))))
            reg = im.crop((x0, y0, x1, y1))
            if blk > 1: reg = reg.resize((max(1, reg.width // blk), max(1, reg.height // blk)), Image.BILINEAR).resize(reg.size, Image.NEAREST)
            c = im.copy(); c.paste(reg, (x0, y0))
            if blk > 1 and int(dt * 24) % 3 == 0:   # a few glitch slices
                rng = np.random.default_rng(int(dt * 24))
                for _ in range(3):
                    yy = int(rng.uniform(y0, y1 - 10)); hh = int(rng.uniform(6, 18)); sh_ = int(rng.uniform(-30, 30))
                    sl = c.crop((x0, yy, x1, yy + hh)); c.paste(sl, (x0 + sh_, yy))
            im = c
        elif k == "crack":
            st = STATE.setdefault(id(e), {}); cx, cy = e.get("cx", 0.5) * W, e.get("cy", 0.35) * H; brk = e.get("brk", dur - 0.5)
            if "lines" not in st:
                rng = np.random.default_rng(3); rays = []
                for i in range(22):
                    a = 2 * np.pi * i / 22 + rng.uniform(-0.1, 0.1); r = 0; p_ = [(cx, cy)]
                    while r < 2300:
                        r += rng.uniform(60, 160); a += rng.uniform(-0.18, 0.18); p_.append((cx + r * math.cos(a), cy + r * math.sin(a)))
                    rays.append(p_)
                rings = [[(cx + rr * (1 + rng.uniform(-0.1, 0.1)) * math.cos(2 * np.pi * j / 22), cy + rr * (1 + rng.uniform(-0.1, 0.1)) * math.sin(2 * np.pi * j / 22)) for j in range(23)] for rr in (70, 190, 380, 640)]
                st["lines"] = (rays, rings)
            rays, rings = st["lines"]
            if dt < brk:
                if "frz" in st: del st["frz"]
                grow = ease(dt / 0.18); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
                for p_ in rays:
                    n_ = max(2, int(len(p_) * grow)); d.line(p_[:n_], fill=(255, 255, 255, 230), width=3)
                for k_, rg in enumerate(rings):
                    if grow > 0.3 + 0.15 * k_: d.line(rg, fill=(255, 255, 255, 170), width=2)
                d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=(255, 255, 255, 160))
                c = im.convert("RGBA"); c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3))); c.alpha_composite(lay)
                im = c.convert("RGB"); st["last"] = im
                if dt < 0.12: im = scaled_about(im, 1 + 0.04 * (1 - dt / 0.12), cx, cy)   # impact shake
            else:
                frz = st.get("last", im); q = dt - brk; c = im.convert("RGBA")
                for i in range(len(rays)):
                    A, B = rays[i], rays[(i + 1) % len(rays)]
                    poly = A[:8] + B[:8][::-1]
                    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(poly, fill=255)
                    sh = frz.convert("RGBA"); sh.putalpha(m)
                    ang = (i % 2 * 2 - 1) * 40 * q; dx = (A[3][0] - cx) * 0.9 * q; dy = (A[3][1] - cy) * 0.6 * q + 1800 * q * q
                    sh = sh.rotate(ang, center=(A[2][0], A[2][1]), resample=Image.BILINEAR).transform((W, H), Image.AFFINE, (1, 0, -dx, 0, 1, -dy), resample=Image.BILINEAR)
                    c.alpha_composite(sh)
                im = c.convert("RGB")
        elif k == "frontpage":
            q = fin * fout; pg = cache(("fp", e.get("name"), e.get("head"), e.get("sub"), e.get("date")), lambda: front_page(e))
            ph = Image.blend(im, im.convert("L").convert("RGB"), 0.85 * q)
            pw, phh = 860, int(860 * H / W * 0.62); y0 = int(H * 0.12)
            page = pg.copy(); page.paste(ph.crop((0, y0, W, y0 + int(W * phh / pw))).resize((pw, phh)), (110, 620))
            z = W / pw + (0.9 - W / pw) * q; pcx, pcy = 110 + pw / 2, 620 + phh / 2      # zoom about the photo centre
            zp = page.transform((W, H), Image.AFFINE, (1 / z, 0, pcx - (W / 2) / z, 0, 1 / z, pcy - (H / 2) / z), resample=Image.BILINEAR, fillcolor=(38, 34, 30))
            zp = zp.rotate(-2.5 * q, resample=Image.BILINEAR, fillcolor=(38, 34, 30))
            im = Image.blend(im, zp, min(1.0, q * 1.6))
    LAST["im"] = im if not PREV else None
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
