#!/bin/bash
# make.sh frames_dir n_frames out.mp4 seconds [t,t,..]  — frames_dir has b0000.jpg (shot) + p0000.webp (him cut out); a js file frames_dir/cfg.js may set window.TT / CC / FR.map
D=$(cd "$1" && pwd); H=$(cd "$(dirname "$0")" && pwd); R=$H/../../../.claude/skills/mg-styles-15/render_vertical.mjs
P=$H/_run_${T0:-0}.html   # env T0 = start second, so parts can render side by side
python3 -I - "$H/page.html" "$P" "$D" "$2" <<'PY'
import sys,os
a,b,d,n=sys.argv[1:];s=open(a,encoding="utf8").read();j=f"<script>window.T0={os.environ.get('T0','0')};window.FR={{n:{n},dir:'file://{d}/'}}</script>"+(f"<script src='file://{d}/cfg.js'></script>" if os.path.exists(d+"/cfg.js") else "")
open(b,"w",encoding="utf8").write(s.replace("<body>","<body>"+j,1)+"<script>if(T0){const _r=window.renderAt;window.renderAt=t=>_r(t+T0)}</script>")
PY
[ -n "$5" ] && exec node "$R" "$P" "$3" "$4" --at "$5"; exec node "$R" "$P" "$3" "$4"
