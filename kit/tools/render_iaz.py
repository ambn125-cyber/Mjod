"""Styles 9/10/11 (inspired by @iaz.199): duo titles, neon numbers, minimal white captions.

usage: python3 -I render_iaz.py SRC OUT FONTS SPEC [t1,t2,...]   (times → preview PNGs OUT_<t>.png)
SPEC defines EV (list of events built with the helpers below) and optional COLOR / NEON / Y_PLAIN.
  duo(t0, t1, ("عربي", t), ("English", t))   9  white Arabic line + huge coloured serif word under it
  neon(t0, t1, "15", t, label=("ريال", t))   10 huge glowing number (+ small glowing label above it)
  plain(t0, t1, "كلمة أو ثلاث", type=True)   11 small white caption with soft shadow; type=True → typed in
  serif(t0, t1, "Meshraq · Tabuk")            elegant serif sign-off line (date, place, website)
"""
import math, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, OUT, FONTS, SPEC = sys.argv[1:5]
PREVIEW = [float(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
W, H, FPS = 1080, 1920, 30
import os
T0 = float(os.environ.get("T0", "0"))   # time offset when rendering a cut-out segment


def duo(t0, t1, ar, en, y=None): return dict(k="duo", t0=t0, t1=t1, ar=ar, en=en, y=y)
def neon(t0, t1, num, t, label=None, y=None, color=None, rs=False): return dict(k="neon", t0=t0, t1=t1, num=num, t=t, label=label, y=y, color=color, rs=rs)
def plain(t0, t1, text, type=False, y=None): return dict(k="plain", t0=t0, t1=t1, text=text, type=type, y=y)
def serif(t0, t1, text, y=None): return dict(k="serif", t0=t0, t1=t1, text=text, y=y)
def word(t0, t1, text, col=None, size=None, x=540, y=None):
    """15 (كلمة كلمة): one spoken word at a time. col=None → small plain white Naskh word with a soft shadow;
    col=(r,g,b) → big glowing neon keyword (Amiri Bold). Place keywords in empty space with x/y."""
    return dict(k="word", t0=t0, t1=t1, text=text, col=col, size=size, x=x, y=y)
def iz(t0, t1, *rows, y=None, glass=False, line=False):
    """16 (iaz.199 reel): 1–2 centred rows, each word slides/blur-fades in on its time. rows = [("كلمة", t, "g"|"w"), ...];
    "g" = mustard gold (IZ_GOLD), "w" = white; soft shadow, Tajawal Black. glass=True puts the whole block on a frosted pill."""
    #   colour "p" = price: bigger white, rises from behind a hidden baseline, then a light glint sweeps across it once.
    #   line=True draws a thin IZ_GOLD rule under row 1 (right → left) once its words are in. Spec ZOOM=[(t0,t1),..] = gentle punch-in.
    return dict(k="iz", t0=t0, t1=t1, rows=rows, y=y, glass=glass, line=line)


def kin(t0, t1, *rows, y=1200, gap=26, nudge=0):
    """12: kinetic brand words. rows = [("word", t, size), ...] per row; each row is laid out right-to-left and
    re-centred on the words already shown, so a half-spoken row stays balanced. nudge=40 staggers rows sideways."""
    out, cy = [], y
    for ri, row in enumerate(rows):
        ws = [(txt, tt, sz, mask(txt, F_AR(sz)).width - 80) for txt, tt, sz in row]
        total = sum(w for *_, w in ws) + gap * (len(ws) - 1)
        if total > 900:   # keep the row inside the frame
            k = 900 / total
            ws = [(txt, tt, int(sz * k), mask(txt, F_AR(int(sz * k))).width - 80) for txt, tt, sz, _ in ws]
        out.append(dict(ws=ws, cy=cy, dx=(nudge if ri % 2 else -nudge) * (len(rows) > 1), gap=gap))
        cy += max(sz for _, _, sz, _ in ws) * 1.15
    return dict(k="kin", t0=t0, t1=t1, rows=out)
def q(t0, t1, *rows, y=None, gap=0):
    """18 (كيو — copied from the Mohamed Omar Q supermarket TikTok): words build a top line one by one as spoken.
    rows = [("كلمة", t, style, size), ...]; style "w" = white Tajawal Black + soft shadow, (r,g,b) = Lalezar coloured
    keyword with a white outline, "x" = old price (red, struck), "p" = huge yellow price (Arabic-Indic digits, small decimals), "r" = small red line.
    size None → Q_SIZE (w / colour), Q_PRICE (p), Q_SMALL (r). Row re-centres on the words already shown."""
    return dict(k="q", t0=t0, t1=t1, rows=rows, y=y, gap=gap)
def card(t0, t1, path, t, cx=540, cy=560, w=760, r=36): return dict(k="card", t0=t0, t1=t1, path=path, t=t, cx=cx, cy=cy, w=w, r=r)


def pill(t0, t1, *rows, y=None, x=540):
    """19 (كاش باك / Farabi TikTok): small stacked white rounded pills with brand-purple text, each pops in on its time.
    rows = ("نص", t) ... (Latin words like "CASHBACK" render in the serif font)."""
    return dict(k="pill", t0=t0, t1=t1, rows=rows, y=y, x=x)
def pc(t0, t1, *cards, y=None, x=540, merge=None):
    """19: purple rounded price cards side by side, white number + green riyal sign under it.
    cards = ("3,000", t) or ("3,000", t, strike_t) — strike_t draws a red line across it."""
    return dict(k="pc", t0=t0, t1=t1, cards=cards, y=y, x=x)
def bw(t0, t1, text, t=None, y=None, size=None, x=540):
    """19: one big bold white word with a soft shadow, punches in on the beat (one keyword at a time, NOT small subtitles)."""
    return dict(k="bw", t0=t0, t1=t1, text=text, t=t0 if t is None else t, y=y, size=size, x=x)
def pop(t0, t1, big=None, tag=None, y=None, top=None):
    """13 (Abu Zaid style): one huge outlined word (big=("كلمة", t, colour)) + a small black-on-yellow marker tag
    under it (tag=("نص", t)); optional top=("خصم", t, colour) stacked above the big word. Sits above the head."""
    return dict(k="pop", t0=t0, t1=t1, big=big, tag=tag, top=top, y=y)


def gw(t0, t1, big, tb, top=None, tt=None, y=None, x=540, size=None):
    """17 (Revibe ref): small white word on top + huge pink→purple gradient glowing word, bouncy pop. Straight."""
    return dict(k="gw", t0=t0, t1=t1, big=big, tb=tb, top=top, tt=tt if tt is not None else t0, y=y, x=x, size=size)


def ico(t0, t1, path, t=None, cx=540, cy=900, w=300, glow=None, rot=0):
    """17: cut-out product / logo / emoji with a soft colour glow, bounces in and floats gently."""
    return dict(k="ico", t0=t0, t1=t1, path=path, t=t0 if t is None else t, cx=cx, cy=cy, w=w, glow=glow, rot=rot)


def sc(t0, t1, frames, fps=10, start=0.0, cx=540, cy=470, w=620, tilt=1):
    """17: phone screen recording shown as a tilted 3D card (frames = folder of numbered PNGs at fps), slides down in."""
    return dict(k="sc", t0=t0, t1=t1, frames=frames, fps=fps, start=start, cx=cx, cy=cy, w=w, tilt=tilt)


def stack(t0, t1, *words, x=930, y=None, size=None, gap=0.92, col=(255, 255, 255), pill=None):
    """20 (تاج الرشاقة reel): words stacked one per line, right-aligned at x, each blur-slides in from the right on its
    time; the whole stack whips out (zoom + blur) at t1. words = ("كلمة", t) or ("كلمة", t, (r,g,b)) or (.., size)."""
    return dict(k="stack", t0=t0, t1=t1, words=words, x=x, y=y, size=size, gap=gap, col=col, pill=pill)
def tile(t0, t1, path, t=None, cx=540, cy=700, w=230, bg=(255, 255, 255)):
    """20: app-icon tile — rounded square (bg) with the image inside, springs in, then a soft blink/bounce every 1.4 s."""
    return dict(k="tile", t0=t0, t1=t1, path=path, t=t0 if t is None else t, cx=cx, cy=cy, w=w, bg=bg)
def shatter(t0, t1, text, t=None, y=None, size=None, glass=True):
    """20: frosted glass panel cracks and its shards fly out at t, revealing a big gold Lalezar word with a light sweep."""
    return dict(k="shatter", t0=t0, t1=t1, text=text, t=t0 if t is None else t, y=y, size=size, glass=glass)


def ex(t0, t1, img, t=None, cx=540, cy=1150, w=330, label=None, border=True):
    """24 «صور شرح» (@iaz.199 Smasha reel): a picture that explains the word he is saying — product cut-out, flag emoji,
    logo — pops in as a white-bordered sticker with overshoot + wobble; label=("Black Angus", t, (r,g,b)) slams in under it.
    img = PNG path (transparent cut-out best) or an emoji like "🇦🇺" """
    return dict(k="ex", t0=t0, t1=t1, img=img, t=t0 if t is None else t, cx=cx, cy=cy, w=w, label=label, border=border)
def burst(t0, t1, items, cx=540, cy=1150, w=220, gap=None):
    """24: several icons (delivery apps, payment logos) pop in one after another in a tight cluster: items=[(png, t), ..]"""
    return dict(k="burst", t0=t0, t1=t1, items=items, cx=cx, cy=cy, w=w, gap=gap)
def menu(t0, t1, img, t=None, words=(), cx=540, cy=1250, w=620, wy=None, wcol=(255, 255, 255)):
    """24: menu / poster card springs up from below the frame and sits in front of him; words=[("سنقل", t), ("دبل", t), ..]
    stack on the card's top one by one as he counts them (white heavy words, dark shadow)"""
    return dict(k="menu", t0=t0, t1=t1, img=img, t=t0 if t is None else t, words=list(words), cx=cx, cy=cy, w=w, wy=wy, wcol=wcol)
def glitch(t0, t1, text, t=None, y=480, size=170, col=(40, 150, 200), font=None, sub=None, bar=None, slices=False, type=True):
    """24: brand name types in with an RGB-split glitch that settles (the «SMASHA» title).
    «5 أساليب موشن» upgrade (Dec 2026): works for Arabic + numbers («79%»): font="lalezar"|"tajawal"|.., slices=True cuts the
    word into horizontal bands that jump sideways + scanlines while it settles (and a short re-glitch every ~1.3 s),
    type=False shows the whole word at once, sub=("طلعوا قبل الثانية 6", t) small white line under it,
    bar=0.12 a thin «طول المقطع» timeline with a red marker at that fraction (shows WHEN the hook lands)"""
    return dict(k="glitch", t0=t0, t1=t1, text=text, t=t0 if t is None else t, y=y, size=size, col=col, font=font, sub=sub, bar=bar, slices=slices, type=type)
def frost(t0, t1, top=True, sides=True):   # frozen screen: icicles hang from the top edge + frosty side vignette (list it first)
    return dict(k="frost", t0=t0, t1=t1, top=top, sides=sides)
def ice(t0, t1, text, t=None, y=None, size=150, top=None):   # word sitting on a frosted ice block (icy blue glass + highlight)
    return dict(k="ice", t0=t0, t1=t1, text=text, t=t if t is not None else t0, y=y or 640, size=size, top=top)
def thermo(t0, t1, t=None, frm=20, to=-10, cx=760, cy=520, h=300, dur=1.2, warm=False, snow=True):   # animated thermometer: mercury slides frm→to, «-10°» reads beside it, snowflakes / a warm drop
    return dict(k="thermo", t0=t0, t1=t1, t=t if t is not None else t0, frm=frm, to=to, cx=cx, cy=cy, h=h, dur=dur, warm=warm, snow=snow)
def swatch(t0, t1, items, cy=480, w=120, gap=24, shape="tee", hi=None):   # row of shirt icons pop in as each colour is said: items=[((r,g,b),t),..]; hi=(index,t) orange ring on one
    return dict(k="swatch", t0=t0, t1=t1, items=items, cy=cy, w=w, gap=gap, shape=shape, hi=hi)
def level(t0, t1, text, t=None, n=1, of=4, num=None, y=420, col=(255, 190, 40), edge=(240, 110, 30), font=None):   # product-type label: number above, dark glass pill with gold text, level dots filling n of «of»
    return dict(k="level", t0=t0, t1=t1, text=text, t=t if t is not None else t0, n=n, of=of, num=num, y=y, col=col, edge=edge, font=font)
def snow(t0, t1, n=140, col=(255, 255, 255), size=1.0, wind=40):
    """25 (@iaz.199 winter mall reel): soft snow falling over the whole shot (near flakes big + blurred, far ones small)"""
    return dict(k="snow", t0=t0, t1=t1, n=n, col=col, size=size, wind=wind)
def mark(t0, t1, cx, cy, rx=110, ry=60, t=None, col=(230, 35, 40), width=9):
    """25 (@iaz.199 Taamini reel): hand-drawn ellipse that draws itself around a detail (a dent, a price, a button)"""
    return dict(k="mark", t0=t0, t1=t1, cx=cx, cy=cy, rx=rx, ry=ry, t=t0 if t is None else t, col=col, width=width)
def ring(t0, t1, frm, to, t=None, cx=540, cy=900, r=170, col=(255, 255, 255), suffix="%", dur=1.0, confetti=True, conf_col=(255, 200, 40)):
    """25: number counting frm -> to inside a ring that fills (72% -> 100%), confetti coins burst when it lands"""
    return dict(k="ring", t0=t0, t1=t1, frm=frm, to=to, t=t0 if t is None else t, cx=cx, cy=cy, r=r, col=col, suffix=suffix, dur=dur, confetti=confetti, conf_col=conf_col)
def bokeh(t0, t1, col=(215, 170, 80), bg=(22, 18, 14)):
    """24 (@iaz.199 Abu Sultan insurance reel): explainer cut-away — the shot dissolves into a dark warm background with slow
    drifting gold bokeh circles; list it FIRST in EV, then put cnt()/ex()/burst()/card()/plain() on top for the explanation"""
    return dict(k="bokeh", t0=t0, t1=t1, col=col, bg=bg)
def title(t0, t1, text, t=None, top=None, y=1500, size=230, col=(255, 255, 255), font="bebas", gap=0.11):
    """24 (@iaz.199 Chino reel): brand name in a tall condensed font (bebas|anton|oswald), letters fade + unblur in one by one;
    top=("تشينو", t, (r,g,b)) small handwritten Ruqaa word sits over its top-right corner"""
    return dict(k="title", t0=t0, t1=t1, text=text, t=t0 if t is None else t, top=top, y=y, size=size, col=col, font=font, gap=gap)
def mad(t0, t1, lines, y=None, size=None, font="badeen", col=None, ol=None, n=None, stagger=70, big=None, gap=0.82):
    """23 «مدّ» (@iaz.199 Othaim reel «كـــاش بـــاك»): heavy display Arabic words whose kashida stretches out as they land
    (letters pull apart then settle), lines stacked + staggered left/right; big=("20%",t,(r,g,b)) slams over the middle.
    lines = [("كاش",t), ("باك",t,(r,g,b))]; font = badeen|kufam|alexandria|lemonada|rubik|mada|reem|marhey|changa|lalezar|zain|ruqaa"""
    return dict(k="mad", t0=t0, t1=t1, lines=lines, y=y, size=size, font=font, col=col, ol=ol, n=n, stagger=stagger, big=big, gap=gap)
def emo(t0, t1, text, t=None, icon=None, y=None, size=None, col=None, stretch=True):
    """21 (@iaz.199 «شريت بيت 🏠»): bold yellow Lalezar word with a dark-amber outline, pops in with a kashida stretch that
    pulls tight; an emoji / PNG icon bounces in above it and floats. icon = "🏠" (Noto emoji) or a PNG path."""
    return dict(k="emo", t0=t0, t1=t1, text=text, t=t0 if t is None else t, icon=icon, y=y, size=size, col=col, stretch=stretch)
def echo(t0, t1, text, t=None, y=None, size=None, col=None):
    """22 («STEP 1»): big white word, two hollow outline copies slide out above + below it like an echo"""
    return dict(k="echo", t0=t0, t1=t1, text=text, t=t0 if t is None else t, y=y, size=size, col=col)
def hero(t0, t1, num, t=None, top=None, bot=None, y=None, size=None, col=None):
    """23 («قطعة 24 بروستد»): huge red number lands first, then the words assemble around it — top=(text, t) slides in
    from the right over its upper half, bot=(text, t) from the left under its lower half"""
    return dict(k="hero", t0=t0, t1=t1, num=num, t=t0 if t is None else t, top=top, bot=bot, y=y, size=size, col=col)
def hl(t0, t1, *rows, y=None, size=None):
    """24 («وصل لكم / يا أهل الشمال»): small white lines, words fade-rise in as spoken; a word given a colour
    ("الشمال", t, (r,g,b)) glows in it. rows = [("كلمة", t), ("كلمة", t, col)], ..."""
    return dict(k="hl", t0=t0, t1=t1, rows=rows, y=y, size=size)
def cnt(t0, t1, num, t=None, dur=0.9, y=None, size=None, label=None):
    """25 (1178 / 744): big white serif number counting up from 0 in dur seconds; label=(text, t) small line under it"""
    return dict(k="cnt", t0=t0, t1=t1, num=num, t=t0 if t is None else t, dur=dur, y=y, size=size, label=label)


def tiles(t0, t1, items, t=None, y=1000, num=None, cols=3, size=170, bg=(255, 252, 246), ink=(30, 26, 22), accent=(30, 26, 22)):
    """29 (am_grx reel, Dec 2026): grid of rounded icon tiles that pop in one after another (shrinking gaps);
    items = [("🍕","بيتزا"), ...] (emoji / PNG path / short text + small label); num=(5, 8) puts a dark centre tile whose number counts"""
    return dict(k="tiles", t0=t0, t1=t1, items=items, t=t0 if t is None else t, y=y, num=num, cols=cols, size=size, bg=bg, ink=ink, accent=accent)
def comment(t0, t1, word, t=None, top="علّق بكلمة", sub="ويوصلك الرابط بالخاص", y=1000, logo=None, accent=(225, 110, 40), ink=(30, 26, 22)):
    """29: «علّق بكلمة «سكيل» ويوصلك الرابط بالخاص» — optional logo tile drops in, dark pill with the word,
    then share / follow / save buttons pop under it one by one"""
    return dict(k="comment", t0=t0, t1=t1, word=word, t=t0 if t is None else t, top=top, sub=sub, y=y, logo=logo, accent=accent, ink=ink)
def search(t0, t1, text, t=None, y=1000, label=None, dark=True):
    """29: search-bar end card — bar draws, «text» types in (cps 14), cursor blinks; label=("ابحث في تيك توك", t) above it.
    Works for TikTok handles, Google Maps names («اكتب في قوقل ماب ...»), websites"""
    return dict(k="search", t0=t0, t1=t1, text=text, t=t0 if t is None else t, y=y, label=label, dark=dark)
def cardwall(t0, t1, imgs, speed=60, tilt=-18, w=300, bg=(214, 200, 180)):
    """29: full-screen wall of tilted cards (client photos / menu items / previous work) drifting diagonally — a busy
    «look how much» cut-away; list it before captions"""
    return dict(k="cardwall", t0=t0, t1=t1, imgs=imgs, speed=speed, tilt=tilt, w=w, bg=bg)


def link(t0, t1, hub, items, t=None, cx=540, y=760, w=300, drop=430, accent=(60, 190, 175), card=(255, 255, 255), ink=(255, 255, 255), done=None):
    """34 (prompts.chat reel, Dec 2026): hub card (logo PNG or a word) lands, a curved line draws from it to each name as he says it,
    the name pill lights up in the accent colour when the line arrives; items = [("كيتا", t), (png, t), ..] right to left (max 4);
    done = time of the green check on the hub corner. Delivery apps, branches, payment methods, services"""
    return dict(k="link", t0=t0, t1=t1, hub=hub, items=items, t=t0 if t is None else t, cx=cx, y=y, w=w, drop=drop, accent=accent, card=card, ink=ink, done=done)
def site(t0, t1, img, box=None, tz=None, tout=None, t=None, cx=540, y=800, w=860, h=640, url=None, zoom=None, accent=(60, 190, 175)):
    """34: screenshot / poster in a window that rises in, then pushes in on box=(x0,y0,x1,y1) (0-1 of the image) at tz with a glowing
    ring around it, back out at tout; url = text of a browser bar on top (None = no bar). Websites, app pages, posters, price lists"""
    return dict(k="site", t0=t0, t1=t1, img=img, box=box, tz=tz, tout=tout, t=t0 if t is None else t, cx=cx, y=y, w=w, h=h, url=url, zoom=zoom, accent=accent)


def paper(t0, t1, bg=(246, 247, 255), line=(205, 210, 245)):
    """27 «تحريري» (Athar Farid Impeccable reel, Dec 2026): clean light editorial background with faint concentric arcs in the
    bottom-left + a dotted grid; list it FIRST in EV (like bokeh) and put typer/step/stat/cta on it"""
    return dict(k="paper", t0=t0, t1=t1, bg=bg, line=line)
def typer(t0, t1, text, t=None, y=900, size=120, col=(15, 15, 20), font="naskh", plus=(35, 70, 245), label=None, cps=16, x=None):
    """27: a heavy editorial Arabic line typed in letter by letter (cps letters/s), a blue «+» lands after the last letter;
    label=("يضبط لك", t) small grey kicker above it; x=None centred, x=980 right-aligned at that x (RTL like the reel)"""
    return dict(k="typer", t0=t0, t1=t1, text=text, t=t0 if t is None else t, y=y, size=size, col=col, font=font, plus=plus, label=label, cps=cps, x=x)
def step(t0, t1, i, n, t=None, y=1060, x=None, col=(150, 155, 175)):
    """27: small «01 / 04» step counter with a hairline that draws out beside it"""
    return dict(k="step", t0=t0, t1=t1, i=i, n=n, t=t0 if t is None else t, y=y, x=x, col=col)
def stat(t0, t1, frm, to, t=None, suffix="K+", label="GitHub · stars", y=1000, dur=1.0, accent=(35, 70, 245)):
    """27: neo-brutal stat card (white, black 4 px border, offset accent block shadow) with a ★ and a number counting frm → to"""
    return dict(k="stat", t0=t0, t1=t1, frm=frm, to=to, t=t0 if t is None else t, suffix=suffix, label=label, y=y, dur=dur, accent=accent)
def cta(t0, t1, line, box, t=None, y=1250, accent=(35, 70, 245), arrow=True):
    """27: «الرابط حطيته لك» typed black + box=("في الوصف", t) white text on an accent marker that wipes in right→left,
    then a small arrow drops under it"""
    return dict(k="cta", t0=t0, t1=t1, line=line, box=box, t=t0 if t is None else t, y=y, accent=accent, arrow=arrow)


spec = dict(link=link, site=site, frost=frost, ice=ice, thermo=thermo, swatch=swatch, level=level, tiles=tiles, comment=comment, search=search, cardwall=cardwall, paper=paper, typer=typer, step=step, stat=stat, cta=cta, snow=snow, mark=mark, ring=ring, bokeh=bokeh, title=title, ex=ex, burst=burst, menu=menu, glitch=glitch, mad=mad, emo=emo, echo=echo, hero=hero, hl=hl, cnt=cnt, stack=stack, tile=tile, shatter=shatter, gw=gw, ico=ico, sc=sc, iz=iz, duo=duo, neon=neon, plain=plain, serif=serif, kin=kin, card=card, pop=pop, word=word, q=q, pill=pill, pc=pc, bw=bw)
_src = open(SPEC, encoding="utf-8").read()
exec("\n".join(l for l in _src.splitlines() if re.match(r"^[A-Z_0-9]+ *=", l) and not l.startswith("EV")), spec)
COLOR = tuple(spec.get("COLOR", (245, 170, 20)))      # duo English word
NEON = tuple(spec.get("NEON", (90, 255, 60)))         # neon numbers
Y_PLAIN = spec.get("Y_PLAIN", 1150)
Y_DUO = spec.get("Y_DUO", 470)
Y_NEON = spec.get("Y_NEON", 1220)
NEON_SIZE = spec.get("NEON_SIZE", 380)   # neon number font size
Y_POP = spec.get("Y_POP", 520)
TAG = tuple(spec.get("TAG", (255, 222, 40)))           # marker-tag background (style 13)
TAG_STYLE_FOR = spec.get("TAG_STYLE_FOR", {})   # {tag text: style} overrides TAG_STYLE for single lines
TAG_STYLE = spec.get("TAG_STYLE", "box")                # tag look: box (default) | pill | ribbon | outline | race / flag / speed (racing looks) | swipe (no box: white line wiped in right→left with a glowing TAG-colour underline)
TAG_FG = tuple(spec.get("TAG_FG", (15, 15, 15)))         # tag text colour for pill/ribbon/outline
IZ_GOLD = tuple(spec.get("IZ_GOLD", (245, 175, 45))); IZ_SIZE = spec.get("IZ_SIZE", 100); IZ_Y = spec.get("IZ_Y", 1000); IZ_SH = spec.get("IZ_SH", 200); IZ_GLINT = spec.get("IZ_GLINT", False); IZ_TINT = tuple(spec.get("IZ_TINT", (255, 255, 255, 60))); IZ_BLUR = spec.get("IZ_BLUR", 12); IZ_WHITE = tuple(spec.get("IZ_WHITE", (255, 255, 255)))   # IZ_TINT = glass wash; dark e.g. (20,12,0,150) for busy light walls
POP2 = spec.get("POP2", False)        # style-13 upgrades: dark rim under light outlines, count-up prices, exit anim, tag auto-fit
AUTO_FACE = spec.get("AUTO_FACE", False)
COUNT = spec.get("COUNT", True)   # POP2 count-up prices (False = numbers appear fixed)  # move pops off detected faces
STRIKE = tuple(spec.get("STRIKE", (235, 30, 40)))     # strike-through colour for an old price in pop(top=(..., strike_t))
Q_SIZE = spec.get("Q_SIZE", 104); Q_PRICE = spec.get("Q_PRICE", 230); Q_SMALL = spec.get("Q_SMALL", 66); Q_Y = spec.get("Q_Y", 400)
Q_YEL = tuple(spec.get("Q_YEL", (255, 228, 0))); Q_RED = tuple(spec.get("Q_RED", (230, 20, 30)))
KIN = tuple(spec.get("KIN", (64, 225, 235)))           # kinetic word colour (brand)
KIN2 = tuple(spec.get("KIN2", (140, 70, 255)))         # its offset shadow colour
LRM = "‎"
NONJOIN = set("اأإآدذرزوؤةىء ")


def font(name, size, axes=None):
    f = ImageFont.truetype(f"{FONTS}/{name}", size)
    if axes:
        f.set_variation_by_axes(axes)
    return f


F_AR = lambda s: font("Tajawal-Black.ttf", s)
_pf = {}


PLAIN_SIZE = spec.get("PLAIN_SIZE", 66)
NEON_SHADOW = spec.get("NEON_SHADOW", False)   # dark shadow behind coloured word() neon too (bright stores)
WORD_SIZE = spec.get("WORD_SIZE", 74); WORD_Y = spec.get("WORD_Y", 380)          # style 15 plain word
WORD_BIG = spec.get("WORD_BIG", 170); WORD_BIG_Y = spec.get("WORD_BIG_Y", 600)   # style 15 neon keyword
GRADE = spec.get("GRADE", "")                         # optional ffmpeg colour filter on the footage, e.g. "eq=saturation=1.3"
DUO_BIG = spec.get("DUO_BIG", 210)                     # size of an Arabic big word in duo()
DUO_POP = spec.get("DUO_POP", False)
DUO_SCRIM = spec.get("DUO_SCRIM")   # e.g. (40,20,8,170): soft horizontal band behind duo() text
DUO_FONT = spec.get("DUO_FONT", "lalezar")
DUO_SMALL_COLOR = tuple(spec.get("DUO_SMALL_COLOR", (255, 255, 255)))   # colour of the small duo line
DUO_SMALL_BIG = spec.get("DUO_SMALL_BIG", False)   # True = small line in the bold big-word font (Lalezar) instead of Naskh
DUO_SMALL_SIZE = spec.get("DUO_SMALL_SIZE", 104)               # "amiri" = calligraphic Naskh big word (luxury / weddings)                   # bouncy pop-in for the duo big word


def F_PLAIN_FOR(text, size=None, maxw=940):
    """one font size per caption so typed-in text keeps its size; shrinks long lines to stay inside the frame"""
    size = size or PLAIN_SIZE
    if text not in _pf:
        while size > 34 and mask(text, font("Tajawal-ExtraBold.ttf", size)).width - 80 > maxw:
            size -= 4
        _pf[text] = font("Tajawal-ExtraBold.ttf", size)
    return _pf[text]
F_SERIF = lambda s: font("Fraunces.ttf", s, [144, 900, 60, 1])
F_BIG_AR = lambda s: font("Lalezar-Regular.ttf", s)
F_NASKH = lambda s: font("NotoNaskh.ttf", s, [650])   # style 15 plain word
F_AMIRI = lambda s: font("Amiri-Bold.ttf", s)          # style 15 neon keyword   # duo big word when it is Arabic (user wants Arabic-only)
F_NUM = lambda s: font("LilitaOne.ttf", s)


EV = None  # filled after the drawing helpers exist (see bottom of setup)


def fix(t):
    return re.sub(r"(\d[\d.,%:/\-–]*)", LRM + r"\1" + LRM, t)


def mask(text, f, pad=40):
    s = fix(text)
    d = "rtl" if re.search(r"[؀-ۿ]", s) else "ltr"
    bb = f.getbbox(s, direction=d)
    m = Image.new("L", (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), 0)
    ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), s, font=f, fill=255, direction=d)
    return m


def fitted(text, ff, size, maxw=980):
    m = mask(text, ff(size))
    while m.width - 80 > maxw and size > 30:
        size = int(size * 0.92); m = mask(text, ff(size))
    return m


def neon_soft(m, color):
    """style 15: soft neon — wide colour bloom + light core, no dark outline"""
    pad = 70
    big = Image.new("L", (m.width + 2 * pad, m.height + 2 * pad), 0); big.paste(m, (pad, pad))
    out = Image.new("RGBA", big.size, (0, 0, 0, 0))
    if min(color) > 220 or NEON_SHADOW:   # dark soft shadow first so it reads on bright ceilings/walls
        sh = Image.new("RGBA", big.size, (0, 0, 0, 255)); sh.putalpha(big.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(16)).point(lambda v: min(255, int(v * 1.5))))
        out.alpha_composite(sh)
    for r, a in (((40, 0.7), (16, 0.9), (5, 1.0)) if min(color) <= 220 else ((22, 0.45), (6, 0.8))):
        g = Image.new("RGBA", big.size, color + (255,)); g.putalpha(big.filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * a * 1.8))))
        out.alpha_composite(g)
    core = tuple(int(c + (255 - c) * 0.45) for c in color)
    c = Image.new("RGBA", big.size, core + (255,)); c.putalpha(big); out.alpha_composite(c)
    return out


def shadowed(m, color, sh=150, blur=10, dy=6):
    out = Image.new("RGBA", (m.width, m.height + dy), (0, 0, 0, 0))
    s = Image.new("RGBA", m.size, (0, 0, 0, 255)); s.putalpha(m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * sh // 255))
    out.alpha_composite(s, (0, dy))
    c = Image.new("RGBA", m.size, color + (255,)); c.putalpha(m); out.alpha_composite(c)
    return out


def glow(m, color, core_mix=0.35):
    pad = 60
    big = Image.new("L", (m.width + 2 * pad, m.height + 2 * pad), 0); big.paste(m, (pad, pad))
    out = Image.new("RGBA", big.size, (0, 0, 0, 0))
    if NEON_SHADOW:   # dark backing so gold/yellow neon reads on gold or white shelves
        sh = Image.new("RGBA", big.size, (0, 0, 0, 255)); sh.putalpha(big.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(22)).point(lambda v: min(255, int(v * 1.6))))
        out.alpha_composite(sh)
    edge = big.filter(ImageFilter.MaxFilter(13))
    dark = Image.new("RGBA", big.size, tuple(int(c * 0.18) for c in color) + (255,)); dark.putalpha(edge.filter(ImageFilter.GaussianBlur(2)))
    for r, a in ((34, 0.9), (14, 1.0)):
        g = Image.new("RGBA", big.size, color + (255,)); g.putalpha(big.filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * a * 1.6))))
        out.alpha_composite(g)
    out.alpha_composite(dark)
    core = tuple(int(c + (255 - c) * core_mix) for c in color)
    c = Image.new("RGBA", big.size, core + (255,)); c.putalpha(big); out.alpha_composite(c)
    return out


def duotone(m, a, b, off=9):
    out = Image.new("RGBA", (m.width + off, m.height + off), (0, 0, 0, 0))
    sh = Image.new("RGBA", m.size, (0, 0, 0, 255)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(12)).point(lambda v: v * 120 // 255))
    out.alpha_composite(sh, (off, off + 6))
    s2 = Image.new("RGBA", m.size, b + (255,)); s2.putalpha(m); out.alpha_composite(s2, (off, off))
    s1 = Image.new("RGBA", m.size, a + (255,)); s1.putalpha(m); out.alpha_composite(s1, (0, 0))
    return out


def smear(sp, n):
    if n <= 1:
        return sp
    acc = np.zeros((sp.height, sp.width + n, 4), np.float32); a = np.asarray(sp, np.float32)
    for i in range(0, n, max(1, n // 8)):
        acc[:, i:i + sp.width] += a
    acc /= len(range(0, n, max(1, n // 8)))
    return Image.fromarray(acc.clip(0, 255).astype(np.uint8))


_CARDS = {}
GW_SIZE = spec.get("GW_SIZE", 200); GW_Y = spec.get("GW_Y", 1350)
GW_A = tuple(spec.get("GW_A", (255, 120, 210))); GW_B = tuple(spec.get("GW_B", (170, 60, 240))); GW_GLOW = tuple(spec.get("GW_GLOW", (200, 70, 255)))
GW_SH = tuple(spec.get("GW_SH", (60, 0, 80))); GW_RIM = tuple(spec.get("GW_RIM", (255, 235, 250))); SC_GLOW = tuple(spec.get("SC_GLOW", (190, 90, 255))); EDGE_COL = tuple(spec.get("EDGE_COL", (150, 70, 255)))
PILL_FG = spec.get("PILL_FG", (98, 58, 150)); PILL_BG = spec.get("PILL_BG", (255, 255, 255)); PILL_SIZE = spec.get("PILL_SIZE", 62); PILL_Y = spec.get("PILL_Y", 1250)
PC_BG = spec.get("PC_BG", (112, 78, 168)); PC_RS = spec.get("PC_RS", (110, 215, 90)); PC_SIZE = spec.get("PC_SIZE", 96); PC_LABEL = spec.get("PC_LABEL", (255, 255, 255)); PC_RTL = spec.get("PC_RTL", False); PC_Y = spec.get("PC_Y", 1200)
NEON_SOFT = spec.get("NEON_SOFT", False)   # style 19: soft light-tube neon numbers (no dark edge)
BW_SIZE = spec.get("BW_SIZE", 150); BW_Y = spec.get("BW_Y", 1250)


def riyal_mask(h):
    """the new Saudi riyal sign (U+20C1, missing from our fonts) drawn as a mask, height h"""
    S = 4; W_, H_ = int(h * 0.95) * S, h * S
    m = Image.new("L", (W_, H_), 0); d = ImageDraw.Draw(m); u = H_ / 100
    d.polygon([(30*u, 0), (42*u, 8*u), (42*u, 100*u), (30*u, 92*u)], fill=255)          # left stem
    d.polygon([(55*u, 12*u), (67*u, 20*u), (67*u, 100*u), (55*u, 92*u)], fill=255)      # right stem
    d.polygon([(0, 50*u), (67*u, 36*u), (67*u, 48*u), (0, 62*u)], fill=255)              # upper slanted bar (stops at the right stem)
    d.polygon([(0, 74*u), (67*u, 60*u), (67*u, 72*u), (0, 86*u)], fill=255)              # lower slanted bar
    d.polygon([(70*u, 80*u), (95*u, 74*u), (95*u, 86*u), (70*u, 92*u)], fill=255)        # small bar right of the stems
    return m.resize((W_ // S, H_ // S), Image.LANCZOS)


def pill_img(txt, size):
    lat = not re.search(r"[؀-ۿ]", txt)
    m = mask(txt, F_SERIF(int(size * 1.05)) if lat else F_AR(size), pad=10)
    w, h = m.width + int(size * 0.7), m.height + int(size * 0.35)
    out = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new("L", out.size, 0); ImageDraw.Draw(sh).rounded_rectangle((20, 26, 20 + w, 26 + h), h // 2.6, fill=110)
    out.alpha_composite(Image.merge("RGBA", (*[Image.new("L", out.size, 0)] * 3, sh.filter(ImageFilter.GaussianBlur(8)))))
    ImageDraw.Draw(out).rounded_rectangle((20, 20, 20 + w, 20 + h), h // 2.6, fill=PILL_BG + (255,), outline=PILL_FG + (255,), width=max(3, size // 14))
    col = Image.new("RGBA", m.size, PILL_FG + (255,)); col.putalpha(m)
    out.alpha_composite(col, (20 + (w - m.width) // 2, 20 + (h - m.height) // 2))
    return out


def pc_img(num, size, strike=0.0, label=None):
    nm = mask(num, F_NUM(size), pad=6)
    rs = riyal_mask(int(size * 0.62)) if label is None else mask(label, F_AR(int(size * 0.42)), pad=4)
    w = max(nm.width, rs.width) + int(size * 0.55); h = nm.height + rs.height + int(size * 0.45)
    out = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new("L", out.size, 0); ImageDraw.Draw(sh).rounded_rectangle((20, 28, 20 + w, 28 + h), int(size * 0.28), fill=120)
    out.alpha_composite(Image.merge("RGBA", (*[Image.new("L", out.size, 0)] * 3, sh.filter(ImageFilter.GaussianBlur(10)))))
    ImageDraw.Draw(out).rounded_rectangle((20, 20, 20 + w, 20 + h), int(size * 0.28), fill=PC_BG + (255,))
    wh = Image.new("RGBA", nm.size, (255, 255, 255, 255)); wh.putalpha(nm)
    nx, ny = 20 + (w - nm.width) // 2, 20 + int(size * 0.18)
    out.alpha_composite(wh, (nx, ny))
    gr = Image.new("RGBA", rs.size, (PC_RS if label is None else PC_LABEL) + (255,)); gr.putalpha(rs)
    out.alpha_composite(gr, (20 + (w - rs.width) // 2, ny + nm.height + int(size * 0.06)))
    if strike > 0:
        d = ImageDraw.Draw(out); x0, x1 = nx + 4, nx + 4 + (nm.width - 8) * strike; yc = ny + nm.height * 0.52
        d.line((x0, yc + size * 0.08, x1, yc - size * 0.08 * (2 * strike - 1)), fill=(225, 35, 45, 255), width=max(5, size // 11))
    return out

STACK_SIZE = spec.get("STACK_SIZE", 150); STACK_Y = spec.get("STACK_Y", 520)
EMO_COL = tuple(spec.get("EMO_COL", (255, 214, 0))); EMO_OL = tuple(spec.get("EMO_OL", (125, 55, 0))); EMO_SIZE = spec.get("EMO_SIZE", 130); EMO_Y = spec.get("EMO_Y", 1300)
ECHO_SIZE = spec.get("ECHO_SIZE", 190); ECHO_Y = spec.get("ECHO_Y", 900)
HERO_COL = tuple(spec.get("HERO_COL", (235, 30, 35))); HERO_SIZE = spec.get("HERO_SIZE", 260); HERO_Y = spec.get("HERO_Y", 520); HERO_WORD = spec.get("HERO_WORD", 120)
HL_SIZE = spec.get("HL_SIZE", 64); HL_Y = spec.get("HL_Y", 1180); HL_COL = tuple(spec.get("HL_COL", (240, 30, 40)))
CNT_SIZE = spec.get("CNT_SIZE", 230); CNT_Y = spec.get("CNT_Y", 900)
_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
MAD_SIZE = spec.get("MAD_SIZE", 200); MAD_Y = spec.get("MAD_Y", 1250); MAD_N = spec.get("MAD_N", 4)
MAD_COL = tuple(spec.get("MAD_COL", (255, 255, 255))); MAD_OL = tuple(spec.get("MAD_OL", (20, 20, 20)))
MAD_FONTS = {"badeen": "BadeenDisplay-Regular.ttf", "kufam": "Kufam.ttf", "alexandria": "Alexandria.ttf", "lemonada": "Lemonada.ttf",
             "rubik": "Rubik.ttf", "mada": "Mada.ttf", "reem": "ReemKufiFun.ttf", "marhey": "Marhey.ttf", "changa": "Changa.ttf",
             "lalezar": "Lalezar-Regular.ttf", "zain": "Zain-Black.ttf", "ruqaa": "ArefRuqaa-Bold.ttf", "noto_kufi": "NotoKufiArabic.ttf",
             "playpen": "PlaypenSansArabic.ttf", "bebas": "BebasNeue.ttf", "anton": "Anton.ttf", "oswald": "Oswald.ttf", "baloo": "BalooBhaijaan2.ttf", "handjet": "Handjet.ttf", "tajawal": "Tajawal-Black.ttf", "amiri": "Amiri-Bold.ttf", "messiri": "ElMessiri.ttf", "naskh": "NotoNaskh.ttf", "cairo": "Cairo.ttf",
             "plex": "IBMPlexSansArabic-Bold.ttf", "markazi": "MarkaziText-Bold.ttf", "almarai": "Almarai-ExtraBold.ttf", "droidkufi": "DroidArabicKufi-Bold.ttf",
             # local-only (licence forbids re-hosting; kit/fonts_local is gitignored — re-download from the official site in a new session)
             "thmanyah": "../fonts_local/ThmanyahSans-Black.otf", "thmanyah_serif": "../fonts_local/ThmanyahSerifDisplay-Black.otf", "thmanyah_text": "../fonts_local/ThmanyahSerifText-Bold.otf",
             "cooper": "../fonts_local/CooperArabic.ttf", "momken": "../fonts_local/Momken.ttf", "lama": "../fonts_local/LamaSans-Bold.ttf", "saudi": "../fonts_local/Saudi.otf",
             "camel": "../fonts_local/YearOfTheCamel-Bold.otf", "handicrafts": "../fonts_local/YearOfHandicrafts-Bold.otf", "poetry": "../fonts_local/ArabicPoetry.otf"}


def sticker_img(img, w, border=True):
    """PNG / emoji -> sticker sprite: white die-cut border (dilated alpha) + soft drop shadow"""
    if os.path.exists(str(img)): im = Image.open(img).convert("RGBA")
    else:
        f = ImageFont.truetype(_EMOJI, 109); im = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((100, 100), img, font=f, embedded_color=True, anchor="mm"); im = im.crop(im.getbbox())
    im = im.resize((w, max(1, int(im.height * w / im.width))), Image.LANCZOS)
    b = max(6, w // 30) if border else 0; pad = b + 34
    out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    a = Image.new("L", out.size, 0); a.paste(im.split()[3], (pad, pad))
    if border:
        rim = a.point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(2 * b + 1)).filter(ImageFilter.GaussianBlur(1))
    else: rim = a
    sh = Image.new("RGBA", out.size, (0, 0, 0, 255)); sh.putalpha(rim.filter(ImageFilter.GaussianBlur(12)).point(lambda v: v * 120 // 255))
    out.alpha_composite(sh, (0, 0)); tmp = Image.new("RGBA", out.size, (0, 0, 0, 0)); tmp.alpha_composite(sh, (0, 10)); out = tmp
    if border:
        wl = Image.new("RGBA", out.size, (255, 255, 255, 255)); wl.putalpha(rim); out.alpha_composite(wl)
    out.alpha_composite(im, (pad, pad))
    return out


def heavy(name):
    """font lambda at the heaviest weight of a variable font"""
    fn = MAD_FONTS.get(name, name)
    def ff(sz):
        f = ImageFont.truetype(f"{FONTS}/{fn}", sz)
        try:
            ax = f.get_variation_axes(); f.set_variation_by_axes([a["maximum"] if str(a.get("name", b"")).lower().find("w") >= 0 or i == 0 else a["default"] for i, a in enumerate(ax)])
        except Exception: pass
        return f
    return ff


def emoji_img(icon, w):
    """an emoji character (Noto Color Emoji, drawn at its bitmap size 109 then scaled) or a PNG path, w px wide, soft shadow"""
    if os.path.exists(str(icon)):
        im = Image.open(icon).convert("RGBA")
    else:
        f = ImageFont.truetype(_EMOJI, 109); im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((80, 80), icon, font=f, embedded_color=True, anchor="mm"); im = im.crop(im.getbbox())
    im = im.resize((w, max(1, int(im.height * w / im.width))), Image.LANCZOS)
    pad = 24; out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 255)); sh.putalpha(im.split()[3].point(lambda v: v * 110 // 255))
    tmp = Image.new("RGBA", out.size, (0, 0, 0, 0)); tmp.alpha_composite(sh, (pad, pad + 8))
    out.alpha_composite(tmp.filter(ImageFilter.GaussianBlur(8))); out.alpha_composite(im, (pad, pad))
    return out


def kashida(text, n):
    """insert n tatweels after the first letter of each word that can join forward (Arabic stretch look)"""
    if n <= 0: return text
    out = []
    for wd in text.split(" "):
        for i, ch in enumerate(wd[:-1]):
            if re.match(r"[؀-ۿ]", ch) and ch not in NONJOIN and re.match(r"[؀-ۿ]", wd[i + 1]):
                wd = wd[:i + 1] + "ـ" * n + wd[i + 1:]; break
        out.append(wd)
    return " ".join(out)


def hollow(m, w=4):
    """outline-only version of a text mask"""
    a = np.asarray(m.filter(ImageFilter.MaxFilter(2 * w + 1))).astype(np.int16) - np.asarray(m.filter(ImageFilter.MinFilter(3))).astype(np.int16)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def ar_or(text):
    return F_BIG_AR if re.search(r"[؀-ۿ]", text) else F_NUM
GOLD_A = tuple(spec.get("GOLD_A", (255, 236, 160))); GOLD_B = tuple(spec.get("GOLD_B", (232, 165, 40))); SHATTER_SIZE = spec.get("SHATTER_SIZE", 260); SHATTER_Y = spec.get("SHATTER_Y", 900)
WHIP = spec.get("WHIP", [])   # [t, ...] zoom-blur whip transitions centred on t (put them on shot cuts)


def goldtxt(txt, size):
    m = mask(txt, F_BIG_AR(size), pad=70); h = m.height
    gy = np.linspace(0, 1, h)[:, None, None]; a, b = np.array(GOLD_A), np.array(GOLD_B)
    band = np.clip(1 - np.abs(np.linspace(0, 1, h) - 0.55) / 0.08, 0, 1)[:, None, None] * 0.5
    rgb = (a * (1 - gy) + b * gy); rgb = (rgb * (1 - band) + np.array(GOLD_A) * band).repeat(m.width, 1).astype(np.uint8)
    out = Image.new("RGBA", m.size, (0, 0, 0, 0))
    g = Image.new("RGBA", m.size, (255, 190, 60, 255)); g.putalpha(m.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(28)).point(lambda v: v * 150 // 255)); out.alpha_composite(g)
    sh = Image.new("RGBA", m.size, (40, 22, 0, 255)); sh.putalpha(m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(5)).point(lambda v: v * 210 // 255)); out.alpha_composite(sh, (0, 9))
    rim = Image.new("RGBA", m.size, (90, 55, 5, 255)); rim.putalpha(m.filter(ImageFilter.MaxFilter(5))); out.alpha_composite(rim)
    out.alpha_composite(Image.fromarray(np.dstack([rgb, np.asarray(m)]), "RGBA"))
    return out


def sweep(sp, p):
    """diagonal light sweep across a sprite (p 0→1)"""
    if p <= 0 or p >= 1: return sp
    w_, h_ = sp.size; xs = np.arange(w_)[None, :] + np.arange(h_)[:, None] * 0.35
    cx = -0.2 * w_ + p * 1.6 * w_; k = np.clip(1 - np.abs(xs - cx) / (w_ * 0.07), 0, 1)
    a = np.asarray(sp).astype(np.float32); al = a[..., 3:4] / 255
    a[..., :3] = a[..., :3] + (255 - a[..., :3]) * (k[..., None] * 0.85 * al)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def tile_img(path, w, bg):
    pad = 50; out = Image.new("RGBA", (w + 2 * pad, w + 2 * pad), (0, 0, 0, 0)); r = int(w * 0.24)
    sh = Image.new("L", out.size, 0); ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 14, pad + w, pad + w + 14), r, fill=130)
    out.alpha_composite(Image.merge("RGBA", (*[Image.new("L", out.size, 0)] * 3, sh.filter(ImageFilter.GaussianBlur(16)))))
    ImageDraw.Draw(out).rounded_rectangle((pad, pad, pad + w, pad + w), r, fill=tuple(bg) + (255,))
    im = Image.open(path).convert("RGBA"); s_ = w * 0.68 / max(im.size); im = im.resize((max(1, int(im.width * s_)), max(1, int(im.height * s_))), Image.LANCZOS)
    out.alpha_composite(im, (pad + (w - im.width) // 2, pad + (w - im.height) // 2))
    return out


_SH = {}
def shards(key, w_, h_, n=26):
    if key not in _SH:
        rng = np.random.default_rng(len(key[0]) * 7 + 3); cx, cy = w_ / 2, h_ / 2
        pts = [(cx + rng.normal(0, 12), cy + rng.normal(0, 12))]
        ang = np.sort(rng.uniform(0, 2 * np.pi, n)); ex, ey = w_ / 2, h_ / 2
        ring = [(cx + np.clip(np.cos(a) * ex * 1.5, -ex, ex), cy + np.clip(np.sin(a) * ey * 3, -ey, ey)) for a in ang]
        mid = [(cx + np.cos(a) * ex * rng.uniform(0.25, 0.55), cy + np.sin(a) * ey * rng.uniform(0.25, 0.55)) for a in ang]
        L = []
        for i in range(n):
            j = (i + 1) % n
            for poly in ([pts[0], mid[i], mid[j]], [mid[i], ring[i], ring[j], mid[j]]):
                gx = sum(p[0] for p in poly) / len(poly); gy = sum(p[1] for p in poly) / len(poly)
                dx, dy = gx - cx, gy - cy; d = max(1, np.hypot(dx, dy))
                L.append(dict(poly=poly, c=(gx, gy), v=(dx / d * rng.uniform(250, 600), dy / d * rng.uniform(250, 600) - 150), rot=rng.uniform(-6, 6), sh=rng.uniform(0.5, 1)))
        _SH[key] = L
    return _SH[key]


FLASH = spec.get("FLASH", [])
EDGE = spec.get("EDGE", [])   # [(t0, t1)] purple glowing frame around the screen


def glowtxt(txt, size, col, glow):
    m = mask(txt, F_AR(size), pad=60)
    out = Image.new("RGBA", m.size, (0, 0, 0, 0))
    g = Image.new("RGBA", m.size, glow + (255,)); g.putalpha(m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(18)).point(lambda v: min(255, v * 2)))
    out.alpha_composite(g)
    sh = Image.new("RGBA", m.size, GW_SH + (255,)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(4)).point(lambda v: v * 150 // 255)); out.alpha_composite(sh, (0, 0))
    f = Image.new("RGBA", m.size, col + (255,)); f.putalpha(m); out.alpha_composite(f)
    return out


def gradtxt(txt, size, pal=None):
    """chunky Lalezar word: vertical pink→purple gradient, light inner highlight, thin light rim, wide magenta glow; pal=(A,B,GLOW) overrides"""
    A_, B_, GL_ = pal if pal else (GW_A, GW_B, GW_GLOW)
    m = mask(txt, F_BIG_AR(size), pad=80)
    h = m.height; gy = np.linspace(0, 1, h)[:, None, None]
    a, b = np.array(A_), np.array(B_)
    rgb = (a * (1 - gy) + b * gy).repeat(m.width, 1)
    hi = np.clip(1 - np.abs(np.linspace(0, 1, h) - 0.33) / 0.18, 0, 1)[:, None, None] * 0.35
    rgb = (rgb * (1 - hi) + 255 * hi).astype(np.uint8)
    out = Image.new("RGBA", m.size, (0, 0, 0, 0))
    g = Image.new("RGBA", m.size, tuple(GL_) + (255,)); g.putalpha(m.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(30)).point(lambda v: min(255, int(v * 1.6))))
    out.alpha_composite(g)
    sh = Image.new("RGBA", m.size, GW_SH + (255,)); sh.putalpha(m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(6)).point(lambda v: v * 170 // 255)); out.alpha_composite(sh, (0, 8))
    rim = Image.new("RGBA", m.size, GW_RIM + (255,)); rim.putalpha(m.filter(ImageFilter.MaxFilter(7))); out.alpha_composite(rim)
    f = Image.fromarray(np.dstack([rgb, np.asarray(m)]), "RGBA"); out.alpha_composite(f)
    return out


def icon_img(path, w, glow, rot):
    im = Image.open(path).convert("RGBA"); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    pad = 70; out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    a = Image.new("L", out.size, 0); a.paste(im.split()[3], (pad, pad))
    if glow:
        g = Image.new("RGBA", out.size, tuple(glow) + (255,)); g.putalpha(a.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(26)).point(lambda v: min(255, int(v * 1.4)))); out.alpha_composite(g)
    sh = Image.new("RGBA", out.size, (0, 0, 0, 255)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * 110 // 255))
    out.alpha_composite(sh, (0, 0)); out.alpha_composite(im, (pad, pad))
    return out


def screen_card(path, w, tilt):
    im = Image.open(path).convert("RGBA"); hgt = int(im.height * w / im.width)
    im = im.resize((w, hgt), Image.LANCZOS)
    hgt = min(hgt, int(w * spec.get("SC_H", 0.62))); im = im.crop((0, int(im.height * spec.get("SC_TOP", 0.06)), w, int(im.height * 0.06) + hgt))   # top strip of the page, like the ref
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, hgt - 1), 28, fill=255); im.putalpha(m)
    # perspective: far edge narrower (tilt=1 right side farther, -1 left)
    pad = 60; d = int(w * 0.10)
    W2, H2 = w + 2 * pad, hgt + 2 * pad
    if tilt >= 0: quad = (0, 0, 0, hgt, w, hgt + d, w, -d)
    else: quad = (0, -d, 0, hgt + d, w, hgt, w, 0)
    big = Image.new("RGBA", (w, hgt + 2 * d), (0, 0, 0, 0)); big.paste(im, (0, d))
    q = [quad[0], quad[1] + d, quad[2], quad[3] + d, quad[4], quad[5] + d, quad[6], quad[7] + d]
    # PIL QUAD maps output rect corners (UL, LL, LR, UR) to input quad: invert by warping the card into the quad
    tgt = Image.new("RGBA", big.size, (0, 0, 0, 0))
    src_pts = [(0, d), (0, d + hgt), (w, d + hgt), (w, d)]
    dst_pts = [(q[0], q[1]), (q[2], q[3]), (q[4], q[5]), (q[6], q[7])]
    A = []; B = []
    for (xs, ys), (xd, yd) in zip(src_pts, dst_pts):
        A.append([xd, yd, 1, 0, 0, 0, -xs * xd, -xs * yd]); B.append(xs)
        A.append([0, 0, 0, xd, yd, 1, -ys * xd, -ys * yd]); B.append(ys)
    coef = np.linalg.solve(np.array(A, float), np.array(B, float))
    tgt = big.transform(big.size, Image.PERSPECTIVE, tuple(coef), Image.BICUBIC)
    out = Image.new("RGBA", (W2, tgt.height + 2 * pad), (0, 0, 0, 0))
    a = Image.new("L", out.size, 0); a.paste(tgt.split()[3], (pad, pad))
    g = Image.new("RGBA", out.size, SC_GLOW + (255,)); g.putalpha(a.filter(ImageFilter.GaussianBlur(30)).point(lambda v: v * 170 // 255)); out.alpha_composite(g)
    out.alpha_composite(tgt, (pad, pad))
    return out


def card_img(path, w, r):
    im = Image.open(path).convert("RGBA"); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    im.putalpha(Image.fromarray(np.minimum(np.asarray(m), np.asarray(im.split()[3]))))
    pad = 40; out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 255)); sh.putalpha(im.split()[3].point(lambda v: v * 140 // 255))
    tmp = Image.new("RGBA", out.size, (0, 0, 0, 0)); tmp.alpha_composite(sh, (pad, pad + 14))
    out.alpha_composite(tmp.filter(ImageFilter.GaussianBlur(16))); out.alpha_composite(im, (pad, pad))
    return out


def outlined(m, col, stroke=10):
    """fill colour with a thick dark outline + soft drop shadow (bold TikTok caption look).
    col may be ((fill), (outline)) for a coloured word with a light outline, e.g. brand blue on white."""
    oc = (25, 20, 20)
    if isinstance(col[0], (tuple, list)):
        col, oc = tuple(col[0]), tuple(col[1])
    pad = stroke + 20
    big = Image.new("L", (m.width + 2 * pad, m.height + 2 * pad), 0); big.paste(m, (pad, pad))
    out = Image.new("RGBA", big.size, (0, 0, 0, 0))
    sh = Image.new("RGBA", big.size, (0, 0, 0, 255)); sh.putalpha(big.filter(ImageFilter.MaxFilter(stroke * 2 + 1)).filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * 150 // 255))
    out.alpha_composite(sh, (0, 8))
    if POP2 and sum(oc) > 500:   # light outline gets a thin dark rim so it reads on white/beige backgrounds too
        rim = Image.new("RGBA", big.size, (20, 18, 18, 255)); rim.putalpha(big.filter(ImageFilter.MaxFilter(stroke * 2 + 7)))
        out.alpha_composite(rim)
    ol = Image.new("RGBA", big.size, oc + (255,)); ol.putalpha(big.filter(ImageFilter.MaxFilter(stroke * 2 + 1)))
    out.alpha_composite(ol)
    f = Image.new("RGBA", big.size, col + (255,)); f.putalpha(big); out.alpha_composite(f)
    return out


def marker_tag(txt, size=58):
    st = TAG_STYLE_FOR.get(txt, TAG_STYLE)   # per-line override, e.g. {"النهائي ...": "flag"}
    if st == "outline":   # no box: white text with dark outline, like the big words but smaller
        return outlined(mask(txt, font("Tajawal-Black.ttf", 66), pad=18), TAG_FG, stroke=7)
    if st in ("race", "flag", "speed"):   # racing looks (Hot Wheels): race = slanted brand bar + checker end; flag = black slanted bar, checker both ends; speed = no box, white text + brand speed streaks
        m = mask(txt, font("Tajawal-Black.ttf", size), pad=18)
        h = m.height + 4; sk = h // 2; ck = h // 4 if st != "speed" else 0
        w = m.width + 40 + 2 * sk + (2 * ck * 2 if st == "flag" else ck * 2)
        out = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0)); x0, y0 = 12, 8
        poly = [(x0 + sk, y0), (x0 + w, y0), (x0 + w - sk, y0 + h), (x0, y0 + h)]
        if st != "speed":
            sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(x + 5, y + 9) for x, y in poly], fill=(0, 0, 0, 130))
            out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
            body = Image.new("RGBA", out.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(body)
            bd.polygon(poly, fill=((18, 18, 22) if st == "flag" else TAG) + (255,))
            # checker blocks: 2 rows x n columns of squares, clipped to the bar
            def checker(xa, n):
                for i in range(n):
                    for j in range(2):
                        if (i + j) % 2 == 0: bd.rectangle((xa + i * ck, y0 + j * (h / 2), xa + (i + 1) * ck, y0 + (j + 1) * (h / 2)), fill=(255, 255, 255, 255))
                        else: bd.rectangle((xa + i * ck, y0 + j * (h / 2), xa + (i + 1) * ck, y0 + (j + 1) * (h / 2)), fill=(15, 15, 15, 255))
            checker(x0 + w - sk - ck * 2 + sk // 2, 3)
            if st == "flag": checker(x0 + sk // 2, 3)
            clip = Image.new("L", out.size, 0); ImageDraw.Draw(clip).polygon(poly, fill=255)
            body.putalpha(Image.fromarray(np.minimum(np.asarray(body.split()[3]), np.asarray(clip))))
            out.alpha_composite(body)
            edge = (255, 205, 30) if st == "race" else spec.get("TAG_FLAG_EDGE", TAG)
            ImageDraw.Draw(out).line([(x0, y0 + h - 2), (x0 + w - sk, y0 + h - 2)], fill=edge + (255,), width=6)
            tx = x0 + (w - m.width) // 2 - (ck if st == "race" else 0)
            ink = Image.new("RGBA", m.size, (255, 255, 255, 255)); ink.putalpha(m)
            out.alpha_composite(ink, (tx, y0 + (h - m.height) // 2))
            return out
        o = outlined(m, ((255, 255, 255), (20, 15, 15)), stroke=5)
        out = Image.new("RGBA", (o.width + 150, o.height), (0, 0, 0, 0)); out.alpha_composite(o, (0, 0))
        d = ImageDraw.Draw(out); cy = o.height // 2
        for i, (dy, ln) in enumerate(((-22, 110), (0, 140), (22, 90))):
            xs = o.width - 10; d.rounded_rectangle((xs, cy + dy - 5, xs + ln, cy + dy + 5), 5, fill=TAG + (255,))
        return out
    if st in ("pill", "ribbon"):   # rounded brand-colour pill (ribbon = pill + light inner line)
        m = mask(txt, font("Tajawal-Black.ttf", size), pad=18)
        w, h = m.width + 50, m.height + 4
        out = Image.new("RGBA", (w + 24, h + 28), (0, 0, 0, 0))
        sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((14, 18, w + 8, h + 20), h // 2, fill=(0, 0, 0, 120))
        out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
        d = ImageDraw.Draw(out); d.rounded_rectangle((10, 8, w, h + 8), h // 2, fill=TAG + (255,))
        if st == "ribbon":
            d.rounded_rectangle((18, 16, w - 8, h), (h - 16) // 2, outline=(255, 255, 255, 200), width=3)
        ink = Image.new("RGBA", m.size, TAG_FG + (255,)); ink.putalpha(m)
        out.alpha_composite(ink, (10 + (w - 10 - m.width) // 2, 8 + (h - m.height) // 2))
        return out
    m = mask(txt, font("Tajawal-Black.ttf", size), pad=18)
    w, h = m.width + 30, m.height - 6
    out = Image.new("RGBA", (w + 20, h + 26), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((14, 16, w + 6, h + 18), fill=(0, 0, 0, 110))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(out).rectangle((10, 8, w, h + 8), fill=TAG + (255,))
    ink = Image.new("RGBA", m.size, (15, 15, 15, 255)); ink.putalpha(m)
    out.alpha_composite(ink, (10 + (w - 10 - m.width) // 2, 8 + (h - m.height) // 2))
    return out


_cache = {}
exec(_src, spec)
EV = spec["EV"]
if AUTO_FACE:   # move style-13 pops that would sit on a face
    import cv2
    _yn = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models", "face_detection_yunet_2023mar.onnx")
    _det = cv2.FaceDetectorYN.create(_yn, "", (W // 2, H // 2), 0.75, 0.3, 50) if os.path.exists(_yn) and hasattr(cv2, "FaceDetectorYN") else None
    _cas = [] if _det else [cv2.CascadeClassifier(cv2.data.haarcascades + n) for n in ("haarcascade_frontalface_default.xml", "haarcascade_profileface.xml")]
    print("face detector:", "YuNet" if _det else "Haar", file=sys.stderr)
    _cap = cv2.VideoCapture(SRC)
    def _faces(tt):   # YuNet (DNN, kit/models) — far fewer false hits than Haar; head band padded for the shemagh/ghutra
        _cap.set(cv2.CAP_PROP_POS_MSEC, max(0.0, tt - T0) * 1000); ok, fr = _cap.read()
        if not ok: return []
        fr = cv2.resize(fr, (W, H)); out = []
        if _det:
            _, ff = _det.detect(cv2.resize(fr, (W // 2, H // 2)))
            for f in (ff if ff is not None else []):
                y_, h = f[1] * 2, f[3] * 2
                if h < 45: continue   # far-away faces in the background
                out.append((y_ - 0.6 * h, y_ + h * 1.25))
            return out
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        for cc in _cas:
            for (x, y_, w, h) in cc.detectMultiScale(g, 1.1, 7, minSize=(90, 90)): out.append((y_ - 40, y_ + h + 60))
        return out
    def _band(e, y):
        big = e["big"][4] if e["big"] and len(e["big"]) > 4 else 200
        return (y - (205 + big * 0.45 + 60 if e["top"] else big * 0.5 + 10), y + (big * 0.85 + 60 if e["tag"] else big * 0.5 + 10))
    for e in EV:
        if e["k"] != "pop" or e.get("fix"): continue
        fs = [f for tt in (e["t0"] + 0.15, (e["t0"] + e["t1"]) / 2, e["t1"] - 0.15) for f in _faces(tt)]
        if not fs: continue
        y0 = e["y"] or Y_POP
        hit = lambda y: any(a < _band(e, y)[1] and _band(e, y)[0] < b for a, b in fs)
        if not hit(y0): continue
        for y in sorted((380, 560, 800, 1050, 1300, 1450), key=lambda v: abs(v - y0)):
            b0, b1 = _band(e, y)
            if b0 >= 230 and b1 <= 1700 and not hit(y):
                print(f"face: pop {e['t0']:.2f} y {y0} -> {y}", file=sys.stderr); e["y"] = y; break


def q_next(e, row):
    rs = e["rows"]; i = [id(r) for r in rs].index(id(row))
    if i + 1 >= len(rs): return []
    return [q_sprite(w[0], w[2], w[3] if len(w) > 3 else None) for w in rs[i + 1]]


_AI = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def q_sprite(txt, st, sz):
    def make():
        if st == "p":
            whole, _, dec = txt.partition(".")
            S = sz or Q_PRICE
            a = outlined(mask(whole.translate(_AI), F_BIG_AR(S)), (Q_YEL, (30, 25, 10)), 9)
            if not dec:
                return a
            a = a.crop(a.getbbox())
            b = outlined(mask(dec.translate(_AI), F_BIG_AR(int(S * 0.42))), (Q_YEL, (30, 25, 10)), 6)
            b = b.crop(b.getbbox())
            out = Image.new("RGBA", (a.width + b.width - 36, a.height), (0, 0, 0, 0))
            out.alpha_composite(b, (0, a.height - b.height - int(a.height * 0.08))); out.alpha_composite(a, (b.width - 36, 0))
            return out
        t2 = txt.translate(_AI)
        if st == "w":
            return shadowed(mask(t2, F_AR(sz or Q_SIZE)), (255, 255, 255), sh=210, blur=9, dy=5)
        if st == "x":   # old price: smaller red, struck through
            o = outlined(mask(t2, F_BIG_AR(int((sz or Q_PRICE) * 0.55))), (Q_RED, (255, 255, 255)), 6)
            o = o.crop(o.getbbox()); d = ImageDraw.Draw(o); h = o.height
            d.line((6, h * 0.62, o.width - 6, h * 0.42), fill=(255, 255, 255), width=16)
            d.line((6, h * 0.62, o.width - 6, h * 0.42), fill=Q_RED, width=9)
            return o
        if st == "r":
            return outlined(mask(t2, F_AR(sz or Q_SMALL)), (Q_RED, (255, 255, 255)), 5)
        return outlined(mask(t2, F_BIG_AR(int((sz or Q_SIZE) * 1.12))), (tuple(st), (255, 255, 255)), 6)
    def make2():
        sp = make(); return sp.crop(sp.getbbox())
    return sprite(("q", txt, str(st), sz), make2)


def sprite(key, make):
    if key not in _cache:
        _cache[key] = make()
    return _cache[key]


def _rmask(size, r):
    m = Image.new("L", size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), r, fill=255); return m


def _winshadow(size):
    o = Image.new("RGBA", (size[0] + 100, size[1] + 100), (0, 0, 0, 0)); ImageDraw.Draw(o).rounded_rectangle((50, 62, 50 + size[0], 62 + size[1]), 34, fill=(0, 0, 0, 150)); return o.filter(ImageFilter.GaussianBlur(20))


def _linkpill(txt, bg, ink, edge):
    if os.path.exists(str(txt)):
        im = Image.open(txt).convert("RGBA"); im.thumbnail((190, 110), Image.LANCZOS); cw_, ch_ = im.width + 40, im.height + 30
    else:
        im = None; m = mask(txt, ImageFont.truetype(f"{FONTS}/Tajawal-Black.ttf", 58)); cw_, ch_ = m.width - 20, m.height - 16
    out = Image.new("RGBA", (cw_ + 40, ch_ + 40), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((20, 26, cw_ + 20, ch_ + 26), 26, fill=(0, 0, 0, 120)); out = out.filter(ImageFilter.GaussianBlur(8))
    ImageDraw.Draw(out).rounded_rectangle((20, 20, cw_ + 20, ch_ + 20), 26, fill=(255, 255, 255, 255) if im else tuple(bg) + (255,), outline=tuple(edge) + (255,), width=4)
    if im: out.alpha_composite(im, (out.width // 2 - im.width // 2, out.height // 2 - im.height // 2))
    else:
        tx = Image.new("RGBA", m.size, tuple(ink) + (255,)); tx.putalpha(m); out.alpha_composite(tx, (out.width // 2 - m.width // 2, out.height // 2 - m.height // 2)) if m.height <= out.height and m.width <= out.width else out.paste(tx, (out.width // 2 - m.width // 2, out.height // 2 - m.height // 2), tx)
    return out


def _hub(hub, w, card, accent):
    if os.path.exists(str(hub)):
        im = Image.open(hub).convert("RGBA"); im.thumbnail((w - 36, w - 36), Image.LANCZOS)
    else:
        m = fitted(hub, heavy("lalezar"), 120, w - 60); im = Image.new("RGBA", m.size, tuple(accent) + (255,)); im.putalpha(m)
    cw_, ch_ = w, max(im.height + 36, int(w * 0.6)); out = Image.new("RGBA", (cw_ + 80, ch_ + 80), (0, 0, 0, 0)); d_ = ImageDraw.Draw(out)
    d_.rounded_rectangle((40, 40, cw_ + 40, ch_ + 40), 44, fill=tuple(accent) + (200,)); out = out.filter(ImageFilter.GaussianBlur(18)); d_ = ImageDraw.Draw(out)
    d_.rounded_rectangle((40, 40, cw_ + 40, ch_ + 40), 44, fill=tuple(card) + (255,), outline=tuple(accent) + (255,), width=5)
    out.alpha_composite(im, (out.width // 2 - im.width // 2, out.height // 2 - im.height // 2)); return out


def _check(sz=96):
    out = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); d_ = ImageDraw.Draw(out); d_.ellipse((3, 3, sz - 4, sz - 4), fill=(46, 190, 95, 255), outline=(255, 255, 255, 255), width=6)
    d_.line((sz * .28, sz * .52, sz * .44, sz * .68, sz * .73, sz * .35), fill=(255, 255, 255, 255), width=11, joint="curve"); return out


def _tile(ic, lb, sz, bg, ink):
    out = Image.new("RGBA", (sz + 20, sz + 24), (0, 0, 0, 0)); d_ = ImageDraw.Draw(out)
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((10, 16, sz + 10, sz + 16), int(sz * 0.22), fill=(0, 0, 0, 60))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    d_.rounded_rectangle((10, 8, sz + 10, sz + 8), int(sz * 0.22), fill=bg + (255,), outline=(0, 0, 0, 40), width=2)
    cy = 8 + (sz * 0.42 if lb else sz / 2)
    if os.path.exists(str(ic)):
        im = Image.open(ic).convert("RGBA"); s_ = int(sz * 0.5); im.thumbnail((s_, s_)); out.alpha_composite(im, (int(10 + sz / 2 - im.width / 2), int(cy - im.height / 2)))
    elif any(ord(ch) > 0x2600 for ch in ic) and not any(0x600 <= ord(ch) <= 0x6FF for ch in ic) and ic not in ("★", "↗"):
        f = ImageFont.truetype(_EMOJI, 109); em = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(em).text((80, 80), ic, font=f, embedded_color=True, anchor="mm")
        em = em.crop(em.getbbox()); s_ = int(sz * 0.42); em.thumbnail((s_, s_)); out.alpha_composite(em, (int(10 + sz / 2 - em.width / 2), int(cy - em.height / 2)))
    else:
        fs = int(sz * (0.5 if len(ic) <= 2 else 0.24)); f = ImageFont.truetype(f"{FONTS}/{'Oswald.ttf' if ic.isascii() and ic.isalnum() else 'DejaVuSans-Bold.ttf' if ic in ('★', '↗', '+') else 'Tajawal-Black.ttf'}", fs) if True else None
        try: m = mask(ic, f)
        except Exception: m = mask(ic, ImageFont.truetype(f"{FONTS}/Tajawal-Black.ttf", fs))
        tx = Image.new("RGBA", m.size, ink + (255,)); tx.putalpha(m); out.alpha_composite(tx, (int(10 + sz / 2 - m.width / 2), int(cy - m.height / 2)))
    if lb:
        lm = mask(lb, ImageFont.truetype(f"{FONTS}/Tajawal-ExtraBold.ttf", max(18, int(sz * 0.15)))); lt = Image.new("RGBA", lm.size, ink + (200,)); lt.putalpha(lm)
        out.alpha_composite(lt, (int(10 + sz / 2 - lm.width / 2), int(8 + sz * 0.78 - lm.height / 2)))
    return out


def _round_img(p, w):
    im = Image.open(p).convert("RGBA"); im = im.resize((w, max(1, int(im.height * w / im.width))), Image.LANCZOS)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), int(w * 0.12), fill=255)
    a = Image.fromarray(np.minimum(np.array(im.getchannel("A")), np.array(m))); im.putalpha(a); return im


def _wordpill(txt, ink):
    m = mask(txt, ImageFont.truetype(f"{FONTS}/Tajawal-Black.ttf", 96)); w_, h_ = m.width + 70, m.height + 10
    out = Image.new("RGBA", (w_, h_), (0, 0, 0, 0)); ImageDraw.Draw(out).rounded_rectangle((0, 0, w_ - 1, h_ - 1), 30, fill=ink + (255,))
    tx = Image.new("RGBA", m.size, (255, 255, 255, 255)); tx.putalpha(m); out.alpha_composite(tx, (35, 5)); return out


def _paper(bg, line):
    base = Image.new("RGBA", (W, H), bg + (255,)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d_ = ImageDraw.Draw(lay)
    for i in range(14):
        r = 260 + i * 46; d_.arc((-r + 180, H - 120 - r, r + 180, H - 120 + r), 200, 360, fill=line + (110,), width=2)
    for yy in range(60, H, 46):
        for xx in range(30, W, 46): d_.point((xx, yy), fill=line + (120,))
    base.alpha_composite(lay); return base


def _statcard(num, label, acc):
    nm = mask(num, ImageFont.truetype(f"{FONTS}/Fraunces.ttf", 120)); w_, h_ = max(460, nm.width + 170), 250; out = Image.new("RGBA", (w_ + 20, h_ + 20), (0, 0, 0, 0)); d_ = ImageDraw.Draw(out)
    d_.rounded_rectangle((14, 14, w_ + 14, h_ + 14), 22, fill=acc + (255,))
    d_.rounded_rectangle((0, 0, w_, h_), 22, fill=(255, 255, 255, 255), outline=(15, 15, 20, 255), width=5)
    lm = mask(label, ImageFont.truetype(f"{FONTS}/Oswald.ttf", 34)); lt = Image.new("RGBA", lm.size, (90, 95, 115, 255)); lt.putalpha(lm); out.alpha_composite(lt, (30, 18))
    nt = Image.new("RGBA", nm.size, (15, 15, 20, 255)); nt.putalpha(nm)
    cx, cy = 92, 150; pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; r = 46 if i % 2 == 0 else 19; pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d_.polygon(pts, fill=acc + (255,))
    out.alpha_composite(nt, (150, int(150 - nm.height / 2))); return out


def _tee(colr, w, shape="tee"):
    """flat shirt icon (tee / polo / long / vest) in one colour, white edge + soft shadow"""
    h = int(w * 0.95); im = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0)); m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    sl = 0.98 if shape == "long" else 0.42
    body = [(w * 0.3, 0), (w * 0.4, h * 0.06), (w * 0.6, h * 0.06), (w * 0.7, 0)]
    if shape == "vest":
        d.polygon([(w * 0.28, 0), (w * 0.38, 0), (w * 0.5, h * 0.2), (w * 0.62, 0), (w * 0.72, 0), (w * 0.78, h * 0.3), (w * 0.76, h), (w * 0.24, h), (w * 0.22, h * 0.3)], fill=255)
    else:
        d.polygon([(w * 0.3, 0), (0, h * 0.18), (w * 0.08 if shape != "long" else w * 0.02, h * sl), (w * 0.22, h * sl * 0.92), (w * 0.22, h), (w * 0.78, h), (w * 0.78, h * sl * 0.92), (w * 0.92 if shape != "long" else w * 0.98, h * sl), (w, h * 0.18), (w * 0.7, 0)], fill=255)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 255)); sm = Image.new("L", im.size, 0); sm.paste(m, (15, 22)); sh.putalpha(sm.filter(ImageFilter.GaussianBlur(7)).point(lambda v: v * 100 // 255)); im.alpha_composite(sh)
    edge = m.filter(ImageFilter.MaxFilter(7)); wl = Image.new("RGBA", (w, h), (255, 255, 255, 0)); wl.putalpha(edge); im.alpha_composite(wl, (15, 15))
    fl = Image.new("RGBA", (w, h), colr + (0,)); fl.putalpha(m); im.alpha_composite(fl, (15, 15))
    d2 = ImageDraw.Draw(im); lc = tuple(max(0, v - 60) for v in colr) + (255,)
    if shape == "polo":
        d2.polygon([(15 + w * 0.4, 15 + h * 0.04), (15 + w * 0.5, 15 + h * 0.2), (15 + w * 0.6, 15 + h * 0.04)], fill=lc); d2.line((15 + w * 0.5, 15 + h * 0.2, 15 + w * 0.5, 15 + h * 0.36), fill=lc, width=4)
    elif shape != "vest":
        d2.arc((15 + w * 0.36, 15 - h * 0.1, 15 + w * 0.64, 15 + h * 0.14), 0, 180, fill=lc, width=6)
    return im


def ease(p):
    p = min(max(p, 0.0), 1.0); return 1 - (1 - p) ** 3


def _glint(sp, dt, dur=0.8):
    """one diagonal light sweep across a text sprite (dt = seconds since the sweep started); bright core + soft glow"""
    if not (0 <= dt <= dur): return sp
    q = dt / dur
    a = np.asarray(sp.split()[3]).astype(np.float32)
    xx = np.arange(sp.width)[None, :] + np.arange(sp.height)[:, None] * 0.45
    cx_ = -sp.width * 0.25 + sp.width * 1.5 * q
    band = np.clip(1 - np.abs(xx - cx_) / (sp.width * 0.07), 0, 1)
    out = sp.copy()
    glow = Image.new("RGBA", sp.size, (255, 255, 255, 0)); glow.putalpha(Image.fromarray((a * band).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10)))
    core = Image.new("RGBA", sp.size, (255, 255, 255, 0)); core.putalpha(Image.fromarray((a * np.clip(band * 1.6, 0, 1)).astype(np.uint8)))
    out.alpha_composite(glow); out.alpha_composite(glow); out.alpha_composite(core)
    return out


_PS = [1.0]   # extra scale for the current pop (exit animation)


def put(c, sp, cx, cy, a=1.0, s=1.0):
    s *= _PS[0]
    if a <= 0:
        return
    if s != 1.0:
        sp = sp.resize((max(1, int(sp.width * s)), max(1, int(sp.height * s))), Image.BILINEAR)
    if a < 1:
        sp = sp.copy(); sp.putalpha(sp.split()[3].point(lambda v: int(v * a)))
    c.alpha_composite(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)))


def out_a(t, e):
    return min(1.0, (e["t1"] - t) / 0.15)


def typed(text, p):
    n = max(1, int(round(len(text) * min(p, 1.0))))
    s = text[:n]
    if n < len(text) and s[-1] not in NONJOIN and re.match(r"[؀-ۿ]", s[-1]):
        s += "ـ"
    return s


_PC = {}
def _panel_clip(pw, ph_, x0, y0):
    k = (pw, ph_, int(x0), int(y0))
    if k not in _PC:
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle((x0, y0, x0 + pw, y0 + ph_), 40, fill=255); _PC[k] = m
    return _PC[k]


def draw(c, t, e):
    k, fa = e["k"], out_a(t, e)
    if k == "duo":
        (ar, ta), (en, te) = e["ar"], e["en"]
        y = e["y"] or Y_DUO
        if DUO_SCRIM:   # soft chocolate band behind the block (white/gold stores ate gold text)
            sk = _CARDS.get("_scrim")
            if sk is None:
                hh = 520; g = np.exp(-((np.arange(hh) - hh / 2) / (hh * 0.28)) ** 2)
                sk = Image.fromarray((np.repeat(g[:, None], W, 1) * DUO_SCRIM[3]).astype(np.uint8)); _CARDS["_scrim"] = sk
            ov = Image.new("RGBA", sk.size, tuple(DUO_SCRIM[:3]) + (255,)); ov.putalpha(sk.point(lambda v: int(v * fa)))
            c.alpha_composite(ov, (0, int(y - 60 - sk.height / 2)))
        sa = None if not ar else sprite(("ar", ar), lambda: shadowed(fitted(ar, F_BIG_AR if DUO_SMALL_BIG else F_AR, DUO_SMALL_SIZE), DUO_SMALL_COLOR, sh=235 if NEON_SHADOW else 150, blur=16 if NEON_SHADOW else 10))
        se = sprite(("en", en), lambda: shadowed(fitted(en, (F_AMIRI if DUO_FONT == "amiri" else F_BIG_AR) if re.search(r"[\u0600-\u06ff]", en) else F_SERIF,
                                                           DUO_BIG if re.search(r"[\u0600-\u06ff]", en) else 250), COLOR, sh=235 if NEON_SHADOW else 120, blur=16 if NEON_SHADOW else 10))
        pa, pe = ease((t - ta) / 0.3), ease((t - te) / 0.35)
        if ar: put(c, sa, W / 2, y - se.height * 0.32 - sa.height / 2 + 30 + 20 * (1 - pa), pa * fa)
        if t >= te:
            if DUO_POP:   # fast scale-in with a damped bounce
                q = (t - te) / 0.16
                sc = 1.45 - 0.45 * ease(min(1, q)) + (0.08 * np.sin((t - te - 0.16) * 22) * np.exp(-(t - te - 0.16) * 6) if q > 1 else 0)
                put(c, se, W / 2, y + 10, min(1, q * 2) * fa, sc)
            else:
                put(c, se, W / 2, y + 10, pe * fa, 1.12 - 0.12 * pe)
    elif k == "neon":
        col = tuple(e["color"] or NEON); y = e["y"] or Y_NEON
        sn = sprite(("num", e["num"], col), lambda: (neon_soft if NEON_SOFT else glow)(fitted(e["num"], F_NUM, NEON_SIZE, 900), col))
        p = (t - e["t"]) / 0.2
        if p >= 0:
            s = 1.4 - 0.4 * ease(p) + (0.04 * np.sin((t - e["t"]) * 9) * np.exp(-(t - e["t"]) * 3) if p > 1 else 0)
            put(c, sn, W / 2, y, min(1, p * 2) * fa, s)
            if e.get("rs"):
                sr = sprite(("rsn", col, NEON_SIZE), lambda: (neon_soft if NEON_SOFT else glow)(riyal_mask(int(NEON_SIZE * 0.42)), col))
                put(c, sr, W / 2, y + sn.height * 0.36, min(1, p * 2) * fa, s)
        if e["label"]:
            lab, tl = e["label"]
            sl = sprite(("lab", lab, col), lambda: glow(fitted(lab, F_AR, 92), col, 0.55))
            pl = ease((t - tl) / 0.3)
            if t >= tl:
                put(c, sl, W / 2, y - sn.height * 0.42 - sl.height * 0.25 + 15 * (1 - pl), pl * fa)
    elif k == "plain":
        y = e["y"] or Y_PLAIN
        if e["type"]:
            s = typed(e["text"], (t - e["t0"]) / max(0.25, 0.045 * len(e["text"])))
            fp = F_PLAIN_FOR(e["text"])
            sp = sprite(("pl", s, id(fp)), lambda: shadowed(mask(s, fp), (255, 255, 255), sh=170, blur=8, dy=4))
            put(c, sp, W / 2, y, fa)
        else:
            sp = sprite(("pl", e["text"]), lambda: shadowed(mask(e["text"], F_PLAIN_FOR(e["text"])), (255, 255, 255), sh=170, blur=8, dy=4))
            put(c, sp, W / 2, y + 12 * (1 - ease((t - e["t0"]) / 0.25)), ease((t - e["t0"]) / 0.2) * fa)
    elif k == "q":
        cy = e["y"] or Q_Y
        for row in e["rows"]:
            ws = [(txt, tw, st, sz) for txt, tw, st, *r in [list(w) + [None] for w in row] for sz in [r[0]]]
            sps = [q_sprite(txt, st, sz) for txt, tw, st, sz in ws]
            tot = sum(sp.width for sp in sps) + e["gap"] * (len(sps) - 1)
            k_ = min(1.0, 960 / max(tot, 1))
            hmax = max(sp.height for sp in sps) * k_
            vis = [(w, sp) for w, sp in zip(ws, sps) if t >= w[1]]
            if vis:
                vt = sum(sp.width * k_ for _, sp in vis) + e["gap"] * (len(vis) - 1)
                x = W / 2 + vt / 2
                for (txt, tw, st, sz), sp in vis:
                    wd = sp.width * k_
                    p = (t - tw) / 0.12
                    put(c, sp, x - wd / 2, cy, fa * min(1, p * 2), k_ * (1.15 - 0.15 * ease(p)))
                    x -= wd + e["gap"]
            cy += hmax * 0.5 + 12 + (max(sp.height for sp in q_next(e, row)) * k_ * 0.5 if q_next(e, row) else 0)
    elif k == "kin":
        for row in e["rows"]:
            vis = [w for w in row["ws"] if t >= w[1]]
            if not vis:
                continue
            total = sum(w[3] for w in vis) + row["gap"] * (len(vis) - 1)
            x = W / 2 + total / 2 + row["dx"]
            for text, tw, size, wd in vis:
                cx, cy = x - wd / 2, row["cy"]; x -= wd + row["gap"]
                sp = sprite(("kin", text, size), lambda: duotone(mask(text, F_AR(size)), KIN, KIN2))
                p = (t - tw) / 0.16
                if p < 1:   # fast pop-in with horizontal smear
                    put(c, smear(sp, int(40 * (1 - p))), cx, cy, min(1, p * 1.6) * fa, 1.25 - 0.25 * ease(p))
                else:
                    put(c, sp, cx, cy, fa, 1 + 0.06 * np.exp(-(t - tw - 0.16) * 8) * np.sin((t - tw) * 20))
    elif k == "pop":
        y = e["y"] or Y_POP
        if POP2:   # exit: shrink a little and lift while fading
            ex = ease(min(1.0, max(0.0, (e["t1"] - t) / 0.2)))
            y -= 30 * (1 - ex)
            _PS[0] = 0.88 + 0.12 * ex
        def bigspr(txt, col):
            return sprite(("popb", txt, col), lambda: outlined(fitted(txt, F_BIG_AR, 200, 940), col))
        if e["top"] and t >= e["top"][1]:
            txt, tt, col = e["top"][:3]
            sp = bigspr(txt, tuple(col)); p = (t - tt) / 0.14
            st = e["top"][3] if len(e["top"]) > 3 else None   # old price: red strike line swiped right→left from time st
            if st is not None and t >= st:
                q = ease((t - st) / 0.22)
                sp = sp.copy(); d = ImageDraw.Draw(sp)
                x1 = sp.width - 26; x0 = x1 - (sp.width - 52) * q; yy = sp.height * 0.52
                d.line((x0, yy + 4, x1, yy + 4), fill=(25, 20, 20, 255), width=24)
                d.line((x0, yy, x1, yy), fill=STRIKE + (255,), width=14)
            put(c, sp, W / 2, y - (205 if not e["big"] or len(e["big"]) < 5 else 205 + (e["big"][4] - 200) * 0.75), min(1, p * 2) * fa, 1.3 - 0.3 * ease(p))
        if e["big"] and t >= e["big"][1]:
            txt, tt, col = e["big"][:3]
            times = e["big"][3] if len(e["big"]) > 3 and e["big"][3] else None
            size = e["big"][4] if len(e["big"]) > 4 else 200
            col = tuple(tuple(c_) for c_ in col) if isinstance(col[0], (tuple, list)) else tuple(col)
            if times:   # word-by-word: final RTL layout fixed, each word pops at its own time
                words = txt.split()
                times = list(times) + [times[-1]] * (len(words) - len(times))   # never drop a word when the list is short
                sps = [sprite(("popw", w_, col, size), lambda w_=w_: outlined(mask(w_, F_BIG_AR(size)), col)) for w_ in words]
                gap = -40
                total = sum(sp.width for sp in sps) + gap * (len(sps) - 1)
                k = min(1.0, 980 / total)
                x = W / 2 + total * k / 2
                for sp, tw in zip(sps, times):
                    cx = x - sp.width * k / 2; x -= (sp.width + gap) * k
                    if t >= tw:
                        p = (t - tw) / 0.14
                        w_ = words[sps.index(sp)] if sp in sps else ""
                        if POP2 and COUNT and re.fullmatch(r"[0-9]+([.,][0-9]+)?%?", w_) and t - tw < 0.4:   # price counts up
                            num = float(w_.rstrip("%").replace(",", "")); v = num * ease((t - tw) / 0.4)
                            dig = (f"{v:.2f}" if "." in w_ else str(int(round(v)))) + ("%" if w_.endswith("%") else "")
                            sp = sprite(("popw", dig, col, size), lambda d_=dig: outlined(mask(d_, F_BIG_AR(size)), col))
                        put(c, sp, cx, y, min(1, p * 2) * fa, k * (1.3 - 0.3 * ease(p)))
            else:
                sp = sprite(("popb", txt, col, size), lambda: outlined(fitted(txt, F_BIG_AR, size, 940), col))
                p = (t - tt) / 0.14
                beat = 0.07 * np.exp(-(t - tt - 0.14) * 5) * np.sin((t - tt) * 18) if p > 1 and size > 200 else 0
                put(c, sp, W / 2, y, min(1, p * 2) * fa, 1.3 - 0.3 * ease(p) + beat)
        if e["tag"] and t >= e["tag"][1] and TAG_STYLE == "swipe":   # no box: white line revealed right→left behind a glowing brand underline
            txt, tt = e["tag"][:2]
            sp = sprite(("popsw", txt), lambda: outlined(fitted(txt, lambda z: font("Tajawal-Black.ttf", z), 80, 900), ((255, 255, 255), (25, 20, 20)), stroke=5))
            ty = e["tag"][2] if len(e["tag"]) > 2 else y + ((e["big"][4] if len(e["big"]) > 4 else 200) * 0.85 if e["big"] else 0)
            p = ease(min(1, (t - tt) / 0.45)); sw, sh_ = sp.size; bx0, by0, bx1, by1 = sp.split()[3].point(lambda v: 255 if v > 230 else 0).getbbox()
            ox, oy = int(W / 2 - sw / 2), int(ty - sh_ / 2); lw = int((bx1 - bx0 + 20) * p)
            x1 = ox + bx1 + 10; x0 = x1 - lw; uy = oy + by1 + 4
            lay = Image.new("RGBA", (W, H))
            if lw > 2:
                vis = sp.crop((max(0, bx1 + 10 - lw), 0, sw, sh_))
                lay.alpha_composite(vis, (ox + sw - vis.width, oy))
                d_ = ImageDraw.Draw(lay); d_.rounded_rectangle((x0, uy, x1, uy + 10), 5, fill=TAG + (255,))
                if p < 1:
                    gl = Image.new("RGBA", (90, 90)); ImageDraw.Draw(gl).ellipse((20, 20, 70, 70), fill=(255, 245, 215, 255))
                    gl = gl.filter(ImageFilter.GaussianBlur(12)); lay.alpha_composite(gl, (x0 - 45, uy - 40)); lay.alpha_composite(gl, (x0 - 45, uy - 40))
            if fa < 1: lay.putalpha(lay.split()[3].point(lambda v: int(v * fa)))
            c.alpha_composite(lay)
        elif e["tag"] and t >= e["tag"][1]:
            txt, tt = e["tag"][:2]
            sp = sprite(("popt", txt), lambda: marker_tag(txt))
            if sp.width > 980:   # long tag: shrink to fit the frame
                sp = sprite(("poptf", txt), lambda: sp.resize((980, int(sp.height * 980 / sp.width)), Image.LANCZOS))
            p = ease((t - tt) / 0.2)
            ty = e["tag"][2] if len(e["tag"]) > 2 else y + ((e["big"][4] if len(e["big"]) > 4 else 200) * 0.85 if e["big"] else 0)
            put(c, sp, W / 2, ty + 12 * (1 - p), p * fa)
    elif k == "iz":
        P = 40; gap = int(IZ_SIZE * 0.26)
        def wid(sz):
            f = F_AR(sz); return max(sum(mask(w[0], f).width - 2 * P for w in row) + gap * (len(row) - 1) for row in e["rows"])
        sz = IZ_SIZE; w0 = wid(sz)
        if w0 > 900: sz = int(sz * 900 / w0)
        fnt = F_AR(sz); gap = int(sz * 0.26)
        rows = []
        for row in e["rows"]:
            ws = []
            for txt, tw, cc in row:
                if cc == "p":
                    psz = int(sz * 1.3)
                    def _metal(txt=txt, psz=psz):
                        m_ = mask(txt, F_AR(psz)); fill = Image.new("RGBA", m_.size)
                        gy = np.linspace(0, 1, m_.height)[:, None]
                        top, bot = np.array([255, 255, 255]), np.array([150, 185, 230])
                        rgb = (top * (1 - gy[..., None]) + bot * gy[..., None]).repeat(m_.width, 1).astype(np.uint8)
                        fill = Image.fromarray(np.dstack([rgb, np.asarray(m_)]), "RGBA")
                        out = shadowed(m_, (255, 255, 255), sh=IZ_SH, blur=IZ_BLUR, dy=5)
                        out.alpha_composite(fill, (0, 0)); return out
                    sp = sprite(("izp2", txt, psz), _metal)
                else:
                    col = IZ_GOLD if cc == "g" else IZ_WHITE
                    sp = sprite(("iz", txt, col, sz), lambda txt=txt, col=col: shadowed(mask(txt, fnt), col, sh=IZ_SH, blur=IZ_BLUR, dy=5))
                ws.append((sp, tw, cc))
            rows.append(ws)
        lh = int(sz * 1.25)
        hs = [max(sp.height for sp, _, _ in r) - 2 * P for r in rows]
        y0 = (e["y"] or IZ_Y) - lh * (len(rows) - 1) / 2
        ys = [y0]
        for ri in range(1, len(rows)):
            ys.append(ys[-1] + max(lh, (hs[ri - 1] + hs[ri]) / 2 + sz * 0.15))
        widths = [sum(sp.width - 2 * P for sp, _, _ in r) + gap * (len(r) - 1) for r in rows]
        if e["glass"]:
            tot = max(widths) + 70; gx0 = W / 2 - tot / 2; gy0 = ys[0] - hs[0] / 2 - 26; gh = ys[-1] + hs[-1] / 2 + 26 - gy0
            box = c.crop((int(gx0), int(gy0), int(gx0 + tot), int(gy0 + gh))).filter(ImageFilter.GaussianBlur(22)).convert("RGBA")
            box.alpha_composite(Image.new("RGBA", box.size, IZ_TINT))
            m = Image.new("L", box.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, box.width - 1, box.height - 1), 30, fill=int(255 * fa))
            c.paste(box, (int(gx0), int(gy0)), m)
        for ri, ws in enumerate(rows):
            x = W / 2 + widths[ri] / 2; cy = ys[ri]
            for sp, tw, cc in ws:
                cw = sp.width - 2 * P; cx = x - cw / 2; x -= cw + gap
                if t < tw: continue
                if cc == "p":   # rise from a hidden baseline, then one glint
                    p = ease((t - tw) / 0.35)
                    hv = max(1, int(sp.height * p))
                    part = sp.crop((0, 0, sp.width, hv))
                    top = cy - sp.height / 2 + (sp.height - hv)
                    if p >= 1: part = _glint(sp, t - tw - 0.35)
                    put(c, part, cx, top + part.height / 2, fa)
                    continue
                if cc == "g" and IZ_GLINT and t - tw >= 0.35:
                    put(c, _glint(sp, t - tw - 0.35), cx, cy, fa); continue
                p = ease((t - tw) / 0.3)
                s_ = sp if p >= 1 else sp.filter(ImageFilter.GaussianBlur(9 * (1 - p)))
                put(c, s_, cx - 26 * (1 - p), cy, p * fa)
        if e.get("line") and rows:
            tl = max(tw for _, tw, _ in rows[0]) + 0.25
            if t >= tl:
                q = ease((t - tl) / 0.5); lw = widths[0] + 40
                x1 = W / 2 + lw / 2; x0 = x1 - lw * q; ly = ys[0] + hs[0] / 2 + 14
                ov = Image.new("RGBA", c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
                d.rounded_rectangle((x0, ly + 3, x1, ly + 11), 4, fill=(0, 0, 0, int(90 * fa)))
                d.rounded_rectangle((x0, ly, x1, ly + 7), 4, fill=IZ_GOLD + (int(255 * fa),))
                c.alpha_composite(ov)
    elif k == "gw":
        y = e["y"] or GW_Y; sz = e["size"] or GW_SIZE
        if e["top"] and t >= e["tt"]:
            sp = sprite(("gwt", e["top"]), lambda: glowtxt(e["top"], int(sz * 0.42), (255, 255, 255), GW_GLOW))
            p = ease((t - e["tt"]) / 0.25)
            put(c, sp, e["x"] + 0, y - sz * 0.62 + 30 * (1 - p), p * fa)
        if t >= e["tb"]:
            cyc = spec.get("GW_CYCLE")   # [(A,B,GLOW),..] colour sets used in turn, one per gw caption
            pal = tuple(tuple(x) for x in cyc[[i_ for i_, x_ in enumerate(EV) if x_["k"] == "gw"].index(next(i_ for i_, x_ in enumerate(EV) if x_ is e)) % len(cyc)]) if cyc else None
            sp = sprite(("gwb", e["big"], sz, pal), lambda: gradtxt(e["big"], sz, pal))
            q = (t - e["tb"]) / 0.32
            sc_ = 0.4 + 0.6 * ease(q) + (0.12 * np.sin(min(q, 1) * np.pi) if q < 1 else 0) + 0.04 * np.exp(-(t - e["tb"] - 0.32) * 6) * np.sin((t - e["tb"]) * 20) * (q >= 1)
            put(c, sp, e["x"], y, min(1, q * 2.5) * fa, sc_)
    elif k == "ico":
        if t >= e["t"]:
            sp = sprite(("ico", e["path"], e["w"], e["glow"], e["rot"]), lambda: icon_img(e["path"], e["w"], e["glow"], e["rot"]))
            q = (t - e["t"]) / 0.35
            sc_ = 0.3 + 0.7 * ease(q) + (0.15 * np.sin(min(q, 1) * np.pi) if q < 1 else 0)
            fy = 10 * np.sin((t - e["t"]) * 2.6)
            put(c, sp, e["cx"], e["cy"] + fy, min(1, q * 2) * fa, sc_)
    elif k == "sc":
        import glob as _g
        fl = _CARDS.setdefault(e["frames"], sorted(_g.glob(e["frames"] + "/*.png")))
        i = min(len(fl) - 1, max(0, int((t - e["t0"] + e["start"]) * e["fps"])))
        sp = sprite(("sc", fl[i], e["w"], e["tilt"]), lambda: screen_card(fl[i], e["w"], e["tilt"]))
        if len(_cache) > 900: _cache.clear()
        p = ease((t - e["t0"]) / 0.4)
        put(c, sp, e["cx"], e["cy"] - 160 * (1 - p), p * fa, 0.85 + 0.15 * p)
    elif k == "card":
        sp = sprite(("card", e["path"], e["w"]), lambda: card_img(e["path"], e["w"], e["r"]))
        p = ease((t - e["t"]) / 0.3)
        if t >= e["t"]:
            put(c, sp, e["cx"], e["cy"] + 140 * (1 - p), p * fa, 0.9 + 0.1 * p)
    elif k == "word":
        if e["col"]:
            sz = e["size"] or WORD_BIG
            sp = sprite(("wd", e["text"], tuple(e["col"]), sz), lambda: neon_soft(fitted(e["text"], F_AMIRI, sz, 900), tuple(e["col"])))
            y = e["y"] or WORD_BIG_Y
        else:
            sz = e["size"] or WORD_SIZE
            sp = sprite(("wd", e["text"], None, sz), lambda: shadowed(fitted(e["text"], F_NASKH, sz, 900), (255, 255, 255), sh=170, blur=9, dy=4))
            y = e["y"] or WORD_Y
        p = ease((t - e["t0"]) / 0.12)
        put(c, sp, e["x"], y + 10 * (1 - p), p * fa, 1.06 - 0.06 * p)
    elif k == "pill":
        y = e["y"] or PILL_Y
        sps = [(sprite(("pill", tx, PILL_SIZE), lambda tx=tx: pill_img(tx, PILL_SIZE)), tt) for tx, tt in e["rows"]]
        for sp, tt in sps:
            if t >= tt:
                q_ = (t - tt) / 0.22
                sc_ = 0.5 + 0.5 * ease(q_) + (0.06 * np.sin((t - tt - 0.22) * 20) * np.exp(-(t - tt - 0.22) * 7) if q_ > 1 else 0)
                put(c, sp, e["x"], y, min(1, q_ * 2) * fa, sc_)
            y += sp.height - 30
    elif k == "pc":
        y = e["y"] or PC_Y; cs = []
        for cd in e["cards"]:
            num, tt = cd[0], cd[1]; st = cd[2] if len(cd) > 2 else None; lb = cd[3] if len(cd) > 3 else None
            sk = 0.0 if st is None or t < st else round(min(1, ease((t - st) / 0.3)), 2)
            cs.append((sprite(("pc", num, PC_SIZE, sk, lb), lambda num=num, sk=sk, lb=lb: pc_img(num, PC_SIZE, sk, lb)), tt))
        if PC_RTL: cs = cs[::-1]   # first card on the right (Arabic reading order)
        gap = 24; tot = sum(sp.width - 40 for sp, _ in cs) + gap * (len(cs) - 1); x = e["x"] - tot / 2
        for sp, tt in cs:
            cw = sp.width - 40
            if t >= tt:
                q_ = (t - tt) / 0.25
                sc_ = 0.4 + 0.6 * ease(q_) + (0.07 * np.sin((t - tt - 0.25) * 18) * np.exp(-(t - tt - 0.25) * 6) if q_ > 1 else 0)
                put(c, sp, x + cw / 2, y, min(1, q_ * 2) * fa, sc_)
            x += cw + gap
    elif k == "bw":
        sz = e["size"] or BW_SIZE; y = e["y"] or BW_Y
        sp = sprite(("bw", e["text"], sz), lambda: shadowed(fitted(e["text"], F_AR, sz, 900), (255, 255, 255), sh=200, blur=14, dy=6))
        q_ = (t - e["t"]) / 0.14
        if q_ >= 0:
            put(c, sp, e["x"], y, min(1, q_ * 2) * fa, 1.35 - 0.35 * ease(q_))
    elif k == "stack":
        y = e["y"] or STACK_Y; sz0 = e["size"] or STACK_SIZE
        q_out = (t - (e["t1"] - 0.3)) / 0.3   # whip-out phase
        for i, wd in enumerate(e["words"]):
            txt, tt = wd[0], wd[1]; colr = tuple(wd[2]) if len(wd) > 2 and wd[2] else tuple(e["col"]); sz = wd[3] if len(wd) > 3 else sz0
            sp = sprite(("stk", txt, colr, sz), lambda txt=txt, colr=colr, sz=sz: shadowed(fitted(txt, F_AR, sz, 900), colr, sh=200, blur=14, dy=6))
            if e.get("pill"):   # rounded brand-colour pill behind each row (Car Box checklists)
                def _pl(sp=sp, pc=tuple(e["pill"])):
                    m = sp.getchannel("A").point(lambda v: 255 if v > 200 else 0); bb = m.getbbox() or (0, 0, sp.width, sp.height)
                    px, py = 34, 16; o = Image.new("RGBA", (bb[2] - bb[0] + 2 * px, bb[3] - bb[1] + 2 * py), (0, 0, 0, 0))
                    ImageDraw.Draw(o).rounded_rectangle((0, 0, o.width - 1, o.height - 1), radius=o.height // 2, fill=pc)
                    o.alpha_composite(sp.crop(bb), (px, py)); return o
                sp = sprite(("stkp", txt, colr, sz, tuple(e["pill"])), _pl)
            if t >= tt:
                p = (t - tt) / 0.28; pe = ease(p)
                if p < 1:
                    bl = int(round((1 - pe) * 5)) * 3
                    if bl: sp = sprite(("stkb", txt, colr, sz, bl), lambda sp=sp, bl=bl: sp.filter(ImageFilter.GaussianBlur(bl)))
                xx = e["x"] - sp.width / 2 + 40 + 90 * (1 - pe); yy = y + sp.height / 2
                a_ = min(1, p * 1.6) * fa; sc_ = 1.0
                if q_out > 0:
                    sc_ = 1 + 0.9 * q_out ** 2; a_ *= max(0, 1 - q_out ** 1.5)
                    xx = W / 2 + (xx - W / 2) * sc_; yy = H / 2 + (yy - H / 2) * sc_
                put(c, sp, xx, yy, a_, sc_)
            y += sz * e["gap"] + 10
    elif k == "tile":
        if t >= e["t"]:
            sp = sprite(("tile", e["path"], e["w"], tuple(e["bg"])), lambda: tile_img(e["path"], e["w"], e["bg"]))
            q_ = (t - e["t"]) / 0.4
            sc_ = 0.2 + 0.8 * ease(q_) + (0.14 * np.sin(min(q_, 1) * np.pi) if q_ < 1 else 0)
            ph = ((t - e["t"] - 0.4) % 1.4) / 0.22 if q_ >= 1 else 9
            sq = 0.08 * np.sin(ph * np.pi) if ph < 1 else 0
            sp2 = sp.resize((sp.width, max(1, int(sp.height * (1 - sq)))), Image.BILINEAR) if sq else sp
            put(c, sp2, e["cx"], e["cy"] + 8 * np.sin((t - e["t"]) * 2.4), min(1, q_ * 2.5) * fa, sc_)
    elif k == "shatter":
        y = e["y"] or SHATTER_Y; sz = e["size"] or SHATTER_SIZE
        gsp = sprite(("gold", e["text"], sz), lambda: goldtxt(e["text"], sz))
        pw, ph_ = min(980, gsp.width + 60), gsp.height + 40
        if t >= e["t"]:
            q_ = (t - e["t"]) / 0.35; sw = (t - e["t"] - 0.35) / 0.7
            sp = sweep(gsp, sw) if 0 < sw < 1 else gsp
            put(c, sp, W / 2, y, min(1, q_ * 2) * fa, 1.25 - 0.25 * ease(q_))
        if e["glass"]:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d_ = ImageDraw.Draw(ov); x0, y0 = W / 2 - pw / 2, y - ph_ / 2
            if t < e["t"]:   # intact frosted panel, cracks appear in the last 0.25 s
                p_in = ease((t - e["t0"]) / 0.3)
                d_.rounded_rectangle((x0, y0, x0 + pw, y0 + ph_), 40, fill=(235, 240, 250, int(120 * p_in * fa)), outline=(255, 255, 255, int(220 * p_in * fa)), width=4)
                kc = (t - (e["t"] - 0.25)) / 0.25
                if kc > 0:
                    for s_ in shards((e["text"], 0), pw, ph_)[::2]:
                        a_, b_ = s_["poly"][0], s_["poly"][1]
                        d_.line([(x0 + a_[0], y0 + a_[1]), (x0 + a_[0] + (b_[0] - a_[0]) * kc, y0 + a_[1] + (b_[1] - a_[1]) * kc)], fill=(255, 255, 255, 230), width=3)
                ov.putalpha(Image.fromarray(np.minimum(np.asarray(ov.split()[3]), np.asarray(_panel_clip(pw, ph_, x0, y0)))))
            else:
                dt = t - e["t"]
                if dt < 0.6:
                    al = int(210 * (1 - dt / 0.6) * fa)
                    for s_ in shards((e["text"], 0), pw, ph_):
                        gx, gy = s_["c"]; ox, oy = s_["v"][0] * dt, s_["v"][1] * dt + 900 * dt * dt
                        ca, sa = np.cos(s_["rot"] * dt), np.sin(s_["rot"] * dt); sc2 = 1 - 0.4 * dt
                        poly = [(x0 + gx + ox + ((px - gx) * ca - (py - gy) * sa) * sc2, y0 + gy + oy + ((px - gx) * sa + (py - gy) * ca) * sc2) for px, py in s_["poly"]]
                        tone = int(225 + 30 * s_["sh"])
                        d_.polygon(poly, fill=(tone, tone, 255, int(al * 0.6)), outline=(255, 255, 255, al))
            c.alpha_composite(ov)
    elif k == "emo":
        sz = e["size"] or EMO_SIZE; y = e["y"] or EMO_Y; colr = tuple(e["col"]) if e["col"] else EMO_COL
        dt = t - e["t"]
        if dt >= 0:
            n = max(0, 3 - int(dt / 0.09)) if e["stretch"] else 0
            txt = kashida(e["text"], n)
            sp = sprite(("emo", txt, sz, colr), lambda: outlined(fitted(txt, F_BIG_AR, sz, 900), (colr, EMO_OL), stroke=9))
            q_ = dt / 0.28
            sc_ = 0.5 + 0.5 * ease(q_) + (0.08 * np.sin((dt - 0.28) * 16) * np.exp(-(dt - 0.28) * 7) if q_ > 1 else 0)
            put(c, sp, W / 2, y, min(1, q_ * 2.5) * fa, sc_)
            if e["icon"]:
                isp = sprite(("emoi", e["icon"], int(sz * 1.25)), lambda: emoji_img(e["icon"], int(sz * 1.25)))
                di = dt - 0.12
                if di >= 0:
                    qi = di / 0.35; si = 0.2 + 0.8 * ease(qi) + (0.18 * np.sin(min(qi, 1) * np.pi) if qi < 1 else 0)
                    put(c, isp, W / 2, y - sz * 1.15 + 8 * np.sin(di * 3.2), min(1, qi * 3) * fa, si)
    elif k == "frost":
        a_ = fa * min(1, (t - e["t0"]) / 0.35)
        fr = _CARDS.get("_frost")
        if fr is None:
            rng = np.random.default_rng(7); m_ = Image.new("L", (W, H), 0); d_ = ImageDraw.Draw(m_)
            yy, xx = np.mgrid[0:H, 0:W]
            vig = np.clip(1 - np.minimum(xx, W - 1 - xx) / 150.0, 0, 1) ** 1.6 * 230
            noise = rng.random((H // 8, W // 8)); noise = np.asarray(Image.fromarray((noise * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255
            side = Image.fromarray((vig * (0.55 + 0.45 * noise)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
            top = Image.new("L", (W, H), 0); dt_ = ImageDraw.Draw(top); dt_.rectangle((0, 0, W, 14), fill=235)
            x = 0
            while x < W:
                wv = rng.uniform(26, 58); ln = rng.uniform(30, 120) * (1.6 if rng.random() < 0.25 else 1)
                dt_.polygon([(x, 10), (x + wv, 10), (x + wv * rng.uniform(0.35, 0.65), 10 + ln)], fill=int(rng.uniform(205, 245))); x += wv * rng.uniform(0.7, 1.0)
            top = top.filter(ImageFilter.GaussianBlur(1.2))
            fr = (side, top); _CARDS["_frost"] = fr
        side, top = fr
        if e["sides"]:
            ov = Image.new("RGBA", (W, H), (232, 244, 255, 255)); ov.putalpha(side.point(lambda v: int(v * a_))); c.alpha_composite(ov)
        if e["top"]:
            drop = int(-120 * (1 - ease(min(1, (t - e["t0"]) / 0.45))))
            tl = Image.new("L", (W, H), 0); tl.paste(top, (0, drop))
            ov = Image.new("RGBA", (W, H), (240, 250, 255, 255)); ov.putalpha(tl.point(lambda v: int(v * a_)))
            sh = Image.new("RGBA", (W, H), (60, 110, 160, 255)); sh.putalpha(tl.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.35 * a_)))
            c.alpha_composite(sh, (0, 6)); c.alpha_composite(ov)
    elif k == "ice":
        dt = t - e["t"]
        if dt >= 0:
            def mk():
                m = fitted(e["text"], F_BIG_AR, e["size"], 820); tw, th = m.size
                bw_, bh_ = tw + 90, th + 40
                blk = Image.new("RGBA", (bw_ + 40, bh_ + 40), (0, 0, 0, 0)); gm = Image.new("L", (bw_, bh_), 0)
                ImageDraw.Draw(gm).rounded_rectangle((0, 0, bw_ - 1, bh_ - 1), radius=34, fill=255)
                gy = np.linspace(0, 1, bh_)[:, None] * np.ones((1, bw_))
                rgb = np.stack([150 + 60 * (1 - gy), 195 + 45 * (1 - gy), 235 + 20 * (1 - gy)], -1).astype(np.uint8)
                g = Image.fromarray(rgb, "RGB").convert("RGBA"); g.putalpha(gm.point(lambda v: v * 215 // 255))
                hl_ = Image.new("L", (bw_, bh_), 0); ImageDraw.Draw(hl_).rounded_rectangle((14, 8, bw_ - 14, bh_ * 0.42), radius=26, fill=110)
                g.alpha_composite(Image.merge("RGBA", (Image.new("L", (bw_, bh_), 255),) * 3 + (Image.composite(hl_, Image.new("L", (bw_, bh_), 0), gm).filter(ImageFilter.GaussianBlur(4)),)))
                rim = gm.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(5))
                g.alpha_composite(Image.merge("RGBA", (Image.new("L", (bw_, bh_), 255),) * 3 + (rim,)))
                shd = Image.new("RGBA", blk.size, (20, 50, 90, 0)); shd.putalpha(Image.new("L", blk.size, 0)); sm = Image.new("L", blk.size, 0); sm.paste(gm, (20, 30))
                shd.putalpha(sm.filter(ImageFilter.GaussianBlur(12)).point(lambda v: v * 120 // 255)); blk.alpha_composite(shd)
                blk.alpha_composite(g, (20, 20))
                txt = outlined(m, ((255, 255, 255), (40, 95, 160)), stroke=7)
                blk.alpha_composite(txt, ((blk.width - txt.width) // 2, (blk.height - txt.height) // 2 + 4))
                return blk
            sp = sprite(("ice", e["text"], e["size"]), mk)
            q_ = dt / 0.3; sc_ = 0.6 + 0.4 * ease(q_) + (0.06 * np.sin((dt - 0.3) * 18) * np.exp(-(dt - 0.3) * 8) if q_ > 1 else 0)
            put(c, sp, W / 2, e["y"], min(1, q_ * 2.5) * fa, sc_)
            if e["top"]:
                tsp = sprite(("icet", e["top"]), lambda: shadowed(fitted(e["top"], F_BIG_AR, 70, 700), (255, 255, 255)))
                put(c, tsp, W / 2, e["y"] - sp.height / 2 - 20, min(1, q_ * 2.5) * fa)
    elif k == "thermo":
        dt = t - e["t"]
        if dt >= 0:
            h_ = e["h"]; tw_ = int(h_ * 0.2); bulb = int(h_ * 0.34); cx, cy = e["cx"], e["cy"]
            q_ = dt / 0.3; sc_ = 0.3 + 0.7 * ease(q_) + (0.1 * np.sin((dt - 0.3) * 14) * np.exp(-(dt - 0.3) * 6) if q_ > 1 else 0)
            p_ = ease(min(1, max(0, dt - 0.25) / e["dur"])); val = e["frm"] + (e["to"] - e["frm"]) * p_
            lv = np.clip((val + 20) / 60, 0.04, 1)   # tube range -20…40
            cw, ch = tw_ + 60, h_ + bulb + 40; sp = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); d_ = ImageDraw.Draw(sp)
            x0 = (cw - tw_) // 2; by = ch - bulb // 2 - 20
            sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
            ds.rounded_rectangle((x0 - 6, 14, x0 + tw_ + 6, by), radius=tw_, fill=(0, 30, 60, 110)); ds.ellipse((cw / 2 - bulb / 2 - 6, by - bulb / 2 + 6, cw / 2 + bulb / 2 + 6, by + bulb / 2 + 12), fill=(0, 30, 60, 110))
            sp.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
            d_.rounded_rectangle((x0 - 6, 8, x0 + tw_ + 6, by), radius=tw_, fill=(255, 255, 255, 255)); d_.ellipse((cw / 2 - bulb / 2 - 6, by - bulb / 2 - 6, cw / 2 + bulb / 2 + 6, by + bulb / 2 + 6), fill=(255, 255, 255, 255))
            mc = (110, 200, 245) if val <= 5 else (240, 70, 50)
            top_y = by - (by - 30) * lv
            d_.rounded_rectangle((x0 + 7, top_y, x0 + tw_ - 7, by), radius=tw_ // 2, fill=mc + (255,)); d_.ellipse((cw / 2 - bulb / 2 + 8, by - bulb / 2 + 8, cw / 2 + bulb / 2 - 8, by + bulb / 2 - 8), fill=mc + (255,))
            for j in range(1, 6):
                yy_ = 30 + (by - 40) * j / 6; d_.line((x0 + tw_ + 10, yy_, x0 + tw_ + 22, yy_), fill=(255, 255, 255, 230), width=4)
            put(c, sp, cx, cy, min(1, q_ * 2.5) * fa, sc_)
            if dt > 0.25:
                lab = f"{int(round(val))}°"
                lsp = outlined(fitted(lab, F_NUM, int(h_ * 0.36), 400), ((255, 255, 255), (30, 70, 120)), stroke=7)
                lx = cx + cw * sc_ / 2 + lsp.width / 2 + 6
                if lx + lsp.width / 2 > W - 20:
                    lx = cx - cw * sc_ / 2 - lsp.width / 2 - 6
                put(c, lsp, lx, cy - ch * 0.3, min(1, (dt - 0.25) * 4) * fa)
            if e["snow"]:
                fl = sprite(("thfl", int(h_ * 0.26)), lambda: emoji_img("❄️", int(h_ * 0.26)))
                for j, (ox, oy, ph) in enumerate([(-0.9, -0.35, 0), (-1.05, 0.15, 1.7), (-0.7, 0.5, 3.1)]):
                    dj = dt - 0.15 - j * 0.08
                    if dj > 0:
                        put(c, fl.rotate(np.degrees(np.sin(dj * 1.5 + ph)) * 0.4, resample=Image.BICUBIC), cx + ox * h_ * 0.55, cy + oy * h_ * 0.6 + 6 * np.sin(dj * 2.6 + ph), min(1, dj * 4) * fa, 0.6 + 0.4 * ease(min(1, dj / 0.3)))
            if e["warm"]:
                dw = dt - 0.25 - e["dur"] * 0.6
                if dw > 0:
                    wd = sprite(("thw", int(h_ * 0.3)), lambda: emoji_img("🔥", int(h_ * 0.3)))
                    put(c, wd, cx + cw / 2 + 60, cy + h_ * 0.3 + 5 * np.sin(dw * 3), min(1, dw * 4) * fa, 0.4 + 0.6 * ease(min(1, dw / 0.35)))
    elif k == "swatch":
        n_ = len(e["items"]); w_ = e["w"]; tot = n_ * w_ + (n_ - 1) * e["gap"]; xs = [W / 2 + tot / 2 - w_ / 2 - i * (w_ + e["gap"]) for i in range(n_)]
        for i, (colr, ti) in enumerate(e["items"]):
            dj = t - ti
            if dj < 0:
                continue
            sp = sprite(("sw", tuple(colr), w_, e["shape"]), lambda colr=colr: _tee(tuple(colr), w_, e["shape"]))
            q_ = dj / 0.25; sc_ = 0.3 + 0.7 * ease(q_) + (0.12 * np.sin((dj - 0.25) * 16) * np.exp(-(dj - 0.25) * 7) if q_ > 1 else 0)
            put(c, sp, xs[i], e["cy"] - 30 * (1 - ease(min(1, q_))), min(1, q_ * 3) * fa, sc_)
        if e["hi"] and t >= e["hi"][1]:
            i, th = e["hi"]; dh = t - th; q_ = ease(min(1, dh / 0.35)); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d_ = ImageDraw.Draw(ov)
            rx, ry = w_ * 0.42 * (0.5 + 0.5 * q_), w_ * 0.56 * (0.5 + 0.5 * q_)
            d_.ellipse((xs[i] - rx, e["cy"] - w_ * 0.38 - ry * 0.35, xs[i] + rx, e["cy"] - w_ * 0.38 + ry * 0.35), outline=(245, 120, 30, int(255 * fa * q_)), width=8)
            c.alpha_composite(ov)
    elif k == "level":
        dt = t - e["t"]
        if dt >= 0:
            def mk():
                ff = heavy(e["font"]) if e["font"] else (F_BIG_AR if any("\u0600" <= ch <= "\u06ff" for ch in e["text"]) else (lambda s: font("BebasNeue.ttf", s)))
                lines = e["text"].split("\n"); ms = [fitted(l, ff, 92, 700) for l in lines]
                tw = max(m.width for m in ms); th = sum(m.height for m in ms) - 10 * (len(ms) - 1)
                bw_, bh_ = tw + 80, th + 40; out = Image.new("RGBA", (bw_ + 30, bh_ + 150), (0, 0, 0, 0))
                gm = Image.new("L", (bw_, bh_), 0); ImageDraw.Draw(gm).rounded_rectangle((0, 0, bw_ - 1, bh_ - 1), radius=30, fill=255)
                sm = Image.new("L", out.size, 0); sm.paste(gm, (15, 70)); shd = Image.new("RGBA", out.size, (0, 0, 0, 255)); shd.putalpha(sm.filter(ImageFilter.GaussianBlur(12)).point(lambda v: v * 140 // 255)); out.alpha_composite(shd, (0, 6))
                g = Image.new("RGBA", (bw_, bh_), (40, 34, 30, 0)); g.putalpha(gm.point(lambda v: v * 200 // 255)); out.alpha_composite(g, (15, 60))
                rim = Image.new("RGBA", (bw_, bh_), tuple(e["edge"]) + (0,)); rm = Image.new("L", (bw_, bh_), 0); ImageDraw.Draw(rm).rounded_rectangle((0, 0, bw_ - 1, bh_ - 1), radius=30, outline=255, width=5); rim.putalpha(rm); out.alpha_composite(rim, (15, 60))
                yy_ = 60 + 22
                for m in ms:
                    tx = outlined(m, (tuple(e["col"]), (60, 30, 5)), stroke=4); out.alpha_composite(tx, ((out.width - tx.width) // 2, yy_ - 8)); yy_ += m.height - 10
                if e["num"]:
                    nm = shadowed(fitted(e["num"], F_NUM, 46, 200), (255, 255, 255)); out.alpha_composite(nm, ((out.width - nm.width) // 2, 4))
                return out
            sp = sprite(("lvl", e["text"], e["num"]), mk)
            q_ = dt / 0.3; sc_ = 0.6 + 0.4 * ease(q_) + (0.05 * np.sin((dt - 0.3) * 18) * np.exp(-(dt - 0.3) * 8) if q_ > 1 else 0)
            put(c, sp, W / 2, e["y"], min(1, q_ * 2.5) * fa, sc_)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d_ = ImageDraw.Draw(ov); dw_, gp = 70, 16; tot = e["of"] * dw_ + (e["of"] - 1) * gp
            by = e["y"] + sp.height * sc_ / 2 - 30
            for j in range(e["of"]):
                x_ = W / 2 + tot / 2 - dw_ - j * (dw_ + gp); on = j < e["n"] and dt > 0.3 + 0.12 * j
                d_.rounded_rectangle((x_, by, x_ + dw_, by + 16), radius=8, fill=(tuple(e["col"]) if on else (255, 255, 255)) + (int((255 if on else 110) * fa * min(1, q_ * 2)),))
            c.alpha_composite(ov)
    elif k == "snow":
        rng = np.random.default_rng(21); a_ = fa * min(1, (t - e["t0"]) / 0.4)
        far = Image.new("RGBA", (W, H), (0, 0, 0, 0)); near = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        df, dn = ImageDraw.Draw(far), ImageDraw.Draw(near)
        for i in range(e["n"]):
            z = rng.uniform(0.3, 1.0); x0_, y0_ = rng.uniform(0, W), rng.uniform(0, H); ph_ = rng.uniform(0, 6.3)
            sp_ = 90 + 260 * z; y = (y0_ + t * sp_) % (H + 40) - 20; x = (x0_ + t * e["wind"] * z + 25 * np.sin(t * 1.3 + ph_)) % W
            r = (2 + 7 * z * z) * e["size"]; al = int((120 + 120 * z) * a_)
            (dn if z > 0.75 else df).ellipse((x - r, y - r, x + r, y + r), fill=tuple(e["col"]) + (al,))
        c.alpha_composite(far.filter(ImageFilter.GaussianBlur(0.8))); c.alpha_composite(near.filter(ImageFilter.GaussianBlur(2.2)))
    elif k == "mark":
        dt = t - e["t"]
        if dt >= 0:
            q_ = ease(min(1, dt / 0.45)); n_ = 64; ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d_ = ImageDraw.Draw(ov)
            rng = np.random.default_rng(int(e["cx"]))
            pts = []
            for i in range(int(n_ * 1.12 * q_) + 1):
                a = -np.pi * 0.6 + 2 * np.pi * i / n_; wob = 1 + 0.05 * np.sin(i * 0.7) + (0.08 * i / n_)
                pts.append((e["cx"] + e["rx"] * wob * np.cos(a), e["cy"] + e["ry"] * wob * np.sin(a)))
            if len(pts) > 1: d_.line(pts, fill=tuple(e["col"]) + (int(255 * fa),), width=e["width"], joint="curve")
            c.alpha_composite(ov)
    elif k == "ring":
        dt = t - e["t"]
        if dt >= 0:
            q_ = ease(min(1, dt / e["dur"])); v = e["frm"] + (e["to"] - e["frm"]) * q_
            R = e["r"]; ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d_ = ImageDraw.Draw(ov); cx, cy = e["cx"], e["cy"]
            sc0 = min(1, dt / 0.25)
            d_.ellipse((cx - R, cy - R, cx + R, cy + R), outline=tuple(e["col"]) + (int(70 * fa * sc0),), width=14)
            d_.arc((cx - R, cy - R, cx + R, cy + R), -90, -90 + 360 * v / 100, fill=tuple(e["col"]) + (int(255 * fa * sc0),), width=16)
            gl = ov.filter(ImageFilter.GaussianBlur(10)); c.alpha_composite(gl); c.alpha_composite(ov)
            txt = f"{int(round(v))}{e['suffix']}"
            sp = sprite(("ring", txt, R), lambda: shadowed(fitted(txt, F_NUM, int(R * 0.75), int(R * 1.7)), tuple(e["col"]), sh=150, blur=10, dy=6))
            put(c, sp, cx, cy, fa * sc0, 0.6 + 0.4 * ease(dt / 0.25) + (0.12 * np.sin((dt - e["dur"]) * 16) * np.exp(-(dt - e["dur"]) * 6) if dt > e["dur"] else 0))
            if e["confetti"] and dt > e["dur"]:
                dc = dt - e["dur"]; rng = np.random.default_rng(5); cf = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(cf)
                for i in range(46):
                    ang = rng.uniform(0, 2 * np.pi); sp_ = rng.uniform(500, 1300); sz = rng.uniform(9, 22)
                    x = cx + np.cos(ang) * sp_ * dc; y = cy + np.sin(ang) * sp_ * dc + 900 * dc * dc
                    a_ = int(255 * fa * max(0, 1 - dc / 1.4)); colc = tuple(e["conf_col"]) if i % 3 else (255, 255, 255)
                    dd.ellipse((x - sz, y - sz * 0.7, x + sz, y + sz * 0.7), fill=colc + (a_,))
                c.alpha_composite(cf)
    elif k == "tiles":
        n_ = len(e["items"]) + (1 if e["num"] else 0); cols = e["cols"]; sz = e["size"]; gap = int(sz * 0.14)
        cells = list(e["items"]);
        if e["num"]: cells.insert(n_ // 2, "__num__")
        rows = (len(cells) + cols - 1) // cols; tw = cols * sz + (cols - 1) * gap; th = rows * sz + (rows - 1) * gap
        dl, x_, g_ = [], 0.0, 0.09
        for _ in cells: dl.append(x_); x_ += g_; g_ *= 0.85
        for i, cell in enumerate(cells):
            dt = t - e["t"] - dl[i]
            if dt < 0: continue
            r_, c_ = divmod(i, cols); cx_ = W / 2 + tw / 2 - sz / 2 - c_ * (sz + gap); cy_ = e["y"] - th / 2 + sz / 2 + r_ * (sz + gap)
            if cell == "__num__":
                q = ease((t - e["t"] - dl[i]) / 0.8); v = int(round(e["num"][0] + (e["num"][1] - e["num"][0]) * q))
                sp = sprite(("tlN", v, sz), lambda: _tile(str(v), "", sz, tuple(e["accent"]), (255, 255, 255)))
            else:
                ic, lb = cell[0], cell[1] if len(cell) > 1 else ""
                sp = sprite(("tl", ic, lb, sz, tuple(e["bg"])), lambda: _tile(ic, lb, sz, tuple(e["bg"]), tuple(e["ink"])))
            put(c, sp, cx_, cy_ + 20 * (1 - ease(dt / 0.25)), min(1, dt / 0.15) * fa, 0.8 + 0.2 * ease(dt / 0.25))
    elif k == "comment":
        dt = t - e["t"]
        if dt >= 0:
            y0 = e["y"]
            if e["logo"]:
                lg = sprite(("cml", e["logo"]), lambda: _round_img(e["logo"], 380)); put(c, lg, W / 2, y0 - 230 - lg.height / 2 - 40 * (1 - ease(dt / 0.3)), min(1, dt / 0.2) * fa)
            tm = sprite(("cmt", e["top"]), lambda: fitted(e["top"], heavy("tajawal"), 84, 900)); ts_ = Image.new("RGBA", tm.size, tuple(e["ink"]) + (255,)); ts_.putalpha(tm)
            put(c, ts_, W / 2, y0 - 150, min(1, (dt - 0.1) / 0.2) * fa if dt > 0.1 else 0)
            if dt > 0.3:
                pq = ease((dt - 0.3) / 0.3); pl = sprite(("cmp", e["word"]), lambda: _wordpill("«" + e["word"] + "»", tuple(e["ink"])))
                put(c, pl, W / 2, y0, min(1, (dt - 0.3) / 0.15) * fa, 1.25 - 0.25 * pq)
            if dt > 0.55:
                sm = sprite(("cms", e["sub"]), lambda: fitted(e["sub"], heavy("tajawal"), 56, 900)); ss_ = Image.new("RGBA", sm.size, tuple(e["ink"]) + (230,)); ss_.putalpha(sm)
                put(c, ss_, W / 2, y0 + 140, min(1, (dt - 0.55) / 0.2) * fa)
            for j, (ic, lb) in enumerate((("↗", "شارك"), ("+", "تابعنا"), ("★", "احفظ"))):
                d0 = 0.85 + j * 0.12 * (0.8 ** j)
                if dt > d0:
                    b = sprite(("cmb", ic, lb), lambda ic=ic, lb=lb: _tile(ic, lb, 150, (255, 252, 246), tuple(e["accent"])))
                    put(c, b, W / 2 + 190 - j * 190, y0 + 360, min(1, (dt - d0) / 0.12) * fa, 0.7 + 0.3 * ease((dt - d0) / 0.22))
    elif k == "search":
        dt = t - e["t"]
        if dt >= 0:
            bw_ = int(820 * ease(dt / 0.35)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d_ = ImageDraw.Draw(lay)
            fg = (255, 255, 255) if e["dark"] else (25, 25, 30); bgc = (22, 22, 28) if e["dark"] else (255, 255, 255)
            if e["label"] and t >= e["label"][1]:
                lm = sprite(("srl", e["label"][0]), lambda: fitted(e["label"][0], heavy("tajawal"), 64, 900)); ls_ = Image.new("RGBA", lm.size, (30, 26, 22, 255) if not e["dark"] else (255, 255, 255, 255)); ls_.putalpha(lm)
                put(c, ls_, W / 2, e["y"] - 140, min(1, (t - e["label"][1]) / 0.2) * fa)
            if bw_ > 40:
                x0, x1, y0, y1 = W / 2 - bw_ / 2, W / 2 + bw_ / 2, e["y"] - 58, e["y"] + 58
                d_.rounded_rectangle((x0 - 6, y0 - 6, x1 + 6, y1 + 6), 64, fill=(37, 244, 238, int(255 * fa)))
                d_.rounded_rectangle((x0 + 6, y0 + 6, x1 + 12, y1 + 12), 64, fill=(254, 44, 85, int(255 * fa)))
                d_.rounded_rectangle((x0, y0, x1, y1), 58, fill=bgc + (int(255 * fa),))
                d_.ellipse((x1 - 96, e["y"] - 24, x1 - 52, e["y"] + 20), outline=fg + (int(220 * fa),), width=6); d_.line((x1 - 58, e["y"] + 14, x1 - 40, e["y"] + 32), fill=fg + (int(220 * fa),), width=7)
                c.alpha_composite(lay)
                if dt > 0.4:
                    n_ = len(e["text"]); k_ = min(n_, int((dt - 0.4) * 14) + 1); shown = e["text"][:k_]
                    m = sprite(("srt", shown), lambda: fitted(shown, heavy("tajawal"), 60, 640)); sp = Image.new("RGBA", m.size, fg + (255,)); sp.putalpha(m)
                    put(c, sp, W / 2 + 20, e["y"], fa)
                    if int(t * 2.5) % 2 == 0:
                        cl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); xc = W / 2 + 20 - m.width / 2 + 30
                        ImageDraw.Draw(cl).line((xc, e["y"] - 32, xc, e["y"] + 32), fill=fg + (int(255 * fa),), width=5); c.alpha_composite(cl)
    elif k == "link":
        dt = t - e["t"]
        if dt >= 0:
            hb = sprite(("lkh", e["hub"], e["w"], tuple(e["accent"])), lambda: _hub(e["hub"], e["w"], e["card"], e["accent"]))
            n_ = len(e["items"]); hy = e["y"]; y0_ = hy + hb.height / 2 - 42; y1_ = hy + e["drop"]
            on = [sprite(("lk1", it[0], tuple(e["accent"])), lambda it=it: _linkpill(it[0], e["accent"], e["ink"], e["accent"])) for it in e["items"]]
            gap = 0 if n_ < 2 else max(-20, min(30, (940 - sum(p_.width for p_ in on)) / (n_ - 1)))
            tot = sum(p_.width for p_ in on) + gap * (n_ - 1); xr = e["cx"] + tot / 2; xs = []
            for p_ in on: xs.append(xr - p_.width / 2); xr -= p_.width + gap
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d_ = ImageDraw.Draw(lay); tips = []
            for it, x_ in zip(e["items"], xs):
                q = ease((t - it[1] + 0.12) / 0.4)          # line leaves a touch early so it lands with the word
                if q <= 0: tips.append(0); continue
                pts = [(e["cx"] + (x_ - e["cx"]) * (3 * v * v - 2 * v ** 3), y0_ + (y1_ - y0_ - 40) * v) for v in np.linspace(0, q, 28)]
                d_.line(pts, fill=(0, 0, 0, int(110 * fa)), width=16, joint="curve"); d_.line(pts, fill=tuple(e["accent"]) + (int(255 * fa),), width=8, joint="curve"); tips.append(q)
                if q < 1: d_.ellipse((pts[-1][0] - 11, pts[-1][1] - 11, pts[-1][0] + 11, pts[-1][1] + 11), fill=(255, 255, 255, int(255 * fa)))
            c.alpha_composite(lay)
            for it, x_, p_ in zip(e["items"], xs, on):
                d2 = t - it[1] - 0.08
                if d2 <= 0: continue
                off = sprite(("lk0", it[0]), lambda it=it: _linkpill(it[0], (24, 32, 36), (235, 235, 235), e["accent"]))
                lit = d2 > 0.16; put(c, p_ if lit else off, x_, y1_, min(1, d2 / 0.1) * fa, (1 + 0.12 * (1 - ease((d2 - 0.16) / 0.25))) if lit else 0.8 + 0.2 * ease(d2 / 0.16))
            put(c, hb, e["cx"], hy + 30 * (1 - ease(dt / 0.3)), min(1, dt / 0.15) * fa, 0.75 + 0.25 * ease(dt / 0.3))
            if e["done"] and t > e["done"]:
                d3 = t - e["done"]; put(c, sprite(("lkc",), _check), e["cx"] - hb.width / 2 + 44, hy - hb.height / 2 + 44, min(1, d3 / 0.08) * fa, 1.5 - 0.5 * ease(d3 / 0.25))
    elif k == "site":
        dt = t - e["t"]
        if dt >= 0:
            w_, h_ = e["w"], e["h"]; im = sprite(("st", e["img"]), lambda: Image.open(e["img"]).convert("RGB"))
            q = 0.0
            if e["box"] and e["tz"] is not None:
                q = ease((t - e["tz"]) / 0.55)
                if e["tout"]: q *= 1 - ease((t - e["tout"]) / 0.45)
            iw, ih = im.size; ar = h_ / w_; vw0 = min(iw, ih / ar); vx0, vy0 = (iw - vw0) / 2, 0.0          # wide view = full width from the top
            vx, vy, vw = vx0, vy0, vw0
            if e["box"]:
                bx0, by0, bx1, by1 = e["box"][0] * iw, e["box"][1] * ih, e["box"][2] * iw, e["box"][3] * ih
                tw = vw0 / e["zoom"] if e["zoom"] else min(vw0, max((bx1 - bx0) * 1.35, (by1 - by0) * 1.5 / ar))
                tx, ty = min(max((bx0 + bx1 - tw) / 2, 0), iw - tw), min(max((by0 + by1 - tw * ar) / 2, 0), max(0, ih - tw * ar))
                vw = vw0 * (tw / vw0) ** q; u = (vw0 - vw) / (vw0 - tw) if vw0 > tw else q; vx, vy = vx0 + (tx - vx0) * u, vy0 + (ty - vy0) * u
            view = im.resize((w_, h_), Image.BICUBIC, box=(vx, vy, vx + vw, vy + vw * ar)).convert("RGBA")
            bar = 74 if e["url"] else 0; win = Image.new("RGBA", (w_, h_ + bar), (20, 26, 30, 255)); win.paste(view, (0, bar))
            if bar:
                d_ = ImageDraw.Draw(win)
                for j, cc in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))): d_.ellipse((26 + j * 34, 27, 46 + j * 34, 47), fill=cc)
                d_.rounded_rectangle((140, 14, w_ - 26, 60), 23, fill=(40, 48, 54)); m = sprite(("stu", e["url"]), lambda: fitted(e["url"], heavy("tajawal"), 32, w_ - 260))
                tx_ = Image.new("RGBA", m.size, (225, 230, 232, 255)); tx_.putalpha(m); yy_ = 37 - m.height // 2
                win.alpha_composite(tx_.crop((0, max(0, -yy_), m.width, m.height)), (int((w_ + 114) / 2 - m.width / 2), max(0, yy_)))
            if e["box"] and q > 0.35:
                k_ = w_ / vw; r_ = ((bx0 - vx) * k_ - 10, (by0 - vy) * k_ - 10 + bar, (bx1 - vx) * k_ + 10, (by1 - vy) * k_ + 10 + bar); al = min(1, (q - 0.35) / 0.4)
                g_ = Image.new("RGBA", win.size, (0, 0, 0, 0)); ImageDraw.Draw(g_).rounded_rectangle(r_, 24, outline=tuple(e["accent"]) + (int(255 * al),), width=16); g_ = g_.filter(ImageFilter.GaussianBlur(12))
                ImageDraw.Draw(g_).rounded_rectangle(r_, 24, outline=tuple(e["accent"]) + (int(255 * al),), width=8); g_.paste((0, 0, 0, 0), (0, 0, w_, bar)) if bar else None; win.alpha_composite(g_)
            mk = sprite(("stm", win.size), lambda: _rmask(win.size, 34)); fr = Image.new("RGBA", (win.width + 100, win.height + 100), (0, 0, 0, 0))
            fr.alpha_composite(sprite(("sts", win.size), lambda: _winshadow(win.size))); win.putalpha(mk); fr.alpha_composite(win, (50, 50))
            ImageDraw.Draw(fr).rounded_rectangle((50, 50, 49 + win.width, 49 + win.height), 34, outline=tuple(e["accent"]) + (255,), width=5)
            put(c, fr, e["cx"], e["y"] + 90 * (1 - ease(dt / 0.4)), min(1, dt / 0.2) * fa, 0.88 + 0.12 * ease(dt / 0.4))
    elif k == "cardwall":
        dt = t - e["t0"]; a_ = max(0, min(1, dt / 0.25, (e["t1"] - t) / 0.25))
        cards = sprite(("cw", tuple(e["imgs"]), e["w"]), lambda: [_round_img(p_, e["w"]) for p_ in e["imgs"]])
        big = Image.new("RGBA", (int(W * 2.2), int(H * 1.6)), tuple(e["bg"]) + (255,)); cw_ = e["w"]; ch_ = max(cd.height for cd in cards)
        off = (dt * e["speed"]) % (ch_ + 40); idx = 0
        for col in range(int(big.width / (cw_ + 40)) + 1):
            for row in range(-1, int(big.height / (ch_ + 40)) + 2):
                cd = cards[idx % len(cards)]; idx += 1
                yy_ = int(row * (ch_ + 40) + (off if col % 2 else -off) + (col % 2) * ch_ / 2)
                big.alpha_composite(cd, (col * (cw_ + 40), max(-cd.height, min(big.height - 1, yy_))) if 0 <= yy_ < big.height else (col * (cw_ + 40), yy_ % big.height))
        big = big.rotate(e["tilt"], resample=Image.BILINEAR, expand=False, fillcolor=tuple(e["bg"]) + (255,))
        lay = big.crop(((big.width - W) // 2, (big.height - H) // 2, (big.width - W) // 2 + W, (big.height - H) // 2 + H))
        if a_ < 1: lay.putalpha(int(255 * a_))
        c.alpha_composite(lay)
    elif k == "paper":
        dt = t - e["t0"]; a_ = max(0, min(1, dt / 0.25, (e["t1"] - t) / 0.25))
        lay = sprite(("paper", tuple(e["bg"]), tuple(e["line"])), lambda: _paper(tuple(e["bg"]), tuple(e["line"])))
        if a_ < 1: lay = lay.copy(); lay.putalpha(int(255 * a_))
        c.alpha_composite(lay)
    elif k == "typer":
        dt = t - e["t"]
        if e["label"] and t >= e["label"][1]:
            lm = sprite(("tyl", e["label"][0]), lambda: fitted(e["label"][0], heavy("tajawal"), 44, 900)); la = min(1, (t - e["label"][1]) / 0.2) * fa
            lsp = Image.new("RGBA", lm.size, (120, 125, 145, 255)); lsp.putalpha(lm)
            put(c, lsp, (e["x"] - lm.width / 2) if e["x"] else W / 2, e["y"] - e["size"] * 0.82, la)
        if dt >= 0:
            n_ = len(e["text"]); k_ = min(n_, int(dt * e["cps"]) + 1); shown = e["text"][:k_]
            while k_ < n_ and shown.endswith(" "): k_ += 1; shown = e["text"][:k_]
            m = sprite(("ty", shown, e["size"], e["font"]), lambda: fitted(shown, heavy(e["font"]), e["size"], 940))
            sp = Image.new("RGBA", m.size, tuple(e["col"]) + (255,)); sp.putalpha(m)
            cx_ = (e["x"] - m.width / 2) if e["x"] else W / 2
            put(c, sp, cx_, e["y"], fa)
            if e["plus"] and k_ >= n_:
                dp = dt - n_ / e["cps"]; pm = sprite(("typ", e["size"]), lambda: fitted("+", heavy("tajawal"), int(e["size"] * 0.8), 300))
                ps = Image.new("RGBA", pm.size, tuple(e["plus"]) + (255,)); ps.putalpha(pm)
                put(c, ps, cx_ - m.width / 2 + 18, e["y"] - e["size"] * 0.12, min(1, dp / 0.12) * fa, 1.5 - 0.5 * ease(dp / 0.18))
    elif k == "step":
        dt = t - e["t"]
        if dt >= 0:
            txt = f"{e['i']:02d} / {e['n']:02d}"; m = sprite(("st", txt), lambda: fitted(txt, heavy("oswald"), 40, 400))
            sp = Image.new("RGBA", m.size, tuple(e["col"]) + (255,)); sp.putalpha(m)
            cx_ = e["x"] or W / 2 - 120; put(c, sp, cx_, e["y"], min(1, dt / 0.2) * fa)
            L = int(220 * ease(dt / 0.5)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            if L > 2: ImageDraw.Draw(lay).line((cx_ + m.width / 2, e["y"] + 4, cx_ + m.width / 2 + L, e["y"] + 4), fill=tuple(e["col"]) + (int(200 * fa),), width=3)
            c.alpha_composite(lay)
    elif k == "stat":
        dt = t - e["t"]
        if dt >= 0:
            q = ease(dt / e["dur"]); v = e["frm"] + (e["to"] - e["frm"]) * q
            num = f"{int(round(v))}{e['suffix']}"
            card = sprite(("stc", num, e["label"], tuple(e["accent"])), lambda: _statcard(num, e["label"], tuple(e["accent"])))
            sc_ = 0.85 + 0.15 * ease(dt / 0.25)
            put(c, card, W / 2, e["y"] + 30 * (1 - ease(dt / 0.25)), min(1, dt / 0.15) * fa, sc_)
    elif k == "cta":
        dt = t - e["t"]
        if dt >= 0:
            n_ = len(e["line"]); k_ = min(n_, int(dt * 16) + 1); shown = e["line"][:k_]
            m = sprite(("ctl", shown), lambda: fitted(shown, heavy("naskh"), 110, 940)); sp = Image.new("RGBA", m.size, (15, 15, 20, 255)); sp.putalpha(m)
            put(c, sp, W / 2, e["y"], fa)
            bt = e["box"][1]
            if t >= bt:
                db = t - bt; bm = sprite(("ctb", e["box"][0]), lambda: fitted(e["box"][0], heavy("naskh"), 110, 900))
                bw_, bh_ = bm.width + 40, bm.height + 10; q = ease(db / 0.35)
                bx = Image.new("RGBA", (bw_, bh_), (0, 0, 0, 0)); d_ = ImageDraw.Draw(bx)
                d_.rounded_rectangle((bw_ * (1 - q), 0, bw_ - 1, bh_ - 1), 22, fill=tuple(e["accent"]) + (255,))
                tx = Image.new("RGBA", bm.size, (255, 255, 255, 255)); tx.putalpha(bm); bx.alpha_composite(tx, (20, 5))
                if q < 1:
                    cut_ = Image.new("L", bx.size, 0); ImageDraw.Draw(cut_).rectangle((bw_ * (1 - q), 0, bw_, bh_), fill=255)
                    bx.putalpha(Image.fromarray(np.minimum(np.array(bx.getchannel("A")), np.array(cut_))))
                by = e["y"] + m.height * 0.55 + bh_ / 2 + 10
                put(c, bx, W / 2, by, fa)
                if e["arrow"] and db > 0.35:
                    da = db - 0.35; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d2 = ImageDraw.Draw(lay)
                    ay = by + bh_ / 2 + 40 + 14 * np.sin(da * 5) * np.exp(-da * 2); al = int(255 * min(1, da / 0.2) * fa)
                    d2.line((W / 2, ay - 30, W / 2, ay + 30), fill=(15, 15, 20, al), width=6)
                    d2.polygon([(W / 2 - 18, ay + 14), (W / 2 + 18, ay + 14), (W / 2, ay + 38)], fill=(15, 15, 20, al))
                    c.alpha_composite(lay)
    elif k == "bokeh":
        dt = t - e["t0"]; a_ = min(1, dt / 0.3, (e["t1"] - t) / 0.3)
        lay = Image.new("RGBA", (W // 4, H // 4), tuple(e["bg"]) + (255,)); dots = Image.new("RGBA", lay.size, (0, 0, 0, 0)); d_ = ImageDraw.Draw(dots)
        rng = np.random.default_rng(11)
        for i in range(16):
            x = rng.uniform(-40, W // 4 + 40) + 6 * np.sin(t * 0.4 + i); y = (rng.uniform(-40, H // 4 + 40) - t * rng.uniform(2, 7)) % (H // 4 + 80) - 40
            r = rng.uniform(25, 90); al = int(rng.uniform(25, 70))
            d_.ellipse((x - r, y - r, x + r, y + r), fill=tuple(e["col"]) + (al,), outline=tuple(e["col"]) + (min(255, al + 40),), width=2)
        lay.alpha_composite(dots.filter(ImageFilter.GaussianBlur(3))); lay = lay.resize((W, H), Image.BILINEAR)
        vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse((-300, 100, W + 300, H - 100), fill=255)
        dark = Image.new("RGBA", (W, H), (0, 0, 0, 255)); dark.putalpha(Image.eval(vg.filter(ImageFilter.GaussianBlur(200)), lambda v: int((255 - v) * 0.6)))
        lay.alpha_composite(dark)
        if a_ < 1: lay.putalpha(int(255 * max(0, a_)))
        c.alpha_composite(lay)
    elif k == "title":
        dt = t - e["t"]
        if dt >= 0:
            ff = heavy(e["font"]); txt = e["text"]; f_ = ff(e["size"])
            widths = [f_.getlength(ch) for ch in txt]; tot = sum(widths); x = W / 2 - tot / 2
            for i, ch in enumerate(txt):
                di = dt - i * e["gap"]
                if di > 0 and ch.strip():
                    q_ = min(1, di / 0.3); bl = int(12 * (1 - q_))
                    sp = sprite(("tl", ch, e["size"], e["font"], tuple(e["col"]), bl), lambda ch=ch, bl=bl: (lambda o: o.filter(ImageFilter.GaussianBlur(bl)) if bl else o)(shadowed(mask(ch, f_), tuple(e["col"]), sh=150, blur=12, dy=6)))
                    put(c, sp, x + widths[i] / 2, e["y"] + 20 * (1 - ease(q_)), q_ * fa)
                x += widths[i]
            if e["top"]:
                dtt = t - e["top"][1]
                if dtt >= 0:
                    tc = tuple(e["top"][2]) if len(e["top"]) > 2 else (90, 220, 140)
                    tsp = sprite(("tlt", e["top"][0], tc), lambda: shadowed(fitted(e["top"][0], heavy("ruqaa"), int(e["size"] * 0.5), 700), tc, sh=150, blur=8, dy=4))
                    put(c, tsp, W / 2 + tot * 0.18, e["y"] - e["size"] * 0.42, min(1, dtt / 0.25) * fa, 1.2 - 0.2 * ease(dtt / 0.25))
    elif k == "ex":
        dt = t - e["t"]
        if dt >= 0:
            sp = sprite(("ex", e["img"], e["w"], e["border"]), lambda: sticker_img(e["img"], e["w"], e["border"]))
            q_ = dt / 0.26; sc_ = 0.3 + 0.7 * ease(q_) + (0.1 * np.sin((dt - 0.26) * 15) * np.exp(-(dt - 0.26) * 6) if q_ > 1 else 0)
            put(c, sp, e["cx"], e["cy"] - 6 * np.sin(dt * 3), min(1, q_ * 3) * fa, sc_)
            if e["label"]:
                lt = e["label"][1]; lc = tuple(e["label"][2]) if len(e["label"]) > 2 else (230, 30, 40); dl = t - lt
                if dl >= 0:
                    lsz = e["label"][3] if len(e["label"]) > 3 else 96
                    lsp = sprite(("exl", e["label"][0], lc, lsz), lambda: outlined(fitted(e["label"][0], ar_or(e["label"][0]) if re.search(r"[؀-ۿ]", e["label"][0]) else heavy("alexandria"), lsz, 900), (lc, (255, 255, 255)), stroke=8))
                    sl = 1.8 - 0.8 * ease(dl / 0.16)
                    put(c, lsp, e["cx"], e["cy"] + sp.height * 0.42, min(1, dl * 8) * fa, sl)
    elif k == "burst":
        n_ = len(e["items"]); w_ = e["w"]; g_ = e["gap"] or w_ * 0.95
        pos = {1: [(0, 0)], 2: [(-0.5, 0), (0.5, 0)], 3: [(-0.55, -0.35), (0.55, -0.35), (0, 0.5)], 4: [(-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5), (0.5, 0.5)]}.get(n_, [((i - (n_ - 1) / 2), 0) for i in range(n_)])
        for (pth, it), (px, py) in zip(e["items"], pos):
            di = t - it
            if di < 0: continue
            sp = sprite(("bu", pth, w_), lambda pth=pth: tile_img(pth, w_, (255, 255, 255)) if os.path.exists(str(pth)) and not str(pth).lower().endswith(".png") else sticker_img(pth, w_, False))
            q_ = di / 0.24; sc_ = 0.2 + 0.8 * ease(q_) + (0.12 * np.sin((di - 0.24) * 16) * np.exp(-(di - 0.24) * 7) if q_ > 1 else 0)
            put(c, sp, e["cx"] + px * g_, e["cy"] + py * g_, min(1, q_ * 3) * fa, sc_)
    elif k == "menu":
        dt = t - e["t"]
        if dt >= 0:
            sp = sprite(("menu", e["img"], e["w"]), lambda: sticker_img(e["img"], e["w"], False))
            q_ = min(1, dt / 0.42); yy = e["cy"] + (H + sp.height / 2 - e["cy"]) * (1 - ease(q_)) + (14 * np.sin((dt - 0.42) * 12) * np.exp(-(dt - 0.42) * 6) if dt > 0.42 else 0)
            put(c, sp, e["cx"], yy, fa)
            wy = e["wy"] or (e["cy"] - sp.height / 2 + 90)
            for j, (wd, wt) in enumerate(e["words"]):
                dw = t - wt
                if dw < 0: continue
                wsp = sprite(("mw", wd, e["wcol"]), lambda wd=wd: shadowed(fitted(wd, heavy("badeen") if re.search(r"[؀-ۿ]", wd) else F_NUM, 105, 640), tuple(e["wcol"]), sh=230, blur=10, dy=8))
                put(c, wsp, e["cx"], yy - e["cy"] + wy + j * 130, min(1, dw * 6) * fa, 1.5 - 0.5 * ease(dw / 0.18))
    elif k == "glitch":
        dt = t - e["t"]
        if dt >= 0:
            n_ = len(e["text"]); shown = e["text"][:max(1, int(n_ * min(1, dt / 0.35)) + 1)] if e.get("type", True) else e["text"]
            gf = e.get("font") or ("alexandria" if not re.search(r"[؀-ۿ]", shown) else "badeen")
            m = sprite(("glm", shown, e["size"], gf), lambda: fitted(shown, heavy(gf), e["size"], 940))
            ph = dt % 1.3 if dt > 1.0 else dt   # short re-glitch every 1.3 s once settled
            off = int(26 * max(0, 1 - ph / (0.6 if dt <= 1.0 else 0.18))) + (6 if int(dt * 20) % 7 == 0 and dt < 1.2 else 0)
            if e.get("slices") and off > 0:
                rng = np.random.default_rng(int(t * 30)); a_ = np.array(m); out_ = np.zeros_like(a_); hh = a_.shape[0]; yy = 0
                while yy < hh:
                    bh = int(rng.integers(6, max(8, hh // 5))); sx = int(rng.integers(-1, 2) * rng.integers(0, off * 2 + 1))
                    out_[yy:yy + bh] = np.roll(a_[yy:yy + bh], sx, axis=1); yy += bh
                out_[::4] = (out_[::4] * 0.55).astype(out_.dtype); m = Image.fromarray(out_)
            for dx, cc in ((-off, (255, 40, 90)), (off, (40, 230, 255))):
                if off == 0: break
                g = Image.new("RGBA", m.size, cc + (255,)); g.putalpha(m.point(lambda v: v * 150 // 255)); put(c, g, W / 2 + dx, e["y"], fa)
            put(c, shadowed(m, tuple(e["col"]), sh=160, blur=10, dy=6), W / 2, e["y"], fa)
            if e.get("sub") and t >= e["sub"][1]:
                ds = t - e["sub"][1]; sm = sprite(("gls", e["sub"][0]), lambda: fitted(e["sub"][0], heavy("tajawal"), 62, 900))
                put(c, shadowed(sm, (235, 235, 235), sh=170, blur=8, dy=4), W / 2, e["y"] + m.height * 0.62 + 30 - 14 * (1 - ease(min(1, ds / 0.3))), fa * min(1, ds / 0.25))
            if e.get("bar") is not None:
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d_ = ImageDraw.Draw(lay); by = int(e["y"] + m.height * 0.62 + 150); bx0, bx1 = 300, 780
                d_.rounded_rectangle((bx0, by - 4, bx1, by + 4), 4, fill=(255, 255, 255, int(90 * fa)))
                mx = bx1 - (bx1 - bx0) * e["bar"]; d_.rounded_rectangle((mx - 16, by - 9, mx + 16, by + 9), 6, fill=(235, 40, 50, int(255 * fa)))
                c.alpha_composite(lay)
                bl = sprite(("glb",), lambda: fitted("طول المقطع", heavy("tajawal"), 34, 400)); put(c, shadowed(bl, (200, 200, 200), sh=120, blur=6, dy=2), (bx0 + bx1) / 2, by - 34, fa)
    elif k == "mad":
        sz = e["size"] or MAD_SIZE; y0 = e["y"] or MAD_Y; N = MAD_N if e["n"] is None else e["n"]
        ff = heavy(e["font"]); base_col = tuple(e["col"]) if e["col"] else MAD_COL; olc = tuple(e["ol"]) if e["ol"] else MAD_OL
        rows = e["lines"]; H_ = sz * e["gap"]; top = y0 - H_ * (len(rows) - 1) / 2
        out_q = min(1, max(0, (e["t1"] - t) / 0.22))
        for i, ln in enumerate(rows):
            txt, tt = ln[0], ln[1]; colr = tuple(ln[2]) if len(ln) > 2 else base_col
            dt = t - tt
            if dt < 0: continue
            q_ = min(1, dt / 0.32); nk = int(round(N * (0.35 + 0.65 * ease(q_)) * out_q)) if N else 0
            if dt < 0.12: nk = 0
            stx = kashida(txt, nk)
            sp = sprite(("mad", stx, sz, colr, olc, e["font"]), lambda stx=stx, colr=colr: outlined(fitted(stx, ff, sz, 960), (colr, olc), stroke=max(6, sz // 22)))
            xo = (e["stagger"] if i % 2 == 0 else -e["stagger"]) if len(rows) > 1 else 0
            sc_ = 0.6 + 0.4 * ease(dt / 0.2) + (0.05 * np.sin((dt - 0.2) * 18) * np.exp(-(dt - 0.2) * 8) if dt > 0.2 else 0)
            put(c, sp, W / 2 + xo, top + i * H_, min(1, dt * 7) * fa * out_q, sc_)
        if e["big"]:
            bt, bc = e["big"][1], tuple(e["big"][2]) if len(e["big"]) > 2 else (235, 30, 35)
            db = t - bt
            if db >= 0:
                bsz = int(sz * 1.25)
                bsp = sprite(("madb", e["big"][0], bsz, bc), lambda: outlined(fitted(e["big"][0], ar_or(e["big"][0]) if re.search(r"[؀-ۿ]", e["big"][0]) else F_NUM, bsz, 900), (bc, (255, 255, 255)), stroke=max(8, bsz // 18)))
                sb = 2.2 - 1.2 * ease(db / 0.18) + (0.06 * np.sin((db - 0.18) * 20) * np.exp(-(db - 0.18) * 9) if db > 0.18 else 0)
                put(c, bsp, W / 2, y0 + sz * 0.05, min(1, db * 8) * fa * out_q, sb)
    elif k == "echo":
        sz = e["size"] or ECHO_SIZE; y = e["y"] or ECHO_Y; colr = tuple(e["col"]) if e["col"] else (255, 255, 255)
        m = sprite(("echom", e["text"], sz), lambda: fitted(e["text"], ar_or(e["text"]), sz, 940))
        sp = sprite(("echo", e["text"], sz, colr), lambda: shadowed(m, colr, sh=170, blur=14, dy=6))
        hm = sprite(("echoh", e["text"], sz), lambda: hollow(m, 3))
        def _ghost():
            g = Image.new("RGBA", hm.size, colr + (255,)); g.putalpha(hm); return g
        gsp = sprite(("echog", e["text"], sz, colr), _ghost)
        dt = t - e["t"]
        if dt >= 0:
            q_ = ease(dt / 0.35); hgt = m.height - 70
            for sgn in (-1, 1):
                put(c, gsp, W / 2, y + sgn * hgt * 0.92 * q_, min(1, dt / 0.15) * 0.75 * fa, 1.0)
            pb = dt / 0.22
            if pb < 1:
                bl = int(round((1 - ease(pb)) * 4)) * 3
                spb = sprite(("echob", e["text"], sz, bl), lambda: sp.filter(ImageFilter.GaussianBlur(bl))) if bl else sp
                put(c, spb, W / 2, y, min(1, pb * 2) * fa, 1.15 - 0.15 * ease(pb))
            else:
                put(c, sp, W / 2, y, fa, 1.0)
    elif k == "hero":
        sz = e["size"] or HERO_SIZE; y = e["y"] or HERO_Y; colr = tuple(e["col"]) if e["col"] else HERO_COL
        nsp = sprite(("heron", e["num"], sz, colr), lambda: outlined(mask(e["num"], F_NUM(sz)), (colr, (255, 255, 255)), stroke=6))
        dt = t - e["t"]
        if dt >= 0:
            q_ = dt / 0.25
            put(c, nsp, W / 2, y, min(1, q_ * 2) * fa, 1.6 - 0.6 * ease(q_))
        nw, nh = nsp.width - 80, nsp.height - 80
        for side in ("top", "bot"):
            wd = e.get(side)
            if not wd: continue
            txt, tw = wd[0], wd[1]
            wsp = sprite(("herow", txt, HERO_WORD), lambda txt=txt: outlined(fitted(txt, F_BIG_AR, HERO_WORD, 700), ((255, 255, 255), (25, 20, 20)), stroke=8))
            d2 = t - tw
            if d2 < 0: continue
            p = ease(d2 / 0.3); ww = wsp.width
            if side == "top":
                cx = W / 2 + nw * 0.15 + ww / 2 - 60 + 220 * (1 - p); cy = y - nh * 0.28
            else:
                cx = W / 2 - nw * 0.15 - ww / 2 + 60 - 220 * (1 - p); cy = y + nh * 0.30
            cx = min(max(cx, ww / 2 + 10), W - ww / 2 - 10)
            put(c, wsp, cx, cy, min(1, d2 / 0.15) * fa, 1.0)
    elif k == "hl":
        sz = e["size"] or HL_SIZE; y = e["y"] or HL_Y
        for ri, row in enumerate(e["rows"]):
            sps = []
            for wd in row:
                txt, tw = wd[0], wd[1]; colr = tuple(wd[2]) if len(wd) > 2 and wd[2] else None
                if colr:
                    sp = sprite(("hlc", txt, sz, colr), lambda txt=txt, colr=colr: glow(mask(txt, F_AR(sz)), colr, core_mix=0.15))
                else:
                    sp = sprite(("hlw", txt, sz), lambda txt=txt: shadowed(mask(txt, F_AR(sz)), (255, 255, 255), sh=210, blur=12, dy=5))
                pd = 60 if colr else 40
                sps.append((sp, tw, sp.width - 2 * pd))
            gap = int(sz * 0.28); tot = sum(w_ for _, _, w_ in sps) + gap * (len(sps) - 1)
            x = W / 2 + tot / 2; yy = y + ri * sz * 1.35
            for sp, tw, w_ in sps:
                cx = x - w_ / 2; x -= w_ + gap
                d2 = t - tw
                if d2 >= 0:
                    p = ease(d2 / 0.25); put(c, sp, cx, yy + 18 * (1 - p), min(1, d2 / 0.18) * fa, 1.0)
    elif k == "cnt":
        sz = e["size"] or CNT_SIZE; y = e["y"] or CNT_Y
        dt = t - e["t"]
        if dt >= 0:
            tgt = int(str(e["num"]).replace(",", "")); p = min(1.0, dt / e["dur"])
            v = int(round(tgt * (1 - (1 - p) ** 3)))
            sp = sprite(("cnt", v, sz), lambda: shadowed(mask(str(v), F_SERIF(sz)), (255, 255, 255), sh=200, blur=16, dy=8))
            put(c, sp, W / 2, y, min(1, dt / 0.15) * fa, 1.0 + (0.06 * np.sin((dt - e["dur"]) * 14) * np.exp(-(dt - e["dur"]) * 6) if p >= 1 else 0))
            if e["label"]:
                txt, tl = e["label"]
                if t >= tl:
                    lsp = sprite(("cntl", txt), lambda: shadowed(fitted(txt, F_AR, 70, 900), (255, 255, 255), sh=200, blur=12, dy=5))
                    put(c, lsp, W / 2, y + sz * 0.72, min(1, (t - tl) / 0.2) * fa, 1.0)
    elif k == "serif":
        y = e["y"] or 1480
        sp = sprite(("sf", e["text"]), lambda: shadowed(fitted(e["text"], F_SERIF, 120), (255, 255, 255), sh=140))
        put(c, sp, W / 2, y, ease((t - e["t0"]) / 0.5) * fa)


ZOOM = spec.get("ZOOM", [])   # [(t0, t1), ...] gentle punch-in windows


def composite(raw, t):
    c = Image.frombytes("RGB", (W, H), raw)
    for z0, z1 in ZOOM:
        if z0 <= t < z1:
            k_ = min(ease((t - z0) / 0.45), ease((z1 - t) / 0.45)); s_ = 1 + 0.07 * k_
            if s_ > 1.001:
                nw, nh = int(W * s_), int(H * s_); c = c.resize((nw, nh), Image.BILINEAR).crop(((nw - W) // 2, (nh - H) // 2, (nw - W) // 2 + W, (nh - H) // 2 + H))
    for tw in WHIP:   # zoom-blur whip: radial blur + push-in peaking on the cut
        if abs(t - tw) < 0.16:
            k_ = 1 - abs(t - tw) / 0.16; k_ = k_ * k_
            acc = np.zeros((H, W, 3), np.float32); base = c
            for j in range(5):
                s_ = 1 + 0.035 * k_ * (j + 1) * 2
                nw, nh = int(W * s_), int(H * s_)
                acc += np.asarray(base.resize((nw, nh), Image.BILINEAR).crop(((nw - W) // 2, (nh - H) // 2, (nw - W) // 2 + W, (nh - H) // 2 + H)), np.float32)
            c = Image.fromarray((acc / 5).astype(np.uint8))
    c = c.convert("RGBA")
    for e0, e1 in EDGE:
        if e0 <= t < e1:
            k_ = min(ease((t - e0) / 0.3), ease((e1 - t) / 0.5)) * (0.75 + 0.25 * np.sin(t * 9))
            fr = _CARDS.get("_edge")
            if fr is None:
                m_ = Image.new("L", (W, H), 0); d_ = ImageDraw.Draw(m_); d_.rectangle((0, 0, W - 1, H - 1), outline=255, width=14)
                fr = m_.filter(ImageFilter.GaussianBlur(18)).point(lambda v: min(255, int(v * 2.2))); _CARDS["_edge"] = fr
            cols = spec.get("EDGE_COLS")   # several colours running around the frame (cheerful)
            if cols:
                ang = _CARDS.get("_eang")
                if ang is None:
                    yy, xx = np.mgrid[0:H, 0:W]; ang = (np.arctan2(yy - H / 2, xx - W / 2) / (2 * np.pi) + 0.5).astype(np.float32); _CARDS["_eang"] = ang
                cl = np.array(list(cols) + [cols[0]], np.float32); n_ = len(cols)
                u_ = ((ang * 2 + t * 0.8) % 1.0) * n_; i_ = u_.astype(np.int32); f_ = (u_ - i_)[..., None]
                rgb = (cl[i_] * (1 - f_) + cl[i_ + 1] * f_).astype(np.uint8)
                ov = Image.fromarray(rgb, "RGB").convert("RGBA")
            else:
                ov = Image.new("RGBA", (W, H), EDGE_COL + (255,))
            ov.putalpha(fr.point(lambda v: int(v * k_))); c.alpha_composite(ov)
    for f0 in FLASH:   # quick white flash on a beat
        if f0 <= t < f0 + 0.16:
            k_ = 1 - (t - f0) / 0.16
            c.alpha_composite(Image.new("RGBA", (W, H), (255, 245, 255, int(150 * k_))))
    for e in EV:
        if e["t0"] <= t < e["t1"]:
            _PS[0] = 1.0
            draw(c, t, e)
    _PS[0] = 1.0
    return c.convert("RGB")


dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-vf", (GRADE + "," if GRADE else "") + f"scale={W}:{H},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
N = W * H * 3
if PREVIEW:
    want = {int(round(x * FPS)): x for x in PREVIEW}
    i = 0
    while want and i <= max(want):
        b = dec.stdout.read(N)
        if len(b) < N:
            break
        if i in want:
            composite(b, want[i]).save(f"{OUT}_{want[i]:.2f}.png")
        i += 1
    dec.kill(); sys.exit()
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", SRC, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], stdin=subprocess.PIPE)
i = 0
while True:
    b = dec.stdout.read(N)
    if len(b) < N:
        break
    enc.stdin.write(composite(b, i / FPS + T0).tobytes()); i += 1
enc.stdin.close(); enc.wait()
print("done", i, "frames", file=sys.stderr)
