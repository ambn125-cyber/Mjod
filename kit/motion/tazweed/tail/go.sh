set -e
cd /home/user/Mjod/work_tz/tl; for k in 0 1 2 3; do python3 -I sm.py $k & P="$P $!"; done; for p in $P; do wait $p; done; P=
t(){ python3 -c "print($1/30)"; }
for q in "a 1851" "b 1880" "c 1909"; do set -- $q; bash rn.sh $PWD/$1.mp4 $(t $2) 0.9666667 >$1.log 2>&1 & P="$P $!"; done; for p in $P; do wait $p; done; P=
ffmpeg -v error -y -f concat -safe 0 -i l.txt -c copy e.mp4
F="python3 -I ../../kit/tools/face_retouch.py"; $F e.mp4 E1.mp4 --a 0 --b 1.6 & $F e.mp4 E2.mp4 --a 1.3 & wait
C=setpts=N/30/TB,settb=1/30,fps=30,format=yuv420p; O=../../work_skin/t8
ffmpeg -v error -y -i ../../work_skin/t7/full7.mp4 -i E1.mp4 -i E2.mp4 -filter_complex "[0:v]trim=end_frame=1859,$C[a];[1:v]trim=start_frame=8:end_frame=44,$C[b];[2:v]trim=start_frame=5,$C[c];[a][b][c]concat=3,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709[v];[0:a]afade=t=out:st=62.35:d=0.15,apad=whole_dur=64.6[s]" -map "[v]" -map "[s]" -t 64.6 -c:v libx264 -preset veryfast -crf 12 -c:a aac -b:a 192k -ar 48000 $O/full8.mp4
echo OK
