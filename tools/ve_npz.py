"""Folha de contato de npz de movimento: uma linha por clipe, vista de lado seguindo o rumo. python ve_npz.py saida.jpg clipe.npz ..."""
import sys,os,numpy as np
from PIL import Image,ImageDraw
W,H,NC=128,150,12; F=sys.argv[2:]; S=Image.new('RGB',(W*NC+4,H*len(F)),(28,30,34)); D=ImageDraw.Draw(S)
for r,f in enumerate(F):
    z=np.load(f); P=z['P'].astype(float); par=z['par']; B=[str(b).lower() for b in z['B']]; n=len(P); hip=next((i for i,b in enumerate(B) if 'hips' in b or 'pelvis' in b),0); d=P[-1,hip]-P[0,hip]; d[2]=0; v=np.linalg.norm(d)/((n-1)/30)
    L=next((i for i,b in enumerate(B) if ('thigh' in b or 'upleg' in b or 'upperleg' in b or 'leg_l' in b) and ('_l' in b or 'left' in b)),None); Rr=next((i for i,b in enumerate(B) if ('thigh' in b or 'upleg' in b or 'upperleg' in b) and ('_r' in b or 'right' in b)),None)
    if np.linalg.norm(d)>.5: fr=d/np.linalg.norm(d)
    elif L is not None and Rr is not None: x=P[0,Rr]-P[0,L]; x[2]=0; x/=np.linalg.norm(x)+1e-9; fr=np.array([-x[1],x[0],0])
    else: fr=np.array([0,-1.,0])
    z0=np.percentile(P[:,:,2].min(1),10)
    for c in range(NC):
        i=int(round((n-1)*c/(NC-1))); Q=P[i]; o=Q[hip]; X=(Q-o)@fr; Y=Q[:,2]-z0; px=c*W+W/2+X*72; py=(r+1)*H-10-Y*72; D.line([(c*W,(r+1)*H-10),((c+1)*W,(r+1)*H-10)],fill=(70,74,80))
        for k,p in enumerate(par):
            if p<0 or (B[p]in('root','armature')): continue
            b=B[k]; cor=(255,140,90) if ('_l' in b or 'left' in b) else (110,180,255) if ('_r' in b or 'right' in b) else (225,225,225); D.line([(px[p],py[p]),(px[k],py[k])],fill=cor,width=2)
    D.text((4,r*H+2),f'{os.path.basename(f)[:-4][:46]}  {n/30:.1f}s  {v:.2f} m/s',fill=(255,240,150))
S.save(sys.argv[1],quality=88)
