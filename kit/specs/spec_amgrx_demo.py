# style 29 demo (am_grx Impeccable reel, Dec 2026): warm beige editorial + tiles / card wall / comment CTA / search bar
BEIGE = (226, 214, 196); INK = (30, 26, 22); OR = (225, 110, 40)
WALL = ["kit/brands/tetra/dishes/d_penne.png", "kit/brands/tetra/poster_card.png", "kit/brands/tetra/dishes/d_spag.png", "kit/brands/tetra/logo_card.png", "kit/brands/tetra/dishes/d_fett.png"]
EV = [
    paper(0.0, 3.2, bg=BEIGE, line=(212, 199, 180)),
    typer(0.1, 3.2, "وش نقدّم لك؟", 0.15, y=560, size=110, plus=OR),
    tiles(0.1, 3.2, [("🍕", "بيتزا"), ("🍝", "باستا"), ("🥗", "سلطات"), ("🍟", "مقبلات"), ("🥤", "مشروبات"), ("🚗", "توصيل"), ("📱", "تطبيق"), ("⭐", "عروض")], 0.6, y=1080, num=(5, 9), accent=INK, size=210),
    cardwall(3.2, 5.4, WALL, speed=120),
    paper(5.4, 8.6, bg=BEIGE, line=(212, 199, 180)),
    comment(5.4, 8.6, "تترا", 5.5, top="علّق بكلمة", sub="ويوصلك كود الخصم بالخاص", y=1000, logo="kit/brands/tetra/logo_card.png", accent=OR),
    search(8.6, 11.0, "تترا بيتزا", 8.65, y=980, label=("اكتب في قوقل ماب", 8.65)),
]
