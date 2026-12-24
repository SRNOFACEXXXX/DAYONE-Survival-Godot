"""Sons da muralha, todos por síntese própria: gemido e estrondo do metal (muro_0..4), sirene, portão e batida final. -> game/a/som/muro_*.wav"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from som import *
def eco(x,cauda,mol=.55,seed=1,pre=((.38,.5),(.83,.36),(1.47,.27),(2.3,.18))): # vale fechado por 1 km de concreto
    r=np.random.default_rng(seed); n=len(x)+int(cauda*SR); N=2**int(np.ceil(np.log2(n+cauda*SR))); X=np.fft.rfft(x,N); o=[]
    for c in range(2):
        m=int(cauda*SR); t=np.arange(m)/SR; g=r.standard_normal(m); h=filt(g,45,2600)*np.exp(-t/(cauda*.13))*.5+filt(g,35,420)*np.exp(-t/(cauda*.27)); h*=np.minimum(t/.12,1); h/=np.sqrt((h**2).sum()); y=np.fft.irfft(X*np.fft.rfft(h,N),N)[:n]; z=np.zeros(n); z[:len(x)]=x
        for d,q in pre: k=int(d*(1.03 if c else 1)*SR); e=filt(x,40,1500/(1+d)); z[k:k+len(x)]+=e[:n-k]*q
        o.append(z*(1-mol)+y*mol*np.sqrt((x**2).mean()*len(x))/max(np.sqrt((y**2).mean()*n),1e-9)*1.1)
    return np.stack(o,1)
def viga(f0,d,seed,brilho=1.): # chapa enorme: modos inarmônicos com batimento
    r=np.random.default_rng(seed); t=np.arange(int(d*SR))/SR; y=0*t
    for i in range(34):
        k=i+1; f=f0*(k**1.32)*(1+r.uniform(-.03,.03)); a=np.exp(-i*.11/brilho)*r.uniform(.4,1); dec=d*.34/(1+.10*i)
        if f<9000: y+=a*np.exp(-t/dec)*(np.sin(2*np.pi*f*t+r.uniform(0,6.28))+.7*np.sin(2*np.pi*f*1.0037*t+r.uniform(0,6.28)))
    return y
def pom(f0,d,seed,brilho=.6): # pancada grave que ressoa
    n=int(d*SR); t=np.arange(n)/SR; y=norm(viga(f0,d,seed,brilho))*.75+np.sin(2*np.pi*(f0*.62*t+9*.05*(1-np.exp(-t/.05))))*np.exp(-t/(d*.22))*1.1+filt(nz(d)[:n],60,900)*np.exp(-t/.07)*.8; return y*np.minimum(t/.006,1)
def range_(d,fa,fb,seed,aspero=.6): # metal raspando metal: agarra e solta, com ressonâncias fixas de chapa
    r=np.random.default_rng(seed); n=int(d*SR); t=np.arange(n)/SR; m=np.interp(t,np.linspace(0,d,9),fa+(fb-fa)*np.linspace(0,1,9)+r.uniform(-.10,.10,9)*fa); m=filt(m-m[0],0,6)+m[0]; j=filt(r.standard_normal(n),0,34); m=m*(1+aspero*.05*j/np.abs(j).max()*3); ph=np.cumsum(m)/SR; s=2*(ph%1)-1; s=sat(s+.35*np.sin(2*np.pi*ph*2.01),2.2); s+=filt(r.standard_normal(n),700,5200)*.25*(.5+.5*s)
    y=0*t; S=np.fft.rfft(s); f=np.fft.rfftfreq(n,1/SR)
    for q in np.sort(np.exp(r.uniform(np.log(110),np.log(4300),13))): bw=q*.018; y+=np.fft.irfft(S/(1+((f-q)/bw)**2),n)*r.uniform(.5,1.2)*(q/500)**-.12
    a=np.interp(t,np.linspace(0,d,14),np.r_[0,r.uniform(.25,1,12),0]); return norm(y)*filt(a,0,7)
def junta(*p):
    n=max(int(a*SR)+len(x) for a,x,g in p); y=np.zeros(n)
    for a,x,g in p: k=int(a*SR); y[k:k+len(x)]+=norm(x)*g
    return y
def grava(n,x,p=.86): wr(O+n+'.wav',fade(norm(sat(norm(x),1.35),p),1.6),SR); print(n,round(len(x)/SR,1),'s')
if __name__=='__main__':
    V={0:lambda:eco(junta((0,pom(41,5,1),1),(1.55,pom(33,6,2),.95)),7,.5,1), # pom... fom
    1:lambda:eco(junta((0,range_(4.2,190,118,3),.62),(3.7,pom(37,6,4),1)),7,.5,2),
    2:lambda:eco(junta((0,pom(46,4,5,.9),.9),(.5,range_(5.2,96,150,6,.9),.7),(5.4,pom(30,6,7),.8)),7,.52,3),
    3:lambda:eco(junta((0,range_(2.6,430,610,8,.5),.45),(2.3,range_(3.4,310,170,9,.8),.6),(5.3,pom(39,5,10),.8)),8,.56,4),
    4:lambda:eco(junta((0,viga(27,8,11,.5),.9),(.9,pom(35,6,12,.4),.8),(2.8,pom(29,6,13,.4),1)),8,.55,5)}
    def sirene():
        d=16.; t=np.arange(int(d*SR))/SR; f=np.interp(t,[0,3.2,7,8.6,11.6,13,16],[70,232,232,176,232,228,60]); y=0
        for q,g in((1,1),(1.006,.7),(1.5,.45)): ph=np.cumsum(f*q)/SR; y=y+g*sat(np.sin(2*np.pi*ph)+.45*np.sin(4*np.pi*ph)+.22*np.sin(6*np.pi*ph),2.4)
        y=filt(y+nz(d)[:len(t)]*.05,110,2300); return eco(y*np.interp(t,[0,2,14,16],[0,1,1,0]),8,.55,6)
    def portao():
        d=33.; t=np.arange(int(d*SR))/SR; g=filt(nz(d)[:len(t)],22,170); g=g/g.std()*.22*(1+.5*np.sin(2*np.pi*1.7*t)*.6); y=g*np.interp(t,[0,4,5.5,30,33],[0,.1,1,1,0]); p=[(0,pom(44,4,21),.9),(1.6,pom(38,4,22),.8),(3.2,pom(35,5,23),.9)]+[(5+i*4.3,range_(4.6,[120,86,140,104,92,132][i],[96,128,88,126,140,70][i],30+i,.8),.5) for i in range(6)]+[(5+i*1.31,pom(60+i%3*7,1.4,50+i),.22) for i in range(20)]+[(30.6,pom(31,6,24),1)]; q=junta(*p); n=max(len(q),len(y)); z=np.zeros(n); z[:len(q)]+=q; z[:len(y)]+=y*1.6; return eco(z,6,.4,7)
    F={**{f'muro_{i}':f for i,f in V.items()},'muro_sirene':sirene,'muro_portao':portao,'muro_bate':lambda:eco(junta((0,pom(28,6,41),1),(.4,pom(52,3,42,1.),.5)),7,.5,8)}
    for k in sys.argv[1:] or F: grava(k,F[k]())
