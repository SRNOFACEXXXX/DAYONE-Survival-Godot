"""Mobília as casas abertas (tools/bl_porta.py): 3 arranjos por modelo, encostados nas paredes, sem tampar porta nem janela.
Grava em town.json props (desenhados só de perto). Rodar depois do patamar; pode repetir."""
import json,math,random,glob,os,zlib
from bl_porta_dados import CASA
W=json.load(open('game/w/world.json',encoding='utf8')); T=json.load(open('game/w/town.json')); M=json.load(open('game/a/props.json'))
def loc(q,x,z): c,s=math.cos(q[4]),math.sin(q[4]); dx,dz=x-q[1],z-q[3]; return dx*c-dz*s,dx*s+dz*c
CS=[p for p in W['props'] if p[0][:2]=='c_']
def livre(p,g=0): # a porta não pode dar de cara com o vizinho
    J=CASA[p[0]]; e=J.get('esc',1.); v=J['vaos'][0]; a=p[4]+g; c,s=math.cos(a),math.sin(a); me=(v[3]+v[4])/2*e; pl=v[1]*e; sg=1 if v[2]>v[1] else -1
    for d in(.5,1.1,1.8,2.4):
        u,w=(me,-(pl-sg*d)) if v[0]=='y' else (pl-sg*d,-me); x,z=p[1]+u*c+w*s,p[3]-u*s+w*c
        for q in CS:
            if q is p or math.hypot(q[1]-x,q[3]-z)>30: continue
            a_,b_=loc(q,x,z); d_=M[q[0]]['d']
            if abs(a_)<d_[0]*q[5]/2+.35 and abs(b_)<d_[2]*q[5]/2+.35: return False
    return True
# casa encolhida tem porta menor que gente: volta ao tamanho real se couber; senão sai
def ret(p,e): d=M[p[0]]['d']; c,s=math.cos(p[4]),math.sin(p[4]); w,l=d[0]*e/2,d[2]*e/2; return [(p[1]+u*c+v*s,p[3]-u*s+v*c) for u,v in((-w,-l),(w,-l),(w,l),(-w,l))]
def cruza(A,B):
    for P in(A,B):
        for i in(0,1):
            n=(P[i+1][0]-P[i][0],P[i+1][1]-P[i][1]); a=[q[0]*n[0]+q[1]*n[1] for q in A]; b=[q[0]*n[0]+q[1]*n[1] for q in B]
            if max(a)<=min(b) or max(b)<=min(a): return False
    return True
fora=[]; cresce=0
for p in CS:
    if p[0] in CASA and p[0] not in('c_fabrica','c_armazem') and p[5]<.99:
        if any(q is not p and math.hypot(q[1]-p[1],q[3]-p[3])<40 and cruza(ret(p,1.),ret(q,q[5])) for q in CS): fora.append(p)
        else: p[5]=1.0; cresce+=1
print('casas devolvidas ao tamanho real',cresce,'sem espaço',[(p[0],p[1],p[3],p[5]) for p in fora])
gi=cresce; presa=[]; presa_=[]
for p in CS:
    if p[0] in CASA and not livre(p):
        if livre(p,math.pi): p[4]=round(p[4]+math.pi,4); gi+=1
        else: presa_.append(p); presa.append((p[0],p[1],p[3]))
print('casas giradas',gi,'porta presa',presa)
# caminho da porta livre: tira tralha solta num corredor de 1,7 m por 3,4 m em frente
ruim=[p for p in CS if p in presa_ or (p[0] in CASA and p[0] not in('c_fabrica','c_armazem') and p[5]<.93)] # sem entrada possível: o lote fica vago
if ruim:
    I={id(p) for p in ruim}; W['props']=[q for q in W['props'] if id(q) not in I]; CS=[q for q in CS if id(q) not in I]; gi+=1
    W['alicerce']=[a for a in W.get('alicerce',[]) if not any(math.hypot(a[0]-p[1],a[1]-p[3])<.6 for p in ruim)]
print('casas sem entrada retiradas',len(ruim))
SOLTO={'utility_box','fence_rail','fence_wood','tyre','trashcan','trashbag','bench','lpg','cardboard','jerrycan','plastic_chair','picnic','generator','pallet','barrel_a','barrel_b','barrel_stove','milcrate','milcrate_b','aircon','crowbar','chair','table','sofa_a','sofa_b','armchair','stove','tv','cabinet','shelves','bed','desk','rack','crate_a','crate_b'}
KO=set(); fixo=[]
for p in CS:
    if p[0] not in CASA: continue
    J=CASA[p[0]]; e=J.get('esc',1.)*p[5]; v=J['vaos'][0]; me=(v[3]+v[4])/2*e; pl=v[1]*e; sg=1 if v[2]>v[1] else -1
    for q in W['props']:
        if q is p or q[0][:2]=='c_' or abs(q[1]-p[1])>16 or abs(q[3]-p[3])>16: continue
        x,z=loc(p,q[1],q[3]); al,la=((-z-pl)*-sg,x-me) if v[0]=='y' else ((x-pl)*-sg,-z-me); d=M.get(q[0],{}).get('d',[1,1,1]); r=min(d[0],d[2])*q[5]/2
        if -.3<al<3.4+r and abs(la)<.6+r:
            if q[0] in SOLTO: KO.add(id(q))
            else: fixo.append((q[0],q[1],q[3],p[0]))
for p in CS: # tralha de rua que ficou dentro da parede
    if p[0] not in CASA: continue
    for q in W['props']:
        if len(q)<8 and q[0] in SOLTO and abs(q[1]-p[1])<20 and abs(q[3]-p[3])<20:
            x,z=loc(p,q[1],q[3]); d=M[p[0]]['d']
            if abs(x)<d[0]*p[5]/2-.2 and abs(z)<d[2]*p[5]/2-.2 and p[0]!='c_tijolo' or (p[0]=='c_tijolo' and -4.6<x/p[5]<3.3 and -6.1<z/p[5]<8.): KO.add(id(q))
print('tralha tirada da porta',len(KO),'fixos no caminho',len(fixo),fixo[:12]); W['props']=[q for q in W['props'] if id(q) not in KO]
W['props']=[q for q in W['props'] if len(q)<8]; ng=0
for p in CS:
    if p[0]!='c_fabrica': continue
    r_=random.Random(int(abs(p[1])*3)); c,s=math.cos(p[4]),math.sin(p[4]); e=p[5]; L=[(r_.choice(['van','caminhao','sedan']),r_.choice([-2.6,2.6]),r_.uniform(-3,5),math.pi/2+r_.uniform(-.06,.06))]; lado=-math.copysign(3.6,L[0][1])
    y=-11.
    while y<15: # fileira de caixotes, tambores e geradores do lado oposto; estantes ao fundo
        q=r_.choice(['crate_a','crate_b','barrel_b','barrel_b','barrel_a','generator','steelshelf','steelshelf','tyre','lpg'])
        for k in range(r_.choice([1,2,3]) if q not in('generator','steelshelf') else 1): L.append((q,lado+r_.uniform(-.35,.35)+(.75 if lado>0 else -.75)*(q=='steelshelf'),y+k*(M[q]['d'][0]+.12),(math.pi/2 if q=='steelshelf' else r_.uniform(-.5,.5))))
        y+=r_.uniform(2.2,3.6)
    for q,x,y,a in L: u,v=x*e,-y*e; W['props'].append([q,round(p[1]+u*c+v*s,3),round(p[2]+.12*e,3),round(p[3]-u*s+v*c,3),round(p[4]+a,3),1.0,0.0,1]); ng+=1
for p in CS: # armazém do aeródromo: corredor livre do portão da frente ao de trás, carga militar dos dois lados
    if p[0]!='c_armazem': continue
    r_=random.Random(int(abs(p[1])*7)); c,s=math.cos(p[4]),math.sin(p[4]); L=[]; meia=math.pi/2
    G_=['mil_palete','mil_bombas','mil_airdrop','mil_pilha','mil_obus','mil_palete','crate_b']; r_.shuffle(G_)
    for i,y in enumerate((-9.9,-6.,-2.,2.,6.,9.9)): # duas fileiras à direita
        for x in(9.9,6.4):
            if (i,x)==(0,6.4): continue
            q=G_[(i*2+(x<8))%len(G_)]; L.append((q,x+r_.uniform(-.2,.2),y+r_.uniform(-.25,.25),r_.choice((0,meia,math.pi))+r_.uniform(-.09,.09)))
            if q in('mil_pilha','mil_obus','crate_b'): L.append((r_.choice(('mil_arma','mil_bau','barrel_b')),x+r_.uniform(-.3,.3),y+1.55,r_.uniform(-.4,.4)))
    L.append((r_.choice(('caminhao','van')),-9.4,-6.2,meia+r_.uniform(-.05,.05)))
    for y in(1.2,3.4,5.6): L.append(('steelshelf',-11.35,y,meia))
    for k,(x,y) in enumerate(((-10.9,8.2),(-10.2,8.9),(-11.,9.6),(-9.8,10.4),(-10.9,10.9))): L.append((r_.choice(('barrel_a','barrel_b','tyre','lpg','milcrate')),x,y,r_.uniform(0,6)))
    L+=[('generator',-9.6,-.2,meia),('mil_bau',-9.9,2.6,r_.uniform(-.4,.4)),('mil_arma',-9.6,4.6,meia+r_.uniform(-.3,.3))]
    for q,x,y,a in L: u,v=x,-y; W['props'].append([q,round(p[1]+u*c+v*s,3),round(p[2]+.05,3),round(p[3]-u*s+v*c,3),round(p[4]+a,3),1.0,0.0,1]); ng+=1
print('carga nos hangares',ng)
if gi or KO or ng: json.dump(W,open('game/w/world.json','w',encoding='utf8'),separators=(',',':'))
TIPO={'c_casebre':['barraco'],'c_vila':['deposito','quarto','cozinha'],'c_verde':['deposito','quarto','cozinha'],'c_cabana':['sala','quarto'],'c_fazenda':['sala','cozinha'],'c_pescador':['cozinha','sala'],'c_galpao':['oficina'],'c_alojamento':['tropa','tropa'],'c_tijolo':['cozinha','deposito','quarto'],'c_esquina':['deposito','sala'],'c_fabrica':['fabrica'],'c_armazem':['armazem']}
PECA={'armazem':[],'fabrica':['steelshelf','rack','steelshelf','crate_b','barrel_a','barrel_b','crate_a','generator','tyre','rack','milcrate_b','jerrycan','steelshelf','crate_a','barrel_b','cardboard','tyre','rack','crate_b','lpg'],'barraco':['bed','barrel_stove','cabinet','rack','crate_a','trashbag'],'deposito':['rack','crate_b','jerrycan','tyre','cardboard'],'quarto':['bed','shelves','cabinet','armchair','cardboard','bed'],'cozinha':['stove','cabinet','lpg','shelves','trashbag','crate_a'],'sala':['sofa_b','armchair','cabinet','shelves','barrel_stove','cardboard'],'oficina':['rack','tyre','jerrycan','crate_b','barrel_b'],'tropa':['bed','bed','bed','rack','desk','ammo_box','crate_a']}
MEIO={'barraco':'table','cozinha':'table','sala':'dinner'}; SOBRE={'cabinet':['radio','cans','water'],'table':['cans','food_a','water'],'dinner':['cans','tv'],'desk':['radio','medbox'],'stove':['cans']}
def bate(a,b,f=.04): return a[0]<b[1]+f and a[1]>b[0]-f and a[2]<b[3]+f and a[3]>b[2]-f
def arranjo(n,sem):
    J=CASA[n]; e=J.get('esc',1.); r=random.Random(sem); O=[]
    for s,tipo in zip(J['salas'],TIPO[n]):
        x0,x1,y0,y1,zf,zc=[v*e for v in s[:6]]; ocup=[]; jan=[]
        for v in J['vaos']:
            a,b,u0,u1=[k*e for k in v[1:5]]; lo,hi=min(a,b)-1.05,max(a,b)+1.05; ocup.append((lo,hi,u0-.12,u1+.12) if v[0]=='x' else (u0-.12,u1+.12,lo,hi))
            if v[7]: h=u0 if v[7]>0 else u1; ocup.append((min(a,b)-.1,max(a,b)+1.1,h-.35,h+.35) if v[0]=='x' else (h-.35,h+.35,min(a,b)-.1,max(a,b)+1.1)) # folha aberta
        for v in J.get('jan',[]):
            a,b,u0,u1=[k*e for k in v[1:5]]; lo,hi=min(a,b)-.4,max(a,b)+.4; jan.append(((lo,hi,u0,u1) if v[0]=='x' else (u0,u1,lo,hi),v[5]*e-zf))
        def poe(q,x,y,rot,z,esc=1.): O.append([q,x,y,rot,z,esc])
        for q in PECA[tipo]:
            w,h,d=M[q]['d']; ok=None
            for _ in range(60):
                p=r.choice('nslo'); m=w/2+.06; gap=.05+(.03 if q!='bed' else 0)
                if p in 'ns':
                    if x1-x0<2*m+.1: continue
                    x=r.uniform(x0+m,x1-m); x=r.choice([x,x0+m,x1-m]); y=y1-d/2-gap if p=='n' else y0+d/2+gap; b=(x-w/2,x+w/2,y-d/2,y+d/2); rot=0. if p=='n' else math.pi
                else:
                    if y1-y0<2*m+.1: continue
                    y=r.uniform(y0+m,y1-m); y=r.choice([y,y0+m,y1-m]); x=x0+d/2+gap if p=='o' else x1-d/2-gap; b=(x-d/2,x+d/2,y-w/2,y+w/2); rot=math.pi/2 if p=='o' else -math.pi/2
                if any(bate(b,o) for o in ocup) or any(bate(b,j) and h>zj for j,zj in jan) or h>zc-zf-.1: continue
                ok=1; break
            if not ok: continue
            ocup.append(b); poe(q,x,y,rot+(r.uniform(-.06,.06) if q not in('bed','cabinet','stove') else 0),zf)
            if q in SOBRE and r.random()<.8: t=r.choice(SOBRE[q]); poe(t,x,y,rot+r.uniform(-.5,.5),zf+{'cabinet':.93,'desk':.79,'stove':.86}.get(q,h))
        q=MEIO.get(tipo)
        if q:
            w,h,d=M[q]['d']; k=.75 if q=='table' else 1.; w*=k; d*=k; h*=k
            for _ in range(80):
                gi=r.random()<.5; a,b_=(d,w) if gi else (w,d)
                if x1-x0<a+1.5 or y1-y0<b_+1.5: continue
                x=r.uniform(x0+a/2+.75,x1-a/2-.75); y=r.uniform(y0+b_/2+.75,y1-b_/2-.75); b=(x-a/2-.42,x+a/2+.42,y-b_/2-.42,y+b_/2+.42)
                if any(bate(b,o,.2) for o in ocup): continue
                ocup.append(b); poe(q,x,y,math.pi/2 if gi else 0.,zf,k); poe(r.choice(SOBRE[q]),x+r.uniform(-.2,.2),y+r.uniform(-.1,.1),r.uniform(0,6),zf+h)
                for lado in r.sample([0,1],r.choice([1,2])): # cadeiras viradas para a mesa, uma às vezes tombada para o lado
                    s_=1 if lado else -1; cx,cy=(x+s_*(a/2+.22),y+r.uniform(-.3,.3)) if gi else (x+r.uniform(-.3,.3),y+s_*(b_/2+.22)); poe('chair',cx,cy,(-s_*math.pi/2 if gi else (0. if s_>0 else math.pi))+r.uniform(-.35,.35),zf)
                break
    return O
A={(n,k):arranjo(n,zlib.crc32(f'{n}{k}'.encode())) for n in CASA for k in range(3)}
T['props']=[p for p in T['props'] if len(p)<8]; nt=0
for i,p in enumerate(q for q in W['props'] if q[0] in CASA):
    c,s=math.cos(p[4]),math.sin(p[4])
    for q,x,y,rot,z,e in A[p[0],(int(abs(p[1])*7)+int(abs(p[3])*3))%3]: u,v=x*p[5],-y*p[5]; T['props'].append([q,round(p[1]+u*c+v*s,3),round(p[2]+z*p[5],3),round(p[3]-u*s+v*c,3),round(p[4]+rot,3),e,0.0,1]); nt+=1
json.dump(T,open('game/w/town.json','w'),separators=(',',':')); print('OK mobília',nt,'peças; por arranjo',{f'{n[2:]}{k}':len(v) for (n,k),v in A.items()})
