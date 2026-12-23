"""Pós-apocalipse sobre o mapa pronto: hera/pichação nas casas, carros melhores, mortos, sangue. Parte sempre da cópia src_assets/w21/ (repetível)."""
import json,math,os,shutil,random,glob
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); os.makedirs(R+'/src_assets/w21',exist_ok=True)
for f in('world.json','town.json'):
    if not os.path.exists(f'{R}/src_assets/w21/{f}'): shutil.copy(f'{R}/game/w/{f}',f'{R}/src_assets/w21/{f}')
W=json.load(open(R+'/src_assets/w21/world.json',encoding='utf8')); T=json.load(open(R+'/src_assets/w21/town.json',encoding='utf8')); M={}
for f in glob.glob(R+'/src_assets/meta_m_*.json'): M.update(json.load(open(f)))
P=json.load(open(R+'/game/a/props.json')); r=random.Random(1984); import numpy as np
N=W['n']; HS=W['size']/2; H=np.fromfile(R+'/game/w/height.bin','<f4'); K=int(round(len(H)**.5)); H=H.reshape(K,K)
def h(x,z): u=(x+HS)/W['size']*(K-1); v=(z+HS)/W['size']*(K-1); i,j=min(int(u),K-2),min(int(v),K-2); a,b=u-i,v-j; return float((H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b)
add=[]; ct={}; C=[p for p in W['props'] if p[0].startswith('c_')]
def poe(n,x,z,a,y=None,s=1.): add.append([n,round(x,3),round(h(x,z) if y is None else y,3),round(z,3),round(a,4),s,0.]); ct[n]=ct.get(n,0)+1
def lugar(x,z): return min(W['places'],key=lambda p:(p[1]-x)**2+(p[2]-z)**2)[0]
# 1 carros
TROCA={'sedan':(('carro_scan',.52),('sucata2',.28),('policia',.20)),'pickup':(('hilux',.72),('pickup',.28)),'van':(('ambulancia',.25),('van',.45),('carro_scan',.30)),'hatch':(('carro_scan',1.),)}
car=[]
for p in W['props']:
    if p[0] in TROCA:
        q=r.random(); n=p[0]
        for k,w in TROCA[p[0]]:
            q-=w
            if q<=0: n=k; break
        ct[n]=ct.get(n,0)+1; p[0]=n
    if p[0] in('carro_scan','sucata2','policia','hilux','pickup','van','ambulancia','caminhao','onibus','van_hera'): car.append(p)
# 2 casas
for p in C:
    if f'v_{p[0]}_0' not in M or r.random()<.22: continue
    n=f'v_{p[0]}_{r.choice((0,0,1))}'; add.append([n]+p[1:]); ct['vida']=ct.get('vida',0)+1
# 3 mortos: sentados na parede, caídos na rua e ao lado de carro
OBS=[(p[1],p[3],max(M.get(p[0],P.get(p[0],{'d':[1,1,1]}))['d'][0],M.get(p[0],P.get(p[0],{'d':[1,1,1]}))['d'][2])*.5*p[5]) for p in W['props'] if not p[0].startswith('c_') and not p[0].startswith('fence')]
def vago(x,z,m,car_=True): return all(math.hypot(x-a,z-b)>c+m for a,b,c in OBS)
sys_=__import__('sys'); sys_.path.insert(0,R+'/tools'); import bl_porta_dados as DD; ult=[]
for p in r.sample(C,len(C)):
    if p[0] not in DD.CASA or r.random()>.34: continue
    d=M.get(p[0],P.get(p[0]))['d']; D=DD.CASA[p[0]]; c,s=math.cos(p[4]),math.sin(p[4]); e=p[5]*D.get('esc',1.); G=lambda x,y:(p[1]+(x*c-y*s)*e,p[3]+(-x*s-y*c)*e)
    if r.random()<.55: # dentro: encostado na parede do fundo do maior cômodo
        S=max(D['salas'],key=lambda q:(q[1]-q[0])*(q[3]-q[2])); x0,x1,y0,y1,z0=S[:5]; m=.55/e
        for _ in range(12):
            u=r.uniform(x0+m*1.4,x1-m*1.4); x,z=G(u,y1-m); 
            if all(math.hypot(q[0]-x,q[2]-z)>1.1 for q in [(k[1],0,k[3]) for k in T['props']]) and not any(v[0]=='y' and abs(v[1]-y1)<.5 and v[3]-m*2<u<v[4]+m*2 for v in D['vaos']): poe(r.choice(('morto_senta','morto_senta_c')),x,z,p[4],p[2]+z0*e); ult.append((x,z)); break # olha para o cômodo (-y do modelo)
    else: # fora, na parede da frente ou lateral
        for _ in range(10):
            u=r.uniform(-.4,.4)*d[0]/e*1.; f=[v for v in D['vaos'] if v[0]=='y' and v[1]<v[2]]; y=min([v[1] for v in f],default=None)
            if y is None or any(abs(u-(v[3]+v[4])/2)<1.5 for v in f): continue
            x,z=G(u,y-.52/e); q=h(x,z)
            if abs(q-h(x+.5,z))<.12 and abs(q-h(x,z+.5))<.12 and p[2]+D['salas'][0][4]*e-q<1. and vago(x,z,.7): poe(r.choice(('morto_senta','morto_senta_b','morto_senta_c')),x,z,p[4],q-.02); ult.append((x,z)); break
for p in r.sample(car,len(car)):
    if r.random()>.42: continue
    for _ in range(8):
        a=r.uniform(0,6.28); L=r.uniform(2.2,4.6); x,z=p[1]+math.cos(a)*L,p[3]+math.sin(a)*L
        if vago(x,z,.35) and all(math.hypot(x-a_,z-b_)>1.8 for a_,b_ in ult) and max(abs(h(x+k,z)-h(x-k,z)) for k in(.8,))<.12 and abs(h(x,z+.8)-h(x,z-.8))<.12: poe(r.choice(('morto_a','morto_c','morto_a','corpo_coberto','morto_b' if 'Base' in lugar(x,z) else 'morto_c')),x,z,r.uniform(0,6.28),h(x,z)+.015); add.append(['poca',round(x+.15,2),round(h(x,z)+.03,3),round(z,2),r.uniform(0,6.28),r.uniform(.8,1.3),0.]); ult.append((x,z)); break
if os.path.exists(R+'/tools/quarentena.py'): exec(open(R+'/tools/quarentena.py',encoding='utf8').read())
if os.path.exists(R+'/tools/enfeite.py'): exec(open(R+'/tools/enfeite.py',encoding='utf8').read())
W['props']=[p for p in W['props'] if not(p[0]=='sofa_b' and abs(p[1]-503.8)<.3 and abs(p[3]-174.5)<.3)] # sofá na porta
W['props']+=add; P.update({k:v for k,v in M.items() if any(k==q[0] for q in W['props'])}); P['poca']={'d':[1.6,.02,1.6],'cut':['marcas']}
json.dump(P,open(R+'/game/a/props.json','w'),separators=(',',':')); json.dump(W,open(R+'/game/w/world.json','w'),separators=(',',':')); print('OK',ct,'objetos',len(W['props']))
