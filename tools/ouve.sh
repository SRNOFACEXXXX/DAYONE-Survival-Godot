#!/bin/bash
# grava o que o jogador ouve: parado, andando, correndo -> mede cada trecho
source "$(dirname "$0")/trava.sh"
cd "$(dirname "$0")/.."; grep -n '"salva"' game/src/auto.gd | grep -o 'shots[^"]*' | head -1
LN=30 TMO=60 bash tools/play.sh "novo;espera 1;tp -330 474 -90 0;grava;espera 6;segura W;espera 4;segura Shift;espera 4;solta W;solta Shift;espera 2;arma ak;espera 1.2;clique .1;espera 2;salva ouve;tecla F2 .1;espera .6;clica 550 130;espera .5;foto me0;clica 180 220;espera .5;foto me1;tecla Escape;fim" "$@" | grep -iE "error|warn"
python - <<'P'
import wave,numpy as np
w=wave.open('shots/ouve.wav'); sr=w.getframerate(); b=w.getsampwidth(); x=np.frombuffer(w.readframes(-1),np.int16 if b==2 else np.uint8).reshape(-1,w.getnchannels()).mean(1)/32768; print('dur',len(x)/sr)
for i in range(0,len(x)//sr): s=x[i*sr:(i+1)*sr]; print(i,'rms %.0f pico %.2f'%(20*np.log10(s.std()+1e-9),abs(s).max()),end=' | ')
P
