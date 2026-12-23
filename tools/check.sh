#!/bin/bash
# erros de script por arquivo
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/../game"; for f in ${@:-src/*.gd}; do timeout 25 "../.tools/godot/Godot_v4.7.1-stable_win64_console.exe" --headless --path . --check-only --script res://$f 2>&1 | grep -A1 "SCRIPT ERROR" | grep -v "Identifier not found: G$" | grep -vE '^--' | paste - - | grep "/$(basename $f)" | sed 's/SCRIPT ERROR: //;s/at: GDScript::reload//' | cut -c1-230; done | sort -u | head -${LN:-30}
