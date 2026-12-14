# طاووق Tawouk v4 (Dec 2026) — new «تريبل إيت» charcoal chicken burger 8.88, بوكس طاووق 16, وجبة التوفير 19, fixed prices (not an offer)
# MIX أبو زيد words (brand orange + blue, white outlines) + حسن عواد orange price cards with white riyal sign
O_ = ((245, 125, 20), (255, 255, 255)); B_ = ((25, 100, 195), (255, 255, 255)); W_ = (255, 255, 255)
POP2 = True; COUNT = False; TAG = (255, 255, 255); Y_POP = 380
PC_BG = (245, 125, 20); PC_RS = (255, 255, 255); PC_RTL = True; PC_SIZE = 120
def B(text, t, col, st=0.2): return (text, t, col, [round(t + i * st, 2) for i in range(len(text.split()))])
def K(t0, t1, word, tw, top=None, tt=None, tag=None, ta=None, y=None, col=O_):
    kw = dict(big=B(word, tw, col), y=y or (545 if top else Y_POP))
    if top: kw["top"] = (top, tt, W_)
    if tag: kw["tag"] = (tag, ta)
    return pop(t0, t1, **kw)
EV = [
    # storefront + presenter inside (head high) → low
    K(0.00, 3.26, "البرغر الجديد", 0.42, y=1180), pc(0.00, 3.26, ("8.88", 1.52), y=1460),
    K(3.28, 5.28, "تريبل إيت", 4.70, top="منتج جديد", tt=3.62, y=1300, col=B_),
    # burger close-ups → high
    K(5.30, 8.60, "مشوي على الجمر", 6.26, tag="والطعم رهيب", ta=7.22),
    K(8.62, 9.96, "صوص كريمي", 8.62, tag="من فوق ومن تحت", ta=9.22, col=B_),
    K(9.98, 11.90, "بسعر", 9.98), pc(9.98, 11.90, ("8.88", 10.40), y=640),
    K(11.92, 14.36, "بهالحجم وبهالطعم", 12.64, top="ما تلقى برغر", tt=11.92, col=B_),
    K(14.38, 19.60, "بوكس طاووق", 15.74, tag="4 ستربس وبطاطس وخبز وثومتين", ta=17.16), pc(14.38, 19.60, ("16", 16.26), y=790),
    K(19.62, 23.88, "وجبة التوفير", 19.62, tag="4 قطع دجاج وبطاطس وخبز وثومتين", ta=21.54, col=B_), pc(19.62, 23.88, ("19", 20.56), y=790),
    K(23.90, 26.10, "السعر ثابت", 25.04, tag="مو عرض", ta=25.72),
    K(26.12, 27.52, "جربوا جديدهم", 26.68, col=B_),
    # night storefront, sign at the top → low
    K(27.54, 30.33, "طاووق", 28.46, tag="اكتب في قوقل ماب", ta=27.54, y=1300),
]
