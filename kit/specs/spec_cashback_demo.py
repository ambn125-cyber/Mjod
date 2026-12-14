# style 19 «حسن عواد» demo (learned from the Farabi Dental TikTok the user sent, Dec 2026): pills + purple price cards + big white word + soft neon price with riyal sign
NEON = (90, 190, 255); NEON_SOFT = True; NEON_SIZE = 230
EV = [
    pill(0.0, 3.0, ("الفارابي لطب الأسنان", 0.1), ("CASHBACK", 0.35), y=1180),
    pc(0.0, 3.0, ("727", 0.2), ("3,000", 0.4, 0.8), y=1520),
    bw(0.0, 3.0, "بخصم", 0.3, y=880),
    neon(0.0, 3.0, "899", 0.2, y=480, rs=True),
]
