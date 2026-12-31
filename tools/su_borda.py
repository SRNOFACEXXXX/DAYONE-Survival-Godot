# espalha a cor da roupa para fora dos recortes da textura: o fundo preto do atlas entrava na costura como risco escuro
import sys,os,glob,numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
Image.MAX_IMAGE_PIXELS=None; X='game/a/tex/'+(sys.argv[1] if len(sys.argv)>1 else 'su_')
def enche(c,m):
    N=[(c*m[...,None],m)]
    while min(N[-1][1].shape)>1:
        c0,m0=N[-1]; h,w=m0.shape; c0=c0[:h//2*2,:w//2*2]; m0=m0[:h//2*2,:w//2*2]
        s=m0[::2,::2]+m0[1::2,::2]+m0[::2,1::2]+m0[1::2,1::2]; t=c0[::2,::2]+c0[1::2,::2]+c0[::2,1::2]+c0[1::2,1::2]
        k=np.where(s>0,1/np.maximum(s,1e-6),0); N.append((t*k[...,None],(s>0).astype('f4')))
    r=N[-1][0]
    for c0,m0 in N[-2::-1]:
        u=np.repeat(np.repeat(r,2,0),2,1)[:m0.shape[0],:m0.shape[1]]; r=np.where(m0[...,None]>0,c0,u)
    return r
def um(n):
    a=np.asarray(Image.open(X+n+'_a.png').convert('RGB')); q=np.asarray(Image.open(X+n+'_n.png').convert('RGBA'))
    Q=q.astype('i2'); A=a.astype('i2'); cz=(abs(A[...,0]-A[...,1])<4)&(abs(A[...,1]-A[...,2])<4)
    f=((Q[...,1]<70)&(Q[...,3]<70)&(A.max(2)<40))|((abs(Q-np.array([200,128,200,128]))<14).all(2)&(abs(A-40).max(2)<8))|(cz&(A.max(2)<42)&(Q[...,2]>25)&(abs(Q[...,1]-Q[...,3])<3)&(abs(Q[...,0]-Q[...,2])<14))
    if (q[2::8,2::8]==np.array([200,128,200,128],'u1')).all(2).mean()<.01: return n+' sem fundo'
    if a.shape[:2]!=f.shape or f.mean()<.002: return n+' sem fundo'
    v=~f; e=v.copy()
    for k in(1,-1,2,-2,3,-3): e&=np.roll(v,k,0)&np.roll(v,k,1)
    # beirada misturada com o fundo também sai, menos nas tiras finas de um ou dois pontos
    d=e.copy()
    for k in(1,-1,2,-2,3,-3,4,-4): d|=np.roll(e,k,0)|np.roll(e,k,1)
    m=(e|(v&~d)).astype('f4')
    for s,x in(('_a',a),('_n',q)): Image.fromarray(np.clip(enche(x.astype('f4'),m)+.5,0,255).astype('u1')).save(X+n+s+'.png',compress_level=1)
    return '%s fundo %.0f%%'%(n,f.mean()*100)
if __name__=='__main__':
    L=sorted(os.path.basename(f)[3:-6] for f in glob.glob(X+'*_a.png'))
    with ProcessPoolExecutor(2) as p:
        for r in p.map(um,L): print(r)
