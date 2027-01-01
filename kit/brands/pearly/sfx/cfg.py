"""Light SFX for the brush ad (voice about -14 LUFS). python3 -I kit/brands/pearly/sfx/cfg.py > cfg.json, then sfx_real.py"""
import json
K="kit/sfx/"
print(json.dumps({
 "whip":dict(file=K+"es_whoosh.wav",peak=.24,len=.39,db=-34,at=[4.34,6.26,8.4,15.1,21.0,24.62,26.62]),
 "logo":dict(file=K+"es_pop.wav",peak=.03,len=.27,db=-31,at=[.86,25.8]),
 "alert":dict(file=K+"ui_notification.mp3",peak=0,len=.6,db=-29,at=[3.45,13.84]),
 "knock":dict(file=K+"es_swipe.wav",peak=.15,len=.54,db=-32,at=[6.82]),
 "click":dict(file=K+"ui_lock.mp3",peak=0,len=.4,db=-29,at=[8.9]),
 "power":dict(file=K+"ui_press.mp3",peak=0,len=.2,db=-30,at=[9.86]),
 "hum":dict(file="kit/brands/pearly/sfx/brush_hum.wav",db=-33,beds=[[9.88,10.7]],fade=[.06,.35]),
 "tick":dict(file=K+"es_tick.wav",peak=0,len=.07,db=-36,at=[round(15.55+i*.28,2) for i in range(10)]),
 "done":dict(file=K+"es_chime.wav",peak=.07,len=.46,db=-33,at=[18.3,24.18]),
 "swap":dict(file=K+"ui_snap.mp3",peak=0,len=.2,db=-32,at=[20.22,20.57,20.93]),
 "day":dict(file=K+"es_pop.wav",peak=.03,len=.27,db=-33,at=[23.12]),
 "end":dict(file=K+"es_shimmer.wav",peak=.79,len=.94,db=-35,at=[30.7])}))
