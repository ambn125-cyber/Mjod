#!/usr/bin/env python3
"""Frames for motion scenes drawn BEHIND him: b####.jpg (the shot, 1080x1920) + p####.webp (him cut out).
  OMP_NUM_THREADS=1 python3 -I kit/tools/person_frames.py in.mp4 out_dir k K [a b]     run k=0..K-1 side by side; a b = seconds (30 fps)"""
import sys, os, cv2, numpy as np
from PIL import Image
from rembg import remove, new_session
src, out, k, K = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); a, b = (float(sys.argv[5]), float(sys.argv[6])) if len(sys.argv) > 6 else (0, 1e9)
os.makedirs(out, exist_ok=True); S = new_session("u2net_human_seg"); c = cv2.VideoCapture(src); fps = c.get(5); i = n = 0
while True:
    ok = c.grab(); t = i / fps; i += 1
    if not ok or t >= b: break
    if t < a or t - a < n / 30 - 1e-3: continue
    if n % K == k:
        g = cv2.resize(c.retrieve()[1], (1080, 1920), interpolation=cv2.INTER_AREA)
        p = np.asarray(remove(Image.fromarray(g[::2, ::2, ::-1]), session=S, only_mask=True, post_process_mask=True))
        p = cv2.resize(p, (1080, 1920), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        al = np.clip(cv2.GaussianBlur(p, (0, 0), 2) * 1.25 - .15, 0, 1)
        cv2.imwrite(f"{out}/b{n:04d}.jpg", g, [1, 92]); cv2.imwrite(f"{out}/p{n:04d}.webp", np.dstack([g, (al * 255).astype(np.uint8)]), [64, 92])
    n += 1
print("frames", n)
