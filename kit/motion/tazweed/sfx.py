#!/usr/bin/env python3
"""Sound effects for the Tazweed film, every hit read from the page's own times (cfg.js): run from the repo root
python3 -I kit/motion/tazweed/sfx.py work_tz/run/cfg.js > sfx_cfg.json   then SFX_CFG="$(cat sfx_cfg.json)" python3 -I kit/tools/sfx_real.py in.mp4 out.mp4   (voice at about -19.5 LUFS)"""
import json, sys
s = open(sys.argv[1], encoding="utf8").read(); T = json.JSONDecoder().raw_decode(s[s.index("window.TT=") + 10:])[0]; ST = {n: t for n, t, _ in T["ST"]}; K = "kit/sfx/"; r = lambda l: [round(x, 3) for x in l]
C = {
 "cylinder": dict(file="kit/brands/tazweed/sfx/cylinder_clean.wav", peak=.05, len=.6, db=-23, at=[.17]),   # one clean metal ring on the first shake, before he speaks (his own phone recording was muffled)
 "knob": dict(file="kit/brands/tazweed/sfx/knob.wav", peak=.13, len=.4, db=-28, at=[1.36]),
 "whip": dict(file=K + "mk_whoosh.mp3", start=.75, peak=1.16, len=.8, db=-30, at=r([1.0, 2.0, T["open"] + .35, T["OPEN"][1][0] + .3])),
 "wind": dict(file=K + "mk_wind.mp3", db=-27, beds=[[1.85, 3.0]], fade=[.15, .4]),
 "ice": dict(file=K + "ov_ice.mp3", start=2.3, peak=2.42, len=.6, db=-29, at=[T["cold"] + .1]),
 "slide": dict(file=K + "es_whoosh.wav", peak=.24, len=.39, db=-34, at=r(ST[n] + .25 for n in ("trips", "year", "level", "home", "eq18", "years", "valve", "kinds", "code", "map", "all", "net", "offer", "end"))),
 "trip": dict(file=K + "es_tap.wav", peak=0, len=.13, db=-36, at=r(T["trips"] + .05 + i * .35 for i in range(5))),
 "tick": dict(file=K + "es_tick.wav", peak=0, len=.07, db=-34, at=r([T["gauge"] + .15 + i * .12 for i in range(12)] + [T["y30"] - .38 + i * .06 for i in range(7)] + [T["y40"] - .08 + i * .07 for i in range(6)])),
 "notice": dict(file=K + "ui_notification.mp3", peak=0, len=.6, db=-29, at=[T["note"] + .08]),
 "tap": dict(file=K + "ui_press.mp3", peak=0, len=.2, db=-30, at=r([T["tap"], T["num"] + .1])),
 "fire": dict(file=K + "ui_snap.mp3", peak=0, len=.2, db=-31, at=r([T["cook"], T["heat"]])),
 "tank": dict(file=K + "ov_thud.mp3", start=.5, peak=.64, len=.45, db=-29, at=r([T["t450"] + .16, T["land"], T["under"] + .3])),
 "clank": dict(file=K + "ov_metal_clank.mp3", peak=.05, len=.3, db=-35, at=r(T["cyl"] + i * .05 + .21 for i in range(0, 18, 2))),
 "clank2": dict(file=K + "ov_metal_clank.mp3", peak=.05, len=.5, db=-32, at=r([T["cyl"] + 17 * .05 + .21])),
 "coin": dict(file=K + "es_chime.wav", peak=.07, len=.46, db=-31, at=r([T["pay"] + .1, T["code"] + .25, T["end"] + .45])),
 "lock": dict(file=K + "ui_lock.mp3", peak=0, len=.4, db=-31, at=r([T["valve"] + .1, T["leak"] + .1])),
 "pop": dict(file=K + "es_pop.wav", peak=.02, len=.2, db=-32, at=r([T["once"], T["lit"] + .05, T["care"] + .05, T["above"] + .1, T["vert"] + .05, T["horiz"] + .05, T["std"] + .05, T["build"] + .05, T["supply"] + .1, T["install"] + .1, T["fill2"] + .1] + [T["kingdom"] + .22 + i * .09 for i in range(5)])),
 "big": dict(file=K + "es_boom.wav", peak=.13, len=.37, db=-29, at=r([T["sixty"] + .1, T["nine"] + .08])),
 "shine": dict(file=K + "es_shimmer.wav", peak=.2, len=.94, db=-33, at=r([T["nine"] + .3])),
 "net": dict(file=K + "es_swipe.wav", peak=.14, len=.54, db=-32, at=r([T["fill"] + .05, T["net"] + .75]))}
LOW = 5   # he found the first mix a bit loud
for k, v in C.items(): v["db"] -= LOW + (2 if k in ("whip", "tank", "big", "clank2", "cylinder") else 0)
print(json.dumps(C))
