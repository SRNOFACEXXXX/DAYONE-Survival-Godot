#!/bin/bash
# só confere se os scripts compilam (segundos): mostra arquivo e linha do erro de origem; "compilado" só sai sem erro nenhum
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/../game"; G=../.tools/godot/Godot_v4.7.1-stable_win64_console.exe
E=$(timeout 60 $G --headless --path . --import 2>&1 | grep -A2 -E "SCRIPT ERROR|Parse Error|SHADER ERROR" | grep -v "^--" | cut -c1-260)
if [ -n "$E" ]; then echo "$E" | grep -vE "Cannot infer|Could not resolve|depended|Could not parse global" | grep -B1 "at:" | head -${1:-24}; for s in als corpo clipes movimento player auto; do timeout 30 $G --headless --path . --check-only --script res://src/$s.gd 2>&1 | grep -A1 "Parse Error" | grep -v "^--" | cut -c1-240 | head -4; done; echo "NÃO COMPILA"; exit 1; fi; echo compilado
