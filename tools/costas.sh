#!/bin/bash
# arma guardada em cada situação: costas.sh PERSONAGEM -> shots/ct_PERSONAGEM.jpg
cd "$(dirname "$0")/.."; p=${1:-elias}; n(){ echo "ct$p-$1"; }
S="novo;hora 11;tp -345 474 -90 0;arma ak;espera .5;arma mosin;espera 2.4;guarda;espera 2;filme -90 1.7 1.4;espera .3;foto $(n 0);filme -20 1.7 1.4;espera .2;foto $(n 1);filme 45 1.9 1.4;espera .2;foto $(n 2);filme -90 1.7 1.4;segura CTRL;espera 1;foto $(n 3);solta CTRL;espera .7"
S="$S;tecla 2 .1;espera 1.7;mira 1;espera .6;filme -110 1.5 1.5;espera .1;foto $(n 4);mira 0;tecla 1 .1;espera 3;mira 1;espera .6;foto $(n 5);filme 60 1.3 1.6;espera .1;foto $(n 6);mira 0;espera .3;filme -90 2.2 1.4;segura W;segura Shift;espera 1.5;foto $(n 7);solta Shift;solta W;espera .5"
LN=60 TMO=90 bash tools/play.sh "$S;fim" "pers=$p" 2>&1 | grep -iE "error|costas|at:" | head -12
python - $p <<'P'
from PIL import Image; import sys,os
p=sys.argv[1]; F=Image.new('RGB',(4*480,2*540))
for i in range(8):
    f=f'shots/ct{p}-{i}.png'
    if os.path.exists(f): m=Image.open(f).convert('RGB'); w,h=m.size; F.paste(m.crop(((w-h*8//9)//2,0,(w+h*8//9)//2,h)).resize((480,540)).point(lambda v:min(255,int((v/255)**.75*255))),(i%4*480,i//4*540))
F.save(f'shots/ct_{p}.jpg',quality=90)
P
