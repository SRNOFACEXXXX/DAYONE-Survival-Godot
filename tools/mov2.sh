#!/bin/bash
# mov2.sh ARMA ANG [args]: todas as direções, em pé e agachado -> shots/n1.jpg (folhas de 8 quadros) + números do pé
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/.."; A=${1:-nada}; G=${2:-150}; AR="guarda"; [ $A != nada ] && AR="arma $A;espera 1.4"
S="novo;hora 11;tp -345 474 -90 0;$AR;filme $G 1.9 1.2 .92;espera .6;folha n-0parado 8 .3;segura W;espera .9;pe andar .9;folha n-1andar 8 .13;segura Shift;espera 1.;folha n-2trote 8 .09;solta Shift;solta W;espera .7;folha n-3para 8 .1;segura S;espera .8;pe tras .9;folha n-4tras 8 .14;solta S;segura D;espera .8;pe dir .9;folha n-5dir 8 .14;segura W;espera .6;pe diag .9;folha n-6diag 8 .13;segura Shift;espera .9;folha n-7diagcorre 8 .09;solta W;espera .7;pe ladocorre .7;folha n-8ladocorre 8 .09;solta Shift;solta D;segura CTRL;espera 1.1;folha n-9agparado 8 .1;segura W;espera .8;pe agf .9;folha n-Aagf 8 .14;solta W;segura A;espera .8;folha n-Bage 8 .14;solta A;solta CTRL"
LN=60 TMO=100 bash tools/play.sh "$S;fim" $3 2>&1 | grep -iE "error|at:|PE "
python - <<'P'
from PIL import Image,ImageDraw; import glob,os
f=sorted(glob.glob('shots/n-*.png')); F=Image.new('RGB',(1520,300*6))
for w in (0,1):
    for i,n in enumerate(f[w*6:w*6+6]): F.paste(Image.open(n),(0,i*300)); ImageDraw.Draw(F).text((4,i*300+4),os.path.basename(n)[2:-4],fill=(255,255,0))
    F.point(lambda v:min(255,int((v/255)**.75*255))).save(f'shots/n{w+1}.jpg',quality=88)
P
