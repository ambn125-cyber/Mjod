# مطعم ضيافة الفرسان Diyafat Al-Fursan restaurant (Tabuk; 0546116100 from the poster at the door) — new «مكتوم حاشي», style 13 POP2, key points only
# poster maroon red + gold; red keywords with white outline, gold for prices/offers, white top lines, gold tag
RD = ((185, 30, 40), (255, 255, 255)); GD = ((240, 190, 80), (70, 25, 10)); W_ = (255, 255, 255)
POP2 = True; COUNT = False; TAG = (245, 205, 120); Y_POP = 380
def B(text, t, col, st=0.2): return (text, t, col, [round(t + i * st, 2) for i in range(len(text.split()))])
def KW(t0, t1, word, tw, top=None, tt=None, tag=None, ta=None, y=None, col=RD):
    kw = dict(big=B(word, tw, col))
    if top: kw["top"] = (top, tt, W_)
    if tag: kw["tag"] = (tag, ta)
    kw["y"] = y or (545 if top else Y_POP)
    return pop(t0, t1, **kw)
EV = [
    KW(0.05, 2.52, "ضيافة الفرسان", 1.82, top="مو أي ضيافة", tt=0.96, y=1250),
    KW(2.54, 4.46, "مكتوم حاشي", 3.70, top="الجديد", tt=3.18, col=GD, y=1250),
    KW(4.48, 6.78, "اسم على مسمى", 5.94, top="وصدق", tt=5.62, y=1250),
    KW(6.80, 8.72, "مرقة ضيافة", 8.02),
    KW(10.60, 12.20, "يتفكك من نفسه", 11.32),
    KW(12.22, 15.46, "رز شعبي مفلفل", 13.16),
    KW(15.48, 18.86, "السليق الطائفي", 16.12, tag="كريمي وثقيل ورهيب", ta=16.84),
    KW(18.88, 21.92, "الكبسة القصيمية والنجدية", 19.54),
    KW(23.78, 26.98, "يدفي قلبك", 25.92, top="طعم", tt=25.24, tag="قبل بطنك", ta=26.54, col=GD),
    KW(27.00, 29.48, "براد شاهي", 28.08, top="ولما تخلص", tt=27.0),
    KW(29.50, 33.32, "جلسات خاصة", 30.14, tag="للشباب وللعوائل بخصوصية عالية", ta=31.28),
    KW(33.34, 34.90, "يتحضر قدامك", 34.12, top="كل شي", tt=33.80),
    KW(34.92, 37.84, "كل خميس وجمعة", 35.78, tag="عروض على جميع أنواع الدجاج", ta=36.60, y=380),
    KW(37.86, 39.92, "35.50 ريال", 38.22, top="الحبة", tt=37.86, col=GD),
    KW(39.94, 44.56, "ولائم المناسبات", 41.92),
    KW(44.58, 49.34, "ضيافة الفرسان", 47.60, top="اكتب في قوقل ماب", tt=46.42, y=1250),
    KW(49.36, 53.30, "0546116100", 51.48, top="للطلب والاستفسار", tt=51.0, tag="متوفرين في تطبيقات التوصيل", ta=49.84, col=GD, y=1250),
]
