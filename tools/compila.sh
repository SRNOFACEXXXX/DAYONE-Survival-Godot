#!/bin/bash
# só confere se os scripts compilam (segundos): mostra arquivo e linha do erro
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/../game"; timeout 40 ../.tools/godot/Godot_v4.7.1-stable_win64_console.exe --headless --path . --check-only --script res://src/auto.gd 2>&1 | grep -A2 -E "Parse Error" | cut -c1-260 | head -12; timeout 60 ../.tools/godot/Godot_v4.7.1-stable_win64_console.exe --headless --path . --import 2>&1 | grep -A2 -E "SCRIPT ERROR|Parse Error" | grep -v "^--" | cut -c1-260 | head -${1:-24}; echo compilado
