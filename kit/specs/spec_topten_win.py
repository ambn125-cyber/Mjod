# توب تن Top Ten — gold-set draw winner video (51 s, Dec 2026): style 13 POP2 in the logo colours, gold big words for the set
# head sits at y≈270–850 → pops low (Y_POP 1300); box close-ups 31–35 / 44–46 s → pops high (y 380)
B_ = ((40, 85, 205), (255, 255, 255)); Y_ = ((255, 210, 40), (40, 20, 10)); W_ = (255, 255, 255)
G_ = ((255, 200, 50), (90, 50, 0))
Y_POP = 1300; POP2 = True; COUNT = False; TAG = (255, 215, 90)
def B(text, t, col, st=0.2): return (text, t, col, [round(t + i * st, 2) for i in range(len(text.split()))])
def OB(t0, t1, word, tw, top=None, tt=None, tag=None, ta=None, y=None, col=B_):
    kw = {}
    if top: kw["top"] = (top, tt, W_)
    if tag: kw["tag"] = (tag, ta)
    if y: kw["y"] = y
    return pop(t0, t1, big=B(word, tw, col), **kw)
EV = [
    OB(0.05, 1.56, "طقم ذهب", 0.6, top="هذا", tt=0.1, col=G_),
    OB(1.56, 4.36, "الفائز", 1.7, top="مبروك", tt=1.6, tag="مسابقة توب تن", ta=2.6),
    OB(4.36, 10.48, "كلها لك؟", 5.0, top="هالسلة", tt=4.4),
    OB(10.48, 13.76, "حلوة", 12.4, top="حاجاتك كلها", tt=11.6),
    OB(13.76, 16.04, "مبسوطة", 14.6, top="أهم شي الحجّة", tt=13.9),
    OB(16.04, 19.44, "الهدية؟", 18.0, top="وش تتوقع", tt=16.6),
    OB(19.44, 22.76, "آيفون 18", 20.6, top="لو حطيت", tt=19.6, tag="برو ماكس", ta=21.6),
    OB(22.76, 26.20, "هدية بسيطة", 23.0, tag="لأنك عميل جديد", ta=24.4),
    OB(26.20, 30.80, "طقم ذهب", 26.9, top="للحجّة", tt=27.4, col=G_),
    OB(30.80, 32.50, "ذهب", 30.9, col=G_, y=380),
    OB(32.50, 35.70, "تستاهل", 33.4, top="الحجّة", tt=32.6, col=G_, y=380),
    OB(35.70, 39.42, "الله يبارك لكم", 35.9),
    OB(44.92, 48.20, "الله يبارك للحجّة", 45.0, y=380),
    card(48.20, 51.37, "kit/brands/topten/logo_card.png", 48.2, cx=770, cy=400, w=240, r=36),
    OB(48.30, 51.37, "مبروك", 48.5, tag="توب تن  شارع المطار القديم", ta=49.3, y=1530),
]
