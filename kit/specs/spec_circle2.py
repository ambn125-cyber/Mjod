# سيركل ساندوتش Circle Sandwich — new branch حي المروج (Dec 2026): 25% off all products «من الجار للجار», students offer 12 SAR
# MIX أبو زيد words (white with sign-navy outline + light-blue keywords) + حسن عواد navy cards
N_ = ((255, 255, 255), (20, 40, 120)); L_ = ((60, 185, 235), (255, 255, 255)); W_ = (255, 255, 255)
POP2 = True; COUNT = False; TAG = (60, 185, 235); Y_POP = 380
PC_BG = (20, 40, 120); PC_RS = (60, 185, 235); PC_LABEL = (60, 185, 235); PC_RTL = True; PC_SIZE = 120
LOGO = "../kit/brands/circle/logo_card.png"
def B(text, t, col, st=0.2): return (text, t, col, [round(t + i * st, 2) for i in range(len(text.split()))])
def K(t0, t1, word, tw, top=None, tt=None, tag=None, ta=None, y=None, col=N_):
    kw = dict(big=B(word, tw, col), y=y or (545 if top else Y_POP))
    if top: kw["top"] = (top, tt, W_)
    if tag: kw["tag"] = (tag, ta)
    return pop(t0, t1, **kw)
EV = [
    # walking toward camera (head mid-frame) → low
    K(0.00, 2.28, "سيركل ساندوتش", 0.66, tag="فرعهم الجديد في المروج", ta=1.26, y=1300),
    K(2.30, 5.78, "من الجار للجار", 3.30, y=1180, col=L_), pc(2.30, 5.78, ("25%", 4.00, None, "خصم"), y=1460),
    K(5.80, 7.38, "عرض خاص", 6.26, tag="للطلاب", ta=6.90),
    K(7.40, 10.94, "كبدة أو فلافل بالبيض", 7.88, tag="مع عصير ربيع", ta=9.52, col=L_), pc(7.40, 10.94, ("12", 10.26), y=760),
    K(10.96, 14.18, "الفلافل الرهيبة", 13.06, tag="طعمها يا جماعة", ta=10.96),
    K(14.20, 16.88, "على جميع المنتجات", 15.44, col=L_), pc(14.20, 16.88, ("25%", 14.80, None, "خصم"), y=640),
    K(16.90, 18.48, "المنيو مليان", 17.30, tag="منتجات", ta=17.94),
    K(18.50, 20.42, "فرع المروج فقط", 19.78, tag="العرض موجود", ta=18.50, col=L_),
    K(20.44, 22.48, "تطبيقات التوصيل", 21.50, tag="متوفرين في", ta=20.86),
    K(22.50, 25.64, "حي المروج", 23.88, tag="بجانب النادي الرياضي", ta=24.22, col=L_),
    card(25.66, 28.33, LOGO, 25.66, cx=540, cy=420, w=520, r=30),
    K(25.66, 28.33, "سيركل المروج", 26.48, tag="اكتبوا في قوقل ماب", ta=25.66, y=1300),
]
