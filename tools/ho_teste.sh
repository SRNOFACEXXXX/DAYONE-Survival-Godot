#!/bin/bash
# ho_teste.sh [i]: (i = importa e refaz a cena antes) homem de perto nas posições que mais deformam -> shots/perto.jpg e shots/zz.jpg
cd "$(dirname "$0")/.."; source tools/trava.sh
if [ "$1" = i ]; then bash tools/importa.sh; (cd game; timeout 200 ../.tools/godot/Godot_v4.7.1-stable_win64_console.exe --headless --path . -s res://ferr/ho_jogo.gd 2>&1 | grep -E "salvou|rror"); fi
S="novo;hora 11;semfauna;tp -342 498 0 0;espera 1.4;filme 180 .75 1.6 1.6;espera .4;foto p0;filme 90 .7 .95 .85;espera .4;foto p1;arma ak;espera 2.5;filme 180 .9 1.4 1.3;espera .3;foto p2;mira 1;filme 90 .9 1.4 1.3;espera .7;punho;foto p3;filme 200 .9 1.5 1.3;espera .3;foto p4;filme -60 .9 1.5 1.3;espera .3;foto p5;mira 0;arma revolver;espera 2.5;mira 1;filme 90 .9 1.4 1.3;espera .8;punho;foto p6;filme 200 .9 1.5 1.3;espera .3;foto p7;filme 40 1.3 1.5 1.2;espera .3;foto p8"
LN=30 TMO=85 bash tools/play.sh "$S;fim" pers=homem | grep -iE "error|at:|PUNHO"; python tools/tiras.py perto.jpg .6 p0 p1 p2 + p3 p4 p5 + p6 p7 p8
python - <<'P'
from PIL import Image
F=Image.new('RGB',(2000,1500))
for i,(n,b) in enumerate((('p3',(550,150,1150,600)),('p4',(400,150,1000,600)),('p6',(700,150,1300,600)),('p7',(500,150,1100,600)))): F.paste(Image.open(f'shots/{n}.png').convert('RGB').crop(b).resize((1000,750)),(i%2*1000,i//2*750))
F.save('shots/zz.jpg',quality=90)
P
