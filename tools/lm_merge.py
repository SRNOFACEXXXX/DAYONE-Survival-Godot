"""Junta passes -> game/w/lm_town.png, lm_ter.png. Copia o piso dos prédios para o mapa do terreno (luz de interiores para objetos móveis)."""
import numpy as np,json,math,os,glob
from PIL import Image,ImageFilter
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); L=lambda w:sum(np.load(f'{R}/src_assets/lm_{w}_{k}.npy') if os.path.exists(f'{R}/src_assets/lm_{w}_{k}.npy') else 0 for k in '012')
t=L('town'); g=L('terrain'); S=4096;HS=768;WS=1536
def med(a,k):
    return np.stack([np.asarray(Image.fromarray((np.clip(a[...,c]/1.3,0,1)*255).astype('u1')).filter(ImageFilter.MedianFilter(k)),float)/255*1.3 for c in range(3)],2)
# ruído: céu/rebote com mediana 3 só onde há vizinhos válidos
tm=med(t,3); m=t.sum(2)>0; t[...,1:]=np.where(m[...,None],np.where(tm[...,1:]>0,tm[...,1:],t[...,1:]),0); g[...,1:]=med(g,3)[...,1:]
for f in glob.glob(R+'/src_assets/lm_small_*.npy'):
    if '_0' not in f and len(glob.glob(R+'/src_assets/lm_small_*.npy'))==1: pass
    q=np.load(f); t[q[:,1].astype(int),q[:,0].astype(int)]=q[:,2:]
W=json.load(open(R+'/game/w/world.json')); TW=json.load(open(R+'/game/w/town.json')); y,x=np.mgrid[0:S,0:S]; X=(x+.5)/S*WS-HS; Z=(y+.5)/S*WS-HS
for bi,fx,fy,w,h,u0,v0,eu,ev in TW['floors']:
    b=W['buildings'][bi]; c,s=math.cos(b['rot']),math.sin(b['rot']); r=24; i0=int((b['x']-r+HS)/WS*S);i1=int((b['x']+r+HS)/WS*S);j0=int((b['z']-r+HS)/WS*S);j1=int((b['z']+r+HS)/WS*S); xx,zz=X[j0:j1,i0:i1]-b['x'],Z[j0:j1,i0:i1]-b['z']; lx=xx*c-zz*s-fx; ly=-(xx*s+zz*c)-fy; k=(lx>0)&(lx<w)&(ly>0)&(ly<h); px=np.clip((u0*S+lx/w*eu*S),0,S-1).astype(int); py=np.clip((v0*S+ly/h*ev*S),0,S-1).astype(int); g[j0:j1,i0:i1][k]=t[py[k],px[k]]
def sv(a,n,flip): a=np.sqrt(np.clip(a/1.3,0,1)); a=(a*255+.5).astype('u1'); Image.fromarray(a[::-1] if flip else a).save(R+'/game/w/'+n)
sv(t,'lm_town.png',True); sv(g,'lm_ter.png',False); print('OK lightmaps média',t[m].mean(0).round(2),g.mean((0,1)).round(2))
