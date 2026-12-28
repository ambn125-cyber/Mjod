# Iaz Sayyar-Thermal moves (Dec 2026): frost frame, ice word, thermometer, level label, shirt swatches
EV = [
    frost(0.0, 3.0),
    ice(0.2, 3.0, "هالبرد", 0.4, y=700, top="وش"),
    thermo(0.6, 3.0, 0.7, frm=15, to=-10, cx=800, cy=470),
    level(3.2, 6.0, "THERMAL\nULTRA BOLD", 3.3, n=4, of=4, num="04", y=470),
    thermo(3.6, 6.0, 3.8, frm=-10, to=25, cx=840, cy=900, h=240, warm=True, snow=False),
    swatch(6.2, 9.5, [((25, 25, 28), 6.3), ((245, 245, 245), 6.6), ((150, 152, 158), 6.9), ((30, 45, 95), 7.2), ((110, 70, 40), 7.5)], cy=470),
    swatch(8.0, 9.5, [((30, 45, 95), 8.1), ((25, 25, 28), 8.25), ((150, 152, 158), 8.4)], cy=700, w=150, shape="polo", hi=(1, 8.8)),
]
