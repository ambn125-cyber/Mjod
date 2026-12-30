#!/usr/bin/env python3
"""41 «بطاقة معلّقة»: a paper showroom tag hooks onto the piece itself, swings like a real one (pendulum driven by the camera move),
shows the item name, then flips to the price when he says it. The picture under it is untouched: no dimming, no outline.
  python3 -I kit/tools/hang_tag.py in.mp4 out.mp4 fonts_dir cfg.json [t,t,..]      (times = preview PNGs only; env T="a,b" renders that range, no audio, so parts run side by side)
cfg {"tags":[{"t0","t1" (the shot), "ref": frame time where x,y was read, "x","y" hook point on the piece (edge, knob, handle),
     "r":380 tracking radius, "tn" tag drops in, "name":["طاولة","مع 4 كراسي"], "small":"طاولة مع 4 كراسي", "old":"2210","ts" strike time,
     "price":"699","tp" flip time, "unit":"ريال", "sale":true (red price), "scale":1, "string":78}]}"""
import json, math, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

src, out, FD, cfgp = sys.argv[1:5]
PRE = [float(v) for v in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
TAGS = json.load(open(cfgp))["tags"]; W, H, FPS, S = 1080, 1920, 30, 2
clamp = lambda v: max(0.0, min(1.0, v))
eo = lambda p: 1 - (1 - clamp(p)) ** 3
F = lambda n, s: ImageFont.truetype(f"{FD}/{n}", int(s * S))
BLK, BOLD, PLEX = "Tajawal-Black.ttf", "Tajawal-ExtraBold.ttf", "IBMPlexSansArabic-Bold.ttf"
CW, CH, PAD = 340, 372, 40
INK, RED, GREY = (34, 30, 28), (214, 32, 42), (120, 112, 104)


def frames(t0, t1):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0:.4f}", "-t", f"{t1 - t0:.4f}", "-i", src, "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


def track(e):
    """hook point per frame: points round it followed out from the ref frame both ways, similarity fit (RANSAC drops the hand)"""
    fs = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in frames(e["t0"], e["t1"])]; i0 = min(len(fs) - 1, max(0, round((e["ref"] - e["t0"]) * FPS)))
    mk = np.zeros((H, W), np.uint8); cv2.circle(mk, (int(e["x"]), int(e["y"])), e.get("r", 380), 255, -1)
    p0 = cv2.goodFeaturesToTrack(fs[i0], 500, 0.004, 9, mask=mk); lk = dict(winSize=(31, 31), maxLevel=4); P = [None] * len(fs); hp = np.array([[[e["x"], e["y"]]]], np.float32)
    for order in (range(i0, len(fs)), range(i0, -1, -1)):
        a, b, prev = p0.copy(), p0.copy(), None; last = (float(e["x"]), float(e["y"]), 1.0)
        for i in order:
            if prev is not None and len(b) > 7:
                n, ok, _ = cv2.calcOpticalFlowPyrLK(fs[prev], fs[i], b, None, **lk); r, ok2, _ = cv2.calcOpticalFlowPyrLK(fs[i], fs[prev], n, None, **lk)
                g = (ok[:, 0] == 1) & (ok2[:, 0] == 1) & (np.abs(r - b).max(axis=(1, 2)) < 1.5); a, b = a[g], n[g]
                if len(b) > 7:
                    M, inl = cv2.estimateAffinePartial2D(a, b, ransacReprojThreshold=9)
                    if M is not None: q = cv2.transform(hp, M)[0, 0]; last = (float(q[0]), float(q[1]), float(np.hypot(M[0, 0], M[1, 0])))
            P[i] = last; prev = i
    P = np.array(P); k = np.exp(-np.arange(-4, 5) ** 2 / 5.0); k /= k.sum()
    return np.stack([np.convolve(np.pad(P[:, c], 4, mode="edge"), k, "valid") for c in range(3)], 1)


def card(draw_fn):
    w, h = CW * S, CH * S; q = PAD * S; m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); c = 58 * S     # clipped top corners like a real hang tag
    d.polygon([(c, 0), (w - c, 0), (w, c), (w, h - 20 * S), (w - 20 * S, h), (20 * S, h), (0, h - 20 * S), (0, c)], fill=255)
    d.ellipse((0, h - 40 * S, 40 * S, h), fill=255); d.ellipse((w - 40 * S, h - 40 * S, w, h), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(5 * S)).point(lambda v: max(0, min(255, (v - 118) * 14)))
    g = np.linspace(0, 1, h)[:, None, None]; rng = np.random.default_rng(3); grain = cv2.GaussianBlur(rng.normal(0, 9, (h, w)).astype(np.float32), (0, 0), 1.2)[..., None]
    paper = np.array([254, 251, 245]) * (1 - g) + np.array([241, 235, 224]) * g + grain; im = Image.fromarray(np.broadcast_to(np.clip(paper, 0, 255), (h, w, 3)).astype(np.uint8).copy()).convert("RGBA")
    d = ImageDraw.Draw(im); inn = 13 * S; c2 = c + 2 * S
    d.line([(c2, inn), (w - c2, inn), (w - inn, c2), (w - inn, h - inn), (inn, h - inn), (inn, c2), (c2, inn)], fill=(200, 170, 110), width=int(2.4 * S), joint="curve")
    draw_fn(im, d); d = ImageDraw.Draw(im); x, y = w // 2, 44 * S
    d.ellipse((x - 17 * S, y - 17 * S, x + 17 * S, y + 17 * S), fill=(186, 146, 74)); d.ellipse((x - 15 * S, y - 15 * S, x + 12 * S, y + 12 * S), fill=(226, 194, 122)); d.ellipse((x - 9 * S, y - 9 * S, x + 9 * S, y + 9 * S), fill=(60, 46, 34))
    im.putalpha(m); o = Image.new("RGBA", (w + 2 * q, h + 2 * q), (0, 0, 0, 0)); o.paste(im, (q, q)); return o


def text(d, s, fn, size, cy, col, maxw=CW - 50):
    f = F(fn, size)
    while f.getlength(s) > maxw * S: size *= 0.97; f = F(fn, size)
    b = f.getbbox(s); w = b[2] - b[0]; d.text((CW * S / 2 - w / 2 - b[0], cy * S - (b[1] + b[3]) / 2), s, font=f, fill=col); return w / S


def front(e, st):
    def fn(im, d):
        n = e["name"]
        if e.get("old"):
            text(d, n[0], PLEX, 62, 120, INK); text(d, "كان", BOLD, 46, 188, GREY); w = text(d, e["old"], BLK, 118, 258, INK); text(d, e.get("unit", "ريال"), BOLD, 46, 330, GREY)
            if st > 0: x0, x1 = CW / 2 - w / 2 - 16, CW / 2 + w / 2 + 16; d.line([(x1 * S, 232 * S), ((x1 - (x1 - x0) * st) * S, (232 + 52 * st) * S)], fill=RED, width=12 * S)
        elif len(n) > 1: text(d, n[0], PLEX, 92, 160, INK); text(d, n[1], PLEX, 58, 268, GREY)
        else: text(d, n[0], PLEX, 92, 210, INK)
    return card(fn)


def back(e):
    def fn(im, d):
        text(d, e.get("small", " ".join(e["name"])), PLEX, 42, 108, INK, CW - 60); d.line([(70 * S, 146 * S), ((CW - 70) * S, 146 * S)], fill=(200, 170, 110), width=2 * S)
        text(d, e["price"], BLK, 172, 225, RED if e.get("sale") else INK, CW - 46); text(d, e.get("unit", "ريال"), BOLD, 56, 320, RED if e.get("sale") else INK)
    return card(fn)


def prep(e):
    e["P"] = track(e); n = len(e["P"]); i1 = max(0, round((e["tn"] - e["t0"]) * FPS)); ifl = round((e["tp"] - e["t0"]) * FPS)
    ax = np.gradient(np.gradient(e["P"][:, 0])) * FPS * FPS; th, v = 0.55, 0.0; w0 = 2 * math.pi * 1.05; e["th"] = np.zeros(n)
    for i in range(i1, n):
        if i == ifl: v += 1.5
        for _ in range(4): v += (-w0 * w0 * math.sin(th) - 2 * 0.13 * w0 * v - np.clip(ax[i], -2500, 2500) / 650) / (FPS * 4); th += v / (FPS * 4)
        e["th"][i] = th = max(-0.7, min(0.7, th))
    e["B"] = back(e); e["FR"] = {}


def over(fr, L, al=1.0):
    k = L[..., 3:].astype(np.float32) / 255 * al; ys, xs = np.nonzero(k[..., 0] > 0.002)
    if len(ys) == 0: return
    s = np.s_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; fr[s] = (fr[s] * (1 - k[s]) + L[s][..., :3] * k[s]).astype(np.uint8)


def draw(fr, e, i, t):
    if t < e["tn"]: return fr
    fr = fr.copy(); x, y, z = e["P"][i]; th = e["th"][i]; p = (t - e["tn"]) / 0.3
    sc = e.get("scale", 1.0) * (0.55 + 0.45 * z) * (1 + 2.2 * (clamp(p) - 1) ** 3 + 1.2 * (clamp(p) - 1) ** 2); st = e.get("string", 78) * sc
    f = clamp((t - e["tp"] + 0.12) / 0.4); f = f * f * (3 - 2 * f); ang = math.pi * f; sx = max(0.03, abs(math.cos(ang)))
    if f < 0.5:
        k = round(eo((t - e["ts"]) / 0.3) * 12) / 12 if e.get("old") else 0
        if k not in e["FR"]: e["FR"][k] = front(e, k)
        sp = e["FR"][k]
    else: sp = e["B"]
    sp = np.asarray(sp).astype(np.float32); c, s = math.cos(th), math.sin(th)          # local axes: down the string = (−s·, c)
    ox, oy = (CW / 2 + PAD) * S, (44 + PAD) * S; k = sc / S
    ex, ey = x - s * st, y + c * st; hw = CW / 2 * sc + 26; ex = min(max(ex, hw), W - hw)          # eyelet; the string leans rather than let the card leave the frame
    M = np.array([[c * k * sx, -s * k, 0], [s * k * sx, c * k, 0]]); M[:, 2] = np.array([ex, ey]) - M[:, :2] @ np.array([ox, oy])
    pre = sp.copy(); a = pre[..., 3:] / 255; pre[..., :3] *= a; L = cv2.warpAffine(pre, M, (W, H), flags=cv2.INTER_AREA); al = L[..., 3:]; L[..., :3] = np.where(al > 0.5, L[..., :3] / np.maximum(al, 0.5) * 255, 0)
    L[..., :3] *= 0.80 + 0.20 * sx
    sh = cv2.GaussianBlur(cv2.warpAffine(L[..., 3], np.float32([[1, 0, 14 * sc], [0, 1, 20 * sc]]), (W, H)), (0, 0), 13); SH = np.zeros((H, W, 4), np.float32); SH[..., 3] = sh * 0.42; over(fr, SH)
    over(fr, np.clip(L, 0, 255))
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cv); q = 3; bx = (max(0, int(min(x, ex)) - 40), max(0, int(min(y, ey)) - 40)); z_ = Image.new("RGBA", (160 * q, int(st + 90) * q), (0, 0, 0, 0)); d = ImageDraw.Draw(z_)
    T = lambda px, py: ((px - bx[0]) * q, (py - bx[1]) * q)
    for o, col, wd in ((2, (40, 28, 18, 150), 6), (0, (176, 134, 72, 255), 5)):
        for sgn in (-1, 1): d.line([T(x + sgn * 5 * sx, y + o), T(ex + sgn * 6 * sx, ey + o - 2)], fill=col, width=wd * q // 2)
    r = 8 * sc; d.ellipse((*T(x - r - 1.5, y - r - 1.5), *T(x + r + 1.5, y + r + 1.5)), fill=(90, 62, 28, 255)); d.ellipse((*T(x - r, y - r), *T(x + r, y + r)), fill=(232, 200, 128, 255)); d.ellipse((*T(x - r * 0.55, y - r * 0.6), *T(x + r * 0.1, y + r * 0.05)), fill=(255, 246, 220, 255))
    z_ = z_.resize((z_.width // q, z_.height // q), Image.LANCZOS); cv.paste(z_, bx); over(fr, np.asarray(cv).astype(np.float32))
    return fr


RA = [round(float(v) * FPS) for v in os.environ["T"].split(",")] if os.environ.get("T") else None
if RA: TAGS = [e for e in TAGS if e["t0"] * FPS < RA[1] and e["t1"] * FPS > RA[0]]
for e in TAGS: prep(e)
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "stream=duration", "-select_streams", "v", "-of", "csv=p=0", src]).decode().split()[0].strip(","))
enc = None if PRE else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", src, "-map", "0:v", *([] if RA else ["-map", "1:a?"]), "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                                         "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", out], stdin=subprocess.PIPE)
want = {round(t * FPS) for t in PRE} if PRE else None; n = 0
for fr in frames(0, dur + 0.1):
    t = n / FPS
    if RA and n >= RA[1]: break
    if (not RA or n >= RA[0]) and (want is None or n in want):
        for e in TAGS:
            i = n - round(e["t0"] * FPS)
            if e["t0"] - 1e-6 <= t < e["t1"] and 0 <= i < len(e["P"]): fr = draw(fr, e, i, t)
        if want: Image.fromarray(fr).save(f"{out}_{t:.2f}.png")
        else: enc.stdin.write(fr.tobytes())
    n += 1
if enc: enc.stdin.close(); enc.wait()
print("done", n)
