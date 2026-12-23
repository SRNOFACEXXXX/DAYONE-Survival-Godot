"""Tampa buracos pretos de textura escaneada com a vizinhança: tapa.py arquivo.png..."""
import sys,numpy as np
from PIL import Image
def tapa(p): # buracos do escaneamento: preenche com a vizinhança
    A=np.asarray(Image.open(p)).astype(np.float32); m=(A[...,:3].max(2)>4).astype(np.float32); n=[(A*m[...,None],m)]
    while n[-1][0].shape[0]>4: a,w=n[-1]; f=lambda z:z.reshape(z.shape[0]//2,2,z.shape[1]//2,2,-1).sum((1,3)); w2=f(w)[...,0]; a2=f(a); g=np.maximum(w2,1); n.append((a2/g[...,None]*(w2>0)[...,None],(w2>0).astype(np.float32)))
    r=n[-1][0]
    for a,w in n[-2::-1]: r=np.asarray(Image.fromarray(r[...,:3].clip(0,255).astype('u1')).resize(w.shape[::-1],2)).astype(np.float32); r=np.where(w[...,None]>0,a[...,:3],r)
    A[...,:3]=r; Image.fromarray(A.clip(0,255).astype('u1')).save(p); print('OK tapou',round(float(1-m.mean()),3))
for p in sys.argv[1:]: tapa(p)
