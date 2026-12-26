#!/bin/bash
# um personagem de perto, sem mapa: um.sh vigia -> shots/um.jpg
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/../game"; P=$1; shift; timeout 60 "../.tools/godot/Godot_v4.7.1-stable_win64_console.exe" --path . --resolution 1000x1000 res://prova.tscn -- janela=1 prova=um pers=$P semvsync=1 "$@" 2>&1 | grep -iE "error|at:" | head; cd ..; python tools/tiras.py um.jpg 1 um_0 um_1 um_2 um_3 + um_4 um_5 um_6 um_7
