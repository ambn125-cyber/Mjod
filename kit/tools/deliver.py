"""Final encode for delivery: loudness to the TikTok/Snap standard + HQ and share files with the right bitrates.

usage: python3 -I kit/tools/deliver.py final.mp4 <name> [--lufs -14] [--no-loud]
  → <name>_HQ.mp4 + <name>_share.mp4 in the repo root (cwd), prints the HQ raw link for the current branch.
Loudness: two-pass loudnorm to -14 LUFS, true peak -1.5 dB (our renders came out at -7 LUFS = too loud; the apps turn
loud clips down and they sound squashed). Bitrates follow CLAUDE.md: HQ crf 20 / maxrate 6000k (>2 min: 3000k so
GitHub's 100 MB limit holds), share 2600k (>2 min: 1300k).
"""
import json, re, subprocess, sys

SRC, NAME = sys.argv[1:3]; a = sys.argv[3:]
LUFS = float(a[a.index("--lufs") + 1]) if "--lufs" in a else -14.0
run = lambda c: subprocess.run(c, capture_output=True, text=True)
dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC]).stdout)
af = []
if "--no-loud" not in a:
    r = run(["ffmpeg", "-hide_banner", "-i", SRC, "-vn", "-af", f"loudnorm=I={LUFS}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"]).stderr
    m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    print(f"loudness {m['input_i']} LUFS → {LUFS}", file=sys.stderr)
    af = ["-af", f"loudnorm=I={LUFS}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
                 f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000"]
long = dur > 120
hq = ["-b:v", "3000k", "-maxrate", "3600k", "-bufsize", "7200k"] if long else ["-crf", "20", "-maxrate", "6000k", "-bufsize", "12000k"]
sh = ["-b:v", "1300k", "-maxrate", "1600k", "-bufsize", "3200k"] if long else ["-b:v", "2600k", "-maxrate", "3200k", "-bufsize", "6000k"]
base = ["-c:v", "libx264", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC] + af + ["-c:a", "aac", "-b:a", "192k"] + base + hq + [f"{NAME}_HQ.mp4"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{NAME}_HQ.mp4", "-c:a", "copy"] + base + sh + [f"{NAME}_share.mp4"], check=True)
br = run(["git", "branch", "--show-current"]).stdout.strip()
for f in (f"{NAME}_HQ.mp4", f"{NAME}_share.mp4"):
    mb = int(run(["stat", "-c", "%s", f]).stdout) / 1e6
    print(f"{f}  {mb:.1f} MB" + ("  ⚠ >100 MB, GitHub will refuse" if mb > 100 else ""), file=sys.stderr)
print(f"https://github.com/ambn125-cyber/Mjod/raw/{br}/{NAME}_HQ.mp4")
