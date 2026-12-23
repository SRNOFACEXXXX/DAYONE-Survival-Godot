"""espectrograma + nível de shots/<nome>.wav -> shots/<nome>.jpg"""
import sys,numpy as np; sys.path.insert(0,'tools'); from wavio import rd; from PIL import Image
for n in sys.argv[1:]:
    a,sr=rd('shots/%s.wav'%n); m=a.mean(1); N=1024; H=max(256,len(m)//1400); F=np.array([np.abs(np.fft.rfft(m[i:i+N]*np.hanning(N))) for i in range(0,len(m)-N,H)]).T; d=20*np.log10(F+1e-6); y=np.geomspace(2,511,260).astype(int)[::-1]
    im=np.clip((d[y]+55)/90*255,0,255).astype(np.uint8); Image.fromarray(im).save('shots/%s.jpg'%n)
    k=int(.05*sr); e=20*np.log10(np.array([np.sqrt((m[i:i+k]**2).mean()) for i in range(0,len(m)-k,k)])+1e-6); print(n,'%.1fs'%(len(m)/sr),'pico %.2f'%np.abs(m).max(),'dB p10/50/90/max',np.percentile(e,[10,50,90,100]).round(1))
