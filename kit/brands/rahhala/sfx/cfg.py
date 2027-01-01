"""Light SFX for the Rahhala ad (voice -14 LUFS), times in seconds of the final video. run from the repo root:
SFX_CFG="$(python3 -I kit/brands/rahhala/sfx/cfg.py)" python3 -I kit/tools/sfx_real.py in.mov out.mp4"""
import json
K="kit/sfx/"; B="kit/brands/rahhala/sfx/"; O=2.85; r=lambda L:[round(x+O,2) for x in L]; F=37.0
print(json.dumps({
 "foam":dict(file=B+"foam_up.wav",peak=.30,len=.5,db=-33,at=[27.73,39.85]),
 "foam_end":dict(file=B+"foam_up.wav",peak=.30,len=.5,db=-36,at=[58.05]),
 "squeegee":dict(file=B+"squeegee.wav",peak=.02,len=.55,db=-32,at=[27.73,39.85]),
 "squeegee_end":dict(file=B+"squeegee.wav",peak=.02,len=.55,db=-34,at=[58.05]),
 "price":dict(file=B+"foam_price.wav",peak=.05,len=.48,db=-33,at=[.12]+r([14.0,16.84,19.05,21.95,26.24,39.5])),
 "whip":dict(file=K+"es_whoosh.wav",peak=.24,len=.39,db=-35,at=[2.85]+r([4.58,8.26,12.26,20.12,33.84,45.36,49.16])),
 "steam":dict(file=B+"steam.wav",peak=.05,len=1.0,db=-31,at=r([25.42])),
 "spray":dict(file=B+"spray.wav",peak=.05,len=.8,db=-34,at=r([32.8,43.34])),
 "check":dict(file=B+"bubble.wav",peak=.1,len=.3,db=-35,at=r([28.04,28.62,29.2,30.64,31.28,31.82,32.32])),
 "room":dict(file=K+"ov_thud.mp3",start=.42,peak=.55,len=.5,db=-33,at=r([F+.55,F+.9,F+1.34,F+4.42,F+5.05,F+5.78])),
 "pill":dict(file=K+"es_pop.wav",peak=.03,len=.27,db=-32,at=[round(47.5+O,2)]),
 "logo":dict(file=K+"es_shimmer.wav",peak=.79,len=.94,db=-35,at=[58.9])}))
