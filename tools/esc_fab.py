"""esc_fab.py ENTRADA.glb SAIDA.glb TRIS_PELE : troca a pele e o metal pintados por fotogrametria do Fab, sem refazer a escultura.
A tinta da receita continua mandando na COR GERAL; o Fab entra no grão, na cor fina, no relevo e no brilho."""
import sys,json,struct,io,os,time
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
Image.MAX_IMAGE_PIXELS=None
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src_assets','dl','fab','pele')
E,S,NT=sys.argv[1],sys.argv[2],int(sys.argv[3]); t0=time.time()
b=open(E,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
bv=[B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in j['bufferViews']]
def acc(i,t,k): a=j['accessors'][i]; return np.frombuffer(bv[a['bufferView']],t,a['count']*k,a.get('byteOffset',0)).reshape(-1,k)
P=acc(0,'<f4',3); No=acc(1,'<f4',3); UV=acc(2,'<u2',2)/65535.; I=acc(5,'<u4',1).reshape(-1,3)
im=[np.asarray(Image.open(io.BytesIO(bv[x['bufferView']])).convert('RGB')).astype(np.float32)/255 for x in j['images']]
cor,nor,orm=im; N=cor.shape[0]; no=np.asarray(Image.fromarray((orm*255).astype(np.uint8)).resize((N,N),1)).astype(np.float32)/255
# --- posição e normal de cada ponto da pintura da pele
pos=np.zeros((N,N,3),np.float32); nrm=np.zeros((N,N,3),np.float32); m=np.zeros((N,N),bool)
for a in I[:NT]:
    q=UV[a]*N-.5; x0,y0=np.floor(q.min(0)).astype(int)-1; x1,y1=np.ceil(q.max(0)).astype(int)+2; x0=max(x0,0);y0=max(y0,0);x1=min(x1,N);y1=min(y1,N)
    if x1<=x0 or y1<=y0: continue
    X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1)); A=q[1]-q[0];C=q[2]-q[0]; d=A[0]*C[1]-A[1]*C[0]
    if abs(d)<1e-9: continue
    u=((X-q[0,0])*C[1]-(Y-q[0,1])*C[0])/d; v=(A[0]*(Y-q[0,1])-A[1]*(X-q[0,0]))/d; k=(u>-.12)&(v>-.12)&(u+v<1.12); k&=~m[y0:y1,x0:x1]|((u>=0)&(v>=0)&(u+v<=1))
    W=np.stack([1-u-v,u,v],-1)[k].astype(np.float32); pos[Y[k],X[k]]=W@P[a]; nrm[Y[k],X[k]]=W@No[a]; m[Y[k],X[k]]=1
ys,xs=np.nonzero(m); p=pos[ys,xs]; w=np.abs(nrm[ys,xs])**4; w/=w.sum(1,keepdims=True)+1e-9
dx=np.zeros((N,N),np.float32); dx[:,1:]=np.linalg.norm(pos[:,1:]-pos[:,:-1],axis=-1); mm=m.copy(); mm[:,1:]&=m[:,:-1]; mpp=float(np.median(dx[mm&(dx>0)])); print('pele %d pontos, %.2f mm por ponto, %.0fs'%(len(ys),mpp*1000,time.time()-t0))
def le(pasta,mapa,metros):
    f=[f for f in os.listdir(D+'/'+pasta) if f.endswith('_'+mapa+'.jpg')][0]; l=min(2048,max(256,int(metros/mpp))); i=Image.open(D+'/'+pasta+'/'+f).convert('RGB').resize((l,l),Image.LANCZOS); return np.asarray(i).astype(np.float32)/255
def tri(T,metros,desl=0.):
    l=T.shape[0]; o=np.zeros((len(p),T.shape[2]),np.float32)
    for e,(a,c) in enumerate([(2,1),(0,2),(0,1)]):
        u=(p[:,a]+desl)/metros*l; v=(-p[:,c]+desl*1.7)/metros*l; iu=np.floor(u).astype(int); iv=np.floor(v).astype(int); fu=(u-iu)[:,None]; fv=(v-iv)[:,None]
        s=(T[iv%l,iu%l]*(1-fu)+T[iv%l,(iu+1)%l]*fu)*(1-fv)+(T[(iv+1)%l,iu%l]*(1-fu)+T[(iv+1)%l,(iu+1)%l]*fu)*fv; o+=s*w[:,e:e+1]
    return o
base=cor[ys,xs]; lum=base@np.float32([.3,.59,.11])
ruido=tri(le('animal_flesh_rkqos3p0_2k','Bump',2.3)[...,:1],2.3,.4)[:,0]; ruido=(ruido-ruido.mean())/ruido.std()
verm=np.clip((base[:,0]/(base[:,1]+.02)-1.18)/.55,0,1)                      # onde a receita quer carne viva ou sangue
sang=np.clip((base[:,0]/(base[:,1]+.02)-1.75)/.6,0,1); podre=np.clip(.03+.38*ruido,0,.8)*(1-verm)
def junta(mapa):
    a=tri(le('animal_flesh_rkqos3p0_2k',mapa,.7),.7); c=tri(le('rotten_animal_skin_rlsvazp0_2k',mapa,.8),.8,.23); v=tri(le('animal_flesh_rczrpxp0_2k',mapa,.55),.55,.11)
    return a,c,v
with ThreadPoolExecutor(3) as ex: (ca,cc,cv),(ba,bc,bv_),(ra,rc,rv)=ex.map(junta,['BaseColor','Bump','Roughness'])
def mix(a,c,v): x=a*(1-podre[:,None])+c*podre[:,None]; return x*(1-verm[:,None])+v*verm[:,None]
rel=lambda x: x/x.mean(0)
f=mix(rel(ca),rel(cc),rel(cv)); L=f@np.float32([.3,.59,.11]); g=np.clip(f*.75+L[:,None]*.25,.12,2.4)**1.15
nova=base*g; nova=nova*(1-.45*verm[:,None])+cv*np.float32([.80,.62,.58])*(lum/ .36)[:,None]**.6*(.45*verm[:,None])
nova=nova*(1-.6*sang[:,None])+np.float32([.23,.022,.018])*(.45+.9*rel(cv).mean(1,keepdims=True))*(.6*sang[:,None])
lava=np.clip((base[:,0]-.64)/.16,0,1)*np.clip((base[:,0]/(base[:,1]+.02)-1.7)/.4,0,1); nova=nova*(1-lava[:,None])+base*lava[:,None]
cor=cor.copy(); cor[ys,xs]=np.clip(nova,0,1); luz=np.zeros_like(cor); luz[ys,xs]=base*lava[:,None]
hh=mix(ba-ba.mean(),bc-bc.mean(),bv_-bv_.mean())[:,0]*.0125; H=np.zeros((N,N),np.float32); H[ys,xs]=hh
def grad(ax):
    a=np.roll(H,-1,ax)-np.roll(H,1,ax); ok=m&np.roll(m,-1,ax)&np.roll(m,1,ax)&(np.linalg.norm(np.roll(pos,-1,ax)-np.roll(pos,1,ax),axis=-1)<5*mpp); return np.where(ok,a,0)/(2*mpp)
v=nor*2-1; v[...,0]-=grad(1); v[...,1]+=grad(0)
r=mix(ra,rc,rv)[:,0]; fosco=no[ys,xs,1]>.9; no[ys,xs,1]=np.where(fosco,.97,np.clip(no[ys,xs,1]*.55+.45*r*.8-.16*sang-.05*verm,.16,.95))   # fundo de boca fica fosco: brilho lá dentro vira mancha branca
# --- metal: a peça repete a pintura, então o Fab entra no próprio quadro (700 pontos por metro na receita)
met=no[...,2]; k=(met>.03)&~m; esc=np.asarray(Image.open(D+'/heavily_scratched_metal_slnpaetc_8k_ue_raw/Textures/T_slnpaetc_8K_MR.png').convert('RGB').resize((2048,2048),1)).astype(np.float32)/255
rj=lambda q,l: np.asarray(Image.open([D+'/rusty/'+f for f in os.listdir(D+'/rusty') if f.endswith('K_'+q+'.jpg')][0]).convert('RGB').resize((l,l),1)).astype(np.float32)/255
yy,xx=np.nonzero(k); l=1024; er=esc[yy%2048,xx%2048,1]; er=(er-esc[...,1].mean())/(esc[...,1].std()+1e-6); fc=rj('BaseColor',l); fr=rj('Roughness',l)[...,0]; fb=rj('Bump',l)[...,0]; c0=cor[yy,xx]; lf=(fc@np.float32([.3,.59,.11])); lf=lf[yy%l,xx%l]/lf.mean()
fe=np.clip((c0[:,0]-c0[:,2]*1.02)/.09,0,1)*np.clip(met[yy,xx]<.41,0,1)       # onde a receita quer ferrugem
c1=c0*(np.clip(lf,.4,1.9)**.25*(1-.13*np.clip(er,-2.5,2.5)))[:,None]; c1=c1*(1-.6*fe[:,None])+fc[yy%l,xx%l]*np.float32([.62,.46,.36])*(.6*fe[:,None]); cor[yy,xx]=np.clip(c1,0,1)
no[yy,xx,1]=np.clip(no[yy,xx,1]+.055*er+.3*(fr[yy%l,xx%l]-fr.mean()),.2,.95)
hm=np.zeros((N,N),np.float32); hm[yy,xx]=fb[yy%l,xx%l]*.7-er*.12; 
for ax,(c,s) in ((1,(0,-1)),(0,(1,1))): ok=k&np.roll(k,1,ax)&np.roll(k,-1,ax); v[...,c]+=s*np.where(ok,np.roll(hm,-1,ax)-np.roll(hm,1,ax),0)*.5
v[...,2]=np.maximum(v[...,2],.25); v/=np.linalg.norm(v,axis=-1,keepdims=True)
# --- fecha: aumenta a borda das ilhas e escreve
def png(a,l,nm):
    i=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)); i=i if l==N else i.resize((l,l),Image.LANCZOS); o=io.BytesIO(); i.save(o,'PNG',compress_level=6); return o.getvalue()
with ThreadPoolExecutor(3) as ex: novas=list(ex.map(lambda q:png(*q),[(cor,N,'c'),(v*.5+.5,N,'n'),(no,N//2,'o')]))
for x,d in zip(j['images'],novas): bv[x['bufferView']]=d
if lava.sum()>50:                                                          # rachadura em brasa: mapa de luz própria
    d=png(luz,N//2,'l'); j['bufferViews'].append({'buffer':0,'byteLength':len(d)}); bv.append(d); j['images'].append({'bufferView':len(bv)-1,'mimeType':'image/png'}); j['textures'].append({'sampler':0,'source':len(j['images'])-1}); q=j['materials'][0]; q['emissiveTexture']={'index':len(j['textures'])-1}; q['emissiveFactor']=[1,1,1]
out=b''
for x,d in zip(j['bufferViews'],bv): out+=b'\0'*(-len(out)%4); x['byteOffset']=len(out); x['byteLength']=len(d); out+=bytes(d)
out+=b'\0'*(-len(out)%4); j['buffers'][0]['byteLength']=len(out); js=json.dumps(j,separators=(',',':')).encode(); js+=b' '*(-len(js)%4)
open(S,'wb').write(struct.pack('<III',0x46546c67,2,28+len(js)+len(out))+struct.pack('<II',len(js),0x4e4f534a)+js+struct.pack('<II',len(out),0x4e4942)+out); print('%s %.1f MB em %.0fs'%(S,os.path.getsize(S)/1e6,time.time()-t0))
