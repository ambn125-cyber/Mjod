"""Colour-grade presets (ffmpeg filters) — one look per kind of ad, applied to the SOURCE before captions.

usage: python3 -I kit/tools/grade.py in.mp4 out.mp4 <preset> [strength 0..1.5] [--preview t1,t2]
presets:
  food     warm, juicy: +saturation, warm mids, slight contrast            (restaurants, sweets, cafés)
  luxury   rich gold: deeper blacks, warm highlights, softer saturation      (perfume, oud, jewellery, chocolate)
  clinic   clean cool: brighter, neutral-cool whites, low saturation         (dental, derma, pharmacy, optics)
  night    lifts shadows, cools blacks, keeps neon/fire warm                 (storefronts at night, camps)
  store    punchy + bright: whites cleaner, colours pop                      (supermarkets, clothes, tours)
  vivid    strong pop for kids / games / hype
--preview writes <out>_<t>.png before/after side by side instead of rendering the video.
"""
import subprocess, sys

SRC, OUT, P = sys.argv[1:4]; a = sys.argv[4:]
k = float(a[0]) if a and not a[0].startswith("--") else 1.0
L = lambda base, d: base + (d * k)   # scale each change by strength
PRE = {
    "food":   f"eq=saturation={L(1, .22)}:contrast={L(1, .06)}:gamma={L(1, .02)},colorbalance=rm={.05*k}:gm={.01*k}:bm={-.05*k}:rh={.03*k}:bh={-.03*k},unsharp=5:5:{.35*k}",
    "luxury": f"eq=saturation={L(1, .05)}:contrast={L(1, .10)}:gamma={L(1, -.03)},colorbalance=rs={.02*k}:bs={-.04*k}:rh={.06*k}:gh={.03*k}:bh={-.06*k},curves=all='0/0 0.08/0.05 0.5/0.5 1/1'",
    "clinic": f"eq=saturation={L(1, -.08)}:contrast={L(1, .04)}:brightness={.03*k}:gamma={L(1, .05)},colorbalance=rh={-.02*k}:bh={.03*k}:bm={.02*k},unsharp=5:5:{.3*k}",
    "night":  f"eq=saturation={L(1, .12)}:contrast={L(1, .05)}:gamma={L(1, .12)},colorbalance=bs={.06*k}:rs={-.02*k}:rh={.04*k}:bh={-.02*k},hqdn3d=1.5:1.5:4:4",
    "store":  f"eq=saturation={L(1, .15)}:contrast={L(1, .08)}:brightness={.02*k},colorbalance=bh={.02*k}:rh={-.01*k},unsharp=5:5:{.4*k}",
    "vivid":  f"eq=saturation={L(1, .35)}:contrast={L(1, .10)}:gamma={L(1, .03)},unsharp=5:5:{.45*k}",
}
if P not in PRE: sys.exit("presets: " + ", ".join(PRE))
vf = PRE[P]
if "--preview" in a:
    for t in a[a.index("--preview") + 1].split(","):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", t, "-i", SRC, "-frames:v", "1", "-filter_complex",
                        f"[0:v]scale=540:-2,split[a][b];[b]{vf}[g];[a][g]hstack", f"{OUT}_{float(t):.2f}.png"], check=True)
    sys.exit(0)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-vf", vf, "-c:v", "libx264", "-crf", "14", "-preset", "medium",
                "-pix_fmt", "yuv420p", "-c:a", "copy", OUT], check=True)
print("ok", OUT, file=sys.stderr)
