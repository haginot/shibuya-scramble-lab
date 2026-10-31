#!/bin/bash
# usage: shake.sh IN SS DUR OUT   (720x1280 -> 1080x1920 30fps, handheld shake + sway + slow push-in, top blur for signage)
IN=$1; SS=$2; D=$3; OUT=$4
ffmpeg -y -loglevel error -ss $SS -t $D -i "$IN" -an -filter_complex \
"[0:v]fps=30,scale=1296:2304:flags=lanczos,rotate='0.012*sin(2*PI*0.55*t)+0.004*sin(2*PI*2.3*t)':ow=iw:oh=ih:c=black@0,\
crop=1080:1920:x='108+34*sin(2*PI*0.7*t)+9*sin(2*PI*3.1*t)':y='192+46*sin(2*PI*0.5*t+1)+11*sin(2*PI*3.7*t)',\
split[a][b];[b]gblur=sigma=14,format=yuva420p,geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*clip((0.16*H-Y)/(0.10*H),0,1)'[bb];[a]format=yuva420p[aa];[aa][bb]overlay=0:0,noise=alls=3:allf=t,format=yuv420p[v]" -map '[v]' -c:v libx264 -crf 18 -pix_fmt yuv420p "$OUT"
