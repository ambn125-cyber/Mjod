# تترا بيتزا — «باستا تريو» creative cut (user: «ليش أبو زيد… ارسلت لك أفكار كثيرة») on work_raw/rough.mp4 (30.7 s)
# hero number + mad title + dish stickers (cut from his shots, kit/brands/tetra/dishes) + emo 🌶 + shatter price + WHIP/ZOOM
R_ = ((215, 30, 40), (255, 255, 255)); Y_ = ((255, 205, 40), (120, 20, 20)); W_ = (255, 255, 255)
Y_POP = 545; POP2 = True; COUNT = False; AUTO_FACE = False
HERO_COL = (225, 30, 40); HERO_Y = 600; HERO_SIZE = 300
EMO_COL = (255, 205, 40); EMO_OL = (140, 20, 20)
GOLD_A = (255, 228, 90); GOLD_B = (235, 70, 30); SHATTER_SIZE = 230
LG = "kit/brands/tetra/logo_card.png"; D = "kit/brands/tetra/dishes/d_"
WHIP = [2.80, 5.40, 7.40, 14.40, 21.30, 24.50, 27.90]
ZOOM = [(10.4, 12.9), (17.6, 21.2)]
def wt(t, s, gap=0.3):
    return [t + gap * i for i in range(len(s.split()))]
def P(t0, t1, top, big, tb, col=Y_, y=545):
    return pop(t0, t1, top=(top, t0 + 0.05, W_), big=(big, tb, col, wt(tb, big)), y=y)
EV = [
    hl(0.10, 2.76, [("3", 0.15), ("أطباق", 0.35), ("باستا", 0.55), ("بـ", 0.70, (255, 205, 40))], y=410, size=110),
    hero(0.10, 2.76, "9.99", 0.80, y=590),
    card(2.82, 5.38, LG, 2.90, cx=540, cy=430, w=380, r=24),
    mad(3.30, 5.38, [("باستا", 3.35, (215, 30, 40)), ("تريو", 3.75)], y=1420, font="lalezar", n=2, size=190, stagger=40, gap=0.95),
    pop(5.42, 7.38, big=("3 نكهات", 5.60, Y_, wt(5.60, "3 نكهات")), y=1520),
    P(7.42, 12.98, "النكهة الأولى", "مكسيكان بيني", 7.80, col=R_, y=540),
    emo(13.00, 14.38, "حرارة خفيفة", 13.05, icon="🌶", y=540, size=165),
    P(16.82, 21.28, "النكهة الثانية", "سباغيتي بولونيز", 17.10, col=R_, y=1430),
    P(21.32, 24.48, "النكهة الثالثة", "فتوتشيني كريمي", 21.60, col=R_, y=540),
    burst(24.52, 26.10, [(D + "penne.png", 24.60), (D + "spag.png", 24.85), (D + "fett.png", 25.10)], cx=540, cy=480, w=250),
    shatter(26.12, 27.88, "9.99 ريال", 26.30, y=480),
    card(27.92, 30.70, LG, 27.95, cx=540, cy=360, w=300, r=24),
    pop(27.92, 30.70, top=("اكتب في قوقل ماب", 28.00, W_), big=("تترا بيتزا", 28.40, R_, wt(28.40, "تترا بيتزا")), y=1450),
]
