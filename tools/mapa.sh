#!/bin/bash
# refaz o mapa na ordem certa e SÓ termina bem se as entradas passarem. depois: tools/luz_terreno.sh se o terreno mudou
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/.."; [ "$1" = ruas ] && python tools/ruas.py
python -c "
import json,glob
p='game/a/props.json'; m=json.load(open(p)); [m.setdefault(k,v) for f in glob.glob('src_assets/meta_*.json') for k,v in json.load(open(f)).items()]; json.dump(m,open(p,'w'))" # modelo novo entra antes de tudo
python tools/troca.py | cut -c1-200 && python tools/patamar.py && python tools/rampas.py && python tools/mobilia.py && python tools/alicerces.py | tail -1 && python tools/split_town.py | tail -1 | cut -c1-80 && python tools/quintal.py && python tools/aerodromo.py && python tools/pack_w.py && python tools/capim_calcada.py | tail -1 && bash tools/importa.sh
python tools/entradas.py -v; r=$?
TMO=60 LN=60 bash tools/play.sh "novo;espera 2;acessos" | grep -E "ACESSO|rror"; exit $r
