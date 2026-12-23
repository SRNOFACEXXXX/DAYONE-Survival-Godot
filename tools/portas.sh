#!/bin/bash
# abre todas as casas (dois Blender em paralelo)
cd "$(dirname "$0")/.."; B=.tools/blender/blender-4.5.18-windows-x64/blender.exe
$B -b --factory-startup -t 3 -P tools/bl_porta.py -- c_casebre c_vila c_verde c_cabana > shots/p1.log 2>&1 & $B -b --factory-startup -t 3 -P tools/bl_porta.py -- c_fazenda c_pescador c_galpao c_alojamento c_tijolo c_esquina c_fabrica > shots/p2.log 2>&1; wait; grep -ahE "^OK|^luz|Error|line " shots/p1.log shots/p2.log
