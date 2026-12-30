#!/bin/bash
# enc2.sh name start : badge (drops in at 3.5, slides below the shop sign at 124.35) + both sizes in one pass
cd /home/user/Mjod/work_rahati; T="(t+$2)"
Y="if(lt($T,124.35),255-330*max(0,1-($T-3.5)/0.35)^3,255+1115*(1-(max(0,1-($T-124.35)/0.55))^3))"
C="-pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset veryfast -threads 1"
ffmpeg -v error -y -i parts/$1.mp4 -loop 1 -framerate 30 -i badge.png -filter_complex "[0][1]overlay=x=240:y='$Y':enable='gte($T,3.5)':shortest=1,split[a][b]" \
 -map "[a]" $C -b:v 1700k -maxrate 2300k -bufsize 4000k enc/s2_$1.tmp.mp4 -map "[b]" $C -b:v 4500k -maxrate 6000k -bufsize 9000k enc/h2_$1.tmp.mp4 && mv enc/s2_$1.tmp.mp4 enc/s2_$1.mp4 && mv enc/h2_$1.tmp.mp4 enc/h2_$1.mp4
