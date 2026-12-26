"""Clipes do ALS V4 (.uasset lidos por tools/uasset.py) -> npz no formato de bl_mocap.py (global, metros, z para cima, corpo olhando para -Y).
python tools/als_npz.py"""
import sys,os,glob,struct,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from uasset import P,curvas
B='src_assets/dl/als/repo/Content/AdvancedLocomotionV4/CharacterAssets/MannequinSkeleton/'; O='src_assets/dl/anim/npz/als/'; os.makedirs(O,exist_ok=True)
def mat(q): x,y,z,w=np.moveaxis(q,-1,0); return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(q.shape[:-1]+(3,3))
S=np.diag([1.,-1,1])
def esqueleto():
    p=P(B+'ALS_Mannequin_Skeleton.uasset')
    for c,n,sz,of,ou in p.E:
        if p.cls(c)!='Skeleton': continue
        p.o=of; p.props(); 
        if p.u('<i')[0]: p.b(16)
        n,=p.u('<i'); nm=[];pai=[]
        for _ in range(n): nm.append(p.nm()); pai.append(p.u('<i')[0]); p.fs()
        m,=p.u('<i'); T=np.array([p.u('<10f') for _ in range(m)]); return nm,pai,T[:,:4],T[:,4:7]
nm,pai,q0,p0=esqueleto(); nm=[x.lower() for x in nm]
def glob_(pos,rot): # (t,b,3) (t,b,3,3) locais -> globais, já com a mão trocada
    R=np.zeros_like(rot); G=np.zeros_like(pos)
    for i,p in enumerate(pai):
        if p<0: R[:,i]=rot[:,i]; G[:,i]=pos[:,i]
        else: R[:,i]=R[:,p]@rot[:,i]; G[:,i]=G[:,p]+np.einsum('tij,tj->ti',R[:,p],pos[:,i])
    return (G@S)/100.,S@R@S
if __name__=='__main__':
    RP,RR=glob_(p0[None],mat(q0)[None]); ix={n:i for i,n in enumerate(nm)}; print('ossos',len(nm),'cabeça',RP[0,ix['head']].round(3),'mão',RP[0,ix['hand_l']].round(3)); n=0
    for f in sorted(glob.glob('src_assets/dl/als/npz/*.npz')):
        z=np.load(f); N=[str(x).lower() for x in z['nomes']]; t=len(z['pos']); pos=np.repeat(p0[None],t,0); rot=np.repeat(q0[None],t,0)
        for k,b in enumerate(N):
            if b in ix: # deslocamento de osso só no quadril e na raiz: o resto fica com a medida do esqueleto
                rot[:,ix[b]]=z['rot'][:,k]
                if b in('root','pelvis') or b.startswith('ik_'): pos[:,ix[b]]=z['pos'][:,k]
        G,R=glob_(pos,mat(rot)); i=os.path.basename(f)[:-4].lower(); np.savez_compressed(O+i+'.npz',P=G.astype('f4'),R=R.astype('f4'),RP=RP[0].astype('f4'),RR=RR[0].astype('f4'),B=nm,par=pai,dur=z['dur']); n+=1
    print('convertidos',n)
