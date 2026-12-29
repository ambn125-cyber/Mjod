"""Mix real sound-effect files (kit/sfx/*.mp3, Mixkit free licence) under a video's audio.
SFX_CFG = {"name": {"file": "kit/sfx/x.mp3", "peak": sec_of_peak_in_file, "len": seconds_to_use, "db": target_rms_dBFS,
                    "at": [t, ...]  (peak lands on t)   or   "beds": [[t0, t1], ...] (ambient, looped/trimmed; optional "fade": [in, out] s)}}
python3 -I kit/tools/sfx_real.py in.mp4 out.mp4"""
import json, os, subprocess, sys, wave
import numpy as np
VIDEO, OUT = sys.argv[1:3]; CFG = json.loads(os.environ["SFX_CFG"]); SR = 48000
load = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                                              capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
a = load(VIDEO); fx = np.zeros_like(a); n = 0
def fit(s, db):
    r = np.sqrt((s ** 2).mean()) + 1e-9; return s * (10 ** (db / 20) / r)
def fade(s, fi, fo):
    m = len(s); e = np.ones(m)
    i = min(m, int(fi * SR)); o = min(m, int(fo * SR))
    if i: e[:i] = np.linspace(0, 1, i)
    if o: e[-o:] = np.minimum(e[-o:], np.linspace(1, 0, o))
    return s * e[:, None]
for name, c in CFG.items():
    src = load(c["file"]); src = src[int(c.get("start", 0) * SR):]
    if "at" in c:
        L = int(c["len"] * SR); pk = c.get("peak", 0.0) - c.get("start", 0)
        s = fade(src[:L], 0.02, min(0.4, c["len"] / 3)); s = fit(s, c["db"])
        for t in c["at"]:
            i = int((t - pk) * SR); j = max(0, -i); i = max(0, i); e = min(len(fx), i + len(s) - j)
            fx[i:e] += s[j:j + e - i]; n += 1
    for t0, t1 in c.get("beds", []):
        L = int((t1 - t0) * SR); reps = int(np.ceil(L / len(src))); s = np.concatenate([src] * reps)[:L]
        s = fit(fade(s, *c.get("fade", [0.8, 0.8])), c["db"]); i = int(t0 * SR); e = min(len(fx), i + L); fx[i:e] += s[:e - i]; n += 1
mix = a + fx; mix = mix / max(1.0, np.abs(mix).max() / 0.98)  # turn down instead of clipping
tmp = OUT + ".wav"
with wave.open(tmp, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO, "-i", tmp, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True); os.remove(tmp); print("events", n, file=sys.stderr)
