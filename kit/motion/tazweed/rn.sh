#!/bin/bash
# rn.sh out.mp4 T0 secs   |  rn.sh prev 0 0 t,t,..
H=/home/user/Mjod/kit/motion/tazweed; P=$H/_run_$2.html
python3 -I - $H/ad.html $P $2 <<'PY'
import sys;a,b,t0=sys.argv[1:];s=open(a,encoding="utf8").read()
s=s.replace("<script>\nconst T=","<script src='file:///home/user/Mjod/work_tz/run/cfg.js'></script><script>\nconst T=",1)+f"<script>{{const _r=window.renderAt;window.renderAt=t=>_r(t+{t0})}}</script>";open(b,"w",encoding="utf8").write(s)
PY
R=/home/user/Mjod/.claude/skills/mg-styles-15/render_vertical.mjs
[ -n "$4" ] && exec node $R $P $1 1 --at $4; exec node $R $P $1 $3
