import numpy as np,wave,sys,glob
for n in sys.argv[1:]:
    w=wave.open(f'game/a/som/{n}.wav'); sr=w.getframerate(); x=np.frombuffer(w.readframes(-1),np.int16).reshape(-1,w.getnchannels()).mean(1)/32768; N=min(4096,len(x)); h=np.hanning(N); s=[np.abs(np.fft.rfft(x[i:i+N]*h))**2 for i in range(0,len(x)-N+1,N//2)]; p=np.mean(s,0)/(h@h)/N; f=np.fft.rfftfreq(N,1/sr)
    b=[10*np.log10(p[(f>=a)&(f<c)].sum()+1e-12) for a,c in((20,120),(120,400),(400,1200),(1200,4000),(4000,16000))]; d=10*np.log10(p+1e-14); md=np.array([np.median(d[max(0,i-15):i+16]) for i in range(len(d))]); pk=d-md; i=np.argsort(-pk)[:4]
    print(f'{n:14s} {len(x)/sr:5.1f}s rms {20*np.log10(x.std()+1e-9):6.1f} pico {np.abs(x).max():.2f} bandas',[round(v) for v in b],'tons',[(int(f[k]),round(pk[k])) for k in i])
