#!/bin/bash
# personagem parado, girando e com revólver, de corpo inteiro e com os pés de perto: parado.sh PERS -> shots/pr_PERS.jpg
cd "$(dirname "$0")/.."; p=${1:-elias}
LN=60 TMO=100 bash tools/play.sh "novo;hora 11;tp -352 474 -90 0;guarda;filme 0 1.5 1. .95;espera 1.5;pernas parado 1;folha pr1 8 .4;filme 90 1.5 1.;espera .3;foto prp0;filme 45 .8 .5 .12;espera .2;foto prp1;filme 90 .8 .5 .12;espera .2;foto prp2;filme 45 1.7 1.3 .8;gira 180 2;folha pr2 8 .22;gira 90 .5;folha pr3 8 .11;gira -360 1.1;folha pr4 8 .14;gira 300 1.5;pernas giroE 1.6;gira -120 .4;pernas giroD 1.2;segura CTRL;espera 1;gira 180 1.3;folha pr5 8 .17;solta CTRL;espera .8;tecla 3 .1;espera 2;filme 0 1.6 1.2;espera .3;segura W;espera .8;pernas andando 1;folha pr6 8 .13;segura Shift;espera 1.6;pernas correndo .8;folha pr7 8 .1;fim" pers=$p 2>&1 | grep -iE "error|at:|PERNAS"
python - $p <<'P'
from PIL import Image; import sys
I=[Image.open(f'shots/pr{n}.png').convert('RGB') for n in range(1,8)]; F=Image.new('RGB',(1520,300*7+285))
for k,i in enumerate(I): F.paste(i,(0,300*k))
for k in range(3): F.paste(Image.open(f'shots/prp{k}.png').convert('RGB').resize((506,285)),(507*k,2100))
F.point(lambda v:min(255,int((v/255)**.7*255))).save(f'shots/pr_{sys.argv[1]}.jpg',quality=90)
P
