#!/bin/bash
# rev5.sh N PERS: reconfere os pontos reprovados. 1 Mosin/AK correndo e calma de perto; 2 troca AK->Mosin->AK de lado; 3 agachado de frente e de lado
cd "$(dirname "$0")/.."; P=${2:-quantum}; S="novo;espera 1;semfauna;tp -342 498 0 0"
if [ $1 = 1 ]; then for a in mosin ak; do S="$S;tp -342 498 0 0;arma $a;espera 1.5;filme 120 .95 1.3 1.1;espera .4;foto r${a}0;segura W;segura Shift;espera 1.3;foto r${a}1;filme 170 1. 1.25 1.1;espera .4;foto r${a}2;filme 0 0;espera .4;foto r${a}3;solta W;solta Shift;espera .3"; done; L="rmosin0 rmosin1 rmosin2 rmosin3 + rak0 rak1 rak2 rak3"
elif [ $1 = 2 ]; then S="$S;arma ak;espera 1.6;filme 60 1.6 1.5 1.2;tecla 1 .05;folha r-1 8 .22;espera .8;tecla 2 .05;folha r-2 8 .22"; L=""
else S="$S;arma revolver;espera 1.5;segura CTRL;espera 1.2;filme 180 1.2 1. .8;espera .3;foto ra;filme 90 1.4 1. .7;espera .2;foto rb;mira 1;espera .8;filme 160 1.3 1. .8;espera .2;foto rc;mira 0;arma ak;espera 1.6;filme 170 1.3 1. .8;espera .2;foto rd;filme 70 1.4 1.1 .7;espera .2;foto re;arma mosin;espera 1.6;filme 170 1.3 1. .8;espera .3;foto rf"; L="ra rb rc + rd re rf"; fi
LN=60 TMO=80 bash tools/play.sh "$S;fim" pers=$P | grep -iE "rror|at:"
if [ $1 = 2 ]; then python -c "
from PIL import Image
S=Image.new('RGB',(1520,600)); [S.paste(Image.open(f'shots/r-{i}.png'),(0,300*(i-1))) for i in(1,2)]; S.save('shots/r5_2_$P.jpg')"; else python tools/tiras.py r5_$1_$P.jpg .6 $L; fi
