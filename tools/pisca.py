"""Acha objeto que aparece num quadro só: pixel longe dos dois vizinhos no tempo (mínimo numa janela 5x5, p/ ignorar movimento). uso: pisca.py nome"""
import sys,glob,numpy as np
from PIL import Image,ImageFilter
n=sys.argv[1]; F=sorted(glob.glob('shots/pisca/%s_*.png'%n)); I=[Image.open(f).convert('L').filter(ImageFilter.BoxBlur(1)) for f in F]; R=6
lo=[np.asarray(i.filter(ImageFilter.MinFilter(2*R+1)),np.int16) for i in I]; hi=[np.asarray(i.filter(ImageFilter.MaxFilter(2*R+1)),np.int16) for i in I]; A=[np.asarray(i,np.int16) for i in I]; r=[]
for k in range(1,len(A)-1):
    fora=lambda j:np.maximum(A[k]-hi[j],lo[j]-A[k]); m=np.minimum(fora(k-1),fora(k+1))>22; r.append(m[:,:].mean()*100)
r=np.array(r); w=np.argsort(-r)[:5]; print('PISCA',n,'quadros',len(A),'média %.2f%%'%r.mean(),'piores',[(int(i+1),round(float(r[i]),2)) for i in w],'quadros>1%%: %d'%(r>1).sum())
k=int(w[0])+1; o=Image.new('RGB',(480*3,270)); [o.paste(Image.open(F[k+d]).convert('RGB'),(480*(d+1),0)) for d in(-1,0,1)]; o.save('shots/pisca_%s.jpg'%n)
