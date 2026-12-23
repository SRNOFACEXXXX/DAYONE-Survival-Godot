#!/bin/bash
# reassa só o terreno (árvores/props mudaram), junta e empacota
cd "$(dirname "$0")/.."; B=".tools/blender/blender-4.5.18-windows-x64/blender.exe"; T=${T:-4}
for a in "0 16" "1 20" "2 12"; do set -- $a; PASS=$1 $B -b --factory-startup -t $T -P tools/bl_bake.py -- terrain $2 2>&1 | grep -E '^OK|Error|line '; done; python tools/lm_merge.py; python tools/pack_w.py; date +%T
