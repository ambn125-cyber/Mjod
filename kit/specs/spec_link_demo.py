# style 34 demo (prompts.chat reel, Dec 2026): site() pushes in on the price of the poster, link() draws logo -> names
Y_ = (255, 205, 40)
EV = [
    bokeh(0.0, 7.0, bg=(110, 14, 24), col=(255, 190, 90)),
    site(0.1, 3.4, "kit/brands/tetra/poster_crop.jpg", box=(0.565, 0.68, 0.965, 0.985), tz=1.1, t=0.1, y=860, w=800, h=1036, accent=Y_),
    link(3.5, 7.0, "kit/brands/tetra/logo_poster.png", [("مكسيكان", 4.1), ("بولونيز", 4.7), ("فتوتشيني", 5.3)], 3.6, y=760, w=360, drop=520, accent=Y_, ink=(110, 14, 24), done=5.9),
]
