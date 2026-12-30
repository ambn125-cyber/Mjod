#!/usr/bin/env python3
"""فرز اللقطات الخام: أحسن إعادة لكل جملة، بدون غلط ولا سكتات.
  scan  : python3 -I kit/tools/raw_sort.py scan  clips_dir work_dir [--script script.txt] [--names "أسماء، أسعار"] [--order a,b,c]
  build : python3 -I kit/tools/raw_sort.py build work_dir/plan.json out.mp4
script.txt = one spoken line per row (much more accurate: every line is searched in all the clips).
scan writes plan.json (edit it: "pick" = index of the take, "drop": true, order of "lines"), plan.txt (Arabic, readable) and
shots.png (shots with no speech, near-identical ones grouped, the steadiest / sharpest first). build only joins the spoken lines."""
import sys, os, json, re, subprocess, wave, argparse, glob, unicodedata
from difflib import SequenceMatcher
import numpy as np
SR = 16000
EXT = ('.mp4', '.mov', '.m4v', '.MP4', '.MOV', '.M4V')
UNITS = 'صفر واحد اثنين ثلاثة اربعة خمسة ستة سبعة ثمانية تسعة عشرة'.split()
TENS = dict(zip('عشرين ثلاثين اربعين خمسين ستين سبعين ثمانين تسعين مية ميه الف'.split(), '20 30 40 50 60 70 80 90 100 100 1000'.split()))


def norm(w):
    w = ''.join(c for c in unicodedata.normalize('NFKC', w) if unicodedata.category(c)[0] in 'LN' or c == '.')
    w = re.sub('[أإآ]', 'ا', w).replace('ى', 'ي').strip('.')
    w = w.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789'))
    for k, u in enumerate(UNITS):
        if w in (u, u[:-1] if u.endswith('ة') else u): return str(k)
    if w in TENS: return TENS[w]
    w = w.replace('ة', 'ه')
    return w[2:] if w.startswith('ال') and len(w) > 4 else w


def same(a, b): return a == b or (min(len(a), len(b)) > 1 and SequenceMatcher(None, a, b, False).ratio() >= (.6 if min(len(a), len(b)) > 5 else .72))


def align(a, b):
    """longest common subsequence with fuzzy words → matched pairs"""
    n, m = len(a), len(b); T = np.zeros((n + 1, m + 1), int)
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            T[i, j] = 1 + T[i + 1, j + 1] if same(a[i], b[j]) else max(T[i + 1, j], T[i, j + 1])
    i = j = 0; P = []
    while i < n and j < m:
        if same(a[i], b[j]) and T[i, j] == 1 + T[i + 1, j + 1]: P.append((i, j)); i += 1; j += 1
        elif T[i + 1, j] >= T[i, j + 1]: i += 1
        else: j += 1
    return P


def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)


def probe(f):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:format_tags=creation_time:stream=codec_type,color_transfer', '-of', 'json', f], capture_output=True, text=True).stdout or '{}')
    s = j.get('streams', []); v = [x for x in s if x['codec_type'] == 'video']
    return dict(dur=float(j.get('format', {}).get('duration', 0)), made=j.get('format', {}).get('tags', {}).get('creation_time', ''),
                audio=any(x['codec_type'] == 'audio' for x in s), hdr=bool(v) and v[0].get('color_transfer') in ('arib-std-b67', 'smpte2084'), video=bool(v))


def energy(a, hop=160):
    n = len(a) // hop
    return 20 * np.log10(np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-6)      # one value per 10 ms


def voiced(e):
    lo, hi = np.percentile(e, 10), np.percentile(e, 95)
    return e > (max(lo + 8, hi - 32) if hi - lo > 12 else 99)


def runs(m, gap, least):
    """True runs of a mask in seconds, joining holes shorter than gap"""
    idx = np.flatnonzero(m); R = []
    for i in idx:
        if R and i - R[-1][1] <= gap * 100: R[-1][1] = i
        else: R.append([i, i])
    return [(a / 100, (b + 1) / 100) for a, b in R if (b + 1 - a) / 100 >= least]


def hear(model, a, names):
    def tr(x, off):
        S, _ = model.transcribe(x, language='ar', word_timestamps=True, beam_size=5, condition_on_previous_text=False, initial_prompt=names or None)
        return [dict(w=w.word.strip(), a=off + w.start, b=off + w.end, p=round(w.probability, 2)) for s in S if s.no_speech_prob < .8 for w in s.words]
    e = energy(a); v = voiced(e); W = []
    # each stretch of speech on its own: heard together, whisper merges a broken-off take with the next one
    for x, y in runs(v, .7, .25):
        x, y = max(0, x - .15), min(len(a) / SR, y + .2)
        W += [w for w in tr(np.pad(a[int(x * SR):int(y * SR)], (0, SR // 2)), x) if v[int(w['a'] * 100):int(w['b'] * 100) + 1].mean() > .25]
    # whisper silently skips repeated / broken-off sentences → listen again to every voiced part it left empty
    m = v.copy()
    for w in W: m[max(0, int(w['a'] * 100) - 15):int(w['b'] * 100) + 15] = False
    for x, y in runs(m, .3, .5):
        W += [w for w in tr(a[int(max(0, x - .15) * SR):int((y + .15) * SR)], max(0, x - .15)) if w['a'] >= x - .2 and w['b'] <= y + .3]
    return sorted(W, key=lambda w: w['a']), e


def phrases(W, e):
    """words → phrases, split at real pauses"""
    P = []
    for w in W:
        if P and w['a'] - P[-1][-1]['b'] < .45 and not re.search('[.؟!?]$', P[-1][-1]['w']): P[-1].append(w)
        else: P.append([w])
    return P


def restart(ws):
    """«اليوم أنا جاي.. اليوم أنا جاي لكم»: position where the good start begins (2+ words said twice in a row)"""
    n = [norm(w['w']) for w in ws]
    for k in range(min(6, len(n) // 2), 1, -1):
        for i in range(len(n) - 2 * k + 1):
            if i <= 1 and all(same(x, y) for x, y in zip(n[i:i + k], n[i + k:i + 2 * k])): return i + k
    return 0


def take(clip, ws, e, cover=1.):
    x, y = ws[0]['a'], ws[-1]['b']
    seg = e[int(x * 100):int(y * 100) + 1]; gaps = [q['a'] - p['b'] for p, q in zip(ws, ws[1:])]
    conf = float(np.mean([w['p'] for w in ws])); hole = max(gaps, default=0)
    sc = 3 * cover + conf - .5 * min(hole, 2) - .1 * sum(g > .5 for g in gaps)
    return dict(clip=clip, a=round(x, 2), b=round(y, 2), text=' '.join(w['w'] for w in ws), cover=round(cover, 2), conf=round(conf, 2), hole=round(hole, 2), loud=round(float(np.median(seg)), 1) if len(seg) else -99, score=round(sc, 3), words=ws)


def choose(ts):
    """best score; when two takes are as good the later one wins (people stop once they are happy)"""
    if ts[0].get('loud') is not None:                                            # a take that is clearly quieter loses
        mx = max(t['loud'] for t in ts)
        for t in ts: t['score'] = round(t['score'] - .03 * max(0, mx - t['loud'] - 4), 3)
    top = max(t['score'] for t in ts); ok = [k for k, t in enumerate(ts) if t['score'] >= top - .12]
    return ok[-1], len(ok) > 1


def by_script(lines, H):
    out = []; last = (-1, -1.)
    for L in lines:
        n0 = [norm(w) for w in L.split() if norm(w)]; ts = []
        for c, (W, e) in enumerate(H):
            z = [norm(w['w']) for w in W]; n = []; k = 0
            while k < len(n0):                                    # «خذ لك» is often heard as «خذلك»
                two = ''.join(n0[k:k + 2])
                if k + 1 < len(n0) and two in z: n.append(two); k += 2
                else: n.append(n0[k]); k += 1
            starts = [i for i in range(len(z)) if any(same(z[i], q) for q in n[:2])]
            used = -1
            for i in starts:
                if i <= used: continue
                j = i                                         # window ends at a long pause or when the line is over
                while j + 1 < len(W) and j - i < len(n) * 1.6 + 1 and W[j + 1]['a'] - W[j]['b'] < 1.2: j += 1
                P = align(n, z[i:j + 1])
                if len(P) < max(1, .4 * len(n)): continue
                again = [s for s in starts if i < s <= i + P[-1][1] and any(same(z[s], z[i + q]) for q in (0,))]
                if again and len(align(n, z[again[-1]:j + 1])) >= len(P) - 1: continue            # broken start, a cleaner one follows
                p, q = i + P[0][1], i + P[-1][1]
                extra = (q - p + 1) - len(P)
                t = take(c, W[p:q + 1], e, len(P) / len(n)); t['score'] = round(t['score'] - .15 * extra, 3); ts.append(t); used = q
        out.append(dict(line=L, takes=ts))
    return out


def by_guess(H):
    G = []
    for c, (W, e) in enumerate(H):
        for ws in phrases(W, e):
            note = ''; r = restart(ws)
            if r: note = 'انحذفت بداية مكررة: ' + ' '.join(w['w'] for w in ws[:r]); ws = ws[r:]
            n = [norm(w['w']) for w in ws]; hit = None
            for back, g in enumerate(reversed(G)):
                m = max((t['n'] for t in g['takes']), key=len); P = align(m, n); s = len(P) / min(len(m), len(n))
                span = (P[-1][1] - P[0][1] + 1) if P else 99
                need = .6 if back < 4 else .8
                if len(P) >= (2 if back < 4 else 4) and s >= need and span <= len(P) * 1.6 + 1: hit = g; break
            t = take(c, ws, e); t['n'] = n; t['note'] = note
            if hit: hit['takes'].append(t)
            else: G.append(dict(line='', takes=[t]))
    for g in G:
        big = max((t['n'] for t in g['takes']), key=len)
        for t in g['takes']:
            t['cover'] = round(min(1, len(align(big, t['n'])) / len(big)), 2); t['score'] = round(t['score'] - 3 + 3 * t['cover'], 3); t.pop('n')
        g['line'] = max(g['takes'], key=lambda t: t['cover'])['text']
    return G


def shots(clips, H, wd):
    import cv2
    R = []
    for c, f in enumerate(clips):
        busy = H[c][0]; d = f['dur']; cap = cv2.VideoCapture(f['path']); prev = None; S = []
        for t in np.arange(.2, max(.3, d - .1), .25 if d < 40 else .5):
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, im = cap.read()
            if not ok: break
            h, w = im.shape[:2]; im = cv2.resize(im, (int(w * 480 / max(h, w)), int(h * 480 / max(h, w)))); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
            mv = 0. if prev is None else float(np.hypot(*cv2.phaseCorrelate(np.float32(prev), np.float32(g), cv2.createHanningWindow(g.shape[::-1], cv2.CV_32F))[0]))
            prev = g; S.append((float(t), cv2.Laplacian(g, cv2.CV_64F).var(), min(mv, 40), g.mean(), im, any(w['a'] - .1 <= t <= w['b'] + .1 for w in busy)))
        free = [s for s in S if not s[5]]
        far = runs(np.array([not any(w['a'] - .1 <= k / 100 <= w['b'] + .1 for w in busy) for k in range(int(d * 100))]), .05, 2.0)
        free = [s for s in free if len(busy) < 3 or any(x + .2 <= s[0] <= y - .2 for x, y in far)]
        if len(free) < 3: continue
        q = [s[1] for s in free]; best = max(range(len(free)), key=lambda k: np.mean(q[max(0, k - 2):k + 3]) / (1 + np.mean([s[2] for s in free[max(0, k - 2):k + 3]]) / 6))
        s = free[best]; hs = cv2.normalize(cv2.calcHist([cv2.cvtColor(s[4], cv2.COLOR_BGR2HSV)], [0, 1], None, [24, 16], [0, 180, 0, 256]), None).flatten()
        note = 'معتمة' if s[3] < 45 else 'محروقة' if s[3] > 215 else 'مهزوزة' if np.median([x[2] for x in free]) > 12 else ''
        R.append(dict(clip=c, best=round(s[0], 2), sharp=round(s[1]), shake=round(float(np.median([x[2] for x in free])), 1), note=note, im=s[4], h=hs, q=s[1] / (1 + s[2] / 6)))
    orb = cv2.ORB_create(600); G = []
    for r in R: r['k'] = orb.detectAndCompute(cv2.cvtColor(r['im'], cv2.COLOR_BGR2GRAY), None)[1]
    for r in R:
        for g in G:
            o = g[0]; hs = cv2.compareHist(r['h'], o['h'], cv2.HISTCMP_CORREL); n = 0
            if r['k'] is not None and o['k'] is not None:
                n = sum(1 for m in cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(r['k'], o['k'], k=2) if len(m) == 2 and m[0].distance < .75 * m[1].distance)
            if hs > .9 and n > 25 or n > 70: g.append(r); break
        else: G.append([r])
    if not G: return []
    rows = []
    for k, g in enumerate(G):
        g.sort(key=lambda r: -r['q'])
        for i, r in enumerate(g):
            t = np.full((300, 180, 3), 30, np.uint8); s = min(180 / r['im'].shape[1], 260 / r['im'].shape[0]); im = cv2.resize(r['im'], None, fx=s, fy=s); t[:im.shape[0], :im.shape[1]] = im
            cv2.putText(t, f"{'* ' if i == 0 else ''}G{k + 1} clip{r['clip'] + 1} {r['best']}s", (4, 288), 0, .42, (90, 230, 120) if i == 0 else (170, 170, 170), 1); rows.append(t)
    rows += [np.full((300, 180, 3), 30, np.uint8)] * (-len(rows) % 9)
    cv2.imwrite(f'{wd}/shots.png', np.vstack([np.hstack(rows[i:i + 9]) for i in range(0, len(rows), 9)]))
    return [[{k: r[k] for k in ('clip', 'best', 'sharp', 'shake', 'note')} for r in g] for g in G]


def scan(o):
    os.makedirs(o.work, exist_ok=True)
    F = [f for f in glob.glob(glob.escape(o.clips) + '/*') if f.endswith(EXT)]; I = {f: probe(f) for f in F}
    F = [f for f in F if I[f]['video']]; key = lambda f: (I[f]['made'] or '9', os.path.basename(f))
    if o.order: F = [next(f for f in F if x in os.path.basename(f)) for x in o.order.split(',')]
    else: F.sort(key=key)
    if not F: sys.exit('no video clips in ' + o.clips)
    from faster_whisper import WhisperModel
    M = WhisperModel('turbo', device='cpu', compute_type='int8'); clips, H = [], []
    for k, f in enumerate(F):
        clips.append(dict(path=os.path.abspath(f), **I[f])); a = np.zeros(SR, np.float32)
        if I[f]['audio']:
            wv = f'{o.work}/a{k + 1}.wav'; ff('-i', f, '-vn', '-ac', '1', '-ar', str(SR), '-af', 'highpass=f=80', wv)
            w = wave.open(wv); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        H.append(hear(M, a, o.names) if len(a) > SR * .3 else ([], np.full(10, -99.))); print(f'{k + 1}/{len(F)} {os.path.basename(f)} · {len(H[-1][0])} words', file=sys.stderr, flush=True)
    L = by_script([x.strip() for x in open(o.script, encoding='utf8') if x.strip()], H) if o.script else by_guess(H)
    for c, h in zip(clips, H): c['words'] = [[round(w['a'], 2), round(w['b'], 2)] for w in h[0]]
    for g in L:
        if not g['takes']: g.update(pick=None, flag='ما لقيتها في اللقطات'); continue
        g['pick'], close = choose(g['takes']); t = g['takes'][g['pick']]; fl = []
        if close: fl.append('فيه إعادة ثانية بنفس الجودة')
        if t['cover'] < .8: fl.append('ناقصة كلام')
        if t['conf'] < .6: fl.append('الصوت مو واضح')
        if len(g['takes']) > 1 and len({x['clip'] for x in g['takes']}) == 1 and len(t['words']) < 4: fl.append('يمكن التكرار مقصود')
        g['flag'] = ' · '.join(fl)
    sh = shots(clips, H, o.work); json.dump(dict(clips=clips, lines=L, shots=sh), open(f'{o.work}/plan.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    with open(f'{o.work}/plan.txt', 'w', encoding='utf8') as f:
        for k, g in enumerate(L):
            print(f"{k + 1}. {g['line']}" + (f"   ⚠ {g['flag']}" if g['flag'] else ''), file=f)
            for i, t in enumerate(g['takes']): print(f"     {'✔' if i == g['pick'] else '✘'} {i} لقطة {t['clip'] + 1} [{t['a']}–{t['b']}] درجة {t['score']} | {t['text']}" + (f" ({t['note']})" if t.get('note') else ''), file=f)
        for k, g in enumerate(sh): print(f"لقطات بدون كلام – مجموعة {k + 1}: " + '، '.join(f"لقطة {r['clip'] + 1} عند {r['best']} {r['note']}".strip() for r in g), file=f)
    print(open(f'{o.work}/plan.txt', encoding='utf8').read())


HDR = "zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=250,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.6:desat=0,zscale=t=bt709:m=bt709:r=tv,"


def build(o):
    from concurrent.futures import ThreadPoolExecutor
    P = json.load(open(o.plan, encoding='utf8')); wd = os.path.dirname(os.path.abspath(o.plan)); parts = []
    for g in P['lines']:
        if g.get('drop') or g['pick'] is None: continue
        t = g['takes'][g['pick']]; c = P['clips'][t['clip']]
        w = wave.open(f"{wd}/a{t['clip'] + 1}.wav"); e = energy(np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768); v = voiced(e)
        lo = max([q for p, q in c['words'] if q <= t['a'] + .03 and p < t['a']] + [0]); hi = min([p for p, q in c['words'] if p >= t['b'] - .03 and q > t['b']] + [c['dur']])
        x, y = t['a'], t['b']                                                    # real edges of the voice, never into the next take
        while x - .01 > lo and x > t['a'] - .35 and v[min(len(v) - 1, int((x - .01) * 100))]: x -= .01
        while y + .01 < hi and y < t['b'] + .45 and v[min(len(v) - 1, int((y + .01) * 100))]: y += .01
        x, y = max(lo, x - .08, 0), min(hi, y + .12, c['dur']); cut = [x]
        for p, q in zip(t['words'], t['words'][1:]):
            if q['a'] - p['b'] > .5:
                z = runs(~v[int(p['b'] * 100):int(q['a'] * 100)], .02, .3)     # shorten only truly silent pauses to ~0.2 s
                if z: s = max(z, key=lambda r: r[1] - r[0]); cut += [p['b'] + s[0] + .1, p['b'] + s[1] - .1]
        cut.append(y); parts += [(c, a, b) for a, b in zip(cut[::2], cut[1::2]) if b - a > .1]
    if not parts: sys.exit('nothing to build')
    def one(k):
        c, a, b = parts[k]; n = round((b - a) * 30) / 30; f = f'{wd}/part{k:03d}.mov'
        ff('-ss', f'{a:.3f}', '-i', c['path'], '-t', f'{n:.4f}', '-vf', (HDR if c['hdr'] else '') + 'scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,format=yuv420p,setsar=1', '-af', f'aresample=48000,apad,atrim=0:{n:.4f},afade=t=in:d=0.012,afade=t=out:st={max(0, n - .012):.4f}:d=0.012', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-c:a', 'pcm_s16le', '-ac', '2', f); return f
    with ThreadPoolExecutor(2) as T: fs = list(T.map(one, range(len(parts))))
    open(f'{wd}/parts.txt', 'w').write(''.join(f"file '{f}'\n" for f in fs))
    ff('-f', 'concat', '-safe', '0', '-i', f'{wd}/parts.txt', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', o.out)
    t = 0; cuts = []
    for _, a, b in parts: cuts.append(round(t, 2)); t += round((b - a) * 30) / 30
    print(f'{len(parts)} parts · {t:.1f}s · cuts at', cuts)
    for f in fs: os.remove(f)


p = argparse.ArgumentParser(); s = p.add_subparsers(dest='do', required=True); q = s.add_parser('scan'); q.add_argument('clips'); q.add_argument('work'); q.add_argument('--script'); q.add_argument('--names', default=''); q.add_argument('--order')
q = s.add_parser('build'); q.add_argument('plan'); q.add_argument('out'); o = p.parse_args(); (scan if o.do == 'scan' else build)(o)
