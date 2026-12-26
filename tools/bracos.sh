#!/bin/bash
# bracos.sh: braços e mãos com cada arma, de frente e dos dois lados, parado e andando; ombro no saque; deitado -> shots/br1.jpg br2.jpg
cd "$(dirname "$0")/.."; S="novo;hora 11;tp -342 498 0 0"
for a in 3 1 2; do S="$S;tecla $a .1;espera 2.6;filme 180 1.25 1.35 1.2;espera .3;foto ba$a;filme -90 1.25 1.35 1.2;espera .2;foto bb$a;filme 90 1.25 1.35 1.2;espera .2;foto bc$a"; done
LN=30 TMO=80 bash tools/play.sh "$S;fim" pers=vigia | grep -iE "error|at:"
python tools/tiras.py br1.jpg .5 ba3 bb3 bc3 + ba1 bb1 bc1 + ba2 bb2 bc2
