"""Luz da noite: postes, casas com gerador ligado (cômodos, janelas acesas, claridade na porta) -> game/w/luz.pngb (mapa: rg deslocamento até a lâmpada, b força, a altura) + luz.json"""
import json,math,os,sys,numpy as np
from PIL import Image
sys.path.insert(0,'tools'); import bl_porta_dados as DD
D=next(v for v in vars(DD).values() if isinstance(v,dict) and 'c_cabana' in v)
W=json.load(open('game/w/world.json')); S=1536.; N=2048; R=np.random.default_rng(14)
yy,xx=np.mgrid[0:N,0:N]; best=np.full((N,N),1e9); seg=np.full((N,N),1e9); O=np.zeros((N,N,4)); O[...,:2]=.5
def px(v): return (v/S+.5)*N
def luz(x,y,z,f,r):
    i0,i1=[int(np.clip(px(x+s*r),0,N)) for s in(-1,1)]; j0,j1=[int(np.clip(px(z+s*r),0,N)) for s in(-1,1)]; X=((np.arange(i0,i1)+.5)/N-.5)*S; Z=((np.arange(j0,j1)+.5)/N-.5)*S; dx=x-X[None,:]; dz=z-Z[:,None]; d=np.hypot(dx,dz); jan=(slice(j0,j1),slice(i0,i1)); b=best[jan]; g=seg[jan]; m=d<b; g[:]=np.where(m,b,np.minimum(g,d)); b[:]=np.minimum(b,d); w=np.clip((r-d)/(r*.35),0,1)
    q=O[jan]; q[...,0]=np.where(m,dx/40+.5,q[...,0]); q[...,1]=np.where(m,dz/40+.5,q[...,1]); q[...,2]=np.where(m,f*w,q[...,2]); q[...,3]=np.where(m,(y+10)/130,q[...,3])
ace=[]; quad=[]; halo=[]; sala=[]; nl=0
for i,p in enumerate(W['props']):
    n,x,y,z,a,s=p[:6]; ca,sa=math.cos(a),math.sin(a)
    if n=='lamp':
        if R.random()<.2: continue
        nl+=1; ace.append(i); h=y+3.27*s; halo.append([round(x,2),round(h,2),round(z,2),1.]); luz(x,h,z,1.,17)
    if n not in D or 'salas' not in D[n]: continue
    if R.random()>(.42 if n not in('c_fabrica','c_armazem') else .75): continue
    d=D[n]; e=d.get('esc',1.)*s; ace.append(i); mundo=lambda bx,by,bz:(x+(bx*ca-by*sa)*e,y+bz*e,z+(-bx*sa-by*ca)*e) # blender (x,y,z) -> jogo (x,z,-y), girado em Y
    for (ax,fora,den,u0,u1,z0,z1) in d.get('jan',[]):
        if R.random()<.25: continue
        u=(u0+u1)/2; sg=1 if fora>den else -1; k=fora+sg*.035; c=mundo(k,u,(z0+z1)/2) if ax=='x' else mundo(u,k,(z0+z1)/2); nx,ny=(sg,0) if ax=='x' else (0,sg); wx,wz=nx*ca-ny*sa,-nx*sa-ny*ca; quad.append([round(v,3) for v in(*c,math.atan2(wx,wz),(u1-u0)*e*.94,(z1-z0)*e*.94)])
    for v in d.get('vaos',[]):
        ax,fora,den,u0,u1,z0,z1=v[:7]
        if len(v)>7 and v[7]==0 and n not in('c_fabrica','c_armazem','c_galpao','c_casebre'): continue
        sg=1 if fora>den else -1; k=fora+sg*.5; u=(u0+u1)/2; c=mundo(k,u,z1+.25) if ax=='x' else mundo(u,k,z1+.25); luz(*c,.42,9); halo.append([round(c[0],2),round(c[1],2),round(c[2],2),.45])
    for (x0,x1,y0,y1,z0,z1,*_) in d['salas']: sala.append((n,mundo,x0,x1,y0,y1,z0,z1,e))
O[...,2]*=np.clip((seg-best)/1.6,0,1)
for n,m,x0,x1,y0,y1,z0,z1,e in sala: # cômodo aceso: manda dentro das paredes
    g=.75/e; lon=max(1,round((y1-y0)*e/9)); 
    for k in range(lon):
        a0=y0+(y1-y0)*k/lon; a1=y0+(y1-y0)*(k+1)/lon; c=m((x0+x1)/2,(a0+a1)/2,z1-.35/e); P=[m(X,Y,z0) for X in(x0-g,x1+g) for Y in((a0-g if k==0 else a0),(a1+g if k==lon-1 else a1))]; X=[q[0] for q in P]; Z=[q[2] for q in P]; i0,i1=int(px(min(X)))-1,int(px(max(X)))+2; j0,j1=int(px(min(Z)))-1,int(px(max(Z)))+2
        gx=((np.arange(i0,i1)+.5)/N-.5)*S; gz=((np.arange(j0,j1)+.5)/N-.5)*S; GX,GZ=np.meshgrid(gx,gz); o=np.array(m(0,0,0)); ex=(np.array(m(1,0,0))-o)[[0,2]]/e**2; ey=(np.array(m(0,1,0))-o)[[0,2]]/e**2; lx=(GX-o[0])*ex[0]+(GZ-o[2])*ex[1]; ly=(GX-o[0])*ey[0]+(GZ-o[2])*ey[1]
        M=(lx>x0-g)&(lx<x1+g)&(ly>(a0-g if k==0 else a0))&(ly<(a1+g if k==lon-1 else a1)); q=O[j0:j1,i0:i1]; q[M]=np.stack([(c[0]-GX)/40+.5,(c[2]-GZ)/40+.5,np.full(GX.shape,.62 if n!='c_fabrica' else .9),np.full(GX.shape,(c[1]+10)/130)],2)[M]
O=(np.clip(O,0,1)*255).round().astype(np.uint8); Image.fromarray(O,'RGBA').save('shots/_luz.png',optimize=True); os.replace('shots/_luz.png','game/w/luz.pngb'); json.dump({'acesas':ace,'janelas':quad,'halo':halo},open('game/w/luz.json','w'),separators=(',',':'))
print('postes',nl,'acesas',len(ace)-nl,'janelas',len(quad),'KB',os.path.getsize('game/w/luz.pngb')//1024)
