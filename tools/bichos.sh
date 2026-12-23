#!/bin/bash
# bichos perto da câmera, parados, fugindo e voando -> shots/t.jpg
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/.."; LN=40 bash tools/play.sh "novo;espera 1;luz 1;tp -430 -506 -90 -14;bicho cervo 3.6 -18 0 foto;bicho raposa 2.6 22 0 foto;bicho coelho 1.9 2 0 foto;espera .5;foto a0;espera .25;foto a1;semz;tp -430 -506 90 -5;bicho cervo 9;bicho raposa 6 20;bicho coelho 4 -15;espera .7;foto a2;fauna;espera .5;foto a3;olha 0 25;bicho corvo 9 0 5;bicho gaviao 12 20 7;espera .15;foto a4;espera .3;fauna;foto a5;fim" | tail -12; python - <<'P'
from PIL import Image
F=Image.new('RGB',(1920,720)); 
for i in range(6): F.paste(Image.open(f'shots/a{i}.png').convert('RGB').resize((640,360)),((i%3)*640,i//3*360))
F.save('shots/t.jpg')
P
