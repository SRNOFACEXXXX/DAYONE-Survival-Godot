#!/bin/bash
# pers.sh nome -> jogo real com o personagem: 3ª pessoa parado/correndo armado/agachado/deitado e 1ª pessoa -> shots/p_<nome>.jpg
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/.."; n=$1; LN=60 TMO=60 bash tools/play.sh "novo;espera 1;tp -330 474 -90 0;filme 25 1.9;espera .6;foto p0;arma ak;segura W;segura Shift;espera 2;foto p1;solta W;solta Shift;segura CTRL;espera 1.2;foto p2;solta CTRL;tecla Z .1;espera 2.2;foto p3;tecla Z .1;espera 1.8;filme 0 0;espera .5;foto p4;segura W;segura Shift;espera 1.6;foto p5;solta W;solta Shift;espera .5;olha -90 -70;espera .5;foto p6;mira 1;olha -90 0;espera .7;foto p7;fim" pers=$n | grep -iE "error|TREME"
python - $n <<'P'
from PIL import Image
import sys
F=Image.new('RGB',(1920,1080))
for i in range(8): F.paste(Image.open(f'shots/p{i}.png').convert('RGB').resize((480,270)) if 0 else Image.open(f'shots/p{i}.png').convert('RGB').crop((200,0,1400,900)).resize((480,360)),((i%4)*480,i//4*360))
F.crop((0,0,1920,720)).save(f'shots/p_{sys.argv[1]}.jpg',quality=92)
P
