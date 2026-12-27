#!/bin/bash
# folha_mov.sh CLIPE_GIRO CADA COLUNASxLINHAS [largura] -> shots/ferrao/folha_CLIPE_GIRO.jpg
cd "$(dirname "$0")/../shots/ferrao"; ../../.tools/dl_ffmpeg/x/ffmpeg-9.1-essentials_build/bin/ffmpeg.exe -v error -y -start_number 0 -i f/$1_%03d.jpg -vf "select='not(mod(n,$2))',scale=${4:-480}:-1,tile=$3" -frames:v 1 folha_$1.jpg
