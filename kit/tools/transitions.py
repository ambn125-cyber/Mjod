#!/usr/bin/env python3
"""Transition pack — post pass on a finished or raw video (audio copied untouched).

usage: transitions.py in.mp4 out.mp4 cfg.json [preview_t,..]
       transitions.py --still photo.jpg out.mp4 [dur=3] [in|out|left|right]   (Ken Burns slow zoom)

cfg = {"fx": [
  {"k": "spin",   "t": 2.8, "dur": 0.4, "dir": 1},         # rotate out of shot A, rotate into shot B (cut at t)
  {"k": "glitch", "t": 6.8, "dur": 0.3},                    # RGB split + sliced bands around the cut
  {"k": "logo",   "t": 8.8, "logo": "kit/brands/x/logo.png", "dur": 0.6},  # logo pops, grows, shot B shows through it
  {"k": "shake",  "t": [1.0, 4.4], "amp": 28, "dur": 0.35}, # punch shake on hits (price lands, beat)
  {"k": "ramp",   "a": 12.0, "b": 14.0, "slow": 0.3},       # speed ramp: slow-mo on the hit then catch up (same length)
  {"k": "zoom",   "t0": 5.0, "t1": 7.0, "to": 1.12}         # slow push-in inside one shot
]}
Logo silhouette = the logo's alpha; if the logo has no alpha, its non-white pixels.
"""
import sys, json, math, subprocess
import numpy as np, cv2


def probe(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height,r_frame_rate,nb_frames:format=duration", "-of", "json", path])
    d = json.loads(out); s = d["streams"][0]; a, b = s["r_frame_rate"].split("/")
    fps = float(a) / float(b); dur = float(d["format"]["duration"])
    return int(s["width"]), int(s["height"]), fps, int(round(dur * fps))


class Reader:
    """Sequential decoder with a frame cache, so effects can look back (ramp) or ahead (logo)."""
    def __init__(self, path, n):
        self.cap = cv2.VideoCapture(path); self.cache = {}; self.next = 0; self.n = n
    def get(self, i):
        i = max(0, min(self.n - 1, i))
        while self.next <= i:
            ok, f = self.cap.read()
            if not ok:
                self.n = self.next; i = min(i, self.n - 1); break
            self.cache[self.next] = f; self.next += 1
        return self.cache[i] if i in self.cache else self.cache[max(self.cache)]
    def drop_before(self, i):
        for k in [k for k in self.cache if k < i]:
            del self.cache[k]


def ease_in(u): return u * u * u
def ease_out(u): return 1 - (1 - u) ** 3


def rot(img, ang, sc):
    h, w = img.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, sc)
    return cv2.warpAffine(img, M, (w, h), borderMode=cv2.BORDER_REFLECT)


def spin_frame(R, i, fps, t, dur, d):
    c = int(round(t * fps)); half = dur / 2; tt = i / fps
    if tt < t:  # leaving A
        u = (tt - (t - half)) / half; e = ease_in(u)
        src = R.get(i); ang = d * 180 * e
    else:
        u = (tt - t) / half; e = 1 - ease_out(u)
        src = R.get(i); ang = -d * 180 * e
    sc = 1 + 0.6 * math.sin(math.pi * min(1, abs(ang) / 180))
    # motion blur: average a few rotations along the path
    n = 5; acc = np.zeros(src.shape, np.float32)
    for k in range(n):
        acc += rot(src, ang - d * k * 6 * (abs(ang) / 180 + 0.05), sc).astype(np.float32)
    return (acc / n).astype(np.uint8)


def glitch_frame(img, i, strength):
    rng = np.random.default_rng(i * 7919)
    h, w = img.shape[:2]; out = img.copy(); s = int(40 * strength)
    if s > 0:
        b, g, r = cv2.split(img)
        out = cv2.merge([np.roll(b, -s, 1), g, np.roll(r, s, 1)])
        for _ in range(int(10 * strength) + 2):
            y0 = int(rng.integers(0, h - 20)); hh = int(rng.integers(12, 120))
            out[y0:y0 + hh] = np.roll(out[y0:y0 + hh], int(rng.integers(-120, 120) * strength), 1)
        lines = np.zeros_like(out); lines[::4] = 30
        out = cv2.subtract(out, lines)
    return out


_logo_cache = {}
def logo_mask(path, ink=False):
    """silhouette = the logo's alpha (a card logo grows as its card); ink=True keeps only the non-white ink."""
    key = (path, ink)
    if key in _logo_cache: return _logo_cache[key]
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    rgb = im[:, :, :3]
    a = im[:, :, 3] if im.shape[2] == 4 else np.full(rgb.shape[:2], 255, np.uint8)
    if ink: a = np.where((rgb.min(2) < 200) & (a > 128), 255, 0).astype(np.uint8)
    ys, xs = np.where(a > 0); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    a = cv2.GaussianBlur(a[y0:y1, x0:x1], (3, 3), 0); col = rgb[y0:y1, x0:x1]
    _logo_cache[key] = (a, col); return a, col


def place(mask, col, W, H, scale, cy):
    h, w = mask.shape; nw, nh = max(2, int(w * scale)), max(2, int(h * scale))
    m = cv2.resize(mask, (nw, nh), interpolation=cv2.INTER_LINEAR); c = cv2.resize(col, (nw, nh))
    M = np.zeros((H, W), np.uint8); C = np.zeros((H, W, 3), np.uint8)
    x0 = (W - nw) // 2; y0 = int(cy - nh / 2)
    sx0, sy0 = max(0, -x0), max(0, -y0); dx0, dy0 = max(0, x0), max(0, y0)
    cw, ch = min(nw - sx0, W - dx0), min(nh - sy0, H - dy0)
    if cw > 0 and ch > 0:
        M[dy0:dy0 + ch, dx0:dx0 + cw] = m[sy0:sy0 + ch, sx0:sx0 + cw]
        C[dy0:dy0 + ch, dx0:dx0 + cw] = c[sy0:sy0 + ch, sx0:sx0 + cw]
    return M, C


def logo_frame(R, i, fps, fx, W, H):
    """logo card pops in above the head, then grows to fill the frame and the next shot shows inside it."""
    t = fx["t"]; dur = fx.get("dur", 0.7); tt = i / fps
    a, col = logo_mask(fx["logo"], fx.get("ink", False))
    base = fx.get("w", 0.5) * W / a.shape[1]; cy0 = fx.get("cy", 0.3) * H
    t_pop, t_grow, t_end = t - dur, t - dur * 0.45, t + dur * 0.45
    A = R.get(i)
    if tt < t_grow:
        u = min(1, (tt - t_pop) / (t_grow - t_pop))
        s = base * (0.2 + 0.8 * (1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2))   # back-out overshoot
        M, C = place(a, col, W, H, s, cy0); m = (M.astype(np.float32) / 255)[..., None]
        sh = cv2.GaussianBlur(np.roll(M, 18, 0), (61, 61), 0).astype(np.float32)[..., None] / 255 * 0.45
        out = A.astype(np.float32) * (1 - sh)
        return (out * (1 - m) + C.astype(np.float32) * m).astype(np.uint8)
    u = min(1, (tt - t_grow) / (t_end - t_grow)); e = ease_in(u)
    s = base * math.exp(math.log(fx.get("grow", 14)) * e); cy = cy0 + (H / 2 - cy0) * e
    j = int(round(t * fps)) + max(0, i - int(round(t_grow * fps)))
    B = R.get(j).astype(np.float32)
    M, C = place(a, col, W, H, s, cy); m = (M.astype(np.float32) / 255)[..., None]
    w = min(1, u / 0.45)                               # the card face fades into shot B as it grows
    inside = C.astype(np.float32) * (1 - w) + B * w
    if u >= 0.999: return B.astype(np.uint8)
    return (A.astype(np.float32) * (1 - m) + inside * m).astype(np.uint8)


def ramp_src(fx, tt):
    """Time remap inside [a,b]: slow at the start (slow-mo), then fast to catch up; same total length."""
    a, b, slow = fx["a"], fx["b"], fx.get("slow", 0.3)
    if not (a <= tt < b): return tt
    u = (tt - a) / (b - a); k = fx.get("hold", 0.6)  # first k of the window plays at `slow`
    if u < k: v = u * slow
    else:
        v0 = k * slow; w = (u - k) / (1 - k); v = v0 + (1 - v0) * (w * w * (3 - 2 * w))
    return a + v * (b - a)


def blend_at(R, fps, ts):
    f = ts * fps; i0 = int(math.floor(f)); w = f - i0
    A = R.get(i0)
    if w < 0.05: return A
    B = R.get(i0 + 1)
    return cv2.addWeighted(A, 1 - w, B, w, 0)


def shake(img, tt, fx):
    ts = fx["t"] if isinstance(fx["t"], list) else [fx["t"]]
    amp = fx.get("amp", 28); dur = fx.get("dur", 0.35); h, w = img.shape[:2]
    for t in ts:
        if t <= tt < t + dur:
            u = (tt - t) / dur; d = amp * (1 - u) ** 2
            dx = d * math.sin(u * 47); dy = d * math.cos(u * 61)
            sc = 1.06 + 0.04 * (1 - u)
            M = np.float32([[sc, 0, (1 - sc) * w / 2 + dx], [0, sc, (1 - sc) * h / 2 + dy]])
            return cv2.warpAffine(img, M, (w, h), borderMode=cv2.BORDER_REFLECT)
    return img


def zoom(img, tt, fx):
    if not (fx["t0"] <= tt < fx["t1"]): return img
    u = (tt - fx["t0"]) / (fx["t1"] - fx["t0"]); s = 1 + (fx.get("to", 1.12) - 1) * (u * u * (3 - 2 * u))
    h, w = img.shape[:2]; M = np.float32([[s, 0, (1 - s) * w / 2], [0, s, (1 - s) * h / 2]])
    return cv2.warpAffine(img, M, (w, h))


def frame(R, i, fps, FX, W, H):
    tt = i / fps
    ts = tt
    for fx in FX:
        if fx["k"] == "ramp": ts = ramp_src(fx, ts)
    img = blend_at(R, fps, ts) if ts != tt else R.get(i)
    for fx in FX:
        k = fx["k"]
        if k == "spin" and abs(tt - fx["t"]) < fx.get("dur", 0.4) / 2:
            img = spin_frame(R, i, fps, fx["t"], fx.get("dur", 0.4), fx.get("dir", 1))
        elif k == "logo" and fx["t"] - fx.get("dur", 0.7) <= tt < fx["t"] + fx.get("dur", 0.7) * 0.45:
            img = logo_frame(R, i, fps, fx, W, H)
        elif k == "glitch" and abs(tt - fx["t"]) < fx.get("dur", 0.3) / 2:
            u = 1 - abs(tt - fx["t"]) / (fx.get("dur", 0.3) / 2)
            img = glitch_frame(img, i, u)
        elif k == "shake":
            img = shake(img, tt, fx)
        elif k == "zoom":
            img = zoom(img, tt, fx)
    return img


def still(img_path, out, dur=3.0, move="in"):
    im = cv2.imread(img_path); W, H, fps = 1080, 1920, 30
    s0 = max(W / im.shape[1], H / im.shape[0]) * 1.02; big = cv2.resize(im, None, fx=s0 * 1.25, fy=s0 * 1.25)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    n = int(dur * fps); bh, bw = big.shape[:2]
    for i in range(n):
        u = i / (n - 1); e = u * u * (3 - 2 * u)
        z = {"in": 1.25 - 0.2 * (1 - e) - 0.05 * 0, "out": 1.05 + 0.2 * (1 - e)}.get(move, 1.15)
        if move == "in": z = 1.05 + 0.2 * e
        cw, ch = int(W * 1.25 / z), int(H * 1.25 / z)
        cx = bw / 2 + {"left": 1, "right": -1}.get(move, 0) * (bw - cw) / 2 * (e - 0.5) * 2 * 0.8
        x0 = int(max(0, min(bw - cw, cx - cw / 2))); y0 = int(max(0, min(bh - ch, bh / 2 - ch / 2)))
        f = cv2.resize(big[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_AREA)
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()


def main():
    if sys.argv[1] == "--still":
        still(sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 3.0,
              sys.argv[5] if len(sys.argv) > 5 else "in"); return
    src, out, cfgp = sys.argv[1:4]
    FX = json.load(open(cfgp))["fx"]
    W, H, fps, n = probe(src)
    R = Reader(src, n)
    if len(sys.argv) > 4:
        for t in [float(x) for x in sys.argv[4].split(",")]:
            R = Reader(src, n); i = int(round(t * fps))
            cv2.imwrite(f"{out}_{t:.2f}.png", frame(R, i, fps, FX, W, H))
        return
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", f"{fps}",
                          "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "18",
                          "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", out], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(R, i, fps, FX, W, H).tobytes())
        R.drop_before(i - int(fps * 4))
    p.stdin.close(); p.wait()


if __name__ == "__main__":
    main()
