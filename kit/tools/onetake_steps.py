"""One-take steps («5 أساليب موشن» reel, Dec 2026): one camera glides along a single line from step to step with no cuts —
rounded cards (a photo or a video clip each) sit on a dark stage joined by an orange dashed line; above each card a small
orange step title, under it one big white word («اختار» → «ادفع» → «استلم»). For «how to order / how to join» explainers.

usage: python3 -I kit/tools/onetake_steps.py cfg.json out.mp4
cfg = {"steps": [{"media": "a.jpg" | "clip.mp4", "start": 0, "title": "الخطوة الأولى", "word": "اختار"}, ...],
       "hold": 1.3, "move": 0.55, "header": "للشرح خطوة بخطوة", "accent": [245,140,30], "bg": [10,10,10], "font": "Lalezar-Regular.ttf"}
paths are relative to the cfg file. Output 1080x1920 30 fps with a silent track; lay his voice / captions over it after."""
import json, math, os, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CFG, OUT = sys.argv[1:3]; C = json.load(open(CFG)); D = os.path.dirname(os.path.abspath(CFG))
W, H, FPS = 1080, 1920, 30
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts"); FONT = os.path.join(FD, C.get("font", "Lalezar-Regular.ttf"))
SMALL = os.path.join(FD, "Tajawal-ExtraBold.ttf")
ACC = tuple(C.get("accent", [245, 140, 30])); BG = tuple(C.get("bg", [10, 10, 10]))
HOLD, MOVE = C.get("hold", 1.3), C.get("move", 0.55); ST = C["steps"]; N = len(ST)
CW, CH, GAP = 560, 760, 900          # card size, distance between card centres on the stage
CY = H * 0.53
ease = lambda x: x * x * (3 - 2 * x)

def txt(s, font, size, col, maxw=900):
    f = ImageFont.truetype(font, size)
    while f.getlength(s) > maxw and size > 30:
        size -= 4; f = ImageFont.truetype(font, size)
    b = f.getbbox(s); im = Image.new("RGBA", (b[2] - b[0] + 30, b[3] - b[1] + 30), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((15 - b[0], 15 - b[1]), s, font=f, fill=col + (255,)); return im
def shadow(im, r=12, a=170):
    sh = Image.new("RGBA", (im.width + 4 * r, im.height + 4 * r), (0, 0, 0, 0)); al = Image.new("L", sh.size, 0)
    al.paste(im.getchannel("A").point(lambda v: v * a // 255), (2 * r, 2 * r + r // 2)); sh.putalpha(al.filter(ImageFilter.GaussianBlur(r)))
    sh.alpha_composite(im, (2 * r, 2 * r)); return sh
def cover(im, w, h):
    s = max(w / im.width, h / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2; return im.crop((x, y, x + w, y + h))
mask = Image.new("L", (CW, CH), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, CW - 1, CH - 1), 38, fill=255)

class Media:
    def __init__(self, st):
        p = os.path.join(D, st["media"]); self.vid = p.lower().endswith((".mp4", ".mov", ".m4v"))
        if self.vid:
            self.cap = cv2.VideoCapture(p); self.cap.set(cv2.CAP_PROP_POS_MSEC, 1000 * st.get("start", 0)); self.last = None
        else:
            self.img = cover(Image.open(p).convert("RGB"), CW, CH)
    def frame(self, play):
        if not self.vid: return self.img
        if play or self.last is None:
            ok, fr = self.cap.read()
            if ok: self.last = cover(Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)), CW, CH)
        return self.last if self.last is not None else Image.new("RGB", (CW, CH), (30, 30, 30))
M = [Media(s) for s in ST]
TT = [shadow(txt(s.get("title", f"الخطوة {i + 1}"), SMALL, 46, ACC)) for i, s in enumerate(ST)]
WW = [shadow(txt(s.get("word", ""), FONT, 130, (255, 255, 255))) if s.get("word") else None for s in ST]
HD = shadow(txt(C["header"], SMALL, 56, (240, 240, 240))) if C.get("header") else None
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - CY) / H) ** 2)
stage = Image.fromarray(np.clip(np.array(BG)[None, None, :] + 22 * np.exp(-r * r * 4)[..., None], 0, 255).astype(np.uint8))

seg = HOLD + MOVE; DUR = N * HOLD + (N - 1) * MOVE + 0.2
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{DUR:.2f}", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-shortest", OUT], stdin=subprocess.PIPE)
for f in range(int(DUR * FPS)):
    t = f / FPS; k = min(N - 1, int(t // seg)); lt = t - k * seg
    cam = k + (ease((lt - HOLD) / MOVE) if lt > HOLD and k < N - 1 else 0)          # camera position in steps (RTL: next step is to the LEFT)
    c = stage.copy().convert("RGBA"); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    xs = [W / 2 - (i - cam) * GAP for i in range(N)]
    for i in range(N - 1):                                                   # dashed line joining the cards
        x0, x1 = xs[i] - CW / 2, xs[i + 1] + CW / 2
        for x in np.arange(x1, x0, 34): d.line((x, CY, min(x + 18, x0), CY), fill=ACC + (210,), width=5)
    c.alpha_composite(lay)
    for i in range(N):
        if xs[i] < -CW or xs[i] > W + CW: continue
        near = max(0, 1 - abs(i - cam)); sc = 0.86 + 0.14 * near
        card = M[i].frame(play=abs(i - cam) < 0.6).convert("RGBA"); card.putalpha(mask)
        fr = Image.new("RGBA", (CW + 16, CH + 16), (0, 0, 0, 0)); ImageDraw.Draw(fr).rounded_rectangle((0, 0, CW + 15, CH + 15), 44, fill=(255, 255, 255, 235))
        fr.alpha_composite(card, (8, 8)); fr = shadow(fr, 18, 200)
        fr = fr.resize((int(fr.width * sc), int(fr.height * sc)), Image.LANCZOS)
        if near < 1: fr.putalpha(fr.getchannel("A").point(lambda v: int(v * (0.45 + 0.55 * near))))
        c.alpha_composite(fr, (int(xs[i] - fr.width / 2), int(CY - fr.height / 2)))
        a = near ** 2
        for im, y in ((TT[i], CY - CH * sc / 2 - 60), (WW[i], CY + CH * sc / 2 + 95)):
            if im is None or a < 0.05: continue
            im2 = im.copy(); im2.putalpha(im2.getchannel("A").point(lambda v: int(v * a)))
            c.alpha_composite(im2, (int(xs[i] - im2.width / 2), int(y - im2.height / 2 + 20 * (1 - a))))
    if HD: c.alpha_composite(HD, (int(W / 2 - HD.width / 2), 350))
    ff.stdin.write(np.asarray(c.convert("RGB")).tobytes())
ff.stdin.close(); ff.wait(); print("ok", OUT, f"{DUR:.2f}s")
