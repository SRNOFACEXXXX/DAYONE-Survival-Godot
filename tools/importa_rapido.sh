#!/bin/bash
# importa só o que mudou em game/
source "$(dirname "$0")/trava.sh"; cd "$(dirname "$0")/../game"; timeout 280 ../.tools/godot/Godot_v4.7.1-stable_win64_console.exe --headless --path . --import 2>&1 | grep -iE "error" | sort | uniq -c | head
