"""BVH do CMU -> npz no mesmo formato de bl_mocap.py (30 q/s, z para cima). python cmu_npz.py saida 127_23 ..."""
import sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bvh import ler
CV=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
for a in sys.argv[2:]:
    b=ler(f'src_assets/dl/bvh/{a}.bvh'); st=max(1,round(1/30/b['dt'])); P=b['P'][::st]@CV.T; R=np.einsum('ij,tkjl,ml->tkim',CV,b['R'][::st],CV); n=sorted(b['n'],key=b['n'].get); RP=np.zeros((len(n),3))
    for i,p in enumerate(b['par']): RP[i]=(RP[p] if p>=0 else 0)+CV@b['off'][i]
    np.savez_compressed(f'{sys.argv[1]}/cmu_{a}.npz',P=P.astype(np.float32),R=R.astype(np.float32),RP=RP,RR=np.broadcast_to(np.eye(3),(len(n),3,3)),B=n,par=b['par'])
