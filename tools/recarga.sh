#!/bin/bash
# recarga.sh ARMA PERS: recarga vista de fora (perto) e em 1ª pessoa -> shots/rc_PERS_ARMA.jpg ; imprime a dobra do punho
cd "$(dirname "$0")/.."; a=$1; P=${2:-quantum}; S="novo;espera 1;semfauna;tp -342 498 0 0;arma $a;balas 0;espera 1.4;filme ${ANG:-150} .85 1.3 1.2;tecla R .05"
for i in 0 1 2 3 4 5; do S="$S;espera .22;foto rc$i;punho"; done; S="$S;espera 4;balas 0;filme 0 0;espera .4;tecla R .05"; for i in 6 7 8 9 10 11; do S="$S;espera .22;foto rc$i"; done
LN=60 TMO=100 bash tools/play.sh "$S;fim" pers=$P | grep -iE "rror|at:|PUNHO"
python - $P $a <<'P'
import sys; from PIL import Image
S=Image.new('RGB',(1920,1440))
for i in range(12): m=Image.open(f'shots/rc{i}.png').convert('RGB'); m=m.crop((400,0,1200,800)) if i<6 else m.crop((0,0,1600,900)); S.paste(m.resize((640,360) if i>5 else (320,320)),((i%3*640,720+i//3%2*360) if i>5 else (i*320,200)))
S.crop((0,200,1920,1440)).save(f'shots/rc_{sys.argv[1]}_{sys.argv[2]}.jpg')
P
