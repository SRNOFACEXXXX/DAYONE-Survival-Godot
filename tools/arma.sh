#!/bin/bash
# filma a arma vista de fora: parado, andando, correndo, mirando, deitado: arma.sh [arma]
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/.."; rm -f shots/g-*.png; A=${1:-ak}
LN=30 TMO=75 bash tools/play.sh "novo;espera 1.5;tp -345 474 -90 0;arma $A;filme 200 2.3;espera .5;folha g-parado 8 .1;segura W;espera 1.2;folha g-andar 8 .13;segura Shift;espera 1.8;folha g-correr 8 .09;solta Shift;solta W;espera .8;filme 60 2.3;folha g-frente 8 .1;clique .5;folha g-tiro 8 .12;espera 1;filme 200 2.3;segura W;segura Shift;espera 1.5;filme 60 2.3;folha g-correrf 8 .09;solta Shift;solta W;espera .8;filme 90 2.6;tecla Z .1;folha g-deita 8 .2;espera .5;segura W;espera .5;folha g-rasteja 8 .18;solta W;clique .3;folha g-tirob 8 .1;tecla Z .1;folha g-levanta 8 .22;info"
python - <<'P'
from PIL import Image,ImageDraw
import os
L=['parado','andar','correr','frente','tiro','correrf','deita','rasteja','tirob','levanta']; F=Image.new('RGB',(1520,300*len(L)))
for i,n in enumerate(L):
    p=f'shots/g-{n}.png'
    if os.path.exists(p): F.paste(Image.open(p),(0,i*300)); ImageDraw.Draw(F).text((4,i*300+4),n,fill=(255,255,0))
F.crop((0,0,1520,1500)).save('shots/g1.jpg'); F.crop((0,1500,1520,3000)).save('shots/g2.jpg')
P
