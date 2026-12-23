#!/bin/bash
# primeira pessoa correndo, quadro a quadro, sem e com arma -> shots/n.jpg
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/.."; LN=60 TMO=50 bash tools/play.sh "novo;espera 1.5;tp -345 474 -90 0;segura W;segura Shift;espera 2.5;folha n-cx 8 .0;solta W;solta Shift;arma ak;segura W;segura Shift;espera 2;folha n-cx2 8 .0;fim" | grep -iE "error|TREME"; python -c "
from PIL import Image
F=Image.new('RGB',(1520,860))
F.paste(Image.open('shots/n-cx.png').convert('RGB'),(0,0)); F.paste(Image.open('shots/n-cx2.png').convert('RGB'),(0,430)); F.save('shots/n.jpg')"
