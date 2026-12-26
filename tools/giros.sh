#!/bin/bash
# mede pernas em giros parados: giros.sh PERS -> números (alvo: pernas a >= .15 m, nada para trás)
cd "$(dirname "$0")/.."; S="novo;hora 11;tp -345 474 -90 0;guarda;filme 45 1.7 1.3 .8;espera 1.2"
g(){ S="$S;gira $1 $2;espera .02"; S="${S%;gira*};junto $1 $2 $3"; }
g 360 .5 pe; g 360 .5 pe; g -360 .7 pe; g 180 .8 pe; g -180 .8 pe; g 90 2 pe; S="$S;tecla 1 .1;espera 2.6"; g 180 .8 mosin; g -180 .8 mosin; g 360 .5 mosin; S="$S;segura CTRL;espera .8"; g 180 2 agachado; g -180 .7 agachado; g 360 .5 agachado
LN=60 TMO=80 bash tools/play.sh "$S;fim" pers=${1:-vigia} 2>&1 | grep -iE "error|at:|PERNAS" | sed 's/^ *1 //'
