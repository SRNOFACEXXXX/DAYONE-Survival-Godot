#!/bin/bash
# escorregão do pé andando e trotando de lado, na pista plana: lado.sh
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/.."; LN=40 TMO=75 bash tools/play.sh "novo;espera 1.5;filme 180 2.3;tp -470 -506 0 0;segura D;segura Shift;espera 1.2;pe trotedir 3;folha s-1 8 .08;solta D;espera .5;segura A;espera 1.2;pe troteesq 3;folha s-2 8 .08;solta Shift;espera .8;pe andaesq 2;folha s-3 8 .12;solta A;segura D;espera 1;pe andadir 2;folha s-4 8 .12;segura W;espera .8;pe diag 2;solta W;segura CTRL;espera 1;pe agdir 3;solta CTRL;solta D;espera .5;segura W;espera 1;pe andar 2;segura Shift;espera 1;pe correr 2" 2>&1 | grep -E " PE |rror" | cut -c1-240
python -c "
from PIL import Image
F=Image.new('RGB',(1520,1200))
for i in range(4): F.paste(Image.open(f'shots/s-{i+1}.png').convert('RGB'),(0,i*300))
F.save('shots/lado.jpg')"
