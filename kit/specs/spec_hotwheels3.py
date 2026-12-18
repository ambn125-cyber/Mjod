# v3 (hotwheels3): + speed lines behind karts (speedlines.py, work_nx/sl.json) + speed-whip blur at 5 location changes (5.33 15.17 21.57 32.83 57.03); logo replaces the written «هوت ويلز» at the start (low, cy 1330) + end high (kit/brands/hotwheels/logo_clear.png); tags = red race bar, black checker-flag bar on the finish-line moments (user picked 1 + 2, my mix)
# v2 (hotwheels2): user «بدل المربع الأصفر خلي الكلام يدخل بشكل احترافي» → TAG_STYLE "swipe" with orange underline
# هوت ويلز إي كارتنج Hot Wheels eKarting — سفن تبوك (SEVEN Tabuk), league video (61.5 s, Dec 2026)
# style 13 POP2 in Hot Wheels colours: orange words white outline, blue keywords, yellow numbers; key points only; pops low (Y_POP 1350) under the walking presenter
O_ = ((255, 110, 20), (255, 255, 255)); BL = ((25, 90, 215), (255, 255, 255)); Y_ = ((255, 205, 30), (60, 25, 0)); W_ = (255, 255, 255)
Y_POP = 1350; POP2 = True; COUNT = False; TAG = (225, 35, 30); TAG_STYLE = "race"; TAG_FLAG_EDGE = (255, 110, 20)
TAG_STYLE_FOR = {"النهائي الثلاثاء 26 يناير": "flag", "الأولوية لمن يحجز أول": "flag", "وخلّنا نشوف مين الأسرع": "flag"}
ZOOM = [(11.4, 12.8), (16.4, 17.8), (27.1, 28.6), (35.64, 37.56), (40.12, 42.4), (54.4, 55.9)]   # punch-ins on the key numbers
def B(text, t, col, st=0.2): return (text, t, col, [round(t + i * st, 2) for i in range(len(text.split()))])
def OB(t0, t1, word, tw, top=None, tt=None, tag=None, ta=None, y=None, col=O_):
    kw = {}
    if top: kw["top"] = (top, tt, W_)
    if tag: kw["tag"] = (tag, ta)
    if y: kw["y"] = y
    return pop(t0, t1, big=B(word, tw, col), **kw)
EV = [
    card(3.3, 5.14, "kit/brands/hotwheels/logo_clear.png", 3.3, cx=540, cy=1420, w=600, r=0),
    card(58.2, 61.53, "kit/brands/hotwheels/logo_clear.png", 58.2, cx=540, cy=400, w=560, r=0),
    OB(0.05, 2.14, "أسرع مني؟", 0.7, top="تحسب نفسك", tt=0.05),
    OB(2.14, 5.14, "انطلق دوري", 2.9, y=1110),   # user: logo instead of the written «هوت ويلز»
    OB(5.14, 10.04, "كل ثلاثاء", 6.9, top="دوري 6 أسابيع", tt=5.9, tag="والنقاط تتجمع أسبوع ورا أسبوع", ta=8.2),
    OB(10.04, 13.28, "12 دقيقة", 11.6, top="كل ليلة سباقين", tt=10.6, col=Y_),
    OB(13.28, 17.90, "نقطة إضافية", 16.6, top="كسرت زمنك؟", tt=16.0, tag="تحدّى زمنك في السباق الثاني", ta=13.4),
    OB(21.46, 24.84, "جوائز", 23.8, top="أول 3 كل أسبوع", tt=22.6, col=Y_),
    OB(24.84, 28.96, "كأس البطولة", 27.3, top="أول 12", tt=26.6, col=BL),
    OB(28.96, 33.00, "الدرع", 30.6, top="من 13 إلى 24", tt=29.2, tag="النهائي الثلاثاء 26 يناير", ta=31.2, col=BL),
    OB(35.64, 37.56, "149 ريال", 36.6, top="التذكرة", tt=35.7, col=Y_),
    OB(40.12, 44.88, "3 أضعاف", 42.4, top="24 دقيقة على الحلبة", tt=40.6, tag="وبزيادة 49 ريال بس", ta=43.4),
    OB(44.88, 49.00, "6 إلى 8 مساءً", 46.0, top="كل ثلاثاء", tt=45.3, col=Y_),
    OB(51.46, 53.74, "ابدأ بدري", 51.6, tag="تجمع نقاط أكثر", ta=52.6),
    OB(53.74, 57.12, "36 سائق بس", 54.6, top="كل ليلة", tt=53.8, tag="الأولوية لمن يحجز أول", ta=55.5, col=Y_, y=600),
    OB(57.12, 61.53, "سفن تبوك", 59.3, top="احجز مكانك", tt=57.4, tag="وخلّنا نشوف مين الأسرع", ta=60.0, col=BL),
]
