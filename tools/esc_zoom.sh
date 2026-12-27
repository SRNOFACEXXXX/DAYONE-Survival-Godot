#!/bin/bash
# esc_zoom.sh PEÇA SAIDA "volta/alt x,y,z altura" x4 : 4 recortes numa imagem (B=1 barro)
source "$(dirname "$0")/esc_env.sh"; cd "$RAIZ/escultor/$1"; O=$2; shift 2; P=$(basename "$PWD"); i=0
for a in "$@"; do set -- $a; i=$((i+1)); "$NODE" "$KIT/fotografar.mjs" modelo/$P.glb ${B:+--barro} --saida fotos/z$i --tam 900x900 --vistas $1 --centro $2 --altura $3 | grep ERRO & [ $((i%2)) = 0 ] && wait; done; wait
python -c "
from PIL import Image;import glob,os
o=Image.new('RGB',(1800,1800))
for i in range($i): o.paste(Image.open(max([f for f in glob.glob('fotos/z%d/*.png'%(i+1)) if 'folha' not in f],key=os.path.getmtime)).convert('RGB'),(i%2*900,i//2*900))
o.save('../../shots/esc/$O.jpg',quality=88)"
