#!/bin/bash
# shot.sh [shots=a,b] [env=dia] [bench=1] ... -> shots/c_*.png
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/../game"; timeout ${TMO:-90} "../.tools/godot/Godot_v4.7.1-stable_win64_console.exe" --path . --resolution 1600x900 res://shots.tscn -- janela=1 "$@" 2>&1 | grep -vE '^$|^Godot Engine|^OpenGL API|BUG: Unref|leaked at exit|Pages in use|at: ' | sort | uniq -c | sort -rn | cut -c1-230 | head -${LN:-25}
