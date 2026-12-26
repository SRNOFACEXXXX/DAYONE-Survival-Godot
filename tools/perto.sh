#!/bin/bash
# perto.sh [args]: o personagem de perto, no sol e na sombra: peito, costas, manga, perna -> shots/perto.jpg (~35 s)
cd "$(dirname "$0")/.."; S="novo;hora 11;semfauna;tp -342 498 0 0;arma ak;espera 1.4"; i=0
for v in "180 .75 1.45 1.4" "-90 .8 1.35 1.3" "0 .8 1.35 1.3" "150 .75 .9 .75" "-70 1.6 1.3 1." "60 1.6 1.3 1."; do S="$S;filme $v;espera .4;foto p$i"; i=$((i+1)); done
LN=30 TMO=60 bash tools/play.sh "$S;fim" pers=${P:-vigia} "$@" | grep -iE "error|at:"; python tools/tiras.py perto.jpg .6 p0 p1 p2 + p3 p4 p5
