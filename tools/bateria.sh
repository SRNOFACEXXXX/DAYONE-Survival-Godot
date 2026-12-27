#!/bin/bash
# bateria.sh PERS "grupo1|grupo2" ANG: roda os grupos de movimento um atrás do outro e guarda as tabelas em shots/dn/log
cd "$(dirname "$0")/.."; IFS='|' read -ra GR <<< "$2"; for g in "${GR[@]}"; do L=-l TMO=170 bash tools/denso.sh $1 "$g" $3 > "shots/dn/log/$1-${g// /_}-$3.txt" 2>&1; done
grep -hE "ruins|rror" shots/dn/log/$1-*-$3.txt
