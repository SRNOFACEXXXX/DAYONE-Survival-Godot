#!/bin/bash
# importa recursos novos; texturas novas saem comprimidas (VRAM) com mipmaps
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/../game"; G=../.tools/godot/Godot_v4.7.1-stable_win64_console.exe; i(){ timeout 110 $G --headless --path . --import 2>&1 | grep -iE "error" | grep -v "not found: G" | head -5; }
i; n=$(grep -l "compress/mode=0" a/tex/*.import | wc -l); if [ $n -gt 0 ]; then grep -l "compress/mode=0" a/tex/*.import | xargs sed -i 's/compress\/mode=0/compress\/mode=2/;s/mipmaps\/generate=false/mipmaps\/generate=true/;s/detect_3d\/compress_to=1/detect_3d\/compress_to=0/'; i; fi; echo "importado ($n texturas novas)"
