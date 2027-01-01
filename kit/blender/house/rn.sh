export PCT=56 SPP=4 TH=1
K=../kit/blender/house/house.py
odd=$(seq -s, 1 2 83)
b(){ nice -n 5 blender -b -P $K -- "$@" >> rn.log 2>&1; }
(b flat r/f 1 100)& (b flat r/f 101 192)& (b kitchen r/k 84 162)& (b kitchen r/k 163 240; b kitchen r/k 1 1 $odd)& wait; echo ALLDONE
