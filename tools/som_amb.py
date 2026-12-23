"""Ambiência a partir de GRAVAÇÕES livres (Blanket): vento, pássaros, noite, chuva. Roda no Python do Blender -> game/a/som/*_loop.wav"""
import sys,os,aud,numpy as np
sys.path.insert(0,'tools'); from wavio import wr
SR=44100; B='src_assets/dl/blanket/'; O='game/a/som/'
def L(p,a,d):
    s=aud.Sound(B+p); r,c=s.specs; x=np.asarray(s.data(),np.float64).reshape(-1,int(c)); print(p,int(r),x.shape[0]/r,'s'); x=x[int(a*r):int((a+d)*r)]
    if x.shape[1]==1: x=np.repeat(x,2,1)
    if int(r)!=SR: n=int(len(x)*SR/r); x=np.stack([np.interp(np.arange(n)*r/SR,np.arange(len(x)),x[:,k]) for k in(0,1)],1)
    return x[:,:2]
def filt(x,lo,hi):
    n=len(x); f=np.fft.rfftfreq(n,1/SR); g=1/np.sqrt(1+(f/hi)**4)/np.sqrt(1+(lo/np.maximum(f,1e-3))**4); return np.stack([np.fft.irfft(np.fft.rfft(x[:,k])*g,n) for k in(0,1)],1)
def laco(x,c=2.5): k=int(c*SR); w=np.linspace(0,1,k)[:,None]; y=x[:-k].copy(); y[:k]=y[:k]*np.sqrt(w)+x[-k:]*np.sqrt(1-w); return y
def niv(x,db): x=x*10**(db/20)/x.std(); p=np.abs(x).max(); return x if p<.9 else np.tanh(x/.9)*.9
for o,p,a,d,lo,hi,db in(('vento_loop','wind.ogg',2,42,45,2600,-25),('passaros_loop','birds.ogg',2,52,500,9000,-27),('noite_loop','summer-night.ogg',1,34,250,4600,-28),('chuva_loop','rain.ogg',2,32,120,9000,-24),('mar_loop','waves.ogg',2,40,40,7000,-25)): wr(O+o+'.wav',niv(laco(filt(L(p,a,d),lo,hi)),db),SR)
