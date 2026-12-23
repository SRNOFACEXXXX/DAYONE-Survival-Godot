#!/bin/bash
# transposição filmada de lado e em primeira pessoa (com e sem arma)
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/.."; rm -f shots/s-*.png
LN=30 TMO=100 bash tools/play.sh "novo;espera 1.5;filme 90 2.4;cerca fence-rail 1 0 s-1;cerca fence-rail 6 1 s-2;cerca fence-wood 2 0 s-3;cerca fence-wood 9 1 s-4;cerca sacos 1 0 s-5;filme 0 0;cerca fence-rail 1 0 s-6;cerca barrier-a 1 1 s-7;arma ak;cerca fence-rail 6 1 s-8;cerca fence-wood 2 0 s-9;tecla 1;filme 200 2.4;tp -345 474 -90 0;espera .3;gira 360 2;folha s-10 8 .26;espera .4;segura W;espera .8;gira 180 .7;folha s-11 8 .13;segura Shift;espera 1;gira -90 .5;folha s-12 8 .1;solta Shift;solta W;segura D;segura Shift;espera .7;folha s-13 8 .11;pe trotelado .8"
python - <<'P'
from PIL import Image,ImageDraw
import os
for a,b,h,o in((1,6,300,'s1'),(6,10,428,'s2'),(10,14,300,'s3')):
    F=Image.new('RGB',(1520,h*(b-a)))
    for i in range(a,b):
        p=f'shots/s-{i}.png'
        if os.path.exists(p): F.paste(Image.open(p),(0,(i-a)*h)); ImageDraw.Draw(F).text((4,(i-a)*h+4),str(i),fill=(255,255,0))
    F.save(f'shots/{o}.jpg')
P
