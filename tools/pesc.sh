#!/bin/bash
# pesc.sh ARMA [args]: altura dos ombros e ângulo do pescoço parado, andando, trotando, correndo (de fora)
cd "$(dirname "$0")/.."; a=${1:-ak}; AR="arma $a;espera 1.6"; [ $a = nada ] && AR="guarda;espera 1"
S="novo;hora 11;semfauna;tp -342 498 0 0;$AR;filme 150 1.8 1.3 1.;espera .8;vibra parado 1.5;segura W;espera .9;vibra andar 1.3;tp -342 498 0 0;segura Shift;espera .6;vibra trote .6;espera .8;vibra correr 1;solta W;solta Shift"
LN=60 TMO=60 bash tools/play.sh "$S;fim" pers=${P:-vigia} $2 | grep -iE "error|at:|ombro no" | sed 's/^ *1 //'
