"""Short version (story / Snap ad, ~15–20 s) of a delivered ad, cut at sentence ends from a transcribe.py output.

usage: python3 -I kit/tools/short_cut.py final.mp4 tr.txt out.mp4 [--target 18] [--keep 0,3] [--drop 5] [--t0 0] [--music]
  tr.txt = transcript of the SAME timeline as final.mp4 (or the source + --t0 offset if final starts later).
Picks: the first sentence (hook) + every sentence with a price / number / offer word, by score, then the last
sentence (location / call to action), until --target seconds; --keep / --drop force sentence indexes (printed).
Each piece is cut with 0.08 s padding and short audio fades, re-encoded, joined with the concat demuxer
(a single trim/concat filtergraph got OOM-killed on long ads). Captions are already burned in, so they follow.
"""
import os, re, subprocess, sys, tempfile

FIN, TR, OUT = sys.argv[1:4]; a = sys.argv[4:]
g = lambda k, d, f=float: f(a[a.index(k) + 1]) if k in a else d
TARGET = g("--target", 18.0); T0 = g("--t0", 0.0)
KEEP = {int(x) for x in g("--keep", "", str).split(",") if x}; DROP = {int(x) for x in g("--drop", "", str).split(",") if x}
segs = []
for line in open(TR, encoding="utf-8"):
    m = re.match(r"\[([\d.]+)-([\d.]+)\]\s*(.*)", line)
    if m: segs.append([float(m.group(1)) - T0, float(m.group(2)) - T0, m.group(3).strip()])
OFFER = ("خصم", "مجان", "عرض", "عروض", "ريال", "%", "جائز", "جوائز", "هدية", "ببلاش", "فقط", "أول", "جديد", "حصري", "سحب", "فرع")
def score(s):
    t = s[2]; return 3 * len(re.findall(r"\d+", t)) + sum(2 for w in OFFER if w in t) + (1 if len(t.split()) <= 10 else 0)
for i, s in enumerate(segs): print(f"{i:2d} [{s[0]:6.2f}-{s[1]:6.2f}] sc {score(s):2d}  {s[2]}", file=sys.stderr)
pick = {0, len(segs) - 1} | KEEP
tot = lambda: sum(segs[i][1] - segs[i][0] for i in pick)
for i in sorted(range(1, len(segs) - 1), key=lambda i: -score(segs[i])):
    if i in DROP or score(segs[i]) == 0: continue
    if tot() + segs[i][1] - segs[i][0] > TARGET + 1.5: continue
    pick.add(i)
pick -= DROP; order = sorted(pick)
print("picked", order, f"{tot():.1f}s", file=sys.stderr)
tmp = tempfile.mkdtemp(); lst = os.path.join(tmp, "l.txt")
with open(lst, "w") as L:
    for k, i in enumerate(order):
        s0, s1 = max(0, segs[i][0] - 0.08), segs[i][1] + 0.08; d = s1 - s0; p = os.path.join(tmp, f"{k}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s0:.3f}", "-i", FIN, "-t", f"{d:.3f}", "-af",
                        f"afade=t=in:d=0.03,afade=t=out:st={max(0, d - 0.05):.3f}:d=0.05", "-c:v", "libx264", "-crf", "18",
                        "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", p], check=True)
        L.write(f"file '{p}'\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT, file=sys.stderr)
