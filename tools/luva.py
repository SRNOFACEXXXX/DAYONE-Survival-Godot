"""Luva de lã sem dedos por cima da textura das mãos -> q_luva_a/n.png (a mesma malha do corpo; troca só o material)"""
import numpy as np,json
from PIL import Image,ImageFilter
X='game/a/tex/'; S=2048; 
def gb(a,r): # desfoque em ponto flutuante
    n=int(r*3)+1; g=np.exp(-.5*(np.arange(-n,n+1)/r)**2); g/=g.sum(); a=a.astype('f4')
    for e in(0,1): a=sum(w*np.roll(a,i-n,e) for i,w in enumerate(g))
    return a.astype('f4')
P=np.load('src_assets/q_pos_corpo.npy')[::-1]; B=json.load(open('src_assets/ossos_mao.json'))
P=np.stack([np.asarray(Image.fromarray(P[...,i].astype('f4').copy()).resize((S,S),Image.BICUBIC)) for i in range(3)],2); lado=P[...,0]>0; Q=P.copy(); Q[...,0]=abs(Q[...,0])
J={k[:-2]:np.array(v[0]) for k,v in B.items() if k.endswith('_l')}; el,ha=J['lowerarm'],J['hand']; u=(ha-el)/np.linalg.norm(ha-el); L=np.linalg.norm(ha-el)
def seg(a,b): d=b-a; l=np.linalg.norm(d); t=((Q-a)@d)/l; q=Q-a-np.clip(t,0,l)[...,None]*d/l; return np.linalg.norm(q,axis=2),t
best=np.full((S,S),9.,'f4'); corte=np.full((S,S),-1.,'f4') # corte: metros além da borda da luva (>0 = pele)
for f,ini in(('thumb','thumb_01'),('index','index_01'),('middle','middle_01'),('ring','ring_01'),('pinky','pinky_01')):
    a,b,c=J[f+'_01'],J[f+'_02'],J[f+'_03']; f1=f=='thumb'
    d,t=seg(b,c); lim=np.linalg.norm(c-b)*(.35 if f1 else .55); m=d<best; best[m]=d[m]; corte[m]=(t-lim)[m]
    d,t=seg(a,b); m=d<best; best[m]=d[m]; corte[m]=-.02+0*t[m]
    e=c+(c-b)/np.linalg.norm(c-b)*.026; d,t=seg(c,e); m=d<best-1e-5; best[m]=d[m]; corte[m]=(t+np.linalg.norm(c-b)-lim)[m]
for a in('index_01','middle_01','ring_01','pinky_01','thumb_01'): d,t=seg(ha,J[a]); m=d<best; best[m]=d[m]; corte[m]=-.02
ab=(Q-el)@u; pun=(L-.062)-ab; corte=np.maximum(corte,pun) # punho sobe 6 cm no braço
bg=np.abs(P-P[S-4,S//2]).sum(2)<1e-3; corte[bg]=9.
corte=gb(corte,3); k=np.clip(.5-corte/.0012,0,1)
rg=np.random.default_rng(3); ru=lambda n:np.asarray(Image.fromarray(rg.random((n,n)).astype('f4')).resize((S,S),Image.BICUBIC))
y,x=np.mgrid[0:S,0:S].astype('f4'); px=15.; h=np.abs(np.sin(np.pi*x/px)); v=.5+.5*np.sin(2*np.pi*(y/px*1.25+np.abs(((x/px)%1)-.5)*1.1)); H=h**.6*(.45+.55*v) # ponto de tricô em V
bor=np.clip(1-np.abs(corte+.006)/.006,0,1); rib=.5+.5*np.sin(2*np.pi*x/9); H=np.where(bor>0,H*(1-bor*.7)+rib*bor*.7,H); H=H+ru(700)*.35; H=gb(H,1.1)
a=np.asarray(Image.open(X+'q_corpo_a.png').convert('RGBA'),'f4')/255; n=np.asarray(Image.open(X+'q_corpo_n.png').convert('RGBA'),'f4')/255; a=a.copy(); n=n.copy()
so=np.clip(1-corte/.007,0,1)*(corte>0); a[...,:3]*=1-.45*so[...,None] # sombra da barra na pele
cor=np.array([.155,.158,.120])*(.55+.62*H[...,None])*(.75+.5*ru(12)[...,None]); suj=np.clip((ru(26)-.55)*3,0,.6)[...,None]; cor=cor*(1-suj)+np.array([.13,.10,.070])*suj; K=k[...,None]
a[...,:3]=a[...,:3]*(1-K)+cor*K; F=(k*1.6+H*.55*k); gy,gx=np.gradient(F); n[...,3]=n[...,3]*(1-k)+np.clip(.5-gx*1.5,0,1)*k; n[...,1]=n[...,1]*(1-k)+np.clip(.5+gy*1.5,0,1)*k; n[...,0]=n[...,0]*(1-k)+.95*k; n[...,2]*=1-k
for q,m in((a,'a'),(n,'n')): Image.fromarray((q.clip(0,1)*255+.5).astype('u1'),'RGBA').save(X+f'q_luva_{m}.png')
print('OK luva cobre',(k>.5).mean().round(3)); Image.fromarray((a[...,:3].clip(0,1)*255).astype('u1')).resize((1000,1000)).save('shots/x.jpg')
