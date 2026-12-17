# توب تن Top Ten — gold-set draw winner video (51 s, Dec 2026): style 13 POP2 in the logo colours, gold big words for the set
# v3 (toptenwin3): hook = box reveal src 31–33 s first, then intro (src 0–4.36), src 4.36–10.48 cut, voice cleaned, key captions only (user: «الكلام اللي ماله داعي لا تكتبه»)
# v2 (toptenwin2): «ذهب ذهب» gold intro 0–4.4 s (work_tt3/intro.json), ZOOM on the box reveals, end card = winner photo the user sent (+4 s, work_tt3/endcard.png)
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
ZOOM = [(0.0, 2.0), (26.68, 31.48), (40.28, 43.08)]
EV = [
    OB(0.05, 1.98, "الفائز؟", 0.25, top="مين", tt=0.05, col=G_, y=470),
    OB(4.30, 6.36, "الفائز", 4.5, top="وهذا هو", tt=4.3, tag="مسابقة توب تن", ta=5.2, col=G_),
    OB(18.64, 22.08, "هدية بسيطة", 18.88, tag="لأنك عميل جديد", ta=20.28),
    OB(22.08, 26.68, "طقم ذهب", 22.78, top="للحجّة", tt=23.28, col=G_),
    OB(28.38, 31.58, "تستاهل", 29.28, top="الحجّة", tt=28.48, col=G_, y=380),
    card(44.08, 47.25, "kit/brands/topten/logo_card.png", 44.08, cx=770, cy=400, w=240, r=36),
    OB(44.18, 47.25, "مبروك", 44.38, tag="توب تن  شارع المطار القديم", ta=45.18, y=1530),
    OB(47.28, 51.25, "الفائز الجاي؟", 47.78, top="تبي تكون", tt=47.33, tag="امسح الكود وسجّل في مسابقة توب تن", ta=48.78, col=G_, y=440),
]
