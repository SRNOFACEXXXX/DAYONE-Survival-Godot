#!/bin/bash
# vibra.sh ARMA: procura tremida da mão, do ombro e da cabeça parado, andando, mirando e correndo, de fora e pelos olhos (~50 s)
cd "$(dirname "$0")/.."; a=${1:-ak}; AR="arma $a;espera 1.6"; [ $a = nada ] && AR="guarda;espera 1"; S="novo;hora 11;semfauna;tp -342 498 0 0;$AR"
for v in fora olho; do [ $v = fora ] && F="filme 150 1.8 1.3 1." || F="filme 0 0"; S="$S;$F;tp -342 498 0 0;espera 1.4;vibra $v-parado 2;segura W;espera .9;vibra $v-andar 1.5;segura Shift;espera 1.4;vibra $v-correr 1.5;solta Shift;solta W;espera .6;segura CTRL;espera 1;vibra $v-agachado 1.2;solta CTRL;espera .6"; [ $a != nada ] && S="$S;mira 1;espera .7;vibra $v-mira 1.5;olha 0 -25;espera .4;vibra $v-mirabaixo 1.2;olha 0 0;mira 0;espera .5"; done
LN=60 TMO=100 bash tools/play.sh "$S;fim" pers=${P:-vigia} $2 | grep -iE "error|at:|VIBRA" | sed 's/^ *1 //'
