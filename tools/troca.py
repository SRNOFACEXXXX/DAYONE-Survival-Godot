"""Troca construções e carros autorais pelos modelos do Fab, sem refazer o mapa. Lê os originais (src_assets/w0) e regrava world.json/town.json + src_assets/troca.json (pegadas removidas)"""
import json,math,os,shutil,numpy as np
from collections import Counter,defaultdict
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); O=R+'/game/w/'; S=R+'/src_assets/w0/'; os.makedirs(S,exist_ok=True)
for f in('world.json','town.json'):
    if not os.path.exists(S+f): shutil.copy(O+f,S+f)
shutil.copy(R+'/src_assets/ruas_height.bin',O+'height.bin'); shutil.copy(R+'/src_assets/ruas_delta.npy',R+'/src_assets/delta.npy') # terreno sem os patamares
W=json.load(open(S+'world.json')); T=json.load(open(S+'town.json')); r=np.random.default_rng(21); N=W['n']; H=np.fromfile(O+'height.bin','<f4').reshape(N,N); HS=W['size']/2
from delta import delta
for k in('props','trees'):
    for p in W[k]: p[2]=round(p[2]+float(delta(p[1],p[3])),3)
D={}
for n in('c_fazenda','c_verde','c_vila','c_tijolo','c_hangar','c_fabrica','c_garagem','c_esquina','c_sorvete','onibus','c_pescador','c_cabana','c_casebre','c_escombro','c_celeiro','c_tenda','c_torre','c_galpao','c_posto','c_igreja','c_farol','c_alojamento','c_serraria','c_armazem'):
    p=f'{R}/src_assets/meta_m_{n}.json'
    if os.path.exists(p): D[n]=json.load(open(p))[n]['d']
def h(x,z): u=(x+HS)/1.5; v=(z+HS)/1.5; i,j=int(u),int(v); a,b=u-i,v-j; return (H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b
def cant(x,z,w,d,a): c,s=math.cos(a),math.sin(a); return np.array([(x+u*c+v*s,z-u*s+v*c) for u,v in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))])
def bate(A,B): # eixos separadores
    for P in(A,B):
        for i in(0,1):
            e=P[i+1]-P[i]; n=np.array([-e[1],e[0]]); a,b=A@n,B@n
            if a.max()<=b.min() or b.max()<=a.min(): return False
    return True
RD=[(w,np.array(q)) for _,w,q in W['roads']]
SA=np.concatenate([q[:-1] for _,q in RD]); SB=np.concatenate([q[1:] for _,q in RD]); SW=np.concatenate([np.full(len(q)-1,w/2) for w,q in RD])
def rua(P): # distância da borda da rua ao retângulo (cantos e meios)
    k=np.hypot(*(SA-P.mean(0)).T)<70
    if not k.any(): return 99
    Q=np.concatenate([P,(P+np.roll(P,1,0))/2,P.mean(0)[None]]); a=SA[k]; e=SB[k]-a; d=Q[:,None]-a[None]; t=np.clip((d*e).sum(2)/np.maximum((e**2).sum(1),1e-6),0,1); return (np.hypot(*np.moveaxis(d-e*t[...,None],2,0))-SW[k]).min()
SC=np.concatenate([np.full(len(q)-1,w/2+(3.2 if nm in W['walk'] else .9)) for nm,w,q in W['roads']])
def ruac(P): # idem, contando a calçada (parede nunca em cima da calçada)
    global SW
    g=SW; SW=SC; d=rua(P); SW=g; return d
B=W['buildings']; OB=[cant(b['x'],b['z'],b['w'],b['d'],b['rot']) for b in B]; vivo=[True]*len(B); novo=[]; fora=[]; GR=('Porto','Santo','Barra')
CN=None; MAX={'c_vila':14,'c_esquina':12,'c_escombro':9,'c_casebre':20}; PERTO={'c_esquina':42,'c_escombro':120,'c_pescador':30,'c_cabana':26,'c_casebre':30}; Y0={'c_esquina':-.08,'c_pescador':-.12,'c_escombro':-.02,'c_posto':.02}
def lugar(b): return min(W['places'],key=lambda p:(p[1]-b['x'])**2+(p[2]-b['z'])**2)[0]
OBC=np.array([o.mean(0) for o in OB]); NVC=[]
def cabe(i,P,mg=.25):
    if rua(P)<=mg or mg==.25 and ruac(P)<-.35: return False
    c=P.mean(0); 
    for j in np.nonzero(((OBC-c)**2).sum(1)<2025)[0]:
        if vivo[j] and j!=i and bate(OB[j],P): return False
    while len(NVC)<len(novo): NVC.append(novo[len(NVC)].mean(0))
    return not NVC or not any(bate(novo[j],P) for j in np.nonzero(((np.array(NVC)-c)**2).sum(1)<2025)[0])
def tenta(i,nomes,esc=(1.,.94,.88),giro=(0,)):
    b=B[i]; c,s=math.cos(b['rot']),math.sin(b['rot'])
    for n in nomes:
        if n not in D or ct[n]>=MAX.get(n,99) or any(q[0]==n and math.hypot(q[1]-b['x'],q[3]-b['z'])<PERTO.get(n,24) for q in add): continue
        for k in esc:
            for g in giro:
                w,d=D[n][0]*k,D[n][2]*k; w,d=(d,w) if g else (w,d)
                for rec in(0,-.8,-2):
                    v=b['d']/2-d/2+rec; x,z=b['x']+v*s,b['z']+v*c; P=cant(x,z,w,d,b['rot'])
                    if cabe(i,P): return n,k,x,z,b['rot']+(math.pi/2 if g else 0),P
# quarteirão grande: tira até 4 prédios vizinhos de uma vez
def grande(n,max_=3):
    global GR; w,d=D[n][0],D[n][2]; q=0; ps=[]
    for i in r.permutation(len(B)):
        b=B[i]
        if q>=max_ or b['style']!='predio' or not vivo[i]: continue
        for rec in(0,-1.5):
            for lado in(0,-5,5):
                c,s=math.cos(b['rot']),math.sin(b['rot']); v=b['d']/2-d/2+rec; x,z=b['x']+v*s+lado*c,b['z']+v*c-lado*s; P=cant(x,z,w,d,b['rot']); L=[j for j in range(len(B)) if vivo[j] and np.hypot(*(OB[j].mean(0)-P.mean(0)))<45 and bate(OB[j],P)]
                if len(L)>4 or any(B[j]['style'] not in('predio','casa') for j in L) or rua(P)<.25 or any(bate(k,P) for k in novo) or any(math.hypot(x-a,z-e)<110 for a,e in ps): continue
                C4=[h(*k) for k in P]
                if max(C4)-min(C4)>.9: continue
                for j in L: k=B[j]; vivo[j]=False; fora.append([k['x'],k['z'],k['w'],k['d'],k['rot'],k['y'],j])
                novo.append(P); ps.append((x,z)); add.append([n,round(x,2),round(b['y']-(.42 if n=='c_esquina' else .1),3),round(z,2),round(b['rot'],4),1.,0.]); q+=1; ct[n]+=1; break
            else: continue
            break
casas=['c_pescador','c_cabana','c_verde','c_tijolo','c_vila','c_fazenda','c_casebre','c_escombro']; ct=Counter(); add=[]
if 'c_sorvete' in D: grande('c_sorvete')
for i,b in enumerate(B): # igreja primeiro: escolhe lugar fora da rua, tirando o mínimo de casas
    if b['style']!='igreja' or 'c_igreja' not in D: continue
    c,s=math.cos(b['rot']),math.sin(b['rot']); best=None; w,_,d=D['c_igreja']
    for u in np.arange(-24,24.1,1):
        for v in(-2.4,0,-5,-8,-12):
            x,z=b['x']+u*c+v*s,b['z']-u*s+v*c; P=cant(x,z,w,d,b['rot'])
            if ruac(P)<.4: continue
            L=[j for j in range(len(B)) if j!=i and vivo[j] and np.hypot(*(OB[j].mean(0)-P.mean(0)))<45 and bate(OB[j],P)]; y=[h(*k) for k in P]; nota=len(L)*7+abs(u)+abs(v)+(max(y)-min(y))*3
            if best is None or nota<best[0]: best=(nota,x,z,P,L)
    _,x,z,P,L=best; vivo[i]=False; fora.append([b['x'],b['z'],b['w']+10,b['d']+3,b['rot'],b['y'],i])
    for j in L: k=B[j]; vivo[j]=False; fora.append([k['x'],k['z'],k['w'],k['d'],k['rot'],k['y'],j])
    novo.append(P); add.append(['c_igreja',round(x,2),round(b['y']-.5,3),round(z,2),round(b['rot'],4),1.,0.]); ct['c_igreja']+=1; print('igreja andou',round(x-b['x'],1),round(z-b['z'],1),'casas tiradas',len(L))
for i,b in enumerate(B):
    st=b['style']; q=None
    if not vivo[i] or any(k['style']=='igreja' and bate(OB[i],cant(k['x'],k['z'],k['w']+11,k['d']+4,k['rot'])) for k in B if k is not b): continue # a torre passa da pegada: vizinho colado fica
    if st=='casa':
        if lugar(b).startswith(GR) and r.random()<.18: ct['fica']+=1; continue
        q=tenta(i,sorted(casas,key=lambda n:ct[n]+r.random()*3))
    elif st=='predio' and r.random()<2: q=tenta(i,['c_esquina']+sorted(['c_pescador','c_cabana','c_vila','c_tijolo','c_fazenda'],key=lambda n:ct[n]+r.random()*4) if r.random()<.25 else sorted(['c_pescador','c_cabana','c_vila','c_tijolo','c_fazenda','c_verde'],key=lambda n:ct[n]+r.random()*4),(1.,.94,.88,.8))
    elif st=='posto': q=tenta(i,['c_posto'],(1.,.95,.9,.85))
    elif st=='celeiro': q=tenta(i,['c_celeiro'],(1.05,.95,.85))
    elif st in('hangar','tenda'): # acampamento de lona em fila, como em docs/refs/tp_base
        c,sn=math.cos(b['rot']),math.sin(b['rot']); g=st=='hangar'; vivo[i]=False; fora.append([b['x'],b['z'],b['w'],b['d'],b['rot'],b['y'],i])
        if g and b['x']>-440 and 'c_armazem' in D: # dois armazéns de verdade no aeródromo; o terceiro lote segue de barracas
            [r.normal() for _ in range(6)]; P=cant(b['x'],b['z'],D['c_armazem'][0],D['c_armazem'][2],b['rot']); novo.append(P); add.append(['c_armazem',b['x'],round(b['y']+.02,3),b['z'],round(b['rot'],4),1.,0.]); ct['c_armazem']+=1; continue
        for u,v in ([(u,v) for u in(-9,0,9) for v in(-8.5,6)] if g else [(0,0)]):
            x,z=b['x']+u*c+v*sn,b['z']-u*sn+v*c; P=cant(x,z,D['c_tenda'][0],D['c_tenda'][2],b['rot']); novo.append(P); add.append(['c_tenda',round(x,2),round(min(h(*k) for k in P)-.04,3),round(z,2),round(b['rot']+r.normal()*.02,4),1.25 if g else 1.1,0.]); ct['c_tenda']+=1
        continue
    elif st=='galpao': q=tenta(i,['c_fabrica'],(1.,.9,.8),(0,1))
    if not q: st in('casa','hangar','galpao') and ct.update(['sem lugar '+st]); continue
    n,k,x,z,a,P=q; ct[n]+=1; vivo[i]=False; novo.append(P); g_=6 if n=='c_posto' else 0; fora.append([b['x'],b['z'],b['w']+g_,b['d']+g_,b['rot'],b['y'],i]); add.append([n,round(x,2),round(b['y']+Y0.get(n,-.1)*k,3),round(z,2),round(a,4),round(k,3),0.])
# prédios grandes autorais -> Fab: igreja, alojamentos (duas alas por lote), serrarias, farol; depois as casas que sobraram
def fixo(i,n,k,u=0,v=0,g=0,y=-.1):
    b=B[i]; c,sn=math.cos(b['rot']),math.sin(b['rot']); x,z=b['x']+u*c+v*sn,b['z']-u*sn+v*c; a=b['rot']+g; P=cant(x,z,D[n][0]*k,D[n][2]*k,a); novo.append(P); add.append([n,round(x,2),round(b['y']+y,3),round(z,2),round(a,4),k,0.]); ct[n]+=1
for i,b in enumerate(B):
    st=b['style']; mg=(0,0)
    if not vivo[i]: continue
    if st=='quartel': fixo(i,'c_alojamento',1.,0,b['d']/2-D['c_alojamento'][2]/2-.6,0,-.32); fixo(i,'c_alojamento',1.,0,-b['d']/2+D['c_alojamento'][2]/2+.6,0,-.32); mg=(3,2)
    elif st=='serraria': fixo(i,'c_serraria',1. if b['w']>18 else .8); mg=(2,2)
    elif st=='farol': fixo(i,'c_farol',1.,0,0,0,-.55); mg=(3,3)
    else: continue
    vivo[i]=False; fora.append([b['x'],b['z'],b['w']+mg[0],b['d']+mg[1],b['rot'],b['y'],i])
PERTO={k:18 for k in casas}; MAX={'c_escombro':11}
for i,b in enumerate(B):
    if not vivo[i] or b['style'] not in('casa','predio'): continue
    q=tenta(i,sorted(casas,key=lambda n:ct[n]+r.random()*3),(1.,.94,.88,.8,.74),(0,1))
    if not q: ct['lote vazio']+=1; vivo[i]=False; fora.append([b['x'],b['z'],b['w'],b['d'],b['rot'],b['y'],i]); continue
    n,k,x,z,a,P=q; ct[n]+=1; vivo[i]=False; novo.append(P); fora.append([b['x'],b['z'],b['w'],b['d'],b['rot'],b['y'],i]); add.append([n,round(x,2),round(b['y']+Y0.get(n,-.1)*k,3),round(z,2),round(a,4),round(k,3),0.])
def dentro(x,z,m=.6):
    global CN
    if CN is None: CN=np.array([P.mean(0) for P in novo])
    for a in fora:
        dx,dz=x-a[0],z-a[1]
        if abs(dx)+abs(dz)>40: continue
        c,s=math.cos(a[4]),math.sin(a[4])
        if abs(dx*c-dz*s)<a[2]/2+m and abs(dx*s+dz*c)<a[3]/2+m: return True
    for i in np.nonzero((np.abs(CN-(x,z))<25).all(1))[0]:
        P=novo[i]
        if bate(P,cant(x,z,.5,.5,0)): return True
    return False
T['props']=[p for p in T['props'] if not dentro(p[1],p[3])]; T['loot']=[p for p in T['loot'] if not dentro(p[0],p[2])]; sai={a[6] for a in fora}; T['floors']=[f for f in T['floors'] if f[0] not in sai]
# carros: redistribui; ônibus no lugar de alguns
CK=['sedan','pickup','van','van_hera','caminhao']; CP=[.27,.30,.18,.12,.13]; NV={'caminhao','hatch','sedan','pickup','van','car'}; keep=[]; bus=[]
for p in W['props']:
    if dentro(p[1],p[3],.2): ct['prop fora']+=1; continue
    if p[0]=='vigia' and 'c_torre' in D: p=['c_torre',p[1],p[2]-.05,p[3],p[4],1.,0.]; ct['c_torre']+=1
    if p[0] in NV:
        eixo=np.array([p[1],p[3]]); e_=SB-SA; t_=np.clip(((eixo-SA)*e_).sum(1)/np.maximum((e_**2).sum(1),1e-6),0,1); dd=np.hypot(*(eixo-SA-e_*t_[:,None]).T); j_=(dd/SW).argmin()
        if dd[j_]<SW[j_]*.8 and (dd[j_]<SW[j_]*.45 or r.random()<.45): ct['carro tirado da rua']+=1; continue
        a=p[4]+(math.pi/2 if p[0]=='car' else 0); q=cant(p[1],p[3],8.2,3.4,a); w=next((w for w,_ in RD if 0),0)
        livre='onibus' in D and len(bus)<6 and all(math.hypot(p[1]-b_[0],p[3]-b_[1])>130 for b_ in bus) and not any(bate(q,OB[j]) for j in range(len(B)) if vivo[j] and np.hypot(*(OB[j].mean(0)-q.mean(0)))<40) and not any(bate(q,P) for P in novo) and not any(o is not p and o[0] in NV and math.hypot(o[1]-p[1],o[3]-p[3])<7.5 for o in W['props'])
        ys=[h(*c) for c in q]
        if livre and max(ys)-min(ys)<.35: k='onibus'; bus.append((p[1],p[3]))
        else: k=str(r.choice(CK,p=CP)); 
        p=[k,p[1],p[2],p[3],a-(math.pi/2 if k=='car' else 0),1.0,p[6]]; ct[k]+=1
    keep.append(p)
# garagens em fila, em chão plano e livre perto dos prédios
TR=np.array([[t[1],t[3]] for t in W['trees']]); PP=np.array([[p[1],p[3]] for p in keep]); g=0
if 'c_garagem' in D:
    w,_,d=D['c_garagem']
    for b in [b for b,v in zip(B,vivo) if v and b['style'] in('predio','posto','quartel')]:
        if g>=6: break
        c,s=math.cos(b['rot']),math.sin(b['rot']); n=4 if g%2 else 3; v=-b['d']/2-9; x,z=b['x']+v*s,b['z']+v*c; P=cant(x,z,n*(w-.1)+1,d+3,b['rot']); G=[(P[0]*(1-i)+P[1]*i)*(1-j)+(P[3]*(1-i)+P[2]*i)*j for i in np.linspace(0,1,7) for j in np.linspace(0,1,5)]; y=[h(*q) for q in G]
        if max(y)-min(y)>.45 or not cabe(-1,P,1.) or any(math.hypot(x-o[0],z-o[1])<70 for o in TR[:0]) : continue
        ct_=P.mean(0); L=lambda A:(np.hypot(*(A-ct_).T)<(8.5 if n==3 else 11)).sum()
        if L(TR)>2 or L(PP)>4: continue
        for i in range(n): u=(i-(n-1)/2)*(w-.12); add.append(['c_garagem',round(x+u*c,2),round(min(y)-.05,3),round(z-u*s,2),round(b['rot'],4),1.,0.])
        novo.append(P); g+=1; ct['garagem fila']+=1
# quintal: galpão de madeira e mato entre as casas
verde=[]
for q in list(add):
    if q[0] not in casas or 'c_galpao' not in D: continue
    w,_,d=D[q[0]]; w*=q[5]; d*=q[5]; c,sn=math.cos(q[4]),math.sin(q[4]); L=lambda u,v:(q[1]+u*c+v*sn,q[3]-u*sn+v*c)
    if r.random()<.42:
        for u,v in((w/2-1,-d/2-6),(-w/2+1,-d/2-6),(w/2+3.6,-d/4),(-w/2-3.6,-d/4)):
            x,z=L(u,v); a=q[4]+r.choice([0,math.pi/2,-math.pi/2]); P=cant(x,z,D['c_galpao'][0],D['c_galpao'][2],a); y=[h(*k) for k in P]
            if max(y)-min(y)<.5 and cabe(-1,P,1.2): add.append(['c_galpao',round(x,2),round(min(y)-.03,3),round(z,2),round(float(a),4),1.,0.]); novo.append(P); ct['c_galpao']+=1; break
    for _ in range(int(r.integers(4,8))):
        u=r.uniform(-w/2-4,w/2+4); v=r.choice([-1,1],p=[.75,.25])*r.uniform(d/2+.8,d/2+5); x,z=L(u,v); P=cant(x,z,1.4,1.4,0)
        if cabe(-1,P,.9): t=str(r.choice(['bush_a','bush_b','shrub','small','isl1'],p=[.31,.30,.24,.08,.07])); verde.append([t,round(x,2),round(h(x,z)-.03,3),round(z,2),round(float(r.uniform(0,6.28)),3),round(float(r.uniform(.8,1.2))*(.8 if t in('small','isl1') else 1),3),round(float(r.random()),3)])
# árvores nos fundos das casas e mato na beira das ruas (docs/refs/cidade_casa, fp_vale)
def via(x,z): e=SB-SA; k=np.array([x,z]); t=np.clip(((k-SA)*e).sum(1)/np.maximum((e**2).sum(1),1e-6),0,1); return float((np.hypot(*(k-SA-e*t[:,None]).T)-SW).min())
OT=np.array([[t[1],t[3]] for t in W['trees'] if t[0] in('fir','isl1','isl2')]); arv=[]
def planta(t,x,z,m,k,e0,e1,dist):
    if abs(x)>740 or abs(z)>740 or h(x,z)<2.2 or via(x,z)<m or not cabe(-1,cant(x,z,k,k,0),.5): return False
    if dist and (np.hypot(*(OT-(x,z)).T).min()<dist or any(math.hypot(x-o[0],z-o[1])<dist for o in arv)): return False
    if dist: arv.append((x,z))
    o=round(float(r.uniform(.45,.95)),2) if t in('isl1','small') and r.random()<.38 else 0 if t in('fir','isl1','isl2','small') else round(float(r.random()*.5),2)
    verde.append([t,round(float(x),2),round(float(h(x,z))-.05,3),round(float(z),2),round(float(r.uniform(0,6.28)),3),round(float(r.uniform(e0,e1)),3),o]); return True
for q in list(add):
    if q[0] not in casas+['c_esquina','c_fabrica','c_celeiro']: continue
    w,_,d=D[q[0]]; c,sn=math.cos(q[4]),math.sin(q[4]); n=0; quer=int(r.integers(2,5))
    for _ in range(14):
        u=r.uniform(-w/2-8,w/2+8); v=-r.uniform(d/2+3.5,d/2+15) if r.random()<.8 else r.uniform(-d/2,d/2); u=u if v<-d/2 else math.copysign(w/2+r.uniform(3.5,7),u)
        n+=planta(str(r.choice(['fir','small','isl1','isl2'],p=[.52,.13,.22,.13])),q[1]+u*c+v*sn,q[3]-u*sn+v*c,3.4,2.4,.62,1.05,3.4)
        if n>=quer: break
for nm,w_,q in W['roads']:
    if nm in('pista','taxi','taxi2','patio'): continue
    q=np.array(q); l=np.r_[0,np.hypot(*np.diff(q,axis=0).T).cumsum()]; cal=nm in W['walk']
    for d in np.arange(1,l[-1]-1,2.1):
        p=np.array([np.interp(d,l,q[:,k]) for k in(0,1)]); e=np.array([np.interp(d+.5,l,q[:,k]) for k in(0,1)])-p; e/=max(np.hypot(*e),1e-6)
        for sd in(-1,1):
            if math.sin(d*.11+sd*1.7+w_)+math.sin(d*.31+sd)*.7+r.normal()*.5<.15: continue # em manchas, não em linha
            m=(3.2 if cal else 1.0); o=(w_/2+m+r.exponential(1.5))*sd; planta(str(r.choice(['bush_a','bush_b','shrub','small'],p=[.31,.29,.35,.05])),p[0]-e[1]*o,p[1]+e[0]*o,m-.3,.8,.55,1.1,0)
FI=[t for t in W['trees'] if t[0]=='fir']; r2=np.random.default_rng(23) # sub-bosque: moitas baixas em volta dos pinheiros
for t in [FI[i] for i in r2.choice(len(FI),1500,replace=False)]:
    for _ in range(int(r2.integers(1,4))):
        a=r2.uniform(0,6.28); d=r2.uniform(1.2,4.5); x,z=t[1]+math.cos(a)*d,t[3]+math.sin(a)*d
        if abs(x)<740 and abs(z)<740 and via(x,z)>1.5 and not dentro(x,z,.8): verde.append([str(r2.choice(['shrub','bush_a','bush_b'],p=[.62,.2,.18])),round(float(x),2),round(float(h(x,z))-.05,3),round(float(z),2),round(float(a),3),round(float(r2.uniform(.6,1.25)),3),round(float(r2.random()*.4),2)])
ct['árvores na vila']=len(arv)
CN=None; dentro(0,0); nt=len(W['trees']); W['trees']=[t for t in W['trees'] if not any(bate(novo[i],cant(t[1],t[3],2.2,2.2,0)) for i in np.nonzero((np.abs(CN-(t[1],t[3]))<24).all(1))[0])]; W['props']=[p for p in keep if not dentro(p[1],p[3],-.2)]+add
W['trees']+=[t for t in verde if not dentro(t[1],t[3],.5)]; ct['mato']=len(verde); TT=('fir','isl1','isl2','small'); W['trees']=[t for t in W['trees'] if t[0] not in TT or via(t[1],t[3])>3.7] # tronco nunca na calçada
json.dump(W,open(O+'world.json','w'),separators=(',',':')); json.dump(T,open(O+'town.json','w'),separators=(',',':')); json.dump([fora,[[b['x'],b['z'],b['w'],b['d'],b['rot']] for b,v in zip(B,vivo) if v]],open(R+'/src_assets/troca.json','w')); print('OK troca',dict(ct),'árvores fora',nt-len(W['trees']),'ônibus',bus)
