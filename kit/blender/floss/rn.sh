export PCT=63 SPP=6 TH=1
r(){ blender -b -P brush.py -- $1 fr/$1 $2 $3 > fr/$1_$2b.log 2>&1; }
(r pass 1 26; r jet 54 66)& (r pass 27 50)& (r teeth 1 32)& (r jet 1 53; r teeth 33 42)& wait; echo ALLDONE
