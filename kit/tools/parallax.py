"""Parallax (2.5D) from ONE still photo («5 أساليب موشن» reel, Dec 2026): the subject (person / product / shop front) is cut out
with rembg, the hole behind it is inpainted, then the background drifts slowly while the subject moves faster and grows — the
photo gets depth and plays like a camera move. For clients who only send photos (shop, menu, an old photo for a story).

usage: python3 -I kit/tools/parallax.py photo.jpg out.mp4 [--dur 3.0] [--move in|left|right|up] [--amt 1.0] [--model u2net]
Output 1080x1920 30 fps with a silent stereo track; put captions on it with render_iaz like any clip."""
import subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageFilter

IMG, OUT = sys.argv[1:3]; a = sys.argv[3:]
def g(k, d):
    return a[a.index(k) + 1] if k in a else d
DUR = float(g("--dur", "3.0")); MOVE = g("--move", "in"); AMT = float(g("--amt", "1.0")); MODEL = g("--model", "u2net")
W, H, FPS = 1080, 1920, 30
ease = lambda x: x * x * (3 - 2 * x)

src = Image.open(IMG).convert("RGB"); s = max(W * 1.25 / src.width, H * 1.25 / src.height)   # 25 % margin for the move
src = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS)
from rembg import remove, new_session
cut = remove(src, session=new_session(MODEL)); m = np.array(cut.getchannel("A"))
m = (m > 128).astype(np.uint8) * 255
hole = cv2.dilate(m, np.ones((31, 31), np.uint8))
small = 0.35; bgc = cv2.resize(np.array(src), None, fx=small, fy=small); hs = cv2.resize(hole, (bgc.shape[1], bgc.shape[0]))
bgi = cv2.inpaint(bgc, hs, 9, cv2.INPAINT_TELEA); bgi = cv2.resize(bgi, (src.width, src.height), interpolation=cv2.INTER_CUBIC)
bg = Image.fromarray(np.where(hole[..., None] > 0, bgi, np.array(src))).filter(ImageFilter.GaussianBlur(0.6))
fg = src.copy(); fg.putalpha(Image.fromarray(m).filter(ImageFilter.GaussianBlur(1.5)))
print("subject", f"{(m > 0).mean():.0%} of the photo", file=sys.stderr)

def layer(im, sc, dx, dy):
    im2 = im.resize((int(im.width * sc), int(im.height * sc)), Image.BILINEAR)
    x = (im2.width - W) / 2 - dx; y = (im2.height - H) / 2 - dy
    return im2.crop((int(x), int(y), int(x) + W, int(y) + H))
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{DUR}", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-shortest", OUT], stdin=subprocess.PIPE)
base = 1 / 1.25 * 1.12   # ~8 % margin on the background for the move
for i in range(int(DUR * FPS)):
    p = ease(i / max(1, DUR * FPS - 1)); k = AMT
    if MOVE == "in":     bs, fs, bdx, bdy, fdx, fdy = base * (1 + 0.04 * k * p), base * (1 + 0.12 * k * p), 0, 0, 0, -20 * k * p
    elif MOVE == "left": bs, fs, bdx, bdy, fdx, fdy = base * 1.04, base * (1.06 + 0.04 * k * p), -40 * k * p, 0, -90 * k * p, 0
    elif MOVE == "right":bs, fs, bdx, bdy, fdx, fdy = base * 1.04, base * (1.06 + 0.04 * k * p), 40 * k * p, 0, 90 * k * p, 0
    else:                bs, fs, bdx, bdy, fdx, fdy = base * 1.04, base * (1.06 + 0.04 * k * p), 0, -30 * k * p, 0, -100 * k * p
    fr = layer(bg, bs, bdx, bdy).convert("RGBA"); fr.alpha_composite(layer(fg, fs, fdx, fdy))
    ff.stdin.write(np.asarray(fr.convert("RGB")).tobytes())
ff.stdin.close(); ff.wait(); print("ok", OUT)
