#!/bin/bash
# prova dos personagens (sem carregar o mapa) -> shots/el.jpg
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/../game"; timeout 60 "../.tools/godot/Godot_v4.7.1-stable_win64_console.exe" --path . --resolution 1600x900 res://prova.tscn -- janela=1 prova=elenco semvsync=1 "$@" 2>&1 | grep -iE "error|at:" | head; cd ..
python - <<'P'
from PIL import Image
F=Image.new('RGB',(1920,2160)); a=[Image.open(f'shots/el_{n}.png').convert('RGB') for n in('frente','costas','r0','r1','r2','r3','r4')]
for i,m in enumerate(a): F.paste(m.resize((960,540)),((i%2)*960,i//2*540))
F.save('shots/el.jpg',quality=92)
P
