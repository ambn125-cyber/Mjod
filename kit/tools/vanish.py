"""Vanish: he snaps his fingers, a burst of real smoke covers him and the empty place (or the product standing there)
is left when it clears. Smoke = real clips on black (kit/smoke, Mixkit free licence), our own compositing.
usage: vanish.py in.mp4 out.mp4 cfg.json [preview_t,..]     (previews → out.mp4_<t>.png)
cfg: {"snap": 3.2  (or "auto", searched inside "find": [a,b] from the sharpest click in the audio),
      "plate": [a,b]  seconds of the SAME recording where the place is empty / holds the product
               (or "plate": "file.png|mp4" with the same framing),
      "start": 0, "hold": 3.0 seconds kept after the snap, "cut": 0.3 seconds from snap to the hidden cut,
      "clear": 1.5, "n": 60, "col": [232,230,228], "size": 1.0, "shake": 8, "seed": 4}
The phone must be on a stand: the plate is aligned + brightness matched to the snap frame, then faded in under the smoke.
It prints how much of the person the smoke hides at the cut (needs ≥ 97 %)."""
import sys, json, math, os, subprocess, glob, random
import numpy as np, cv2
inp, out, cfg = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
prev = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
W, H = 1080, 1920; w, h = W // 2, H // 2
HERE = os.path.dirname(os.path.abspath(__file__)); rng = random.Random(cfg.get("seed", 4))
def run(*c): return subprocess.run(c, capture_output=True, check=True).stdout
r = run("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", inp).decode().split()[0].strip(",").split("/")
FPS = min(60.0, float(r[0]) / float(r[1])); FPS = 30.0 if FPS > 31 or FPS < 20 else FPS
HAS_A = bool(run("ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", inp).strip())
VF = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}"
def frames(src, a, d, vf=VF, sz=(W, H), pix="bgr24", ch=3, loop=False):
    p = subprocess.Popen(["ffmpeg", "-v", "error", *(["-loop", "1"] if loop else ["-ss", f"{a:.3f}"]), "-t", f"{d:.3f}", "-i", src, "-an", "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", pix, "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    n = sz[0] * sz[1] * ch
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape((sz[1], sz[0], ch) if ch > 1 else (sz[1], sz[0]))
    p.stdout.close(); p.wait()

# --- the snap: sharpest high-frequency click in the window
snap = cfg.get("snap", "auto")
if snap == "auto":
    a, b = cfg.get("find", [0, 10])
    x = np.frombuffer(run("ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", inp, "-ac", "1", "-ar", "16000", "-af", "highpass=f=2500", "-f", "s16le", "-"), np.int16).astype(np.float32)
    e = np.sqrt(np.convolve(x * x, np.ones(80) / 80, "same"))[::80]
    before = np.array([np.median(e[max(0, i - 24):max(1, i - 2)]) for i in range(len(e))])
    after = np.array([e[i + 10:i + 30].mean() if i + 11 < len(e) else 1e9 for i in range(len(e))])
    snap = a + float(np.argmax(e * e / (before + after + 30))) * 0.005; print(f"snap found at {snap:.3f}s — check it on the frames")
S0, CUT, CLEAR, HOLD = cfg.get("start", 0.0), cfg.get("cut", 0.3), cfg.get("clear", 1.5), cfg.get("hold", 3.0)
cutT = snap + CUT; END = snap + HOLD
key = next(frames(inp, snap, 0.5)).copy()
from rembg import remove, new_session
def person(im): return np.array(remove(cv2.cvtColor(im, cv2.COLOR_BGR2RGB), session=SES, only_mask=True)).astype(np.float32) / 255
SES = new_session("u2net_human_seg")
mask = np.maximum(person(key), person(next(frames(inp, cutT - 0.03, 0.5))))
ys, xs = np.where(mask > 0.5)
if len(xs) < 500: sys.exit("no person found at the snap — check the time")
x0, x1, y0, y1 = np.percentile(xs, 1), np.percentile(xs, 99), np.percentile(ys, 1), np.percentile(ys, 99)
pw, ph = x1 - x0, y1 - y0; print(f"person box x {x0:.0f}-{x1:.0f}  y {y0:.0f}-{y1:.0f}")

# --- plate: align to the snap frame, match brightness on what is NOT the person
pl = cfg["plate"]; still = isinstance(pl, str) and pl.lower().endswith((".png", ".jpg", ".jpeg"))
psrc, pa, pb = (inp, *pl) if isinstance(pl, list) else (pl, 0.0, 1e9)
plate = [f.copy() for f in frames(psrc, pa, min(HOLD + 0.2, pb - pa), loop=still)]
if not plate: sys.exit("plate has no frames")
bg = (cv2.dilate(mask, np.ones((61, 61))) < 0.1).astype(np.uint8)
g1, g2 = [cv2.resize(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY), (w, h)) for i in (key, plate[0])]
M = np.eye(2, 3, dtype=np.float32)
try:
    cc, M = cv2.findTransformECC(g1, g2, M, cv2.MOTION_EUCLIDEAN, (3, 80, 1e-5), cv2.resize(bg, (w, h), interpolation=cv2.INTER_NEAREST), 5)
    M[:, 2] *= 2; sh = float(np.hypot(*M[:, 2])); print(f"plate alignment: match {cc:.3f}, moved {sh:.1f}px")
    if cc < 0.6 or sh > 160: print("!! the phone moved a lot between the two shots — look at the cut"); M = np.eye(2, 3, dtype=np.float32) if cc < 0.6 else M
except cv2.error: print("!! could not align the plate — used as is"); M = np.eye(2, 3, dtype=np.float32)
warp = lambda f: cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
sel = bg > 0; p0 = warp(plate[0])
gain = np.clip((key[sel].astype(np.float32).mean(0) + 1) / (p0[sel].astype(np.float32).mean(0) + 1), 0.7, 1.4) if sel.sum() > 20000 else np.ones(3)
print("plate brightness gain", np.round(gain, 3))
def plate_at(t):
    i = int(round((t - cutT + 0.1) * FPS)); n = len(plate); i = max(i, 0)
    if i >= n: k = i % max(1, 2 * n - 2); i = k if k < n else 2 * n - 2 - k   # play back and forth if it is short
    return np.clip(warp(plate[i]).astype(np.float32) * gain, 0, 255)

# --- smoke
TEX = []
for f in sorted(glob.glob(os.path.join(HERE, "..", "smoke", "*.mp4"))):
    fr = np.stack(list(frames(f, 0, 10, "scale=480:270,fps=30", (480, 270), "gray", 1))).astype(np.float32) / 255
    fr = np.clip((fr - 0.03) / max(0.2, np.percentile(fr, 97) - 0.03), 0, 1); TEX.append((os.path.basename(f), fr))
def noise(sw, sh, cells, seed):
    r = np.random.RandomState(seed); return cv2.resize(r.rand(int(cells * sh / sw) + 2, cells + 2).astype(np.float32), (sw, sh), interpolation=cv2.INTER_CUBIC)
yy, xx = np.mgrid[0:270, 0:480].astype(np.float32); rad = np.hypot((xx - 240) / 240, (yy - 135) / 135)
FEA = []
for s in range(6):   # feather broken by noise: no straight edges from the clip borders
    n = 0.6 * noise(480, 270, 5, s) + 0.4 * noise(480, 270, 13, s + 50); q = np.clip((0.95 - rad - 0.55 * (n - 0.35)) / 0.42, 0, 1); q *= np.clip((1 - rad) / 0.15, 0, 1); FEA.append(q * q * (3 - 2 * q))
idx = np.flatnonzero(cv2.resize(mask, (w, h)).ravel() > 0.5); P = []
SZ = cfg.get("size", 1.0); base = max(pw, ph * 0.42) / 2 * SZ
N = cfg.get("n", 60)
for i in range(N):
    j = idx[int(rng.random() * len(idx))]; px, py = j % w, j // w; front = i >= N * 0.45
    ang = math.atan2(py - (y0 + y1) / 4, px - (x0 + x1) / 4 + 1e-3) + rng.uniform(-0.5, 0.5)
    P.append(dict(x=px, y=py, vx=math.cos(ang) * rng.uniform(0.25, 1.0) * base, vy=math.sin(ang) * rng.uniform(0.15, 0.6) * base - rng.uniform(0.1, 0.45) * base,
        s=base * (rng.uniform(0.75, 1.15) if not front else rng.uniform(0.42, 0.8)), t=rng.uniform(0, 0.10 if not front else 0.16), life=CUT + CLEAR * rng.uniform(0.62, 1.0),
        k=rng.randrange(len(TEX)), o=rng.randrange(60), sp=rng.uniform(0.7, 1.4), fl=rng.random() < 0.5, r=rng.uniform(0, 360), dr=rng.uniform(-22, 22), f=rng.randrange(6), sh=rng.uniform(0.80, 1.0), a=rng.uniform(0.75, 1.0)))
COL = np.array(cfg.get("col", [232, 230, 228])[::-1], np.float32)
amb = float(cv2.cvtColor(key, cv2.COLOR_BGR2GRAY).mean()) / 255; COL = COL * min(1.0, 0.72 + 0.6 * amb)   # smoke is lit by the room
ms = cv2.resize(mask, (w, h)); d = int(max(9, base * 0.16)) | 1
BODY = cv2.GaussianBlur(cv2.dilate(ms, np.ones((d, d))), (0, 0), base * 0.10); BODY = np.clip(BODY * 1.35, 0, 1)
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
sm = lambda x: (lambda v: v * v * (3 - 2 * v))(min(max(x, 0.0), 1.0))
YY = np.arange(h, dtype=np.float32)[:, None]
def SHADE(p, cx, cy): return 1.03 - 0.17 * np.clip((YY - cy) / (p["s"] * 1.2) + 0.5, 0, 1)   # lit from above: volume
def smoke(u):   # u = seconds after the snap → premultiplied colour, alpha (half size)
    A = np.zeros((h, w), np.float32); C = np.zeros((h, w), np.float32)
    def over(a, c):
        nonlocal A, C
        C = c * a + C * (1 - a); A = a + A * (1 - a)
    def puff(p):
        v = u - p["t"]
        if v <= 0 or v >= p["life"]: return
        g = ease(v / 0.42); s = p["s"] * (0.30 + 0.85 * g + 0.22 * v); op = p["a"] * sm(v / 0.09) * (1 - sm((v - CUT * 0.9) / (p["life"] - CUT * 0.9)))
        cx = p["x"] + p["vx"] * (0.75 * g + 0.16 * v); cy = p["y"] + p["vy"] * (0.75 * g + 0.16 * v) - 34 * v * v
        nm, tx = TEX[p["k"]]; m = len(tx); i = (p["o"] + v * 30 * p["sp"]) % (2 * m - 2); i = i if i < m else 2 * m - 2 - i; t = tx[int(min(i, m - 1))]
        if p["fl"]: t = t[:, ::-1]
        age = sm((v - CUT) / max(0.3, p["life"] - CUT)); al = np.clip(t * (1.9 - 0.7 * age) - 0.22 * age, 0, 1) * FEA[p["f"]] * op
        R = cv2.getRotationMatrix2D((240, 135), p["r"] + p["dr"] * v, s / 150); R[0, 2] += cx - 240; R[1, 2] += cy - 135
        a = cv2.warpAffine(al, R, (w, h), flags=cv2.INTER_LINEAR); c = cv2.warpAffine(t.copy(), R, (w, h), flags=cv2.INTER_LINEAR)
        over(a, p["sh"] * (0.74 + 0.26 * c) * SHADE(p, cx, cy))
    nb = int(N * 0.45)
    for p in P[:nb]: puff(p)
    if u < CUT + 0.75:   # dense heart: the person is fully inside it at the cut, whatever the puffs do
        t = TEX[0][1][int(20 + u * 30) % len(TEX[0][1])]; t2 = TEX[1 % len(TEX)][1][int(40 + u * 26) % len(TEX[1 % len(TEX)][1])]
        tx = cv2.GaussianBlur(0.5 * cv2.resize(t, (w, h)) + 0.5 * cv2.resize(t2[:, ::-1], (w, h)), (0, 0), 2)
        gate = np.clip(sm(u / (CUT * 0.82)) * 1.6 - (1 - tx) * 0.6, 0, 1)
        fade = np.clip(1.55 - 1.55 * sm((u - CUT - 0.07) / 0.62) - (1 - tx) * 0.55 * sm((u - CUT - 0.05) / 0.2), 0, 1)
        up = np.float32([[1 + 0.10 * u, 0, -0.05 * u * w], [0, 1 + 0.10 * u, -(0.05 * h + 40) * u]])
        over(np.clip(cv2.warpAffine(BODY, up, (w, h)) * gate * fade, 0, 1), 0.80 + 0.14 * tx)
    for p in P[nb:]: puff(p)
    return C, A
def comp(base_f, u):
    C, A = smoke(u); C = cv2.resize(C, (W, H), interpolation=cv2.INTER_CUBIC); A = np.clip(cv2.resize(A, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1)
    return base_f * (1 - A[..., None]) + np.clip(C, 0, 1)[..., None] * COL, A
SHK = cfg.get("shake", 8)
def frame(t, src):
    u = t - snap; f = src.astype(np.float32) if src is not None else None
    k = min(max((t - (cutT - 0.05)) / 0.10, 0), 1)
    if k > 0: q = plate_at(t); f = q if (k >= 1 or f is None) else f * (1 - k) + q * k
    if 0 < u < CUT + CLEAR: f, _ = comp(f, u)
    if 0 < u < 0.45 and SHK:
        e = SHK * (1 - u / 0.45) ** 2; m = np.float32([[1.012, 0, -0.006 * W + e * math.sin(u * 95)], [0, 1.012, -0.006 * H + e * math.cos(u * 80)]])
        z = (1 - u / 0.45); m[0, 0] = m[1, 1] = 1 + 0.012 * z; m[0, 2] = -0.006 * W * z + e * math.sin(u * 95); m[1, 2] = -0.006 * H * z + e * math.cos(u * 80)
        f = cv2.warpAffine(f, m, (W, H), borderMode=cv2.BORDER_REFLECT)
    return np.clip(f, 0, 255).astype(np.uint8)
_, A = comp(np.zeros((H, W, 3), np.float32), CUT - 0.03); cov = float((A[mask > 0.5] > 0.93).mean()); print(f"person hidden at the cut: {cov*100:.1f}%", "" if cov >= .97 else "!! raise n / size")
if prev:
    for t in prev:
        s = next(frames(inp, t, 0.5)) if t < cutT + 0.08 else None
        cv2.imwrite(f"{out}_{t}.png", frame(t, s))
    sys.exit()
cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
if HAS_A:   # his voice untouched up to just after the snap, then the empty shot's own room sound
    a1 = snap + 0.22 - S0; rest = END - snap - 0.22; cmd += ["-i", inp]
    f = f"[1:a]atrim={S0}:{snap+0.22},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=out:st={a1-0.05}:d=0.05[a];"
    if isinstance(pl, list): f += f"[1:a]atrim={pa}:{pb},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.05,apad,atrim=0:{rest}[b];"
    else: f += f"anullsrc=r=48000:cl=stereo,atrim=0:{rest}[b];"
    cmd += ["-filter_complex", f + "[a][b]concat=n=2:v=0:a=1[o]", "-map", "0:v", "-map", "[o]", "-c:a", "aac", "-b:a", "192k"]
cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE); it = frames(inp, S0, cutT + 0.1 - S0); n = int(round((END - S0) * FPS))
for i in range(n):
    s = next(it, None); p.stdin.write(frame(S0 + i / FPS, s).tobytes())
p.stdin.close(); p.wait(); print("ok", out, n, "frames")
