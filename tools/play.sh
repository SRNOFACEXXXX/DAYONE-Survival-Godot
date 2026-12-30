#!/bin/bash
# play.sh "roteiro" [args]  -> roda o jogo real com roteiro (src/auto.gd); para na hora se um script não carregar
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/../game"; A="$1"; shift
# script mudou desde a última vez? confere a compilação antes (segundos) em vez de descobrir o erro depois de montar o mundo
if [ -n "$(find src -name '*.gd' -newer ../tools/.ok_gd 2>/dev/null)" ] || [ ! -f ../tools/.ok_gd ]; then E=$(timeout 40 ../.tools/godot/Godot_v4.7.1-stable_win64_console.exe --headless --path . --check-only --script res://src/auto.gd 2>&1 | grep -A1 -E "Parse Error" | cut -c1-240 | head -12); [ -n "$E" ] && { echo "NÃO COMPILA"; echo "$E"; exit 1; }; touch ../tools/.ok_gd; fi
 T=$(mktemp); timeout ${TMO:-55} "../.tools/godot/Godot_v4.7.1-stable_win64_console.exe" --path . --resolution ${RES:-1600x900} ${FX:+--fixed-fps $FX} -- janela=1 "auto=$A" "$@" >$T 2>&1 & P=$!
while kill -0 $P 2>/dev/null; do sleep 1; if grep -qE "Failed to load script|Parse Error" $T; then sleep 1; kill $P 2>/dev/null; break; fi; done; wait $P 2>/dev/null
grep -vE '^$|^Godot Engine|^OpenGL API|BUG: Unref|leaked at exit|Pages in use' $T | uniq -c | cut -c1-1200 | head -${LN:-30}; rm -f $T
