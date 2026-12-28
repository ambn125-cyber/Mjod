# تترا بيتزا — «باستا تريو» from 16 silent raw clips the user sent (rough cut work_raw/rough.mp4, 30.7 s)
# style 13 POP2, Tetra red + yellow; no voice yet (music only) — VO script given to the user
R_ = ((215, 30, 40), (255, 255, 255)); Y_ = ((255, 205, 40), (120, 20, 20)); W_ = (255, 255, 255)
Y_POP = 545; POP2 = True; COUNT = False; AUTO_FACE = False
TAG = (255, 210, 60)
LG = "kit/brands/tetra/logo_card.png"
def wt(t, s, gap=0.3):
    return [t + gap * i for i in range(len(s.split()))]
def P(t0, t1, top, big, tb, col=Y_, y=545):
    return pop(t0, t1, top=(top, t0 + 0.05, W_), big=(big, tb, col, wt(tb, big)), y=y)
EV = [
    P(0.10, 2.78, "3 أطباق باستا", "بـ 9.99 ريال", 0.90, y=560),
    card(2.82, 5.38, LG, 2.90, cx=540, cy=430, w=380, r=24),
    pop(3.40, 5.38, big=("باستا تريو", 3.50, R_, wt(3.50, "باستا تريو")), y=1450),
    pop(5.42, 7.38, big=("3 نكهات", 5.60, Y_, wt(5.60, "3 نكهات")), y=1520),
    P(7.42, 12.98, "النكهة الأولى", "مكسيكان بيني", 7.80, col=R_, y=420),
    pop(13.00, 14.38, top=("دجاج وفلفل", 13.02, W_), big=("حرارة خفيفة", 13.20, Y_, wt(13.20, "حرارة خفيفة")), y=420),
    P(16.82, 21.28, "النكهة الثانية", "سباغيتي بولونيز", 17.10, col=R_, y=1430),
    P(21.32, 24.48, "النكهة الثالثة", "فتوتشيني كريمي", 21.60, col=R_, y=420),
    P(24.52, 27.88, "والثلاث كلها", "بـ 9.99 ريال", 25.00, y=450),
    card(27.92, 30.70, LG, 27.95, cx=540, cy=360, w=300, r=24),
    pop(27.92, 30.70, top=("اكتب في قوقل ماب", 28.00, W_), big=("تترا بيتزا", 28.40, R_, wt(28.40, "تترا بيتزا")), y=1450),
]
