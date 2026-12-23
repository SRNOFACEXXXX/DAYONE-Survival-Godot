"""Passos e respiração a partir de GRAVAÇÕES (não síntese). Roda no Python do Blender (aud lê flac/ogg). -> game/a/som/passo_*, resp_*"""
import aud,glob,sys,numpy as np
sys.path.insert(0,'tools'); from wavio import wr
SR=44100; B='src_assets/dl/som/'; O='game/a/som/'; R=np.random.default_rng(11)
def L(p):
    s=aud.Sound(p); r,c=s.specs; a=np.asarray(s.data(),np.float64).reshape(-1,int(c)).mean(1); return pitch(a,r/SR)
def pitch(a,k): n=int(len(a)/k); return np.interp(np.arange(n)*k,np.arange(len(a)),a) # k>1 = mais agudo e curto
def filt(x,lo=0,hi=1e9):
    f=np.fft.rfftfreq(len(x)*2,1/SR); g=1/np.sqrt(1+(f/hi)**6)*(1/np.sqrt(1+(lo/np.maximum(f,1e-3))**6) if lo else 1); return np.fft.irfft(np.fft.rfft(x,len(x)*2)*g)[:len(x)]
def fim(x,a=.002,d=.05): x=x.copy(); i=int(a*SR); x[:i]*=np.linspace(0,1,i); k=min(int(d*SR),len(x)); x[-k:]*=np.linspace(1,0,k)**1.5; return x
def nivel(x,r): # nível pelo trecho mais forte de 60 ms, sem estourar
    n=int(.06*SR); e=np.sqrt(np.convolve(x*x,np.ones(n)/n,'same').max()); x=x*r/e; p=np.abs(x).max(); return np.tanh(x/p*1.15)/np.tanh(1.15)*min(p,.92)
def soma(*P):
    n=max(len(a)+int(d*SR) for a,_,d in P); y=np.zeros(n)
    for a,g,d in P: i=int(d*SR); y[i:i+len(a)]+=a*g
    return y
def corta(x): # tira silêncio do começo: o som sai junto com o pé
    i=np.argmax(np.abs(x)>np.abs(x).max()*.06); return x[max(0,i-int(.003*SR)):]
F=lambda k:[corta(L(p)) for p in sorted(glob.glob(B+f'fantozzi/x/**/flac/*{k}*.flac',recursive=True))]
P=lambda k:[corta(L(p)) for p in sorted(glob.glob(B+f'passos/x/footsteps/{k}/*.ogg'))]
areia,pedra=F('Sand'),F('Stone'); grama,casc,mad,met,agua,bota=(P(k) for k in('grass','gravel','wood','metal','water','boots')); nm=lambda a:a/np.sqrt((a**2).mean()*len(a)/SR+1e-12)*.1
for v in range(6):
    p=lambda s=.05:1+R.uniform(-s,s); g=lambda A,i=0:nm(A[(v+i)%len(A)]); peso=filt(g(bota),55,240) # peso do corpo na sola, bem embaixo da gravação
    S={'terra':soma((filt(pitch(g(areia),.86*p()),90,3800),.8,0),(filt(g(casc,2),120,3000),.5,.012),(peso,.75,0)),
       'mato':soma((filt(pitch(g(areia,1),.94*p()),160,6500),.75,0),(filt(g(grama),90,5000),.55,.01),(filt(pitch(g(areia,3),1.12*p()),1200,7500),.30,.09),(peso,.5,0)),
       'pedra':soma((filt(pitch(g(pedra),.93*p()),70,5200),1.,0),(filt(g(casc),500,5200),.16,.02),(peso,.55,0)),
       'madeira':soma((filt(pitch(g(mad),.95*p()),65,4200),1.,0),(filt(g(pedra,2),300,3200),.22,.004)),
       'metal':soma((filt(pitch(g(met),.92*p()),90,5200),1.,0),(peso,.5,0)),
       'agua':soma((filt(pitch(g(agua),.95*p()),90,6500),1.,0),(peso,.3,0))}
    for k,x in S.items(): wr(O+f'passo_{k}_{v+1}.wav',fim(nivel(filt(x,50,9000),{'terra':.17,'mato':.14,'pedra':.17,'madeira':.19,'metal':.16,'agua':.18}[k]),.002,.09),SR)
b=filt(L(B+'nhfea/x/sound/as_h_breath.wav'),170,6200)
for n,T in(('in',[(.09,.36),(.80,1.07),(1.54,1.80)]),('out',[(.37,.78),(1.10,1.50),(1.81,2.19)])):
    for i,(a,c) in enumerate(T): x=pitch(b[int(a*SR):int(c*SR)],.84 if n=='in' else .76); x=filt(filt(x,150,2900 if n=='in' else 2100),0,5000); wr(O+f'resp_{n}_{i+1}.wav',fim(nivel(x,.13),.04,.12),SR)
print('OK passos',6*6,'respiração 6')
