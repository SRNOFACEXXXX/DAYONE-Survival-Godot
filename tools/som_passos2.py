"""Passos novos: calcanhar + ponta, peso de bota e textura curta, so com gravacoes ja baixadas (antes: tools/som_decodifica.py no Blender).
O chiado antigo vinha da areia Fantozzi (74 a 85% acima de 2 kHz, granulado continuo ate 0,4 s) posta como camada principal de terra e mato. -> src_assets/som_novo/passo_*.wav"""
import sys,os; sys.path.insert(0,'tools'); sys.path.insert(0,'teaser/som')
import numpy as np; from wavio import rd,wr; from sintese import kw
SR=44100; O='src_assets/som_novo/'; BR=O+'_brutos/'
def L(n):
    x=rd(BR+n+'.wav')[0][:,0]; i=np.argmax(np.abs(x)>np.abs(x).max()*.10); x=x[max(0,i-int(.0015*SR)):]; return x/np.abs(x).max()
def pitch(a,k): n=int((len(a)-1)/k); return np.interp(np.arange(n)*k,np.arange(len(a)),a) # k<1 = mais grave e pesado
def filt(x,lo=0,hi=0,o=2):
    N=len(x)*2+4096; f=np.fft.rfftfreq(N,1/SR); g=np.ones(len(f))
    if hi: g/=np.sqrt(1+(f/hi)**(2*o))
    if lo: r=(f/lo)**o; g*=r/np.sqrt(1+r*r)
    return np.fft.irfft(np.fft.rfft(x,N)*g,N)[:len(x)]
def env(x,w=.004): m=int(w*SR); return np.sqrt(np.convolve(x*x,np.hanning(m)/np.hanning(m).sum(),'same'))
def limpa(x,db=-26,r=1.6): e=env(x); return x*np.minimum(1,(e/(e.max()*10**(db/20)))**r) # expansor: abaixo do limiar, o chiado some
def curto(x,ini,tau): t=np.arange(len(x))/SR; return x*np.exp(-np.maximum(t-ini,0)/tau) # deixa o ataque e encurta o resto
def ene(x): return x/np.sqrt((x*x).sum()/SR/.05+1e-12) # mesma energia por camada
def soma(P,d=.40):
    y=np.zeros(int(d*SR))
    for a,g,t in P: i=int(t*SR); m=min(len(a),len(y)-i); y[i:i+m]+=a[:m]*g
    return y
def nk(x): y=kw(np.r_[x,np.zeros(SR//5)]).astype(float)**2; c=np.r_[0,np.cumsum(y)]; w=int(.1*SR); return 10*np.log10((c[w:]-c[:-w]).max()/w)
def passo(k,v):
    r=np.random.default_rng(1000+v*17+sum(map(ord,k))); p=lambda c,s=.06:c*(1+r.uniform(-s,s)); g=lambda n,q,i=0:L(f'{n}_{(v*2+i)%q}'); dt=r.uniform(.078,.108); a=r.uniform(.45,.68)
    bota=lambda c,hi,i=0:ene(limpa(filt(pitch(g('boots',9,i),p(c)),55,hi)))
    if k=='pedra': # asfalto e concreto: sola dura, estalo curto, um grao de areia
        S=L('fan_Stone'+('L1','R1','L2','R2','L3','R3')[v]); P=[(ene(limpa(filt(pitch(g('tile',9),p(.86)),60,7000))),1.,0),(bota(.78,1500),.55,.002),(ene(curto(limpa(filt(pitch(S,p(.86)),220,4800)),.02,.026)),.46,.012),(ene(limpa(filt(pitch(g('tile',9,3),p(1.04)),160,6500))),a*.62,dt),(ene(curto(limpa(filt(g('gravel',10,1),350,5200),-14),.01,.03)),.28,dt+.012)]
    elif k=='terra': # chao batido e cascalho fino: baque surdo e esmagar curto
        P=[(bota(.66,800),1.,0),(ene(curto(limpa(filt(pitch(g('gravel',10),p(.80)),110,4600),-18),.03,.040)),.85,.003),(ene(limpa(filt(pitch(g('tile',9,2),p(.72)),90,3500))),.40,0),(bota(.78,1000,4),a*.6,dt),(ene(curto(limpa(filt(pitch(g('gravel',10,5),p(.95)),180,5200),-16),.02,.034)),a*.95,dt+.004)]
    elif k=='mato': # solo fofo com capim: baque macio e dois rocados curtos de talo
        T=lambda i,c,hi:ene(curto(limpa(filt(pitch(L('fan_Sand'+('L1','R1','L3','R3','L2','R2')[(v+i)%6]),p(c)),260,hi,3),-13,2.2),.035,.032))
        P=[(ene(limpa(filt(pitch(g('grass',9),p(1.1)),70,700))),.70,0),(bota(.70,650),.65,.018),(ene(curto(limpa(filt(pitch(g('gravel',10,3),p(.75)),150,2800),-16),.03,.04)),.55,.015),(T(0,.58,3600),.42,.002),(T(3,.66,4000),.38*a/.55,dt+.02),(bota(.8,700,3),a*.5,dt+.01)]
    elif k=='madeira': # tabua oca: pancada, no da madeira
        w=lambda c,i=0:ene(filt(pitch(g('wood',9,i),p(c)),75,3000)); n=lambda i,c:ene(filt(pitch(L(f'as_h_walk_{1+(v+i)%3}'),p(c)),130,5500))
        P=[(curto(w(1.05),.05,.07),.75,0),(n(0,.82),.75,.001),(ene(filt(pitch(g('tile',9),p(.76)),120,4500)),.52,0),(n(1,1.0),a*.75,dt),(curto(w(1.25,3),.03,.05),a*.45,dt)]
    elif k=='metal': # chapa: batida e zumbido curto
        P=[(ene(curto(limpa(filt(pitch(g('metal',8),p(.86)),75,6500),-38),.05,.075)),1.,0),(bota(.8,1200),.55,0),(ene(curto(limpa(filt(pitch(g('metal',8,3),p(1.02)),180,6500),-34),.03,.055)),a*.75,dt)]
    else: # agua rasa: chapada, corpo e respingo
        P=[(ene(limpa(filt(pitch(g('water',5),p(.84)),70,4200),-34)),1.,0),(bota(.7,700),.5,.004),(ene(limpa(filt(pitch(g('water',5,2),p(1.02)),260,4800),-30)),a*.7,dt+.015),(ene(curto(limpa(filt(pitch(g('water',5,3),p(1.25)),700,4500),-22),.03,.05)),.16,dt+.07)]
    x=filt(soma(P),52,7500); t=np.arange(len(x))/SR; x*=np.minimum(1,np.exp(-(t-.20)/.045))*np.minimum(t/.0012,1); x[-int(.05*SR):]*=.5+.5*np.cos(np.pi*np.linspace(0,1,int(.05*SR))); return x
if __name__=='__main__':
    for k in('terra','mato','pedra','madeira','metal','agua'):
        alvo=np.mean([nk(rd(f'game/a/som/passo_{k}_{v+1}.wav')[0][:,0]) for v in range(6)]); X=[passo(k,v) for v in range(6)]; X=[x*10**((alvo-nk(x))/20) for x in X]; pk=max(np.abs(x).max() for x in X); q=min(1,.93/pk)
        for v,x in enumerate(X): wr(O+f'passo_{k}_{v+1}.wav',x*q,SR)
        print(k,'nivel K antigo %.1f, novo %.1f dB'%(alvo,alvo+20*np.log10(q)))
