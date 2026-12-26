#!/bin/bash
# calma.sh ARMA PERS: arma na mão, parado e andando, mão direita de perto de 4 lados -> shots/ca_PERS_ARMA.jpg
cd "$(dirname "$0")/.."; a=$1; P=${2:-quantum}; S="novo;espera 1;semfauna;tp -342 498 0 0;arma $a;espera 1.6;filme 60 .75 1.25 1.1;espera .4;punho"
i=0; for g in 60 100 150 200; do S="$S;filme $g .75 1.25 1.1;espera .25;foto ca$i"; i=$((i+1)); done
LN=60 TMO=80 bash tools/play.sh "$S;fim" pers=$P $3 | grep -iE "rror|at:|PUNHO"
python tools/tiras.py ca_${P}_$a$4.jpg .6 ca0 ca1 + ca2 ca3
