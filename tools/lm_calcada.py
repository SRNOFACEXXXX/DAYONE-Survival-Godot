# calçada e degrau tapam o chão e deixam a luz dele zerada: quem pisa ali ficava preto ao sol.
# preenche só as faixas estreitas enterradas com a luz do chão vizinho (casas continuam escuras). Rodar depois de lm_merge.py
from PIL import Image, ImageFilter
import numpy as np, os, shutil
Image.MAX_IMAGE_PIXELS=None; p='game/w/lm_ter.pngb'; bk='src_assets/lm_ter_antes_calcada.pngb'
if not os.path.exists(bk): shutil.copy(p,bk)
im=Image.open(bk); print(im.mode,im.size); A=np.asarray(im).astype('float32'); C=A[...,:3]
# enterrado = quase sem luz do céu; a beirada também vem escurecida pela lage
B=C[...,1]<60; M=Image.fromarray((B*255).astype('uint8'))
S=np.asarray(M.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(15)))>0   # construções
F=B&~S
F=(np.asarray(Image.fromarray((F*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)))>0)&~S
V=~F&~B; O=C*V[...,None]; W=V.astype('float32'); print('preenche',F.mean()*100,'%')
def bl(x,r): # soma em janela por acumulado
    for ax in (0,1):
        q=np.pad(x,[(r+1,r) if i==ax else (0,0) for i in range(x.ndim)]).cumsum(ax,dtype='float64'); n=q.shape[ax]
        x=(np.take(q,range(2*r+1,n),ax)-np.take(q,range(0,n-2*r-1),ax)).astype('float32')
    return x
R=C.copy(); falta=F.copy()
for r in (2,4,7):
    w=bl(W,r); o=falta&(w>2.5)
    for c in range(3): s=bl(O[...,c],r); R[...,c][o]=s[o]/w[o]
    falta&=~o
print('sobrou',falta.sum()); A[...,:3]=R; Image.fromarray(A.clip(0,255).astype('uint8'),im.mode).save(p+'.png',optimize=False); os.replace(p+'.png',p); print(os.path.getsize(bk)>>10,os.path.getsize(p)>>10)
