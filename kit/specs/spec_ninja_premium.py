# نينجا بريميوم Ninja Premium — style 17 «ريفايب» recoloured to Ninja cyan (user: «نفس سلوب ريفايب لكن بألوان الإعلان وبدع»)
# work_s/src.mp4 (23.8 s; the clip already ends with Ninja's own logo 22.62–end → kept clean)
I = "kit/brands/ninja/premium/"; R = I + "rec/"; C = (40, 210, 230)
GW_A = (150, 250, 255); GW_B = (0, 150, 200); GW_GLOW = (40, 210, 230); GW_SH = (0, 35, 50); GW_RIM = (230, 255, 255)
SC_GLOW = C; EDGE_COL = C
GW_Y = 1480; GW_SIZE = 200
EDGE = [(0.0, 2.8), (20.5, 22.6)]
ZOOM = [(2.30, 2.78), (5.80, 6.76), (12.54, 13.40), (21.14, 21.80)]
FLASH = [2.78, 6.76, 9.10, 12.12, 17.26, 20.50]
EV = [
    # hook
    gw(0.00, 1.40, "رسوم توصيل؟", 0.55, top="كم تدفع", tt=0.0, size=170),
    ico(0.40, 1.40, I + "e_money.png", cx=860, cy=1120, w=170, glow=C, rot=-8),
    ico(0.40, 1.40, I + "e_truck.png", cx=220, cy=1120, w=180, glow=C, rot=6),
    gw(1.40, 2.78, "ولا ريال", 2.36, top="أنا صرت ما أدفع", tt=1.40, size=230),
    ico(2.36, 2.78, I + "k_zero.png", cx=540, cy=1180, w=600, rot=-3),
    # premium + categories
    gw(2.78, 3.76, "بريميوم", 3.0, top="مع نينجا", tt=2.78, size=220),
    ico(2.90, 3.76, "kit/brands/ninja/logo_clear.png", cx=540, cy=1180, w=440),
    sc(2.78, 6.76, R + "fr2", start=0.0, cx=540, cy=380, w=620, tilt=1),
    ico(3.76, 5.80, I + "k_grocery.png", t=3.76, cx=290, cy=1100, w=420, rot=-4),
    ico(3.76, 5.80, I + "k_pharm.png", t=4.32, cx=800, cy=1100, w=430, rot=4),
    ico(3.76, 5.80, I + "k_beauty.png", t=4.96, cx=540, cy=1240, w=560, rot=-2),
    gw(5.80, 6.76, "غير محدود", 6.10, top="توصيلها", tt=5.80, size=210),
    # no delivery worries
    gw(6.76, 9.10, "بدون رسوم", 8.20, top="اطلب كل اللي تحتاجه", tt=6.76, size=210),
    ico(7.00, 9.10, I + "e_cart.png", cx=200, cy=1130, w=170, glow=C, rot=8),
    ico(7.40, 9.10, I + "e_check.png", cx=880, cy=1130, w=150, glow=C, rot=-6),
    sc(6.76, 9.10, R + "fr5", start=0.0, cx=540, cy=380, w=620, tilt=-1),
    # hungry / restaurants
    gw(9.10, 10.66, "مجاني", 9.90, top="جوعان؟ التوصيل", tt=9.10, size=240),
    ico(9.10, 12.12, I + "e_burger.png", cx=880, cy=1150, w=180, glow=C, rot=-8),
    ico(9.30, 12.12, I + "e_hungry.png", cx=200, cy=1150, w=160, glow=C, rot=6),
    ico(10.66, 12.12, I + "k_rest.png", cx=540, cy=470, w=600, rot=-3),
    gw(10.66, 12.12, "التطبيق", 11.40, top="الموجودة في", tt=11.34, size=200),
    # exclusive offers
    gw(12.12, 14.02, "عروض حصرية", 12.70, top="وفوق هذا", tt=12.12, size=200),
    sc(12.12, 14.02, R + "fr1", start=0.0, cx=540, cy=380, w=620, tilt=1),
    ico(13.28, 14.02, I + "k_prem.png", cx=540, cy=1240, w=600, rot=-3),
    ico(12.54, 14.02, I + "e_crown.png", cx=880, cy=1130, w=160, glow=C, rot=-8),
    # even non-subscribers
    gw(14.02, 15.12, "مو مشترك؟", 14.30, top="حتى لو", tt=14.02, size=210),
    gw(15.12, 17.26, "خصومات قوية", 15.30, top="عروض و", tt=15.12, size=190),
    sc(14.02, 17.26, R + "fr4", start=0.0, cx=540, cy=380, w=620, tilt=-1),
    ico(15.12, 17.26, I + "e_fire.png", cx=200, cy=1130, w=150, glow=C, rot=6),
    ico(16.32, 17.26, I + "k_all.png", cx=540, cy=1250, w=640, rot=3),
    # one subscription checklist
    gw(17.26, 20.50, "اشتراك واحد", 17.52, size=200),
    ico(17.26, 20.50, I + "k_more.png", t=18.14, cx=290, cy=880, w=420, rot=-3),
    ico(17.26, 20.50, I + "k_one.png", t=18.86, cx=780, cy=1010, w=500, rot=3),
    ico(17.26, 20.50, I + "k_less.png", t=19.90, cx=300, cy=1140, w=460, rot=-3),
    sc(17.26, 20.50, R + "fr3", start=0.0, cx=540, cy=380, w=620, tilt=1),
    # CTA
    gw(20.50, 21.14, "وش تنتظر؟", 20.50, size=220),
    ico(20.50, 22.60, I + "r_bag.png", cx=540, cy=440, w=430, glow=C),
    gw(21.14, 22.60, "واشترك بريميوم", 21.80, top="حمّل نينجا", tt=21.14, size=190),
    ico(21.14, 22.60, I + "e_phone.png", cx=880, cy=1130, w=160, glow=C, rot=-8),
]
