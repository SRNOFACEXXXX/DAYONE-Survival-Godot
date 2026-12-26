#!/bin/bash
# fotos da segunda revisão: pose parada ao longo do tempo, giro de perto, agachado, rampa, degrau -> shots/rva.jpg rvb.jpg
cd "$(dirname "$0")/.."; source tools/trava.sh; p=${1:-vigia}
S="novo;hora 11;tp -345 474 -90 0;guarda;filme 180 1.7 1.3 .95;espera 3;foto ra0;espera 5;foto ra1;espera 5;foto ra2;filme 120 1.7 1.3 .95;espera 4;foto ra3;filme 60 1.7 1.3 .95;espera 4;foto ra4;filme 160 1.1 .9 .5;segura CTRL;espera 1.2;foto ra5;solta CTRL;espera .6"
LN=30 TMO=80 bash tools/play.sh "$S;fim" pers=$p 2>&1 | grep -iE "error|at:"
S="novo;hora 11;tp -397.51 463.05 -90 0;guarda;filme 100 1. .7 .35;espera 1.5;foto rb0;tp -335.42 461.8 0 0;espera 1.5;foto rb1;filme 190 1. .7 .35;espera .3;foto rb2;tp -345 474 -90 0;filme 180 1.3 .9 .5;espera 1;gira 180 .8;filme 20 1.2 .8 .4;foto rb3;gira 360 .5;foto rb4;espera .15;foto rb5"
LN=30 TMO=70 bash tools/play.sh "$S;fim" pers=$p 2>&1 | grep -iE "error|at:"
python tools/tiras.py rva.jpg .55 ra0 ra1 ra2 + ra3 ra4 ra5; python tools/tiras.py rvb.jpg .55 rb0 rb1 rb2 + rb3 rb4 rb5
