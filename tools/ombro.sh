#!/bin/bash
# ombro.sh [arma 1|2] [angulo]: ombro direito de perto ao sacar (cima) e guardar (baixo) -> shots/om.jpg
cd "$(dirname "$0")/.."; a=${1:-1}; S="novo;hora 11;tp -342 498 0 0;tecla $a .1;espera 2.2;guarda;espera 1.6;filme ${2:-160} 1.25 1.6 1.4"
i=0; for t in "0.10 .45" "0.20 .60" "0.30 .75" "0.42 .90"; do set -- $t; S="$S;tecla $a .1;espera $1;foto oa$i;espera 1.6;larga;espera $2;foto ob$i;espera 1.6"; i=$((i+1)); done
LN=30 TMO=80 bash tools/play.sh "$S;fim" pers=vigia | grep -iE "error|at:"
python - <<'P'
from PIL import Image
F=Image.new('RGB',(1920,1160))
for r,c in enumerate('ab'):
    for i in range(4): m=Image.open(f'shots/o{c}{i}.png').convert('RGB'); w,h=m.size; F.paste(m.crop((int(w*.27),0,int(w*.73),int(h*.985))).resize((480,578)),(i*480,r*580))
F.save('shots/om.jpg',quality=88)
P
