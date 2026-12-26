#!/bin/bash
# corre.sh ARMA PERS [args] [sufixo]: correndo, mãos de perto de 4 lados -> shots/co_PERS_ARMA.jpg e dobra dos punhos
cd "$(dirname "$0")/.."; a=$1; P=${2:-quantum}; S="novo;espera 1;semfauna;arma $a;espera 1.6"
i=0; for g in 150 200 250 100; do S="$S;tp -342 498 0 0;segura W;segura Shift;filme $g .9 1.3 1.25;espera 1.7;foto co$i;punho;solta W;solta Shift;espera .3"; i=$((i+1)); done
LN=60 TMO=90 bash tools/play.sh "$S;fim" pers=$P $3 | grep -iE "rror|at:|PUNHO"
python tools/tiras.py co_${P}_$a$4.jpg .6 co0 co1 + co2 co3
