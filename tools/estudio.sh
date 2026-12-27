#!/bin/bash
# estudio.sh [importa] filme=clipe:giro:altura:distância,...  -> shots/ferrao/f/*.jpg (sempre à noite)
source "$(dirname "$0")/trava.sh"; cd "$(dirname "$0")/../estudio"; X="../.tools/godot/Godot_v4.7.1-stable_win64_console.exe"; F='^$|^Godot Engine|^OpenGL API|leaked at exit|Pages in use|at: '
[ "$1" = importa ] && { shift; timeout 170 "$X" --headless --path . --import 2>&1 | grep -E 'ERROR|WARN|error' | head -8; }
[ -n "$1" ] && timeout ${TMO:-110} "$X" --path . --resolution ${RES:-960x540} -- "$@" 2>&1 | grep -vE "$F" | head -20
