#!/bin/bash
V=/root/.claude/uploads/1df409c3-11f1-5267-9644-570b684d76f5/22232b80-09_10_pervane.mp4
F=/usr/share/fonts/opentype/inter/Inter-Black.otf
[ -f $F ] || F=/usr/share/fonts/opentype/inter/Inter-Bold.otf
D=$(cd "$(dirname "$0")" && pwd)
# hook cards pop on "Pervane", "Gemiyi" and "kim"
read T1 T2 T3 < <(python3 -I -c "import json;w=json.load(open('$D/audio/timing.json'))['hook'];t=[w['start']+x[1] for x in w['words']];print(round(t[0],2),round(t[3],2),round(t[5],2))")
OUT=${1:-/home/user/pervane_3d.mp4}
ffmpeg -v error -y -i $V -framerate 30 -i "$D/frames/bands/%05d.png" -framerate 30 -i "$D/frames/hook/%05d.png" -framerate 30 -start_number 119 -i "$D/frames/panel/%05d.png" -framerate 30 -start_number 120 -i "$D/frames/captions/%05d.png" -i "$D/audio/voice.wav" -i "$D/audio/music.wav" -framerate 30 -start_number 150 -i "$D/frames/cut/%05d.png" -framerate 30 -start_number 300 -i "$D/frames/cut/%05d.png" -framerate 30 -start_number 450 -i "$D/frames/cut/%05d.png" -framerate 30 -start_number 600 -i "$D/frames/cut/%05d.png" -framerate 30 -start_number 750 -i "$D/frames/cut/%05d.png" -framerate 30 -start_number 900 -i "$D/frames/cut/%05d.png" -framerate 30 -start_number 1050 -i "$D/frames/cut/%05d.png" -framerate 30 -start_number 1200 -i "$D/frames/cut/%05d.png" -i "$D/audio/sfx.wav" -framerate 30 -start_number 1062 -i "$D/frames/cut/%05d.png" -loop 1 -framerate 30 -t 0.6 -i "$D/frames/cut/01062.png" -filter_complex "
[0:v]scale=in_range=pc:flags=accurate_rnd+full_chroma_int,format=rgb24[o];
[2:v]format=rgb24,
 drawbox=x=0:y=0:w=iw:h=ih:color=black@0.18:t=fill,
 drawtext=fontfile=$F:text='SUYU İTİYOR':fontsize='min(130\,60+70*(t-$T1)/0.12)':fontcolor=white:borderw=6:bordercolor=black:x=(w-text_w)/2:y=900:enable='gte(t,$T1)',
 drawtext=fontfile=$F:text='GEMİYİ KİM':fontsize='min(130\,60+70*(t-$T2)/0.12)':fontcolor=0xffc22e:borderw=6:bordercolor=black:x=(w-text_w)/2:y=1080:enable='gte(t,$T2)',
 drawtext=fontfile=$F:text='İTİYOR?':fontsize='min(130\,60+70*(t-$T3)/0.12)':fontcolor=white:borderw=6:bordercolor=black:x=(w-text_w)/2:y=1290:enable='gte(t,$T3)',
 drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='between(t,0.5,0.56)'[hook];
[3:v]setpts=PTS+119/30/TB,format=rgb24[pn];
[o][pn]overlay=0:430:enable='between(t,3.95,40.4)'[o1];
[4:v]setpts=PTS+120/30/TB,format=rgba[cp];
[o1][cp]overlay=0:1170:enable='between(t,4.0,40.35)'[o2];
[o2][hook]overlay=0:0:enable='lt(t,4)',
 drawtext=fontfile=$F:text='Pervane kaç kanatlı olmalı?':fontsize=52:fontcolor=white:x=(w-text_w)/2:y=410:enable='gte(t,44)',
 drawtext=fontfile=$F:text='3 mü, 5 mi?':fontsize=92:fontcolor=0xf5a524:x=(w-text_w)/2:y=485:enable='gte(t,44)',
 drawtext=fontfile=$F:text='Cevabını yoruma yaz':fontsize=58:fontcolor=0x0a1220:box=1:boxcolor=0xf5a524:boxborderw=26:x=(w-text_w)/2:y=1020:enable='gte(t,44)',
format=rgb24[pre];
[7:v]setpts=PTS+150/30/TB,format=rgb24[k0];[pre][k0]overlay=0:0:enable='between(t,5,6.4)'[c0];
[8:v]setpts=PTS+300/30/TB,format=rgb24[k1];[c0][k1]overlay=0:0:enable='between(t,10,11.4)'[c1];
[9:v]setpts=PTS+450/30/TB,format=rgb24[k2];[c1][k2]overlay=0:0:enable='between(t,15,16.4)'[c2];
[10:v]setpts=PTS+600/30/TB,format=rgb24[k3];[c2][k3]overlay=0:0:enable='between(t,20,21.4)'[c3];
[11:v]setpts=PTS+750/30/TB,format=rgb24[k4];[c3][k4]overlay=0:0:enable='between(t,25,26.4)'[c4];
[12:v]setpts=PTS+900/30/TB,format=rgb24[k5];[c4][k5]overlay=0:0:enable='between(t,30,31.4)'[c5];
[13:v]setpts=PTS+1050/30/TB,format=rgb24[k6];[c5][k6]overlay=0:0:enable='between(t,35,36.4)'[c6];
[14:v]setpts=PTS+1200/30/TB,format=rgb24[k7];[c6][k7]overlay=0:0:enable='between(t,40,41.4)'[c7];
[16:v]trim=end_frame=15,format=rgb24[tz];[c7][tz]overlay=0:0:enable='lt(t,0.5)'[c8];
[17:v]format=rgba,fade=in:st=0:d=0.28:alpha=1,setpts=PTS+47.62/TB[lp];[c8][lp]overlay=0:0:enable='gte(t,47.62)':eof_action=pass[c9];
[c9]drawtext=fontfile=$F:text='2.500 vs 90':fontsize='min(150\,70+80*(t-30.15)/0.12)':fontcolor=0xffc22e:borderw=7:bordercolor=black:x=(w-text_w)/2:y=860:enable='between(t,30.15,31.3)',
 drawtext=fontfile=$F:text='METALİ YİYOR':fontsize='min(130\,60+70*(t-35.35)/0.12)':fontcolor=white:borderw=7:bordercolor=black:x=(w-text_w)/2:y=1180:enable='between(t,35.35,36.35)',format=yuv420p[v];
[6:a]loudnorm=I=-36:TP=-9,volume=1[m];[15:a]volume=0.7[fx];[5:a][m][fx]amix=inputs=3:normalize=0:duration=first[a]
" -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$OUT" && ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
