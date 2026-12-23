"""Depois do bl_junta: preenche o fundo preto dos atlas *_lod com a cor vizinha (senão o mipmap escurece as bordas)"""
import glob,os,numpy as np
from PIL import Image
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','game/a/tex/')
for f in glob.glob(T+'*_lod_a.png'):
    a=np.asarray(Image.open(f).convert('RGBA'),np.float32); b=np.asarray(Image.open(f.replace('_a.png','_n.png')).convert('RGBA'),np.float32); m=(a[...,:3].max(2)>0)|(b[...,0]>0); x=np.dstack([a,b[...,[0,2]]])
    pir=[(x*m[...,None],m.astype(np.float32))]
    while pir[-1][1].shape[0]>1:
        c,w=pir[-1]; s=c.shape[0]//2; pir.append((c.reshape(s,2,s,2,-1).sum((1,3)),w.reshape(s,2,s,2).sum((1,3))))
    r=pir[-1][0]/pir[-1][1][...,None]
    for c,w in pir[-2::-1]: r=np.where(w[...,None]>0,c/np.maximum(w,1e-6)[...,None],r.repeat(2,0).repeat(2,1))
    b=b.copy(); b[...,0]=r[...,4]; b[...,2]=r[...,5]; Image.fromarray(r[...,:4].round().clip(0,255).astype('u1'),'RGBA').save(f); Image.fromarray(b.astype('u1'),'RGBA').save(f.replace('_a.png','_n.png')); print(os.path.basename(f),'fundo %.2f'%(1-m.mean()),end=' | ')
