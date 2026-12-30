#!/usr/bin/env python3
"""Opens only the WALL behind him (he stays on his sofa / chair with everything in front): b####.jpg + p####.webp (him + furniture, wall cut out).
  frames first:  kit/tools/person_frames.py in.mov dir k K        (gives b####.jpg)
  1) OMP_NUM_THREADS=1 python3 -I wall_frames.py mask dir cfg.json k K      raw masks of the upper body (run k=0..K-1 side by side)
  1b) shots with "head":1 (painting / white wall behind a white shemagh): OMP_NUM_THREADS=1 python3 -I wall_frames.py head dir cfg.json k K
  2) python3 -I wall_frames.py line dir cfg.json [shot,..]                   follows the top edge of the sofa, writes p####.webp + line.jpg
cfg {"box":[y0,y1], "shots":[{"n":"1955","f":[first,last+1],"line":[[x,y],..]},..]}  line = sofa top edge on the MIDDLE frame of the shot (±60 px is enough:
the real edge is found where the colour turns warmer than the wall, column by column, and followed through the shot)"""
import sys, json, os, cv2, numpy as np
mode, D, cfg = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])); Y0, Y1 = cfg["box"]; J = lambda i: f"{D}/b{i:04d}.jpg"
if mode == "mask":
    from PIL import Image
    from rembg import remove, new_session
    k, K = int(sys.argv[4]), int(sys.argv[5]); A, B = new_session("u2net_human_seg"), new_session("u2net")
    for i in range(k, cfg["shots"][-1]["f"][1], K):
        if not os.path.exists(J(i)): break
        g = cv2.imread(J(i))[Y0:Y1]; im = Image.fromarray(g[:, :, ::-1])
        a, b = [np.asarray(remove(im, session=s, only_mask=True)).astype(np.float32) / 255 for s in (A, B)]
        v = g.astype(np.float32); lite = np.clip((v.min(2) - 150) / 25, 0, 1)   # u2net only adds the white top of the shemagh next to the head
        near = cv2.dilate((a > .5).astype(np.uint8), np.ones((61, 41), np.uint8)); cv2.imwrite(f"{D}/m{i:04d}.png", np.maximum(a, b * lite * near) * 255)
    sys.exit()
if mode == "head":
    from PIL import Image
    from rembg import remove, new_session
    k, K = int(sys.argv[4]), int(sys.argv[5]); S = new_session("isnet-general-use"); det = cv2.FaceDetectorYN.create(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../models/face_detection_yunet_2023mar.onnx"), "", (540, 960), .6, .3, 50)
    for sh in cfg["shots"]:
        if not sh.get("head"): continue
        a, b = sh["f"]; F = {}
        for i in range(a, b, 2):
            _, z = det.detect(cv2.resize(cv2.imread(J(i)), (540, 960)))
            if z is not None: F[i] = max(z, key=lambda q: q[2] * q[3])[:4] * 2
        ks = sorted(F); w, h = [float(np.median([F[q][j] for q in ks])) for j in (2, 3)]; med = lambda q, j: np.median([F[n][j] + F[n][j + 2] / 2 for n in ks[max(0, q - 3):q + 4]])
        for i in range(a, b):
            if i % K != k: continue
            q = min(range(len(ks)), key=lambda n: abs(ks[n] - i)); x, y, s = med(q, 0) - w / 2, med(q, 1) - h / 2, int(3.25 * h); ox, oy = int(x + w / 2 - s / 2), int(y - .92 * h)
            g = cv2.copyMakeBorder(cv2.imread(J(i)), 0, s, s, s, cv2.BORDER_REPLICATE)[max(0, oy):oy + s, ox + s:ox + 2 * s]
            cv2.imwrite(f"{D}/h{i:04d}.png", np.asarray(remove(Image.fromarray(g[:, :, ::-1]), session=S, only_mask=True))); json.dump([float(x), float(y), w, h], open(f"{D}/h{i:04d}.json", "w"))
    sys.exit()
want = sys.argv[4].split(",") if len(sys.argv) > 4 else None; X = np.arange(0, 1080, 8)


def edge(i, guess, w):
    g = cv2.GaussianBlur(cv2.imread(J(i)), (0, 0), 2).astype(np.float32); c = np.cumsum((g[..., 2] - g[..., 1]) / (g.max(2) + 20) * 100, 0)
    m = cv2.dilate(cv2.imread(f"{D}/m{i:04d}.png", 0), np.ones((25, 45), np.uint8)); out = np.full(len(X), np.nan)
    for j, x in enumerate(X):
        y = np.arange(int(guess[j]) - w, int(guess[j]) + w); d = (c[y + 26, x] - c[y + 2, x]) / 24 - (c[y - 2, x] - c[y - 26, x]) / 24 - .02 * abs(y - guess[j]); q = int(d.argmax())
        yy = y[q]; inside = Y0 <= yy < Y1 and m[yy - Y0, x] > 40
        if d[q] > 2.2 and not inside: out[j] = yy
    ok = ~np.isnan(out)
    if ok.sum() < 12: return guess
    r = out - guess; s = np.interp(X, X[ok], r[ok]); s = np.array([np.median(s[max(0, j - 9):j + 10]) for j in range(len(X))]); return guess + s


def heads(M, a, b):
    """the head comes from its own tight cut-out (h####.png, made by `head`), the full-frame mask keeps the hands and body"""
    for i in range(a, b):
        q = cv2.imread(f"{D}/h{i:04d}.png", 0); x, y, w, h = json.load(open(f"{D}/h{i:04d}.json")); W = np.zeros(M[i].shape, np.float32)
        W[:max(1, int(y + 1.02 * h) - Y0), max(0, int(x - .75 * w)):int(x + 1.75 * w)] = 1; W = cv2.GaussianBlur(W, (0, 0), 5); H = np.zeros(M[i].shape, np.float32); s = q.shape[0]; ox, oy = int(x + w / 2 - s / 2), int(y - .92 * h) - Y0
        y0, y1, x0, x1 = max(0, oy), min(H.shape[0], oy + s), max(0, ox), min(1080, ox + s); H[y0:y1, x0:x1] = q[y0 - oy:y1 - oy, x0 - ox:x1 - ox]; M[i] = (M[i] * (1 - W) + H * W).astype(np.uint8)


for S in cfg["shots"]:
    if want and S["n"] not in want: continue
    a, b = S["f"]; mid = (a + b) // 2; L = {}; p = np.array(S["line"], float); L[mid] = edge(mid, np.interp(X, p[:, 0], p[:, 1]), 60)
    for rng in (range(mid + 1, b), range(mid - 1, a - 1, -1)):
        q = L[mid]
        for i in rng: L[i] = q = .5 * q + .5 * edge(i, q, 16) if S.get("slow", 1) else edge(i, q, 30)
    # the sofa is rigid: one edge shape per shot, moved + tilted per frame (an arm crossing the edge can no longer bend it)
    A = np.stack([L[i] for i in range(a, b)]); base = np.median(A - np.median(A - L[mid], 1)[:, None], 0); base = np.array([np.median(base[max(0, j - 14):j + 15]) for j in range(len(X))]); u = X / 1080.
    for i in range(a, b):
        r = L[i] - base; k = np.ones(len(X), bool)
        for _ in range(6): f = np.polyfit(u[k], r[k], 1); e = np.abs(r - np.polyval(f, u)); k = e < max(2.5, np.percentile(e, 60))
        L[i] = base + np.polyval(f, u)
    M = {i: cv2.imread(f"{D}/m{i:04d}.png", 0) for i in range(a, b)}
    if S.get("head"): heads(M, a, b)
    for i in range(a, b):
        ids = [min(b - 1, max(a, i + d)) for d in (-2, -1, 0, 1, 2)]; ln = np.mean([L[j] for j in ids], 0) - 7   # a sliver of real wall above the sofa is invisible on the rebuilt wall; cutting into the sofa is not
        md = np.median(np.stack([M[j] for j in ids]), 0).astype(np.float32) / 255; m = np.maximum(M[i].astype(np.float32) / 255, cv2.erode(md, np.ones((7, 7))))
        m = np.clip((cv2.GaussianBlur(m, (0, 0), 1.2) - .25) / .6, 0, 1); al = np.zeros((1920, 1080), np.float32); al[Y0:Y1] = m; al[Y1:] = 1
        yy = np.arange(1920)[:, None] - np.interp(np.arange(1080), X, ln)[None]; al = np.maximum(al, np.clip(yy / 5 + .5, 0, 1))
        n, lab, st, _ = cv2.connectedComponentsWithStats((al > .3).astype(np.uint8)); big = 1 + st[1:, 4].argmax(); al[(lab != big)] = 0
        g = cv2.imread(J(i)); cv2.imwrite(f"{D}/p{i:04d}.webp", np.dstack([g, (al * 255).astype(np.uint8)]), [64, 92])
    print(S["n"], "ok", flush=True)
