# المشعل لغسيل السيارات Al-Meshal car wash (الفيصلية) — style 13 POP2
# sign purple + royal blue, white outlines; yellow prices; white tag; source times
P_ = ((125, 50, 165), (255, 255, 255)); BL = ((35, 75, 200), (255, 255, 255)); Y_ = ((255, 210, 40), (60, 25, 90)); W_ = (255, 255, 255)
Y_POP = 400; POP2 = True; COUNT = False; TAG = (255, 255, 255)
def B(text, t, col, st=0.2): return (text, t, col, [round(t + i * st, 2) for i in range(len(text.split()))])
def KW(t0, t1, word, tw, top=None, tt=None, tag=None, ta=None, y=None, col=P_):
    kw = dict(big=B(word, tw, col))
    if top: kw["top"] = (top, tt, W_)
    if tag: kw["tag"] = (tag, ta)
    if y: kw["y"] = y
    return pop(t0, t1, **kw)
EV = [
    KW(0.05, 2.88, "المشعل", 0.5, top="عروض", tt=0.1, tag="لغسيل السيارات مستمرة 10 أيام", ta=1.3),
    KW(2.90, 6.08, "14 ريال", 5.2, top="السيارة الصغيرة", tt=4.2, col=Y_),
    KW(6.10, 8.30, "19 ريال", 7.3, top="السيارة الكبيرة", tt=6.3, col=Y_),
    KW(8.32, 11.94, "أجود الشامبوهات", 9.0, tag="مثل شامبو لايف لاينز", ta=10.6, col=BL),
    KW(11.96, 16.04, "مناشف مايكروفايبر", 13.5, top="مناشف خاصة", tt=12.4, tag="للبودي وللقزاز", ta=15.0),
    KW(16.06, 20.28, "دقة التفاصيل", 16.5, tag="وأدوات من أجود الأنواع", ta=18.2, col=BL),
    KW(20.30, 24.22, "10 أيام", 22.0, top="العرض مستمر", tt=20.8, tag="مروهم واستفيدوا", ta=22.6, col=Y_),
    KW(24.24, 30.20, "الفيصلية", 25.0, top="موقعهم ما يضيع", tt=24.3, tag="في المحطة عند عالم التوفير", ta=27.0),
    KW(30.24, 33.39, "9 الصبح لين 12 الليل", 31.2, top="شغالين من", tt=30.4, col=Y_),
]
