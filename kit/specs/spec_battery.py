# البطاريات battery shop (طريق ضباء · حي الروضة; mobile battery change) — style 13 POP2
# sign neon green + orange facade, white outlines; white tag; source times
G_ = ((45, 200, 70), (255, 255, 255)); O_ = ((240, 110, 30), (255, 255, 255)); T_ = ((130, 70, 220), (255, 255, 255)); W_ = (255, 255, 255)
Y_POP = 400; POP2 = True; COUNT = False; TAG = (255, 255, 255)
def B(text, t, col, st=0.2): return (text, t, col, [round(t + i * st, 2) for i in range(len(text.split()))])
def KW(t0, t1, word, tw, top=None, tt=None, tag=None, ta=None, y=None, col=G_):
    kw = dict(big=B(word, tw, col))
    if top: kw["top"] = (top, tt, W_)
    if tag: kw["tag"] = (tag, ta)
    if y: kw["y"] = y
    return pop(t0, t1, **kw)
EV = [
    KW(0.05, 2.02, "طفت سيارتك؟", 0.9, top="قطعت البطارية", tt=0.1, col=O_),
    KW(2.04, 5.06, "يوصلون لك", 2.6, top="وين ما كنت", tt=2.1, tag="ويغيرون بطاريتك", ta=3.6),
    KW(5.08, 8.44, "بدون رسوم إضافية", 6.6, top="يغيرونها عندك", tt=5.3, col=O_),
    KW(8.46, 10.96, "خدمة سريعة", 9.9),
    KW(10.98, 13.24, "جميع أنواع البطاريات", 11.4, top="متوفر", tt=11.0),
    KW(13.26, 16.62, "دلكو والياباني", 13.8, col=O_),
    KW(16.64, 20.52, "والإندونيسي والسعودي", 18.4, top="الكوري", tt=17.0, col=O_),
    KW(20.54, 23.48, "تمارا", 22.4, top="الدفع متوفر", tt=21.0, col=T_),
    KW(23.50, 28.42, "طريق ضباء", 25.3, top="موقعهم ما يضيع", tt=23.8, tag="اكتب في قوقل ماب واحصلهم على طول", ta=26.3),
    KW(28.44, 32.87, "حي الروضة", 29.0, top="موقعهم في", tt=28.5, tag="تواصلوا معهم على الرقم", ta=30.6, col=O_),
]
