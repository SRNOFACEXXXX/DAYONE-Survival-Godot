#!/bin/bash
# guardar e sacar em quadros: saque.sh PERSONAGEM ARMA(1 mosin|2 ak|3 revólver) ANGULO -> shots/sq_P_A_ANG.jpg (cima: sacar, baixo: guardar)
cd "$(dirname "$0")/.."; p=${1:-elias}; a=${2:-1}; g=${3:-0}; case $a in 1) n=mosin;; 2) n=ak;; 3) n=revolver;; esac
S="novo;hora 11;tp -345 474 -90 0;arma $n;espera 2;guarda;espera 2;filme $g 1.55 1.45"
for i in 0 1 2 3 4 5 6 7; do S="$S;tecla $a .1;espera $(python -c "print(round(.02+$i*.13,2))");foto sq$i;espera 1.5;larga;espera $(python -c "print(round(.08+$i*.14,2))");foto sr$i;espera 1.6"; done
LN=40 TMO=110 bash tools/play.sh "$S;fim" "pers=$p" 2>&1 | grep -iE "error|at:" | head
python - $p $a $g <<'P'
from PIL import Image; import sys
F=Image.new('RGB',(8*240,2*420))
for r,c in enumerate('qr'):
    for i in range(8): m=Image.open(f'shots/s{c}{i}.png').convert('RGB'); w,h=m.size; F.paste(m.crop((int(w/2-h*.27),0,int(w/2+h*.27),int(h*.945))).resize((240,420)).point(lambda v:min(255,int((v/255)**.7*255))),(i*240,r*420))
F.save('shots/sq_%s_%s_%s.jpg'%tuple(sys.argv[1:]),quality=90)
P
