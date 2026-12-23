#!/bin/bash
# foto rápida do cômodo de 9 modelos de casa (sem andar): dentro.sh [luz] [semente] -> shots/d.jpg
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/.."; R=$(python - ${2:-1} <<'P'
import json,math,sys; sys.path.insert(0,'tools'); import bl_porta_dados as D; import random
random.seed(int(sys.argv[1])); W=json.load(open('game/w/world.json'))
for i,n in enumerate(['c_vila','c_verde','c_fazenda','c_pescador','c_alojamento','c_tijolo','c_esquina','c_fabrica','c_casebre']):
    p=random.choice([q for q in W['props'] if q[0]==n]); d=D.CASA[n]; s=d.get('esc',1)*p[5]; r=max(d['salas'],key=lambda r:(r[1]-r[0])*(r[3]-r[2])); bx,by=r[0]+.18*(r[1]-r[0]),r[2]+.15*(r[3]-r[2]); tx,ty=r[0]+.75*(r[1]-r[0]),r[2]+.9*(r[3]-r[2]); c,q=math.cos(p[4]),math.sin(p[4]); f=lambda x,y:(p[1]+(x*c-y*q)*s,p[3]+(-x*q-y*c)*s); a=f(bx,by); b=f(tx,ty); yaw=math.degrees(math.atan2(-(b[0]-a[0]),-(b[1]-a[1])))
    print(f'tp {a[0]:.2f} {a[1]:.2f} {yaw:.0f} 0;espera .7;foto g{i}',end=';')
P
); LN=30 TMO=70 bash tools/play.sh "novo;espera 1;luz ${1:-1};espera 2;${R}fim" | grep -v MUNDO
python - <<'P'
from PIL import Image
F=Image.new('RGB',(1920,1080))
for i in range(9): F.paste(Image.open(f'shots/g{i}.png').convert('RGB').resize((640,360)),((i%3)*640,i//3*360))
F.save('shots/d.jpg',quality=92)
P
