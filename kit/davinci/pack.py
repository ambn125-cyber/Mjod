"""Pack an ad for DaVinci Resolve: python3 kit/davinci/pack.py name clean.mp4 captioned.mp4 sfx_cfg.json spec.py out.zip [video_kbps]
clean / captioned = same length + voice only; writes name/{clean,captioned}.mp4, voice.wav, sfx.wav, captions.srt + install.bat + script."""
import json, os, re, shutil, subprocess, sys, tempfile, zipfile
name, clean, cap, cfg, spec, out = sys.argv[1:7]; kb = int(sys.argv[7]) if len(sys.argv) > 7 else 2500
here = os.path.dirname(os.path.abspath(__file__)); tmp = tempfile.mkdtemp(); d = f"{tmp}/{name}"; os.mkdir(d)
run = lambda *a, **k: subprocess.run(a, check=True, **k)
ff = ("ffmpeg", "-v", "error", "-y")
nf = int(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", cap]))
for s, o in ((clean, "clean"), (cap, "captioned")):
    run(*ff, "-i", s, "-an", "-frames:v", str(nf), "-c:v", "libx264", "-preset", "medium", "-b:v", f"{kb}k", "-maxrate", f"{kb*2}k", "-bufsize", f"{kb*4}k",
        "-g", "30", "-pix_fmt", "yuv420p", "-movflags", "+faststart", f"{d}/{o}.mp4")
# effects alone = the same mixer on a silent copy; one shared gain keeps the approved balance
sil = f"{tmp}/sil.mp4"; env = dict(os.environ, SFX_CFG=open(cfg).read()); mixer = f"{here}/../tools/sfx_real.py"
run(*ff, "-i", cap, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-shortest", sil)
run(sys.executable, "-I", mixer, sil, f"{tmp}/fx.mp4", env=env); run(sys.executable, "-I", mixer, cap, f"{tmp}/mix.mp4", env=env)
e = subprocess.run(["ffmpeg", "-i", f"{tmp}/mix.mp4", "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
import numpy as np
pcm = [np.frombuffer(subprocess.check_output([*ff, "-i", s, "-vn", "-ac", "2", "-ar", "48000", "-f", "f32le", "-"]), np.float32) for s in (cap, f"{tmp}/fx.mp4")]
m = min(map(len, pcm)); peak = 20 * np.log10(max(np.abs(pcm[0][:m] + pcm[1][:m]).max(), np.abs(pcm[0]).max()))   # float: AAC decodes above 0 dBFS
g = min(-14 - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), 6, -1.5 - peak)   # never clip: he can raise it in Resolve
for s, o in ((cap, "voice"), (f"{tmp}/fx.mp4", "sfx")):
    run(*ff, "-i", s, "-vn", "-af", f"volume={g}dB,apad,atrim=0:{nf/30}", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", f"{d}/{o}.wav")
ns = dict(pop=lambda a, b, top=None, big=None, tag=None, **k: dict(a=a, b=b, t=" ".join(x[0] for x in (top, big, tag) if x)), card=lambda *a, **k: None)
exec(open(spec).read(), ns)
ts = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t % 1 * 1000) % 1000)
with open(f"{d}/captions.srt", "w", encoding="utf-8") as f:
    for i, c in enumerate([c for c in ns["EV"] if c], 1): f.write(f"{i}\n{ts(c['a'])} --> {ts(c['b'])}\n{c['t']}\n\n")
z = zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED)
z.writestr("install.bat", open(f"{here}/install.bat").read().replace("\n", "\r\n")); z.write(f"{here}/Mjod_Import.lua", "Mjod_Import.lua")
for x in sorted(os.listdir(d)): z.write(f"{d}/{x}", f"{name}/{x}")
z.close(); shutil.rmtree(tmp); print("gain", round(g, 1), "dB", os.path.getsize(out) // 1000000, "MB")
