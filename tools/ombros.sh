#!/bin/bash
# ombros.sh: ombros, pescoço e cabeça de perto, por trás e de lado, sem arma: parado, andando, trotando, correndo -> shots/omb.jpg
cd "$(dirname "$0")/.."; S="novo;hora 11;semfauna;tp -342 498 0 0;guarda;filme 0 1.15 1.55 1.35;espera .5;folha q1 8 .35;filme 90 1.15 1.45 1.35;segura W;espera .8;folha q2 8 .12;tp -342 498 0 0;filme 20 1.2 1.5 1.35;segura Shift;espera 1;folha q3 8 .09;tp -342 498 0 0;filme 90 1.3 1.4 1.3;espera 1.4;folha q4 8 .08;solta Shift;solta W;tp -342 498 0 0;filme 180 1.15 1.5 1.35;espera 1;folha q5 8 .3"
LN=30 TMO=80 bash tools/play.sh "$S;fim" pers=vigia | grep -iE "error|at:"
python - <<'P'
from PIL import Image
F=Image.new('RGB',(1520,1500)); [F.paste(Image.open(f'shots/q{i+1}.png'),(0,300*i)) for i in range(5)]; F.point(lambda v:min(255,int((v/255)**.8*255))).save('shots/omb.jpg',quality=90)
P
