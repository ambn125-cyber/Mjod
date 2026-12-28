"""Background music bed under a talking video — ducked under the voice, synced to the shot cuts.

usage: python3 -I kit/tools/music_bed.py in.mp4 out.mp4 MOOD_or_FILE [options]
  MOOD   = hype | luxury | calm | sport | cinematic | arabic | kids  (picks kit/music/mk_<mood>_*.mp3, first or --pick N)
           or a path to any mp3/wav.
  --level -24     music loudness relative to the voice in dB (iaz style: -24 to -30; -20 = clearly heard)
  --duck 8        extra dB the music drops while he talks (sidechain); 0 = no ducking
  --sync          slide the track start so its beats land on the video's shot cuts (scene detection)
  --start 12.5    start the track at this second (overrides --sync)
  --quiet A-B     extra -8 dB between A and B seconds (explainers, phone demos); repeatable
  --hits 3.1,5.8  extra moments to land on a beat (pops / WHIP times from the spec), used with --sync
  --pick N        Nth track of the mood (0-based)
  --beats         also print the beat times inside the video (paste into a spec: pops / WHIP on the beat)
Voice level is kept as it is; output = video copied + new audio (AAC 192k) with a soft limiter.
"""
import glob, json, os, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SR = 22050
args = sys.argv[1:]
if len(args) < 3: print(__doc__); sys.exit(1)
VID, OUT, MOOD = args[:3]; opts = args[3:]
def opt(name, default=None, cast=float):
    if name in opts: return cast(opts[opts.index(name) + 1])
    return default
level = opt("--level", -26.0); duck = opt("--duck", 8.0); start = opt("--start"); pick = opt("--pick", 0, int)
quiet = [tuple(map(float, opts[i + 1].split("-"))) for i, o in enumerate(opts) if o == "--quiet"]
if os.path.exists(MOOD): track = MOOD
else:
    c = sorted(glob.glob(os.path.join(ROOT, "kit", "music", f"mk_{MOOD}_*.mp3")))
    if not c: sys.exit(f"no tracks for mood {MOOD}: " + ", ".join(sorted({os.path.basename(p).split('_')[1] for p in glob.glob(os.path.join(ROOT, 'kit/music/mk_*.mp3'))})))
    track = c[pick % len(c)]
print("track", os.path.basename(track), file=sys.stderr)

def load(p, sr=SR):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.float32)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VID], capture_output=True, text=True).stdout)
tdur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", track], capture_output=True, text=True).stdout)

import librosa
m = load(track); tempo, bt = librosa.beat.beat_track(y=m, sr=SR, units="time")
bt = np.asarray(bt); tempo = float(np.atleast_1d(tempo)[0])
print(f"tempo {tempo:.0f} bpm, {len(bt)} beats", file=sys.stderr)

if start is None and "--sync" in opts:
    sc = subprocess.run(["ffmpeg", "-v", "error", "-i", VID, "-vf", "select='gt(scene,0.3)',metadata=print:file=-", "-an", "-f", "null", "-"],
                        capture_output=True, text=True).stdout
    cuts = np.array([float(l.split("pts_time:")[1]) for l in sc.splitlines() if "pts_time:" in l])
    if len(cuts) < 6:   # edited videos (whips, blur) score lower: retry with a softer threshold
        sc = subprocess.run(["ffmpeg", "-v", "error", "-i", VID, "-vf", "select='gt(scene,0.15)',metadata=print:file=-", "-an", "-f", "null", "-"],
                            capture_output=True, text=True).stdout
        cuts = np.array([float(l.split("pts_time:")[1]) for l in sc.splitlines() if "pts_time:" in l])
    hits = opt("--hits", None, str)
    if hits: cuts = np.concatenate([cuts, np.array([float(x) for x in hits.split(",")])])
    best, bs = 0.0, -1
    span = max(0.0, tdur - dur) if tdur > dur else min(tdur, 30.0)
    for s in np.arange(0, max(0.05, min(span, 60.0)), 0.02):
        b = bt[(bt >= s) & (bt < s + dur)] - s
        if len(cuts) == 0 or len(b) == 0: break
        d = np.abs(cuts[:, None] - b[None, :]).min(1)
        score = np.sum(np.exp(-(d / 0.06) ** 2))
        if score > bs: bs, best = score, s
    start = best
    print(f"sync: {len(cuts)} cuts, start {start:.2f}s, {bs:.1f} cuts on a beat", file=sys.stderr)
start = start or 0.0

# loudness: measure voice RMS where he talks, set music RMS = voice + level
v = load(VID); hop = 2205
r = np.array([np.sqrt(np.mean(v[i:i + hop] ** 2) + 1e-12) for i in range(0, len(v) - hop, hop)])
vdb = 20 * np.log10(np.percentile(r, 80) + 1e-9)
seg = m[int(start * SR):int((start + min(dur, tdur - start)) * SR)]
mdb = 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)
gain = vdb + level - mdb
print(f"voice {vdb:.1f} dB, music {mdb:.1f} dB -> gain {gain:+.1f} dB", file=sys.stderr)

vol = f"volume={gain:.2f}dB"
for a, b in quiet: vol += f",volume=enable='between(t,{a},{b})':volume=-8dB"
loop = "" if tdur - start >= dur else f"-stream_loop -1 "
fo = max(0, dur - 1.8)
chain = (f"[1:a]atrim=start={start},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,{vol},"
         f"afade=t=in:d=0.6,afade=t=out:st={fo:.2f}:d=1.8,atrim=0:{dur:.3f}[mus];")
chain += "[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[vo][key];"
if duck > 0:
    thr = 10 ** ((vdb - 14) / 20)
    ratio = min(20, 1 + duck / 2.5)
    chain += f"[mus][key]sidechaincompress=threshold={thr:.5f}:ratio={ratio:.1f}:attack=40:release=450:makeup=1[md];"
else:
    chain += "[key]anullsink;[mus]anull[md];"
chain += "[vo][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]"
cmd = ["ffmpeg", "-v", "error", "-y", "-i", VID] + (["-stream_loop", "-1"] if loop else []) + ["-i", track, "-filter_complex", chain,
       "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT]
subprocess.run(cmd, check=True)
if "--beats" in opts:
    b = bt[(bt >= start) & (bt < start + dur)] - start
    print("beats", json.dumps([round(float(x), 2) for x in b]))
print("ok", OUT, file=sys.stderr)
