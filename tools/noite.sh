#!/bin/bash
# noite: rua com postes, casa acesa por fora e por dentro, vila de longe -> shots/n.jpg
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/.."; L=${1:-10}; S="novo;espera 1;luz $L;espera 3"; i=0
for p in "-372 474 -90 0" "-330 480 60 3" "-277 470 0 6" "-60 -20 180 0" "-392 -440 0 0" "530 80 0 0" "-100 445 0 0" "-250 505 20 4" "-480 -40 0 2"; do S="$S;tp $p;espera .9;foto g$i"; i=$((i+1)); done
LN=30 TMO=75 bash tools/play.sh "$S;gpu 1;fim" | grep -vE "MUNDO"
python - <<'P'
from PIL import Image
F=Image.new('RGB',(1920,1080))
for i in range(9): F.paste(Image.open(f'shots/g{i}.png').convert('RGB').resize((640,360)),((i%3)*640,i//3*360))
F.save('shots/n.jpg',quality=92)
P
