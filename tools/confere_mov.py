"""confere_mov.py ARQ.glb clipe... : malha com pele quadro a quadro. Acusa ponto abaixo do chão, pé que patina e distância do ferrão à cabeça."""
import sys,json,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gltf_mov import *
M=Mov(sys.argv[1]); inf=json.load(open(os.path.splitext(sys.argv[1])[0]+'.json')); p=M.j['meshes'][0]['primitives'][0]['attributes']; sk=M.j['skins'][0]; nm=[M.j['nodes'][i]['name'] for i in sk['joints']]; P=M.acc(p['POSITION'])[::4]; J=M.acc(p['JOINTS_0']).astype(int)[::4]; W=M.acc(p['WEIGHTS_0'])[::4]; W/=W.sum(1,keepdims=True); d=J[np.arange(len(J)),W.argmax(1)]; IB=M.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
pes={n:np.where(d==nm.index(n))[0] for n in nm if n[0]=='p' and n[1] in '123' and n[2:4]=='_4'}
for c in sys.argv[2:] or list(inf):
    t0,t1=M.dur(c); T=np.arange(t0,t1+1e-6,1/15 if t1>1.2 else 1/30); G=M.pose(c,T); A=np.zeros((len(T),len(nm),4,4)); A[...,3,3]=1
    for i,n in enumerate(nm): A[:,i,:3,:3]=G[n][1]; A[:,i,:3,3]=G[n][0]
    A=A@IB[None]; low=(9,0,''); pat=0; v=inf[c]['vel']; ant={}
    for f in range(len(T)):
        X=np.zeros((len(P),3))
        for k in range(4): m=A[f][J[:,k]]; X+=W[:,k:k+1]*(np.einsum('nij,nj->ni',m[:,:3,:3],P)+m[:,:3,3])
        i=X[:,1].argmin(); low=min(low,(round(float(X[i,1]),3),round(float(T[f]),2),nm[d[i]]))
        for n,idx in pes.items():
            q=X[idx]; q=q[q[:,1].argmin()]; an=v[2]*T[f]; w=np.array([q[0]*np.cos(an)+q[2]*np.sin(an)+v[0]*T[f],q[1],-q[0]*np.sin(an)+q[2]*np.cos(an)+v[1]*T[f]])
            if n in ant and max(w[1],ant[n][1])<.013 : pat=max(pat,np.hypot(w[0]-ant[n][0],w[2]-ant[n][2])/(T[1]-T[0]))
            ant[n]=w
    print('%-10s mais baixo %.3f m (t=%.2f %s)   pé apoiado patina no máximo %.2f m/s'%((c,)+low+(pat,)),flush=True)
