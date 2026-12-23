"""Acha as entradas de cada construção pela malha: corta a casa na altura do corpo, alaga de fora para dentro com um corpo de 30 cm de raio e anota por onde entrou.
-> src_assets/portas.json {nome:{chao, base, portas:[[u,v,largura,soleira,nx,nz]], dentro m2}} e shots/planta/*.png. uso: python tools/portas.py [nomes]"""
import sys,os,glob,json,numpy as np
from collections import deque
from PIL import Image,ImageDraw
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from massinha import abre
Q=.1; RAIO=.3; DEG=.42
def tris(n):
    j,acc=abre(f'game/a/props/{n}.glb'); T=[]
    for m in j['meshes']:
        for q in m['primitives']: P=acc(q['attributes']['POSITION']); I=acc(q['indices']).astype(int).reshape(-1,3); T.append(P[I])
    return np.concatenate(T)
def alturas(T,a,n): # por célula: lista de alturas de faces viradas para cima (piso) e faixas ocupadas; amostra densa
    e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0]; ar=np.linalg.norm(np.cross(e1,e2),axis=1)/2; k=np.maximum((ar/(Q*Q)*7).astype(int),6); k=np.minimum(k,60000); i=np.repeat(np.arange(len(T)),k); r=np.random.default_rng(1); u,v=r.random(len(i)),r.random(len(i)); f=u+v>1; u[f],v[f]=1-u[f],1-v[f]
    P=T[i,0]+e1[i]*u[:,None]+e2[i]*v[:,None]; C=((P[:,[0,2]]-a)/Q).astype(int).clip(0,np.array(n)-1); return P,C
def planta(n):
    T=tris(n); lo,hi=T.min((0,1)),T.max((0,1)); a=lo[[0,2]]-1.6; N=tuple(((hi[[0,2]]+1.6-a)/Q).astype(int)+1); P,C=alturas(T,a,N); H=.1; NY=int(min(hi[1]-min(lo[1],0),7)/H)+22; y0=min(lo[1],0)-.05
    V=np.zeros(N+(NY,),bool); ky=((P[:,1]-y0)/H).astype(int); m=ky<NY; V[C[m,0],C[m,1],ky[m]]=True
    rr=int(round(RAIO/Q)); D=V.copy() # engorda pelo raio do corpo
    for x in range(-rr,rr+1):
        for z in range(-rr,rr+1):
            if x*x+z*z<=rr*rr+.5 and (x or z): D[max(x,0):N[0]+min(x,0),max(z,0):N[1]+min(z,0)]|=V[max(-x,0):N[0]+min(-x,0),max(-z,0):N[1]+min(-z,0)]
    chao=int((0-y0)/H) # nível do chão em volta (base do modelo=0)
    cs=np.concatenate([np.zeros(N+(1,),int),D.cumsum(2)],2); oc=lambda i,j,k0,k1:cs[i,j,min(k1,NY)]-cs[i,j,min(k0,NY)]
    pe=np.full(N,-1); q=deque()
    def piso(i,j,k): # maior apoio até um degrau acima / 1 m abaixo
        s=np.nonzero(V[i,j,max(k-9,0):k+int(DEG/H)+1])[0]; y=(max(k-9,0)+s[-1]) if len(s) else 0; return max(y,chao)
    for i in range(N[0]): pe[i,0]=pe[i,-1]=chao; q+= [(i,0),(i,N[1]-1)]
    for j in range(N[1]): pe[0,j]=pe[-1,j]=chao; q+= [(0,j),(N[0]-1,j)]
    pai={}
    while q:
        i,j=q.popleft(); k=pe[i,j]
        for x,z in((1,0),(-1,0),(0,1),(0,-1)):
            s,t=i+x,j+z
            if not(0<=s<N[0] and 0<=t<N[1]) or pe[s,t]>=0: continue
            y=piso(s,t,k)
            if y-k>DEG/H or oc(s,t,max(y,k)+int(DEG/H)+1,max(y,k)+18): continue
            pe[s,t]=y; pai[s,t]=(i,j); q.append((s,t))
    # dentro = tem teto e parede em pelo menos 3 dos 4 lados, na altura do peito
    ky=np.maximum(pe,chao); teto=np.zeros(N,bool); par=np.zeros(N+(4,),bool); W=np.zeros(N,bool); base=int(np.median(pe[pe>chao+0])) if (pe>chao).any() else chao
    for i,j in np.argwhere(pe>=0): teto[i,j]=V[i,j,min(pe[i,j]+19,NY):].any()
    fx=V[:,:,chao+9:chao+16].any(2); piso_in=np.median(pe[teto]) if teto.any() else chao; pb=int(piso_in); fx=V[:,:,pb+9:pb+16].any(2)
    par[...,0]=np.maximum.accumulate(fx,0); par[...,1]=np.maximum.accumulate(fx[::-1],0)[::-1]; par[...,2]=np.maximum.accumulate(fx,1); par[...,3]=np.maximum.accumulate(fx[:,::-1],1)[:,::-1]
    ar=int(.5/Q); den=(pe>=0)&teto&(par.sum(2)==4)
    # portas: células de fronteira dentro/fora agrupadas
    F=[]
    for (i,j) in np.argwhere(den):
        p=pai.get((i,j))
        if p and not den[p]: F.append((i,j,p))
    B=np.zeros(N,bool)
    for i,j in np.argwhere(den):
        for x,z in((1,0),(-1,0),(0,1),(0,-1)):
            s,t=i+x,j+z
            if 0<=s<N[0] and 0<=t<N[1] and pe[s,t]>=0 and not den[s,t]: B[i,j]=True
    vis=np.zeros(N,bool); G=[]
    for i,j in np.argwhere(B):
        if vis[i,j]: continue
        g=[];s=[(i,j)]; vis[i,j]=True
        while s:
            c=s.pop(); g.append(c)
            for x in range(-2,3):
                for z in range(-2,3):
                    d=(c[0]+x,c[1]+z)
                    if 0<=d[0]<N[0] and 0<=d[1]<N[1] and B[d] and not vis[d]: vis[d]=True; s.append(d)
        G.append(np.array(g))
    # área interna de cada porta: só vale a que leva a um cômodo de verdade (>3 m2)
    L=[]; lab=np.zeros(N,int); nl=0; tam={}
    for i,j in np.argwhere(den):
        if lab[i,j]: continue
        nl+=1; s=[(i,j)]; lab[i,j]=nl; c=0
        while s:
            u,v=s.pop(); c+=1
            for x,z in((1,0),(-1,0),(0,1),(0,-1)):
                d=(u+x,v+z)
                if 0<=d[0]<N[0] and 0<=d[1]<N[1] and den[d] and not lab[d]: lab[d]=nl; s.append(d)
        tam[nl]=c*Q*Q
    cc=(np.array(N)*Q/2+a)
    for g in G:
        k=lab[g[0][0],g[0][1]]
        if tam[k]<3: continue
        c=g.mean(0)*Q+a+Q/2; ext=np.ptp(g,axis=0)*Q+Q; larg=float(ext.max()+2*RAIO); 
        nx,nz=((0,1) if ext[0]>=ext[1] else (1,0)); s_=1 if (c[0]-cc[0])*nx+(c[1]-cc[1])*nz>0 else -1
        L.append([round(float(c[0]),2),round(float(c[1]),2),round(larg,2),round(float(np.median([pe[x,y] for x,y in g])*H+y0),2),nx*s_,nz*s_,round(tam[k],1)])
    im=np.full(N+(3,),40,np.uint8); im[pe>=0]=(70,90,70); im[den]=(90,200,110); im[fx]=(235,235,235); im[B]=(255,60,60); I=Image.fromarray(im.transpose(1,0,2)).resize((N[0]*3,N[1]*3),0); ImageDraw.Draw(I).text((4,4),n+' frente em baixo',fill=(255,255,0)); I.save(f'shots/planta/{n}.png')
    return dict(base=round(float(lo[1]),2),portas=sorted(L,key=lambda p:-p[6]),dentro=round(float(den.sum()*Q*Q),1),d=[round(float(x),2) for x in hi-lo])
if __name__=='__main__':
    ns=sys.argv[1:] or [os.path.basename(f)[:-4] for f in sorted(glob.glob('game/a/props/c_*.glb')) if not f.endswith('_l.glb')]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: R=dict(zip(ns,ex.map(planta,ns)))
    p='src_assets/portas.json'; A=json.load(open(p)) if os.path.exists(p) else {}; A.update(R); json.dump(A,open(p,'w'),indent=0)
    for n,r in R.items(): print(f"{n:14s} dentro {r['dentro']:6.1f} m2  portas",[(q[0],q[1],'larg',q[2],'soleira',q[3]) for q in r['portas'][:4]],len(r['portas']))
