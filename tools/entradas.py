"""VERIFICADOR: toda construção tem que assentar no chão e dar para chegar na porta; todo objeto tem que estar apoiado. Rodar depois de QUALQUER mudança de mapa/terreno.
uso: python tools/entradas.py [-v]  -> resumo, shots/entradas.json e código de saída 1 se reprovar"""
import json,math,sys,numpy as np
sys.path.insert(0,'tools'); from collections import Counter
W=json.load(open('game/w/world.json',encoding='utf8')); M=json.load(open('game/a/props.json')); PT=json.load(open('src_assets/portas.json')); n=W['n']; HS=W['size']/2; q=W['size']/(n-1); H=np.fromfile('game/w/height.bin','<f4').reshape(n,n)
from delta import calcada
Y0=json.load(open('tools/nivel.json')) # altura do chão dentro de cada modelo
def h(x,z):
    x,z=np.asarray(x,float),np.asarray(z,float); u,v=(x+HS)/q,(z+HS)/q; i,j=np.clip(u.astype(int),0,n-2),np.clip(v.astype(int),0,n-2); a,b=u-i,v-j; return (H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b
import sys as _s; _s.path.insert(0,'tools'); from bl_porta_dados import CASA as PORTA
RD=[(nm,w,np.array(p,float)) for nm,w,p in W['roads'] if nm not in('pista','taxi','taxi2','patio')]; A=np.concatenate([p[:-1] for _,_,p in RD]); B=np.concatenate([p[1:] for _,_,p in RD]); LW=np.concatenate([np.full(len(p)-1,w/2+(3.2 if nm in W['walk'] else .5)) for nm,w,p in RD])
def rua(x,z): # ponto mais perto na beira da rua/calçada
    e=B-A; k=np.array([x,z]); t=np.clip(((k-A)*e).sum(1)/np.maximum((e**2).sum(1),1e-6),0,1); c=A+e*t[:,None]; d=np.hypot(*(k-c).T); i=(d-LW).argmin(); s=d[i]-LW[i]; return max(s,0),c[i]+(k-c[i])/max(d[i],1e-6)*min(LW[i],d[i])
W['props']=[p for p in W['props'] if p[0][:2]!='v_' and p[0]!='poca' and not p[0].startswith(('morto','corpo_'))] # sobreposição e corpo não têm colisão
C=[p for p in W['props'] if p[0][:2]=='c_']; X=np.array([[p[1],p[3]] for p in C]); ruim=[]
def dentro(x,z,c,m=0): p,(w,d)=c; dx,dz=x-p[1],z-p[3]; co,s=math.cos(p[4]),math.sin(p[4]); return abs(dx*co-dz*s)<w/2+m and abs(dx*s+dz*co)<d/2+m
CD=[(p,(M[p[0]]['d'][0]*p[5],M[p[0]]['d'][2]*p[5])) for p in C]
for p,(w,d) in CD:
    c,s=math.cos(p[4]),math.sin(p[4]); L=lambda u,v:(p[1]+u*c+v*s,p[3]-u*s+v*c); g=p[2]+Y0.get(p[0],Y0['*'])*p[5]; R=[]
    f=np.array([L(u,d/2+o) for u in np.linspace(-w/2,w/2,9) for o in(.3,1.2)]); vol=np.array([L(u,-d/2-.4) for u in np.linspace(-w/2,w/2,7)]+[L(k*(w/2+.4),v) for k in(-1,1) for v in np.linspace(-d/2,d/2,7)])
    ff=h(*f.T)-g; vv=h(*vol.T)-g
    meio=ff[4:14]; AL=p[0] not in('c_tenda','c_torre','c_garagem') # alicerces.py põe alicerce em toda parede com vão; aqui só reprova o exagero
    if meio.max()>.2 or ff.max()>.5: R.append(('frente enterrada',float(max(meio.max(),ff.max()))))
    if meio.min()<-.38 or ff.min()<(-1. if AL else -.42): R.append(('degrau alto na frente',float(ff.min())))
    if vv.max()>.95: R.append(('parede enterrada',float(vv.max())))
    if vv.min()<(-2.2 if AL else -.25): R.append(('fundo no ar',float(vv.min())))
    # caminho da frente até a rua: ladeira que dá para andar
    x,z=L(0,d/2+.5); sr,pr=rua(x,z)
    if sr<30 and p[0]!='c_galpao':
        t=np.linspace(0,1,max(int(sr/.5),2)); y=h(x+(pr[0]-x)*t,z+(pr[1]-z)*t); st=max(sr/len(t),.25); inc=np.abs(np.convolve(np.diff(np.r_[g,y]) if len(y)<4 else np.diff(y),np.ones(2)/2,'same')/st)
        if inc.max()>.62: R.append(('barranco até a rua',float(inc.max())))
    for o in PT.get(p[0],{}).get('portas',[]): # porta de verdade: soleira e nada na frente
        a=L(o[0]*p[5]+o[4]*.8,o[1]*p[5]+o[5]*.8)
        for r in W['props']:
            if r is p or r[0][:2]=='c_' or r[0] not in M or abs(r[1]-a[0])+abs(r[3]-a[1])>5: continue
            if dentro(*a,(r,(M[r[0]]['d'][0]*r[5],M[r[0]]['d'][2]*r[5])),.35) and M[r[0]]['d'][1]>.4: R.append(('porta tampada por '+r[0],1.))
    if R: ruim.append(dict(n=p[0],x=p[1],z=p[3],r=R))
# objetos
PEND={'fence_wire','wire','c_tenda'}; OBJ=[]
for r in W['props']:
    if len(r)>7 and r[7]==2: continue # posto de propósito no piso ou na parede da casa (tools/enfeite.py)
    if r[0] not in M or r[0][:2]=='c_' or r[0].startswith(('pier','rock','buoy')) or len(r)>6 and abs(r[6])>.05: continue
    w,a,d=[x*r[5] for x in M[r[0]]['d']]; c,s=math.cos(r[4]),math.sin(r[4]); P=np.array([(r[1]+u*w*.42*c+v*d*.42*s,r[3]-u*w*.42*s+v*d*.42*c) for u,v in((0,0),(1,1),(1,-1),(-1,1),(-1,-1))]); y=h(*P.T); sr,_=rua(r[1],r[3])
    y=y+(.128 if sr<=0 else 0); e=r[2]-y
    if e.min()>.18 and not any(o is not r and abs(o[1]-r[1])<1. and abs(o[3]-r[3])<1. and o[2]<r[2]-.05 for o in W['props']): # empilhado é aceito
        OBJ.append((r[0],'no ar',float(e.min()),r[1],r[3]))
    elif e.max()<-max(.3,a*.3): OBJ.append((r[0],'enterrado',float(e.max()),r[1],r[3]))
    k=np.nonzero((np.abs(X-(r[1],r[3]))<16).all(1))[0]
    if len(r)>7: continue # carga dentro do hangar
    if any(dentro(r[1],r[3],CD[i],-.25) and C[i][0] not in('c_tenda','c_celeiro','c_serraria','c_posto','c_torre') for i in k): OBJ.append((r[0],'dentro da parede',0.,r[1],r[3]))
ct=Counter(k[0] for b in ruim for k in b['r']); print(f"construções {len(C)}  reprovadas {len(ruim)}  {dict(ct)}"); print(f"objetos {len(W['props'])-len(C)}  reprovados {len(OBJ)}  {dict(Counter(o[1] for o in OBJ))}  {Counter(o[0]+' '+o[1] for o in OBJ).most_common(8)}")
if '-v' in sys.argv: print(OBJ[:12]); [print(b['n'],b['x'],b['z'],[(k,round(v,2)) for k,v in b['r']]) for b in ruim[:25]]
ac=[]
for p,(w,d) in CD: # rotas da rua até a fachada, para o teste com o corpo do jogador (comando acessos do auto.gd)
    if p[0] in('c_galpao','c_torre'): continue
    c,s=math.cos(p[4]),math.sin(p[4]); r=[]
    for u in(0,-.12*w,.12*w,-.28*w,.28*w,-.42*w,.42*w):
        for af in(.75,1.6,2.4): x,z=p[1]+u*c+(d/2+af)*s,p[3]-u*s+(d/2+af)*c; sr,k=rua(x,z); k=k if sr<30 else (x+2.6*s,z+2.6*c); r.append([float(k[0]),float(k[1]),x,z])
    for u in(0,-.2*w,.2*w): # também vale chegar por outro lado, dando a volta na cerca ou no vizinho
        x,z=p[1]+u*c+(d/2+.9)*s,p[3]-u*s+(d/2+.9)*c
        for k in range(16): t=k*math.pi/8; r.append([x+9*math.cos(t),z+9*math.sin(t),x,z])
    if p[0] in PORTA: # casa aberta: também vale chegar de qualquer lado à porta de verdade
        J=PORTA[p[0]]; e=J.get('esc',1.)*p[5]; v=J['vaos'][0]; me=(v[3]+v[4])/2*e; pl=(v[1]-(1.2 if v[2]>v[1] else -1.2)/e)*e; a_,b_=(me,-pl) if v[0]=='y' else (pl,-me); x,z=p[1]+a_*c+b_*s,p[3]-a_*s+b_*c
        for k in range(24): t=k*math.pi/12; r.append([x+9*math.cos(t),z+9*math.sin(t),x,z])
    r.sort(key=lambda q:0); ac.append(dict(n=p[0],x=p[1],z=p[3],r=r))
json.dump(ac,open('shots/acessos.json','w')); json.dump(dict(casas=ruim,objetos=OBJ),open('shots/entradas.json','w')); sys.exit(bool(ruim or len(OBJ)>5))
