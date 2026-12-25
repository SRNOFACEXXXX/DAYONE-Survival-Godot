"""Disparos novos, so com gravacoes reais (Free Firearm Sound Library, CC0): microfone perto = estalo e corpo; microfone longe do mesmo modelo = cauda ao ar livre.
O abafado antigo vinha da senoide 'soco' (62 Hz, 0,11 s) somada em tools/som.py: 91% da energia do arquivo, por cima do estalo real; e tiro_ak_* usava C_27P, que e uma rajada: cada disparo levava ~20 tiros na cauda. -> src_assets/som_novo/tiro_*.wav"""
import sys; sys.path.insert(0,'tools'); import numpy as np; from wavio import rd,wr
SR=44100; B='src_assets/dl/fire/Prepared SFX Library/'; O='src_assets/som_novo/'
def le(f,t,d): # trecho a partir do inicio exato do disparo, 96 -> 44,1 kHz
    a,s=rd(B+f+'.wav'); w=np.abs(a[int((t-.02)*s):int((t+.06)*s)]).max(1); i=int((t-.02)*s)+np.argmax(w>.10*w.max())-int(.0004*s); x=a[i:i+int(d*s)]; n=len(x); m=int(n*SR/s); X=np.fft.rfft(x,axis=0)[:m//2+1]; return np.fft.irfft(X,m,axis=0)*m/n
def filt(x,lo=0,hi=0,o=2):
    N=len(x)+SR//2; f=np.fft.rfftfreq(N,1/SR); g=np.ones(len(f))
    if hi: g/=np.sqrt(1+(f/hi)**(2*o))
    if lo: r=(f/lo)**o; g*=r/np.sqrt(1+r*r)
    return np.fft.irfft(np.fft.rfft(x,N,axis=0)*(g if x.ndim==1 else g[:,None]),N,axis=0)[:len(x)]
def bate(x): y=np.abs(filt(x,120)); return int(np.argmax(y.max(1) if y.ndim==2 else y))
def enche(y,A,ta,Bm,tb): # compressao paralela: levanta o que a gravacao ja tem entre o estalo e o eco, para o tiro ter corpo; o ataque fica intacto
    m=int(.012*SR); h=np.hanning(m); h/=h.sum(); e=np.sqrt(np.convolve((y**2).mean(1),h,'same'))+1e-5; u=np.arange(len(y))/SR; alvo=A*np.exp(-u/ta)+Bm*np.exp(-u/tb); g=np.clip(alvo/e,0,60)*np.clip((u-.002)/.006,0,1); g=np.convolve(np.pad(g,m//2,mode='edge'),h,'same')[m//2:m//2+len(y)]; return y+filt(y*g[:,None],65,6500)*.8
def poe(y,x,t,g=1.): i=int(t*SR); m=min(len(x),len(y)-i); y[i:i+m]+=x[:m]*g
def corpo_longe(f,t): # a explosao em si, no microfone longe: peso real de 60 a 420 Hz, alinhada ao estalo
    x=le(f,t,.4); k=bate(x[:int(.05*SR)]); x=x[max(k-int(.0012*SR),0):].mean(1); u=np.arange(len(x))/SR; x=filt(x,62,430)*np.minimum(u/.0008,1)*np.exp(-np.maximum(u-.03,0)/.045); return x/np.abs(x).max()
def segura(y,teto): # depois de 3 ms o corpo nao passa do teto: ganho suave com antecipacao, sem ceifar onda; o estalo fica sendo o pico
    y=y/np.abs(y[:int(.003*SR)]).max(); m=int(.004*SR); p=np.abs(y).max(1); q=np.pad(p,m,mode='edge'); p=np.lib.stride_tricks.sliding_window_view(q,2*m+1).max(1)[:len(y)]; g=np.minimum(1,teto/np.maximum(p,1e-6)); u=np.arange(len(y))/SR; h=np.hanning(m); h/=h.sum(); g=np.convolve(np.pad(g,m,mode='edge'),h,'same')[m:m+len(y)]; w=np.clip((u-.0025)/.0025,0,1); return y*(1-w+w*g)[:,None]
def fecha(y,d): k=int(d*SR); y=y.copy(); y[-k:]*=(.5+.5*np.cos(np.pi*np.arange(1,k+1)/k))[:,None]**1.5; return y
def perto(f,t,rap,grave,estalo,corpo,mec):
    x=le(f,t,.6); a=x[:,rap]; b=x[:,1-rap]; n=len(a); u=np.arange(n)/SR # rap = canal de ataque mais rapido
    d=int(np.argmax(np.abs(a[:int(.012*SR)])))-int(np.argmax(np.abs(b[:int(.012*SR)]))); b=np.roll(b,d); b[:max(d,0)]=0
    y=filt(a,70); y=y+filt(a,2200)*(10**(estalo/20)-1)*np.exp(-u/.012)            # estalo seco
    y+=filt(filt(b,95,0),0,420)*corpo*np.exp(-u/.060)+filt(filt(a,60,130),0)*grave*np.exp(-u/.05) # corpo curto
    y+=filt(a,900,7000)*mec*np.interp(u,[.03,.05,.16,.24],[0,1,1,0])                # ferrolho e acao
    return y/np.abs(y).max()
def cauda(f,t,d,ini=.045): # microfone longe, ja depois da explosao dele: so o lugar respondendo
    x=le(f,t,d+.1); k=bate(x[:int(.05*SR)]); x=x[k:]; u=np.arange(len(x))/SR; x=filt(x,75,9000)*(np.interp(u,[ini*.4,ini*2.2],[0,1])**1.5)[:,None]; return x/np.sqrt((x[int(.1*SR):int(.5*SR)]**2).mean())
def tiro(nome,dur,cp,cc,rap,gc,peso,cheio,**k):
    y=np.zeros((int(dur*SR),2)); p=perto(*cp,rap,**k); w=corpo_longe(*cc); p[:len(w)]+=w[:len(p)]*peso; poe(y,np.stack([p,p],1),0.); c=cauda(*cc,dur); c=c*[1,.92]; poe(y,c[:len(y)],.0,gc); y=enche(y/np.abs(y).max(),*cheio); y=fecha(segura(filt(y,45),.72),.55); y[:20]*=np.linspace(0,1,20)[:,None]; wr(O+nome+'.wav',y/np.abs(y).max()*.95,SR)
def longe(nome,L,dur,hi,atq,ganho=.8): # disparo de fundo: explosao arredondada pela distancia + vale
    y=np.zeros((int(dur*SR),2)); f,t=L; x=le(f,t,min(dur,3.4)); k=bate(x[:int(.05*SR)]); x=x[max(k-int(.004*SR),0):]; u=np.arange(len(x))/SR; x=filt(x,60,hi,1); x*=np.minimum(u/atq,1)[:,None]**1.5
    x/=np.abs(x).max(); x=np.tanh(x*2.2)/np.tanh(2.2) if atq>.01 else x
    for dt,g,h in((0,1.,hi),(.31,.30,1500),(.62,.24,1100),(1.07,.17,800),(1.74,.11,600),(2.6,.07,450)):
        if dt<dur-.3: e=filt(x,70,h,1); poe(y,e if g==1 else e[:,::-1],dt,g)
    y=enche(y/np.abs(y).max(),.45,.09,.16,.75); y=fecha(y,min(1.,dur*.35)); wr(O+nome+'.wav',y/np.abs(y).max()*ganho,SR)
if __name__=='__main__':
    M,A,R='Mosin Nagant/','AK-47/','Smith & Wesson 642/'
    for v,(p,c) in enumerate((((M+'M_21P',1.03),(M+'M_26P',1.14)),((M+'M_21P',5.02),(M+'M_26P',6.1)),((M+'M_21P',9.15),(M+'M_26P',10.74)))): tiro(f'tiro_mosin_{v+1}',2.6,p,c,1,.034,.52,(.44,.085,.12,.42),grave=.9,estalo=5,corpo=.8,mec=.6)
    for v,(p,c) in enumerate((((A+'C_28P',3.26),(A+'C_31P',.34)),((A+'C_28P',6.02),(A+'C_31P',4.4)),((A+'C_28P',9.16),(A+'C_34P',13.57)))): tiro(f'tiro_ak_{v+1}',1.9,p,c,1,.026,.80,(.44,.055,.085,.30),grave=1.2,estalo=4,corpo=.75,mec=9.)
    for v,(p,c) in enumerate((((R+'V_27P',.8),(R+'V_22P',.67)),((R+'V_27P',6.22),(R+'V_22P',5.51)),((R+'V_27P',.8),('1917/B_16P',5.97)))): tiro(f'tiro_revolver_{v+1}',2.6,p,c,1,.026,.75,(.46,.070,.080,.34),grave=1.4,estalo=4,corpo=.85,mec=1.)
    for v,l in enumerate(((M+'M_26P',1.14),('Tikka/W_24P',.75),('Arisaka/E_18P',.36))): longe(f'tiro_longe_{v+1}',l,2.6,3200,.012)
    longe('tiro_distante',(M+'M_26P',6.1),5.,1100,.022); print('OK tiros')
