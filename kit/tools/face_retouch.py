"""Light, natural face retouch (no reshaping): python3 -I kit/tools/face_retouch.py in out.mp4 [--amt 1] [--a S --b S] [--preview t,.. ] [--compare]
Skin only: soft smoothing that keeps pores, even colour, less redness, less shine, small lift under the eyes and on the
shadow side; eyes / brows / beard get slightly crisper. Features and face shape are never moved. Run on the SOURCE before captions.
"""
import argparse, subprocess, sys, os
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, '..', 'models', 'face_detection_yunet_2023mar.onnx')

class Reader:                                   # ffmpeg decode with the file's own matrix (OpenCV's guess shifted colours to pink)
    def __init__(s, path, a, n, W, H):
        cs = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_space', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().strip(',')
        s.m = cs if cs in ('bt709', 'smpte170m', 'bt470bg') else 'bt709'; s.sh = (H, W, 3)
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a:.5f}', '-i', path, '-frames:v', str(n), '-an', '-sws_flags', 'accurate_rnd+full_chroma_int+bicubic',
            '-vf', f'scale=in_color_matrix={s.m}:out_range=pc,format=bgr24', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    def read(s):
        b = s.p.stdout.read(s.sh[0] * s.sh[1] * 3)
        return (True, np.frombuffer(b, np.uint8).reshape(s.sh).copy()) if len(b) == s.sh[0] * s.sh[1] * 3 else (False, None)

def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def detect_all(path, a, b):
    c = cv2.VideoCapture(path); fps = c.get(5); W, H = int(c.get(3)), int(c.get(4))
    k = 960 / max(W, H); sz = (round(W * k), round(H * k))
    d = cv2.FaceDetectorYN.create(MODEL, '', sz, 0.7)
    i0, i1 = round(a * fps), round(b * fps) if b else 10**9
    c.set(1, i0); out = []; i = i0
    while i < i1:
        ok, f = c.read()
        if not ok: break
        _, r = d.detect(cv2.resize(f, sz, interpolation=cv2.INTER_AREA))
        r = [] if r is None else [x for x in r if x[2] / k > 60]
        out.append(max(r, key=lambda x: x[2] * x[3])[:14] / k if len(r) else None); i += 1
    # temporal smoothing, broken at shot cuts / lost faces; gaps up to 6 frames are bridged
    n = len(out)
    for j in range(n):
        if out[j] is None:
            p = next((q for q in range(j - 1, max(-1, j - 7), -1) if out[q] is not None), None)
            q = next((q for q in range(j + 1, min(n, j + 7)) if out[q] is not None), None)
            if p is not None and q is not None and np.abs(out[p][:2] - out[q][:2]).max() < out[p][2] * .4:
                out[j] = out[p] + (out[q] - out[p]) * (j - p) / (q - p)
    sm = []
    for j in range(n):
        if out[j] is None: sm.append(None); continue
        s = np.zeros(14); w = 0
        for q in range(max(0, j - 3), min(n, j + 4)):
            if out[q] is not None and np.abs(out[q][:2] - out[j][:2]).max() < out[j][2] * .25:
                g = np.exp(-((q - j) / 2) ** 2); s += out[q] * g; w += g
        sm.append(s / w)
    return sm, fps, W, H, i0

def retouch(f, r, amt):
    H, W = f.shape[:2]
    x, y, w, h = r[:4]; pts = r[4:14].reshape(5, 2)
    x0, y0 = int(max(0, x - w * .5)), int(max(0, y - h * .4)); x1, y1 = int(min(W, x + w * 1.5)), int(min(H, y + h * 1.4))
    roi = f[y0:y1, x0:x1]; p = pts - [x0, y0]; g = roi.astype(np.float32) / 255
    hh, ww = roi.shape[:2]; Y, X = np.mgrid[0:hh, 0:ww].astype(np.float32)
    eR, eL, no, mR, mL = p; ec = (eR + eL) / 2; mc = (mR + mL) / 2
    ang = np.arctan2(eL[1] - eR[1], eL[0] - eR[0]); ca, sa = np.cos(ang), np.sin(ang)
    def el(cx, cy, rx, ry, s=.35):          # soft ellipse in the face's own axes
        dx, dy = X - cx, Y - cy; u = (dx * ca + dy * sa) / rx; v = (-dx * sa + dy * ca) / ry
        return 1 - ss(np.sqrt(u * u + v * v), 1 - s, 1 + s * .3)
    ed = max(np.linalg.norm(eL - eR), w * .3)
    face = el(x + w / 2 - x0, y + h * .5 - y0, w * .56, h * .58)
    lab = cv2.cvtColor(g, cv2.COLOR_BGR2LAB); L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    # skin colour is learned from this face (cheeks + nose), so it follows the light of each shot
    s = max(2, int(ed * .12)); samp = []
    for q in (no, (eR + mR) / 2, (eL + mL) / 2, ec + (ec - no) * .55):
        cx, cy = int(q[0]), int(q[1]); z = lab[max(0, cy - s):cy + s, max(0, cx - s):cx + s].reshape(-1, 3)
        if len(z): samp.append(z)
    samp = np.concatenate(samp); med = np.median(samp, 0); hiL = np.percentile(samp[:, 0], 80)
    dc = np.hypot(A - med[1], (B - med[2])); skin = 1 - ss(cv2.GaussianBlur(dc, (0, 0), 1.2), 11, 20)
    skin *= ss(cv2.GaussianBlur(L, (0, 0), 1.5), med[0] * .42, med[0] * .62)
    feat = np.maximum.reduce([el(*eR, ed * .30, ed * .17), el(*eL, ed * .30, ed * .17), el(*mc, np.linalg.norm(mL - mR) * .62, ed * .26)])
    m = cv2.GaussianBlur(face * skin * (1 - feat), (0, 0), max(1, ed * .025))
    # smoothing: remove mid-size blotches, keep most of the finest texture
    sg = max(1.5, ed * .055)
    base = cv2.bilateralFilter(lab, 0, 9, sg * 1.6); fine = L - cv2.GaussianBlur(L, (0, 0), max(.7, ed * .012))
    L2 = L + (base[..., 0] + fine * .8 - L) * m * .52 * amt
    big = max(3, ed * .16); nm = cv2.GaussianBlur(m, (0, 0), big) + 1e-3
    A2 = A + (cv2.GaussianBlur(A * m, (0, 0), big) / nm  - A) * m * .4 * amt
    B2 = B + (cv2.GaussianBlur(B * m, (0, 0), big) / nm - B) * m * .4 * amt
    A2 -= np.clip(A2 - med[1], 0, 8) * m * .25 * amt
    over = np.clip(L2 - (hiL + 2), 0, None); L2 -= over * .3 * m * amt                      # shine
    low = cv2.GaussianBlur(L2 * m, (0, 0), big) / nm
    L2 += np.clip(hiL - low, 0, 22) * .10 * m * amt                                          # shadow side
    dn = np.array([-sa, ca]); ue = np.maximum(el(*(eR + dn * ed * .27), ed * .27, ed * .13, .7), el(*(eL + dn * ed * .27), ed * .27, ed * .13, .7))
    L2 += ue * np.clip(hiL - low, 0, 14) * .28 * m * amt
    crisp = np.clip(face * (1 - m), 0, 1) * np.maximum(feat, 1 - skin)
    L2 += np.clip(L - cv2.GaussianBlur(L, (0, 0), max(1, ed * .02)), -6, 6) * crisp * .5 * amt
    o = cv2.cvtColor(np.dstack([np.clip(L2, 0, 100), A2, B2]).astype(np.float32), cv2.COLOR_LAB2BGR)
    out = f.copy(); k = np.clip(face * 4, 0, 1)[..., None]
    out[y0:y1, x0:x1] = np.clip((g + (o - g) * k) * 255 + .5, 0, 255).astype(np.uint8); return out

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--amt', type=float, default=1)
    ap.add_argument('--a', type=float, default=0); ap.add_argument('--b', type=float, default=0); ap.add_argument('--preview'); q = ap.parse_args()
    if q.preview:
        for t in map(float, q.preview.split(',')):
            rs, fps, W, H, i0 = detect_all(q.src, max(0, t - .1), t + .15); c = cv2.VideoCapture(q.src); i = min(len(rs) - 1, round(t * fps) - i0)
            c.set(1, i0 + i); _, f = c.read(); r = rs[i]
            if r is None: print(t, 'no face'); continue
            o = retouch(f, r, q.amt); x, y, w, h = r[:4]; b = np.s_[int(max(0, y - h * .5)):int(y + h * 1.4), int(max(0, x - w * .45)):int(x + w * 1.45)]
            cv2.imwrite(f'{q.out}_{t:g}.png', cv2.resize(np.hstack([f[b], o[b]]), None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC))
        sys.exit()
    rs, fps, W, H, j0 = detect_all(q.src, max(0, q.a - .3), q.b + .3 if q.b else 0)   # margin: parts rendered side by side join without a jump
    i0 = round(q.a * fps); rs = rs[i0 - j0:(round(q.b * fps) - j0) if q.b else None]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-ss', f'{i0 / fps:.5f}', '-i', q.src,
        '-map', '0:v', '-map', '1:a?', '-shortest', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+bicubic', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', q.out], stdin=subprocess.PIPE)
    c = Reader(q.src, max(0, (i0 - .5) / fps), len(rs), W, H)
    for r in rs:
        ok, f = c.read()
        if not ok: break
        p.stdin.write((f if r is None else retouch(f, r, q.amt)).tobytes())
    p.stdin.close(); p.wait(); print('faces', sum(r is not None for r in rs), 'of', len(rs))
