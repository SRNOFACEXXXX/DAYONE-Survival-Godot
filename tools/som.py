"""Banco de som do 2.0: tiros a partir de gravações CC0 (Free Firearm Sound Library) + síntese própria. -> game/a/som/*.wav"""
import sys,os,glob,numpy as np; sys.path.insert(0,'tools'); from wavio import rd,wr
O='game/a/som/'; os.makedirs(O,exist_ok=True); SR=44100; R=np.random.default_rng(7); B='src_assets/dl/fire/Prepared SFX Library/'
def filt(x,lo=0,hi=1e9,sl=2.):
    n=len(x); f=np.fft.rfftfreq(n,1/SR); g=1/(1+(f/hi)**(2*sl)); g*= (f/max(lo,1e-3))**(2*sl)/(1+(f/max(lo,1e-3))**(2*sl)) if lo>0 else 1; return np.fft.irfft(np.fft.rfft(x,axis=0)*(g if x.ndim==1 else g[:,None]),n,axis=0)
def res(a,s):
    n=int(len(a)*SR/s); a=np.apply_along_axis(lambda c:np.fft.irfft(np.fft.rfft(c)[:n//2+1],n),0,a)*(n/len(a)); return a
def env(n,at,de): t=np.arange(n)/SR; return np.minimum(t/max(at,1e-4),1)*np.exp(-t/de)
def nz(d): return R.standard_normal(int(d*SR))
def norm(x,p=.9): return x/np.abs(x).max()*p
def fade(x,d=.02): k=int(d*SR); x=x.copy(); w=np.linspace(1,0,k); x[-k:]*=w if x.ndim==1 else w[:,None]; return x
def sat(x,k): return np.tanh(x*k)/np.tanh(k)
def tiro(f,i0,nome,peso=1.,dur=2.6,var=0):
    a,s=rd(f); a=a[int(max(i0-.004,0)*s):int((i0+dur)*s)]; a=res(a,s); a/=np.abs(a).max(); n=len(a); t=np.arange(n)/SR
    # estalo gravado + corpo comprimido + soco grave + cauda que rola pelo vale
    corpo=filt(sat(a,3.5),35,5200)*np.exp(-t/.16)[:,None]; est=filt(a,1800,15000)*np.exp(-t/.022)[:,None]
    f0=(62+4*var); soco=np.sin(2*np.pi*(f0*t+34*.035*(1-np.exp(-t/.035))))*np.exp(-t/.11)*np.minimum(t/.0015,1)
    c=sat(filt(a,60,1900),2.)*np.minimum(t/.05,1)[:,None]*np.exp(-t/.75)[:,None]; ec=np.zeros_like(c)
    for d,g,p in((.11,.5,.3),(.19,.4,-.4),(.34,.34,.5),(.52,.25,-.5),(.83,.18,.2),(1.2,.12,-.2)): k=int(d*SR*(1+.03*var)); q=filt(c,50,1500/(1+d)); ec[k:]+=q[:n-k]*g*np.array([1+p,1-p])
    x=corpo*1.0+est*.8+soco[:,None]*1.05*peso+c*.45+ec*.8; wr(O+nome+'.wav',fade(norm(sat(x,1.5),.97),.3),SR)
def pico(f):
    a,s=rd(f); m=np.abs(a).max(1); k=int(.002*s); m=m[:len(m)//k*k].reshape(-1,k).max(1); L=[]; i=0
    while i<len(m):
        if m[i]>.75: L.append(i*.002); i+=int(1.2/.002)
        else: i+=1
    return L
if __name__=='__main__':
    for g,n,p in(('Mosin Nagant','mosin',1.25),('AK-47','ak',.95),('Smith & Wesson 642','revolver',1.05),('Tikka','longe',.5)):
        fs=sorted(glob.glob(B+glob.escape(g)+'/**/*.wav',recursive=True)); C=[(f,i) for f in fs for i in pico(f)]; print(g,len(fs),[(os.path.basename(f),round(i,2)) for f,i in C][:8])
        for v in range(3): f,i=C[v%len(C)]; tiro(f,i,f'tiro_{n}_{v+1}',p,2.6 if n!='ak' else 1.9,v)
    a,s=rd(O+'tiro_longe_1.wav'); t=np.arange(len(a))/SR # disparo distante do teaser
    x=filt(a,40,700)*np.minimum(t/.03,1)[:,None]; y=np.zeros((int(5*SR),2))
    for d,g in((0,1),(.23,.5),(.61,.42),(1.1,.3),(1.8,.18)): k=int(d*SR); m=min(len(x),len(y)-k); y[k:k+m]+=filt(x,40,700/(1+d))[:m]*g
    wr(O+'tiro_distante.wav',fade(norm(y,.8),.8),SR)
    # passos: calcanhar + ponta + textura do piso
    def passo(k,v):
        n=int(.42*SR); t=np.arange(n)/SR; y=np.zeros(n)
        for d,g in((0,1.),(.085+R.random()*.03,.55)):
            q=nz(.42)[:n]; e=env(n,.004,.045 if k!='terra' else .07); 
            if k=='terra': z=filt(q,60,420)*e*1.6+filt(q,1500,5200)*env(n,.012,.075)*np.abs(filt(nz(.42)[:n],5,70))*2.2*3
            elif k=='mato': z=filt(q,60,300)*e*1.1+filt(q,2200,9000)*env(n,.03,.12)*np.abs(filt(nz(.42)[:n],8,110))*9
            elif k=='pedra': z=filt(q,90,700)*env(n,.001,.022)*2.2+filt(q,1800,7000)*env(n,.002,.035)*.55
            elif k=='madeira': z=np.sin(2*np.pi*(96+R.random()*22)*t)*env(n,.002,.06)*.55+filt(q,120,900)*env(n,.002,.035)*1.5+filt(q,2000,5000)*env(n,.002,.02)*.2
            elif k=='metal': z=sum(np.sin(2*np.pi*f*t+f)*env(n,.001,.05+30/f)*.22 for f in(211,347,533,891,1420))+filt(q,300,2500)*env(n,.001,.02)
            else: z=filt(q,150,1400)*env(n,.02,.13)*1.6
            i=int(d*SR); y[i:]+=z[:n-i]*g
        pass # passos agora são gravações: tools/som_passos.py
    for k in('terra','mato','pedra','madeira','metal','agua'): [passo(k,v) for v in range(1,6)]
    def mec(nome,ev,d): # sons mecânicos: (tempo, freq, peso, aspereza)
        n=int(d*SR); y=np.zeros(n)
        for t0,f,g,h in ev:
            m=int(.22*SR); t=np.arange(m)/SR; z=sum(np.sin(2*np.pi*f*r*t+r)*np.exp(-t/(.018/r**.5+.006))*w for r,w in((1,1),(1.83,.7),(2.71,.6),(4.2,.4)))*.35+filt(nz(.22)[:m],700,9000)*np.exp(-t/.007)*h; i=int(t0*SR); k=min(m,n-i); y[i:i+k]+=z[:k]*g
        return y
    def raspa(y,t0,d,lo,hi,g): m=int(d*SR); i=int(t0*SR); y[i:i+m]+=filt(nz(d)[:m],lo,hi)*np.sin(np.linspace(0,np.pi,m))**.7*g; return y
    y=mec('f',[(.02,820,1,1),(.10,520,.6,.8),(.34,410,1.1,1.2),(.58,460,.8,1),(.80,690,1.2,1.3)],1.1); y=raspa(y,.12,.2,900,5000,.35); y=raspa(y,.60,.18,900,5000,.4); wr(O+'ferrolho.wav',norm(y,.7),SR)
    y=mec('r',[(.10,540,.8,1),(.55,300,.9,1.4),(1.30,380,1.1,1.5),(1.42,620,.8,1),(2.05,480,1,1.2),(2.25,760,1.2,1.3)],2.6); y=raspa(y,.6,.35,300,2600,.2); y=raspa(y,1.05,.25,400,3000,.25); wr(O+'recarga_ak.wav',norm(y,.7),SR)
    y=mec('v',[(.08,900,.8,1),(.30,1300,.5,.6),(.42,1500,.4,.5),(.95,1150,.5,.5),(1.15,1250,.45,.5),(1.35,1100,.5,.5),(1.95,700,1.1,1.2)],2.3); wr(O+'recarga_revolver.wav',norm(y,.65),SR)
    wr(O+'seco.wav',norm(mec('s',[(.0,1250,1,1)],.16),.45),SR); wr(O+'saca.wav',norm(raspa(mec('d',[(.22,520,.5,.8)],.5),.0,.3,300,2600,.35),.45),SR)
    for v in range(1,4): y=mec('c',[(.0,3100+300*v,1,.3),(.09,2800,.6,.2),(.15+.02*v,3300,.35,.2)],.5); wr(O+f'capsula_{v}.wav',norm(y,.3),SR)
    for k,(lo,hi,d) in {'terra':(80,1800,.09),'madeira':(180,2600,.05),'metal':(900,9000,.05),'pedra':(400,7000,.06)}.items():
        for v in(1,2):
            n=int(.6*SR); t=np.arange(n)/SR; y=filt(nz(.6)[:n],lo,hi)*env(n,.0006,d)*2+filt(nz(.6)[:n],lo*2,hi)*env(n,.05,.12)*.25
            if k=='metal': y+=sum(np.sin(2*np.pi*f*(1+v*.07)*t)*np.exp(-t/.13)*.3 for f in(1240,2310,3890))
            wr(O+f'impacto_{k}_{v}.wav',norm(y,.75),SR)
    # respiração, coração, dor
    def resp(d,inn): n=int(d*SR); q=nz(d)[:n]; e=np.sin(np.linspace(0,np.pi,n))**1.6; return (filt(q,500 if inn else 260,2600 if inn else 1500)+.5*filt(q,1000,1400))*e
    def cic(a,b,p): return np.concatenate([resp(a,True)*.8,np.zeros(int(p*SR)),resp(b,False),np.zeros(int(p*1.6*SR))])
    pass # respiração agora é gravação: tools/som_passos.py
    n=int(.9*SR); t=np.arange(n)/SR; y=sum(g*np.sin(2*np.pi*48*np.maximum(t-d,0))*np.exp(-np.maximum(t-d,0)/.06)*(t>=d) for d,g in((0,1),(.27,.7))); wr(O+'coracao.wav',norm(y,.8),SR)
    # ambiência em laço (emenda por crossfade)
    def laco(x,c=1.5): k=int(c*SR); w=np.linspace(0,1,k)[:,None]; y=x[:-k].copy(); y[:k]=y[:k]*np.sqrt(w)+x[-k:]*np.sqrt(1-w); return y
    N=int(25.5*SR); T=np.arange(N)/SR; lf=lambda f,s:np.clip(.55+.45*filt(np.random.default_rng(s).standard_normal(N),0,f,1)/filt(np.random.default_rng(s).standard_normal(N),0,f,1).std()*.6,.08,2)
    v=np.stack([filt(R.standard_normal(N),60,420,1)*lf(.25,1)+filt(R.standard_normal(N),1400,5200,1)*lf(.35,2)**2*.35 for _ in(0,1)],1); wr(O+'vento_loop.wav',norm(laco(v),.5),SR)
    m=np.stack([filt(R.standard_normal(N),30,130,1)*lf(.12,3)*2+filt(R.standard_normal(N),300,2600,1)*lf(.12,3)**3*.8 for _ in(0,1)],1); wr(O+'mar_loop.wav',norm(laco(m),.6),SR)
    c=np.stack([filt(R.standard_normal(N),700,11000,1)*.4+filt(np.where(R.random(N)>.9993,R.random(N)*22,0),900,6000,1) for _ in(0,1)],1); wr(O+'chuva_loop.wav',norm(laco(c),.5),SR)
    g=np.zeros((N,2))
    for i in range(5): f=3900+i*310; p=R.random()*2; am=((T*(1.1+i*.13)+p)%1<.32)*(np.sin(2*np.pi*31*T)>0); g+=(filt(np.sin(2*np.pi*f*T)*am,2000,9000)*(.5+.1*i))[:,None]*np.array([R.random()+.2,R.random()+.2])
    wr(O+'grilos_loop.wav',norm(laco(g),.35),SR)
    # corvos e bater de asas
    for v in range(1,4):
        n=int(.42*SR); t=np.arange(n)/SR; f=520+60*v+90*np.sin(np.pi*t/.42); ph=2*np.pi*np.cumsum(f)/SR; y=sum(np.sin(ph*k)/k**.6 for k in range(1,14))*(1+.8*filt(nz(.42)[:n],30,160)*6)*np.sin(np.pi*np.minimum(t/.42,1))**.6; wr(O+f'corvo_{v}.wav',norm(filt(y,700,4200),.6),SR)
    n=int(3.*SR); y=np.zeros((n,2))
    for i in range(90): t0=(R.random()**1.4)*2.7; m=int(.09*SR); k=int(t0*SR); k=min(k,n-m); y[k:k+m]+=(filt(nz(.09)[:m],180,2200)*np.sin(np.linspace(0,np.pi,m))**2)[:,None]*np.array([R.random(),R.random()])*(1-t0/3.2)
    wr(O+'revoada.wav',norm(y,.7),SR)
    for nome,f,d,g in(('ui_passa',0,.035,.10),('ui_ok',1,.09,.22),('ui_nao',2,.12,.2)): n=int(.2*SR); t=np.arange(n)/SR; wr(O+nome+'.wav',norm(filt(nz(.2)[:n],[1500,220,120][f],[6000,2600,700][f])*env(n,.001,d*.3),g),SR)
    n=int(.5*SR); wr(O+'pega.wav',norm(filt(nz(.5)[:n],250,3200)*env(n,.05,.10),.4),SR); wr(O+'pulo.wav',norm(filt(nz(.5)[:n],200,1500)*env(n,.03,.07),.3),SR)
    t=np.arange(n)/SR; wr(O+'queda.wav',norm(filt(nz(.5)[:n],50,600)*env(n,.002,.07)*2+np.sin(2*np.pi*58*t)*env(n,.002,.08),.8),SR)
    for v in(1,2): n=int(.35*SR); t=np.arange(n)/SR; f=135+12*v-60*t; ph=2*np.pi*np.cumsum(f)/SR; y=sum(np.sin(ph*k)*np.exp(-((k*130-[620,520][v-1])/420)**2) for k in range(1,22))*env(n,.015,.10)+filt(nz(.35)[:n],500,2500)*env(n,.02,.08)*1.2; wr(O+f'dor_{v}.wav',norm(filt(y,90,3000),.6),SR)
    print('OK',len(os.listdir(O)))
