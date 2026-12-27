#!/bin/bash
# esc_entrega.sh PEÇA ALTURA : tamanho real + animação do grito + fotos em 4K (fechada e aberta)
cd "$(dirname "$0")/.."; D=escultor/$1; export PYTHONUTF8=1; source tools/esc_env.sh; mkdir -p $D/entrega $D/fotos/f $D/fotos/a
python tools/esc_escala.py $D/modelo/$1.glb $D/modelo/tam.glb $2; python tools/esc_grito.py $D/modelo/tam.glb $D/entrega/$1_4k_fab.glb; python tools/esc_grito.py $D/modelo/tam.glb $D/modelo/tam_aberta.glb 1; cd $D
"$NODE" "$KIT/fotografar.mjs" modelo/tam.glb --saida fotos/f --tam 3840x3840 --vistas 35/6 --nome fechada | grep ERRO
"$NODE" "$KIT/fotografar.mjs" modelo/tam_aberta.glb --saida fotos/a --tam 3840x3840 --vistas 35/6 --nome aberta | grep ERRO
cp fotos/f/fechada-35_6.png entrega/foto_4k_fechada.png; cp fotos/a/aberta-35_6.png entrega/foto_4k_aberta.png; ls -la entrega
