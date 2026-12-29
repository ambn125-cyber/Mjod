"""Cinematic grade, shot by shot: neutral balance matched between shots, soft S-curve with highlight
roll-off, teal shadows / warm highlights with skin and product colours protected, gentle bloom,
vignette and fine grain. Run on the clean SOURCE, before captions.

usage: python3 -I kit/tools/cine_grade.py in.mp4 out.mp4 cfg.json [--preview t1,t2,..]
cfg: {"cuts":[s,..], "look":{"contrast":1,"split":1,"sat":1,"vignette":1,"bloom":1,"grain":1},
      "shots":{"0":{"exp":0.0,"warm":0.0,"balance":0.7,"split":1.3}, ..}}     # index -> overrides
"""
import json, os, subprocess, sys, tempfile
import numpy as np

SRC, OUT, CFG = sys.argv[1:4]
cfg = json.load(open(CFG))
info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                           "stream=width,height:format=duration", "-of", "json", SRC]))
W, H = info["streams"][0]["width"], info["streams"][0]["height"]
DUR = float(info["format"]["duration"])
edges = [0.0] + [c for c in cfg.get("cuts", []) if 0 < c < DUR] + [DUR + 1]

M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
I1, I2 = np.linalg.inv(M1), np.linalg.inv(M2)
lin = lambda x: np.where(x <= .04045, x / 12.92, ((np.maximum(x, 0) + .055) / 1.055) ** 2.4)
gam = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
lab = lambda rgb: np.cbrt(lin(rgb) @ M1.T) @ M2.T
rgb = lambda l: gam(np.clip(((l @ I2.T) ** 3) @ I1.T, 0, 1))
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def frame(t, w=180):
    h = w * H // W // 2 * 2
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", SRC, "-frames:v", "1", "-vf",
                                   f"scale={w}:{h}:in_color_matrix=bt709", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    return np.frombuffer(raw, np.uint8).reshape(-1, 3) / 255.0


def cast(a, b):
    """colour cast of the near-neutral bright areas (walls, white fabric) in one shot"""
    b = min(b, DUR)
    px = lab(np.concatenate([frame(a + (b - a) * k) for k in (.2, .5, .8)]))
    C = np.hypot(px[:, 1], px[:, 2])
    m = (px[:, 0] > .62) & (px[:, 0] < .97) & (C < .055)
    med = np.median(px[:, 0])
    return (np.median(px[m, 1:], axis=0) if m.mean() > .06 else np.zeros(2)), float(med)


def cube(path, s, c):
    g = np.linspace(0, 1, 33)
    b, gr, r = np.meshgrid(g, g, g, indexing="ij")
    x = lab(np.stack([r, gr, b], -1).reshape(-1, 3))
    L, A, B = x[:, 0], x[:, 1], x[:, 2]
    k = s["balance"] * smooth(.25, .6, L)                   # white balance, less in the deep shadows
    A = A - c[0] * k; B = B - (c[1] - .007) * k             # aim at a slightly warm white
    L = L * 2 ** (s["exp"] / 3)
    q = np.clip(L, 0, 1.2); con = s["contrast"]
    curve = q + con * .075 * np.sin((q - .56) * np.pi * 1.05) * np.exp(-((q - .56) / .46) ** 2)
    curve = np.where(curve > .86, .86 + (1 - .86) * np.tanh((curve - .86) / .17) * .93, curve)   # roll-off
    L2 = .008 + curve * .992
    C = np.hypot(A, B); hue = np.degrees(np.arctan2(B, A)) % 360
    skin = np.exp(-((hue - 58) / 24) ** 2) * smooth(.03, .06, C) * smooth(.35, .5, L)
    blue = np.exp(-(((hue - 255 + 180) % 360 - 180) / 30) ** 2) * smooth(.04, .08, C)
    sat = 1 + .18 * s["sat"] * smooth(0, .08, C) * (1 - smooth(.12, .24, C)) + .12 * blue - .02 * skin
    green = np.exp(-((hue - 125) / 28) ** 2)
    sat = sat - .16 * green                                  # calmer greens
    A, B = A * sat, B * sat
    sp = s["split"]; guard = 1 - .75 * skin
    sh, hi = (1 - smooth(.22, .62, L2)) * guard, smooth(.55, .95, L2) * (1 - .7 * blue)
    A = A + sp * (-.006 * sh + .004 * hi); B = B + sp * (-.016 * sh + .010 * hi) + s["warm"] * .02
    o = rgb(np.stack([L2, A, B], -1))
    with open(path, "w") as f:
        f.write("LUT_3D_SIZE 33\n"); np.savetxt(f, o, fmt="%.5f")


tmp = tempfile.mkdtemp(prefix="cine_")
base = {"contrast": 1, "split": 1, "sat": 1, "vignette": 1, "bloom": 1, "grain": 1, "exp": 0, "warm": 0, "balance": .7}
base.update(cfg.get("look", {}))
chain = []
for i in range(len(edges) - 1):
    s = {**base, **cfg.get("shots", {}).get(str(i), {})}
    c, med = cast(edges[i], edges[i + 1])
    p = os.path.join(tmp, f"{i}.cube"); cube(p, s, c)
    chain.append(f"lut3d={p}:enable='gte(t,{edges[i]-.001:.4f})*lt(t,{edges[i+1]-.001:.4f})'")
    print(f"shot {i} {edges[i]:.2f}-{edges[i+1]:.2f} cast=({c[0]:+.3f},{c[1]:+.3f}) L={med:.2f}", file=sys.stderr)

fmt = "scale=in_color_matrix=bt709:in_range=tv,format=gbrp"
post = (f"[g]split[g1][g2];[g2]curves=all='0/0 0.72/0 1/1',gblur=sigma={W/40:.1f}[bl];"
        f"[g1][bl]blend=all_mode=screen:all_opacity={.16*base['bloom']:.3f}[bm];"
        f"[bm]vignette=angle={.30*base['vignette']:.3f}:eval=init[vg];"
        f"[vg]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,unsharp=5:5:0.35:3:3:0,noise=c0s={int(round(5*base['grain']))}:c0f=t+u")
PV = sys.argv[sys.argv.index("--preview") + 1].split(",") if "--preview" in sys.argv else None
if PV:
    from concurrent.futures import ThreadPoolExecutor
    def one(t):
        t = float(t)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t}", "-copyts", "-i", SRC, "-frames:v", "1", "-filter_complex",
                        f"[0:v]split[o][x];[x]hqdn3d=1.2:1.2:3:3,{fmt},{','.join(chain)}[g];{post}[y];[o][y]hstack,scale=864:-2",
                        f"{OUT}_{t:.2f}.png"], check=True)
    list(ThreadPoolExecutor(4).map(one, PV))
else:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex",
                    f"[0:v]hqdn3d=1.2:1.2:3:3,{fmt},{','.join(chain)}[g];{post}[v]", "-map", "[v]", "-map", "0:a?",
                    "-c:v", "libx264", "-crf", "13", "-preset", "fast", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "copy", OUT], check=True)
    print("ok", OUT, file=sys.stderr)
