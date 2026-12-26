#!/bin/bash
# armas.sh ARMA: calma, pronta, mira e corrida vistas de fora + olhos -> shots/ar_ARMA.jpg (uma arma por vez, ~40 s)
cd "$(dirname "$0")/.."; a=${1:-ak}; X=${2:--342}; Z=${3:-498}
S="novo;hora 11;semfauna;tp $X $Z 0 0;arma $a;espera 1.3;filme 180 1.3 1.35 1.2;espera .4;foto w0;filme -90 1.3 1.35 1.2;espera .2;foto w1;filme 90 1.3 1.35 1.2;espera .2;foto w2;filme 20 1.6 1.5 1.2;espera .2;foto w3"
S="$S;filme 180 1.3 1.35 1.25;mira 1;espera .8;foto w4;filme -90 1.3 1.35 1.25;espera .2;foto w5;filme 90 1.3 1.35 1.25;espera .2;foto w6;olha 0 -30;espera .4;foto w7;mira 0;olha 0 0;espera .4;filme 180 1.3 1.35 1.2;foto w8;segura CTRL;filme 120 1.6 1.2 .8;espera 1;foto w9;solta CTRL;espera .8;segura W;filme 150 1.6 1.3 1.1;espera .8;foto wa;segura Shift;espera 1.2;foto wb;solta W;solta Shift;filme 0 0;espera 1;foto wc;mira 1;espera .5;foto wd;mira 0;olha 0 -55;espera .5;foto we;olha 0 0;segura W;segura Shift;espera 1.1;foto wf"
LN=30 TMO=80 bash tools/play.sh "$S;fim" pers=${P:-vigia} $4 | grep -iE "error|at:"
python tools/tiras.py ar_$a.jpg .62 w0 w1 w2 w3 + w4 w5 w6 w7 + w8 w9 wa wb; python tools/tiras.py ao_$a.jpg 1 wc wd + we wf
