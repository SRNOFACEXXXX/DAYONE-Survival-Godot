# fila do Godot: um jogo por vez neste PC. Use: source tools/trava.sh  (espera até 9 min e solta sozinha no fim do script)
if [ -z "$TRAVA" ]; then _L="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/.trava"; _i=0
while ! mkdir "$_L" 2>/dev/null; do p=$(cat "$_L/pid" 2>/dev/null); if [ -n "$p" ] && ! kill -0 $p 2>/dev/null; then rm -f "$_L/pid"; rmdir "$_L" 2>/dev/null; continue; fi; sleep 1; _i=$((_i+1)); [ $_i -gt ${ESPERA:-540} ] && { echo "TRAVA: Godot ocupado há 9 min"; exit 9; }; done
echo $$ > "$_L/pid"; export TRAVA=1; trap 'rm -f "$_L/pid"; rmdir "$_L" 2>/dev/null' EXIT; fi
