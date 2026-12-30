"""Eye-chart reveal (style 39 «لوحة النظر»): an optician's chart is put on his wall, everything is out of focus,
glasses come down over the lens, the chart gets sharp and each line clears when he says it.
usage: eye_chart.py in.mp4 out.mp4 cfg.json [t,t,..]     (preview → out.mp4_<t>.png)
       eye_chart.py --chart out.png cfg.json             (only the chart, print size A3)
       env T0 = start time of a cut-out segment (render parts in parallel, then join)
       eye_chart.py --wall out.mp4 seconds               (a plain test wall)
cfg {"brand":"العين الثالثة للبصريات","accent":"#C8922A",
     "lines":["3000 ريال",..],                biggest first, the last one is the small print
     "shots":[{"t0":0,"t1":6,                 part of the video where the wall is on screen (phone on a stand)
        "at":[cx,cy,w] or "quad":[[x,y]*4],   place of the chart, quad = TL,TR,BR,BL when the wall is at an angle
        "blur":[[t,0..1],..],                 whole picture out of focus (1 = nothing can be read)
        "glasses":3.2, "gdur":1.5,            time the glasses land on the lens, they clear the picture
        "clear":[t1,..]|0|1,                  time each line gets sharp (0 = all sharp, 1 = all stay blurred)
        "zoom":[a,b,scale,line],              push-in on a line (1-based)
        "person":true}]}                      he stands in front of the chart (rembg mask, slow)"""
import json, math, subprocess, sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")
R = ImageFont.Layout.RAQM
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
clamp = lambda u: min(1.0, max(0.0, u))
smooth = lambda u: clamp(u) ** 2 * (3 - 2 * clamp(u))
CW, CH = 1488, 2104                                     # chart canvas (A3 ratio)

def font(size, name="Lalezar-Regular.ttf"): return ImageFont.truetype(f"{F}/{name}", int(size), layout_engine=R)

def layout(cfg):
    """rows get smaller like a real chart; returns [(y, size, text)]"""
    L = cfg["lines"]; n = len(L); top, bot = 300, CH - 130
    s0 = 520; s0 *= min(1, (CW - 230) / font(s0).getlength(L[0], direction="rtl"))
    sz = [s0 * (0.33 ** (i / max(1, n - 2))) for i in range(n)]
    sz[-1] = 74                                          # the small print, he has to come close to read it
    for i, s in enumerate(L):                           # never wider than the paper
        w = font(sz[i]).getlength(s, direction="rtl"); mx = CW - (300 if i else 230)
        if w > mx: sz[i] *= mx / w
    hs = [s * 0.86 for s in sz]; gap = (bot - top - sum(hs)) / n; y = top; out = []
    for s, h, t in zip(sz, hs, L): out.append((y + gap / 2 + h / 2, s, t)); y += h + gap
    return out

def chart(cfg):
    """paper without the rows + one transparent layer per row"""
    ac = hx(cfg.get("accent", "#C8922A")); INK = (22, 22, 26)
    p = Image.new("RGB", (CW, CH), (253, 252, 248)); d = ImageDraw.Draw(p)
    d.rounded_rectangle((26, 26, CW - 27, CH - 27), 26, outline=(205, 202, 194), width=4)
    # header: tumbling E like the optician's chart + brand
    def E(x, y, s, rot):
        im = Image.new("L", (500, 500), 0); e = ImageDraw.Draw(im); e.rectangle((0, 0, 500, 500), fill=255)
        for k in (1, 3): e.rectangle((100, 100 * k, 500, 100 * k + 99), fill=0)
        p.paste(INK, (int(x), int(y)), im.rotate(rot).resize((s, s), Image.LANCZOS))
    E(110, 105, 104, 0); E(240, 105, 104, 90); E(CW - 344, 105, 104, 270); E(CW - 214, 105, 104, 180)
    d.text((CW / 2, 158), cfg.get("brand", ""), font=font(86), fill=ac, anchor="mm", direction="rtl")
    d.line((110, 262, CW - 110, 262), fill=ac, width=7)
    rows = []; L = layout(cfg); n = len(L)
    for i, (y, s, t) in enumerate(L):
        im = Image.new("L", (CW, CH), 0); q = ImageDraw.Draw(im); f = font(s)
        b = q.textbbox((0, 0), t, font=f, direction="rtl"); x = CW / 2 - (b[0] + b[2]) / 2; yy = y - (b[1] + b[3]) / 2
        q.text((x, yy), t, font=f, fill=255, direction="rtl"); rows.append(im)
        for xx in (96, CW - 96):                          # row numbers at the edges
            d.text((xx, y), str(i + 1), font=font(46, "Tajawal-Black.ttf"), fill=(150, 146, 136), anchor="mm")
    if n >= 4:                                            # red / green bars of a real chart
        m = lambda a, b: int((L[a][0] + L[a][1] * .43 + L[b][0] - L[b][1] * .43) / 2)
        d.rectangle((150, m(n - 3, n - 2) - 6, CW - 150, m(n - 3, n - 2) + 6), fill=(214, 48, 44))
        d.rectangle((150, m(n - 2, n - 1) - 6, CW - 150, m(n - 2, n - 1) + 6), fill=(38, 150, 80))
    return np.asarray(p).astype(np.float32) / 255, [np.asarray(r).astype(np.float32) / 255 for r in rows], INK, L

def disk(img, r):
    """lens blur with a soft bright edge; big radii run on a small copy"""
    if r < 0.6: return img
    k = 1
    while r / k > 9: k *= 2
    a = cv2.resize(img, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA) if k > 1 else img
    q = r / k; n = int(math.ceil(q)) * 2 + 1; g = np.mgrid[:n, :n] - n // 2
    ker = np.clip(q + .5 - np.hypot(*g), 0, 1).astype(np.float32); ker /= ker.sum()
    a = cv2.filter2D(a, -1, ker, borderType=cv2.BORDER_REPLICATE); a = cv2.GaussianBlur(a, (0, 0), max(.4, q * .22), borderType=cv2.BORDER_REPLICATE)
    return cv2.resize(a, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_CUBIC) if k > 1 else a

def defocus(img, u):
    """tired-eye look: lens blur + a slightly doubled picture"""
    if u <= 0.01: return img
    r = 52 * u; b = disk(img, r); dx = 26 * u
    M = np.float32([[1, 0, dx], [0, 1, dx * .35]]); c = cv2.warpAffine(b, M, (img.shape[1], img.shape[0]), borderMode=cv2.BORDER_REPLICATE)
    return b * .58 + c * .42

def glasses_art():
    """black acetate frame seen by the wearer: (RGBA frame, lens mask), lenses on a 2000x900 canvas"""
    w, h = 2000, 900; S = 2
    def lens(grow):
        m = Image.new("L", (w * S, h * S), 0); d = ImageDraw.Draw(m)
        for s in (-1, 1):
            cx = w / 2 + s * 455; pts = []
            for a in range(0, 360, 2):
                t = math.radians(a); c, q = math.cos(t), math.sin(t); n = 3.1
                x = math.copysign(abs(c) ** (2 / n), c) * 350; y = math.copysign(abs(q) ** (2 / n), q) * 270
                x *= 1 - .07 * (y / 270); pts.append(((cx + x * grow[0] + s * 8) * S, (h / 2 + y * grow[1]) * S))
            d.polygon(pts, fill=255)
        return m
    inner = lens((1, 1)); outer = lens((1.15, 1.19)); d = ImageDraw.Draw(outer)
    d.rounded_rectangle(((w / 2 - 130) * S, (h / 2 - 165) * S, (w / 2 + 130) * S, (h / 2 - 75) * S), 40 * S, fill=255)     # bridge
    for s in (-1, 1):                                    # hinges
        x = w / 2 + s * 885; d.rounded_rectangle(((x - 60) * S, (h / 2 - 205) * S, (x + 60) * S, (h / 2 - 95) * S), 26 * S, fill=255)
    sm = lambda m: m.resize((w, h), Image.LANCZOS)
    im, om = sm(inner), sm(outer); a = np.asarray(om).astype(np.float32) / 255 * (1 - np.asarray(im).astype(np.float32) / 255)
    e = np.asarray(om.filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255 - np.asarray(im.filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255
    gy = np.clip(cv2.Sobel(cv2.GaussianBlur(a, (0, 0), 7), cv2.CV_32F, 0, 1, ksize=5) * 1.4, -1, 1)
    col = np.ones((h, w, 3), np.float32) * (np.float32([26, 23, 22]) / 255) + np.clip(gy, 0, 1)[..., None] * np.float32([.42, .36, .27]) + np.exp(-((cv2.GaussianBlur(a, (0, 0), 16) - .52) / .10) ** 2)[..., None] * np.clip(-cv2.Sobel(cv2.GaussianBlur(a, (0, 0), 20), cv2.CV_32F, 1, 1, ksize=5) * .5 + .10, 0, .5)[..., None]
    rim = np.asarray(sm(lens((1.018, 1.024)))).astype(np.float32) / 255 * (1 - np.asarray(im).astype(np.float32) / 255)       # thin gold inner rim
    col = col * (1 - rim[..., None]) + np.float32([.86, .66, .30]) * rim[..., None]
    return np.dstack([np.clip(col, 0, 1), a]), np.asarray(im).astype(np.float32) / 255

def glasses_pose(u, y0=640):
    """u 0→1: rise from below, rest in front of the chart, then the camera goes through one lens"""
    a = 1 - (1 - clamp(u / .40)) ** 3; b = clamp((u - .54) / .46); b = b ** 2.6
    cx, cy = W / 2, H * 1.28 + (y0 - H * 1.28) * a; s = .60 - .08 * a; rot = 9 * (1 - a) + 1.2 * math.sin(6 * clamp((u - .3) / .3)) * (1 - clamp((u - .3) / .3))
    s2 = s * (1 + 7 * b); k = smooth((u - .54) / .30)            # the lens, not the bridge, passes the middle
    return cx + 455 * s2 * k, cy + (860 - y0) * k, s2, rot, a, b

def warp(img, cx, cy, s, rot):
    h, w = img.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, s); M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA if s < .7 else cv2.INTER_LINEAR)

class Shot:
    def __init__(s, c, art):
        s.c = c; paper, s.rows, s.ink, s.L = art
        if "quad" in c: q = np.float32(c["quad"])
        else:
            cx, cy, w = c.get("at", [540, 840, 720]); h = w * CH / CW; q = np.float32([[cx - w / 2, cy - h / 2], [cx + w / 2, cy - h / 2], [cx + w / 2, cy + h / 2], [cx - w / 2, cy + h / 2]])
        s.q = q; s.M = cv2.getPerspectiveTransform(np.float32([[0, 0], [CW, 0], [CW, CH], [0, CH]]), q)
        k = lambda im: cv2.warpPerspective(cv2.GaussianBlur(im, (0, 0), .7), s.M, (W, H), flags=cv2.INTER_AREA)
        s.paper = k(paper); s.mask = k(np.ones((CH, CW), np.float32)); s.wrows = [k(r) for r in s.rows]
        sh = cv2.warpAffine(s.mask, np.float32([[1, 0, 10], [0, 1, 20]]), (W, H)); s.sh = cv2.GaussianBlur(sh, (0, 0), 20) * .34
        s.sh = np.maximum(s.sh, cv2.GaussianBlur(cv2.warpAffine(s.mask, np.float32([[1, 0, 2], [0, 1, 4]]), (W, H)), (0, 0), 4) * .30)
        s.blurred = {}
        g = c.get("glasses")
        if g is not None: s.gd = c.get("gdur", 1.5); s.g0 = g - .36 * s.gd; s.gy = float(cv2.perspectiveTransform(np.float32([[[CW / 2, s.L[0][0]]]]), s.M)[0, 0, 1])
    def key(s, t):
        K = s.c.get("blur", [[0, 0]])
        if t <= K[0][0]: return K[0][1]
        for (a, x), (b, y) in zip(K, K[1:]):
            if t <= b: return x + (y - x) * smooth((t - a) / max(1e-6, b - a))
        return K[-1][1]
    def row(s, i, t):
        c = s.c.get("clear", 0)
        if c == 0: v = 0
        elif c == 1: v = 1
        else: v = 1 - smooth((t - c[i]) / .38) if i < len(c) else 1
        lev = round(v * 12)
        if lev == 0: return s.wrows[i]
        if (i, lev) not in s.blurred:
            size = s.L[i][1] * np.linalg.norm(s.q[1] - s.q[0]) / CW            # each row blurs by its own size so none can be guessed
            s.blurred[i, lev] = disk(s.wrows[i], lev / 12 * max(7, size * .40))
        return s.blurred[i, lev]
    def draw(s, f, t, cut):
        wall = cv2.GaussianBlur(cv2.resize(f, (135, 240), interpolation=cv2.INTER_AREA), (0, 0), 14); q = s.q.mean(0)
        light = cv2.resize(wall, (W, H), interpolation=cv2.INTER_CUBIC); ref = max(.25, float(light[int(clamp(q[1] / H) * (H - 1)), int(clamp(q[0] / W) * (W - 1))].max()))
        lit = light / ref; ex = min(1.0, ref * 1.10)
        x = f * (1 - s.sh[..., None]); pap = s.paper * lit * ex
        for i in range(len(s.wrows)):
            a = np.clip(s.row(i, t), 0, 1)[..., None]; pap = pap * (1 - a) + np.float32(s.ink) / 255 * a
        y = x * (1 - s.mask[..., None]) + np.minimum(pap, 1) * s.mask[..., None]
        if s.c.get("person"):
            m = cut(f); y = y * (1 - m) + f * m
        z = s.c.get("zoom")
        if z:
            u = smooth((t - z[0]) / (z[1] - z[0])); sc = 1 + (z[2] - 1) * u
            if sc > 1.001:
                p = cv2.perspectiveTransform(np.float32([[[CW / 2, s.L[z[3] - 1][0]]]]), s.M)[0, 0]; tx, ty = p + (np.float32([540, 860]) - p) * u
                y = cv2.warpAffine(y, np.float32([[sc, 0, tx - sc * p[0]], [0, sc, ty - sc * p[1]]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        b = s.key(t); g = s.c.get("glasses")
        if g is None: return defocus(y, b)
        u = (t - s.g0) / s.gd
        if u >= 1: return y
        soft = defocus(y, b)
        if u <= 0: return soft
        cx, cy, sc, rot, a, z2 = glasses_pose(u, s.gy); fr = warp(GART[0], cx, cy, sc, rot); ln = warp(GART[1], cx, cy, sc, rot)
        if z2 > .02: fr = disk(fr, 26 * z2); ln = disk(ln, 26 * z2)
        done = smooth((u - .86) / .14); ln = np.maximum(ln, done)[..., None]
        inside = y * (1 - .035 * (1 - z2)) + .02 * (1 - z2)               # faint glass tint
        out = soft * (1 - ln) + inside * ln
        shd = cv2.GaussianBlur(cv2.warpAffine(fr[..., 3], np.float32([[1, 0, 0], [0, 1, 22]]), (W, H)), (0, 0), 16)[..., None] * .22 * (1 - z2)
        out = out * (1 - shd); al = (fr[..., 3] * (1 - done))[..., None]; c = fr[..., :3] / np.maximum(fr[..., 3:], 1e-3) if z2 > .02 else fr[..., :3]
        return out * (1 - al) + np.clip(c, 0, 1) * al

GART = None; SES = None; LAST = [None]
def person(f):
    global SES
    import rembg
    if SES is None: SES = rembg.new_session("u2net_human_seg")
    m = np.asarray(rembg.remove(Image.fromarray((f * 255).astype(np.uint8)).resize((540, 960)), session=SES, only_mask=True)).astype(np.float32) / 255
    m = np.clip((cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC) - .35) / .4, 0, 1)
    LAST[0] = m if LAST[0] is None else m * .7 + LAST[0] * .3
    return LAST[0][..., None]

def main():
    global GART
    if sys.argv[1] == "--wall":
        rng = np.random.default_rng(4); n = sum(cv2.resize(rng.normal(0, 1, (H // k + 2, W // k + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * a for k, a in ((2, .5), (6, .6), (40, .8)))
        yy, xx = np.mgrid[:H, :W].astype(np.float32); g = 1 - .26 * np.hypot((xx - 420) / 1300, (yy - 560) / 1500)
        im = np.clip((g + n * .006)[..., None] * np.float32([228, 231, 235]), 0, 255).astype(np.uint8); cv2.imwrite("/tmp/_wall.png", im)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", "/tmp/_wall.png", "-t", sys.argv[3], "-r", "30", "-pix_fmt", "yuv420p", "-crf", "14", sys.argv[2]], check=True); return
    if sys.argv[1] == "--chart":
        p, rows, ink, _ = chart(json.load(open(sys.argv[3])))
        for r in rows: p = p * (1 - r[..., None]) + np.float32(ink) / 255 * r[..., None]
        Image.fromarray((p * 255).astype(np.uint8)).resize((3508, 4960), Image.LANCZOS).save(sys.argv[2], dpi=(300, 300)); return
    src, out, cfg = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])); prev = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
    art = chart(cfg); GART = glasses_art(); shots = [Shot(c, art) for c in cfg["shots"]]
    for s in shots:
        c = s.c.get("clear")
        assert not isinstance(c, list) or len(c) == len(cfg["lines"]), f"clear needs {len(cfg['lines'])} times (one per line)"
    fps = eval(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", src], text=True).strip().strip(","), {})
    def do(f, t):
        for s in shots:
            if s.c["t0"] <= t < s.c["t1"]: return s.draw(f, t, person)
        return f
    sc = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    if prev:
        for t in prev:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", src, "-frames:v", "1", "-vf", sc, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            Image.fromarray((np.clip(do(np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255, t), 0, 1) * 255).astype(np.uint8)).save(f"{out}_{t}.png")
        return
    r = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", sc, "-r", str(fps), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "copy", out], stdin=subprocess.PIPE)
    n = 0
    while True:
        b = r.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = n / fps + float(os.environ.get("T0", 0)); hit = any(s.c["t0"] <= t < s.c["t1"] for s in shots)
        if hit: b = (np.clip(do(np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32) / 255, t), 0, 1) * 255).astype(np.uint8).tobytes()
        w.stdin.write(b); n += 1
    w.stdin.close(); w.wait(); print(n, "frames")

if __name__ == "__main__": main()
