#!/bin/bash
# denso.sh PERS PARTE [ANG]: grava 30 quadros por segundo de jogo, sem pular nenhum, e mede joelho e tornozelo em todos.
# PARTE (uma ou várias entre aspas, para carregar o mundo uma vez só): andar lados giros agacha pulo cercas ak mosin mira escada ladeira -> shots/dn/PERS_PARTE_ANG_*.jpg (p: pernas, c: corpo) e tabela
cd "$(dirname "$0")/.."; P=${1:-quantum}; G=${3:-150}; T="novo;espera 1;semfauna;deus"; NN=""
for W in $2; do N="$P-$W-$G"; NN="$NN $N"; S=""; B="filme $G 1.9 .75 .62;folego"; R="tp -342 498 0 0;guarda;espera 1"
case $W in
andar) S="$B;$R;denso $N-0parado 1.2;segura W;denso $N-1sai 2;segura Shift;denso $N-2corre 2.4;solta Shift;denso $N-3freia 1;solta W;denso $N-4para 1.4";;
lados) S="$B;tp -342 498 90 0;guarda;espera 1;segura S;denso $N-0tras 1.4;solta S;segura D;denso $N-1dir 1.4;segura W;denso $N-2diag 1;segura Shift;denso $N-3diagcorre 1.2;solta W;denso $N-4ladocorre 1.2;solta D;segura A;denso $N-5troca 1.4;solta Shift;segura S;denso $N-6trasesq 1.2;solta A;solta S;denso $N-7para 1";;
giros) S="$B;$R";i=0; for g in "90 .5" "-180 .5" "360 .7" "-45 .3" "180 1.6" "-360 2.5"; do S="$S;giro_$g;denso $N-$i$(echo ${g% *}|tr - m) 1.9"; i=$((i+1)); done;;
agacha) S="$B;$R;segura CTRL;denso $N-0desce 1;segura W;denso $N-1frente 1.4;solta W;segura D;denso $N-2dir 1.3;solta D;segura S;denso $N-3tras 1.3;solta S;segura A;denso $N-4esq 1.3;solta A;giro_180 .7;denso $N-5gira 1.2;giro_-90 .4;denso $N-6gira 1;solta CTRL;denso $N-7sobe 1";;
pulo) S="$B;$R;tecla SPACE .05;denso $N-0pulo 1.6;segura W;segura Shift;espera 1.3;tecla SPACE .05;denso $N-1corre 1.7;tecla CTRL .06;denso $N-2rola 1.6;solta W;solta Shift;tp -342 498 90 0;espera .6;filme $G 2.9 .9 .35;tecla Z .06;denso $N-3deita 1.6;segura W;denso $N-4rasteja 1.2;solta W;tecla Z .06;denso $N-5levanta 1.8";;
cercas) S="$B;filme 90 2.4 .95 .75;cercad fence-rail 1 0 $N-0;cercad fence-rail 3 1 $N-1;cercad fence-wood 2 0 $N-2;cercad barrier-a 1 1 $N-3";;
ak|mosin|revolver) S="$B;tp -342 498 0 0;arma $W;espera .6;denso $N-0parado 1;segura W;denso $N-1anda 1.5;segura Shift;denso $N-2corre 1.6;solta Shift;solta W;denso $N-3para 1.2;giro_180 .6;denso $N-4gira 1.4;segura CTRL;denso $N-5agacha .8;segura W;denso $N-6aganda 1.2;solta W;solta CTRL;denso $N-7sobe .8;guarda";;
mira) S="$B;tp -342 498 0 0;arma ak;espera .6;mira 1;denso $N-0parado .8;segura W;denso $N-1frente 1.2;solta W;segura D;denso $N-2dir 1.2;solta D;segura A;denso $N-3esq 1.2;solta A;segura S;denso $N-4tras 1.2;solta S;giro_120 .5;denso $N-5gira 1.4;segura CTRL;denso $N-6agacha .8;segura D;denso $N-7aglado 1.2;solta D;solta CTRL;mira 0;guarda";;
ladeira) S="$B;filme 90 2 .8 .62;ladeira 22;denso $N-0parado .8;segura W;denso $N-1sobe 1.6;segura Shift;denso $N-2corre 1.6;solta Shift;solta W;denso $N-3para .8;segura S;denso $N-4desce 1.5;solta S;giro_180 .6;denso $N-5gira 1.2;segura W;segura Shift;denso $N-6descecorre 2;solta W;solta Shift";;
escada) S="$B;filme $G 2.4 1.2 1;escada 0;tecla E .06;segura W;denso $N-0sobe 3;denso $N-1topo 2.5;solta W";;
esac
T="$T;$S"; done; S="${T//giro_/girad }"; export FX=30; LN=60 TMO=${TMO:-170} bash tools/play.sh "$S;fim" pers=$P | grep -iE "rror|at:|SALTO"; for N in $NN; do PYTHONUTF8=1 python tools/denso.py "$N-" $L & done; wait
