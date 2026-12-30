#!/bin/bash
# shot.sh f0 f1 : one shot = tags → badge → both sizes
cd /home/user/Mjod/work_rahati; export OMP_NUM_THREADS=1 OPENCV_FOR_THREADS_NUM=1
A=$(python3 -c "print(f'{$1/30:.4f},{$2/30:.4f}')"); S=${A%,*}
T=$A python3 -I ../kit/tools/hang_tag.py base.mov p3/$1.mp4 ../kit/fonts cfg3.json >p3/$1.log 2>&1 || { echo FAIL $1; exit; }
sed -e "s#parts/\$1#p3/\$1#; s#enc/s2_#e3/s_#g; s#enc/h2_#e3/h_#g" enc2.sh > enc_s.$1.sh; bash enc_s.$1.sh $1 $S; rm enc_s.$1.sh
echo "$1 want $(($2-$1)) got $(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 e3/s_$1.mp4)"
