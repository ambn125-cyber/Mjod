i=0; : > al.txt
while read c a b; do i=$((i+1)); d=$(python3 -I -c "print(round(round(($b-$a)*30)/30,5))"); o=out/a$(printf %02d $i).wav
 case $c in
  photo) ffmpeg -nostdin -v error -y -ss 1.0 -t $d -i raw/2278.mov -vn -ac 1 -ar 48000 -af "volume=-16dB,afade=t=in:d=0.1,afade=t=out:st=$(python3 -I -c "print($d-0.8)"):d=0.8,apad" -t $d $o;;
  2275|2277) ffmpeg -nostdin -v error -y -ss $a -t $d -i raw/$c.mov -vn -ac 1 -ar 48000 -af "volume=-10dB,afade=t=in:d=0.05,afade=t=out:st=$(python3 -I -c "print($d-0.1)"):d=0.1,apad" -t $d $o;;
  *) ffmpeg -nostdin -v error -y -i raw/$c.mov -vn -ac 1 -ar 48000 -af "highpass=f=80,arnndn=m=../kit/tools/rnnoise_sh.rnnn:mix=0.8,equalizer=f=3500:t=q:w=1:g=2,loudnorm=I=-15:TP=-2:LRA=7,aresample=48000,atrim=$a:$b,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=$(python3 -I -c "print($d-0.03)"):d=0.03,apad" -t $d $o;;
 esac; echo "file '$PWD/$o'" >> al.txt
done < segs.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i al.txt -af "alimiter=limit=0.84:level=0" -ar 48000 out/v0.wav
L=$(ffmpeg -nostdin -hide_banner -i out/v0.wav -af ebur128 -f null - 2>&1 | grep "I:" | tail -1 | grep -oE "\-?[0-9.]+" | head -1); G=$(python3 -I -c "print(-14-($L))"); ffmpeg -nostdin -v error -y -i out/v0.wav -af "volume=${G}dB,alimiter=limit=0.84:level=0" -ar 48000 -ac 2 out/voice.wav
