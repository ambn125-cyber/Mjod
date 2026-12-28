"""pixelfx sprite sheet -> full-canvas transparent PNG frames for ffmpeg overlay.
usage: pixelfx_frames.py sheet.json out_dir dur t_start [from_frame] [cx cy scale]
The effect's pivot lands on (cx,cy); scaled with nearest-neighbour so the pixels stay crisp."""
import json, sys, os
from PIL import Image
j, out = sys.argv[1], sys.argv[2]; dur, ts = float(sys.argv[3]), float(sys.argv[4])
f0 = int(sys.argv[5]) if len(sys.argv) > 5 else 0
cx, cy, sc = (int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8])) if len(sys.argv) > 8 else (540, 960, 4)
d = json.load(open(j)); m = d["meta"]["pixelfx"]; sheet = Image.open(os.path.join(os.path.dirname(j), d["meta"]["image"])).convert("RGBA")
px, py = m["pivot"]; fps = m["fps"]; os.makedirs(out, exist_ok=True)
for i in range(int(round(dur * 30)) + 1):
    t = i / 30; fr = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); k = f0 + int((t - ts) * fps)
    if t >= ts and k < len(d["frames"]):
        r = d["frames"][k]["frame"]; s = sheet.crop((r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"])).resize((r["w"] * sc, r["h"] * sc), Image.NEAREST)
        fr.alpha_composite(s, (cx - px * sc, cy - py * sc)) if 0 <= cx - px * sc and 0 <= cy - py * sc else fr.paste(s, (cx - px * sc, cy - py * sc), s)
    fr.save(f"{out}/f{i:04d}.png")
