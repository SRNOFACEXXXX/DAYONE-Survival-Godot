#!/bin/bash
# filma e mede todos os movimentos: mov.sh [x z yaw]
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/.."; P="${1:--345} ${2:-474} ${3:--90}"; rm -f shots/m-*.png
LN=30 TMO=80 bash tools/play.sh "novo;espera 1.5;tp $P 0;filme 180 2.3;segura W;espera 1;pe andar 1.5;folha m-andar 8 .13;segura Shift;espera 1;pe correr 1.5;folha m-correr 8 .09;solta Shift;solta W;espera .6;segura S;espera .8;pe tras 1.5;folha m-tras 8 .15;solta S;segura D;espera .8;pe dir 1.2;folha m-dir 8 .15;solta D;segura A;espera .8;pe esq 1.2;folha m-esq 8 .15;segura W;espera .8;pe diag 1.2;folha m-diag 8 .13;solta A;solta W;segura CTRL;espera .8;segura W;espera .8;pe agfrente 1.5;folha m-agf 8 .15;solta W;segura D;espera .8;pe agdir 1.5;folha m-agd 8 .15;solta D;segura S;espera .8;pe agtras 1.5;folha m-agt 8 .15;solta S;solta CTRL"
python - <<'P'
from PIL import Image,ImageDraw
import os
L=['andar','correr','tras','dir','esq','diag','agf','agd','agt']; F=Image.new('RGB',(1520,300*len(L)))
for i,n in enumerate(L):
    p=f'shots/m-{n}.png'
    if os.path.exists(p): F.paste(Image.open(p),(0,i*300)); ImageDraw.Draw(F).text((4,i*300+4),n,fill=(255,255,0))
F.crop((0,0,1520,1500)).save('shots/m1.jpg'); F.crop((0,1500,1520,2700)).save('shots/m2.jpg')
P
