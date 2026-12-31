#!/bin/bash
# filma.sh nome "roteiro" [segundos finais] -> shots/film/nome.mp4 com som, gravado pelo próprio motor a 30 quadros
source "$(dirname "$0")/trava.sh"; cd "$(dirname "$0")/.."; FF=$(ls "$PWD"/.tools/dl_ffmpeg/x/*/bin/ffmpeg.exe); mkdir -p shots/film; cd game
timeout ${TMO:-115} ../.tools/godot/Godot_v4.7.1-stable_win64_console.exe --path . --resolution ${RES:-960x540} --fixed-fps 30 --write-movie ../shots/film/$1.avi -- janela=1 "auto=$2" ${PERS:+pers=$PERS} 2>&1 | grep -E "ERROR|FILME| pos |golpes" | cut -c1-220 | head -20
cd ..; "$FF" -v error -y ${3:+-sseof -$3} -i shots/film/$1.avi -c:v libx264 -profile:v main -pix_fmt yuv420p -crf ${CRF:-27} -c:a aac -b:a 160k -movflags +faststart shots/film/$1.mp4; ls -la shots/film/$1.mp4
