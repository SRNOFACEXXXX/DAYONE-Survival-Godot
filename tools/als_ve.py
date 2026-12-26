"""folha de poses do ALS: python tools/als_ve.py saida.jpg clipe[:q0,q1,...] ..."""
import sys,numpy as np
from PIL import Image,ImageDraw
L=[a.split(':') for a in sys.argv[2:]]; W,H=190,230; NC=max([len(a[1].split(',')) if len(a)>1 else 8 for a in L]); S=Image.new('RGB',(W*NC,H*len(L)),(28,30,34)); D=ImageDraw.Draw(S)
for r,a in enumerate(L):
    z=np.load('src_assets/dl/anim/npz/als/'+a[0].lower()+'.npz'); P=z['P']; B=[str(b) for b in z['B']]; par=z['par']; Q=[int(x) for x in a[1].split(',')] if len(a)>1 else np.linspace(0,len(P)-1,8).astype(int)
    for c,q in enumerate(Q):
        if q>=len(P): continue
        for vista,ox in((0,W*.27),(1,W*.73)): # frente e lado
            for i,b in enumerate(B):
                p=par[i]
                if p<1 or b.startswith('ik') or B[p]=='root': continue
                X=lambda k:(c*W+ox+(P[q,k,0] if vista==0 else P[q,k,1])*95,(r+1)*H-14-P[q,k,2]*108)
                D.line([X(p),X(i)],fill=(255,140,90) if '_l' in b else (110,180,255) if '_r' in b else (225,225,225),width=2)
        D.text((c*W+4,(r+1)*H-13),str(q),fill=(200,200,200))
    D.text((4,r*H+2),f'{a[0]} {len(P)}q',fill=(255,240,150))
S.save(sys.argv[1],quality=88); print(S.size)
