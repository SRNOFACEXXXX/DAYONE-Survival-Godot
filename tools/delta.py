import os,numpy as np
_f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src_assets/delta.npy'); D=np.load(_f) if os.path.exists(_f) else None
def delta(x,z): # quanto o chão subiu em (x,z) quando as ruas foram niveladas
    x,z=np.asarray(x,float),np.asarray(z,float)
    if D is None: return np.zeros_like(x)
    n=len(D); u,v=(x+768)/1.5,(z+768)/1.5; i,j=np.clip(u.astype(int),0,n-2),np.clip(v.astype(int),0,n-2); a,b=u-i,v-j; return (D[j,i]*(1-a)+D[j,i+1]*a)*(1-b)+(D[j+1,i]*(1-a)+D[j+1,i+1]*a)*b
def livre(x,z,L,m=.6): # fora dos prédios que ficaram
    o=np.ones(len(x),bool)
    for X,Z,w,d,a in L: dx,dz=x-X,z-Z; c,s=np.cos(a),np.sin(a); o&=~((np.abs(dx*c-dz*s)<w/2+m)&(np.abs(dx*s+dz*c)<d/2+m))
    return o

def alt(x,z,f): # altura do terreno (f: 'game/w' novo, 'src_assets/w0' original)
    global D; g=D; h=np.fromfile(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..',f,'height.bin'),'<f4').reshape(1025,1025); D=h; r=delta(x,z); D=g; return r
def calcada(x,z,y): # calçada acompanha o chão novo, mantendo só o desnível das lajotas
    return alt(x,z,'game/w')+.128

def encosta(q): # borda interna da calçada entra 7 cm por baixo do meio-fio (tapa a fresta)
    import json
    W=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src_assets/w0/world.json'))); P=q[:,[0,2]].astype(float); best=np.full(len(P),9.); dr=np.zeros_like(P)
    for n,w,r in W['roads']:
        if n not in W['walk']: continue
        r=np.array(r,float)
        for a,b in zip(r[:-1],r[1:]):
            k=np.nonzero((np.abs(P-(a+b)/2)<np.abs(b-a)/2+w/2+1).all(1))[0]
            if not len(k): continue
            e=b-a; t=np.clip(((P[k]-a)@e)/max(e@e,1e-6),0,1); v=a+t[:,None]*e-P[k]; l=np.hypot(*v.T); d=l-w/2; m=np.abs(d-.22)<np.minimum(.12,np.abs(best[k]-.22)); i=k[m]; best[i]=d[m]; dr[i]=v[m]/l[m][:,None]
    i=best<1; q[i,0]+=dr[i,0]*.07; q[i,2]+=dr[i,1]*.07; q[i,1]-=.012; return int(i.sum())
