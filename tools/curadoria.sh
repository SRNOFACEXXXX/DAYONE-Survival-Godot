#!/bin/bash
# fotografa todos os tipos de asset na altura do olho -> shots/cur*.jpg (para reprovar os ruins)
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/.."; python tools/curadoria.py || exit 1
(cd game; timeout 115 ../.tools/godot/Godot_v4.7.1-stable_win64_console.exe --path . --resolution 1280x720 res://shots.tscn -- janela=1 shots=x "pontos=$(cat ../shots/pontos.txt)" 2>&1 | grep -E "SCRIPT ERROR" | head -5)
python - <<'P'
import subprocess
n=[q.split(':')[0] for q in open('shots/pontos.txt').read().split(',')]
for i in range(0,len(n),12): print(i//12,n[i:i+12]); subprocess.run(['python','tools/folha.py',f'shots/cur{i//12}.jpg','3','620']+[f'shots/c_{k}.png' for k in n[i:i+12]])
P
