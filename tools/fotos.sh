#!/bin/bash
# fotos.sh luz saida "x z yaw pitch" ... até 9 -> shots/<saida>.jpg
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/.."; L=$1; O=$2; shift 2; S="novo;espera 1;luz $L;espera 2.5"; i=0; for p in "$@"; do S="$S;tp $p;espera .8;foto g$i"; i=$((i+1)); done
LN=30 TMO=80 bash tools/play.sh "$S;gpu 1;fim" | grep -v MUNDO; python - $i $O <<'P'
import sys; from PIL import Image
n=int(sys.argv[1]); c=3 if n>4 else 2; w=1920//c; F=Image.new('RGB',(1920,-(-n//c)*(w*9//16)))
for i in range(n): F.paste(Image.open(f'shots/g{i}.png').convert('RGB').resize((w,w*9//16)),(i%c*w,i//c*(w*9//16)))
F.save(f'shots/{sys.argv[2]}.jpg',quality=92)
P
