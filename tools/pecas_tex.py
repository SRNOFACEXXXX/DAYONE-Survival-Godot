"""Acerta a cor das peças do Fab (colete, alça, mochila) ao resto do mundo. Lê src_assets/tex_antes, grava game/a/tex"""
import numpy as np,os
from PIL import Image,ImageFilter
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); A=R+'/src_assets/tex_antes/'; X=R+'/game/a/tex/'
ld=lambda n:np.asarray(Image.open(A+n).convert('RGBA'),np.float32)/255
def sv(a,n): Image.fromarray((a.clip(0,1)*255).astype('u1'),'RGBA').save(X+n)
def ru(S,f,s):
    g=np.random.default_rng(s); o=0; w=1; t=0
    for k in range(5): n=min(f*2**k,S); o=o+w*np.asarray(Image.fromarray(g.random((n,n),np.float32)).resize((S,S),Image.BICUBIC)); t+=w; w*=.6
    return o/t
c=ld('q_colete_a.png'); S=len(c); l=c[...,:3].mean(2); print('colete média',c[...,:3].mean((0,1)).round(3),'claros',(l>.85).mean().round(3))
f=l>.8; m=Image.fromarray((f*255).astype('u1')).filter(ImageFilter.MaxFilter(9)); f=np.asarray(m)>0 # fundo branco da folha e a borda dele
md=np.median(c[~f][:,:3],0); print('cor',md.round(3)); lu=(l/max(md.mean(),.01))[...,None]; lu=np.where(f[...,None],1,lu.clip(.25,1.6)); al=np.array([.225,.230,.158]); k=ru(S,8,4)[...,None]; k2=ru(S,60,6)[...,None]
o=al*lu**.9*(.78+.44*k); p=np.clip((k2-.52)*3,0,.45); o=o*(1-p)+np.array([.33,.28,.20])*p*lu; c[...,:3]=o; c[...,3]=1; sv(c,'q_colete_a.png'); n=ld('q_colete_n.png'); n[...,0]=np.maximum(n[...,0],.86); n[...,2]=0
n[...,1]=np.where(f,.5,n[...,1]); n[...,3]=np.where(f,.5,n[...,3]); sv(n,'q_colete_n.png')
c=ld('q_alca_a.png'); g=c[...,:3]; b=(g[...,2]>g[...,0]); b=np.asarray(Image.fromarray((b*255).astype('u1')).filter(ImageFilter.MaxFilter(5)))>0; md=np.median(g[~b],0); g=np.where(b[...,None],md,g); c[...,:3]=g.mean(2,keepdims=True)*np.array([1.25,.98,.70])*1.15; sv(c,'q_alca_a.png'); n=ld('q_alca_n.png'); n[...,0]=.88; n[...,2]=0; sv(n,'q_alca_n.png')
c=ld('q_mochila_a.png'); g=c[...,:3]; l=g.mean(2,keepdims=True); t=np.clip((l-.38)/.12,0,1); g=g*(1-t)+l*np.array([.66,.59,.44])*t; c[...,:3]=g; sv(c,'q_mochila_a.png'); n=ld('q_mochila_n.png'); n[...,0]=np.maximum(n[...,0],.72); sv(n,'q_mochila_n.png')
