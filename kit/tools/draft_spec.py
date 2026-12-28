"""Draft a render_iaz spec straight from a transcribe.py output — style 13 (أبو زيد POP2) or 9 (مزدوج) — so the timing work is done.

usage: python3 -I kit/tools/draft_spec.py tr.txt out_spec.py [cfg.json]
cfg (all optional) = {
  "style": 13 | 9,
  "col": [240,190,60], "ol": [60,35,0],          # brand colour for keywords / prices
  "fix": {"مطبعية": "طبيعية"},                    # word corrections
  "keys": ["خصم", "مجاناً", "عرض"],               # words that become the big coloured line
  "max_words": 4, "max_dur": 2.4, "gap": 0.35,    # caption splitting
  "y": 1300, "skip": [[20, 30]]                   # default y, ranges left clean (no captions)
}
Rules baked in (from CLAUDE.md): captions break at pauses/sentence ends, never more than max_words, prices
(«25 ريال», «9.95», «50%») become the big line in the brand colour with the words before them as the top line,
no «·» dots, «ب179» → «179». Prints a summary; ALWAYS read the draft, fix names/prices, then preview frames.
"""
import json, re, sys

TR, OUT = sys.argv[1:3]; C = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {}
FIX = C.get("fix", {}); KEYS = set(C.get("keys", [])); MAXW = C.get("max_words", 4); MAXD = C.get("max_dur", 2.4)
GAP = C.get("gap", 0.35); SKIP = C.get("skip", []); STYLE = C.get("style", 13)
AR = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

words = []
for line in open(TR, encoding="utf-8"):
    m = re.match(r"\s+([\d.]+)-([\d.]+)\s+(.*)", line)
    if not m: continue
    w = m.group(3).strip(); end = bool(re.search(r"[.؟?!،]$", w)); w = w.strip("،.؟?!,").translate(AR)
    if not w: continue
    w = FIX.get(w, w); w = re.sub(r"^(ب|بـ)(\d)", r"\2", w)
    t0, t1 = float(m.group(1)), float(m.group(2))
    if any(a <= t0 < b for a, b in SKIP): continue
    if w in ("ب", "بـ"): continue
    if w in ("%", "٪") and words: words[-1][2] += "%"; continue
    if words and re.match(r"^[.,]\d", w): words[-1][2] += w; words[-1][1] = t1; continue
    words.append([t0, t1, w, end])

num = lambda w: bool(re.search(r"\d", w))
UNIT = {"ريال", "ريالات", "هللة", "%", "كيلو", "لتر", "ساعة", "دقيقة", "دقائق", "حبة", "حبات", "قطعة", "يوم", "أيام"}
caps, cur = [], []
for i, x in enumerate(words):
    if cur and (x[0] - cur[-1][1] > GAP or len(cur) >= MAXW or x[1] - cur[0][0] > MAXD) and not (num(cur[-1][2]) and x[2] in UNIT):
        caps.append(cur); cur = []
    cur.append(x)
    if x[3] and not num(x[2]): caps.append(cur); cur = []
if cur: caps.append(cur)

col = tuple(C.get("col", (240, 190, 60))); ol = tuple(C.get("ol", (60, 35, 0))); y = C.get("y", 1300)
L = [f'"""Draft from {TR} by draft_spec.py — check names, prices and positions (faces!) before rendering."""',
     f"K = ({col}, {ol}); W_ = (255, 255, 255)"]
if STYLE == 13:
    L += [f"Y_POP = {y}", "POP2 = True", "COUNT = False", "AUTO_FACE = True", f"TAG = {col}", "EV = ["]
else:
    L += [f"COLOR = {col}", "Y_DUO = 420", "DUO_BIG = 170", "EV = ["]
n_big = 0
for k, c in enumerate(caps):
    t0 = round(c[0][0], 2); t1 = round((caps[k + 1][0][0] - 0.02) if k + 1 < len(caps) else c[-1][1] + 0.6, 2)
    t1 = min(t1, round(c[-1][1] + 1.2, 2))
    ws = [x[2] for x in c]
    ni = next((j for j, w in enumerate(ws) if num(w)), None)
    ki = next((j for j, w in enumerate(ws) if w in KEYS), None)
    bi = ni if ni is not None else ki
    if bi is not None:
        j1 = bi + 1 + (1 if bi + 1 < len(ws) and ws[bi + 1] in UNIT else 0)
        big, top = " ".join(ws[bi:j1]), " ".join(ws[:bi] + ws[j1:])
        bt = [round(x[0], 2) for x in c[bi:j1]]; n_big += 1
        if STYLE == 13:
            tp = f'top=("{top}", {t0}, W_), ' if top else ""
            L.append(f'    pop({t0}, {t1}, {tp}big=("{big}", {bt[0]}, K, {bt})),')
        else:
            L.append(f'    duo({t0}, {t1}, ("{top or big}", {t0}), ("{big}", {bt[0]})),')
    else:
        txt = " ".join(ws)
        if STYLE == 13: L.append(f'    pop({t0}, {t1}, big=("{txt}", {t0}, W_, {[round(x[0], 2) for x in c]})),')
        else: L.append(f'    plain({t0}, {t1}, "{txt}", {t0}),')
L.append("]")
open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
print(f"{len(words)} words -> {len(caps)} captions ({n_big} with a price/keyword) -> {OUT}", file=sys.stderr)
print("tip: delete filler captions (iaz style = key points only), set y per shot, add logo/ico/zoom.", file=sys.stderr)
