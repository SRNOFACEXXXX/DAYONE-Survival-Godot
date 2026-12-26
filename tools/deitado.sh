#!/bin/bash
# deitado.sh: corpo deitado com cada arma e sem arma, e rastejando -> shots/de.jpg
cd "$(dirname "$0")/.."; S="novo;hora 11;tp -342 498 0 0;tecla 2 .1;espera 2;tecla z .1;espera 2.3"
S="$S;filme -90 1.9 .35 .25;espera .4;foto d1;filme 150 1.7 .7 .3;espera .3;foto d2;filme 60 1.7 1.0 .3;espera .3;foto d3;tecla 1 .1;espera 2.6;filme -90 1.9 .35 .25;espera .2;foto d4;tecla 3 .1;espera 2.6;foto d5;guarda;espera 2;foto d6;tecla w .7;foto d7;filme 90 1.9 .35 .25;tecla w .5;foto d8;tecla w .4;foto d9"
LN=30 TMO=80 bash tools/play.sh "$S;fim" pers=vigia | grep -iE "error|at:"
python - <<'P'
from PIL import Image
F=Image.new('RGB',(1860,1170))
for i in range(9): m=Image.open(f'shots/d{i+1}.png').convert('RGB'); w,h=m.size; F.paste(m.crop((int(w*.06),int(h*.30),int(w*.94),h)).resize((620,390-5)),(i%3*620,i//3*390))
F.save('shots/de.jpg',quality=88)
P
