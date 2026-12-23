"""Cordilheira do fundo em camadas: morros de mata perto, maciço largo com neve atrás -> game/w/mount.bin"""
import math,os,numpy as np
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../game/w/'); rng=np.random.default_rng(11); Gd=rng.uniform(0,2*math.pi,(256,256))
def per(x,y): # ruído de gradiente
    i,j=np.floor(x).astype(int),np.floor(y).astype(int); a,b=x-i,y-j; f=lambda t:t*t*t*(t*(t*6-15)+10); g=lambda di,dj:np.cos(Gd[(i+di)%256,(j+dj)%256])*(a-di)+np.sin(Gd[(i+di)%256,(j+dj)%256])*(b-dj)
    u,v=f(a),f(b); return ((g(0,0)*(1-u)+g(1,0)*u)*(1-v)+(g(0,1)*(1-u)+g(1,1)*u)*v)*1.5
def fbm(x,z,L,o,gn=.5): return sum(per(x/L*2**k+17*k,z/L*2**k-9*k)*gn**k for k in range(o))
def crista(x,z,L,o): # cristas com erosão: detalhe só onde já é alto
    s=0.;w=1.;amp=1.;T=0.
    for k in range(o): n=(1-np.abs(per(x/L*2**k+31*k,z/L*2**k+7*k)))**2*w; s=s+n*amp; T+=amp; w=np.clip(n*1.6,0,1); amp*=.48
    return s/T
ss=lambda a,b,t:(lambda t:t*t*(3-2*t))(np.clip((t-a)/(b-a),0,1))
na,nr=300,46; A=np.linspace(math.radians(128),math.radians(332),na); r=np.linspace(0,1,nr); a,q=np.meshgrid(A,r); R=840+q**1.15*2700; x,z=np.cos(a)*R,np.sin(a)*R; ed=ss(math.radians(128),math.radians(162),a)*ss(math.radians(332),math.radians(292),a)
morro=(55+95*np.clip(fbm(x,z,620,4)+.45,0,1.4))*ss(840,1080,R)*(1-ss(1500,2000,R)*.55)
gr=ss(1350,2650,R)*(1-ss(3050,3540,R)*.8); mac=gr*(240+900*np.clip(crista(x,z,2700,7)-.22,0,1)**.8*(.45+.95*np.clip(fbm(x,z,1900,3)+.5,0,1))+70*fbm(x,z,420,4)) # maciço largo de cume quebrado, sem pico de barraca
h=(morro+mac)*ed-14; V=np.stack([x,h,z],2).astype('<f4'); np.concatenate([np.array([nr,na],'<f4'),V.ravel()]).tofile(O+'mount.bin'); print('OK serra',h.max().round(),'médio',h.mean().round())
