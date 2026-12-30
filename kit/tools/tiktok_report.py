#!/usr/bin/env python3
"""ترتيب مقاطع تيك توك المروّجة حسب «كم واحد كمّل بعد 6 ثواني».
Usage: python3 -I kit/tools/tiktok_report.py report.json ads.json [videos.json] [--public]
  report.json  raw result of report_integrated_get (AUCTION_AD, ad_id; metrics below)
  ads.json     raw result(s) of smart_plus_ad_get (one object or a list of pages)
  videos.json  raw result(s) of identity_video_get (captions + length), optional
  --public     also read views / saves / shares from his own public video pages (≈1.5 s each)
Read-only: it never touches campaigns. Keep the output out of the repo (public repo)."""
import json,sys,re,subprocess,statistics as st
a=[x for x in sys.argv[1:] if x!='--public']; pub='--public' in sys.argv
pages=lambda p:(lambda j:j if isinstance(j,list) else [j])(json.load(open(p)))
item={c['smart_plus_creative_id']:c['creative_info']['tiktok_item_id'] for p in pages(a[1]) for ad in p['data']['list'] for c in ad['creative_list']}
name={v['item_id']:(v['text'],v['video_info']['duration']) for f in a[2:3] for p in pages(f) for v in p['data']['video_list']}
V={}
for p in pages(a[0]):
    for x in p['data']['list']:
        i=item.get(x['dimensions']['ad_id'])
        if not i: continue
        m=x['metrics'];v=V.setdefault(i,dict(pl=0,w2=0,w6=0,full=0,av=0.,fo=0));n=int(m['video_play_actions'])
        v['pl']+=n;v['av']+=float(m['average_video_play'])*n
        for k,q in (('w2','video_watched_2s'),('w6','video_watched_6s'),('full','video_views_p100'),('fo','follows')): v[k]+=int(m[q])
def page(i):
    t=subprocess.run(['curl','-sL','-m','25','-A','Mozilla/5.0 (X11; Linux x86_64) Chrome/130 Safari/537.36',f'https://www.tiktok.com/@a/video/{i}'],capture_output=True).stdout.decode('utf8','ignore')
    try:
        s=json.loads(re.search(r'__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>',t,re.S)[1])['__DEFAULT_SCOPE__']['webapp.video-detail']['itemInfo']['itemStruct']
        return s['desc'],s['video']['duration'],{k:int(s['stats'][k]) for k in ('playCount','collectCount','shareCount')}
    except Exception: return None      # some posts are blocked outside KSA: leave them, don't work around it
R=[]
for i,v in V.items():
    if v['pl']<1500: continue          # too small to judge
    d,l=name.get(i,('?',0));s=page(i) if pub else None
    if s: d,l=s[0],s[1]
    R.append((v['w6']/v['pl'],i,d,l,v,s and s[2]))
R.sort(key=lambda r:-r[0])
if not R: sys.exit('no video matched')
M=lambda k:st.median(r[4][k]/r[4]['pl'] for r in R)
print(f"{len(R)} videos · median: past 2s {M('w2'):.0%} · past 6s {M('w6'):.0%} · avg {M('av'):.1f}s · finished {M('full'):.1%}")
for h,i,d,l,v,s in R:
    n=v['pl'];e=f" saves/1000 {s['collectCount']/max(1,s['playCount'])*1000:.1f} views {s['playCount']}" if s else ''
    print(f"6s {h:4.0%} 2s {v['w2']/n:4.0%} avg {v['av']/n:4.1f} full {v['full']/n:5.1%} follows/10k {v['fo']/n*1e4:4.1f} {l:3.0f}s{e} | {re.sub(chr(10),' ',d.split('#')[0])[:60] if d!='?' else i}")
