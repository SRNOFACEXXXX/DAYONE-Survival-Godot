#!/bin/bash
# primeira pessoa: parado e correndo com cada arma, olhar para baixo, deitado -> shots/f.jpg
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/.."; S="novo;espera 1.5"; I=0
for a in ak mosin revolver; do S="$S;tp -345 474 -90 0;arma $a;espera .3;foto f$I;segura W;segura Shift;espera 2;foto f$((I+1));solta W;solta Shift;espera .5"; I=$((I+2)); done
LN=40 TMO=65 bash tools/play.sh "$S;mira 1;espera .5;foto f6;mira 0;olha -90 -65;espera .4;foto f7;olha -90 0;arma ak;tecla Z .1;espera 1.9;foto f8;fim" | grep -iE "error|TREME"
python - <<'P'
from PIL import Image
F=Image.new('RGB',(2040,1146))
for i in range(9): F.paste(Image.open(f'shots/f{i}.png').convert('RGB').resize((680,382)),((i%3)*680,i//3*382))
F.save('shots/f.jpg')
P
