"""Mix simple sound effects under an existing video's audio, at given times (output time).
SFX_CFG='{"whoosh":[1.2, 4.3], "kaching":[197.8]}' python3 -I kit/tools/sfx_simple.py in.mp4 out.mp4
Effects come from sfx_rz.py's synths (ka-ching) plus a soft whoosh; kept well under the voice."""
import json, os, subprocess, sys, wave
import numpy as np

VIDEO, OUT = sys.argv[1:3]
CFG = json.loads(os.environ["SFX_CFG"])
SR = 48000
rng = np.random.default_rng(7)
tt = lambda d: np.arange(int(d * SR)) / SR


def norm(x):
    return x / (np.abs(x).max() + 1e-9)


def hp_noise(n, cut, top=None):
    sp = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR)
    m = (f > cut) & ((f < top) if top else True)
    return np.fft.irfft(sp * m, n)


def kaching():
    d = 0.9; t = tt(d); n = len(t)
    ka = np.zeros(n); m = int(0.05 * SR)
    ka[:m] = hp_noise(m, 1800) * np.exp(-np.arange(m) / SR * 90)
    bell = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in
               ((2637, 1.0, 5.5), (3520, .6, 7), (5274, .35, 9), (7040, .2, 12)))
    bell = np.concatenate([np.zeros(int(0.07 * SR)), bell])[:n]
    coins = hp_noise(n, 4500) * np.exp(-np.maximum(t - 0.07, 0) * 9) * (t > 0.07) * 0.25
    return norm(0.7 * ka + bell + coins)


def whoosh():
    d = 0.45; n = int(d * SR); x = np.linspace(0, 1, n)
    env = np.sin(np.pi * x ** 0.7) ** 2
    # band-passed noise whose centre sweeps up: crude filter by mixing two bands over time
    lo, hi = hp_noise(n, 300, 1500), hp_noise(n, 1500, 6000)
    return norm((lo * (1 - x) + hi * x) * env)


def pop():
    """short bubbly pop (sine drop 900→250 Hz) for a word / icon bouncing in"""
    d = 0.12; t = tt(d); f = 250 + 650 * np.exp(-t * 40)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 32))


def ding():
    """bright tick for a checklist item"""
    d = 0.35; t = tt(d)
    return norm(sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1568, 1), (2349, .5), (3136, .25))) * np.exp(-t * 14))


def shimmer():
    """soft golden sparkle for a luxury keyword"""
    d = 1.1; t = tt(d); out = np.zeros(len(t))
    for k, f in enumerate((2093, 2637, 3136, 3951, 4699, 5274)):
        st = int(k * 0.045 * SR); tk = t[:len(t) - st]
        out[st:] += np.sin(2 * np.pi * f * tk) * np.exp(-tk * 5) * (0.9 ** k)
    air = hp_noise(len(t), 6000) * np.exp(-t * 6) * 0.15
    return norm(out + air)


def boom():
    """deep cinematic hit under a big number"""
    d = 1.4; t = tt(d); f = 42 + 60 * np.exp(-t * 9)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
    click = hp_noise(len(t), 1500, 5000) * np.exp(-t * 60) * 0.25
    return norm(body + click)


def whistle():
    """old steam-train whistle: detuned chord + breath + vibrato"""
    d = 1.6; t = tt(d); env = np.minimum(1, t / 0.12) * np.minimum(1, (d - t) / 0.35)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * t)
    tone = sum(a * np.sin(2 * np.pi * f * np.cumsum(vib) / SR) for f, a in ((392, 1), (494, .8), (587, .7), (784, .25)))
    breath = hp_noise(len(t), 800, 3500) * 0.35
    return norm((tone + breath) * env)


def bed(kind, d):
    """ambient beds: fire crackle / night crickets / desert wind (d seconds, faded)"""
    t = tt(d); n = len(t); fade = np.minimum(1, np.minimum(t, d - t) / 0.6)
    if kind == "fire":
        x = np.cumsum(rng.standard_normal(n)); x = hp_noise(n, 100, 900) * 0.4
        for i in rng.integers(0, n - 2000, int(d * 14)):
            m = rng.integers(200, 900); x[i:i + m] += hp_noise(m, 2000, 8000) * np.exp(-np.arange(m) / SR * 300) * rng.uniform(.5, 2)
    elif kind == "crickets":
        x = np.zeros(n)
        for f0, rate, ph in ((4400, 4.2, 0), (4900, 3.6, .7)):
            am = (np.sin(2 * np.pi * rate * t + ph) > 0.4) * (0.5 + 0.5 * np.sin(2 * np.pi * 30 * t))
            x += np.sin(2 * np.pi * f0 * t) * am
        x += hp_noise(n, 200, 1200) * 0.15
    else:  # wind
        lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * t + 1)
        x = hp_noise(n, 150, 900) * lfo + hp_noise(n, 900, 2500) * 0.3 * lfo
    return norm(x) * fade


FX = {"pop": (pop, 0.16, 0.0), "ding": (ding, 0.13, 0.0), "whoosh": (whoosh, 0.22, -0.12), "kaching": (kaching, 0.30, 0.0),
      "shimmer": (shimmer, 0.22, -0.05), "boom": (boom, 0.30, -0.05), "whistle": (whistle, 0.16, 0.0)}
BEDS = {"fire": 0.45, "crickets": 0.05, "wind": 0.07}   # (synth, gain, lead-in seconds)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", VIDEO, "-f", "s16le", "-ac", "2", "-ar", str(SR), "-"],
                     capture_output=True).stdout
a = np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768
fx = np.zeros(len(a), np.float32); n_ev = 0
for name, times in CFG.items():
    if name in BEDS:
        for t0, t1 in times:
            s = bed(name, t1 - t0) * BEDS[name]; i = int(t0 * SR); e = min(len(fx), i + len(s))
            fx[i:e] += s[:e - i]; n_ev += 1
        continue
    fn, g, lead = FX[name]; s = fn() * g
    for t in times:
        i = int((t + lead) * SR)
        if 0 <= i < len(fx):
            e = min(len(fx), i + len(s)); fx[i:e] += s[:e - i]; n_ev += 1
mix = np.clip(a + fx[:, None], -1, 1)
tmp = OUT + ".wav"
with wave.open(tmp, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO, "-i", tmp, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
os.remove(tmp)
print("events", n_ev, file=sys.stderr)
