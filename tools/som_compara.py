"""Antes e depois por medida, espectrograma e WAV de escuta. uso: python tools/som_compara.py passos|tiros"""
import sys,os; sys.path.insert(0,'tools'); import numpy as np; from wavio import rd,wr; from PIL import Image,ImageDraw
A='game/a/som/'; N='src_assets/som_novo/'; SR=44100; db=lambda v:20*np.log10(v+1e-9)
def mede(p):
    a,s=rd(p); x=a.mean(1); q=np.abs(a).max(1); pk=q.max(); i0=np.argmax(q>pk*.1); ip=q.argmax(); P=(np.abs(np.fft.rfft(a,axis=0))**2).sum(1); f=np.fft.rfftfreq(len(a),1/s); b=[100*P[(f>=l)&(f<h)].sum()/P.sum() for l,h in((0,200),(200,2000),(2000,3e4))]
    w=int(.01*s); e=np.sqrt(np.convolve((a**2).mean(1),np.ones(w)/w,'same')); em=e.max(); k=len(e)-np.argmax(e[::-1]>em*.0316); k2=len(e)-np.argmax(e[::-1]>em*.01); m=int(.001*s); est=a[i0:i0+int(.02*s)]; E=np.abs(np.fft.rfft(est,8192,axis=0))**2; g=np.fft.rfftfreq(8192,1/s); E=E.sum(1)
    return dict(ataque=(ip-i0)/s*1e3,grave=b[0],medio=b[1],agudo=b[2],est2k=100*E[g>2000].sum()/E.sum(),q30=(k-i0)/s*1e3,q40=(k2-i0)/s*1e3,piso=db(np.sqrt((a[-int(.03*s):-int(.005*s)]**2).mean())/pk),pico=pk,crista=db(pk/em),cort=np.abs(a[-1]).max())
def linha(t,L): M=[mede(p) for p in L]; c=lambda k:np.mean([m[k] for m in M]); print(t.ljust(24),'ataque %5.1f ms | grave/medio/agudo %3.0f/%3.0f/%3.0f%% | >2k nos 20 ms iniciais %3.0f%% | cai 30 dB em %4.0f, 40 dB em %4.0f ms | fim %4.0f dB | pico %.2f | crista %4.1f'%tuple(c(k) for k in('ataque','grave','medio','agudo','est2k','q30','q40','piso','pico','crista')))
def espec(x,W,H,fmax=14000,n=1024):
    x=x.mean(1) if x.ndim==2 else x; z=np.r_[np.zeros(n//2),x,np.zeros(n)]; h=np.hanning(n); P=np.array([np.abs(np.fft.rfft(z[i:i+n]*h)) for i in np.linspace(0,len(x),W).astype(int)]); f=np.fft.rfftfreq(n,1/SR); y=np.exp(np.linspace(np.log(fmax),np.log(45),H)); G=np.array([np.interp(y,f,p) for p in P]).T; v=np.clip((db(G/n*4)+85)/80,0,1); return Image.fromarray((np.stack([np.clip(v*2.2-.5,0,1),np.clip(v*2.2-1.1,0,1)**1.2,np.clip(np.sin(v*np.pi*1.05),0,1)*.75+np.clip(v*4-3,0,1)*.25],2)*255).astype('u1'))
def prancha(nomes,dur,saida,n=1024):
    W,H=300,170; im=Image.new('RGB',(W*len(nomes)+4,H*2+30)); d=ImageDraw.Draw(im)
    for i,k in enumerate(nomes):
        for j,p in enumerate((A,N)): x,_=rd(p+k+'.wav'); y=np.zeros((int(dur*SR),2)); m=min(len(x),len(y)); y[:m]=x[:m]; im.paste(espec(y,W-4,H,n=n),(i*W+4,15+j*(H+15))); d.text((i*W+8,2+j*(H+15)),('antes ','depois ')[j]+k,fill=(255,255,255))
    im.save(saida)
def monta(saida,G,passo): # G: lista de (nomes, intervalo)
    y=np.zeros((int(60*SR),2)); t=.3
    for nomes,dt in G:
        for p in(A,N):
            for k in nomes: x,_=rd(p+k+'.wav'); x=np.repeat(x,2,1) if x.shape[1]==1 else x; i=int(t*SR); y[i:i+len(x)]+=x*passo; t+=dt
            t+=.55
        t+=.45
    y=y[:int(t*SR)]; print(saida,'%.1f s pico %.2f'%(t,np.abs(y).max())); wr(saida,y,SR)
if __name__=='__main__':
    if sys.argv[1]=='passos':
        K=('terra','mato','pedra','madeira','metal','agua')
        for k in K:
            for t,p in(('antes ',A),('depois ',N)): linha(t+k,[p+f'passo_{k}_{v}.wav' for v in range(1,7)])
            X=[rd(N+f'passo_{k}_{v}.wav')[0][:,0] for v in range(1,7)]; C=[np.abs(np.fft.irfft(np.fft.rfft(a,65536)*np.conj(np.fft.rfft(b,65536)))).max()/np.sqrt((a@a)*(b@b)) for i,a in enumerate(X) for b in X[i+1:]]; print('   semelhanca entre variacoes: media %.2f max %.2f'%(np.mean(C),max(C)))
        prancha([f'passo_{k}_2' for k in K],.45,N+'_passos.png',512); monta('teaser/som/ouvir_passos.wav',[([f'passo_{k}_{v}' for v in(1,2,3,4,5)],.46) for k in K],1.)
    else:
        K=('mosin','ak','revolver','longe')
        for k in K:
            for t,p in(('antes ',A),('depois ',N)): linha(t+k,[p+f'tiro_{k}_{v}.wav' for v in range(1,4)])
        for t,p in(('antes ',A),('depois ',N)): linha(t+'distante',[p+'tiro_distante.wav'])
        prancha([f'tiro_{k}_1' for k in K]+['tiro_distante'],1.6,N+'_tiros.png'); monta('teaser/som/ouvir_tiros.wav',[([f'tiro_{k}_{v}' for v in(1,2,3)],1.08) for k in K]+[(['tiro_distante'],3.)],.88)
