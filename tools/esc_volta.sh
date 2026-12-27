#!/bin/bash
# esc_volta.sh PEÇA SAIDA LADO "recorte" x4 : uma volta inteira = receita -> pele do Fab -> folha desenho|modelo + 4 recortes. REFAZ=a,b só refaz essas partes
cd "$(dirname "$0")/.."; P=$1; O=$2; L=$3; shift 3; D=escultor/$P; M=$D/modelo; export PYTHONUTF8=1
[ -f $D/pele.txt ] && PELE=$(cat $D/pele.txt); source tools/esc_env.sh; cd $D; "$NODE" "$KIT/exportar-criatura.mjs" receita.js --saida modelo/base.glb --guarda guarda ${REFAZ:+--refaz $REFAZ} --lado $L --textura png > fotos/gera.txt 2>&1 || { tail -12 fotos/gera.txt | cut -c1-500; exit 1; }; cd "$RAIZ"
t() { grep -o "$1 [0-9]*" $D/fotos/gera.txt | head -1 | grep -o "[0-9]*"; }
grep triâng $D/fotos/gera.txt | cut -c1-160; [ -n "$B" ] && cp $M/base.glb $M/$P.glb || python tools/esc_fab.py $M/base.glb $M/$P.glb $(( $(for q in ${PELE:-corpo bracos}; do printf '%s + ' $(t $q); done) 0 )) | tail -1
bash tools/esculpe.sh $P foto >/dev/null; python tools/esc_folha.py $P $O; bash tools/esc_zoom.sh $P ${O}z "$@"
