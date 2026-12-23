"""Texturas Megascans -> f_<pasta>_{a,n}.png: python tools/mega_tex.py pasta:lado"""
import sys,glob,os,numpy as np
from PIL import Image
for q in sys.argv[1:]:
    p,s=q.split(':'); s=int(s); f=lambda k:next(iter(glob.glob(f'src_assets/dl/fab/{p}/x/*2K_{k}.jpg')),None); g=lambda k,m:np.asarray(Image.open(f(k)).convert(m).resize((s,s),Image.LANCZOS))
    a=g('BaseColor','RGB').astype(float); a=a*(.55+.45*g('AO','L')[...,None]/255); n=g('Normal','RGB'); me=g('Metalness','L')*.6 if f('Metalness') else np.zeros((s,s)); Image.fromarray(a.astype('u1')).convert('RGBA').save(f'game/a/tex/f_{p}_a.png'); Image.fromarray(np.dstack([g('Roughness','L'),n[...,1],me,n[...,0]]).astype('u1')).save(f'game/a/tex/f_{p}_n.png'); print(p,'cor média',a.mean((0,1)).round())
