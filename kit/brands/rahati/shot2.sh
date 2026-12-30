#!/bin/bash
# shot2.sh f0 f1 : (tags again if the shot had a baked blur) → transition → code → both sizes
cd /home/user/Mjod/work_rahati; export OMP_NUM_THREADS=1 OPENCV_FOR_THREADS_NUM=1
case " 408 522 918 1079 2179 2257 2350 2490 3197 3322 3433 3615 " in *" $1 "*) T=$(python3 -c "print(f'{$1/30:.4f},{$2/30:.4f}')") python3 -I ../kit/tools/hang_tag.py base.mov p3/$1.mp4 ../kit/fonts cfg3.json >p3/$1.log 2>&1;; esac
python3 -I trans.py $1 $2 && sed -e "s#parts/\$1#p4/\$1#; s#enc/s2_#e3/s_#g; s#enc/h2_#e3/h_#g" enc2.sh > enc_t.$1.sh && bash enc_t.$1.sh $1 $(python3 -c "print($1/30)"); rm -f enc_t.$1.sh
echo "$1 want $(($2-$1)) got $(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 e3/s_$1.mp4)"
