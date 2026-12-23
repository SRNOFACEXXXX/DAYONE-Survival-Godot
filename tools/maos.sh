#!/bin/bash
# vigia as mãos: maos.sh [ak|mosin|revolver|nada] [personagem] -> shots/maos_<arma>.jpg   (uma arma por vez, ~40 s)
cd "$(dirname "$0")/.."; source tools/trava.sh; rm -f shots/mao[0-9][0-9].png; a=${1:-ak}; S="novo;espera 1;luz 1;semfauna;tp -430 -506 -90 0"
if [ $a = nada ]; then S="$S;guarda;maos nada-parado .5;olha -90 -75;maos nada-baixo .5;olha -90 0;segura W;segura Shift;maos nada-corre 1.5;tecla SPACE .05;maos nada-pulo 1.2;solta Shift;solta W;segura CTRL;maos nada-agacha 1;solta CTRL;tecla Z .1;maos nada-deita 2;segura W;maos nada-rasteja 1.5;solta W;olha -90 -40;maos nada-rastbaixo .5"
else S="$S;arma $a;maos $a-parado .5;olha -90 -70;maos $a-baixo .5;olha -90 60;maos $a-cima .5;olha -90 0;segura W;segura Shift;maos $a-corre 1.3;solta Shift;solta W;maos $a-para .7;mira 1;maos $a-mira .7;clique .1;maos $a-tiro 1.5;mira 0;tecla R .1;maos $a-recarga 4;tecla Z .1;maos $a-deita 1.8;olha -90 -40;maos $a-deitbaixo .5"; fi
LN=200 TMO=80 bash tools/play.sh "$S;fim" "pers=${2:-quantum}" | grep -E "MAOS|rror" | sed 's/^ *1 //'
python - $a <<'P'
from PIL import Image,ImageDraw; import glob,sys
f=sorted(glob.glob('shots/mao[0-9][0-9].png'))
if not f: sys.exit('sem fotos')
F=Image.new('RGB',(3*640,-(-len(f)//3)*360))
for i,x in enumerate(f): m=Image.open(x).convert('RGB'); ImageDraw.Draw(m).text((5,5),str(i),fill=(255,0,0)); F.paste(m,(i%3*640,i//3*360))
F.save(f'shots/maos_{sys.argv[1]}.jpg',quality=90)
P
