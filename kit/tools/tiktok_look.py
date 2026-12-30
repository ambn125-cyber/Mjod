#!/usr/bin/env python3
"""أرقام مقاطع عامة على تيك توك، وفرجة على الأقوى منها (للدراسة بس).
  python3 -I kit/tools/tiktok_look.py work_dir ID_or_link ... [--watch N]
Prints views, saves and shares per 1000 views, length, date. --watch N: also fetches the N most-saved videos into work_dir
(frames sheet: first 4 s on top, the rest below + 60 s of sound for transcribe.py). work_dir must be git-ignored (work_*):
other people's videos are never committed or reused. Blocked / private posts are skipped, never worked around."""
import sys, re, json, os, subprocess, datetime, concurrent.futures as F
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36'
a = sys.argv[1:]; N = int(a[a.index('--watch') + 1]) if '--watch' in a else 0
if N: a = a[:a.index('--watch')]
wd = a[0]; os.makedirs(wd, exist_ok=True); ids = [m[1] for x in a[1:] if (m := re.search(r'(\d{15,})', x))]


def get(i):
    t = subprocess.run(['curl', '-sL', '-m', '25', '-c', f'{wd}/{i}.ck', '-A', UA, f'https://www.tiktok.com/@a/video/{i}'], capture_output=True).stdout.decode('utf8', 'ignore')
    try:
        d = json.loads(re.search(r'__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', t, re.S)[1])['__DEFAULT_SCOPE__']['webapp.video-detail']
        if 'itemInfo' not in d: return i, d.get('statusMsg')
        v = d['itemInfo']['itemStruct']; s = v['stats']; p = max(1, int(s['playCount']))
        return i, dict(who=v['author']['uniqueId'], text=v['desc'], day=str(datetime.date.fromtimestamp(int(v['createTime']))), sec=v['video']['duration'], views=p, save=int(s['collectCount']) / p * 1000, share=int(s['shareCount']) / p * 1000, url=v['video'].get('playAddr'))
    except Exception as e: return i, repr(e)[:60]


def watch(i):
    f = f'{wd}/{i}.mp4'; subprocess.run(['curl', '-sL', '-m', '80', '-b', f'{wd}/{i}.ck', '-A', UA, '-e', 'https://www.tiktok.com/', '-o', f, R[i]['url']])
    fit = 'scale=170:302:force_original_aspect_ratio=decrease,pad=170:302:-1:-1,setsar=1'; q = ['ffmpeg', '-v', 'error', '-y']
    subprocess.run(q + ['-i', f, '-t', '60', '-ac', '1', '-ar', '16000', f'{wd}/{i}.wav'])
    subprocess.run(q + ['-i', f, '-t', '4', '-vf', f'fps=2,{fit},tile=8x1', '-frames:v', '1', f'{wd}/{i}_a.png'])
    subprocess.run(q + ['-ss', '4', '-i', f, '-vf', f"fps={16 / max(4, R[i]['sec'] - 4):.4f},{fit},tile=8x2", '-frames:v', '1', f'{wd}/{i}_b.png'])
    subprocess.run(q + ['-i', f'{wd}/{i}_a.png', '-i', f'{wd}/{i}_b.png', '-filter_complex', 'vstack', f'{wd}/{i}.jpg']); return i


with F.ThreadPoolExecutor(3) as X: R = dict(X.map(get, ids))
ok = sorted((i for i in R if isinstance(R[i], dict)), key=lambda i: -R[i]['save'])
for i in ok: r = R[i]; print(f"{i} views {r['views']:>8} save {r['save']:4.1f} share {r['share']:4.1f} {r['sec']:>4}s {r['day']} @{r['who']} | " + r['text'][:70].replace('\n', ' '))
for i in R:
    if i not in ok: print(i, 'skipped:', R[i])
if N:
    with F.ThreadPoolExecutor(3) as X:
        for i in X.map(watch, [i for i in ok if R[i]['url']][:N]): print('sheet', f'{wd}/{i}.jpg')
for i in R:
    if os.path.exists(f'{wd}/{i}.ck'): os.remove(f'{wd}/{i}.ck')
