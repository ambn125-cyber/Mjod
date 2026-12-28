"""Pre-delivery check: finds moments where our overlays cover a face, leave the frame or sit under TikTok/Snap UI.

usage: python3 -I kit/tools/qc.py final.mp4 source.mp4 report.png [--step 0.5] [--t0 0]
  --skip A-B  ignore a window (repeatable)
  source = the clip the captions were rendered on (same timing; --t0 if final starts later in the source).
How: overlay mask = |final - source| (blurred, thresholded) → compared with YuNet faces found in the SOURCE frame,
the frame edges and the UI zones (right button column x>930 & 700<y<1500, bottom caption bar y>1600, top y<200).
Prints one line per problem and writes report.png = contact sheet of the flagged frames (red = face box,
yellow = UI zones, magenta = overlay pixels on a problem). Exit code 1 if anything is flagged.
Effects that change the whole frame (zoom, whip, crack, phone explainer, grade) also show as "overlay" — those
windows are skipped automatically (>20% of the frame differs or one blob >8%); add --skip A-B for others.
"""
import os, subprocess, sys
import numpy as np
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIN, SRC, REP = sys.argv[1:4]; a = sys.argv[4:]
STEP = float(a[a.index("--step") + 1]) if "--step" in a else 0.5
T0 = float(a[a.index("--t0") + 1]) if "--t0" in a else 0.0
SKIP = [tuple(map(float, a[i + 1].split("-"))) for i, o in enumerate(a) if o == "--skip"]   # e.g. --skip 35-53.6 (phone explainer)
W, H = 540, 960   # analyse at half size
det = cv2.FaceDetectorYN.create(os.path.join(ROOT, "kit/models/face_detection_yunet_2023mar.onnx"), "", (W, H), 0.8, 0.3, 50)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", FIN],
                           capture_output=True, text=True).stdout)
cf, cs = cv2.VideoCapture(FIN), cv2.VideoCapture(SRC)
def grab(cap, t):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
    return cv2.resize(f, (W, H)) if ok else None
UI = [((465, 350), (540, 750), "أزرار تيك توك"), ((0, 800), (540, 960), "شريط الوصف تحت"), ((0, 0), (540, 100), "أعلى الشاشة")]
bad, shots = [], []
for t in np.arange(0.2, dur - 0.1, STEP):
    f, s = grab(cf, t), grab(cs, t + T0)
    if f is None or s is None: continue
    # undo zoom punch-ins / slight seek offsets: align the source to the final with ORB + similarity transform
    try:
        orb = cv2.ORB_create(1500); g1, g2 = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY), cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        k1, d1 = orb.detectAndCompute(g1, None); k2, d2 = orb.detectAndCompute(g2, None)
        mt = sorted(cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2), key=lambda z: z.distance)[:300]
        A, inl = cv2.estimateAffinePartial2D(np.float32([k1[z.queryIdx].pt for z in mt]), np.float32([k2[z.trainIdx].pt for z in mt]),
                                             method=cv2.RANSAC, ransacReprojThreshold=2.0)
        if A is not None and inl.sum() > 40: s = cv2.warpAffine(s, A, (W, H), borderMode=cv2.BORDER_REPLICATE)
    except Exception: pass
    d = cv2.absdiff(cv2.GaussianBlur(f, (5, 5), 0), cv2.GaussianBlur(s, (5, 5), 0)).max(2)
    m = (d > 60).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))   # drop thin edge residue, keep letter strokes
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 120]).astype(np.uint8)
    frac = m.mean()
    big = max([st[i, 4] for i in range(1, n)], default=0) / m.size
    if frac > 0.2 or big > 0.08 or frac < 0.002: continue   # full-frame effect (crack, whip, glass panel) or nothing drawn
    if any(a_ <= t <= b_ for a_, b_ in SKIP): continue
    _, fs = det.detect(s); probs = []
    for x in (fs if fs is not None else []):
        x0, y0, w, h = [int(v) for v in x[:4]]
        if h < 28: continue
        y0 = max(0, y0 - int(0.3 * h)); h = int(h * 1.3)  # forehead + ghutra
        cov = m[y0:y0 + h, max(0, x0):x0 + w].mean() if w > 0 and h > 0 else 0
        if cov > 0.12: probs.append(("وجه", (x0, y0, w, h), cov))
    for (ax, ay), (bx, by), name in UI:
        cov = m[ay:by, ax:bx].mean()
        if cov > 0.10: probs.append((name, (ax, ay, bx - ax, by - ay), cov))
    edge = max(m[:, :6].mean(), m[:, -6:].mean())
    if edge > 0.08: probs.append(("طالع برا الشاشة", (0, 0, W, H), edge))
    if probs:
        bad.append((t, probs))
        v = f.copy(); v[m > 0] = (0.5 * v[m > 0] + (127, 0, 127)).astype(np.uint8)
        for name, (x0, y0, w, h), _ in probs:
            cv2.rectangle(v, (x0, y0), (x0 + w, y0 + h), (0, 0, 255) if name == "وجه" else (0, 220, 255), 3)
        cv2.putText(v, f"{t:.1f}s", (12, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
        shots.append(cv2.resize(v, (270, 480)))
# merge neighbouring flags into ranges
rng = []
for t, p in bad:
    kinds = sorted({k for k, _, _ in p})
    if rng and t - rng[-1][1] <= STEP * 1.5 and rng[-1][2] == kinds: rng[-1][1] = t
    else: rng.append([t, t, kinds])
for a_, b_, k in rng: print(f"{a_:6.1f}–{b_:6.1f}s  {'، '.join(k)}")
if shots:
    shots = shots[:40]; cols = 8; rows = (len(shots) + cols - 1) // cols
    sheet = np.zeros((rows * 480, cols * 270, 3), np.uint8)
    for i, im in enumerate(shots): sheet[(i // cols) * 480:(i // cols + 1) * 480, (i % cols) * 270:(i % cols + 1) * 270] = im
    cv2.imwrite(REP, sheet)
print(f"QC: {len(rng)} problem ranges" + (f" → {REP}" if shots else " — clean"), file=sys.stderr)
sys.exit(1 if rng else 0)
