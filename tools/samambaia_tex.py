"""Atlas das samambaias Megascans (Fab) -> game/a/tex/<n>_a.png 1024, cor clareada p/ combinar com o capim, fundo preenchido"""
import glob,os,numpy as np
from PIL import Image
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
for q,n,g,alvo in(('samambaia','fern_a',.80,(.36,.36,.17)),('samambaia_verde','fern_b',.80,(.27,.35,.15))):
    ab=lambda s:[f for f in glob.glob(f'{W}/src_assets/dl/fab/{q}/x/*2K_{s}.jpg') if 'Bill' not in f][0]
    a=np.asarray(Image.open(ab('BaseColor')).convert('RGB').resize((1024,1024),Image.LANCZOS),np.float32)/255; t=np.asarray(Image.open(ab('Translucency')).convert('RGB').resize((1024,1024),Image.LANCZOS),np.float32)/255; m=np.asarray(Image.open(ab('Opacity')).convert('RGB').resize((1024,1024),Image.LANCZOS),np.float32).max(2)/255
    f=m>.5; md=a[f].mean(0); print(n,'base',md.round(3),'transl',t[f].mean(0).round(3),end=' ')
    c=(a/md.mean())**g; c=c/c[f].mean(0)*np.array(alvo)*.6+c*np.array(alvo).mean()*.4/c[f].mean() # iguala a média, guarda parte da cor original
    w=f.astype(np.float32); pir=[(c*w[...,None],w)]
    while pir[-1][1].shape[0]>1: x,y=pir[-1]; s=x.shape[0]//2; pir.append((x.reshape(s,2,s,2,3).sum((1,3)),y.reshape(s,2,s,2).sum((1,3))))
    r=pir[-1][0]/pir[-1][1][...,None]
    for x,y in pir[-2::-1]: r=np.where(y[...,None]>0,x/np.maximum(y,1e-6)[...,None],r.repeat(2,0).repeat(2,1))
    o=np.dstack([r.clip(0,1),m]); print('final',o[f][:,:3].mean(0).round(3)); Image.fromarray((o*255).round().astype('u1'),'RGBA').save(f'{W}/game/a/tex/{n}_a.png')
