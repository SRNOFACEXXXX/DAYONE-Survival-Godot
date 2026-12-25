#!/bin/bash
# refaz um personagem inteiro: refaz_pers.sh elias  (malha, animações, clipes, texturas em paralelo, importa e fotografa o elenco)
cd "$(dirname "$0")/.."; export PYTHONUTF8=1; B=.tools/blender/blender-4.5.18-windows-x64/blender.exe; N=$1
$B -b --factory-startup -t 3 -P tools/bl_pers.py -- $N 2>&1 | grep -E "Error|Traceback|line [0-9]|^OK $N"
($B -b -t 3 -P tools/bl_q_anim.py -- $N 2>&1 | grep -E "Error|Traceback"; python tools/mov_clips.py $N >/dev/null) & python tools/pers_tex.py $N >/dev/null & wait
source tools/trava.sh; (cd game; timeout 100 ../.tools/godot/Godot_v4.7.1-stable_win64_console.exe --headless --path . --import 2>&1 | grep -iE "error" | head -5); bash tools/elenco.sh
