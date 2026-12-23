"""Mede as capturas 100STYLE: velocidade para a frente e para o lado, giro do corpo e trechos retos."""
import sys,glob,os,numpy as np; sys.path.insert(0,'tools')
from bvh import ler
from concurrent.futures import ProcessPoolExecutor as E
def um(f):
    b=ler(f,.01); n=b['n']; P=b['P']; R=b['R']; h=P[:,n['Hips']]; k=30; v=(h[2*k:]-h[:-2*k])/(2*k*b['dt']); fr=R[k:-k,n['Hips']]@np.array([0,0,1.]); fr[:,1]=0; fr/=np.linalg.norm(fr,axis=1,keepdims=True)
    # sentido real do quadril: conferir com ombro esquerdo
    lado=np.stack([fr[:,2],0*fr[:,0],-fr[:,0]],1); vf=(v*fr).sum(1); vl=(v*lado).sum(1); yaw=np.unwrap(np.arctan2(fr[:,0],fr[:,2])); w=np.gradient(yaw)/b['dt']
    o=os.path.basename(f)[:-4]+f' T {len(P)} quadril {h[:,1].mean():.2f}'; reto=np.abs(w)<.35
    for nome,x in(('frente',vf),('lado',vl)):
        o+=f' | {nome} '+' '.join(f'{q:.2f}' for q in np.percentile(x[reto],[2,15,50,85,98]))
    sm=np.array([reto[i:i+90].mean() for i in range(0,len(reto),90)]); return o+f' | reto {reto.mean():.2f}'
if __name__=='__main__':
    L=sorted(glob.glob('src_assets/dl/100style/*.bvh')); print(list(ler(L[0],.01)['n']))
    with E(4) as e:
        for r in e.map(um,L): print(r)
