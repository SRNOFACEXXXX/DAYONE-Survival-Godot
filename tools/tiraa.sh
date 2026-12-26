#!/bin/bash
# tiraa.sh PERS [args]: bandoleira de perto pelas costas e lados, calmo e mirando -> shots/ti_PERS.jpg
cd "$(dirname "$0")/.."; P=${1:-quantum}; S="novo;espera 1;semfauna;tp -342 498 0 0;arma ak;espera 1.5"
i=0; for m in 0 1; do S="$S;mira $m;espera .9"; for a in 200 250 300; do S="$S;filme $a .7 1.35 1.2;espera .25;foto ti$i"; i=$((i+1)); done; done
LN=60 TMO=80 bash tools/play.sh "$S;fim" pers=$P $2 | grep -iE "rror|at:|PUNHO"
python tools/tiras.py ti_$P.jpg .6 ti0 ti1 ti2 + ti3 ti4 ti5
