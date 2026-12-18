"""Speed lines behind moving karts/cars (Hot Wheels league video).
usage: python3 -I speedlines.py src out cfg.json [preview_times]
cfg: {"ranges": [[t0, t1], ...], "col": [255,255,255], "acc": [255,110,20], "thr": 1.2, "minarea": 25}
Optical flow (Farneback) on a 1/4-size frame, camera motion removed (median flow), moving blobs = karts;
streaks drawn from each kart's trailing edge, opposite to its motion, fading out. Audio is copied."""
import sys, json, subprocess, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

src, out, cfgp = sys.argv[1:4]
prev_t = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
cfg = json.load(open(cfgp))
R = cfg["ranges"]; COL = tuple(cfg.get("col", [255, 255, 255])); ACC = tuple(cfg.get("acc", [255, 110, 20]))
THR = cfg.get("thr", 1.2); MINA = cfg.get("minarea", 25); S = 4

cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS) or 30
W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
rng = np.random.default_rng(3)
OFFS = rng.uniform(-1, 1, 7); LENS = rng.uniform(0.55, 1.0, 7)


def active(t): return any(a <= t <= b for a, b in R)


def blobs(pg, g):
    fl = cv2.calcOpticalFlowFarneback(pg, g, None, 0.5, 3, 15, 3, 5, 1.2, 0)
    fl = fl - np.median(fl.reshape(-1, 2), axis=0)
    mag = np.linalg.norm(fl, axis=2)
    m = (mag > THR).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    res = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < MINA or a > 0.25 * m.size: continue
        v = fl[lab == i].mean(axis=0); sp = float(np.linalg.norm(v))
        if sp < max(THR, cfg.get("minsp", 2.5)): continue
        res.append(dict(c=cen[i] * S, w=max(w, h) * S, v=v, sp=sp, a=a, m=(lab == i)))
    return sorted(res, key=lambda b: -b["a"])[:cfg.get("maxk", 2)]


def draw(fr, bl, phase):
    img = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).convert("RGBA")
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for b in bl:
        dx, dy = -b["v"] / b["sp"]          # trailing direction
        px, py = -dy, dx                     # perpendicular
        half = b["w"] * 0.45
        L = min(2.2 * b["w"], max(1.2 * b["w"], b["sp"] * S * 12), 520)
        cx, cy = b["c"][0] + dx * half * 0.15, b["c"][1] + dy * half * 0.15
        for k in range(len(OFFS)):
            o = OFFS[k] * half * 0.9; ln = L * LENS[k] * (0.85 + 0.15 * math.sin(phase * 3 + k))
            sx, sy = cx + px * o, cy + py * o
            col = ACC if k % 3 == 0 else COL
            seg = 8
            for s in range(seg):          # fade out along the streak
                a0, a1 = s / seg, (s + 1) / seg
                al = int(250 * (1 - a0) ** 1.2)
                wd = max(3, int((14 if k % 3 == 0 else 10) * (1 - a0 * 0.6)))
                d.line([(sx + dx * ln * a0, sy + dy * ln * a0), (sx + dx * ln * a1, sy + dy * ln * a1)], fill=col + (al,), width=wd)
    if bl:   # streaks go BEHIND the kart: cut them where the moving kart is
        km = np.zeros((H // S, W // S), np.uint8)
        for b in bl: km |= b["m"].astype(np.uint8)
        km = cv2.dilate(km, np.ones((3, 3), np.uint8))
        km = cv2.GaussianBlur(cv2.resize(km * 255, (W, H), interpolation=cv2.INTER_LINEAR), (21, 21), 0)
        a = np.asarray(ov.split()[3]).astype(float) * (1 - km / 255.0)
        ov.putalpha(Image.fromarray(a.astype(np.uint8)))
    glow = ov.filter(ImageFilter.GaussianBlur(6))
    img.alpha_composite(glow); img.alpha_composite(ov)
    return cv2.cvtColor(np.asarray(img.convert("RGB")), cv2.COLOR_RGB2BGR)


def small(fr): return cv2.cvtColor(cv2.resize(fr, (W // S, H // S)), cv2.COLOR_BGR2GRAY)


if prev_t:
    for t in prev_t:
        cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, round(t * fps) - 1))
        _, a = cap.read(); _, b = cap.read()
        bl = blobs(small(a), small(b)) if active(t) else []
        print(t, [(int(x["c"][0]), int(x["c"][1]), round(x["sp"], 1)) for x in bl])
        cv2.imwrite(f"{out}_{t:.2f}.png", draw(b, bl, t))
    sys.exit()

ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                       "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", out],
                      stdin=subprocess.PIPE)
pg = None; i = 0; last = []
while True:
    ok, fr = cap.read()
    if not ok: break
    t = i / fps; g = small(fr)
    if active(t) and pg is not None:
        bl = blobs(pg, g)
        # smooth: blend with the nearest blob from the last frame
        for b in bl:
            if last:
                q = min(last, key=lambda q: np.linalg.norm(q["c"] - b["c"]))
                if np.linalg.norm(q["c"] - b["c"]) < 120:
                    b["v"] = 0.6 * b["v"] + 0.4 * q["v"]; b["sp"] = float(np.linalg.norm(b["v"])); b["c"] = 0.7 * b["c"] + 0.3 * q["c"]
        last = bl
        fr = draw(fr, bl, t)
    else:
        last = []
    ff.stdin.write(fr.tobytes()); pg = g; i += 1
ff.stdin.close(); ff.wait()
