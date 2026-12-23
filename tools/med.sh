source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/../game"; timeout 70 ../.tools/godot/Godot_v4.7.1-stable_win64_console.exe --path . --resolution 1600x900 res://shots.tscn -- janela=1 bench=1 perfil=1 escala=.6 "pontos=${1:-rua:-312:474:1.7:-90:-3:80,mata:200:-346:1.7:0:-3:80}" shots=x 2>&1 | grep -E "BENCH|gpu|rror|só|VAZIO"
