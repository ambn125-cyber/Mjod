"""Burst of sprites (clothes, food, confetti) erupting from under a person's feet when he lands a jump — learned from
the @iaz.199 Pocodor reel (kunafa strands burst from under him) + Mercato's «هبة» ad. Some sprites fly behind the
person (rembg mask), some in front, some toward the camera; the rest settle on the floor around him; optional rain.
usage: burst_under.py in.mp4 out.mp4 cfg.json [preview_t,..]
cfg: {"t": landing time, "sprites": [png,..], "n": 70, "rain": [t0,t1,n], "shake": 18, "seed": 3,
      "foot": [x,y] optional fixed point (else tracked from the mask bottom), "tint": [[r,g,b],..] extra recoloured copies}"""
import sys, json, math, random, os, subprocess, numpy as np
from PIL import Image, ImageFilter, ImageEnhance
inp, out, cfg = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
prev = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
W, H = 1080, 1920
probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate",
                        "-of", "csv=p=0", inp], capture_output=True, text=True).stdout.strip().split("\n")[0]
a, b = probe.strip(",").split(",")[0].split("/"); FPS = float(a) / float(b)
rng = random.Random(cfg.get("seed", 3))
from rembg import remove, new_session
SES = new_session("u2net_human_seg")

def tint(im, col):
    a = np.array(im).astype(np.float32); g = a[..., :3].mean(2, keepdims=True) / 255.0
    c = np.array(col, np.float32)[None, None]; rgb = np.clip(c * (0.35 + 0.9 * g), 0, 255)
    return Image.fromarray(np.dstack([rgb, a[..., 3:]]).astype(np.uint8), "RGBA")
base = [Image.open(p).convert("RGBA") for p in cfg["sprites"]]
if cfg.get("pop_sprites"):  # real cut-outs from footage: a bit more contrast / colour / sharpness so details read when small
    base = [Image.merge("RGBA", (*ImageEnhance.Sharpness(ImageEnhance.Color(ImageEnhance.Contrast(b.convert("RGB")).enhance(1.12)).enhance(1.25)).enhance(1.6).split(), b.split()[3])) for b in base]
SPR = list(base)
for col in cfg.get("tint", []):
    for im in base[:cfg.get("tint_n", 4)]: SPR.append(tint(im, col))
def shade(im):  # soft drop shadow so flat sprites sit in the footage
    pad = 16; c = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.split()[3].point(lambda v: v * 0.45))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)), (pad + 5, pad + 8)); c.alpha_composite(im, (pad, pad)); return c
SPR = [shade(s) for s in SPR]

T = cfg["t"]; G = 2300.0
P = []
for i in range(cfg.get("n", 70)):
    ang = math.radians(rng.gauss(-90, 32)); sp = rng.uniform(1700, 3900)
    kind = rng.choices(["back", "front", "cam", "floor"], cfg.get("mix", [0.7, 0.2, 0.1, 0.0]))[0]
    if kind in ("front", "cam"): ang = math.radians(rng.choice([rng.uniform(-170, -125), rng.uniform(-55, -10)]))  # sideways: never over the face
    if kind == "floor": ang = math.radians(rng.choice([rng.uniform(-175, -140), rng.uniform(-40, -5)])); sp = rng.uniform(500, 1100)
    P.append(dict(t0=T + rng.uniform(0, 0.22) ** 1.6, vx=math.cos(ang) * sp, vy=math.sin(ang) * sp, kind=kind,
                  s=rng.uniform(0.55, 1.25) * (0.8 if kind == "back" else 1), rot=rng.uniform(0, 360), vr=rng.uniform(-540, 540),
                  spr=rng.randrange(len(SPR)), fy=rng.uniform(-20, 60)))
R = cfg.get("rain")
if R:
    for i in range(R[2]):
        P.append(dict(t0=rng.uniform(R[0], R[1]), x0=rng.uniform(40, W - 40), y0=-150, vx=rng.uniform(-120, 120), vy=rng.uniform(250, 600),
                      kind="rain", s=rng.uniform(0.4, 0.9), rot=rng.uniform(0, 360), vr=rng.uniform(-300, 300), spr=rng.randrange(len(SPR)), fy=0))

WP = cfg.get("wipe")  # {"t": cut time, "n": 46, "in": 0.45, "out": 0.5}: clothes rush at the camera, cover the cut, fly apart on the next shot
WS = []
if WP:
    for i in range(WP.get("n", 46)):
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(0, 0.75) ** 0.7
        WS.append(dict(px=W / 2 + math.cos(a) * r * W * 0.75, py=H * 0.5 + math.sin(a) * r * H * 0.55, a=a,
                       d=rng.uniform(0, 0.18), s=rng.uniform(2.6, 4.2), rot=rng.uniform(0, 360), vr=rng.uniform(-200, 200), spr=rng.randrange(len(SPR))))
def wipe_draw(canvas, t):
    if not WP: return
    tc = WP["t"]; ti = WP.get("in", 0.45); to = WP.get("out", 0.5)
    for q in WS:
        a0 = tc - ti + q["d"]
        if t < a0 or t > tc + to: continue
        sp = WP.get("spiral", 0.0)  # radians the wave turns around the centre (a vortex) — 0 = straight rush
        R0 = math.hypot(q["px"] - W / 2, q["py"] - H / 2); A0 = math.atan2(q["py"] - H / 2, q["px"] - W / 2)
        if t <= tc:
            u = (t - a0) / max(0.05, tc - a0); u = u * u * (3 - 2 * u)
            ang = A0 - sp * (1 - u); rr = R0 * u
            x = W / 2 + math.cos(ang) * rr; y = H / 2 + math.sin(ang) * rr + (1 - u) * H * 0.12; sc = 0.3 + (q["s"] - 0.3) * u
        else:
            v = (t - tc) / to; ang = A0 + sp * 0.8 * v; rr = R0 + v * v * 1700
            x = W / 2 + math.cos(ang) * rr; y = H / 2 + math.sin(ang) * rr; sc = q["s"] * (1 + v * 0.8)
        paste(canvas, q, (x, y, sc, q["rot"] + q["vr"] * (t - a0), 1), SIZE)
def zoom_blur(im, k):
    acc = np.array(im.convert("RGB"), np.float32); n = 1
    for i in range(1, 6):
        z = 1 + k * i / 5; r = im.resize((int(W * z), int(H * z)), Image.BILINEAR); l = (r.width - W) // 2; tp = (r.height - H) // 2
        acc += np.array(r.crop((l, tp, l + W, tp + H)).convert("RGB"), np.float32); n += 1
    return Image.fromarray((acc / n).astype(np.uint8)).convert("RGBA")
def state(p, t, foot):
    dt = t - p["t0"]
    if dt < 0: return None
    if p["kind"] == "rain":
        return p["x0"] + p["vx"] * dt, p["y0"] + p["vy"] * dt + 60 * dt * dt, p["s"], p["rot"] + p["vr"] * dt, 1.0
    x0, y0 = p.setdefault("o", foot)
    k = 1.0 - math.exp(-2.2 * dt)  # air drag
    x = x0 + p["vx"] * k / 2.2; y = y0 + p["vy"] * k / 2.2 + 0.5 * G * dt * dt * 0.32
    s = p["s"] * min(1, 0.25 + dt * 6); rot = p["rot"] + p["vr"] * dt
    if p["kind"] == "cam": s *= 1 + dt * 1.6
    if p["kind"] == "floor":
        gy = y0 + p["fy"]
        if y > gy: y = gy; rot = p["rot"] + p["vr"] * min(dt, 0.35)
    return x, y, s, rot, 1.0

def paste(canvas, p, st, size):
    x, y, s, rot, al = st
    im = SPR[p["spr"]]; w = max(8, int(im.width * s * size)); h = max(8, int(im.height * s * size))
    if w > 1600: return
    sp = im.resize((w, h), Image.LANCZOS).rotate(rot, expand=True, resample=Image.BICUBIC)
    canvas.alpha_composite(sp, (int(x - sp.width / 2), int(y - sp.height / 2)))

def mask_of(fr):
    m = remove(fr.resize((540, 960)), session=SES, only_mask=True).resize((W, H), Image.BILINEAR)
    return m.filter(ImageFilter.GaussianBlur(1.5))

def foot_of(m):
    a = np.array(m) > 128; ys, xs = np.nonzero(a)
    if len(ys) == 0: return (W / 2, H * 0.75)
    yb = ys.max(); sel = ys > yb - 80; return (float(xs[sel].mean()), float(yb - 15))

SIZE = cfg.get("size", 1.6); SHK = cfg.get("shake", 18)
tmp = out + "_fr"; os.makedirs(tmp, exist_ok=True)
cmd = ["ffmpeg", "-v", "error", "-i", inp, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
pr = subprocess.Popen(cmd, stdout=subprocess.PIPE)
end = T + cfg.get("dur", 99)
i = 0; foot = None; fixed = cfg.get("foot")
while True:
    buf = pr.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = i / FPS; fr = Image.frombuffer("RGB", (W, H), buf).convert("RGBA")
    if prev and not any(abs(t - q) < 0.5 / FPS for q in prev): i += 1; continue
    if t >= T - 0.05 and t <= end:
        m = mask_of(fr)
        if foot is None or t <= T + 0.02: foot = tuple(fixed) if fixed else foot_of(m)
        back = Image.new("RGBA", (W, H)); front = Image.new("RGBA", (W, H))
        for p in P:
            st = state(p, t, foot)
            if not st or st[1] > H + 300 or st[0] < -400 or st[0] > W + 400 or st[1] < -600: continue
            if p["kind"] == "cam" and st[2] > 2.6: continue
            # motion blur: 2 ghost copies along the path
            for g, ga in ((2.0 / FPS, 0.25), (1.0 / FPS, 0.45)):
                st0 = state(p, t - g, foot)
                if st0 and abs(st0[0] - st[0]) + abs(st0[1] - st[1]) > 25:
                    tmpc = Image.new("RGBA", (W, H)); paste(tmpc, p, st0, SIZE)
                    tmpc.putalpha(tmpc.split()[3].point(lambda v, ga=ga: int(v * ga)))
                    (back if p["kind"] in ("back", "rain") else front).alpha_composite(tmpc)
            paste(back if p["kind"] in ("back", "rain") else front, p, st, SIZE)
        # dust puff at the landing
        dt = t - T
        if 0 <= dt < 0.6:
            d = Image.new("RGBA", (W, H)); import PIL.ImageDraw as D
            dr = D.Draw(d); r = 60 + dt * 900; al = int(150 * (1 - dt / 0.6))
            dr.ellipse([foot[0] - r * 1.6, foot[1] - r * 0.35, foot[0] + r * 1.6, foot[1] + r * 0.35], fill=(235, 220, 200, al))
            back.alpha_composite(d.filter(ImageFilter.GaussianBlur(25)))
        pm = Image.new("RGBA", (W, H)); pm.paste(fr, (0, 0)); pm.putalpha(m)
        fr.alpha_composite(back); fr.alpha_composite(pm); fr.alpha_composite(front)
        for wt in cfg.get("whip", []):
            if abs(t - wt) < 0.15: fr = zoom_blur(fr, 0.22 * (1 - abs(t - wt) / 0.15))
        wl = Image.new("RGBA", (W, H)); wipe_draw(wl, t); fr.alpha_composite(wl)
        SW = cfg.get("swirl")  # {"t": cut, "dur": 0.4, "deg": 70}: the frame spins up into the cut and unwinds on the next shot (spin blur)
        if SW and abs(t - SW["t"]) < SW.get("dur", 0.4):
            dd = SW.get("dur", 0.4); u = 1 - abs(t - SW["t"]) / dd; e = u ** 2.2; deg = SW.get("deg", 70)
            th = deg * e * (1 if t < SW["t"] else -1); spd = deg * 2.2 * u ** 1.2 / dd / 30 * 3
            z = 1.0 + 0.95 * min(1, abs(th) / 45) * 0.8 + 0.1 * e; acc = None; k = 11
            for j in range(k):
                a_ = th + spd * (j / (k - 1) - 0.5)
                r_ = fr.rotate(a_, resample=Image.BILINEAR, center=(W / 2, H / 2)).resize((int(W * z), int(H * z)), Image.BILINEAR)
                l = (r_.width - W) // 2; tp = (r_.height - H) // 2; c_ = np.array(r_.crop((l, tp, l + W, tp + H)).convert("RGB"), np.float32)
                acc = c_ if acc is None else acc + c_
            fr = Image.fromarray((acc / k).astype(np.uint8)).convert("RGBA")
        if 0 <= dt < 0.35 and SHK:
            a_ = SHK * (1 - dt / 0.35); ox = int(a_ * math.sin(dt * 90)); oy = int(a_ * math.cos(dt * 70))
            z = 1 + 0.05 * (1 - dt / 0.35)
            fr = fr.resize((int(W * z), int(H * z)), Image.BILINEAR)
            l = (fr.width - W) // 2 + ox; tp = (fr.height - H) // 2 + oy; fr = fr.crop((l, tp, l + W, tp + H))
    if prev: fr.convert("RGB").save(f"{out}_{t:.2f}.png")
    else: fr.convert("RGB").save(f"{tmp}/{i:05d}.jpg", quality=95)
    i += 1
pr.wait()
if not prev:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/%05d.jpg", "-i", inp, "-map", "0:v", "-map", "1:a?",
                    "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out], check=True)
    subprocess.run(["rm", "-rf", tmp]); print("done", i)
