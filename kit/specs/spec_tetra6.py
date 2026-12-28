# تترا بيتزا v5 — choreograph pass (Emil Kowalski skill): one lead per shot, logo card cut where «تترا» is behind him,
# big word lands WITH its top line (80 ms overlap, shrinking word gaps, no uniform stagger), fewer whips (only on scene changes)
# was v4 — his own voice kept (1447 «خذلك باستا بتسعة ريال وتسعة وتسعين يالله», 1444 «اليوم جاي أجرب عرض تترا بيتزا، باستا تريو تترا»),
# no music, no end card (user), SFX + transitions after; source work_raw/rough3g.mp4 (food grade, 31.67 s)
R_ = ((215, 30, 40), (255, 255, 255)); Y_ = ((255, 205, 40), (120, 20, 20)); W_ = (255, 255, 255)
Y_POP = 545; POP2 = True; COUNT = False; AUTO_FACE = False
HERO_COL = (225, 30, 40); HERO_SIZE = 300
EMO_COL = (255, 205, 40); EMO_OL = (140, 20, 20)
GOLD_A = (255, 228, 90); GOLD_B = (235, 70, 30); SHATTER_SIZE = 230
LG = "kit/brands/tetra/logo_card.png"
WHIP = [2.80, 6.80, 16.00, 22.80, 26.00]
FLASH = [6.80]
ZOOM = [(11.76, 14.36), (18.96, 22.76)]
def wt(t, s, gap=0.16):
    # non-uniform stagger: gaps shrink word by word (0.16, 0.11, 0.08 …) so the line lands as one wave, not a metronome
    out, x, g_ = [], t, gap
    for _ in s.split():
        out.append(round(x, 3)); x += g_; g_ *= 0.7
    return out
def P(t0, t1, top, big, tb=None, col=Y_, y=545):
    # lead = big word, support = top line: they land together (top 80 ms after the big word starts)
    tb = t0 + 0.04 if tb is None else tb
    return pop(t0, t1, top=(top, tb + 0.08, W_), big=(big, tb, col, wt(tb, big)), y=y)
EV = [
    hl(0.00, 2.76, [("خذلك", 0.02), ("باستا", 0.28), ("بـ", 0.62, (255, 205, 40))], y=410, size=115),
    hero(0.00, 2.76, "9.99", 0.80, y=590),
    hl(2.85, 4.30, [("اليوم", 2.85), ("جاي", 3.62), ("أجرب", 3.82), ("عرض", 4.12, (255, 205, 40))], y=1420, size=110),
    mad(5.12, 6.76, [("باستا", 5.12, (215, 30, 40)), ("تريو", 5.40)], y=1420, font="lalezar", n=2, size=190, stagger=40, gap=0.95),
    pop(6.84, 8.76, big=("3 نكهات", 6.92, Y_, wt(6.92, "3 نكهات")), y=1520),
    P(8.83, 14.36, "النكهة الأولى", "مكسيكان بيني", col=R_, y=540),
    emo(14.41, 15.96, "حرارة خفيفة", 14.46, icon="🌶", y=540, size=165),
    P(18.44, 22.76, "النكهة الثانية", "سباغيتي بولونيز", col=R_, y=1430),
    P(22.84, 25.96, "النكهة الثالثة", "فتوتشيني كريمي", col=R_, y=540),
    shatter(27.86, 29.18, "9.99 ريال", 27.96, y=480),
    card(29.25, 31.66, LG, 29.28, cx=540, cy=360, w=300, r=24),
    P(29.25, 31.66, "اكتب في قوقل ماب", "تترا بيتزا", col=R_, y=1450),
]
