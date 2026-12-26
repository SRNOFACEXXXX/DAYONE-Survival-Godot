#!/bin/bash
# quadros.sh "roteiro" "lista de fotos com + para quebrar linha" saida.jpg [largura]: roda e junta
cd "$(dirname "$0")/.."; LN=${LN:-40} TMO=${TMO:-80} bash tools/play.sh "$1;fim" pers=${P:-vigia} 2>&1 | grep -iE "error|at:|PERNAS|PE |MAOS"; python tools/tiras.py $3 ${4:-.55} $2
