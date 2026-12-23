#!/bin/bash
# decisão do salto em todas as cercas + saltos de verdade filmados + pulo simples + agachado
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/.."; rm -f shots/s-*.png
LN=45 TMO=85 bash tools/play.sh "novo;espera 1.5;cercas;filme 90 2.6;cerca fence-rail 1 0 s-1;cerca fence-rail 3 1 s-2;cerca fence-wood 2 0 s-3;cerca barrier-a 1 1 s-4;filme 180 2.3;tp -345 474 -90 0;espera .4;tecla SPACE .05;folha s-5 8 .13;segura W;segura Shift;espera 1.3;tecla SPACE .05;folha s-6 8 .11;solta Shift;segura CTRL;espera .9;pe agfrente 1;folha s-7 8 .15;solta W;segura D;espera .7;pe agdir 1;folha s-8 8 .15;solta D;segura S;espera .7;pe agtras 1;folha s-9 8 .15;solta S;solta CTRL"
python - <<'P'
from PIL import Image,ImageDraw
import os
F=Image.new('RGB',(1520,2700))
for i in range(9):
    p=f'shots/s-{i+1}.png'
    if os.path.exists(p): F.paste(Image.open(p),(0,i*300)); ImageDraw.Draw(F).text((4,i*300+4),['cerca andando','cerca correndo','tábua 2 m','mureta correndo','pulo','pulo correndo','agf','agd','agt'][i],fill=(255,255,0))
F.crop((0,0,1520,1200)).save('shots/s1.jpg'); F.crop((0,1200,1520,2700)).save('shots/s2.jpg')
P
