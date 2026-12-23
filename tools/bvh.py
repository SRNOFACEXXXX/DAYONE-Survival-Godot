"""Lê BVH do CMU e entrega posições/rotações globais (eixos: x dir, y cima, z frente), em metros."""
import numpy as np
def rot(ax,a):
    c,s=np.cos(a),np.sin(a); o=np.zeros_like(a); i=np.ones_like(a)
    m={'X':[i,o,o,o,c,-s,o,s,c],'Y':[c,o,s,o,i,o,-s,o,c],'Z':[c,-s,o,s,c,o,o,o,i]}[ax]; return np.stack(m,-1).reshape(*a.shape,3,3)
def ler(p,esc=.0568):
    N=[];par=[];off=[];ch=[];st=[];it=iter(open(p)); end=False
    for l in it:
        q=l.split()
        if not q: continue
        if q[0] in('ROOT','JOINT'): N.append(q[1]); par.append(st[-1] if st else -1); off.append([0,0,0]); ch.append([]); cur=len(N)-1; end=False
        elif q[0]=='End': end=True
        elif q[0]=='{': st.append(-2 if end else cur)
        elif q[0]=='}': st.pop(); end=False
        elif q[0]=='OFFSET' and not end: off[cur]=[float(x) for x in q[1:4]]
        elif q[0]=='CHANNELS': ch[cur]=q[2:]
        elif q[0]=='Frames:': break
    ft=float(next(it).split()[-1]); A=np.array([[float(x) for x in l.split()] for l in it if l.strip()]); off=np.array(off)*esc; T=len(A); RG=np.zeros((T,len(N),3,3)); PG=np.zeros((T,len(N),3)); k=0
    for i in range(len(N)):
        M=np.broadcast_to(np.eye(3),(T,3,3)); tr=np.broadcast_to(off[i],(T,3)).copy()
        for c in ch[i]:
            if c.endswith('position'): tr['XYZ'.index(c[0])==np.arange(3)] if 0 else None; tr[:,'XYZ'.index(c[0])]=A[:,k]*esc
            else: M=M@rot(c[0],np.radians(A[:,k]))
            k+=1
        if par[i]<0: RG[:,i]=M; PG[:,i]=tr
        else: q=par[i]; RG[:,i]=RG[:,q]@M; PG[:,i]=PG[:,q]+np.einsum('tij,j->ti',RG[:,q],off[i])
    return dict(n={n:i for i,n in enumerate(N)},par=par,off=off,R=RG,P=PG,dt=ft)
if __name__=='__main__':
    import sys,glob
    for f in sorted(glob.glob('src_assets/dl/bvh/*.bvh')):
        b=ler(f); P=b['P']; h=P[:,b['n']['Hips']]; v=np.linalg.norm(np.diff(h[:,[0,2]],axis=0),axis=1)/b['dt']; hd=P[:,b['n']['Head'],1]; w=max(1,len(v)//6); print(f[-10:],'quadros',len(P),'dt',round(b['dt'],4),'vel',[round(float(v[i:i+w].mean()),2) for i in range(0,len(v),w)],'quadril',[round(float(h[i,1]),2) for i in range(0,len(h),w)],'cab',round(float(hd.mean()),2))
