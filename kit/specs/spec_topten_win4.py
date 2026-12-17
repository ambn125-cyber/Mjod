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
# v4 (toptenwin4): user «شيل الموقع والوقو» → end logo card + «توب تن شارع المطار القديم» tag removed; segment re-render 44.08–47.25 spliced into toptenwin3
EV = [
    OB(44.18, 47.25, "مبروك", 44.38, y=1530),
]
