# طاووق Tawouk v3 (Dec 2026, presenter seated at the branch) — same 2 offers: بوكس طاووق 16 / وجبة التوفير 19, limited time, all branches
# style 13 POP2 brand orange + blue; seated with the box mid-frame → pops on the table (y 1350); POV over the trays → pops high on the jacket (y 400);
# small poster cards only at the end over the storefront night shot; source times
O_ = ((245, 125, 20), (255, 255, 255)); B_ = ((25, 100, 195), (255, 255, 255)); W_ = (255, 255, 255); Y_ = ((255, 210, 40), (60, 30, 0))
POP2 = True; COUNT = False; TAG = (255, 255, 255); Y_POP = 400
BOX = "kit/brands/tawouk/poster_box.png"; TAWFEER = "kit/brands/tawouk/poster_tawfeer.png"
def B(text, t, col, st=0.2): return (text, t, col, [round(t + i * st, 2) for i in range(len(text.split()))])
def KW(t0, t1, word, tw, top=None, tt=None, tag=None, ta=None, y=Y_POP, col=O_):
    kw = dict(big=B(word, tw, col), y=y)
    if top: kw["top"] = (top, tt, W_)
    if tag: kw["tag"] = (tag, ta)
    return pop(t0, t1, **kw)
EV = [
    KW(0.00, 1.68, "16 ريال بس", 0.72, top="خذ لك وجبة", tt=0.0, col=Y_, y=420),
    KW(1.70, 3.26, "طاووق", 2.62, top="العرض تحصله عند", tt=1.70, y=420),
    KW(3.28, 4.22, "بوكس طاووق", 3.58, y=1350),
    KW(4.24, 5.60, "4 قطع ستربس", 4.24, y=1250, col=B_),
    KW(5.62, 6.60, "بطاطس وخبز وثوم", 5.62, y=420, col=O_),
    KW(6.62, 7.80, "16 ريال", 6.92, top="كلها بـ", tt=6.62, col=Y_, y=400),
    KW(7.82, 10.00, "وجبة التوفير", 9.24, top="تبي دجاج قطع؟", tt=7.82),
    KW(10.02, 12.50, "4 قطع دجاج", 10.02, tag="بطاطس + خبز + 2 ثوم", ta=10.96, col=B_),
    KW(12.52, 13.64, "19 ريال", 12.52, col=Y_),
    KW(13.66, 15.08, "مقرمش من برا", 14.40, y=380),
    KW(15.10, 15.88, "وطري من جوا", 15.10, y=380, col=B_),
    KW(15.90, 18.22, "الفترة محدودة", 16.24, top="العرض", tt=15.90, tag="الحقوا عليه قبل يخلص", ta=17.04, y=545),
    KW(18.24, 19.68, "جميع الفروع", 19.08, top="العرض متوفر في", tt=18.24, col=B_, y=420),
    KW(19.70, 22.01, "طاووق", 20.42, top="اكتب في قوقل ماب", tt=19.70, tag="وبتحصلهم على طول", ta=20.86, y=420),
    card(18.24, 22.01, BOX, 18.40, cx=290, cy=1330, w=330, r=18),
    card(18.24, 22.01, TAWFEER, 18.70, cx=790, cy=1330, w=330, r=18),
]
