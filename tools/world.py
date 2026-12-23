"""Fonte única do mundo. Gera game/w/{height.bin,ctrl.png,grass.png,world.json,mount.bin,mapa.png}.
1536x1536 m, x leste, z sul. Estrutura inspirada em Chernarus: mar ao sul e a leste, cidades na costa, vilas no interior,
base aérea na mata a noroeste, serraria a nordeste, bunkers escondidos longe das estradas. Layout e nomes próprios."""
import numpy as np,json,os,math,time
from collections import defaultdict
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); O=R+'/game/w/'; rng=np.random.default_rng(2027); T0=time.time()
N=1025; S=1536.; HS=S/2; g=np.linspace(-HS,HS,N); X,Z=np.meshgrid(g,g); OX,OZ=-250.,400.
def up(a,n): return np.asarray(Image.fromarray(a.astype(np.float32)).resize((n,n),Image.BICUBIC))
def fbm(cells,oct,seed,n=N):
    r=np.random.default_rng(seed); o=np.zeros((n,n)); a=1.
    for i in range(oct): k=cells*2**i+1; o+=up(r.uniform(-1,1,(k,k)),n)*a; a*=.5
    return o
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
coast=lambda x:OZ+192+16*np.sin((x-OX)/90.)+7*np.sin((x-OX)/37.+1)
coastE=lambda z:612+20*np.sin(z/105.+.6)+9*np.sin(z/41.)
sh=lambda *p:[(x+OX,z+OZ) for x,z in p]
ROADS=[ # nome,largura,pontos
('av',7.5,sh((-190,70),(-60,70),(60,70),(215,70))),('orla',7.,sh((-190,70),(-178,100),(-160,138),(-60,142),(70,142),(190,136),(212,104),(215,70))),
('r1',6.,sh((-92,70),(-92,141))),('r3',6.,sh((108,70),(108,139))),('norte',5.5,sh((-92,70),(-94,20),(2,14),(100,18),(108,70))),
('r2',6.5,sh((4,142),(4,70),(2,10),(-6,-40),(-22,-100),(-20,-160),(12,-215),(40,-280))+[(-196,60),(-166,8),(-150,-20)]),
('serra',7.,[(-190,-26),(-150,-20),(-60,-14),(40,-20),(70,-24)]),('serra2',5.5,[(-60,-14),(-62,40),(-20,62),(36,52),(40,-20)]),
('leste',6.5,[(70,-24),(160,-52),(262,-44),(350,0),(430,42),(520,62)]),
('porto',7.5,[(512,196),(520,130),(520,62),(514,-20),(508,-120)]),('cais',6.5,[(520,130),(556,120),(566,60),(562,-10),(514,-20)]),
('litoral',6.5,[(-35,470),(60,486),(160,500),(262,486),(352,440),(424,362),(472,280),(512,196)]),('farol',4.,[(352,440),(420,462),(490,500),(545,540)]),
('oeste',5.5,[(-190,-26),(-290,-52),(-380,-40),(-470,-66),(-560,-60)]),
('base',6.5,[(-62,-14),(-66,-90),(-94,-176),(-160,-262),(-226,-322),(-270,-372),(-280,-420)]),('patio',7.,[(-470,-428),(-370,-430),(-280,-420),(-190,-430)]),('pista',26.,[(-560,-506),(-180,-506)]),('taxi',10.,[(-300,-425),(-300,-506)]),('taxi2',10.,[(-440,-429),(-440,-506)]),
('cruz',5.5,[(-94,-176),(-20,-214),(60,-228),(150,-246),(236,-262)]),('serraria',5.5,[(160,-52),(176,-140),(236,-262),(300,-346),(322,-430),(330,-540),(322,-640),(330,-768)]),
('morro',4.,sh((-21,-120),(-70,-140),(-120,-165),(-150,-205),(-182,-226))),('sitio',4.,sh((100,18),(150,-20),(190,-70)))]
TRILHA=('morro','sitio','farol'); CALC=['av','orla','r1','r3','serra','serra2','porto','cais']
LUG=[('Porto Tauá',-250,490,190,62),('Santo Amaro',-60,10,150,56),('Barra Funda',530,60,60,150),('Base Aérea 14',-370,-460,215,78),('Cruz Alta',40,-222,62,34),('Boa Vista',-480,-66,84,42),('Serraria Jequitibá',326,-440,56,60),('Farol das Almas',548,546,24,24),('Sítio do Ipê',-60,330,30,30),('Morro do Rádio',-440,167,0,0)]
BUNK=[(-84,-402,.5),(-600,168,-1.2),(462,-352,2.3)] # x,z,rot — segredos
def dens(p,st=1.):
    o=[]
    for a,b in zip(p[:-1],p[1:]):
        n=max(2,int(math.dist(a,b)/st)); o+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    o.append(p[-1]); q=np.array(o,float)
    for _ in range(5 if len(p)>3 else 0): k=np.ones(13)/13; q2=q.copy(); q2[:,0]=np.convolve(np.pad(q[:,0],6,'edge'),k,'valid'); q2[:,1]=np.convolve(np.pad(q[:,1],6,'edge'),k,'valid'); q2[0],q2[-1]=q[0],q[-1]; q=q2
    return q
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def heights():
    d=smin(coast(X)-Z,coastE(Z)-X,60.) # distância para dentro da terra
    h=np.where(d<0,np.maximum(d*.09,-9),3.4*ss(0,46,d))+ss(46,140,d)*1.6
    n1=fbm(9,5,1); n2=fbm(32,4,2); inl=ss(120,460,d+30*n1); h=h+inl*(24+13*n1+2.6*n2)
    h+=ss(60,170,d)*(1-inl)*(4+5*n1); h+=30*np.exp(-(((X+20)/150)**2+((Z-215)/70)**2))*(1+.3*n2)
    h+=46*np.exp(-(((X+440)/62)**2+((Z-165)/58)**2))*(1+.10*n2); h+=34*np.exp(-(((X-120)/95)**2+((Z+400)/110)**2))*(1+.25*n2); h+=26*np.exp(-(((X+600)/80)**2+((Z-150)/120)**2)); h+=9*np.exp(-(((X-552)/42)**2+((Z-548)/40)**2))
    e=np.maximum(ss(-610,-740,X+14*n1)*ss(-10,60,d),ss(-640,-760,Z+14*n1)*ss(-10,80,d)); h+=e*(38+14*n1+5*n2); h+=.18*n2*ss(20,60,d)
    for nm,x,z,a,b in LUG: # assenta os povoados
        if not a: continue
        r=np.sqrt(((X-x)/a)**2+((Z-z)/b)**2); f=(1-ss(.85,1.75,r)); 
        if nm in('Porto Tauá','Farol das Almas','Barra Funda'): 
            if nm=='Porto Tauá': h=h*(1-f)+np.minimum(h,5.+.4*n2)*f
            continue
        m=(r<1); y=h[m].mean(); h=h*(1-f)+(y+(h-y)*.10)*f
    return h,d,n2
H,DC,N2=heights()
def samp(A,x,z):
    n=A.shape[0]; u=np.clip((np.asarray(x)+HS)/S*(n-1),0,n-1.001); v=np.clip((np.asarray(z)+HS)/S*(n-1),0,n-1.001); i=u.astype(int);j=v.astype(int);a=u-i;b=v-j
    return (A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b
def win(x,z,r,n): k=(n-1)/S; return slice(max(0,int((z-r+HS)*k)),min(n,int((z+r+HS)*k)+2)),slice(max(0,int((x-r+HS)*k)),min(n,int((x+r+HS)*k)+2))
road=np.full((N,N),99.); rd=[]
for nm,w,p in ROADS:
    q=dens(p); hy_=samp(H,q[:,0],q[:,1]); kw=81 if w>20 else 41; k=np.ones(kw)/kw
    for _ in range(3): hy_=np.convolve(np.pad(hy_,kw//2,'edge'),k,'valid')
    e0=float(samp(H,*q[0])); e1=float(samp(H,*q[-1])); t=np.arange(len(q)); 
    if road[int((q[0][1]+HS)/1.5),int((q[0][0]+HS)/1.5)]<2: hy_+=(e0-hy_[0])*(1-ss(0,40,t))
    if road[min(N-1,int((q[-1][1]+HS)/1.5)),int((q[-1][0]+HS)/1.5)]<2: hy_+=(e1-hy_[-1])*(1-ss(0,40,len(q)-1-t))
    D=np.full((N,N),1e9); Y=np.zeros((N,N)); rr=w/2+16
    for (x,z),y in zip(q,hy_): s=win(x,z,rr,N); t=(X[s]-x)**2+(Z[s]-z)**2; m=t<D[s]; D[s][m]=t[m]; Y[s][m]=y
    D=np.sqrt(D)-w/2; f=1-ss(.8,8 if w<20 else 15,D); H=H*(1-f)+Y*f; road=np.minimum(road,D); rd.append((nm,w,q))
B=[]; occ=defaultdict(list); G=24.
def occupy(x,z,r):
    for i in range(int((x-r)//G),int((x+r)//G)+1):
        for j in range(int((z-r)//G),int((z+r)//G)+1): occ[i,j].append((x,z,r))
def free(x,z,r):
    q=max(r,0)+6
    for i in range(int((x-q)//G),int((x+q)//G)+1):
        for j in range(int((z-q)//G),int((z+q)//G)+1):
            for a,b,c in occ.get((i,j),()):
                if (x-a)**2+(z-b)**2<=max(r+c,0)**2: return False
    return True
def flat(x,z,hx,hz,rot,m=4.,y=None):
    c,s=math.cos(rot),math.sin(rot); q=win(x,z,math.hypot(hx,hz)+m+2,N); u=(X[q]-x)*c-(Z[q]-z)*s; v=(X[q]-x)*s+(Z[q]-z)*c; d=np.maximum(np.abs(u)-hx,np.abs(v)-hz); y=float(samp(H,x,z)) if y is None else y; f=1-ss(.6,m,d); H[q]=H[q]*(1-f)+y*f; return y
def bld(x,z,w,d,rot,style,fl,**k):
    y=flat(x,z,w/2+.6,d/2+.6,rot,m=4. if max(w,d)<16 else 9.); B.append(dict(id=len(B),x=round(x,2),z=round(z,2),y=round(y+.12,3),rot=round(rot,4),w=w,d=d,style=style,fl=fl,seed=int(rng.integers(1e6)),**k)); L=max(w,d); a=min(w,d)
    if L/a>1.7: # ocupa por fatias
        n=int(L/a)+1
        for i in range(n): o=((i+.5)/n-.5)*(L-a*.6); u,v=(o,0) if w>d else (0,o); occupy(x+u*math.cos(rot)+v*math.sin(rot),z-u*math.sin(rot)+v*math.cos(rot),a*.72)
    else: occupy(x,z,L*.62)
    return B[-1]
PI=math.pi; old=lambda x,z,*a,**k:bld(x+OX,z+OZ,*a,**k)
# ---- Porto Tauá (rot 0 = frente para +z)
old(-22,44,13,26,0,'igreja',1); old(150,46,24,20,0,'galpao',1); old(182,118,20,16,PI/2,'galpao',1); old(54,-6,22,17,0,'posto',1); old(18,-138,6,9,-1.2,'tenda',1); old(24,-152,6,9,-1.25,'tenda',1); old(-48,-170,6,9,1.2,'tenda',1)
def row(x0,x1,z,rot,skip=()):
    x=x0
    while x<x1:
        w=float(rng.choice([8,9,10,11.5])); fl=int(rng.choice([1,1,1,2,2,3])); st='predio' if fl>=2 else 'casa'; w=max(w,10) if fl>=2 else w; d=float(rng.choice([9,10,11])); cx=x+w/2
        if any(a<cx<b for a,b in skip) or not free(cx+OX,z+OZ,w*.42): x+=6; continue
        sd=1 if rot==0 else -1; old(cx,z+rng.uniform(-.7,.7)-sd*(d-10)/2,w,d,rot,st,fl); x+=w+float(rng.choice([1.2,2.,3.5,5.5]))
gap=[(-100,-84),(-4,12),(100,116)]
row(-176,-40,57.5,0,gap); row(14,134,57.5,0,gap); row(-168,166,82.8,PI,gap+[(-46,-8)]); row(-146,168,128.6,0,gap+[(28,58)])
for x,z,r in((-62,2,0),(-34,30,PI/2),(72,34,PI),(-128,18,PI/2)):
    if free(x+OX,z+OZ,5): old(x,z,9,9.5,r,'casa',1)
old(192,-86,11,10,PI,'casa',1); old(-34,-148,7,5.5,PI/2,'casa',1); old(-176,-240,7,6,PI/2,'casa',1)
# ---- genérico: casas ao longo de qualquer estrada
def off(q,i,o):
    a=q[max(0,i-1)];b=q[min(len(q)-1,i+1)];t=(b-a)/np.linalg.norm(b-a); return q[i][0]-t[1]*o,q[i][1]+t[0]*o,math.atan2(t[0],t[1])
roadD={n:(w,q) for n,w,q in rd}
def along(nm,i0,i1,sd,pf=(1,1,1,2,2,3),back=3.0,gp=(2.,3.5,6.),chance=1.):
    w,q=roadD[nm]; i=i0
    while i<min(i1,len(q)-4):
        bw=float(rng.choice([8,9,10,11.5])); fl=int(rng.choice(pf)); bw=max(bw,10) if fl>1 else bw; d=float(rng.choice([9,10,11])); c=int(i+bw/2)
        if c>=len(q)-2: break
        x,z,_=off(q,c,sd*(w/2+back+d/2)); nx,nz=q[c][0]-x,q[c][1]-z
        if rng.random()<chance and free(x,z,bw*.5) and samp(road,x,z)>d/2+1.2: bld(x,z,bw,d,math.atan2(nx,nz),'predio' if fl>1 else 'casa',fl); i+=int(bw+float(rng.choice(gp)))
        else: i+=5
# ---- Santo Amaro (interior)
bld(-60,-40,13,26,0,'igreja',1); bld(58,20,20,16,-PI/2,'galpao',1)
for sd in(-1,1): along('serra',14,250,sd,(1,1,2,2,3)); along('serra2',12,180,sd,(1,1,1,1,2),4.)
bld(118,-62,22,17,-.28+PI,'posto',1)
# ---- Barra Funda (porto leste)
for x,z,w,d,r in((548,176,24,20,-PI/2),(588,96,24,18,-PI/2),(588,30,22,18,-PI/2),(540,-52,24,20,PI/2)): 
    if free(x,z,9): bld(x,z,w,d,r,'galpao',1)
for sd in(-1,1): along('porto',10,300,sd,(1,1,2,2,3)); along('cais',10,150,sd,(1,1,2,2),3.4)
# ---- Base Aérea 14
for i,x in enumerate((-486,-392,-346)): bld(x,-466,26,30,PI,'hangar',1)
bld(-250,-470,8,8,PI,'controle',1)
for x in(-452,-410,-346,-316): bld(x,-404,12,24 if x>-400 else 24,0,'quartel',1)
bld(-236,-398,18,14,0,'galpao',1); bld(-204,-404,12,22,0,'quartel',1)
for x,z,r in((-222,-452,.2),(-208,-466,.1),(-222,-470,.3),(-420,-466,PI/2)):
    if free(x,z,4): bld(x,z,6,9,r,'tenda',1)
# ---- Cruz Alta, Boa Vista, serraria, farol, sítios isolados
for sd in(-1,1): along('cruz',50,190,sd,(1,1,1,2),5.,(6.,11.,16.)); along('oeste',200,390,sd,(1,1,1,1,2),5.,(7.,12.,18.))
for x,z,w,d,r in((-430,-110,14,20,.2),(-505,-20,14,20,-.3),(70,-262,13,18,.4),(18,-184,13,18,-.2)): 
    if free(x,z,9): bld(x,z,w,d,r,'celeiro',1)
bld(302,-452,20,30,PI/2,'serraria',1); bld(352,-420,16,24,-PI/2,'serraria',1); bld(292,-416,10,9,PI/2,'casa',1); bld(350,-462,11,10,-PI/2,'casa',1)
bld(560,552,9,9,-PI/2,'farol',1); bld(536,566,9,9.5,2.6,'casa',1)
for x,z,r in((300,60,.4),(210,190,2.),(-330,240,1.),(-600,-200,1.2),(420,-180,-.8),(-20,-560,.3),(80,330,.2)): bld(x,z,8,7,r,'casa',1)
# ---- bunkers: poço escavado; casca de concreto e aterro vêm do houses.py
def bunker(x,z,rot):
    y0=flat(x,z,17,23,rot,14.); F=3.7; c,s=math.cos(rot),math.sin(rot); q=win(x,z,34,N); u=(X[q]-x)*c-(Z[q]-z)*s; v=(X[q]-x)*s+(Z[q]-z)*c
    room=(np.abs(u)<8.1)&(v>-10.2)&(v<8.2); tr=(np.abs(u)<2.8)&(v>=8.0)&(v<19.6); H[q][room]=y0-F-.5; k=np.clip((v-9.5)/9.5,0,1); H[q][tr]=(y0-F*(1-k)-.55)[tr]
    B.append(dict(id=len(B),x=x,z=z,y=round(y0-F,3),rot=rot,w=14.,d=18.,style='bunker',fl=1,F=F,seed=int(rng.integers(1e6)))); occupy(x+4*s,z+4*c,15); return dict(x=x,z=z,y=y0,rot=rot)
BK=[bunker(*b) for b in BUNK]
gy,gx=np.gradient(H,1.5); slope=np.hypot(gx,gy); P=[]; U=rng.uniform
def hy(x,z): return float(samp(H,x,z))
def put(n,x,z,ry=0.,s=1.,dy=0.,r=None,rx=0.,y=None):
    P.append([n,round(float(x),2),round((hy(x,z) if y is None else y)+dy,3),round(float(z),2),round(float(ry),3),round(float(s),3),round(float(rx),3)])
    if r: occupy(x,z,r)
wires=[]
for nm,step,sd in(('av',30,1),('orla',32,-1),('r2',36,1),('serra',30,1),('leste',38,1),('porto',32,-1),('litoral',40,-1),('oeste',40,1),('base',38,-1),('cruz',38,1),('serraria',42,1)):
    w,q=roadD[nm]; pr=None
    for i in range(12,len(q)-6,step):
        x,z,a=off(q,i,sd*(w/2+1.9))
        if samp(road,x,z)<.6: pr=None; continue
        put('pole',x,z,a+PI/2,r=.6)
        if pr: wires.append([pr[0],pr[1],round(float(x),2),round(float(z),2)])
        pr=(round(float(x),2),round(float(z),2))
    if nm in('av','orla','serra','porto'):
        for i in range(26,len(q)-6,step):
            x,z,a=off(q,i,-sd*(w/2+1.5))
            if samp(road,x,z)>.6: put('lamp',x,z,a,1.25,r=.6)
CAR=['hatch','hatch','sedan','sedan','pickup','van','car']
def car(x,z,a,o=0.,kind=None): cn=kind or str(rng.choice(CAR)); put(cn,x,z,a+(0 if cn=='car' else PI/2)+(U(-.09,.09) if abs(o)>1.6 else U(-1.2,1.2))+(PI if rng.random()<.5 else 0),r=2.6)
for nm,n in(('av',17),('orla',14),('r1',3),('r2',14),('r3',3),('norte',6),('serra',12),('serra2',6),('porto',13),('cais',8),('leste',9),('litoral',12),('base',9),('oeste',6),('cruz',6),('serraria',9),('patio',7)):
    w,q=roadD[nm]
    for i in rng.choice(np.arange(8,len(q)-8),n,False):
        o=rng.choice([-1,1])*(w/2-1.25) if rng.random()<.75 else U(-1.5,1.5); x,z,a=off(q,i,o)
        if free(x,z,2.6): car(x,z,a,o,'van' if nm=='patio' and rng.random()<.5 else None)
MIL=['milcrate','milcrate_b','barrel_a','crate_b','generator','ammo_box']
def block(nm,at,n=9): # barreira militar
    w,q=roadD[nm]; ck=int(np.argmin(np.hypot(q[:,0]-at[0],q[:,1]-at[1])))
    for k in range(-4,5): x,z,a=off(q,ck+(k%2)*3,k*1.75); put('barrier_a' if k%3 else 'barrier_b',x,z,a+U(-.15,.15),r=.8)
    for k in range(n): x,z,a=off(q,min(len(q)-2,ck+int(U(4,16))),rng.choice([-1,1])*U(4.6,8)); put(str(rng.choice(MIL)),x,z,U(0,6),r=.8)
    for k in range(7): x,z,a=off(q,min(len(q)-2,ck+8+k*2),5.8); put('fence_10',x,z,a+PI/2)
block('r2',(-270,250)); block('base',(-250,-350)); block('serraria',(326,-600)); block('leste',(400,28)); block('litoral',(300,470))
# cerca da base
def fence(pts,gate):
    q=dens(pts,.5); d=0
    for i in range(0,len(q)-4,4):
        x,z=q[i]; b=q[i+3]-q[i]
        if any(math.hypot(x-a,z-c)<r for a,c,r in gate) or rng.random()<.035: continue
        put('fence_10',x,z,math.atan2(-b[1],b[0]),rx=U(-.03,.03) if rng.random()<.8 else U(-.25,.25))
fence([(-580,-540),(-580,-385),(-172,-385)],[(-275,-385,7)]); fence([(-172,-385),(-160,-540),(-580,-540)],[(-160,-430,5)])
for x,z in((-574,-392),(-178,-392),(-168,-532),(-574,-532),(-290,-392)): put('barrier_b',x,z,U(0,3)); put('milcrate',x+2,z,U(0,3))
for k in range(46): x=U(-560,-185); z=U(-488,-392); n=str(rng.choice(MIL+['tyre','barrier_a','barrel_b'])); samp(road,x,z)>1 and free(x,z,.8) and put(n,x,z,U(0,6),r=.8)
# cais e serraria
for k in range(30):
    x=U(530,585); z=U(-60,190)
    if samp(road,x,z)>1 and free(x,z,1.) and samp(DC,x,z)>14: put(str(rng.choice(['crate_a','crate_b','barrel_a','barrel_b','milcrate_b','tyre','cardboard'])),x,z,U(0,6),U(1,1.4),r=.9)
for cx,cz in((318,-470),(338,-440),(330,-396),(306,-430),(300,-476)):
    for k in range(9): put('log',cx+U(-.1,.1),cz+(k%4)*.42,U(-.04,.04),1.5,(k//4)*.40)
# lixo e mobiliário urbano na frente dos prédios
for b in B:
    c,s=math.cos(b['rot']),math.sin(b['rot'])
    def L(u,v): return b['x']+u*c+v*s,b['z']-u*s+v*c
    if b['style'] in('casa','predio'):
        for k in range(int(rng.integers(3,7))):
            sd=rng.choice([-1,1]); u=U(-b['w']/2+.6,b['w']/2-.6); v=b['d']/2+U(.5,1.4)
            if abs(u)<1.3: continue
            x,z=L(u,v); n=str(rng.choice(['trashbag','trashbag','cardboard','tyre','crate_a','crate_b','barrel_b','trashcan','plastic_chair','bench','lpg','utility_box','cardboard']))
            if free(x,z,-3): put(n,x,z,b['rot']+U(-.4,.4)+(U(0,6) if n in('trashbag','cardboard','tyre') else 0))
for k in range(8): put('bench',-22+U(-12,12),66+U(-3,-1),U(-.2,.2),1.2)
for k in range(8): put('bench',OX-22+U(-12,12),OZ+66+U(-3,-1),U(-.2,.2),1.2); put('bench',-60+U(-14,14),-21+U(-1.5,.5),U(-.2,.2),1.2)
# cercas: quintais (tábuas) e estrada (mourões)
for b in B:
    if b['style']!='casa' : continue
    c,s=math.cos(b['rot']),math.sin(b['rot']); L=lambda u,v:(b['x']+u*c+v*s,b['z']-u*s+v*c); hw=b['w']/2+.5; hd=b['d']/2
    for k in range(4):
        for sd in(-1,1):
            if rng.random()<.2: continue
            x,z=L(sd*hw,-hd-1.2-k*2.4); 
            if samp(road,x,z)>1 and free(x,z,-3.4): put('fence_wood',x,z,b['rot']+math.pi/2+U(-.03,.03),rx=U(-.05,.05))
for nm in('r2','sitio','morro','oeste','cruz','leste','serraria','farol'):
    w,q=roadD[nm]
    for i in range(20 if nm!='r2' else 62,len(q)-6,3):
        for sd in(-1,1):
            if (i//24+(sd>0))%3==0 or rng.random()<.1: continue
            x,z,a=off(q,i,sd*(w/2+2.6))
            if free(x,z,.2) and samp(road,x,z)>1.4: put('fence_rail',x,z,a+PI/2)
# píer
px,pz=OX+30.,float(coast(OX+30.))-8; PIER=dict(x=px,z=pz,n=9,step=3.3,y=1.55)
for x,z,n,ry in((px-4,pz-6,'lifebuoy',.3),(px+3.5,pz-8,'crate_b',1),(px+5,pz-9,'barrel_a',0),(px-6,pz-7,'crate_a',.5)): put(n,x,z,ry)
for k in range(8): x=U(-560,470); put('boat_wreck' if k<4 else 'buoy',x,float(coast(x))-U(3,9),U(0,6),r=2,rx=U(-.2,.2))
for k in range(5): z=U(-420,240); put('boat_wreck' if k<3 else 'buoy',float(coastE(z))-U(3,9),z,U(0,6),r=2,rx=U(-.2,.2))
put('tower',-440,167,0,r=4); put('watertower',OX+96,OZ-24,.4,r=4); put('watertower',14,30,.1,r=4); put('watertower',-262,-404,.2,r=4)
print('construído',round(time.time()-T0,1),'s',len(B),'prédios')
# ---- marcos inspirados nas referências: cata-vento, cemitério, vigias e sacos de areia
put('catavento',-86,344,.6,r=2); put('catavento',-452,-96,2.1,r=2)
for i in range(7):
    for j in range(5):
        x,z=62+i*2.6+U(-.2,.2),-196+j*3.4+U(-.2,.2)
        if rng.random()<.86 and free(x,z,1.) and samp(road,x,z)>2: put('cruz',x,z,U(-.12,.12),U(.85,1.15),r=1,rx=U(-.10,.10))
for x,z,a in((-556,-402,0),(-196,-402,0),(-196,-522,PI),(-556,-522,PI),(330,-500,0)):
    if samp(road,x,z)>3 and free(x,z,2.5): put('vigia',x,z,a,r=3)
for x,z,a in((-284,-380,0),(-266,-380,0),(-289,-376,PI/2),(-261,-376,PI/2),(-420,-430,.3),(-417,-430,.1),(-330,-452,1.2),(-238,-470,.4)):
    if samp(road,x,z)>.4: put('sacos',x,z,a+U(-.1,.1),r=1.4)
# ---- vegetação
T=[]; TREE={'fir':2.2,'isl1':3.0,'isl2':3.0,'small':2.0}
def tryt(n,x,z,smin,smax,r=None,y=None):
    if abs(x)>HS-6 or abs(z)>HS-6: return False
    if samp(road,x,z)<1.7 or not free(x,z,(r or TREE.get(n,.5))*.62): return False
    s=U(smin,smax); T.append([n,round(float(x),2),round((hy(x,z) if y is None else y)-.05,3),round(float(z),2),round(U(0,6.28),2),round(s,3),(round(U(.6,1.),2) if n=='small' and rng.random()<.62 else round(U(.3,.8),2) if n=='isl1' and rng.random()<.2 else 0)]); return True
nf_=fbm(14,4,5); core=np.zeros((N,N))
for nm,x,z,a,b in LUG:
    if a: core=np.maximum(core,1-ss(1.0,1.55,np.sqrt(((X-x)/a)**2+((Z-z)/b)**2)+.12*nf_))
forest=ss(-.42,.12,nf_+.55*ss(-250,-420,Z)+.45*ss(-470,-640,X)-.25*np.exp(-(((X+160)/170)**2+((Z-210)/90)**2)))*ss(26,70,DC)*(1-core)
mx=np.array([.62,.10,.14,.14]); cnt=0
gru=fbm(11,3,77); xy=rng.uniform(-HS+8,HS-8,(110000,2)); f=samp(forest,xy[:,0],xy[:,1]); gr_=samp(gru,xy[:,0],xy[:,1]); ok=(f*(1.0+.5*gr_)>rng.random(len(f)))&(samp(DC,xy[:,0],xy[:,1])>18)&(samp(slope,xy[:,0],xy[:,1])<.95)
for x,z in xy[ok]:
    if math.hypot(x+440,z-167)<15: continue
    fo_=float(samp(forest,x,z)); borda=1-abs(fo_-.45)/.45; pf=np.clip(.82-.50*max(borda,0)+.25*float(samp(gru,x,z)),.2,.93) # conífera em grupos por dentro, folhosa clara na borda
    if tryt('fir' if rng.random()<pf else str(rng.choice(['isl1','isl2','small'],p=[.42,.30,.28])),x,z,.72,1.5): occupy(x,z,1.35); cnt+=1
    if cnt>=12500: break
for nm,x0,z0,a,b in LUG: # arborização dos povoados
    for i in range(int(a*b/260)): x=x0+U(-1,1)*a; z=z0+U(-1,1)*b; tryt(str(rng.choice(['fir','small','isl1','small'])),x,z,.65,1.05) if samp(DC,x,z)>14 else 0
for i in range(120): x=U(-560,480); tryt('fir' if rng.random()<.5 else 'isl2',x,coast(x)-U(16,46),.75,1.2)
xy=rng.uniform(-HS+8,HS-8,(15000,2)); f=samp(forest,xy[:,0],xy[:,1]); ok=(samp(DC,xy[:,0],xy[:,1])>18)&(rng.random(len(f))<.22+.7*f)
for x,z in xy[ok]: tryt(str(rng.choice(['bush_a','bush_b','plant_a','shrub','fern'],p=[.24,.24,.2,.12,.2])),x,z,.7,1.4,.6)
for x0,z0,a,nl,cp in((-150,352,.35,16,40),(-120,300,.35,12,34),(-505,-128,1.3,14,36)): # lavoura abandonada em fileiras
    for i in range(nl):
        for k in range(cp):
            u=(i-nl/2)*2.0; v=(k-cp/2)*.95+U(-.2,.2); x=x0+u*math.cos(a)+v*math.sin(a); z=z0-u*math.sin(a)+v*math.cos(a)
            if rng.random()<.72 and samp(road,x,z)>3 and free(x,z,.3): T.append(['shrub' if rng.random()<.7 else 'plant_a',round(x,2),round(hy(x,z)-.05,3),round(z,2),round(U(0,6.28),2),round(U(.45,.8),3),0])
for b in BK: # disfarce do aterro
    c,s=math.cos(b['rot']),math.sin(b['rot'])
    for k in range(34):
        u,v=U(-9.5,9.5),U(-11.5,17)
        if abs(u)<2.6 and v>7: continue
        x,z=b['x']+u*c+v*s,b['z']-u*s+v*c; T.append([str(rng.choice(['bush_a','bush_b','plant_a','shrub'])),round(x,2),round(b['y']+.05,3),round(z,2),round(U(0,6),2),round(U(.7,1.4),3),0])
xy=rng.uniform(-HS+8,HS-8,(2600,2)); 
for x,z in xy:
    if (samp(slope,x,z)>.42 or -14<samp(DC,x,z)<8 or samp(forest,x,z)>.8 and rng.random()<.12) and samp(road,x,z)>2.5 and free(x,z,1): put(str(rng.choice(['rock_big','boulder']+[f'rock_set_{k}' for k in range(6)])),x,z,U(0,6),U(.6,1.9),-.25)
for i in range(300):
    x,z=U(-700,560),U(-700,560)
    if samp(forest,x,z)>.4 and samp(road,x,z)>2 and free(x,z,1): put(str(rng.choice(['log','stump'])),x,z,U(0,6),U(.8,1.3),-.03)
# ---- controle: R terra, G areia, B rocha, A asfalto; 2048
M=2048; x2=np.linspace(-HS,HS,M); X2,Z2=np.meshgrid(x2,x2); s2=lambda A:samp(A,X2,Z2); n=fbm(80,4,9,M); nf=fbm(256,3,10,M); Rr=np.full((M,M),99.)
for nm,w,q in rd:
    if nm in TRILHA: continue
    for x,z in q: s=win(x,z,w/2+8,M); Rr[s]=np.minimum(Rr[s],np.hypot(X2[s]-x,Z2[s]-z)-w/2)
rr=s2(road); d2=s2(DC); sl=s2(slope); fo=s2(forest); A=1-ss(-.45,.25,Rr+.35*nf); trail=1-ss(-.6,1.6,rr+.7*n); town=np.zeros((M,M))
for nm,x,z,a,b in LUG:
    if a: town=np.maximum(town,1-ss(.75,1.1,np.sqrt(((X2-x)/a)**2+((Z2-z)/b)**2)))
town*=ss(30,46,d2); dirt=np.clip(np.maximum(trail,town*ss(-.35,.55,n+.18)*.95),0,1); dirt=np.maximum(dirt,(1-ss(.3,3.2,Rr+n))*.8); dirt=np.maximum(dirt,fo*ss(-.1,.8,n)*.6)
def bw(b,m): c,s=math.cos(b['rot']),math.sin(b['rot']); q=win(b['x'],b['z'],math.hypot(b['w'],b['d'])/2+m,M); u=(X2[q]-b['x'])*c-(Z2[q]-b['z'])*s; v=(X2[q]-b['x'])*s+(Z2[q]-b['z'])*c; return q,np.maximum(np.abs(u)-b['w']/2,np.abs(v)-b['d']/2)
for b in B: q,e=bw(b,6); dirt[q]=np.maximum(dirt[q],1-ss(.4,2.4,e+.6*n[q])) if b['style']!='bunker' else dirt[q]
sand=ss(44,26,d2+5*n); rock=ss(.55,.95,sl+.15*n)
Image.fromarray((np.clip(np.stack([dirt,sand,rock,A],2),0,1)*255).astype(np.uint8),'RGBA').save(O+'ctrl.png')
gr=(1-ss(.35,.75,dirt))*(1-ss(.2,.6,sand))*(1-ss(.3,.7,rock))*(1-ss(.0,.3,A))*(.55+.45*ss(-.6,.4,n))
for b in B:
    q,e=bw(b,14); gr[q]=np.where(e<(.7 if b['style']!='bunker' else 1.5),0,gr[q])
    if b['style']=='bunker': c,s=math.cos(b['rot']),math.sin(b['rot']); u=(X2[q]-b['x'])*c-(Z2[q]-b['z'])*s; v=(X2[q]-b['x'])*s+(Z2[q]-b['z'])*c; gr[q]=np.where((np.abs(u)<4)&(v>0)&(v<20.5),0,gr[q])
dry=np.clip(.5+.5*fbm(28,3,21,M)+.5*sand-.35*fo,0,1); Image.fromarray((np.clip(np.stack([gr,dry,fo],2),0,1)*255).astype(np.uint8)).save(O+'grass.png')
H.astype('<f4').tofile(O+'height.bin')
json.dump(dict(size=S,n=N,buildings=B,props=P,trees=T,wires=wires,pier=PIER,walk=CALC,places=[[a,b,c] for a,b,c,_,_ in LUG],bunkers=BK,roads=[[n_,w,np.round(q[::4],2).tolist()] for n_,w,q in rd]),open(O+'world.json','w'),separators=(',',':'))
# cordilheira de fundo: malha polar 900-3200 m (só ao norte/leste/oeste)
na,nr=220,34; A_=np.linspace(math.radians(128),math.radians(332),na); Rr_=np.linspace(0,1,nr); ph=np.random.default_rng(5); K=1024; base=fbm(7,8,77,K); rid=1-np.abs(fbm(6,8,78,K)); V=np.zeros((nr,na,3),np.float32)
def sm(F,u,v): i=(np.mod(u,1)*(K-1)).astype(int); j=(np.mod(v,1)*(K-1)).astype(int); return F[j,i]
aa,rr_=np.meshgrid(A_,Rr_); rad=840+rr_*2300; xx,zz=np.cos(aa)*rad,np.sin(aa)*rad; u,v=xx/6000+.5,zz/6000+.5; env=np.sin(np.clip(rr_*1.25,0,1)*math.pi)**.8; ed=ss(math.radians(128),math.radians(158),aa)*ss(math.radians(332),math.radians(296),aa); hh=(120+540*np.clip(sm(rid,u,v),0,1.4)**2.2*(.6+.5*sm(base,u,v)))*env*ed-14
V[...,0]=xx;V[...,1]=hh;V[...,2]=zz; np.concatenate([np.array([nr,na],'<f4'),V.astype('<f4').ravel()]).tofile(O+'mount.bin')
# ---- mapa de papel (M) + conferência
K=2048; k=K/S; hs=s2(H); gy2,gx2=np.gradient(hs,.75); shd=np.clip(1+(gx2-gy2)*.35,.72,1.18)[...,None]; pap=np.where((d2<0)[...,None],np.array([150,172,172])-np.clip(-d2,0,60)[...,None]*.4,np.array([214,206,176])*(1-.0)); pap=np.where((fo*(d2>0))[...,None]>.35,pap*.5+np.array([150,166,112])*.5,pap)
ct=np.abs((hs/5+.5)%1-.5)*5/np.maximum(np.hypot(gx2,gy2),.02); pap=np.where(((ct<.55)&(d2>4))[...,None],pap*.86,pap)*np.where((d2>0)[...,None],shd,1); im=Image.fromarray(np.clip(pap,0,255).astype('u1')); dr=ImageDraw.Draw(im); W2=lambda x,z:((x+HS)*k,(z+HS)*k)
for ps in(0,1):
    for nm,w,q in rd: dr.line([W2(*p) for p in q[::3]]+[W2(*q[-1])],fill=((92,78,60),(240,228,196) if nm not in TRILHA else (196,176,138))[ps],width=max(2,int(w*k*(1.0 if w>20 else 1.25))+(4 if ps==0 else 0)),joint='curve')
for b in B:
    if b['style']=='bunker': continue
    c,s=math.cos(b['rot']),math.sin(b['rot']); dr.polygon([W2(b['x']+u*b['w']/2*c+v*b['d']/2*s,b['z']-u*b['w']/2*s+v*b['d']/2*c) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))],fill=(84,70,60))
F_=lambda z_:ImageFont.truetype(next(p for p in [R+'/game/a/font/'+f for f in os.listdir(R+'/game/a/font')] if 'emi' in p and p.endswith('.ttf')),z_)
for nm,x,z,a,b in LUG:
    f=F_(40 if a>140 else 32); u,v=W2(x,z-b-16); l=dr.textlength(nm,font=f); dr.text((u-l/2,v-24),nm,font=f,fill=(52,42,34),stroke_width=4,stroke_fill=(226,218,190))
im=im.filter(ImageFilter.GaussianBlur(.6)); im.save(O+'mapa.png'); c2=im.resize((1024,1024),Image.LANCZOS); dr=ImageDraw.Draw(c2)
for t in T:
    if t[0] in TREE: x,y=(t[1]+HS)*2/3,(t[3]+HS)*2/3; dr.point([x,y],fill=(40,90,30))
for b in BK: x,y=(b['x']+HS)*2/3,(b['z']+HS)*2/3; dr.ellipse([x-6,y-6,x+6,y+6],outline=(200,20,20),width=3)
c2.save(R+'/shots/map.png'); from collections import Counter; print('predios',Counter(b['style'] for b in B),'props',len(P),'arvores',sum(t[0] in TREE for t in T),'arbustos',sum(t[0] not in TREE for t in T),'h',H.min().round(1),H.max().round(1),round(time.time()-T0,1),'s')
