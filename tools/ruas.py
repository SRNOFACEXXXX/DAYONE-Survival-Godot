"""Nivela ruas e calçadas: corte transversal plano e perfil suave ao longo da via. Gera game/w/height.bin (a partir do original em src_assets/w0) e src_assets/delta.npy (o quanto cada ponto subiu)"""
import json,math,os,shutil,numpy as np
def gaussian_filter1d(y,sg,mode=None,axis=0):
    r=int(sg*4+.5); k=np.exp(-.5*(np.arange(-r,r+1)/sg)**2); k/=k.sum(); return np.apply_along_axis(lambda v:np.convolve(np.pad(v,r,mode='edge'),k,'valid'),axis,y)
def gaussian_filter(D,sg): return gaussian_filter1d(gaussian_filter1d(D,sg),sg,axis=1)
def perto(C,lim): # ponto do eixo mais próximo de cada nó da grade, até lim metros
    dd=np.full((n,n),np.inf); ii=np.zeros((n,n),int)
    for k,(x,z) in enumerate(C):
        a,b=(np.clip([int((v+HS-lim)/q),int((v+HS+lim)/q)+2],0,n) for v in(x,z)); t=np.hypot(g[a[0]:a[1]][None]-x,g[b[0]:b[1]][:,None]-z); J=np.s_[b[0]:b[1],a[0]:a[1]]; m=t<dd[J]; dd[J][m]=t[m]; ii[J][m]=k
    dd[dd>lim]=np.inf; return dd.ravel(),ii.ravel()
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); O=R+'/game/w/'; S=R+'/src_assets/w0/'
if not os.path.exists(S+'height.bin'): shutil.copy(O+'height.bin',S)
W=json.load(open(S+'world.json')); n=W['n']; HS=W['size']/2; H=np.fromfile(S+'height.bin','<f4').reshape(n,n).astype(float); q=W['size']/(n-1)
def h(P):
    u,v=(P[:,0]+HS)/q,(P[:,1]+HS)/q; i,j=np.clip(u.astype(int),0,n-2),np.clip(v.astype(int),0,n-2); a,b=u-i,v-j; return (H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b
g=np.linspace(-HS,HS,n); X,Z=np.meshgrid(g,g); G=np.stack([X.ravel(),Z.ravel()],1); num=np.zeros(n*n); den=np.zeros(n*n); mx=np.zeros(n*n); core=np.zeros(n*n)
s01=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
for nm,w,p in W['roads']:
    if nm in('pista','taxi','taxi2','patio'): continue
    p=np.array(p,float); l=np.r_[0,np.hypot(*np.diff(p,axis=0).T).cumsum()]; d=np.arange(0,l[-1]+.01,.75); C=np.stack([np.interp(d,l,p[:,k]) for k in(0,1)],1); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.stack([-T[:,1],T[:,0]],1)
    y=np.mean([h(C+N*o) for o in np.linspace(-w/2,w/2,5)],0); y=gaussian_filter1d(y,9/.75,mode='nearest'); c=w/2+(3.2 if nm in W['walk'] else .9)
    dd,i=perto(C,c+7); k=np.isfinite(dd); a=s01(1-(dd[k]-c)/6.5); a2=a**3*np.exp(-dd[k]*.25)+1e-9*(a>0); num[k]+=a2*y[i[k]]; den[k]+=a2; mx[k]=np.maximum(mx[k],a); core[k]=np.maximum(core[k],dd[k]<c)
m=mx>0; al=mx.copy()
for b in W['buildings']: # a plataforma dos prédios fica onde está; só o corredor da rua muda
    dx,dz=G[:,0]-b['x'],G[:,1]-b['z']; k=(abs(dx)<34)&(abs(dz)<34)&m; c,s=math.cos(b['rot']),math.sin(b['rot']); e=np.maximum(abs(dx[k]*c-dz[k]*s)-b['w']/2,abs(dx[k]*s+dz[k]*c)-b['d']/2); f=s01((e-.2)/2.2); al[k]=np.where(core[k]>0,al[k],np.minimum(al[k],f))
D=np.zeros(n*n); D[m]=al[m]*(num[m]/np.maximum(den[m],1e-12)-H.ravel()[m]); D=D.reshape(n,n); D=np.where(core.reshape(n,n)>0,D,gaussian_filter(D,.7)); F=H+D; K=1-s01((core.reshape(n,n)>0)*1.) # acampamentos deixam de ficar em pedestal; posto ganha pátio plano
for b in W['buildings']:
    if b['style'] not in('tenda','posto'): continue
    i,j=int((b['x']+HS)/q),int((b['z']+HS)/q); J=np.s_[max(j-40,0):j+41,max(i-40,0):i+41]; dx,dz=X[J]-b['x'],Z[J]-b['z']; c,s=math.cos(b['rot']),math.sin(b['rot']); u,v=dx*c-dz*s,dx*s+dz*c
    if b['style']=='tenda': w=s01(1-(np.hypot(u,v)-9)/9); alvo=gaussian_filter(F[J],4.5)
    else: v=v+3.2; e=np.hypot(np.maximum(abs(u)-10,0),np.maximum(abs(v)-12.8,0)); w=s01(1-e/9); alvo=np.full(u.shape,b['y']-.1)
    F[J]+=(alvo-F[J])*w*K[J]
D=F-H; F.astype('<f4').tofile(O+'height.bin'); np.save(R+'/src_assets/delta.npy',D.astype(np.float32)); print('OK ruas: mudou',int((abs(D)>.02).sum()),'pontos, máx',abs(D).max().round(2),'p99',np.percentile(abs(D[abs(D)>.02]),[50,90,99]).round(2))
shutil.copy(O+'height.bin',R+'/src_assets/ruas_height.bin'); shutil.copy(R+'/src_assets/delta.npy',R+'/src_assets/ruas_delta.npy') # base que o patamar.py modela
