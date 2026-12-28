"""Number ticker + shine (Magic UI «number-ticker» + «shine» re-made in PIL) → transparent PNG frames.
usage: ticker.py out_dir cfg.json   cfg: {"text":"9.99","t0":0.68,"count":0.8,"t1":2.6,"fps":30,"size":300,
      "cx":540,"cy":470,"top":"#FFE680","bot":"#F5A000","ol":"#7A1E00","shine":[1.6,2.2],"label":"ريال"}"""
import json, sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
out, cfg = sys.argv[1], json.load(open(sys.argv[2])); os.makedirs(out, exist_ok=True)
F = os.path.join(os.path.dirname(__file__), "..", "fonts")
W, H = 1080, 1920; fps = cfg.get("fps", 30); size = cfg.get("size", 300)
font = ImageFont.truetype(f"{F}/{cfg.get('font','LilitaOne.ttf')}", size)
lab = ImageFont.truetype(f"{F}/Lalezar-Regular.ttf", int(size * 0.36), layout_engine=ImageFont.Layout.RAQM)
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
TOP, BOT, OL = hx(cfg.get("top", "#FFE680")), hx(cfg.get("bot", "#F5A000")), hx(cfg.get("ol", "#7A1E00"))
target = cfg["text"]; dec = len(target.split(".")[1]) if "." in target else 0; val = float(target)
t0, cnt, t1 = cfg["t0"], cfg.get("count", 0.8), cfg["t1"]; cx, cy = cfg.get("cx", 540), cfg.get("cy", 470)
ease = lambda u: 1 - (1 - u) ** 4
def glyphs(s):
    """fixed-width digits so the number does not jitter while counting"""
    dw = max(font.getlength(d) for d in "0123456789"); ws = [dw if c.isdigit() else font.getlength(c) for c in s]
    return ws, sum(ws)
def number(s, shine_u):
    ws, tw = glyphs(target if len(s) == len(target) else s)
    pad = 40; w, h = int(tw) + 2 * pad, int(size * 1.25) + 2 * pad
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); x = pad
    for c, cw in zip(s, ws):
        d.text((x + cw / 2, pad + size * 0.62), c, font=font, fill=255, anchor="mm"); x += cw
    grad = Image.new("RGB", (1, h)); [grad.putpixel((0, y), tuple(int(TOP[k] + (BOT[k] - TOP[k]) * min(1, max(0, (y - pad) / (size * 1.1)))) for k in range(3))) for y in range(h)]
    face = grad.resize((w, h))
    if shine_u is not None:                       # diagonal light band sweeping left→right
        band = Image.new("L", (w, h), 0); bd = ImageDraw.Draw(band); bx = -w * 0.3 + shine_u * w * 1.6
        bd.polygon([(bx, h), (bx + size * 0.35, h), (bx + size * 0.35 + h * 0.5, 0), (bx + h * 0.5, 0)], fill=235)
        band = band.filter(ImageFilter.GaussianBlur(10)); face = Image.composite(Image.new("RGB", (w, h), (255, 255, 248)), face, band)
    ol = m.filter(ImageFilter.MaxFilter(15)); sh = ol.filter(ImageFilter.GaussianBlur(14))
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.paste((0, 0, 0, 150), (0, 0), ImageChops.offset(sh, 0, 12))
    img.paste(OL + (255,), (0, 0), ol); img.paste(face, (0, 0), m)
    return img
n = int(round(t1 * fps)) + 1
for i in range(n):
    t = i / fps; fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t0 <= t <= t1:
        u = min(1, (t - t0) / cnt); v = val * ease(u)
        s = f"{v:.{dec}f}"
        su = None
        for st in cfg.get("shine", []):
            if st <= t < st + 0.45: su = (t - st) / 0.45
        img = number(s, su)
        k = 1.0
        if t - t0 < 0.18: k = 0.6 + 0.4 * ease((t - t0) / 0.18)      # pop in
        land = t0 + cnt
        if 0 <= t - land < 0.25: k *= 1 + 0.09 * math.sin(math.pi * (t - land) / 0.25)   # punch on landing
        a = 1.0
        if t1 - t < 0.2: a = (t1 - t) / 0.2; k *= 0.92 + 0.08 * a; cyy = cy - (1 - a) * 40
        else: cyy = cy
        if k != 1: img = img.resize((max(2, int(img.width * k)), max(2, int(img.height * k))), Image.LANCZOS)
        if a < 1: img.putalpha(img.getchannel("A").point(lambda p: int(p * a)))
        fr.alpha_composite(img, (int(cx - img.width / 2), int(cyy - img.height / 2)))
        if cfg.get("label") and t >= land - 0.05:
            la = min(1, (t - land + 0.05) / 0.2) * a
            L = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
            ld.text((W / 2, 100), cfg["label"], font=lab, fill=(255, 255, 255, int(255 * la)), anchor="mm", direction="rtl",
                    stroke_width=6, stroke_fill=OL + (int(255 * la),))
            fr.alpha_composite(L, (cx - W // 2, int(cyy + img.height / 2 - 120)))
    fr.save(f"{out}/f{i:04d}.png")
print(n, "frames")
