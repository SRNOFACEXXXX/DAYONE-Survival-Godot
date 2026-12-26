#!/bin/bash
# pulo2.sh PERS N: só uma parte do pulos.sh (1 cercas, 2 pulos e rolamento) -> shots/pu_N.jpg (~40 s)
cd "$(dirname "$0")/.."; P=${1:-quantum}; S="novo;espera 1;semfauna;filme 90 2.6"
if [ "$2" = 1 ]; then S="$S;cerca fence-rail 1 0 u-1;cerca fence-rail 3 1 u-2;cerca fence-wood 2 0 u-3;cerca barrier-a 1 1 u-4"
else S="$S;filme 180 2.3;tp -342 470 0 0;espera .4;tecla SPACE .05;folha u-1 8 .13;segura W;espera .9;tecla SPACE .05;folha u-2 8 .12;segura Shift;espera 1.2;tecla SPACE .05;folha u-3 8 .16;solta Shift;solta W;espera .5;segura W;segura Shift;espera 2.6;folha u-4 8 .08;solta Shift;solta W;folha u-5 8 .1"; fi
LN=60 TMO=75 bash tools/play.sh "$S;fim" pers=$P | grep -E "rror|SALTO|at:"; python -c "
from PIL import Image
I=[Image.open(f'shots/u-{i}.png') for i in range(1,5 if '$2'=='1' else 6)]; S=Image.new('RGB',(1520,300*len(I))); [S.paste(x,(0,300*k)) for k,x in enumerate(I)]; S.save('shots/pu_$2.jpg')"
