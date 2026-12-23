# executado dentro de apocalipse.py, depois de quarentena.py: cenas pequenas que contam o colapso, uma história por lugar. Objetos novos: tools/bl_enfeite.py. No fim confere encaixe, choque e passagem.
import sys as _y
r=random.Random(2222); RUAS=[(n,w,np.array(p,float)) for n,w,p in W['roads'] if n not in('pista','taxi','taxi2','patio')]; WK=set(W['walk']); NOVO=[]; limpo2=[]; pisado=[]; CH={}
_A=np.concatenate([p[:-1] for _,_,p in RUAS]); _B=np.concatenate([p[1:] for _,_,p in RUAS]); _H=np.concatenate([np.full(len(p)-1,w/2) for _,w,p in RUAS]); _K=np.concatenate([np.full(len(p)-1,n in WK) for n,_,p in RUAS])
def drua(x,z): # (distância até a beira do asfalto, está na calçada?)
    e=_B-_A; k=np.array([x,z]); t=np.clip(((k-_A)*e).sum(1)/np.maximum((e**2).sum(1),1e-6),0,1); d=np.hypot(*(k-_A-e*t[:,None]).T)-_H; m=float(d.min()); return m,bool(m>.12 and d[_K].min()<3.05)
def chao(x,z): return h(x,z)+(.128 if drua(x,z)[1] else 0.)
def est(nome,s): # ponto da estrada a s metros do começo e o ângulo dela (+u segue a estrada, +v fica à direita de quem vai)
    p=next(q for n,_,q in RUAS if n==nome); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; s=min(max(s,0),d[-1]-.01); i=int(np.searchsorted(d,s,'right'))-1; t=(s-d[i])/(d[i+1]-d[i]); q=p[i]*(1-t)+p[i+1]*t; g=p[min(i+2,len(p)-1)]-p[max(i-1,0)]; return float(q[0]),float(q[1]),math.atan2(-g[1],g[0])
DEITA={'freada','rastro','cinza','papeis','cova_a','cova_b','cova_c','terra','mala_a','mala_b','mala_c','roupas','leito','fogueira','maca','letra_s','letra_o','corpo_saco','corpo_coberto','lona_b','pira'}
def bota(n,x,z,a,dy=0.,s=1.,inc=None,y=None,cena='',viii=None):
    if y is None: y=chao(x,z)
    if inc is None:
        inc=0.
        if n in DEITA and dy<.1: l=(M.get(n) or P[n])['d'][2]*s*.45; inc=-math.atan2(h(x+math.sin(a)*l,z+math.cos(a)*l)-h(x-math.sin(a)*l,z-math.cos(a)*l),2*l)
    q=[n,round(x,3),round(y+dy,3),round(z,3),round(a,4),round(s,3),round(inc,4)]+([viii] if viii else []); add.append(q); NOVO.append((q,cena)); ct[n]=ct.get(n,0)+1; CH[cena]=CH.get(cena,0)+1
class Cena:
    def __init__(s,nome,x,z,a,pisa=0.): s.n,s.x,s.z,s.a,s.y=nome,x,z,a,None; pisa and pisado.append((x,z,pisa)); 
    def p(s,u,v): return gl(s.x,s.z,s.a,u,v)
    def __call__(s,n,u,v,g=0.,dy=0.,e=1.,inc=None): x,z=s.p(u,v); bota(n,x,z,s.a+g,dy,e,inc if s.y is None else inc or 0.,s.y,s.n,None if s.y is None else 2)
    def morto(s,n,u,v,g=0.,e=1.1): s(n,u,v,g,.015); x,z=s.p(u,v); add.append(['poca',round(x+.1,2),round(chao(x,z)+.028,3),round(z,2),r.uniform(0,6.28),e,0.])
    def limpa(s,u,v,m): x,z=s.p(u,v); limpo2.append((x,z,m))
    def pisa(s,u,v,m): x,z=s.p(u,v); pisado.append((x,z,m)); limpo2.append((x,z,m*.8))
    def trilha(s,n,P,passo): # marcas seguidas por uma linha de pontos locais
        P=[s.p(*q) for q in P]; L=[math.dist(a,b) for a,b in zip(P,P[1:])]; T_=sum(L); k=max(1,round(T_/passo))
        for i in range(k):
            t=(i+.5)*T_/k; j=0
            while t>L[j] and j<len(L)-1: t-=L[j]; j+=1
            a,b=P[j],P[j+1]; f=t/L[j]; bota(n,a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f,math.atan2(b[0]-a[0],b[1]-a[1]),.012+.002*(i%3),cena=s.n)
def casa(n,x,z): return min((p for p in C if p[0]==n),key=lambda p:(p[1]-x)**2+(p[3]-z)**2)
def dentro_(p,bx,by): e=DD.CASA[p[0]].get('esc',1.)*p[5]; c,s=math.cos(p[4]),math.sin(p[4]); return p[1]+(bx*c-by*s)*e,p[3]+(-bx*s-by*c)*e
def porta(p,i,f=0.): # ponto a f metros para fora do vão i, ângulo olhando para fora, altura do piso
    v=DD.CASA[p[0]]['vaos'][i]; e=DD.CASA[p[0]].get('esc',1.)*p[5]; g=1 if v[1]>v[2] else -1; k=v[1]+g*f/e; m=(v[3]+v[4])/2; x,z=dentro_(p,*((k,m) if v[0]=='x' else (m,k))); a={('x',1):math.pi/2,('x',-1):-math.pi/2,('y',1):math.pi,('y',-1):0.}[v[0],g]; return x,z,p[4]+a,p[2]+v[5]*e
def lixo(c,u,v,q=9,g=0.): # monte de sacos encostados, com caixas e tralha
    for i in range(q): t=i*2.4; R_=.32*math.sqrt(i); c('trashbag',u+R_*math.cos(t),v+R_*math.sin(t)*.8,r.uniform(0,6.28),0,r.uniform(.85,1.25))
    for i in range(q//3): t=r.uniform(0,6.28); c('trashbag',u+.33*math.cos(t),v+.28*math.sin(t),r.uniform(0,6.28),.42,r.uniform(.8,1.05),r.uniform(-.5,.5))
    c('cardboard',u+.4*math.sqrt(q)+.1,v-.3,r.uniform(0,6),0,1.2); c('cardboard',u-.36*math.sqrt(q)-.2,v+.35,r.uniform(0,6),0,1.); c('papeis',u+.3,v+.5,r.uniform(0,6))

# ---- PORTO TAUÁ
c=Cena('porto_barreira',-247,436,0.) # ônibus atravessado na entrada norte: quem chegou tarde ficou do lado de fora
c('onibus',-2.7,0,.10); c('barrier_b',5.3,-.6,.25); c('barrier_a',5.0,1.0,-.12); c('sacos',-2.0,2.6,.06); c('sacos',-5.0,2.9,-.12); c('barrel_stove',-3.5,4.0,0); c('plastic_chair',-4.6,4.5,2.4); c('plastic_chair',-2.6,5.2,3.5); c('panela',-1.6,4.3,.4); c('trashbag',-5.3,3.9,1); c('tyre',.95,-1.0,.3,0,1.,None); c('tyre',1.05,1.0,1.9)
c('aviso_v',-4.0,-3.3,pi+.08); c('placa_b',5.3,-3.2,pi-.3); c.morto('morto_c',-.4,-4.6,1.1); c.morto('morto_a',2.9,-9.4,4.); c.morto('morto_d',-1.9,3.7,2.2,.9); c('corpo_coberto',-4.6,-6.9,.2); c('corpo_coberto',-4.8,-9.0,-.1)
for n,u,v,g in(('mala_b',.6,-6.6,.5),('mala_c',-2.0,-8.2,1.9),('roupas',2.9,-6.4,.3),('mala_a',-2.7,-5.7,.9),('papeis',.8,-8.9,1.),('mala_a',3.9,-11.2,2.2)): c(n,u,v,g)
c.trilha('freada',[(1.9,-24),(1.9,-16),(1.2,-11)],2.45); c.limpa(0,-4,9); c.limpa(0,4,7)
c=Cena('porto_posto_medico',-281,485,pi,6.5) # +v olha para a avenida
c('lona_a',0,0); c('maca',-1.5,.1,pi/2); c('maca',.1,-.05,pi/2+.07); c('maca',1.65,.1,-pi/2-.05); c('soro',-.75,-.6,.6); c('soro',.9,-.75,2.); c('corpo_coberto',.1,-.05,pi/2+.07,.47,.78,0.); c('aviso_m',3.9,2.9,.12)
c('desk',-3.6,1.5,.15); c('medbox',-3.9,1.5,.3,.79); c('water',-3.2,1.55,0,.79); c('cans',-3.4,1.75,0,.79); c('chair',-3.7,.6,pi+.4); c('medbox',2.6,-1.1,1.2); c('crate_b',-3.5,-1.2,.2); c('medbox',-3.5,-1.1,.5,.5)
for u,v,g in((-1.6,3.4,.1),(-.7,3.6,-.15),(.35,3.4,.25),(1.5,3.7,-.05)): c('plastic_chair',u,v,g)
c('mala_a',.95,3.9,.4); c('roupas',2.3,3.1,.8); c('ambulancia',8.2,.2,.42); c.morto('morto_a',5.0,3.6,2.)
for i in range(5): c('corpo_saco',-7.6-i*1.32,-1.6+r.uniform(-.15,.15),pi/2+r.uniform(-.1,.1))
c('cinza',5.2,-4.0,.3); c('roupas',5.0,-3.8,1.); c('barrel_stove',6.6,-4.6); c('jerrycan',4.1,-3.0,.5); lixo(c,-3.9,-3.4,8); c.pisa(-10,-1.6,4.2); c.pisa(7.5,-1,5.5); [c.pisa(u,6.,3.4) for u in(-4,0,4,8)]
c=Cena('porto_fila_do_barco',-220,570,0.) # malas em fila esperando o barco que não voltou
v=-20.; i=0
while v<27:
    x,z=c.p(0,v)
    if h(x,z)<.5: break
    n=('mala_a','mala_b','mala_a','mala_c','mala_a','mala_b')[i%6]; c(n,.35*math.sin(v*.35)+r.uniform(-.22,.22),v,r.uniform(-.7,.7)+(pi/2 if i%4==1 else 0),0,r.uniform(.88,1.1)); c.pisa(0,v,2.3); v+=r.uniform(1.25,1.9)+(1.5 if i%5==4 else 0); i+=1
for n,u,q,g in(('plastic_chair',1.3,-14.5,-.6),('plastic_chair',-1.2,-3.,.5),('bench',1.6,2.,-1.4),('roupas',-1.4,-9,.4),('roupas',1.2,9.,2.),('papeis',.9,-6.,.4),('papeis',-.6,12.,2.4),('lifebuoy',1.5,13.,.3)): c(n,u,q,g)
c.morto('morto_c',-1.7,5.2,1.3); c('aviso_barco',2.6,-18.6,pi-.25)
c=Cena('porto_covas',-260.8,446,0.,7.5) # covas ao lado da igreja
for i,(u,v) in enumerate((q,w) for w in(-5.2,-1.7,1.9,5.4) for q in(-2.5,0,2.5)):
    if i in(4,10,11): continue
    c(('cova_b','cova_a','cova_b','cova_a','cova_b','cova_c')[i%6],u+r.uniform(-.2,.2),v+r.uniform(-.25,.25),r.uniform(-.1,.1),0,r.uniform(.94,1.05))
c('terra',.7,5.6,.4); c('carrinho',2.6,5.0,2.3); c('corpo_saco',-.3,2.3,pi/2+.1); c('chair',.2,-1.0,2.7)
# fila de carros na saída leste
for s,n,v,g in((18,'carro_scan',1.75,.02),(25.2,'van',1.6,-.03),(31.8,'sucata2',1.9,.05),(38.8,'hilux',1.6,.0),(45.6,'policia',4.7,.55),(52.4,'carro_scan',1.7,-.06),(59.6,'pickup',1.75,.03),(66.6,'van',1.6,.08)):
    x,z,a=est('litoral',s); c=Cena('porto_fila_de_carros',x,z,a); c(n,0,v,g)
    if n!='policia': u=r.uniform(-1.2,1.2); c(r.choice(('mala_b','mala_c','mala_a')),u,4.0+r.uniform(0,.9),r.uniform(0,6)); 
    if s in(25.2,52.4): c('roupas',2.6,3.7,1.); c('mala_a',-1.9,4.3,.7)
    if s in(38.8,66.6): c('papeis',-1.,.1,.5); lixo(c,1.6,4.5,5)
    c.limpa(0,3.6,2.8)
    if s==45.6: c.morto('morto_c',-1.4,1.6,1.); c.morto('morto_a',3.0,1.1,.4)
x,z,a=est('litoral',101); c=Cena('porto_fila_de_carros',x,z,a); c('barrier_a',0,2.4,pi/2+.1); c('barrier_b',.3,.9,pi/2-.15); c('placa_q',-.9,4.4,-pi/2); c('sacos',3.,2.4,pi/2); c.trilha('freada',[(-10,1.9),(-3.6,1.7)],2.45)

# ---- SANTO AMARO
c=Cena('amaro_barricada',-60.8,17,0.) # moradores fecharam a rua com o que tinham em casa
c('barricada',-4.9,-.4,.06); c('sucata2',-1.35,.2,.13); c('sofa_b',-3.9,1.9,2.9); c('table',-1.6,-1.55,.1,.52,1.,-1.38); c('cabinet',-1.5,1.75,.25); c('crate_b',-5.5,2.2,1.4); c('crate_a',-5.5,2.2,1.1,.5); c('tyre',-2.7,1.6,.4); c('tyre',1.05,-.9,1.2); c('barrel_b',1.05,.9,0); c('bed',-3.5,-2.4,.25); c('barrel_stove',-2.6,3.9); c('plastic_chair',-3.8,4.1,1.9); c('panela',-1.6,4.4,.8); c('trashbag',-5.6,1.2,2.); c('trashbag',-5.9,3.2,1.)
c('aviso_s',-2.9,-3.9,pi+.1); c.morto('morto_d',.6,-4.4,.8); c.morto('morto_c',-1.6,-6.6,2.6); c('papeis',2.,-2.6,1.)
c=Cena('amaro_mural',-53,-24.6,0.,6.) # igreja virou abrigo; na frente, o mural dos desaparecidos
c('mural',4.0,.3,-.16); c('bench',3.7,2.5,pi-.1); c('leito',-5.3,-1.4,.12); c('leito',-4.0,-1.6,-.10); c('leito',-2.7,-1.3,.2); c('fogueira',-4.1,1.8,.6); c('mala_a',-5.9,.2,1.3); c('mala_c',-2.0,1.0,.5); c('plastic_chair',-5.3,2.6,2.4); c('crate_a',-3.0,2.8,.7); c('water',-3.0,2.8,0,.3); c('roupas',-1.9,-.9,2.); c('papeis',2.2,1.4,.8); c('cova_c',6.6,-2.4,0.); c('cova_c',7.8,-2.1,.12)
c=Cena('amaro_varal',-31,15.5,.32,4.6); c('varal_a',0,0); c('crate_a',2.2,.8,.4); c('roupas',2.1,.9,.2,.3,.6,0.); c('plastic_chair',-2.8,1.2,.8); c('roupas',.2,1.3,1.4,0,.7)
c=Cena('amaro_onibus',35.81,-22.13,3.264) # ônibus de fuga que não saiu
for n,u,v,g in(('mala_b',-1.6,-2.5,.4),('mala_a',-.3,-2.7,1.2),('mala_c',1.5,-3.0,2.8),('mala_a',2.6,-2.6,.2),('roupas',.5,-3.6,.6),('mala_b',3.9,-3.1,1.9),('papeis',-2.8,-3.2,.3),('trashbag',-3.2,-2.2,.5)): c(n,u,v,g)
c.morto('morto_c',-4.9,-1.7,.7); lixo(Cena('amaro_lixo',-87.5,-22.2,0.),0,0,8)

# ---- BARRA FUNDA
x,z,a=est('leste',428); c=Cena('barra_batida',x,z,a) # freou tarde e parou no poste
c.trilha('freada',[(-21,1.3),(-13,1.2),(-7,1.7),(-2.6,2.9)],2.45); c('hilux',.1,4.05,-.40); c('mala_c',-1.6,6.1,.8); c('papeis',-2.4,4.6,.4); c('mala_b',1.4,1.9,2.); c.trilha('rastro',[(2.6,2.4),(5.5,1.4),(9.2,2.2)],1.45); c.morto('morto_a',10.4,2.6,.9); c.limpa(0,5,3.4)
p=casa('c_tijolo',534,31); 
def selada(nome,p,itens=True): # portas pregadas por fora, só uma ficou livre; os vizinhos deixavam comida
    for i in(1,2): x,z,a,y=porta(p,i,.03); bota('tapume',x,z,a,y=y,cena=nome,viii=2)
    x,z,a,y=porta(p,1,1.25); c=Cena(nome,x,z,a); c.y=p[2]+.2*p[5]; return c
c=selada('barra_casa_selada',p); c('crate_a',.2,-.2,.1); c('food_a',.05,-.2,.4,.3); c('cans',.38,-.15,0,.3); c('water',-.45,-.3,.5); c('placa_q',-1.75,-.25,.1); c('papeis',.9,.4,1.)
c=Cena('barra_acampamento',571.8,-.5,-pi/2+.06,6.5) # quem fugiu do porto dormiu aqui
c('lona_a',-3.4,-.6,.15); c('leito',-4.7,-.7,.1); c('leito',-3.3,-.9,-.12); c('leito',-2.1,-.5,.3); c('lona_b',3.2,-1.4,-.5); c('fogueira',.2,2.2); c('log',.3,3.9,.1); c('plastic_chair',1.8,2.6,-1.7); c('panela',-1.3,2.7,.5); c('mala_a',-5.6,.9,.6); c('mala_c',.6,-.9,2.); c('jerrycan',-1.1,-1.7,.5); c('trashbag',5.,1.2,.4); c('trashbag',5.4,.8,2.); c('water',.9,3.0,0); c('barrel_a',-6.3,-1.6); c.morto('morto_c',2.2,4.6,.8)
c=Cena('barra_lixo',530.2,-9.8,.2,2.6); lixo(c,0,0,13); c('sofa_a',-2.3,.4,.5); c('tv',-2.1,1.4,2.3); c('stove',1.9,-.6,2.6)
c=Cena('barra_onibus',515.69,144.71,4.653)
for n,u,v,g in(('mala_c',-1.2,2.4,.4),('mala_a',.4,2.6,1.2),('mala_b',2.2,2.7,.1),('roupas',-2.6,2.9,.6)): c(n,u,v,g)

# ---- CRUZ ALTA
p=casa('c_casebre',36.5,-236); x,z,a,y=porta(p,0,.55); c=Cena('cruz_rastro',43.42,-229.67,.081) # saiu do carro batido e se arrastou até a porta
X_,Z_=x-c.x,z-c.z; co,si=math.cos(c.a),math.sin(c.a); alvo=(X_*co-Z_*si,X_*si+Z_*co); c.trilha('rastro',[(-1.9,-1.4),(-2.4,-2.6),(alvo[0]*.75-.6,alvo[1]*.72),alvo],1.4); c('mala_c',.6,2.0,.7); c('papeis',-1.7,1.9,.5)
c=Cena('cruz_covas',85.6,-191.5,0.,7.) # o cemitério acabou, as covas não
for u,v,n in((-3.7,-3.9,'cova_a'),(-1.2,-4.1,'cova_b'),(1.4,-3.8,'cova_a'),(-3.6,-.2,'cova_b'),(-1.1,-.4,'cova_c'),(.6,-.3,'cova_c'),(-3.8,3.5,'cova_a')): c(n,u,v,r.uniform(-.12,.12),0,r.uniform(.94,1.06))
c('terra',-.7,3.7,.3); c('corpo_saco',2.8,.2,pi/2); c('corpo_saco',4.2,.4,pi/2+.12); c('corpo_coberto',3.4,2.6,.5); c('carrinho',1.4,3.6,-.7); c('crate_a',4.5,-2.2,.4); c('plastic_chair',2.9,-2.3,1.2)
c=Cena('cruz_varal',47.3,-241.5,.15,3.6); c('varal_b',0,0); c('plastic_chair',2.9,1.5,-.6); c('crate_b',-2.8,.9,.2); c('trashcan',4.6,-1.6,.2)

# ---- BOA VISTA
p=casa('c_tijolo',-510,-79); c=selada('boa_casa_selada',p); c('placa_q',1.75,-.3,-.1); c('crate_b',-.3,-.3,.15); c('cans',-.3,-.3,0,.5); c('mala_a',.8,-.35,.2)
c=Cena('boa_varal',-479.5,-77.5,.08,3.6); c('varal_b',0,0); c('mala_a',-1.4,1.1,.4); c('crate_a',2.4,.9,.2); c('chair',.9,1.3,.3); c('cova_c',-4.6,-3.4,.1)

# ---- SERRARIA
c=Cena('serraria_pira',337.6,-451,.12,6.) # queimavam os corpos com a lenha da serraria
c('cinza',0,0,.4,0,1.35); c('pira',0,0,.2); c('cinza',2.7,1.6,2.,0,.8); c('corpo_coberto',-3.7,-1.2,pi/2); c('corpo_coberto',-3.8,.6,pi/2+.15); c('corpo_saco',-3.6,2.2,pi/2-.1); c('corpo_saco',-5.1,1.,pi/2+.2); c('jerrycan',1.9,-1.2,.4); c('jerrycan',2.2,-1.0,1.9); c('barrel_a',3.2,-1.6); c('carrinho',-2.0,3.0,.9); c('chair',3.6,3.2,-2.2); c('gasmask',3.6,3.2,.4,.47,1.,-1.4) if 'gasmask' in P else 0

# ---- FAROL
c=Cena('farol_sos',549.2,551,pi/2,4.6); c('letra_s',-2.7,0); c('letra_o',0,0); c('letra_s',2.7,0)
c=Cena('farol_vigia',553.0,560.5,2.3,2.6); c('armchair',0,0,.0); c('crate_a',.9,.1,.2); c('cans',.8,.1,0,.3); c('water',1.05,.15,0,.3); c('barrel_stove',-1.3,.7); c('trashbag',-1.8,-.7,.4); c('leito',.3,-2.0,1.5)

# ---- SÍTIO DO IPÊ
c=Cena('ipe_familia',-57.4,325.2,0.,3.8) # pai, mãe e filha; quem enterrou ficou sentado olhando
c('cova_a',-1.,0); c('cova_b',.9,.1,.05); c('cova_c',2.5,-.1,-.08); c('chair',.6,2.7,pi+.1); c('terra',4.0,-2.0,.5,0,.75); c('mala_a',1.4,2.9,.3)
c=Cena('ipe_varal',-72.5,323.,.5,3.4); c('varal_a',0,0); c('carrinho',2.6,1.4,.6); c('crate_a',-2.6,.8,.3)

# ---- MORRO DO RÁDIO
c=Cena('radio_acampamento',-450,167.5,.0,5.5) # vieram atrás de sinal
c('lona_b',-3.6,2.2,.5); c('leito',.7,-2.8,1.2); c('fogueira',.3,.9); c('log',.6,2.6,.2); c('table',-3.3,-3.6,.1); c('radio',-3.0,-3.6,.2,.97); c('generator',-5.2,-3.2,.4); c('jerrycan',-5.9,-2.6,1.); c('chair',-3.1,-2.7,pi); c('panela',1.7,.2,.4); c('mala_c',-1.2,3.2,.8); c('mala_a',1.6,-1.9,.3); c('cans',-3.6,-3.4,0,.97); c('trashbag',2.8,2.0,1.); c.morto('morto_a',3.6,-.6,2.)

# ---- BASE AÉREA: fila do lado de fora do portão
c=Cena('base_refugiados',bx,bz,ba)
c('lona_a',-9.8,24.6,-pi/2+.1); c('leito',-9.6,23.3,pi/2); c('leito',-9.8,24.8,pi/2+.1); c('leito',-9.5,26.2,pi/2-.1); c('fogueira',-6.4,29.2); c('panela',-7.7,30.0,.4); c('lona_b',-10.2,36.6,.9); c('mural',8.6,28.5,-pi/2-.2); c('plastic_chair',-6.0,30.9,2.9); c('trashbag',-12.6,32.6,1.); c('trashbag',-12.2,33.,2.)
for i in range(9): c(('mala_a','mala_b','mala_a','mala_c')[i%4],-3.9+r.uniform(-.25,.25),21.6+i*1.55,r.uniform(-.8,.8),0,r.uniform(.9,1.1))
c('roupas',-5.2,26.4,.3); c('papeis',5.2,28.,.4); c.morto('morto_c',-5.4,23.6,.8); c.morto('morto_a',-2.0,31.6,2.); c('corpo_coberto',6.4,35.6,1.3); [c.pisa(u,v,m) for u,v,m in((-9.5,25,5.),(-8,35.5,4.),(-4,25,3.),(8.,29,3.))]

# ---- ESTRADAS: covas solitárias e freadas atrás de carros já largados
for nome,s,v,it in(('base',214,4.6,('cova_b','mala_a')),('serraria',238,-4.5,('cova_a','cova_c')),('oeste',150,4.4,('cova_a','chair')),('litoral',300,-5.,('cova_b','mala_b'))):
    x,z,a=est(nome,s); c=Cena('estrada_cova_'+nome,x,z,a,2.4); c.x,c.z=c.p(0,v); c(it[0],0,0,0. if v>0 else pi); c(it[1],1.5,.2,.4); c.limpa(0,0,2.4); pisado[-1]=(c.x,c.z,2.6)
for X_,Z_ in((306.57,465.46),(276.15,-307.27),(-221.38,-315.22),(306.57,-28.73),(452.07,323.96),(-264.38,336.32)):
    p=min(car,key=lambda q:(q[1]-X_)**2+(q[3]-Z_)**2); n,s=min(((n,s) for n,_,q in RUAS for s in range(6,int(np.hypot(*np.diff(q,axis=0).T).sum())-6,2)),key=lambda t:math.dist(est(*t)[:2],(p[1],p[3]))); x,z,a=est(n,s); c=Cena('estrada_freada',x,z,a); X_,Z_=p[1]-x,p[3]-z; v=X_*math.sin(a)+Z_*math.cos(a); g=1 if r.random()<.5 else -1
    c.trilha('freada',[(-g*17,.5*np.sign(v)),(-g*9,.3*np.sign(v)),(-g*3.4,v*.72)],2.45); c('papeis',g*1.2,v*.4,1.); c('mala_c',g*4.4,v*.8,.8)

# ---- cadeira virada para a janela
def janela(nome,p,extra):
    D=DD.CASA[p[0]]; e=D.get('esc',1.)*p[5]
    for j in D['jan']:
        ax,fo,den,u0,u1,z0,z1=j; g=1 if fo>den else -1; k=den-g*.85/e; m=(u0+u1)/2; q=(k,m) if ax=='x' else (m,k); S=[t for t in D['salas'] if t[0]+.4/e<q[0]<t[1]-.4/e and t[2]+.4/e<q[1]<t[3]-.4/e]
        if not S: continue
        x,z=dentro_(p,*q)
        if any(math.hypot(t[1]-x,t[3]-z)<.95 and abs(t[2]-p[2])<4 for t in T['props']) or any(t[0].startswith('morto') and math.hypot(t[1]-x,t[3]-z)<1.4 for t in add): continue
        a=p[4]+({('x',1):pi/2,('x',-1):-pi/2,('y',1):pi,('y',-1):0.}[ax,g]); y=p[2]+S[0][4]*e+.01; w=lambda n,u,v,b=0.,dy=0.,s=1.,inc=0.:bota(n,*gl(x,z,a,u,v),a+b,dy,s,inc,y,nome,2)
        w('armchair' if p[0]!='c_alojamento' else 'chair',0,0,r.uniform(-.12,.12)); [w(*t) for t in extra]; return x,z,a
    print('  sem janela livre em',p[0],p[1],p[3])
for n,x,z,ex in(('c_vila',-308,456,(('cans',.62,.1),('cans',.7,-.05,1.),('water',.58,.3))),('c_vila',-75,-31,(('crowbar',.58,.1,.4,.02,1.,0.),('roupas',.1,-.7,.5,.0,.55))),('c_fazenda',-497,-52,(('water',-.6,.1),('food_a',-.62,-.2,.5))),('c_alojamento',-370,-440,(('ammo_box',.5,.1,.3),('cans',.5,-.25))),('c_vila',470+36,13,(('cans',-.6,.1),('mala_a',.75,-.1,.2))),('c_tijolo',11,-236,(('medbox',.65,.1,.4),('water',-.55,.1)))): 
    L_=sorted((p for p in C if p[0]==n),key=lambda p:(p[1]-x)**2+(p[3]-z)**2)[:4]
    for p in L_:
        t=janela('janela_'+lugar(p[1],p[3]).split()[0],p,ex)
        if t: print('  cadeira na janela',n,[round(v,1) for v in t]); break

# ---- cartazes nos postes das vilas
k=0
for p in sorted((q for q in W['props'] if q[0]=='pole'),key=lambda q:(round(q[1]/40),q[3])):
    if min(math.hypot(p[1]-b,p[3]-c_) for _,b,c_ in W['places'])>(170 if p[3]>380 else 105): continue
    k+=1
    if k%3==0: continue
    x,z=gl(p[1],p[3],p[4],0,.545*p[5]); a=min((p[4]+i*pi/2 for i in range(4)),key=lambda a:drua(x+math.sin(a)*1.2,z+math.cos(a)*1.2)[0]); bota('cartaz_a' if k%2 else 'cartaz_b',*gl(x,z,a,0,.165),a,y=p[2],cena='cartazes')

# ---- casa do pescador: onde o chão cai, a escada ganha mais um degrau de concreto (o primeiro ficava alto demais para subir)
for p in C:
    if p[0]!='c_pescador': continue
    v=DD.CASA['c_pescador']['vaos'][0]; m=(v[3]+v[4])/2; x,z=dentro_(p,m,-6.18); g=min(h(*dentro_(p,m+k,-6.5))-p[2] for k in(-.6,0,.6))
    if g<.075: W['alicerce'].append([round(x,3),round(z,3),1.35,.46,p[4],round(p[2]+min(.16,g+.17),3),.9]); print('  degrau a mais no pescador',round(p[1]),round(p[3]),round(g,2))

# ---- limpeza, capim pisado e conferência
fam=('c_','fence','pole','lamp','v_'); mov=('crate','trashbag','cardboard','plastic_chair','tyre','bench','barrel','lpg','trashcan','utility_box','log','rock','boulder','stump')
W['trees']=[t for t in W['trees'] if not any((t[1]-a)**2+(t[3]-b)**2<(m+(1.3 if t[0] in('fir','isl1','isl2','small') else 0))**2 for a,b,m in limpo2+pisado)]
W['props']=[p for p in W['props'] if not(p[0].startswith(mov) and any((p[1]-a)**2+(p[3]-b)**2<(m*.6)**2 for a,b,m in limpo2+pisado))]
G_=np.array(Image.open(R+'/game/w/grass.pngb').convert('RGB')).astype('f4')
L_=G_.shape[0]; k_=L_/1536; f_=np.zeros((L_,L_),'f4')
for a,b,m in pisado:
    i0,i1=max(0,int((a-m-2+768)*k_)),int((a+m+2+768)*k_)+1; j0,j1=max(0,int((b-m-2+768)*k_)),int((b+m+2+768)*k_)+1; d_=np.hypot(Xg[j0:j1,i0:i1]-a,Zg[j0:j1,i0:i1]-b); f_[j0:j1,i0:i1]=np.maximum(f_[j0:j1,i0:i1],np.clip((m+.6-d_)/1.3,0,1))
f_*=np.clip(.80+np.random.default_rng(8).random((L_,L_))*.5,0,1); G_[...,0]*=1-f_*.93; Image.fromarray(np.clip(G_,0,255).astype('u1')).save(R+'/game/w/grass.pngb',format='PNG')
TIRA=('fence_rail','cardboard','crate_a','trashbag','plastic_chair','lpg','tyre') # tralha antiga e trecho de cerca que ficou dentro de uma cena nova
NC_={'poca','lona_a','lona_b','varal_a','varal_b','cova_a','cova_b','cova_c','fogueira','letra_s','letra_o','cartaz_a','cartaz_b','soro','freada','rastro','cinza','papeis','mala_a','mala_b','mala_c','roupas','leito','corpo_coberto','corpo_saco','cans','crowbar','cardboard','trashbag','medbox','water','aircon','food_a'}
def obb(p): d=(M.get(p[0]) or P[p[0]])['d']; return p[1],p[3],d[0]*.47*p[5],d[2]*.47*p[5],p[4]
def cantos(o,m=0.): x,z,a,b,g=o; return [gl(x,z,g,u*(a+m),v*(b+m)) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]
def bate(o,q):
    for g in(o[4],q[4]):
        for e_ in((math.cos(g),-math.sin(g)),(math.sin(g),math.cos(g))):
            A_=[x*e_[0]+z*e_[1] for x,z in cantos(o)]; B_=[x*e_[0]+z*e_[1] for x,z in cantos(q)]
            if max(A_)<min(B_) or max(B_)<min(A_): return False
    return True
tira_={id(p) for q,cn in NOVO if len(q)<8 and cn not in('cartazes','estrada_freada') and q[0] not in('freada','rastro','papeis') for p in W['props'] if p[0] in TIRA and abs(p[1]-q[1])+abs(p[3]-q[3])<9 and bate(obb(q),obb(p))}; W['props']=[p for p in W['props'] if id(p) not in tira_]
VEL=[p for p in W['props'] if p[0] in P or p[0] in M]
for q,cn in NOVO:
    if len(q)>7 or cn=='cartazes' or q[0] in('freada','rastro','papeis','cinza','tapume'): continue
    o=obb(q); y=[chao(*t) for t in cantos(o)]; d_=q[2]-min(y); e_=max(y)-q[2]
    if q[0] not in DEITA and d_>.22 and q[2]-chao(q[1],q[3])<.1: print(f'  VÃO {cn} {q[0]} ({q[1]:.1f},{q[3]:.1f}) canto no ar {d_:.2f} enterra {e_:.2f}')
    for p in VEL:
        if abs(p[1]-q[1])+abs(p[3]-q[3])<24 and p[0][:2]!='v_' and p[0] not in('poca','c_tenda') and bate(o,obb(p)): print(f'  CHOQUE {cn} {q[0]} ({q[1]:.1f},{q[3]:.1f}) com {p[0]} ({p[1]:.1f},{p[3]:.1f})')
SOL=[obb(p) for p in W['props']+add if p[0] not in NC_ and not p[0].startswith(('v_','morto','c_posto')) and len(p)<8 and (M.get(p[0]) or P.get(p[0]))]; vist=set()
for nome,w,q in RUAS: # em cada metro de estrada perto de cena tem que sobrar vão de carro
    D_=np.hypot(*np.diff(q,axis=0).T).sum()
    for s in np.arange(1,D_-1,1.):
        x,z,a=est(nome,s); 
        if not any(abs(p[1]-x)+abs(p[3]-z)<14 for p,_ in NOVO): continue
        lado=w/2+(2.6 if nome in WK else 1.6); us=np.arange(-lado,lado+.01,.2); pt=[gl(x,z,a,0,u) for u in us]; pe=[o for o in SOL if abs(o[0]-x)+abs(o[1]-z)<22]; ok=[not any(abs((X-o[0])*math.cos(o[4])-(Z-o[1])*math.sin(o[4]))<o[2] and abs((X-o[0])*math.sin(o[4])+(Z-o[1])*math.cos(o[4]))<o[3] for o in pe) for X,Z in pt]; m=b_=0
        for t in ok: b_=b_+1 if t else 0; m=max(m,b_)
        if m*.2<2.6 and (nome,int(s/6)) not in vist: vist.add((nome,int(s/6))); print(f'  APERTO {nome} s={s:.0f} ({x:.0f},{z:.0f}) vão {m*.2:.1f} m')
print('ENFEITE',len(NOVO),CH)
