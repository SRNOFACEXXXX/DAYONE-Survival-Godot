#!/bin/bash
# quadros de revisão do teaser (não é tempo real). uso: teaser_quadros.sh [passo] [args]
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/../game"; rm -f ../shots/tz_*.jpg; P=${1:-1.3}; shift; timeout ${TMO:-85} ../.tools/godot/Godot_v4.7.1-stable_win64_console.exe --path . --resolution 1600x900 -- janela=1 teaser=1 quadros=1 passo=$P "$@" 2>&1 | grep -E "SCRIPT|gd:|MUNDO" | sort | uniq -c | head; cd ..; L=(shots/tz_*.jpg); H=$(( (${#L[@]}+1)/2 )); python tools/folha.py shots/crop.jpg 4 500 ${L[@]:0:$H}; python tools/folha.py shots/crop2.jpg 4 500 ${L[@]:$H}; echo ${#L[@]}
