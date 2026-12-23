#!/bin/bash
# entra em N casas de cada modelo (padrão 2; 3º argumento limita os modelos: casas.sh 5 f c-vila-verde) e fotografa a primeira: shots/casas.jpg
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/.."; python -c "
import json,glob,os
json.dump({os.path.basename(p)[9:-5]:json.load(open(p)) for p in glob.glob('src_assets/interior_c_*.json')},open('game/w/interior.json','w'))"
LN=30 TMO=115 bash tools/play.sh "novo;espera 1.5;casas ${1:-2} ${2-f} $3"
python - <<'P'
from PIL import Image
N=['casebre','vila','verde','cabana','fazenda','pescador','galpao','alojamento','tijolo','esquina','fabrica','armazem']; F=Image.new('RGB',(1530,12*287))
for i,n in enumerate(N):
    for j,k in enumerate(('fora','dentro','volta')):
        try: F.paste(Image.open(f'shots/casa_c_{n}_{k}.jpg').resize((508,285)),(j*510,i*287))
        except Exception as e: print(n,k,e)
F.save('shots/casas.jpg')
P
