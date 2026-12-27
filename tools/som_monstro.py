"""Sons do monstro do ferrão -> game/a/som/fer_*.wav
Voz: só gravação em camadas (rosnado, chiado de aranha, ralo gorgolejando, gosma), sem nota musical: a garganta sintetizada virava corneta de elefante e foi reprovada.
Patas de metal: passo robótico gravado (Barkovich, CC-BY 3.0), chapa e ferrolho gravados, motorzinho e pistão feitos aqui."""
import sys,numpy as np; sys.path.insert(0,'tools'); from wavio import rd,wr
O='game/a/som/'; SR=44100; R=np.random.default_rng(77); B=lambda *k:(lambda n:np.interp(np.arange(n)/n,[a for a,_ in k],[b for _,b in k]))
def le(f): a,s=rd(f); a=a.mean(1) if a.ndim>1 else a; a=np.interp(np.arange(int(len(a)*SR/s))*s/SR,np.arange(len(a)),a); return a/np.abs(a).max()
def filt(x,lo=0,hi=1e9,k=4): f=np.fft.rfftfreq(len(x),1/SR); g=1/(1+(f/hi)**k); g=g*((f/lo)**k/(1+(f/lo)**k) if lo else 1); return np.fft.irfft(np.fft.rfft(x)*g,len(x))
nz=lambda n:R.standard_normal(n); nr=lambda x:x/max(np.abs(x).max(),1e-9); sat=lambda x,k:np.tanh(x*k)/np.tanh(k)
def tom(x,r): return np.interp(np.arange(int(len(x)*r))/r,np.arange(len(x)),x) # r>1 = mais grave e lento
def em(y,x,s,g=1.): # soma x em y no segundo s
    k=int(s*SR); m=min(len(x),len(y)-k)
    if m>0: y[k:k+m]+=x[:m]*g
def tubo(x,L,q=26.): # garganta em tubo: três ressonâncias ímpares que mudam com o comprimento (m) ao longo do tempo
    n=len(x); L=np.broadcast_to(L,n); y=np.zeros(n); bl=256
    for h,g in((1,1.),(3,.75),(5,.5),(7,.3)):
        z1=z2=0.; o=np.empty(n)
        for i in range(0,n,bl):
            f=min(343/(4*L[i])*h*(1+.03*np.sin(i/SR*21+h)),9000); r=np.exp(-np.pi*f/q/SR); a1=2*r*np.cos(2*np.pi*f/SR); a2=-r*r; gn=(1-r)*2
            for j in range(i,min(i+bl,n)): v=x[j]*gn+a1*z1+a2*z2; z2=z1; z1=v; o[j]=v
        y+=nr(o)*g
    return nr(y)
W=[le(O+f'passo_agua_{i}.wav') for i in range(1,7)]; FO=le(O+'folego_loop.wav'); CV=[le(O+f'corvo_{i}.wav') for i in(1,2,3)]; ME=le('shots/som/mech.wav'); MT=[le(f'shots/som/metal{i}.wav') for i in range(8)]; FR=le(O+'ferrolho.wav')
def molhado(n,dens,r0=1.1,r1=2.6): # carne molhada: muitos pedacinhos de água, graves, em tempos irregulares; dens = envelope de quantidade
    y=np.zeros(n); t=0
    while t<n:
        d=float(dens[min(t,n-1)]); g=tom(W[R.integers(6)],R.uniform(r0,r1)); k=R.integers(int(.018*SR),int(.075*SR)); a=R.integers(0,max(len(g)-k,1)); g=g[a:a+k]*np.hanning(k)
        if R.random()<d: m=min(k,n-t); y[t:t+m]+=(g*R.uniform(.3,1.))[:m]
        t+=int(SR*R.uniform(.010,.035))
    return nr(filt(y,90,4200))
def bolhas(n,q,f0=130,f1=520): # bolha estourando dentro do tubo: tom que sobe rápido
    y=np.zeros(n)
    for _ in range(q): m=int(R.uniform(.025,.07)*SR); t=np.arange(m)/SR; f=R.uniform(f0,f1); em(y,np.sin(2*np.pi*(f*t+f*R.uniform(3,9)*t*t))*np.exp(-t/R.uniform(.008,.02))*np.minimum(t/.001,1),R.uniform(0,max(n/SR-.08,.01)),R.uniform(.3,1))
    return nr(y)
def ronco(n,f,ir=.16): # tremor da garganta: pulsos moles e desiguais, cada um com ar
    f=np.broadcast_to(f,n)*(1+ir*np.interp(np.arange(n),np.arange(0,n+900,900),R.standard_normal(len(np.arange(0,n+900,900))))); p=np.cumsum(f)/SR; q=p%1; a=.55+.45*np.sin(np.floor(p)*2.4+R.random()*6); return (np.exp(-q*5.5)*np.minimum(q*14,1)-.13)*a
def ar(n,r=1.7): x=tom(FO,r); k=R.integers(0,int(len(x)*.4)); return np.resize(x[k:],n)
def eco(x,g=.3,c=1.):
    y=np.r_[x,np.zeros(int(c*SR))]
    for d,a in((.083,.5),(.19,.38),(.37,.27),(.61,.17),(.9,.1)): em(y,filt(x,70,1500/(1+d)),d,a*g)
    return y
def sai(n,x,p,lim=1.6): x=sat(nr(filt(x,28,15000)),lim); a=int(.004*SR); f=int(.03*SR); x[:a]*=np.linspace(0,1,a); x[-f:]*=np.linspace(1,0,f); wr(O+'fer_'+n+'.wav',nr(x)*p,SR)
A='src_assets/dl/som/amostra/x/wav/'; am=lambda n:le(A+n+'.wav') # gravações/sons do pacote do Fab (Willosuna, licença Standard: não vai ao GitHub)
GR=[am('Horror/monster_growl_01'),am('Horror/monster_growl_02')]; ZU=[am('Monsters/zombie_idle_01'),am('Monsters/zombie_idle_02')]; SP=[am('Monsters/spider_hurt_01'),am('Monsters/spider_hurt_02')]; WR=[am('Monsters/wraith_idle_01'),am('Monsters/wraith_idle_02')]; RL=[am('Water/sink_drain_gurgle_01'),am('Water/sink_drain_gurgle_02')]; SL=[am('Gore/slime_gore_01'),am('Gore/slime_gore_02')]; OS=[am('Gore/bone_crunch_01'),am('Gore/bone_crunch_02')]; RP=[am('Gore/flesh_rip_01'),am('Gore/flesh_rip_02')]; FH=[am('Gore/flesh_hit_light_01'),am('Gore/flesh_hit_light_02'),am('Guns/impact_flesh_01'),am('Guns/impact_flesh_02')]; ST=[am('Gore/stab_deep_01'),am('Gore/stab_deep_02')]; MD=[am('Gore/meat_tenderize_01'),am('Gore/meat_tenderize_02')]; HT=[am('SciFi/hatch_lock_01'),am('SciFi/hatch_lock_02')]; MS=[am('Footsteps/metal_stairs_sneak_01'),am('Footsteps/metal_stairs_sneak_02')]; PN=[am('Crafting/place_metal_panel_01'),am('Crafting/place_metal_panel_02')]; DR=[am('Horror/body_drag_01'),am('Horror/body_drag_02')]
def treme(x,f,q): # garganta mole: a voz falha em pulsos irregulares, nunca vira nota
    n=len(x); g=np.interp(np.arange(n),np.arange(0,n+1500,1500),R.standard_normal(len(np.arange(0,n+1500,1500)))); p=np.cumsum(f*(1+.45*g))/SR; return x*(1-q+q*np.clip(np.sin(2*np.pi*p)*1.6+.5,0,1))
def camada(d,*L): # cada camada entra e sai macia, sem corte seco
    y=np.zeros(int(d*SR))
    for x,s,g in L: x=np.array(x[:max(len(y)-int(s*SR),1)]); k=min(int(.22*SR),len(x)//3); x[-k:]*=np.cos(np.linspace(0,np.pi/2,k))**2; em(y,x,s,g)
    return y
OG=[am('Monsters/ogre_attack_01'),am('Monsters/ogre_attack_02')]; OR=[am('Monsters/orc_roar_01'),am('Monsters/orc_roar_02')]
def batidas(d,rit,env,seco=.5): # ronco de peito tipo jacaré ou tiranossauro de boca fechada: pancadas graves separadas, cada uma um pedaço de gravação dentro de um peito enorme
    n=int(d*SR); y=np.zeros(n); q=.03; r=rit(n); e=env(n); k0=0
    while q<d-.10:
        i=int(q*SR); v=float(e[i]); f=float(r[i]); k0+=1; m=int(min(.19,1.7/f)*SR); t=np.arange(m)/SR; g=R.uniform(.95,1.05)
        src=[tom(GR[0],1.8),tom(GR[1],1.9),tom(RL[1],2.2),tom(OG[1],1.6)][[0,0,1,2,1,3][R.integers(6)]]; a0=R.integers(int(.1*len(src)),max(int(.6*len(src))-m,int(.1*len(src))+1)); x=src[a0:a0+m]; x=np.pad(x,(0,m-len(x))); x=nr(x)*np.exp(-t/(.020+.012*v))
        peito=sum(np.sin(2*np.pi*fr*g*t*(1-.35*t/t[-1])+R.random())*np.exp(-t/z)*w for fr,z,w in((46,.040,.75),(74,.034,.7),(128,.026,.75),(236,.020,.65),(430,.015,.50),(760,.009,.30)))
        glo=filt(nz(m),180,1500)*np.exp(-t/.0045)*.55 # estalo da garganta abrindo
        em(y,(x*(1.-seco*.1)+peito*.62+glo)*np.minimum(t/.0025,1)*(.45+.55*v)*R.uniform(.7,1.),q); q+=R.uniform(.86,1.16)/f
    return y
def mugido(n,r,q,e): # fundo de boi, bem baixo e rouco, cortado pelas mesmas batidas: só dá corpo
    x=tom(OR[q],r); y=np.zeros(n); em(y,x*np.hanning(len(x))**.5,.12); return filt(y,60,900)*e
V=[(2.7,B((0,6),(.3,11),(.6,15),(1,6)),B((0,.3),(.3,.9),(.65,1),(1,.15))),(2.1,B((0,12),(.5,9),(1,5)),B((0,.7),(.3,1),(1,.2))),(3.3,B((0,5),(.4,8),(.6,14),(.75,11),(1,5)),B((0,.25),(.5,1),(.75,.8),(1,.1)))]
for i,(d,rt,ev) in enumerate(V): y=batidas(d,rt,ev); n=len(y); e=ev(n); sai(f'rosna_{i+1}',eco(nr(y)+nr(mugido(n,2.1+.25*i,1,e))*.16+camada(d,(tom(RL[0],2.4),.4,.12))+nr(ar(n,1.9))*e*.09,.16,.35),.85,1.7)
PT=lambda d:nr(batidas(d,B((0,26),(.4,34),(1,11)),B((0,.8),(.3,1),(1,.3)))); sai('rugido_1',eco(camada(3.0,(PT(3.),0,1.1),(tom(OG[0],2.1),.05,.7),(tom(GR[0],1.75),0,.55),(tom(SP[0],2.6),.12,.75),(tom(SP[1],3.2),.45,.40),(tom(WR[0],1.3),.2,.35),(tom(RL[0],1.4),1.3,.55)),.35),.95,3.2)
sai('rugido_2',eco(camada(2.6,(PT(2.6),0,1.1),(tom(OG[1],1.9),.03,.75),(tom(GR[1],1.9),.1,.5),(tom(SP[0],2.1),.08,.7),(tom(SP[0],3.0),.55,.55),(tom(WR[1],1.5),.2,.35),(tom(SL[0],1.4),1.0,.6)),.35),.95,3.2)
def estalos(d,dt0,f0): # válvula de casca: lasquinhas de osso e quitina cada vez mais rápidas
    y=np.zeros(int(d*SR)); q=.02; dt=dt0
    while q<d-.12:
        o=[OS[0],OS[1],SP[1]][R.integers(3)]; k=np.abs(o).argmax(); k=max(k-60,0); m=int(.028*SR); x=tom(o[k:k+m],f0*R.uniform(.9,1.15)); x=x*np.exp(-np.arange(len(x))/SR/.009); em(y,nr(x),q,R.uniform(.5,1)); q+=dt; dt=max(dt*.86,.022)
    return y
for i in(1,2,3): sai(f'clique_{i}',eco(estalos(.75,.13-.012*i,1.2+.25*i)+camada(.75,(tom(SL[1],1.3),.1,.12)),.45,.4),.7)
for i in(1,2):
    sai(f'dor_{i}',eco(camada(1.3,(tom(SP[i-1],1.55+.2*i),0,1.),(tom(SP[2-i],2.2),.05,.55),(nr(batidas(.9,B((0,40),(1,16)),B((0,1),(1,.2)))),.02,.9),(tom(SL[1],1.1),.35,.45)),.25,.4),.92,2.6)
    n=int(1.5*SR); y=np.zeros(n)
    for k in range(6): m=int(.15*SR); a0=R.integers(int(.3*SR),len(FO)-m-1); em(y,filt(FO[a0:a0+m],350,5200)*np.sin(np.linspace(0,np.pi,m))**1.5,.03+k*.235+.03*R.random(),R.uniform(.5,1))
    sai(f'fareja_{i}',nr(y)+camada(1.5,(tom(SL[1],1.4),.3,.22),(tom(RL[1],1.5),.7,.15)),.5)
sai('morte',eco(camada(4.6,(tom(SP[0],2.4),0,.9),(nr(batidas(4.2,B((0,30),(.35,14),(1,2.6)),B((0,1),(.6,.6),(1,.25)))),.05,1.2),(tom(OG[1],2.2),.05,.6),(tom(RL[0],1.9),1.4,.75),(tom(SL[0],1.7),2.2,.7),(tom(ZU[0],1.9),2.0,.4))*B((0,1),(.45,.9),(.85,.45),(1,0))(int(4.6*SR)),.3),.95,2.6)
def motor(d,f0,f1,g=1.): # servo: tom de engrenagem com dentes, sobe e trava
    n=int(d*SR); t=np.arange(n)/SR; f=B((0,f0),(.3,f1),(.8,f1*.96),(1,f0*.8))(n); p=np.cumsum(f)/SR; x=np.sign(np.sin(2*np.pi*p))*.3+np.sin(2*np.pi*p*2)*.4+np.sin(2*np.pi*p*7)*.25*(1+np.sin(2*np.pi*p*.5))+filt(nz(n),1500,6000)*.10; return filt(x*np.sin(np.linspace(0,np.pi,n))**.6*(1+.3*np.sin(2*np.pi*43*t)),220,5200)*g
for i in range(1,9): # passo: junta destrava, ponta de aço bate no chão, chapa vibra (tudo gravado; o motorzinho fica lá no fundo)
    y=np.zeros(int(.7*SR)); r=R.uniform(.95,1.15); em(y,tom(HT[0],.9*r),0,.30); em(y,tom(ME,.95*r),.035,1.); em(y,tom(MT[i-1],1.45*r),.07,.85); em(y,filt(tom(MT[(i+3)%8],2.4*r),0,2600),.072,.7); p=MS[i%2]; k=max(np.abs(p).argmax()-400,0); em(y,tom(p[k:k+int(.3*SR)],1.15*r),.07,.8); p=PN[i%2]; k=max(np.abs(p).argmax()-300,0); em(y,tom(p[k:k+int(.35*SR)],1.25*r)*np.linspace(1,0,int(int(.35*SR)*1.25*r)),.072,.45)
    em(y,motor(.10,190+18*i,300+20*i),0,.05); em(y,tom(FR[int(.80*SR):int(.86*SR)],1.3*r),.28+.02*R.random(),.25); sai(f'passo_{i}',y,.8,1.6)
for i in range(1,5): y=np.zeros(int(.34*SR)); em(y,tom(HT[0],.7+.08*i),0,.8); em(y,tom(FR[int(.30*SR):int(.38*SR)],1.1+.1*i),.0,.6); em(y,motor(.20,150+30*i,360+40*i),.02,.10); em(y,DR[1][int(.2*SR):int(.42*SR)]*np.hanning(int(.42*SR)-int(.2*SR)),.04,.35); sai(f'junta_{i}',y,.5)
n=int(1.3*SR); t=np.arange(n)/SR; y=np.sin(2*np.pi*44*t*np.exp(-t*.9))*np.exp(-t/.20)+filt(nz(n),50,700)*np.exp(-t/.12)*1.1
for k in range(6): em(y,tom(ME,1.2+.1*k),.012*k*(1+R.random()),.55); em(y,tom(MT[k],1.7+.15*k),.02+.028*k,.45)
em(y,molhado(int(.6*SR),np.full(int(.6*SR),.9)),.05,.6); sai('queda',y,.96,1.8)
n=int(.55*SR); t=np.arange(n)/SR; w=np.exp(-((t-.19)/.075)**2); y=filt(nz(n),180,1300)*w+filt(nz(n),1200,4200)*w**2*.45; em(y,motor(.22,240,760),0,.18); sai('golpe',y,.75)
def carne(d,q,g=1.): n=int(d*SR); return molhado(n,np.exp(-np.arange(n)/SR/(d*.35))*1.4,.7,1.7)*np.exp(-np.arange(n)/SR/(d*.3))*g
def soco(n,f,z): t=np.arange(n)/SR; return np.sin(2*np.pi*f*t*np.exp(-t*3))*np.exp(-t/z)
def estala(n,q): # osso e casca partindo
    y=np.zeros(n)
    for k in range(q): m=int(.02*SR); t=np.arange(m)/SR; em(y,(filt(nz(m),900,7000)*np.exp(-t/.0022)+np.sin(2*np.pi*R.uniform(500,1400)*t)*np.exp(-t/.004)),R.uniform(0,n/SR*.35)*k/q,R.uniform(.4,1))
    return nr(y)
sai('crava',camada(1.1,(tom(ST[0],1.1),0,1.),(tom(OS[0],1.2),.02,.6),(tom(SL[1],1.),.15,.4)),.92); sai('morde',camada(1.1,(OS[1],0,1.),(tom(RP[1],1.1),.05,.9),(tom(SL[1],1.1),.2,.5)),.92)
for i in range(1,5): sai(f'bala_{i}',camada(.6,(tom(FH[i-1],R.uniform(1.,1.2)),0,1.),(tom(ST[i%2],.9),.005,.5),(carne(.35,1),.02,.45)),.85,2.) # bala entrando na carne
for i in range(1,4): sai(f'arranca_{i}',camada(1.5,(tom(RP[i%2],1.05+.1*i),0,1.),(tom(OS[(i+1)%2],1.1),.03,.95),(tom(ST[i%2],1.2),0,.6),(tom(SL[i%2],1.05),.25,.65),(tom(MT[i],1.4),.05,.25)),.95,2.2) # rasga, parte, pinga
for i in range(1,4): p=MD[i%2]; k=max(np.abs(p).argmax()-int(.01*SR),0); sai(f'pedaco_{i}',camada(.5,(p[k:k+int(.3*SR)]*np.linspace(1,0,len(p[k:k+int(.3*SR)])),0,1.),(tom(SL[1],1.2),.03,.35)),.6) # pedaço caindo no chão
for i in range(1,3): n=int(1.1*SR); y=np.zeros(n); [em(y,filt(tom(W[R.integers(6)],R.uniform(.5,.8))[:int(.09*SR)],300,5000)*np.hanning(int(.09*SR)),s+R.uniform(0,.03),1-s*.75) for s in np.linspace(0,.95,17)]; sai(f'jorro_{i}',y,.5) # sangue espirrando
print('ok')
