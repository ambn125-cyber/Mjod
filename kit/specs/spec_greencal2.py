# جرين كال Green Cal (healthy food; شارع الوالدين · مقابل سفن) — new products, style 13 POP2
# brand green (bright, white outline — dark green vanished on the green walls) + lime numbers; white tag; source times
G_ = ((40, 150, 85), (255, 255, 255)); L_ = ((198, 244, 50), (11, 70, 44)); W_ = (255, 255, 255)
Y_POP = 420; POP2 = True; COUNT = False; TAG = (255, 255, 255)
LG = "kit/brands/greencal/logo_card.png"
def B(text, t, col, st=0.2): return (text, t, col, [round(t + i * st, 2) for i in range(len(text.split()))])
def KW(t0, t1, word, tw, top=None, tt=None, tag=None, ta=None, y=None, col=G_):
    kw = dict(big=B(word, tw, col))
    if top: kw["top"] = (top, tt, W_)
    if tag: kw["tag"] = (tag, ta)
    if y: kw["y"] = y
    return pop(t0, t1, **kw)
EV = [
    KW(0.05, 3.52, "منتجات جديدة", 0.6, tag="وعروضهم مستمرة", ta=2.0, y=1300),
    KW(3.54, 5.76, "30%", 4.7, top="خصم بالمحل", tt=3.9, col=L_),
    KW(5.78, 9.50, "25%", 7.4, top="خصم بالتطبيق", tt=6.2, tag="مع توصيل مجاني", ta=8.3, col=L_),
    KW(9.52, 12.24, "شيش طاووق", 11.3, top="دجاج إيطالي و", tt=10.2),
    KW(12.26, 16.62, "شاورما", 13.3, top="لعشاق الشاورما", tt=12.4, tag="شاورما مع بطاطس 460 سعرة", ta=14.4),
    KW(16.64, 18.36, "فيليه سمك مشوي", 17.0),
    KW(18.38, 21.58, "ساندويتشات", 19.0, tag="تونة ودجاج وديك رومي", ta=20.0),
    KW(21.60, 23.72, "حلا صحي", 22.6, top="ولعشاق الحلا", tt=21.7, col=L_),
    KW(23.74, 26.98, "المعصوب الصحي", 25.6),
    KW(27.00, 29.44, "تيراميسو", 28.4),
    KW(29.46, 31.64, "قرانولا", 30.6),
    KW(31.66, 33.42, "مانجو بارفيه", 32.4),
    KW(33.44, 35.56, "بالكومنت", 34.8, top="اللي جرب يعطيني رأيه", tt=33.6, col=L_),
    KW(35.58, 37.78, "كل أسبوع", 36.8, top="منتجات متجددة", tt=35.7, col=L_),
    KW(37.80, 39.82, "منيو فطور كامل", 38.6),
    KW(39.84, 42.82, "شارع الوالدين", 40.6, top="موقعهم", tt=40.0, tag="مقابل سفن", ta=41.8),
    card(42.84, 45.72, LG, 42.84, cx=540, cy=400, w=340, r=28),
    KW(42.84, 45.72, "جرين كال", 44.0, top="اكتب في قوقل ماب", tt=43.0, y=1150),
]
