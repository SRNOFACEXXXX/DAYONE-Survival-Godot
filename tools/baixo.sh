#!/bin/bash
# baixo.sh: olhando para baixo pelos próprios olhos, sem arma, mosin, ak e revólver -> shots/bx.jpg
cd "$(dirname "$0")/.."; S="novo;hora 11;tp -342 498 0 0;guarda;espera 1.5;olha 0 -45;espera .7;foto x1;olha 0 -60;espera .7;foto x2;olha 0 -72;espera .7;foto x3;olha 0 -84;espera .7;foto x4;tecla 1 .1;espera 2.6;foto x5;olha 0 -60;espera .7;foto x6;tecla 2 .1;espera 2.6;olha 0 -75;espera .7;foto x7;tecla 3 .1;espera 2.6;foto x8;tecla w .8;foto x9"
LN=30 TMO=80 bash tools/play.sh "$S;fim" pers=vigia | grep -iE "error|at:"
python tools/tiras.py bx.jpg .5 x1 x2 x3 + x4 x5 x6 + x7 x8 x9
