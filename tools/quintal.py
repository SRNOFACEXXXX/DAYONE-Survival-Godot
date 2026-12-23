"""Quintais e beira de estrada: capim alto em manchas, mato encostado na parede e na cerca, pinheirinho, tralha em monte e carro largado no acostamento.
Pode repetir: tira o que pôs da última vez (src_assets/quintal.json). Roda antes do pack_w/capim_calcada."""
import json,math,random,os,numpy as np
from PIL import Image,ImageDraw
from scipy_lite import borra
E='src_assets/quintal.json'; W=json.load(open('game/w/world.json',encoding='utf8')); M=json.load(open('game/a/props.json')); PT=json.load(open('src_assets/portas.json')); R=random.Random(77)
from bl_porta_dados import CASA
if os.path.exists(E):
    v=json.load(open(E)); ch=lambda q:(q[0],round(q[1],2),round(q[3],2)); s={tuple(k) for k in v['props']}; t={tuple(k) for k in v['trees']}; W['props']=[p for p in W['props'] if ch(p) not in s]; W['trees']=[p for p in W['trees'] if ch(p) not in t]
n=W['n']; H=np.fromfile('game/w/height.bin','<f4').reshape(n,n)
def h(x,z):
    u,v=(x+768)/1.5,(z+768)/1.5; i,j=int(u),int(v); a,b=u-i,v-j; return float((H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b)
def incl(x,z): return math.hypot(h(x+1,z)-h(x-1,z),h(x,z+1)-h(x,z-1))/2
# --- máscaras 2048 (0,75 m por ponto)
L=2048; K=L/1536; px=lambda x,z:((x+768)*K,(z+768)*K)
SS=2; via=Image.new('L',(L*SS,L*SS),0); dv=ImageDraw.Draw(via); beira=Image.new('L',(L*SS,L*SS),0); db=ImageDraw.Draw(beira); pista=Image.new('L',(L*SS,L*SS),0); dp=ImageDraw.Draw(pista)
def faixa(d,p,w):
    q=[tuple(c*SS for c in px(*k)) for k in p]; d.line(q,fill=255,width=max(1,round(w*K*SS)),joint='curve')
for nm,w,p in W['roads']:
    if nm in('pista','taxi','taxi2','patio'): faixa(dp,p,w+4); faixa(dv,p,w+1); continue
    faixa(dv,p,w+(5.2 if nm in W['walk'] else .3)); faixa(db,p,w+(17 if nm in W['walk'] else 9))
C=[p for p in W['props'] if p[0][:2]=='c_']; MORA={'c_casebre','c_vila','c_verde','c_cabana','c_fazenda','c_pescador','c_tijolo','c_esquina','c_escombro','c_alojamento','c_galpao','c_igreja','c_celeiro','c_sorvete'}
def ret(p,m): d=M[p[0]]['d']; c,s=math.cos(p[4]),math.sin(p[4]); w,l=d[0]*p[5]/2+m,d[2]*p[5]/2+m; return [tuple(k*SS for k in px(p[1]+u*c+v*s,p[3]-u*s+v*c)) for u,v in((-w,-l),(w,-l),(w,l),(-w,l))]
quint=Image.new('L',(L*SS,L*SS),0); dq=ImageDraw.Draw(quint)
for p in C:
    if p[0] in MORA: dq.polygon(ret(p,15),fill=255)
cam=Image.new('L',(L*SS,L*SS),0); dc=ImageDraw.Draw(cam); PORTAS=[] # trilha pisada da porta até a rua
RD=[(w/2+(3.2 if nm in W['walk'] else .3),np.array(q,float)) for nm,w,q in W['roads'] if nm not in('pista','taxi','taxi2','patio')]; SA=np.concatenate([q[:-1] for _,q in RD]); SB=np.concatenate([q[1:] for _,q in RD]); SW=np.concatenate([np.full(len(q)-1,w) for w,q in RD])
def rua(x,z): e=SB-SA; k=np.array([x,z]); t=np.clip(((k-SA)*e).sum(1)/np.maximum((e**2).sum(1),1e-6),0,1); c=SA+e*t[:,None]; d=np.hypot(*(k-c).T)-SW; i=int(d.argmin()); return float(d[i]),c[i]
for p in C:
    d=M[p[0]]['d']; c,s=math.cos(p[4]),math.sin(p[4]); g=lambda u,v:(p[1]+u*c+v*s,p[3]-u*s+v*c); f=[g(0,d[2]*p[5]/2+.9)]
    f+=[g(o[0]*p[5]+o[4]*1.2,o[1]*p[5]+o[5]*1.2) for o in PT.get(p[0],{}).get('portas',[])]
    if p[0] in CASA:
        J=CASA[p[0]]; e=J.get('esc',1.)*p[5]
        for v in J['vaos'][:3]: me=(v[3]+v[4])/2*e; pl=(v[1]-(1.2 if v[2]>v[1] else -1.2)/J.get('esc',1.))*e; f.append(g(me,-pl) if v[0]=='y' else g(pl,-me))
    for a in f:
        PORTAS.append(a); sr,k=rua(*a)
        if sr<30: PORTAS+= [(a[0]+(k[0]-a[0])*t,a[1]+(k[1]-a[1])*t) for t in(.25,.5,.75)] if sr>1 else []; faixa(dc,[a,tuple(k)],1.5)
PORTAS=np.array(PORTAS); arr=lambda im:np.asarray(im.resize((L,L),Image.BOX),'f4')/255
via,beira,pista,quint,cam=map(arr,(via,beira,pista,quint,cam)); casa=Image.new('L',(L*SS,L*SS),0); dk=ImageDraw.Draw(casa); [dk.polygon(ret(p,.1),fill=255) for p in C]; casa=arr(casa)
rg=np.random.default_rng(5)
def ruido(c): return np.asarray(Image.fromarray(rg.random((L//c+2,L//c+2)).astype('f4')).resize((L,L),Image.BICUBIC))
m=ruido(9)*.55+ruido(4)*.45; alvo=np.clip((m-.27)*3.2,0,1)*.74+.16
area=np.maximum(borra(quint,4),borra(beira,2)*.9); area*=(1-np.clip(via*1.6,0,1))*(1-np.clip(cam*1.1,0,.92))*(1-casa)*(1-np.clip(pista*2,0,1))
g=np.array(Image.open('src_assets/antes_quintal/grass.pngb').convert('RGB')).astype('f4'); novo=np.maximum(g[...,0],alvo*area*255); print('capim: pontos novos',int(((novo>40)&(g[...,0]<20)).sum()),'m2',int(((novo>40)&(g[...,0]<20)).sum()*.5625))
g[...,0]=novo; Image.fromarray(np.clip(g,0,255).astype('u1')).save('game/w/grass.pngb',format='PNG')
# --- objetos
at=lambda A,x,z:float(A[min(L-1,max(0,int((z+768)*K))),min(L-1,max(0,int((x+768)*K)))])
CX=[(p[1],p[3],math.cos(p[4]),math.sin(p[4]),M[p[0]]['d'][0]*p[5]/2,M[p[0]]['d'][2]*p[5]/2) for p in C]; PO=[(p[1],p[3],max(M[p[0]]['d'][0],M[p[0]]['d'][2])*p[5]/2) for p in W['props'] if p[0] in M and p[0][:2]!='c_']; NP=[]; NT=[]
def parede(x,z): return min((max(abs((x-a)*c-(z-b)*s)-w,abs((x-a)*s+(z-b)*c)-l) for a,b,c,s,w,l in CX if abs(x-a)<45 and abs(z-b)<45),default=99.)
def longe_porta(x,z,d): return np.hypot(PORTAS[:,0]-x,PORTAS[:,1]-z).min()>d
def vago(x,z,r): return all((x-a)**2+(z-b)**2>(r+q)**2 for a,b,q in PO)
def poe(k,x,z,rot,r=None,inc=.14):
    d=M[k]['d']; r=r or max(d[0],d[2])/2
    if at(via,x,z)>.02 or at(cam,x,z)>.05 or incl(x,z)>inc or parede(x,z)<min(d[0],d[2])/2+.12 or not longe_porta(x,z,r+1.5) or not vago(x,z,r*.9): return False
    W['props'].append([k,round(x,3),round(h(x,z)-.02,3),round(z,3),round(rot,3),1.,0.]); PO.append((x,z,r)); NP.append((k,round(x,2),round(z,2))); return True
def mato(k,x,z,e):
    if at(via,x,z)>.02 or at(cam,x,z)>.2 or at(pista,x,z)>.02 or not longe_porta(x,z,2.1): return False
    W['trees'].append([k,round(x,2),round(h(x,z)-.03,3),round(z,2),round(R.random()*6.28,2),round(e,3),0]); NT.append((k,round(x,2),round(z,2))); return True
ARV=[(t[1],t[3]) for t in W['trees'] if t[0] in('fir','isl1','isl2','small')]
for p in C:
    if p[0] not in MORA: continue
    d=M[p[0]]['d']; c,s=math.cos(p[4]),math.sin(p[4]); w,l=d[0]*p[5]/2,d[2]*p[5]/2; g_=lambda u,v:(p[1]+u*c+v*s,p[3]-u*s+v*c); lado=lambda o:[(R.uniform(-w,w),-l-o),(-w-o,R.uniform(-l,l*.8)),(w+o,R.uniform(-l,l*.8)),(R.uniform(-w,w),-l-o)][R.randrange(4)]
    for _ in range(R.randint(4,8)): # mato encostado
        x,z=g_(*lado(R.uniform(.85,1.3)))
        if parede(x,z)>.8: mato(R.choice(("shrub","bush_a","bush_b","plant_a","fern")),x,z,R.uniform(.42,.78))
    for _ in range(R.randint(3,7)): # moita solta no quintal
        x,z=g_(R.uniform(-w-9,w+9),R.uniform(-l-10,l+5))
        if parede(x,z)>1.2: mato(R.choice(('shrub','bush_a','bush_b','fern','fern')),x,z,R.uniform(.5,1.05))
    if R.random()<.6: # pinheirinho nascido sozinho
        x,z=g_(R.choice((-1,1))*(w+R.uniform(3.4,8)),R.uniform(-l-7,l+2))
        if parede(x,z)>2.9 and vago(x,z,.8) and all((x-a)**2+(z-b)**2>9 for a,b in ARV) and longe_porta(x,z,3.6) and mato('fir',x,z,R.uniform(.16,.34)): ARV.append((x,z))
    if R.random()<.62: # monte de tralha contra a parede de lado ou de trás
        u,v=lado(.55); x,z=g_(u,v); K_=R.choice((('barrel_b','trashbag','trashbag','cardboard'),('tyre','tyre','barrel_a'),('crate_b','crate_a','cardboard'),('log','log','stump'),('trashbag','cardboard','plastic_chair'),('lpg','barrel_b','crate_b')))
        for k in K_: a=R.random()*6.28; poe(k,x+R.uniform(-1.3,1.3),z+R.uniform(-1.3,1.3),a)
nc=0; ult=[(p[1],p[3]) for p in W['props'] if p[0] in('sedan','pickup','van','van_hera','caminhao','onibus')]
for nm,w,q in W['roads']: # carro largado no acostamento, fora das cidades
    if nm in('pista','taxi','taxi2','patio') or nm in('av','orla','r1','r3','cais'): continue
    q=np.array(q,float); ac=0
    for i in range(3,len(q)-3):
        ac+=math.hypot(*(q[i]-q[i-1]))
        if ac<70: continue
        t=q[i+1]-q[i-1]; t/=max(math.hypot(*t),1e-6); sg=R.choice((-1,1)); o=w/2+(4.6 if nm in W['walk'] else 1.75); x,z=q[i][0]-t[1]*o*sg,q[i][1]+t[0]*o*sg
        if any((x-a)**2+(z-b)**2<55**2 for a,b in ult) or any((x-a)**2+(z-b)**2<9 for a,b in ARV) or parede(x,z)<3: continue
        k=R.choice(('sedan','pickup','van','van_hera')); rot=math.atan2(-t[1],t[0])+R.uniform(-.22,.22)+R.choice((0,math.pi))
        if poe(k,x,z,rot,2.4,.09): ult.append((x,z)); nc+=1; ac=0; [mato(R.choice(('shrub','bush_b','fern')),x+R.uniform(-3,3),z+R.uniform(-3,3),R.uniform(.4,.7)) for _ in range(3)]
json.dump(dict(props=NP,trees=NT),open(E,'w')); json.dump(W,open('game/w/world.json','w',encoding='utf8')); print('OK quintal: objetos',len(NP),'carros',nc,'mato',len(NT),'pinheirinhos',sum(k[0]=='fir' for k in NT))
