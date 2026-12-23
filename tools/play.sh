#!/bin/bash
# play.sh "roteiro" [args]  -> roda o jogo real com roteiro (src/auto.gd); para na hora se um script não carregar
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/../game"; A="$1"; shift; T=$(mktemp); timeout ${TMO:-55} "../.tools/godot/Godot_v4.7.1-stable_win64_console.exe" --path . --resolution ${RES:-1600x900} -- janela=1 "auto=$A" "$@" >$T 2>&1 & P=$!
while kill -0 $P 2>/dev/null; do sleep 1; if grep -qE "Failed to load script|Parse Error" $T; then sleep 1; kill $P 2>/dev/null; break; fi; done; wait $P 2>/dev/null
grep -vE '^$|^Godot Engine|^OpenGL API|BUG: Unref|leaked at exit|Pages in use' $T | uniq -c | cut -c1-420 | head -${LN:-30}; rm -f $T
