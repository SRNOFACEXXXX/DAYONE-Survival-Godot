"""Decodifica as gravacoes de passo (flac/ogg) para WAV 44,1 kHz mono. Roda no Python do Blender: blender -b --python tools/som_decodifica.py"""
import aud,glob,os,sys,numpy as np
sys.path.insert(0,'tools'); from wavio import wr
B='src_assets/dl/som/'; O='src_assets/som_novo/_brutos/'; os.makedirs(O,exist_ok=True)
L=[(p,'fan_'+os.path.basename(p)[9:-5]) for p in sorted(glob.glob(B+'fantozzi/x/**/flac/*.flac',recursive=True))]+[(p,os.path.basename(os.path.dirname(p))+'_'+os.path.basename(p)[:-4]) for k in('boots','grass','gravel','wood','metal','water','tile') for p in sorted(glob.glob(B+f'passos/x/footsteps/{k}/*.ogg'))]+[(p,os.path.basename(p)[:-4]) for p in sorted(glob.glob(B+'nhfea/x/sound/as_h_*.wav'))]
for p,n in L:
    s=aud.Sound(p); r,c=s.specs; a=np.asarray(s.data(),np.float64).reshape(-1,int(c)).mean(1); m=int(len(a)*44100/r)
    if r!=44100: X=np.fft.rfft(a); Y=np.zeros(m//2+1,complex); k=min(len(X),len(Y)); Y[:k]=X[:k]; a=np.fft.irfft(Y,m)*m/len(a)
    wr(O+n+'.wav',a,44100)
print('decodificados',len(L))
