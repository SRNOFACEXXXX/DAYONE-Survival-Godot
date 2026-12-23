#!/bin/bash
# assa tudo (rodar em segundo plano; ~4 threads p/ não travar o PC)
cd "$(dirname "$0")/.."; B=".tools/blender/blender-4.5.18-windows-x64/blender.exe"; T=${T:-6}
f(){ PASS=$1 $B -b --factory-startup -t $T -P tools/bl_bake.py -- $2 $3 2>&1 | grep -E '^OK|Error|line '; }
$B -b --factory-startup -t 1 -P tools/bl_bake.py -- small 2>&1 | grep -E '^OK|Error'
f 0 terrain 18; f 0 town 24; f 1 terrain 24; f 1 town 32; f 2 terrain 16; f 2 town 24; python tools/lm_merge.py
