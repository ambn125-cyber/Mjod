# فنتورا FUNTURA kids play centre (بارك مول) — mix أبو زيد words + حسن عواد number cards (latest mix the user picked)
# v2: snacks part 24.66–27.88 cut out after render (user «شيل مقطع السناكات»), price cards stay till the end
# logo purple (120,40,110) + blue (60,110,170); white words with purple outline, orange tag, purple cards with orange labels
WH = ((255, 255, 255), (120, 35, 120)); W_ = (255, 255, 255)
POP2 = True; COUNT = False; TAG = (255, 150, 40); Y_POP = 400
PC_BG = (95, 35, 130); PC_LABEL = (255, 170, 60); PC_RTL = True; PC_SIZE = 120; CY = 1470
LOGO = "../kit/brands/funtura/logo_card.png"
def B(text, t, st=0.2): return (text, t, WH, [round(t + i * st, 2) for i in range(len(text.split()))])
def K(t0, t1, word, tw, tag=None, ta=None, y=None):
    kw = dict(big=B(word, tw), y=y)
    if tag: kw["tag"] = (tag, ta)
    return pop(t0, t1, **kw)
LOW = 1300
EV = [
    K(0.00, 2.70, "برد الجو", 0.00, "ونص الشهر والراتب ما يتحمّل", 0.90, y=LOW),
    card(3.10, 4.74, LOGO, 3.26, cx=540, cy=420, w=560, r=30),
    K(2.72, 4.74, "ضبط لكم الوضع", 3.80, y=LOW),
    K(4.74, 6.52, "لعب مفتوح", 4.74, "على جميع الألعاب", 5.74, y=LOW),
    K(6.54, 8.44, "على كيفهم", 7.94, "عيالكم يلعبون", 6.92, y=LOW),
    K(8.46, 12.18, "لعب مفتوح", 8.46, y=1180),
    pc(8.46, 40.05, ("59", 9.58, None, "للطفل"), ("99", 11.18, None, "للطفلين"), y=CY),   # user: price stays on screen till the end
    K(12.20, 14.20, "تفاصيل رهيبة", 13.40, "والمكان مليان", 12.20),
    K(14.22, 15.88, "منطقة السوفت بلاي", 14.88),
    K(15.90, 17.48, "منطقة النينجا", 16.58),
    K(17.50, 19.16, "زحليقة الدونات", 18.18),
    K(19.18, 20.46, "الترامبولين", 19.88),
    K(23.04, 24.64, "كريزي كار", 24.12),
    K(27.88, 30.56, "منطقة الصغار", 28.12, "لأقل من 5 سنوات", 29.60),
    K(30.58, 32.18, "عرض ما يتفوّت", 31.40),
    pop(32.20, 36.14, top=("العرض من الخميس", 32.82, W_), big=B("من 17 إلى 19 ديسمبر", 33.74), y=545),
    K(36.16, 40.05, "بارك مول", 37.30, "خلوا عيالكم ينبسطون", 37.76, y=1120),
]
