"""Light SFX for the water-flosser ad (voice about -14 LUFS). python3 -I kit/brands/pearly/sfx/cfg_floss.py > cfg.json, then sfx_real.py"""
import json
K="kit/sfx/"; P="kit/brands/pearly/sfx/"
print(json.dumps({
 "whip":dict(file=K+"es_whoosh.wav",peak=.24,len=.39,db=-34,at=[.85,4.02,7.62,10.7,17.24,19.56,21.42,26.42]),
 "dive":dict(file=K+"es_swipe.wav",peak=.15,len=.54,db=-31,at=[2.66]),
 "hum":dict(file=P+"brush_hum.wav",db=-34,beds=[[5.76,7.0]],fade=[.08,.3]),
 "ring":dict(file=K+"es_pop.wav",peak=.03,len=.27,db=-31,at=[7.14,9.04,23.02]),
 "tap":dict(file=P+"tap.wav",db=-32,beds=[[11.9,12.66],[20.54,21.46]],fade=[.1,.15]),
 "click":dict(file=K+"ui_snap.mp3",peak=0,len=.2,db=-30,at=[13.1]),
 "power":dict(file=K+"ui_press.mp3",peak=0,len=.2,db=-30,at=[13.48]),
 "spray":dict(file=P+"floss_spray.wav",db=-27,beds=[[13.6,17.26]],fade=[.15,.3]),
 "fly":dict(file=K+"es_pop.wav",peak=.03,len=.27,db=-28,at=[15.05,15.45,15.85]),
 "clean":dict(file=K+"es_chime.wav",peak=.07,len=.46,db=-32,at=[16.2]),
 "tick":dict(file=K+"es_tick.wav",peak=0,len=.07,db=-35,at=[round(17.5+i*.066,3) for i in range(7)]),
 "eight":dict(file=K+"es_pop.wav",peak=.03,len=.27,db=-31,at=[17.96]),
 "tank":dict(file=K+"ui_lock.mp3",peak=0,len=.4,db=-30,at=[19.8]),
 "end":dict(file=K+"es_shimmer.wav",peak=.79,len=.94,db=-35,at=[27.78,30.75])}))
