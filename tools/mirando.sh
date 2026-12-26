#!/bin/bash
# mirando.sh PERS: de perto, mirando com AK e Mosin, em pé e agachado -> shots/mi_PERS.jpg (direita, esquerda, agachado)
cd "$(dirname "$0")/.."; P=${1:-quantum}; S="novo;espera 1;semfauna;tp -342 498 0 0"
for a in ak mosin; do S="$S;arma $a;espera 1.5;mira 1;espera .9;filme 110 .75 1.55 1.5;espera .3;foto mi${a}0;punho;filme 230 .8 1.5 1.45;espera .3;foto mi${a}1;mira 0;espera .5;segura CTRL;espera 1.1;filme 165 1. 1.1 .9;espera .3;foto mi${a}2;punho;solta CTRL;espera .6"; done
LN=60 TMO=80 bash tools/play.sh "$S;fim" pers=$P $2 | grep -iE "rror|at:|PUNHO|FITA|COSTAS"
python tools/tiras.py mi_$P.jpg .6 miak0 miak1 miak2 + mimosin0 mimosin1 mimosin2
