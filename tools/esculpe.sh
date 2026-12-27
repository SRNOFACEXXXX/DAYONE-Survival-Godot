#!/bin/bash
# esculpe.sh PEÇA [refaz a,b|tudo] [lado] : gera o .glb e UMA folha desenho|modelo. GROSSO=2 = rascunho; B=1 = barro; V=vistas; X="--centro .. --altura .." para recorte
source "$(dirname "$0")/esc_env.sh"; cd "$RAIZ/escultor/$1" || exit 1; mkdir -p modelo fotos guarda; R=${2:-tudo}; [ "$R" = tudo ] && RF="" || RF="--refaz $R"
if [ "$R" != foto ]; then timeout 280 "$NODE" "$KIT/exportar-criatura.mjs" receita.js --saida modelo/$1.glb --guarda guarda $RF --lado ${3:-2048} --textura png > fotos/gera.txt 2>&1 || { tail -12 fotos/gera.txt | cut -c1-500; exit 1; }; tail -4 fotos/gera.txt | cut -c1-420; fi
timeout 100 "$NODE" "$KIT/fotografar.mjs" modelo/$1.glb --saida fotos --vistas ${V:-frente,lado,costas} ${B:+--barro} ${N:+--nome $N} $X > fotos/foto.txt 2>&1 || cat fotos/foto.txt; grep -E "ERRO|escala" fotos/foto.txt | cut -c1-260
