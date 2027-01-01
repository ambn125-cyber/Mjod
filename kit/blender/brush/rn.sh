export LATF=/usr/share/fonts/opentype/inter/Inter-Medium.otf LOGF=/usr/share/fonts/opentype/inter/Inter-Bold.otf PCT=63 SPP=12 TH=1
r(){ blender -b -P brush.py -- $1 fr/$1 $2 $3 > fr/$1_$2.log 2>&1; }
(r press1 1 44; r vs 1 41; r hero 126 140)& (r press2 1 66; r snap 1 30)& (r swap 1 56; r paste 1 26; r hero 108 125)& (r hero 1 107)& wait; echo ALLDONE
