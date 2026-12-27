#!/bin/bash
# esc_aberta.sh PEÇA SAIDA ABERTURA : foto da cabeça aberta, 4 recortes
cd "$(dirname "$0")/.."; M=escultor/$1/modelo; mkdir -p escultor/aberta/modelo escultor/aberta/fotos; cp escultor/$1/grito.json escultor/aberta/; python tools/esc_grito.py $M/$1.glb escultor/aberta/modelo/aberta.glb $3
bash tools/esc_zoom.sh aberta $2 "0/3 0,1.8,0.8 1.7" "40/10 0,1.85,0.75 1.8" "90/3 0,1.85,0.7 1.8" "15/0 0,1.75,0.9 0.9"
