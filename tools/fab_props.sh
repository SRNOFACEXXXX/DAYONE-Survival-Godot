#!/bin/bash
# converte modelos do Fab em props do jogo (dois por vez): fab_props.sh nome...
cd "$(dirname "$0")/.."; B=".tools/blender/blender-4.5.18-windows-x64/blender.exe"
r(){ s=$SECONDS; $B -b --factory-startup -t 2 -P tools/bl_fab.py -- $1 2>&1 | grep -aE "^OK|Error|line [0-9]|tri |ilhas" | cut -c1-200; echo "fim $1 $((SECONDS-s))s"; }
while [ $# -gt 0 ]; do r $1 & [ -n "$2" ] && r $2 & wait; shift; [ $# -gt 0 ] && shift; done
