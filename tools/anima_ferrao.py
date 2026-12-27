"""anima_ferrao.py ENTRADA.glb SAIDA.glb : esqueleto do segundo monstro + movimentos.
Base: passo em trípode do besouro (Animal Animator, CC-BY) e cauda do escorpião (anthonyvanoo, CC-BY); as seis patas são resolvidas por cinemática inversa, com pé preso no chão.
Medidas internas em unidades do modelo original (3,99 de altura); a saída sai na escala do arquivo de entrada."""
import sys,json,struct,os
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gltf_mov import Mov
FPS=30; D='src_assets/dl/aranha/'
ent,sai=sys.argv[1:3]; b=open(ent,'rb').read(); n0=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n0]); BIN=b[28+n0:]
ALT=max(J['accessors'][p['attributes']['POSITION']]['max'][1] for m in J['meshes'] for p in m['primitives'])-min(J['accessors'][p['attributes']['POSITION']]['min'][1] for m in J['meshes'] for p in m['primitives']); E=ALT/3.992
no={x['name']:i for i,x in enumerate(J['nodes']) if 'name' in x}; pai={}
for i,x in enumerate(J['nodes']):
    for c in x.get('children',[]): pai[c]=i
osso=[J['nodes'][i]['name'] for i in J['skins'][0]['joints']]; PA={o:(J['nodes'][pai[no[o]]]['name'] if no[o] in pai and J['nodes'][pai[no[o]]].get('name') in osso else None) for o in osso}
prof=lambda o:0 if o is None else 1+prof(PA[o])
osso.sort(key=prof)
R0={}
for o in osso: R0[o]=np.array(J['nodes'][no[o]].get('translation',[0,0,0]))/E+(R0[PA[o]] if PA[o] else 0)
PONTA={}   # ponta do pé: ponto mais baixo da canela (x,z) no chão
for l,s in(('l',1),('r',-1)):
    for p,(x,z) in {'p1':(.867,.86),'p2':(1.055,-.368),'p3':(.767,-1.362)}.items(): PONTA[p+'_'+l]=np.array([s*x,.012,z])
PES=list(PONTA)
def rod(v):
    v=np.asarray(v,float); a=np.linalg.norm(v,axis=-1); k=v/(a[...,None]+1e-12); x,y,z=np.moveaxis(k,-1,0); c,s=np.cos(a),np.sin(a); t=1-c
    return np.stack([t*x*x+c,t*x*y-s*z,t*x*z+s*y,t*x*y+s*z,t*y*y+c,t*y*z-s*x,t*x*z-s*y,t*y*z+s*x,t*z*z+c],-1).reshape(a.shape+(3,3))
def G(x=0,y=0,z=0,n=None):
    v=np.stack(np.broadcast_arrays(*[np.asarray(k,float) for k in(x,y,z)]),-1); return np.radians(v if v.ndim>1 else np.repeat(v[None],n,0))
def m2q(R):
    q=np.zeros((len(R),4)); 
    for i,m in enumerate(R):
        t=np.array([m[0,0]-m[1,1]-m[2,2],m[1,1]-m[0,0]-m[2,2],m[2,2]-m[0,0]-m[1,1],np.trace(m)]); k=t.argmax(); r=np.sqrt(max(1+t[k],1e-9)); 
        if k==3: v=[m[2,1]-m[1,2],m[0,2]-m[2,0],m[1,0]-m[0,1],r*r]
        else: a,c=(k+1)%3,(k+2)%3; v=[0]*4; v[k]=r*r; v[a]=m[a,k]+m[k,a]; v[c]=m[c,k]+m[k,c]; v[3]=m[c,a]-m[a,c]
        q[i]=np.array(v)/(2*r); 
        if i and q[i]@q[i-1]<0: q[i]*=-1
    return q/np.linalg.norm(q,axis=1,keepdims=True)
sv=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1)); un=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def chave(T,*k):   # curva suave por pontos (tempo, valor), com tangente contínua (Catmull-Rom monótona)
    t=np.array([a for a,_ in k],float); v=np.array([b for _,b in k],float); d=np.diff(v)/np.diff(t); m=np.zeros(len(t)); 
    for i in range(1,len(t)-1): m[i]=0 if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i])
    i=np.clip(np.searchsorted(t,T,'right')-1,0,len(t)-2); h=t[i+1]-t[i]; u=np.clip((T-t[i])/h,0,1); return (2*u**3-3*u**2+1)*v[i]+(u**3-2*u**2+u)*h*m[i]+(-2*u**3+3*u**2)*v[i+1]+(u**3-u**2)*h*m[i+1]
CAU=['cauda_%02d'%i for i in range(1,16)]+['ferrao']; S=np.linspace(0,1,16)
# ---------- cauda do escorpião: ativação de cada junta no tempo ----------
import hashlib,pickle
CD='shots/ferrao/cache'; os.makedirs(CD,exist_ok=True)
def guarda(f):
    def g(*a):
        k=CD+'/'+f.__name__+hashlib.md5(repr([x if not isinstance(x,np.ndarray) else x.tobytes() for x in a]).encode()).hexdigest()+'.pkl'
        if os.path.exists(k): return pickle.load(open(k,'rb'))
        r=f(*a); pickle.dump(r,open(k,'wb')); return r
    return g
ESC=Mov(D+'escorpiao/scene.gltf'); ec=lambda n:next(x for x in ESC.nome if x.startswith(n)); JE=['tailBase','tailSeg1','tailSeg2','tailSeg3','tailSeg4','tailSeg5','Stringer_0']
@guarda
def cauda_esc(clipe,T):
    I=ESC.pose('Idle',[0]); g=ESC.pose(clipe,T); B=g[ec('body_')][1]@np.linalg.inv(I[ec('body_')][1]); r=[]
    for o in JE:
        m=np.linalg.inv(B)@g[ec(o)][1]@np.linalg.inv(I[ec(o)][1]); U,_,V=np.linalg.svd(m); m=U@V; r.append(np.unwrap(np.arctan2(m[:,2,1],m[:,1,1])))
    corpo=np.degrees(np.arctan2(B[:,2,1],B[:,1,1])),g[ec('body_')][0]-I[ec('body_')][0]
    r=np.degrees(np.array(r)).T; return np.stack([np.interp(S,np.linspace(0,1,7),x) for x in r]),corpo      # [n,16] graus de inclinação
# ---------- passo do besouro: fase de cada pata e desenho da passada ----------
@guarda
def passo_besouro(clipe,per):
    M=Mov(D+'besouro/scene.gltf'); ac=lambda n:next(x for x in M.nome if x.startswith(n)); N=240; g=M.pose(clipe,np.arange(N)*per/N); R={}
    for a,p in(('pro','p1'),('meso','p2'),('meta','p3')):
        for l in 'LR':
            q=g[ac(f'{a}_pretarsus.{l}')][0]*1000; y,z=q[:,1],q[:,2]; ar=y>y.min()+.12*np.ptp(y); i0=next(i for i in range(N) if ar[i] and not ar[i-1]); k=int(ar.sum()); idx=(i0+np.arange(k))%N; w=np.linspace(0,1,24); u=np.interp(w,np.linspace(0,1,k),z[idx]); u=(u-u[0])/(u[-1]-u[0]); v=np.interp(w,np.linspace(0,1,k),y[idx]-y.min()); v=v/v.max(); v-= v[0]*(1-w)+v[-1]*w; v/=v.max(); R[p+'_'+l.lower()]=(i0/N,k/N,u,v)
    return R
aviso={}; FALTA={}; CALA=False
def resolve(nome,T,ct,cR,add,cau,pe,incl=None,sup=None):
    """ct: deslocamento do corpo [n,3]; cR: giro do quadril (vetor em rad); add: giros extras por osso; cau: giros da cauda [n,16,3]; pe: ponta de cada pé [n,3]; incl: inclinação da canela"""
    n=len(T); Rg={'raiz':np.repeat(np.eye(3)[None],n,0)}; Pg={'raiz':np.zeros((n,3))}; perna={o for o in osso if o[0]=='p' and o[1] in '123' and o[2]=='_'}
    for o in osso:
        if o in Rg or o in perna: continue
        p=PA[o]
        if o=='quadril': Rg[o]=rod(cR); Pg[o]=R0[o]+ct; continue
        Pg[o]=Pg[p]+np.einsum('nij,j->ni',Rg[p],R0[o]-R0[p]); Rg[o]=Rg['abdome_3']@rod(cau[:,CAU.index(o)]) if o in CAU else (Rg[p]@rod(add[o]) if o in add else Rg[p])
    pior=0
    for q in PES:
        p,l=q.split('_'); o1,o2,o3,o4=[f'{p}_{i}_{l}' for i in(1,2,3,4)]; Rp=Rg[PA[o1]]; A=Pg[PA[o1]]+np.einsum('nij,j->ni',Rp,R0[o1]-R0[PA[o1]]); F=pe[q]
        loc=np.einsum('nji,nj->ni',Rp,F-A); d0=PONTA[q]-R0[o1]; yaw=np.arctan2(loc[:,0],loc[:,2])-np.arctan2(d0[0],d0[2]); yaw=(yaw+np.pi)%(2*np.pi)-np.pi; Ry=rod(np.stack([0*yaw,yaw,0*yaw],-1)); R1=Rp@Ry
        R4=(sup[q] if sup else np.eye(3))@Ry@(rod(incl[q]) if incl and q in incl else np.eye(3)); K=F-np.einsum('nij,j->ni',R4,PONTA[q]-R0[o4]); P2=A+np.einsum('nij,j->ni',R1,R0[o2]-R0[o1])
        a,c=np.linalg.norm(R0[o3]-R0[o2]),np.linalg.norm(R0[o4]-R0[o3]); d=K-P2; L=np.linalg.norm(d,axis=1); ex=L/(a+c); FALTA[q]=(d/L[:,None]*np.maximum(L-.95*(a+c),0)[:,None]); (ex.max()>1 and not CALA and print('   estica',nome,q,'quadros',np.where(ex>1)[0].tolist()[:40],round(float(ex.max()),2))); pior=max(pior,(L/(a+c)).max()); Lc=np.clip(L,abs(a-c)*1.02,(a+c)*.997); d=un(d)
        dr=un(R0[o4]-R0[o2]); pr=(R0[o3]-R0[o2])-((R0[o3]-R0[o2])@dr)*dr; po=np.einsum('nij,j->ni',R1,pr); po=un(po-(po*d).sum(1,keepdims=True)*d); x=(a*a-c*c+Lc**2)/(2*Lc); h=np.sqrt(np.maximum(a*a-x*x,0)); P3=P2+d*x[:,None]+po*h[:,None]; P4=P2+d*Lc[:,None]
        nr=un(np.cross(dr,pr)); nn=un(np.cross(d,po)); fr=lambda e,k:np.stack([e,k,np.cross(e,k)],-1); R2=fr(un(P3-P2),nn)@fr(un(R0[o3]-R0[o2]),nr).T; R3=fr(un(P4-P3),nn)@fr(un(R0[o4]-R0[o3]),nr).T
        for o,r,pp in((o1,R1,A),(o2,R2,P2),(o3,R3,P3),(o4,R4,P4)): Rg[o]=r; Pg[o]=pp
    aviso[nome]=round(float(pior),3); return Rg,Pg
def mola(cau,laco,freq=(7.,2.6),am=.55,ac=None):   # atraso e balanço da cauda: cada junta segue o alvo como mola, mais mole na ponta
    n=len(cau); f=np.linspace(*freq,16)[None,:,None][0]; w=2*np.pi*f; k=6; h=1/FPS/k; x=cau[0].copy(); v=np.zeros_like(x); out=np.zeros_like(cau); 
    for volta in range(5 if laco else 1):
        for i in range(n):
            a=cau[i]; b=cau[(i+1)%n] if laco else cau[min(i+1,n-1)]; out[i]=x
            for s in range(k): al=a+(b-a)*(s+1)/k; v+=h*(w*w*(al-x)-2*am*w*v+(ac[i][None]*S[:,None] if ac is not None else 0)); x=x+h*v
    return out
GRITO=json.load(open('escultor/ferrao/grito.json'))['ossos']
def boca(k,add,tr=0,T=0):   # abre a cabeça (0..1); presas e palpos junto
    for i,(o,e,g,at) in enumerate(GRITO): e=np.array(e,float); e/=np.linalg.norm(e); kk=k+tr*(.028*np.sin(T*61+i)+.018*np.sin(T*97+i*2)); add[o]=add.get(o,0)+np.radians(g)*kk[:,None]*e
def vivo(T,per,add,f=1.,cab=1.):   # o que nunca para: respiração, palpos tateando, bracinhos se mexendo; tudo fecha no laço 'per'
    w=2*np.pi*T/per; n=len(T); s=np.sin; r=max(1,round(per/2.6)); q=max(2,round(per/1.1)); t=max(3,round(per/.75))
    def soma(o,v): add[o]=add.get(o,0)+v
    soma('torax',G(1.1*f*s(r*w),0,0)); soma('abdome_2',G(-1.3*f*s(r*w-.6),0,0))
    soma('pescoco',G(cab*(1.5*s(r*w-.9)+1.2*s(q*w)),cab*4*s(w+.4),0)); soma('cabeca',G(cab*2.2*s(q*w+1),cab*(5*s(w)+2*s(2*w+1)),cab*3*s(w+2)))
    for k,l in((1,'l'),(-1,'r')):
        a=1.3*(k<0); soma('palpo_1_'+l,G(5*s(q*w+a),k*6*s(t*w+a),0)); soma('palpo_2_'+l,G(7*s(q*w+a-.7),0,k*4*s(t*w+a))); soma('palpo_3_'+l,G(10*s(t*w+a-1.2),0,0))
        soma('presa_'+l,G(2*s(r*w+a),k*3*s(q*w+a*.5),0)); soma('presa_ponta_'+l,G(5*s(q*w-.5+a),0,0))
        for i,(b,fa) in enumerate((('braco_1_',0),('braco_3_',1.9))): soma(b+l,G(9*f*s(q*w+fa+a),0,k*(4+4*s(r*w+fa+a)))); soma(b.replace('1','2').replace('3','4')+l,G(-10*f+10*f*s(q*w+fa+a-1),0,k*4*s(t*w+fa)))
CL={}
LENTO={'parado':1.2,'ferroada':1.15,'bote':1.15,'grito':1.2,'dano':1.25,'morte':1.3}   # 4 m de altura: gesto mais pesado
def grava(nome,T,ct,cR,add,cau,pe,incl=None,laco=False,vel=(0,0,0),sup=None):
    T=T*LENTO.get(nome,1.); CL[nome]=dict(T=T,ct=ct,R=resolve(nome,T,ct,cR,add,cau,pe,incl,sup),laco=laco,vel=vel,pe=pe)
tempo=lambda d:np.arange(int(round(d*FPS))+1)/FPS
parados=lambda n:{q:np.repeat(PONTA[q][None],n,0) for q in PES}
FASE={'andar':passo_besouro('02_Walk_Tripod',.5),'correr':passo_besouro('03_Run_Tripod',.25)}
def loco(nome,dur,v,alt,base,centro={},baixa=0.,bob=.035,inc=0,cauda=(0,0),lado=6,rola=1.6,boca_k=0.):
    T=tempo(dur); T=np.arange(round(dur*FPS)+1)*dur/round(dur*FPS); n=len(T); f=T/dur; F=FASE[base]; pe={}; incl={}; vx,vz,w=v; O=np.array([0,0,-.125])
    for q in PES:
        f0,fs,u,vv=F[q]; c=PONTA[q]+np.array([0,0,centro.get(q[:2],0)]); x=(f-f0)%1.; ar=x<fs; ts=(1-fs)*dur; k=np.where(ar,0,(x-fs)/(1-fs)); g=np.where(ar,np.interp(x/fs,np.linspace(0,1,24),u)-.5,.5-k)   # +.5 na frente, -.5 atrás
        an=-0+g*w*ts; r=c-O; pe[q]=np.stack([O[0]+r[0]*np.cos(an)+r[2]*np.sin(an)+g*vx*ts,c[1]+np.where(ar,alt*np.interp(x/fs,np.linspace(0,1,24),vv),0),O[2]-r[0]*np.sin(an)+r[2]*np.cos(an)+g*vz*ts],-1)
        incl[q]=G(np.where(ar,np.sin(np.clip(x/fs,0,1)*np.pi)*16*np.sign(vz+1e-6),0)-g*10*np.sign(vz) if vz else np.where(ar,np.sin(np.clip(x/fs,0,1)*np.pi)*6,0),0,0)
    td=(F['p1_l'][0]+F['p1_l'][1])%1; h=4*np.pi*(f-td-.05); g1=2*np.pi*(f-td); ct=np.stack([.02*np.sin(g1),-baixa-bob*np.cos(h),.02*np.sin(h+.8)],-1); cR=G(inc+1.3*np.sin(h+.5),1.8*np.sin(g1),rola*np.sin(g1+.3)+(-6*np.sign(w) if w else 0)*0)
    add={}; vivo(T,dur,add,.4,.25); nn=n
    add['torax']=add['torax']+G(0,-2.4*np.sin(g1-.3)+(9*np.sign(w) if w else 0),-1.2*np.sin(g1)); add['pescoco']=add['pescoco']+G(-inc*.5-1.2*np.sin(h+.2),(8*np.sign(w) if w else 0)+0*f,0); add['cabeca']=add['cabeca']+G(-inc*.5,(12*np.sign(w) if w else 0)+1.5*np.sin(g1),0)
    for i,o in enumerate(('abdome_1','abdome_2','abdome_3')): add[o]=add.get(o,0)+G(1.0*np.sin(h-.5-i*.4),1.8*np.sin(g1-.6-i*.5)*(i>0),0)
    for l in 'lr':
        for o in('braco_1_','braco_3_'): add[o+l]=add[o+l]+G(inc*1.2+6*np.sin(h+(l=='l')),0,0)
    if boca_k: boca(boca_k+0*f,add,.6,np.round(T/dur*8)/8*0+T*0)
    al=np.stack([(cauda[0]*(1-S)+cauda[1]*S)[None]+3.5*np.sin(h[:,None]-1.2-2.2*S)*(.3+S),lado*np.sin(g1[:,None]-1.-2.4*S)*(.25+S),.5*lado*np.sin(g1[:,None]-1.2-2.4*S)*S],-1); grava(nome,T,ct,cR,add,np.radians(al),pe,incl,True,v)
# ---------- parado ----------
T=tempo(6.); n=len(T); w=2*np.pi*T/6; add={}; vivo(T,6.,add); ci,_=cauda_esc('Idle',T*2.633/6); al=np.zeros((n,16,3)); al[:,:,0]=ci*1.1+4*np.sin(2*w[:,None]-2*S)*S; al[:,:,1]=9*np.sin(w[:,None]-1.6*S)*(.2+S); al[:,:,2]=5*np.sin(2*w[:,None]-2*S+1)*S*S
ct=np.stack([.030*np.sin(w),-.018+.018*np.sin(2*w+.3),.016*np.sin(w+1)],-1); grava('parado',T,ct,G(.8*np.sin(2*w),1.1*np.sin(w),1.0*np.sin(w+.3)),add,np.radians(al),parados(n),laco=True)
loco('andar',1.08,(0,1.12,0),.27,'andar',bob=.03,cauda=(0,0))
loco('correr',.44,(0,4.9,0),.34,'correr',{'p1':-.16,'p2':-.02,'p3':.10},.20,.055,6,(-16,-46),6,2.2,.16)
loco('re',1.2,(0,-.8,0),.24,'andar',bob=.025,cauda=(-5,6))
loco('virar_esq',1.08,(0,0,.9),.26,'andar',bob=.025); loco('virar_dir',1.08,(0,0,-.9),.26,'andar',bob=.025)
loco('lado_esq',1.08,(.75,0,0),.26,'andar',bob=.025); loco('lado_dir',1.08,(-.75,0,0),.26,'andar',bob=.025)
# ---------- golpes ----------
def ferroada():
    """tempo de cada junta vem do escorpião (0 a 1,17 s, um golpe), esticado para dar aviso antes; a pose final é a nossa, mirando o peito de uma pessoa a 1,6 m"""
    dur=2.2; T=tempo(dur); n=len(T); tf=chave(T,(0,0),(.55,.50),(.80,.60),(1.02,.92),(1.16,.99),(1.5,1.20),(2.2,1.55)); A,(cp,cd)=cauda_esc('Area Attack',tf); A*=chave(T,(0,1),(1.5,1),(2.0,0),(2.2,0))[:,None]
    ap=np.array([np.interp(x,[0,.55,.8,2.2],[0,1,1,1]) for x in T]); arma=chave(T,(0,0),(.5,1),(.78,1.08),(.98,0),(2.2,0)); K=[]
    for j in range(16): t0=.76+.10*S[j]; K.append(chave(T,(0,0),(t0,0),(t0+.17,1.0),(t0+.30,.97),(t0+.62,.30),(2.1,0),(2.2,0)))
    K=np.array(K).T; ref=A-A.min(1,keepdims=True); 
    armar=np.interp(S,[0,.35,.7,1],[-14,-44,-46,-14]); golpe=np.interp(S,[0,.2,.45,.7,.85,1],GOLPE); al=np.zeros((n,16,3)); al[:,:,0]=arma[:,None]*armar+K*golpe+.06*(ref-ref[0])*(K*0+1)*arma[:,None]; al[:,:,1]=K*np.interp(S,[0,.5,1],[0,6,LADO])+arma[:,None]*np.interp(S,[0,1],[0,-10])
    lan=chave(T,(0,0),(.5,-.75),(.78,-.85),(.96,1),(1.14,1),(1.65,.15),(2.2,0)); ct=np.stack([0*T,chave(T,(0,0),(.5,-.22),(.78,-.26),(.96,-.02),(1.05,-.10),(1.65,-.04),(2.2,0)),lan*.46],-1); cR=G(chave(T,(0,0),(.55,-7),(.78,-8),(.97,9),(1.14,8),(1.7,1),(2.2,0)),0,0)
    add={}; vivo(T,2.2,add,.5,.3); add['cabeca']=add['cabeca']+G(chave(T,(0,0),(.55,9),(.8,10),(.98,20),(1.2,18),(1.8,0),(2.2,0)),0,0); add['pescoco']=add['pescoco']+G(chave(T,(0,0),(.55,3),(.8,4),(.98,14),(1.2,12),(1.8,0),(2.2,0)),0,0); add['torax']=add['torax']+G(chave(T,(0,0),(.55,-3),(.97,5),(1.8,0),(2.2,0)),0,0); boca(chave(T,(0,0),(.6,.10),(.9,.42),(1.2,.30),(1.8,0),(2.2,0)),add,.5*sv((T-.6)/.2)*sv((1.7-T)/.3),T)
    for i,o in enumerate(('abdome_1','abdome_2','abdome_3')): add[o]=add.get(o,0)+G(arma*(-3,-6,-9)[i]+chave(T,(0,0),(.8,0),(.97,1),(1.2,.92),(1.9,0),(2.2,0))*BARR[i],0,0)
    pe=parados(n); 
    for q,t0 in(('p1_l',.76),('p1_r',.80)):   # as da frente avançam meio passo e voltam
        s=sv((T-t0)/.17)-sv((T-t0-.80)/.30); h=np.sin(np.clip((T-t0)/.17,0,1)*np.pi)+.8*np.sin(np.clip((T-t0-.80)/.30,0,1)*np.pi); pe[q]=pe[q]+np.stack([0*T,.20*h,.34*s],-1)
    return T,ct,cR,add,np.radians(al),pe
GOLPE=[20,46,40,14,-12,-26]; LADO=10; BARR=(8,20,24)
def ajusta():   # procura a pose de impacto que põe a ponta do ferrão no alvo
    global GOLPE,LADO; alvo=np.array([0,1.30,3.05]); R=rod(G(9,0,0,1))[0]; p0=R0['quadril']+np.array([0,-.02,.46]); q='quadril'
    for i,o in enumerate(('abdome_1','abdome_2','abdome_3','cauda_01')):
        p0=p0+R@(R0[o]-R0[q]); q=o
        if i<3: R=R@rod(G(BARR[i],0,0,1))[0]
    base=np.vstack([[R0[o] for o in CAU],[-.396,2.59,1.253]]); D=np.diff(base,axis=0)
    def erro(x):
        s=np.interp(S,[0,.2,.45,.7,.85,1],x[:6]); ya=np.interp(S,[0,.5,1],[0,6,x[6]]); p=p0; Q=rod(np.radians(np.stack([s,ya,0*s],-1)))
        for i in range(16): p=p+R@Q[i]@D[i]
        u=R@Q[15]@un(D[15]); dob=np.abs(np.diff(np.concatenate([[0],s]))); return ((p-alvo)**2).sum()*4+1.2*((u-un(np.array([0,-.75,1])))**2).sum()+.01*(np.maximum(dob-13,0)**2).sum()+2e-5*(dob**2).sum(),p
    x=np.array(GOLPE+[LADO],float); e,_=erro(x); rng=np.random.default_rng(1); sg=12.
    for i in range(4000):
        y=x+rng.normal(size=7)*sg*(rng.random(7)<.5); y=np.clip(y,-70,100); f,_=erro(y); 
        if f<e: x,e=y,f
        sg=max(.5,sg*.9988)
    GOLPE=x[:6].tolist(); LADO=float(x[6]); print('impacto: ponta em',erro(x)[1].round(2),'juntas',x.round(0),'erro',round(e,3))
ajusta(); T,ct,cR,add,cau,pe=ferroada(); grava('ferroada',T,ct,cR,add,mola(cau,False,(14.,6.5),.62),pe)
def bote():   # morde: encolhe, salta para a frente com a boca aberta e fecha as presas
    T=tempo(1.6); n=len(T); add={}; vivo(T,1.6,add,.5,.3); ct=np.stack([0*T,chave(T,(0,0),(.4,-.28),(.5,-.30),(.64,.02),(.78,-.42),(1.2,-.03),(1.6,0)),chave(T,(0,0),(.4,-.30),(.5,-.33),(.66,.58),(.86,.54),(1.3,.05),(1.6,0))],-1); cR=G(chave(T,(0,0),(.45,-9),(.62,-4),(.74,17),(.9,13),(1.6,0)),0,chave(T,(0,0),(.7,0),(.8,4),(.92,-4),(1.05,3),(1.3,0),(1.6,0)))
    add['pescoco']=add['pescoco']+G(chave(T,(0,0),(.45,-10),(.6,-12),(.74,9),(.95,5),(1.6,0)),0,0); add['cabeca']=add['cabeca']+G(chave(T,(0,0),(.45,-12),(.6,-14),(.74,4),(.95,2),(1.6,0)),chave(T,(0,0),(.7,0),(.8,9),(.92,-9),(1.05,6),(1.3,0),(1.6,0)),0); boca(chave(T,(0,0),(.42,.25),(.6,1.0),(.66,1.0),(.75,-.06),(1.0,-.04),(1.6,0)),add,.4,T)
    al=np.zeros((n,16,3)); al[:,:,0]=chave(T,(0,0),(.40,1.3),(.72,1.1),(1.1,.3),(1.6,0))[:,None]*np.interp(S,[0,.5,1],[-10,-16,-22]); pe=parados(n)
    for q,t0 in(('p1_l',.50),('p1_r',.53)): s=sv((T-t0)/.17)-sv((T-t0-.52)/.28); h=np.sin(np.clip((T-t0)/.17,0,1)*np.pi)+.7*np.sin(np.clip((T-t0-.52)/.28,0,1)*np.pi); pe[q]=pe[q]+np.stack([0*T,.26*h,.46*s],-1)
    grava('bote',T,ct,cR,add,mola(np.radians(al),False,(9,3.6),.5),pe)
bote()
def grito():   # ergue a frente, levanta duas patas, abre a cabeça e treme; a cauda sobe e abre para não encostar na presa
    T=tempo(3.4); n=len(T); add={}; vivo(T,3.4,add,.5,.2); s=chave(T,(0,0),(.4,-.15),(.8,1),(2.4,1),(3.1,0),(3.4,0)); tr=sv((T-.75)/.15)*sv((2.4-T)/.25); vib=tr*np.sin(T*2*np.pi*13)
    ct=np.stack([.012*vib,.16*s,-.22*s],-1); cR=G(-15*s+.5*vib,2.5*tr*np.sin(T*5),.5*tr*np.sin(T*2*np.pi*11)); add['torax']=add['torax']+G(-7*s,0,0); add['pescoco']=add['pescoco']+G(4*s+1.0*vib,0,0); add['cabeca']=add['cabeca']+G(10*s+1.2*vib,7*tr*np.sin(T*4.2),3*tr*np.sin(T*2*np.pi*9)); boca(chave(T,(0,0),(.4,-.035),(.78,1.08),(.95,1),(2.4,1),(2.95,0),(3.4,0)),add,tr,T)
    for l,k in(('l',1),('r',-1)):
        for o in('braco_1_','braco_3_'): add[o+l]=add[o+l]+G(-34*s+3*vib,0,k*24*s)
    al=np.zeros((n,16,3)); al[:,:,0]=s[:,None]*np.interp(S,[0,.4,.8,1],[-8,-20,-34,-40]); al[:,:,1]=tr[:,None]*7*np.sin(T[:,None]*9-2.5*S)*S; pe=parados(n); incl={}
    for q,k,at in(('p1_l',1,0),('p1_r',-1,.09)): h=chave(T,(0,0),(.42+at,0),(.85+at,1),(2.35+at,1),(2.75+at,0),(3.4,0)); pe[q]=pe[q]+np.stack([k*.16*h,(.95+.05*np.sin(T*7+at*9))*h,.42*h],-1); incl[q]=G(-34*h,0,0)
    grava('grito',T,ct,cR,add,mola(np.radians(al),False,(9,3.6),.5),pe,incl)
grito()
def dano():
    T=tempo(.9); n=len(T); add={}; vivo(T,.9,add,.4,.2); s=chave(T,(0,0),(.09,1),(.2,.75),(.55,.1),(.9,0)); ct=np.stack([-.10*s,-.14*s,-.24*s],-1); cR=G(-7*s,-9*s,7*s); add['cabeca']=add['cabeca']+G(-16*s,-20*s,10*s); add['pescoco']=add['pescoco']+G(-8*s,-10*s,0); boca(.45*s,add,.6*s,T); al=np.zeros((n,16,3)); al[:,:,0]=-16*s[:,None]*S; al[:,:,1]=20*s[:,None]*S; pe=parados(n)
    grava('dano',T,ct,cR,add,mola(np.radians(al),False,(8,3.4),.42),pe)
dano()
def morte():   # do escorpião: ergue, perde a força, cai de lado e a cauda desaba por último
    T=tempo(3.2); n=len(T); add={}; f=sv((1.6-T)/1.0); vivo(T,3.2,add,.5,.3); 
    for o in add: add[o]=add[o]*f[:,None]
    y=chave(T,(0,0),(.35,.14),(.55,.10),(.95,CAI),(1.05,CAI+.05),(1.18,CAI),(3.2,CAI)); ct=np.stack([chave(T,(0,0),(.5,0),(1.,.16),(3.2,.18)),y,chave(T,(0,0),(.35,-.10),(1.,-.16),(3.2,-.18))],-1); cR=G(chave(T,(0,0),(.35,-13),(.95,3),(1.1,1),(3.2,2)),0,chave(T,(0,0),(.45,0),(.98,-11),(1.12,-8),(3.2,-9)))
    c=chave(T,(0,0),(.4,0),(1.15,1),(1.4,.93),(3.2,1)); add['pescoco']=add['pescoco']+G(-8*chave(T,(0,0),(.35,1),(.8,0),(3.2,0))+3*c,10*c,0); add['cabeca']=add['cabeca']+G(-14*chave(T,(0,0),(.35,1),(.8,0),(3.2,0))-4*c,12*c,8*c); boca(chave(T,(0,0),(.35,.8),(.9,.5),(1.3,.18),(2.2,.24),(3.2,.22)),add,f,T)
    add['abdome_2']=add['abdome_2']+G(MORT[1]*c,0,0); add['abdome_3']=add.get('abdome_3',0)+G(MORT[2]*c,0,0); add['abdome_1']=add.get('abdome_1',0)+G(MORT[0]*c,0,0)
    for l,k in(('l',1),('r',-1)):
        for o in('braco_1_','braco_3_'): add[o+l]=add[o+l]+G(76*c,0,k*26*c); add[o.replace('1','2').replace('3','4')+l]=add[o.replace('1','2').replace('3','4')+l]+G(24*c,0,k*10*c)
    al=np.zeros((n,16,3)); q=chave(T,(0,0),(.35,-.10),(.75,.0),(1.55,1),(1.70,.95),(1.9,1),(3.2,1)); al[:,:,0]=q[:,None]*MOLE; al[:,:,1]=q[:,None]*np.interp(S,[0,.5,1],[0,5,9]); pe=parados(n)
    for q_ in PES:
        k=1 if q_[-1]=='l' else -1; t0={'p1':.55,'p2':.50,'p3':.62}[q_[:2]]+(.06 if k<0 else 0); s=sv((T-t0)/.42); h=np.sin(np.clip((T-t0)/.42,0,1)*np.pi); fora={'p1':(.22,.06),"p2":(.30,-.04),"p3":(.26,-.12)}[q_[:2]]; pe[q_]=pe[q_]+np.stack([k*fora[0]*s,.05*h,fora[1]*s],-1)
    grava('morte',T,ct,cR,add,mola(np.radians(al),False,(9,5),.75),pe)
CAI=-.80
MORT=(-10,-26,-40)
def tomba():   # deita a cauda: desce em curva até o chão e segue rente
    b=np.vstack([[R0[o] for o in CAU],[-.396,2.59,1.253]]); d=np.diff(b,axis=0); fi=np.degrees(np.unwrap(np.arctan2(d[:,1],d[:,2]))); c=np.linalg.norm(d[:,1:],axis=1); R=rod(G(2,0,0,1))[0]; p0=R0['quadril']+np.array([0,CAI,0]); ant='quadril'
    for k,o in enumerate(('abdome_1','abdome_2','abdome_3','cauda_01')):
        p0=p0+R@(R0[o]-R0[ant]); ant=o
        if k<3: R=R@rod(G(MORT[k],0,0,1))[0]
    y=p0[1]; r=[]; a=165.
    for i in range(16):
        q=(y-.30)/max(c[i:].sum(),.1); al=180+np.degrees(np.arcsin(np.clip(q*1.7,0,.95))) if y>.34 else 180.; a+=np.clip(al-a,-24,24); r.append(fi[i]-a-2-sum(MORT)); y+=c[i]*np.sin(np.radians(a))
    return np.array(r)
MOLE=tomba(); print('cauda morta',MOLE.round())
morte()

def salto(nome,dist,H,abre_boca):   # agacha, estica, voa com as patas recolhidas, estende para o chão, amortece
    g=9.81/E; ta=.50; te=.13; tv=2*np.sqrt(2*H/g); t1=ta+te; t2=t1+tv; dur=round(t2+.95,2); T=tempo(dur); n=len(T); add={}; vivo(T,T[-1],add,.4,.2); sobe=.30; w=np.clip((T-t1)/tv,0,1)
    v0=g*tv/2; y=np.where(T<ta,chave(T,(0,0),(ta-.08,-.52),(ta,-.55),(ta+.01,-.55)),np.where(T<t1,-.55+(sobe+.55)*np.clip((T-ta)/te,0,1)**1.6,np.where(T<t2,sobe+v0*(T-t1)-.5*g*(T-t1)**2-(sobe-.05)*w**3,chave(T,(t2,.05),(t2+.13,-.55),(t2+.24,-.50),(t2+.55,.05),(t2+.72,-.02),(t2+.95,0)))))
    rec=-.20 if dist else 0; z=np.where(T<ta,chave(T,(0,0),(ta-.06,rec),(ta,rec)),np.where(T<t1,rec+(.34*bool(dist)-rec)*np.clip((T-ta)/te,0,1)**1.4,np.where(T<t2,.34*bool(dist)+(dist-.34*bool(dist)-.12*bool(dist))*w,chave(T,(t2,dist-.12*bool(dist)),(t2+.15,dist+.14*bool(dist)),(t2+.6,dist),(t2+.95,dist)))))
    ct=np.stack([0*T,y,z],-1); k=1. if dist else .45; pit=chave(T,(0,0),(ta-.05,-7*k),(t1,-24*k),(t1+tv*.45,-6*k),(t2,13*k),(t2+.13,9*k),(t2+.6,-1),(dur,0)); cR=G(pit,0,0); ar=sv((T-t1+.02)/.10)*sv((t2-T)/.17); pe={}; incl={}
    for q in PES:
        l=1 if q[-1]=='l' else -1; p=q[:2]; en={'p1':(-.10,.42,-.10),'p2':(-.14,.38,-.12),'p3':(-.10,.30,-.34 if dist else -.05)}[p]; at=({'p1':-.05,'p2':-.06,'p3':-.05} if dist else {'p1':0,'p2':.012,'p3':.03})[p]*(1 if l>0 else 1.2)
        chao0=PONTA[q]+np.array([0,0,0])[None]*T[:,None]; chao1=PONTA[q]+np.array([l*.07,0,dist]); R=rod(cR); voo=ct+R0['quadril']+np.einsum('nij,j->ni',R,PONTA[q]+np.array([l*en[0],en[1],en[2]])-R0['quadril'])
        s0=sv((T-t1-at)/(.09 if dist else .13))[:,None]; s1=sv((T-t2+(.15 if dist else .26))/(.15 if dist else .24))[:,None]; volta=sv((T-t2-.45-at*3)/.22); base=chao1-np.outer(volta,[l*.07,0,0]); base[:,1]+=.09*np.sin(np.clip((T-t2-.45-at*3)/.22,0,1)*np.pi)
        a=chao0*(1-s0)+voo*s0; pe[q]=a*(1-s1)+base*s1; pe[q][:,1]=np.maximum(pe[q][:,1],.012+.14*(s0*(1-s1))[:,0]); incl[q]=G(26*(s0*(1-s1))[:,0]*(1 if p=='p3' else -.6),0,0)
    comp=chave(T,(0,0),(ta,1),(t1,-.8),(t1+tv*.5,-.2),(t2,-.4),(t2+.14,1.2),(t2+.6,-.1),(dur,0)); add['pescoco']=add['pescoco']+G(-6*comp-.4*pit,0,0); add['cabeca']=add['cabeca']+G(-5*comp-.4*pit,0,0); add['abdome_1']=add.get('abdome_1',0)+G(3*comp,0,0); add['abdome_2']=add.get('abdome_2',0)+G(5*comp,0,0); add['abdome_3']=add.get('abdome_3',0)+G(6*comp,0,0)
    for l in 'lr':
        for o in('braco_1_','braco_3_'): add[o+l]=add[o+l]+G(-22*comp+28*ar,0,(1 if l=='l' else -1)*22*ar)
    boca(abre_boca*sv((T-ta)/.2)*sv((t2+.15-T)/.15)+0*T,add,.4*ar,T); al=np.zeros((n,16,3)); al[:,:,0]=chave(T,(0,0),(ta,-1),(t1+.05,-1.6),(t1+tv*.55,-.2),(t2+.05,-.25),(t2+.4,.15),(dur,0))[:,None]*np.interp(S,[0,.4,.8,1],[5,15,24,26])
    grava(nome,T,ct,cR,add,mola(np.radians(al),False,(9,3.4),.5),pe,incl); CL[nome]['desloca']=dist*E
salto('pular',0,1.75,.35); salto('saltar',7.6,1.45,.95)
# ---------- escalar a casa da fazenda do mapa (perfil medido no modelo; parede a 4,2 m) ----------
def escalar():
    PF=np.array([[-6,0],[4.2,0],[4.2,5.55],[3.66,6.05],[3.65,6.13],[7.35,8.26],[8.6,8.26]])/E; seg=np.linalg.norm(np.diff(PF,axis=0),axis=1); ac=np.r_[0,seg.cumsum()]; ang=np.degrees(np.unwrap(np.arctan2(np.diff(PF[:,1]),np.diff(PF[:,0]))))
    P=lambda s:np.stack([np.interp(s,ac,PF[:,0]),np.interp(s,ac,PF[:,1])],-1); s0=ac[1]-4.2/E; fino=np.arange(0,ac[-1],.02); af=ang[np.clip(np.searchsorted(ac,fino,'right')-1,0,len(ang)-1)]; ker=np.exp(-.5*(np.arange(-40,41)*.02/.24)**2); ker/=ker.sum(); am=np.convolve(np.pad(af,40,'edge'),ker,'valid'); A=lambda s:np.interp(s,fino,am)   # inclinação suavizada
    fimS=ac[4]+2.25/E; ST=.98; tc=.98; fs=.42; anda_d=(fimS-s0); vmax=ST/((1-fs)*tc); ta=.5; Tt=anda_d/vmax+ta; TG=2.6; dur=Tt+.35+TG; T=tempo(dur); n=len(T)
    v=vmax*sv(T/ta)*sv((Tt-T)/ta); sg=np.r_[0,np.cumsum((v[1:]+v[:-1])/2/FPS)]; sg=s0+sg*(anda_d/sg[-1]); F=FASE['andar']; ritmo=np.where(T<Tt,np.maximum(.55*sv(T/.15)*sv((Tt+.25-T)/.2),v/vmax),0*T)/tc; f=np.r_[0,np.cumsum((ritmo[1:]+ritmo[:-1])/2/FPS)]
    off={q:PONTA[q][2]+(-.10 if q[1]=='1' else .10 if q[1]=='3' else 0) for q in PES}; pe={}; sup={}; tt=np.linspace(0,T[-1],6000); ft=np.interp(tt,T,f); st=np.interp(tt,T,sg); som=[]
    for q in PES:
        f0,fr,u,vv=F[q]; f0-=(fs-fr)/2; fr=fs; k24=np.linspace(0,1,24); u=.55*sv(k24)+.45*k24; vv=np.sin(np.pi*k24)**.8; c=np.floor(f-f0); x=(f-f0)-c; ar=x<fr; meio=lambda k:np.interp(np.interp(np.clip(f0+k+(1+fr)/2,0,f[-1]),ft,tt),tt,st)+off[q]; gr_=lambda z:np.where((z>ac[2])&(z<ac[3]),np.where(z<(ac[2]+ac[3])/2,ac[2]-.05,ac[4]+.05),z); a,b_=meio(c-1),meio(c); a=np.where(c-1+f0+(1+fr)/2<=0,s0+off[q],a); a,b_=gr_(a),gr_(b_); w=np.where(ar,np.interp(x/fr,np.linspace(0,1,24),u),1.); s=a+(b_-a)*w; h=np.where(ar,np.interp(x/fr,np.linspace(0,1,24),vv),0)*.34*np.clip(np.abs(b_-a)/.4,0,1); th=np.radians(A(s)); p=P(s); N=np.stack([-np.sin(th),np.cos(th)],-1); p=p+N*(h+.012)[:,None]; pe[q]=np.stack([np.full(n,PONTA[q][0]*1.04),p[:,1],p[:,0]],-1); sup[q]=rod(G(-A(s),0,0)); som.append(ar)
    ff=np.stack([P(sg+d) for d in(.86,-.05,-.55,-1.26)]); ap=ff.mean(0); d=ff[0]-ff[-1]; an=np.degrees(np.unwrap(np.arctan2(d[:,1],d[:,0]))); lad=np.stack([-np.sin(np.radians(an)),np.cos(np.radians(an))],-1); meio_=((P(np.linspace(sg-1.1,sg+.75,15))-ff[-1][None])*lad[None]).sum(-1).max(0); base=((ap-ff[-1])*lad).sum(-1); alt=1.17+np.maximum(0,meio_-base)*.30
    suav=lambda y,sd:np.convolve(np.pad(y,30,'edge'),(lambda k:k/k.sum())(np.exp(-.5*(np.arange(-30,31)/FPS/sd)**2)),'valid')
    an=suav(an,.13); alt=suav(alt,.13); cx=suav(ap[:,0],.10); cy=suav(ap[:,1],.10); lad=np.stack([-np.sin(np.radians(an)),np.cos(np.radians(an))],-1); par=np.clip(v/vmax,0,1); h=4*np.pi*f; C=np.stack([cx,cy],-1)+lad*(alt+.03*np.cos(h)*par)[:,None]+.12*np.stack([np.cos(np.radians(an)),np.sin(np.radians(an))],-1)
    gr=chave(T,(0,0),(Tt+.1,0),(Tt+.55,1),(Tt+2.0,1),(Tt+2.7,0),(dur,0)); tr=sv((T-Tt-.5)/.15)*sv((Tt+2.05-T)/.25); vib=tr*np.sin(T*2*np.pi*13); C=C+lad*(.10*gr)[:,None]
    pp=P(np.linspace(0,ac[-1],3000)); dd=np.linalg.norm(pp[None]-C[:,None],axis=-1).min(1); print('escalar: folga do corpo mínima %.2f no quadro %d'%(dd.min(),dd.argmin()))
    ct=np.stack([.03*np.sin(2*np.pi*f)*par+.012*vib,C[:,1]-R0['quadril'][1],C[:,0]-0],-1); ct[:,2]-=R0['quadril'][2]*1.; R=rod(G(-an-10*gr,0,0))@rod(G(0,2.2*np.sin(2*np.pi*f)*par+2*tr*np.sin(T*5),2.0*np.sin(2*np.pi*f+.4)*par)); add={}; vivo(T,T[-1],add,.5,.35)
    # vetor de giro a partir da matriz
    aa=np.arccos(np.clip((np.trace(R,axis1=1,axis2=2)-1)/2,-1,1)); eix=np.stack([R[:,2,1]-R[:,1,2],R[:,0,2]-R[:,2,0],R[:,1,0]-R[:,0,1]],-1); cR=eix/(2*np.sin(aa)[:,None]+1e-9)*aa[:,None]
    dobra=suav(A(sg+1.1)-an,.12); tras=suav(an-A(sg-1.3),.12); add['pescoco']=add['pescoco']+G(np.clip(-.30*dobra,-22,18)+vib,0,0); add['cabeca']=add['cabeca']+G(np.clip(-.25*dobra,-20,16)+6*gr+1.2*vib,7*tr*np.sin(T*4.2),3*tr*np.sin(T*50)); add['torax']=add['torax']+G(-6*gr+np.clip(-.12*dobra,-8,8),2*np.sin(2*np.pi*f)*par,0)
    boca(chave(T,(0,0),(Tt+.15,0),(Tt+.5,1.08),(Tt+.7,1),(Tt+2.0,1),(Tt+2.6,0),(dur,0)),add,tr,T)
    al=np.zeros((n,16,3)); al[:,:,0]=(np.clip(-.10*an,-10,0)[:,None]+gr[:,None]*-9)*np.interp(S,[0,.5,1],[1,2,2.8])+par[:,None]*4*np.sin(h[:,None]-2.2*S); al[:,:,1]=par[:,None]*7*np.sin(2*np.pi*f[:,None]-1-2.4*S)*(.2+S)+tr[:,None]*7*np.sin(T[:,None]*9-2.5*S)*S
    global CALA; CALA=True; cq=mola(np.radians(al),False,(8,3.),.5)   # aproxima o corpo das patas que não alcançam, sem encostar a barriga
    for _ in range(40):
        resolve('escalar',T,ct,cR,add,cq,pe,None,sup); f1=sum(FALTA.values()); nq=sum((np.abs(v).sum(1)>0).astype(float) for v in FALTA.values()); mv=(f1/np.maximum(nq,1)[:,None])
        if np.abs(mv).max()<.004: break
        ct=ct+.9*np.stack([suav(mv[:,k],.05) for k in range(3)],-1); q2=(ct+R0['quadril'])[:,[2,1]]; dv=q2[:,None]-pp[None]; dl=np.linalg.norm(dv,axis=-1); im=dl.argmin(1); dm=dl[np.arange(n),im]; emp=np.maximum(.74-dm,0)[:,None]*dv[np.arange(n),im]/dm[:,None]; ct[:,1]+=emp[:,1]; ct[:,2]+=emp[:,0]
    CALA=False; print('escalar: ajuste em',_+1,'voltas, folga %.2f, tranco máx %.3f'%(dm.min(),np.abs(np.diff(ct,2,axis=0)).max()))
    grava('escalar',T,ct,cR,add,mola(np.radians(al),False,(8,3.),.5),pe,None,sup=sup)
escalar()
# ---------- grava no arquivo ----------
extra=bytearray(); J['animations']=[]; base=len(BIN)+(-len(BIN)%4)
def poe(v,tipo):
    v=np.asarray(v,'<f4'); o=base+len(extra); extra.extend(v.tobytes()); J['bufferViews'].append({'buffer':0,'byteOffset':o,'byteLength':v.nbytes}); a={'bufferView':len(J['bufferViews'])-1,'componentType':5126,'count':len(v),'type':tipo}
    if tipo=='SCALAR': a['min']=[float(v.min())]; a['max']=[float(v.max())]
    J['accessors'].append(a); return len(J['accessors'])-1
info={}
for nome,c in CL.items():
    Rg,Pg=c['R']; ti=poe(c['T'],'SCALAR'); an={'name':nome,'channels':[],'samplers':[]}; gir=0
    for o in osso:
        p=PA[o]; L=Rg[o] if p is None else np.einsum('nji,njk->nik',Rg[p],Rg[o]); q=m2q(L); gir=max(gir,np.degrees(2*np.arccos(np.clip(np.abs((q[1:]*q[:-1]).sum(1)),0,1))).max() if len(q)>1 else 0)
        gq=np.degrees(2*np.arccos(np.clip(np.abs((q[1:]*q[:-1]).sum(1)),0,1))); (gq.max()>48 and print('   gira',nome,o,'quadros',np.where(gq>48)[0].tolist(),round(gq.max())))
        an['samplers'].append({'input':ti,'output':poe(q,'VEC4'),'interpolation':'LINEAR'}); an['channels'].append({'sampler':len(an['samplers'])-1,'target':{'node':no[o],'path':'rotation'}})
    an['samplers'].append({'input':ti,'output':poe((R0['quadril']-R0[PA['quadril']]+c['ct'])*E,'VEC3'),'interpolation':'LINEAR'}); an['channels'].append({'sampler':len(an['samplers'])-1,'target':{'node':no['quadril'],'path':'translation'}}); J['animations'].append(an)
    pt=Pg['ferrao']+np.einsum('nij,j->ni',Rg['ferrao'],np.array([-.396,2.59,1.253])-R0['ferrao']); dist=np.linalg.norm(pt-Pg['cabeca'],axis=1).min(); v=c['vel']; info[nome]={'dur':float(c['T'][-1]),'laco':c['laco'],'vel':[v[0]*E,v[1]*E,v[2]],'desloca':c.get('desloca',0)}
    print('%-10s %.2f s  perna esticada até %3.0f%%  maior giro entre quadros %3.0f°  ferrão: mais baixo %.2f m, mais à frente %.2f m, perto da cabeça %.2f m'%(nome,c['T'][-1],aviso[nome]*100,gir,pt[:,1].min()*E,pt[:,2].max()*E,dist*E))
BIN=BIN+b'\0'*(-len(BIN)%4)+bytes(extra); J['buffers'][0]['byteLength']=len(BIN); js=json.dumps(J,separators=(',',':')).encode(); js+=b' '*(-len(js)%4)
open(sai,'wb').write(struct.pack('<III',0x46546c67,2,28+len(js)+len(BIN))+struct.pack('<II',len(js),0x4e4f534a)+js+struct.pack('<II',len(BIN),0x4e4942)+BIN); json.dump(info,open(os.path.splitext(sai)[0]+'.json','w'),indent=1)
