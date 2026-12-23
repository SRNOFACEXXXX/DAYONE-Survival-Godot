"""Pele do Davi com vida: contraste de poro e dobra, vermelhidão nas juntas, sujeira nas dobras e unhas, arranhões. Parte sempre de src_assets/pele_21."""
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
S='src_assets/pele_21/'; X='game/a/tex/'; R=np.random.default_rng(22)
def cx(a,r): # média em janela, por soma acumulada
    for e in(0,1):
        k=np.cumsum(np.pad(a,[(r+1,r) if i==e else (0,0) for i in range(a.ndim)],mode='edge'),axis=e,dtype='f8'); t=np.arange(a.shape[e]); a=((np.take(k,t+2*r,e)-np.take(k,t-0,e)+0)/(2*r)).astype('f4') if r else a
    return a
def bl(a,r): return cx(cx(a,r),r)
def ruido(n,g):
    a=R.random((g,g),'f4'); return np.asarray(Image.fromarray(a,'F').resize((n,n),Image.BICUBIC))
A=np.asarray(Image.open(S+'q_corpo_a.png').convert('RGBA'),'f4')/255; N=np.asarray(Image.open(S+'q_corpo_n.png').convert('RGBA'),'f4')/255; n=A.shape[0]; c=A[...,:3].copy()
b1,b2=bl(c,3),bl(c,22); c=b2+(b1-b2)*1.7+(c-b1)*1.15                      # poro e dobra mais fortes
l=c.mean(-1,keepdims=True); c=l+(c-l)*np.array([.92,.92,.92],'f4')       # menos alaranjado
m=(ruido(n,9)*.6+ruido(n,40)*.4)[...,None]; c*=.90+.22*m; c*=1+np.array([.05,-.01,-.02],'f4')*(ruido(n,16)[...,None]-.4) # manchas de sol e sangue sob a pele
dobra=np.clip((b2-b1).mean(-1)*26,0,1)[...,None]; c=c*(1-dobra*.45)+np.array([.10,.075,.055],'f4')*dobra*.45 # sujeira presa nas dobras
suj=np.clip(ruido(n,28)*.6+ruido(n,90)*.55-.62,0,1)[...,None]*2.2; c=c*(1-suj*.35)+np.array([.13,.10,.075],'f4')*suj*.35
# arranhões finos cicatrizando
Q=Image.new('L',(n,n),0); d=ImageDraw.Draw(Q)
for _ in range(7):
    x,y=R.uniform(.15,.85)*n,R.uniform(.42,.95)*n; a=R.uniform(0,6.28); L=R.uniform(18,70); d.line([(x,y),(x+np.cos(a)*L*.5+R.normal(0,3),y+np.sin(a)*L*.5),(x+np.cos(a)*L,y+np.sin(a)*L)],fill=190,width=int(R.integers(1,4)))
q=np.asarray(Q.filter(ImageFilter.GaussianBlur(.8)),'f4')[...,None]/255; c=c*(1-q*.35)+np.array([.27,.075,.055],'f4')*q*.55
A[...,:3]=np.clip(c,0.01,1); Image.fromarray((A*255+.5).astype('u1'),'RGBA').save(X+'q_corpo_a.png')
# normal: x em A, y em G; realce + poro fino; R = rugosidade
h=ruido(n,900)*.6+ruido(n,420)*.4; gx=np.roll(h,-1,1)-np.roll(h,1,1); gy=np.roll(h,-1,0)-np.roll(h,1,0)
N[...,3]=np.clip(.5+(N[...,3]-.5)*1.3-gx*.05,0,1); N[...,1]=np.clip(.5+(N[...,1]-.5)*1.3-gy*.05,0,1); N[...,0]=np.clip(N[...,0]+(m[...,0]-.5)*.10+suj[...,0]*.05,0,1)
Image.fromarray((N*255+.5).astype('u1'),'RGBA').save(X+'q_corpo_n.png'); print('OK',A[...,:3].mean((0,1))*255)
