#!/bin/bash
# custo.sh [qualidade]: ms de placa, triângulos e desenhos em 12 pontos com escala 1 travada
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/.."; S="novo;espera 1;semfauna;qual ${1:-2} fixo;luz ${2:-1};espera 2"; for p in "-312 474 -90 -3" "-222 541 60 -8" "-243 545 0 -5" "-250 480 -90 -3" "-60 10 90 -3" "-124 -14 0 0" "530 60 0 -3" "-60 330 0 -3" "-277 -396 8 -3" "-361 -430 0 -3" "-330 -505 -130 -3" "200 -346 0 -3"; do S="$S;tp $p;espera 1.2;gpu .8"; done
LN=60 TMO=100 bash tools/play.sh "$S;fim" | grep -E "GPU|rror" | sed 's/^ *1 //' | nl
