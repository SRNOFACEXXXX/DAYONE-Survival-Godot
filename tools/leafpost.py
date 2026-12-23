"""Contraste local nas folhas (as texturas saem sem sombra própria). Guarda o original em src_assets/leaf_raw.
uso: leafpost.py isl1 isl2 ...   (sempre parte do original; --new = regravar original a partir do jogo)"""
import sys,os,shutil,numpy as np
from PIL import Image,ImageFilter
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); T=R+'/game/a/tex/'; O=R+'/src_assets/leaf_raw/'; os.makedirs(O,exist_ok=True)
new='--new' in sys.argv
def bl(a,r): return np.asarray(Image.fromarray(np.clip(a*255,0,255).astype('u1')).filter(ImageFilter.GaussianBlur(r)),float)/255
for n in [a for a in sys.argv[1:] if a[0]!='-']:
    for sfx,r,p in(('_leaf_a',10,1.5),('_imp_a',7,1.1)) if n!='grass' else (('_a',9,1.1),):
        f=n+sfx+'.png'
        if not os.path.exists(T+f): continue
        if new or not os.path.exists(O+f): shutil.copy(T+f,O+f)
        a=np.asarray(Image.open(O+f).convert('RGBA'),float)/255; m=(a[...,3]>.35)*1.; l=a[...,:3]@[.3,.6,.1]; k=bl(m,r)+1e-3; q=l/np.maximum(bl(l*m,r)/k,.03); q=np.clip(q,.35,2.2)**p
        # miolo do ramo mais escuro que a ponta
        q*=1.18-.42*np.clip(bl(m,r*2.2)*1.25-.25,0,1); c=np.clip(a[...,:3]*q[...,None],0,1)
        Image.fromarray((np.dstack([c,a[...,3]])*255+.5).astype('u1')).save(T+f); print('OK',f)
