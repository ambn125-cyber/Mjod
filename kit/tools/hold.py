#!/usr/bin/env python3
"""40 «القطعة تنوّر + السعر المخفي»: keeps the viewer to the end of a price tour.
  python3 -I kit/tools/hold.py in.mp4 out.mp4 fonts_dir cfg.json [t,t,..]      (times = preview PNGs only; T env "a,b" = render a range)
spots: the piece he points at stays lit and coloured, everything else goes dark and grey, a light line draws itself round the piece,
       name + price land on it and move with it (homography tracking from one hand-free frame).
card : the strongest price is hidden from the first second («؟؟؟»), a small locked card stays on top with how many pieces are left,
       then the digits open and the real price lands at the end. ONLY use it when the price really is revealed in the same video.
cfg {"a":[light rgb],"b":[deep rgb],
 "spots":[{"t0","t1","ref":clean frame time,"box":[x0,y0,x1,y1] (rembg inside it) or "poly":[[x,y],..] and/or "ell":[[cx,cy,rx,ry,angle],..],
           "grab":40 (snap that rough shape to the real edge, ±px),
           "hull":true (convex pieces: table tops),
           "keys":[{"ref","ell"|"poly"|"box","grab"},..] (the same piece marked again when the angle changes a lot),
           "name","tn","price","tp","unit":"ريال","old":"كان 2210 ريال","to","ts" strike time,"dx","dy" offset from the piece centre,"size",
           "hide":true ('؟؟؟' instead of the price),"roll":true (hidden digits open one by one before the price lands),"hand":false,"model":"a" affine (default) | "h" homography (flat piece, many details) | "s" move+zoom+turn only (plain piece, hand in front)}],
 "card":{"t0","t1","img_t","img_box","label":"السعر في الأخير","left":[[t,3],[t,2],..],"x":60,"y":335}}"""
import json, math, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

src, out, FD, cfgp = sys.argv[1:5]
PRE = [float(v) for v in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
C = json.load(open(cfgp)); SP = C["spots"]; CARD = C.get("card"); A, B = C.get("a", [255, 226, 120]), C.get("b", [240, 160, 20])
W, H, FPS, G = 1080, 1920, 30, 400          # G = margin round the frame, so a piece cut by the edge stays whole when the camera moves
clamp = lambda v: max(0.0, min(1.0, v))
eo = lambda p: 1 - (1 - clamp(p)) ** 3
back = lambda p: 1 + 2.4 * (clamp(p) - 1) ** 3 + 1.4 * (clamp(p) - 1) ** 2
F = lambda n, s: ImageFont.truetype(f"{FD}/{n}", int(s))
LAL, TAJ = "Lalezar-Regular.ttf", "Tajawal-ExtraBold.ttf"


def frames(t0, t1):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0:.4f}", "-t", f"{t1 - t0:.4f}", "-i", src, "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


def fat(txt, size, a, b, stroke=9, font=LAL, maxw=None):
    f = F(font, size)
    if maxw:
        while f.getlength(txt) > maxw: size *= 0.96; f = F(font, size)
    bb = f.getbbox(txt); pad = stroke + 26
    m = Image.new("L", (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), 0)
    ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), txt, font=f, fill=255)
    rim = m.filter(ImageFilter.MaxFilter(stroke * 2 + 1)).filter(ImageFilter.GaussianBlur(0.9))
    sh = rim.filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * 190 // 255)
    o = Image.new("RGBA", m.size, (0, 0, 0, 0))
    for mk, c in ((sh, (0, 0, 0)), (rim, (30, 18, 6))): l = Image.new("RGBA", m.size, c + (0,)); l.putalpha(mk); o.alpha_composite(l)
    g = np.clip((np.linspace(0, 1, m.height)[:, None, None] - 0.25) / 0.5, 0, 1)
    l = Image.fromarray(np.broadcast_to(np.array(a) * (1 - g) + np.array(b) * g, (m.height, m.width, 3)).astype(np.uint8).copy()).convert("RGBA"); l.putalpha(m); o.alpha_composite(l)
    return np.asarray(o).astype(np.float32)


CACHE = {}
def spr(key, fn):
    if key not in CACHE: CACHE[key] = fn()
    return CACHE[key]


def put(fr, s, cx, cy, al=1.0, sc=1.0):
    if al <= 0.01 or sc <= 0.03: return
    if abs(sc - 1) > 0.004: s = cv2.resize(s, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
    h, w = s.shape[:2]; x, y = int(round(cx - w / 2)), int(round(cy - h / 2))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    s = s[y0 - y:y1 - y, x0 - x:x1 - x]; k = s[..., 3:] / 255 * al; r = fr[y0:y1, x0:x1]
    fr[y0:y1, x0:x1] = (r * (1 - k) + s[..., 2::-1] * k).astype(np.uint8)


SES = None
def prep(e):
    prep1(e); e["K"] = [e] + [dict(t0=e["t0"], t1=e["t1"], model=e.get("model", "a"), **k) for k in e.get("keys", [])]
    for k in e["K"][1:]: prep1(k)
    e["K"].sort(key=lambda k: k["ref"])


def prep1(e):
    """mask on the reference frame, then a homography per frame of the shot"""
    global SES
    ref = next(frames(e["ref"], e["ref"] + 0.2)).copy(); m = np.zeros((H, W), np.uint8); big = None
    if "poly" in e or "ell" in e:
        big = np.zeros((H + 2 * G, W + 2 * G), np.uint8)
        if "poly" in e: cv2.fillPoly(big, [np.array(e["poly"], np.int32) + G], 255, cv2.LINE_AA)
        for cx, cy, rx, ry, an in e.get("ell", []): cv2.ellipse(big, ((cx + G, cy + G), (rx * 2, ry * 2), an), 255, -1, cv2.LINE_AA)
        m = big[G:G + H, G:G + W].copy()
        if e.get("grab"):                                                     # rough shape → snapped to the real edge
            s = 3; b = max(3, e["grab"] // s); lo = cv2.resize(ref, (W // s, H // s), interpolation=cv2.INTER_AREA); ml = (cv2.resize(m, (W // s, H // s)) > 127).astype(np.uint8); kr = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * b + 1,) * 2)
            gc = np.full(ml.shape, cv2.GC_BGD, np.uint8); gc[cv2.dilate(ml, kr) > 0] = cv2.GC_PR_BGD; gc[ml > 0] = cv2.GC_PR_FGD; gc[cv2.erode(ml, kr, borderValue=1) > 0] = cv2.GC_FGD
            cv2.grabCut(lo, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
            a = ((gc == 1) | (gc == 3)).astype(np.uint8) * 255; kk = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)); a = cv2.morphologyEx(cv2.morphologyEx(a, cv2.MORPH_CLOSE, kk), cv2.MORPH_OPEN, kk)
            if e.get("hull"): ps = cv2.findNonZero(a); cv2.fillConvexPoly(a, cv2.convexHull(ps), 255)      # round / square tops: no bites in the edge
            m = cv2.resize(cv2.GaussianBlur(a, (0, 0), 2.5), (W, H), interpolation=cv2.INTER_CUBIC); m = np.clip((m.astype(np.float32) - 90) * 3.4, 0, 255).astype(np.uint8)
    else:
        import rembg
        SES = SES or rembg.new_session("isnet-general-use"); x0, y0, x1, y1 = e["box"]
        a = np.array(rembg.remove(Image.fromarray(ref[y0:y1, x0:x1, ::-1]), session=SES, only_mask=True))
        a = ((a > 110) * 255).astype(np.uint8); n, lb, st, _ = cv2.connectedComponentsWithStats(a)
        a = (lb == 1 + st[1:, 4].argmax()).astype(np.uint8) * 255; a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((25, 25)))
        m[y0:y1, x0:x1] = cv2.GaussianBlur(a, (0, 0), 3)
    if big is None: big = cv2.copyMakeBorder(m, G, G, G, G, cv2.BORDER_REPLICATE)
    big[G:G + H, G:G + W] = m; e["m"] = big;
    M = cv2.moments((m > 127).astype(np.uint8), True); e["ctr"] = [M["m10"] / M["m00"], M["m01"] / M["m00"]]
    g0 = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY); dm = cv2.dilate(m, np.ones((41, 41)))
    pts = cv2.goodFeaturesToTrack(g0, 700, 0.004, 9, mask=dm)
    fs = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames(e["t0"], e["t1"])]; i0 = min(len(fs) - 1, max(0, round((e["ref"] - e["t0"]) * FPS)))
    Hs = [None] * len(fs); lk = dict(winSize=(31, 31), maxLevel=5)
    for order in (range(i0, len(fs)), range(i0, -1, -1)):          # out from the clean frame both ways, always matched against it
        prev, last = pts.copy(), np.eye(3)
        for i in order:
            guess = cv2.perspectiveTransform(pts, last)
            q, ok, _ = cv2.calcOpticalFlowPyrLK(g0, fs[i], pts, guess.copy(), flags=cv2.OPTFLOW_USE_INITIAL_FLOW, **lk)
            bk, ok2, _ = cv2.calcOpticalFlowPyrLK(fs[i], g0, q, pts.copy(), flags=cv2.OPTFLOW_USE_INITIAL_FLOW, **lk)
            gd = (ok[:, 0] == 1) & (ok2[:, 0] == 1) & (np.abs(bk - pts).max((1, 2)) < 2)
            if gd.sum() > 12:
                if e.get("model", "a") == "h": h, inl = cv2.findHomography(pts[gd], q[gd], cv2.RANSAC, 4)
                else: h, inl = (cv2.estimateAffine2D if e.get("model", "a") == "a" else cv2.estimateAffinePartial2D)(pts[gd], q[gd], ransacReprojThreshold=5); h = None if h is None else np.vstack([h, [0, 0, 1]])
                if h is not None and inl.sum() > 10: last = h
            Hs[i] = last
    arr = np.array(Hs).reshape(-1, 9); k = np.array([1, 2, 3, 2, 1]) / 9; pd = np.pad(arr, ((2, 2), (0, 0)), "edge")
    e["H"] = np.stack([np.convolve(pd[:, j], k, "valid") for j in range(9)], 1).reshape(-1, 3, 3)


def spot(fr, e, t):
    i = min(len(e["H"]) - 1, max(0, int(round((t - e["t0"]) * FPS)))); h = e["H"][i]
    on = eo((t - e["t0"] - e.get("in", 0.12)) / 0.28) * clamp((e["t1"] - t) / 0.10)
    wm = lambda k: cv2.warpPerspective(k["m"], k["H"][i] @ np.array([[1, 0, -G], [0, 1, -G], [0, 0, 1.0]]), (W, H)).astype(np.float32) / 255
    j = min(range(len(e["K"])), key=lambda q: abs(e["K"][q]["ref"] - t)); m = wm(e["K"][j])
    for q in (j - 1, j + 1):                                                  # soft hand-over between two key shapes
        if 0 <= q < len(e["K"]):
            d = abs(t - (e["K"][q]["ref"] + e["K"][j]["ref"]) / 2)
            if d < 0.2: w_ = 0.5 - d * 2.5; m = np.clip((m * (1 - w_) + wm(e["K"][q]) * w_ - 0.5) * 12 + 0.5, 0, 1); m = cv2.GaussianBlur(m, (0, 0), 2)
    m0 = m
    if e.get("hand"):
        y = cv2.cvtColor(fr, cv2.COLOR_BGR2YCrCb); s = cv2.inRange(y, (70, 143, 85), (250, 178, 122)); s = cv2.morphologyEx(s, cv2.MORPH_OPEN, np.ones((9, 9)))
        n, lb, st, _ = cv2.connectedComponentsWithStats(s)
        for j in range(1, n):
            if st[j, 4] > 14000 and (st[j, 0] < 4 or st[j, 1] + st[j, 3] > H - 6): m = np.maximum(m, cv2.GaussianBlur(cv2.morphologyEx((lb == j).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((31, 31))).astype(np.float32), (0, 0), 4))
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)[..., None].astype(np.float32); f = fr.astype(np.float32)
    bg = (g * 0.8 + f * 0.2) * np.array([1.06, 1.0, 0.95], np.float32); bg = cv2.resize(cv2.GaussianBlur(cv2.resize(bg, (W // 3, H // 3), interpolation=cv2.INTER_AREA), (0, 0), 1.6), (W, H)) * 0.36
    k = (m[..., None]); lit = np.clip(f * 1.08 + 4, 0, 255); r = f * (1 - on) + (bg * (1 - k) + lit * k) * on
    p = eo((t - e["t0"] - e.get("in", 0.12)) / 0.6); line = np.zeros((H, W), np.uint8); cs, _ = cv2.findContours((m0 > 0.5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if cs:
        c = max(cs, key=cv2.contourArea)[:, 0].astype(np.float32); ins = (c[:, 0] > 5) & (c[:, 0] < W - 6) & (c[:, 1] > 5) & (c[:, 1] < H - 6); q = 15
        sm = np.stack([np.convolve(np.r_[c[-q:, a_], c[:, a_], c[:q, a_]], np.ones(2 * q + 1) / (2 * q + 1), "valid") for a_ in (0, 1)], 1) if len(c) > 40 else c
        s0 = int(np.argmin(c[:, 1])); sm, ins = np.roll(sm, -s0, 0)[::5], np.roll(ins, -s0)[::5]; sm = np.concatenate([sm, sm[:1]]); n = max(1, int(len(ins) * p))
        for a_, b_, o_ in zip(np.int32(sm[:n] * 8), np.int32(sm[1:n + 1] * 8), ins[:n]):      # no line along the edge of the frame
            if o_: cv2.line(line, tuple(map(int, a_)), tuple(map(int, b_)), 255, 7, cv2.LINE_AA, 3)
    gl = cv2.resize(cv2.GaussianBlur(cv2.resize(line, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 7), (W, H)).astype(np.float32) / 255
    a = np.clip(line.astype(np.float32) / 255 + gl * 1.5, 0, 1)[..., None] * on; hot = np.array(A[::-1], np.float32) * 0.45 + 255 * 0.55
    r = r * (1 - a) + (hot * (line[..., None] / 255.0) + np.array(A[::-1], np.float32) * (1 - line[..., None] / 255.0)) * a
    fr = np.clip(r, 0, 255).astype(np.uint8).copy()
    ct = cv2.perspectiveTransform(np.array([[e["ctr"]]], np.float32), h)[0, 0]; x0 = clamp((ct[0] + e.get("dx", 0)) / W) * W; y0 = ct[1] + e.get("dy", 0)
    size = e.get("size", 250); fo = clamp((e["t1"] - t) / 0.08)
    if e.get("old") and t >= e["to"]:
        s = spr(("o", e["old"], size), lambda: fat(e["old"], size * 0.5, (255, 255, 255), (235, 235, 235), 7, LAL, 860)); q = back((t - e["to"]) / 0.3); xx = min(max(x0, s.shape[1] / 2 + 10), W - s.shape[1] / 2 - 10)
        if "ts" in e and t > e["ts"]:
            s = s.copy(); hh, ww = s.shape[:2]; pp = eo((t - e["ts"]) / 0.25); over = np.zeros((hh, ww), np.uint8)
            cv2.line(over, (ww - 28, int(hh * 0.50)), (int(ww - 28 - (ww - 56) * pp), int(hh * 0.53)), 255, 12, cv2.LINE_AA); s[over > 0] = [232, 34, 44, 255]
        put(fr, s, xx, y0 - size * 0.72, fo, 0.5 + 0.5 * q)
    elif e.get("name") and t >= e["tn"]:
        s = spr(("n", e["name"], size), lambda: fat(e["name"], size * 0.46, (255, 255, 255), (238, 238, 238), 7, LAL, 860)); q = back((t - e["tn"]) / 0.3); xx = min(max(x0, s.shape[1] / 2 + 10), W - s.shape[1] / 2 - 10)
        put(fr, s, xx, y0 - size * 0.70, fo * clamp((t - e["tn"]) / 0.1), 0.6 + 0.4 * q)
    if e.get("price") and t >= e["tp"]:
        dt = t - e["tp"]; un = e.get("unit", "ريال"); txt = e["price"]; roll = e.get("roll") and dt < 0.0
        if e.get("hide"): txt = "؟؟؟"
        fin = lambda s_: spr(("p", s_, size), lambda: price(s_, un, size)); s = fin(txt)
        q = clamp(dt / 0.22); sc = 1.7 - 0.7 * eo(q) if q < 1 else 1 + 0.06 * math.exp(-9 * (dt - 0.22)) * math.cos(26 * (dt - 0.22))
        wob = 9 * math.sin(t * 17) * math.exp(-3 * ((t * 1.1) % 1)) if e.get("hide") else 0
        xx = min(max(x0, s.shape[1] / 2 + 6), W - s.shape[1] / 2 - 6)
        if 0.12 < dt < 0.5 and not e.get("hide"):
            fl = np.zeros((H // 4, W // 4), np.float32); cv2.ellipse(fl, (int(xx / 4), int(y0 / 4)), (int(s.shape[1] / 7), int(s.shape[0] / 7)), 0, 0, 360, 1.0, -1); fl = cv2.resize(cv2.GaussianBlur(fl, (0, 0), 22), (W, H))[..., None] * (1 - (dt - 0.12) / 0.38) * 0.75
            fr[:] = np.clip(fr * (1 - fl) + np.array(A[::-1]) * fl, 0, 255).astype(np.uint8)
        put(fr, s, xx + wob, y0, fo * clamp(dt / 0.08), sc)
    elif e.get("roll") and t >= e["tp"] - 0.75:
        n = len(e["price"]); k = min(n - 1, int((t - e["tp"] + 0.75) / 0.75 * n)); dk = ((t - e["tp"] + 0.75) / 0.75 * n) % 1; s_ = e["price"][:k] + "؟" * (n - k)
        s = spr(("p", s_, size), lambda: price(s_, e.get("unit", "ريال"), size)); put(fr, s, min(max(x0, s.shape[1] / 2 + 6), W - s.shape[1] / 2 - 6), y0, 1, 0.92 + 0.10 * (1 - eo(dk)))
    return fr


def price(txt, un, size):
    """digits (LTR) then the unit on their left, one sprite"""
    d = fat("\u202d" + txt, size, A, B, 10); u = fat(un, size * 0.46, A, B, 8); ov = 46
    w = d.shape[1] + u.shape[1] - ov; h = d.shape[0]; o = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    o.alpha_composite(Image.fromarray(d.astype(np.uint8)), (u.shape[1] - ov, 0)); o.alpha_composite(Image.fromarray(u.astype(np.uint8)), (0, max(0, int(h * 0.60 - u.shape[0] / 2))))
    return np.asarray(o).astype(np.float32)


def cardpng(n):
    w, h, s = 470, 150, 2; o = Image.new("RGBA", (w * s + 80, h * s + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    sh = Image.new("RGBA", o.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 50, 40 + w * s, 50 + h * s), 34 * s, fill=(0, 0, 0, 150)); o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d.rounded_rectangle((40, 40, 40 + w * s, 40 + h * s), 34 * s, fill=(16, 14, 12, 235), outline=tuple(A) + (255,), width=6)
    th = CARD["th"].resize((126 * s, 126 * s)); mk = Image.new("L", th.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, th.width - 1, th.height - 1), 26 * s, fill=255)
    tx, ty = 40 + (w - 126 - 12) * s, 40 + 12 * s; o.paste(th, (tx, ty), mk)
    cx, cy = tx + 63 * s, ty + 66 * s                                         # lock
    d.arc((cx - 34, cy - 66, cx + 34, cy + 6), 180, 360, fill=(255, 255, 255), width=13); d.line((cx - 28, cy - 32, cx - 28, cy - 8), fill=(255, 255, 255), width=13); d.line((cx + 28, cy - 32, cx + 28, cy - 8), fill=(255, 255, 255), width=13)
    d.rounded_rectangle((cx - 48, cy - 12, cx + 48, cy + 58), 14, fill=tuple(A)); d.ellipse((cx - 10, cy + 8, cx + 10, cy + 28), fill=(20, 16, 10)); d.rectangle((cx - 4, cy + 22, cx + 4, cy + 42), fill=(20, 16, 10))
    rx = tx - 18 * s; d.text((rx, 40 + 46 * s), CARD.get("label", "السعر في الأخير"), font=F(TAJ, 40 * s), fill=(255, 255, 255), anchor="rm")
    num = {0: "الحين!", 1: "باقي قطعة", 2: "باقي قطعتين"}.get(n, f"باقي {n} قطع" if n < 11 else f"باقي {n} قطعة")
    d.text((rx, 40 + 104 * s), num, font=F(TAJ, 44 * s), fill=tuple(A), anchor="rm")
    return np.asarray(o.resize((o.width // s, o.height // s), Image.LANCZOS)).astype(np.float32)


def card(fr, t):
    n = None; last = CARD["t0"]
    for tt, v in CARD["left"]:
        if t >= tt: n, last = v, tt
    if n is None: n = CARD["left"][0][1]
    s = spr(("card", n), lambda: cardpng(n)); q = back((t - CARD["t0"]) / 0.35); ex = eo((t - CARD["t1"] + 0.25) / 0.25); pu = 1 + 0.09 * math.exp(-8 * (t - last)) if last > CARD["t0"] else 1
    put(fr, s, CARD.get("x", 60) + 235 - (1 - q) * 420, CARD.get("y", 335) + 75, 1 - ex, pu * (1 + 0.5 * ex))


def draw(fr, t):
    for e in SP:
        if e["t0"] <= t < e["t1"]: fr = spot(fr, e, t)
    if not fr.flags.writeable: fr = fr.copy()
    if CARD and CARD["t0"] <= t < CARD["t1"]: card(fr, t)
    return fr


if CARD:
    x0, y0, x1, y1 = CARD["img_box"]; im = next(frames(CARD["img_t"], CARD["img_t"] + 0.2))[y0:y1, x0:x1, ::-1]; s = min(im.shape[:2]); oy, ox = (im.shape[0] - s) // 2, (im.shape[1] - s) // 2
    CARD["th"] = Image.fromarray(im[oy:oy + s, ox:ox + s].copy()).resize((252, 252)).filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.6))
R = [float(v) for v in os.environ["T"].split(",")] if "T" in os.environ else None
need = [e for e in SP if (PRE is None or any(e["t0"] <= t < e["t1"] for t in PRE)) and (R is None or e["t1"] > R[0] and e["t0"] < R[1])]
for e in need: prep(e)
if PRE:
    for t in PRE: cv2.imwrite(f"{out}_{t}.png", draw(next(frames(t, t + 0.2)).copy(), t))
    sys.exit()
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src])); a, b = R or (0, dur)
au = [] if R else ["-i", src, "-map", "0:v", "-map", "1:a?", "-c:a", "copy"]
en = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"] + au + ["-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
for i, fr in enumerate(frames(a, b)): en.stdin.write(draw(fr, a + i / FPS).tobytes())
en.stdin.close(); en.wait()
