#!/bin/bash
# iPhone / CapCut HDR (HLG, bt2020) footage → natural SDR bt709, tagged. Check first:
#   ffprobe -v error -select_streams v -show_entries stream=color_transfer -of csv=p=0 src.mov   (arib-std-b67 = HDR → run this BEFORE captions)
# usage: hdr2sdr.sh src.mov out.mp4 [extra filter first, e.g. "crop=1026:1824:27:96,scale=1080:1920:flags=lanczos"]
F="[0:v]${3:-null},split[a][b];[a]zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=250,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.6:desat=0,zscale=t=bt709,format=gbrp[x];[b]scale=in_color_matrix=bt2020,format=gbrp,curves=all='0/0 0.25/0.24 0.75/0.82 1/1'[y];[x][y]blend=all_expr='A*0.45+B*0.55',scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709[v]"
ffmpeg -v error -y -i "$1" -filter_complex "$F" -map "[v]" -map "0:a?" -c:v libx264 -preset veryfast -crf 14 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy "$2"
