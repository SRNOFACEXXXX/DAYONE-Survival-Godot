"""Mede o quanto um som é 'corneta' (harmônico, como elefante) ou bicho/ruído: tom 0..1, f0, centro do espectro, ataque."""
import sys,numpy as np; sys.path.insert(0,'tools'); from wavio import rd
def mede(f):
    a,s=rd(f); a=a.mean(1) if a.ndim>1 else a; a=a/max(np.abs(a).max(),1e-9); n=int(.06*s); T=[]
    for i in range(0,len(a)-n,n//2):
        x=a[i:i+n]*np.hanning(n); e=(x**2).sum()
        if e<.02*n*.05: continue
        F=np.fft.rfft(x,2*n); ac=np.fft.irfft(np.abs(F)**2)[:n]; w=np.fft.irfft(np.abs(np.fft.rfft(np.hanning(n),2*n))**2)[:n]; ac=ac/ac[0]/(w/w[0]+.05); lo,hi=int(s/900),int(s/70); k=lo+ac[lo:hi].argmax(); P=np.abs(F)**2; fr=np.fft.rfftfreq(2*n,1/s); T.append((ac[k],s/k,(P*fr).sum()/P.sum(),e))
    if not T: return None
    T=np.array(T); w=T[:,3]; return dict(dur=round(len(a)/s,2),tom=round((T[:,0]*w).sum()/w.sum(),2),f0=int(np.median(T[:,1])),centro=int((T[:,2]*w).sum()/w.sum()))
if __name__=='__main__':
    for f in sys.argv[1:]: print(f.split('/')[-1],mede(f))
