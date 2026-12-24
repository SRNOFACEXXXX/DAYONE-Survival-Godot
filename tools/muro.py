"""Muralha da 2.3: quadrado de 1520 m por dentro, uns 150 m de altura, 60 m de espessura, em placas de concreto desiguais. Lê sempre o mundo de src_assets/w22 (2.2), grava em game/w.
muro.py malha -> muro.bin + muro.json | muro.py pele [publico] -> muro_c.png (cor única de cada placa, 5,4 px por metro) + muro_m.png (R sombra, G oclusão, B planta)
muro.py detalhe -> muro_d.png/muro_dn.png (concreto de perto) | numero | pecas (Fab Standard: não publicar) | mundo -> clareira, trilha oeste, sombra real da muralha, mapa"""
import numpy as np,json,os,sys,io,math,glob
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R_=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/'; O=R_+'game/w/'; B22=R_+'src_assets/w22/'; FB=R_+'src_assets/dl/fab/'
F=760.; L2=2*F; ESP=60.; PX=8192/L2; VH=1024/PX; VX=13.; ALTP=96.; SUN=np.array([-.78,.455,.43]); SUN/=np.linalg.norm(SUN)
DEN=[(0,1),(-1,0),(0,-1),(1,0)]; LON=[(1,0),(0,1),(-1,0),(0,-1)] # lados N, L, S, O: para dentro e ao longo (x,z)
PORT={0:(329.,'01'),3:(62.,'02')} # lado: (posição ao longo, número)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def up(a,n): return np.asarray(Image.fromarray(a.astype(np.float32)).resize(n,Image.BICUBIC))
def w2(l,s,z): d,a=DEN[l],LON[l]; return -F*d[0]+a[0]*s+d[0]*z,-F*d[1]+a[1]*s+d[1]*z
def gf(a,s_): # borrão gaussiano separável, borda repetida
    r=int(s_*3); k=np.exp(-.5*(np.arange(-r,r+1)/s_)**2); k/=k.sum(); L=2**int(np.ceil(np.log2(a.shape[0]+4*r))); f=np.fft.rfft(k,L)
    for _ in range(2): p=np.pad(a,((r,r),(0,0)),'edge'); a=np.fft.irfft(np.fft.rfft(p,L,axis=0)*f[:,None],L,axis=0)[2*r:2*r+a.shape[0]].T
    return a.astype(np.float32)
def maximum_filter(a,q): return np.asarray(Image.fromarray(a.astype(np.float32)*255).convert('L').filter(ImageFilter.MaxFilter(q)),float)/255
def abre22(f): return np.asarray(Image.open(io.BytesIO(open(B22+f,'rb').read())))

H0=np.fromfile(B22+'height.bin','<f4').reshape(1025,1025); h22=lambda x,z:float(H0[int(np.clip((z+768)/1.5,0,1024)),int(np.clip((x+768)/1.5,0,1024))])
PISO={l:round(float(np.mean([h22(*w2(l,s+q,8)) for q in range(-8,9,4)])),2) for l,(s,_) in PORT.items()}
def lajes(): # a muralha inteira em placas: larguras, alturas, saliências e juntas nunca iguais
    out=[]
    for l in range(4):
        rng=np.random.default_rng(100+l); g=np.array([max(h22(*w2(l,s,4)),0) for s in np.arange(-F,F+1,4)]); gs=np.convolve(np.pad(g,60,'edge'),np.hanning(121)/np.hanning(121).sum(),'valid'); gx=np.arange(-F,F+1,4); cort=[-F]
        alvo=[]; 
        if l in PORT: sg=PORT[l][0]; alvo=[sg-VX-24,sg-VX,sg+VX,sg+VX+24]
        for fim in alvo+[F]:
            if fim in alvo[1:]: cort.append(fim); continue
            while fim-cort[-1]>1: r=fim-cort[-1]; w=float(rng.choice([rng.uniform(12,18),rng.uniform(19,29),rng.uniform(28,40)],p=[.28,.5,.22])); cort.append(fim if r<w+11 else round(cort[-1]+w,2))
        S=[]; niv=0.
        for i,(a,b) in enumerate(zip(cort[:-1],cort[1:])):
            m=(a+b)/2; ref=150+.92*float(np.interp(m,gx,gs)); 
            if rng.random()<.55: niv=float(rng.choice([-7,-4,-2,0,2,5,8]))
            top=ref+niv+rng.uniform(-.8,.8); d=float(rng.choice([0,.5,1.,1.7,2.6,4.2],p=[.24,.22,.2,.17,.11,.06])); base=min(h22(*w2(l,q,z)) for q in np.linspace(a,b,9) for z in(0,6))-5; base=max(base,-14.); tipo='laje'
            if l in PORT:
                if abs(m-PORT[l][0])<1: tipo='verga'; base=PISO[l]+ALTP; top=ref+1; d=1.4
                elif abs(abs(m-PORT[l][0])-VX-12)<1: tipo='batente'; top=ref+13; d=7.
            y=top; bl=[]; ho=float(rng.choice([16,24,34,48]))
            while y-base>1:
                hh=ho*rng.uniform(.6,1.4) if rng.random()<.8 else rng.uniform(9,14); y0=y-hh
                if y0-base<9: y0=base
                bl.append([round(y0,2),round(y,2),round(float(rng.choice([0,.12,-.2,.35,-.5],p=[.4,.2,.16,.14,.1])),2)]); y=y0
            q=None
            if tipo=='laje' and rng.random()<.13: k=rng.integers(3); n=9; t=np.linspace(0,1,n); amp=rng.uniform(5,17); q=amp*(ss(.25,1.,t) if k==0 else ss(.75,0.,t) if k==1 else np.exp(-((t-.5)/.22)**2)); q=np.maximum(q+(q>1)*rng.uniform(-2.2,2.2,n),0).round(2).tolist()
            S.append(dict(l=l,a=a,b=b,top=round(top,2),d=d,base=base,bl=bl,q=q,t=tipo))
        out.append(S)
    return out
# ------------------------------------------------------------------ malha
class M: # vértice: pos, normal, uv na cor única, (tipo, oclusão). tipo: 0 concreto, 2 aço, 3 vão escuro, 4 lâmpada, 6 folha pintada
    def __init__(s,l,top,off=0.): s.t=[]; s.l=l; s.top=top; s.off=off; s.cu=0.
    def uv(s,p,n): # a lateral continua o desenho da frente em vez de esticar
        u=p[0]+s.off; v=p[1]
        if abs(n[0])>.7: u+=(s.zf-p[2])*(-1 if n[0]>0 else 1)
        elif abs(n[1])>.7: v=p[1]-(s.zf-p[2])*.9
        return min(max((u+F)/L2,.0002),.9998),(s.l+min(max((s.top+3-v)/VH,.003),.997))/4
    zf=0.
    def tri(s,a,b,c,n,o=0.,ao=1.):
        a,b,c=[np.array(q,float) for q in(a,b,c)]; m=np.cross(b-a,c-a); k=np.linalg.norm(m); ao=list(ao) if hasattr(ao,'__len__') else [ao]*3
        if k<1e-5: return
        if np.dot(m,n)>0: b,c=c,b; ao=[ao[0],ao[2],ao[1]]; m=-m
        N=-m/k
        for p,w in zip((a,b,c),ao): s.t.append((*p,*N,*s.uv(p,N),o,w))
    def quad(s,a,b,c,d,n,o=0.,ao=1.): q=list(ao) if hasattr(ao,'__len__') else [ao]*4; s.tri(a,b,c,n,o,(q[0],q[1],q[2])); s.tri(a,c,d,n,o,(q[0],q[2],q[3]))
    def caixa(s,x0,x1,y0,y1,z0,z1,o=0.,fundo=True,ao=1.):
        p=lambda i,j,k:((x0,x1)[i],(y0,y1)[j],(z0,z1)[k]); z=s.zf; s.zf=z1
        s.quad(p(0,0,1),p(1,0,1),p(1,1,1),p(0,1,1),(0,0,1),o,ao); s.quad(p(0,0,0),p(0,0,1),p(0,1,1),p(0,1,0),(-1,0,0),o,ao*.9); s.quad(p(1,0,0),p(1,0,1),p(1,1,1),p(1,1,0),(1,0,0),o,ao*.9); s.quad(p(0,1,0),p(1,1,0),p(1,1,1),p(0,1,1),(0,1,0),o,ao); s.quad(p(0,0,0),p(1,0,0),p(1,1,0),p(0,1,0),(0,0,-1),o,ao*.8)
        if fundo: s.quad(p(0,0,0),p(1,0,0),p(1,0,1),p(0,0,1),(0,-1,0),o,ao*.5)
        s.zf=z
def bloco(m,rng,S,b,perto): # bloco com quina quebrada: contorno irregular, chanfro, lateral
    y0,y1,dd=b; g=.32 if S['t']!='batente' else .15; x0,x1=S['a']+g,S['b']-g; z=S['d']+dd; m.zf=z; topo=y1==S['bl'][0][1]; w=x1-x0; cr=(lambda x:y1-float(np.interp((x-x0)/w,np.linspace(0,1,len(S['q'])),S['q']))) if topo and S['q'] else (lambda x:y1)
    nx=max(1,int(w/(4.6 if perto else 99))) if not(topo and S['q']) else 8; ny=max(1,int((y1-y0)/(5.5 if perto else 99))); yy=lambda x,t:y0+(min(cr(x),y1)-y0)*t; X=np.linspace(x0,x1,nx+1)
    P=[(x,yy(x,0),0,1) for x in X[:-1]]+[(x1,yy(x1,t),-1,0) for t in np.linspace(0,1,ny+1)[:-1]]+[(x,yy(x,1),0,-1) for x in X[::-1][:-1]]+[(x0,yy(x0,t),1,0) for t in np.linspace(1,0,ny+1)[:-1]]
    n=len(P); cx=(x0+x1)/2; cy=(y0+yy(cx,1))/2
    if not perto: Q=[(x,y,z) for x,y,_,_ in P]; E=Q
    else:
        c=[float(rng.choice([rng.uniform(.10,.25),rng.uniform(.3,.7),rng.uniform(.9,2.1)],p=[.72,.21,.07])) for _ in P]; Q=[];E=[]
        for (x,y,ix,iy),k in zip(P,c):
            canto=(x in(x0,x1)) and abs(abs(y-y0))<1e-6 or (x in(x0,x1)) and abs(y-yy(x,1))<1e-6; vx=ix or (np.sign(cx-x) if canto else 0); vy=iy or (np.sign(cy-y) if canto else 0); Q.append((x+vx*k,y+vy*k,z)); E.append((x,y,z-k*.75))
    for i in range(n):
        j=(i+1)%n; mx,my=(P[i][0]+P[j][0])/2-cx,(P[i][1]+P[j][1])/2-cy; nn=np.array([P[j][1]-P[i][1],-(P[j][0]-P[i][0]),0]); nn/=max(np.linalg.norm(nn),1e-6)
        m.tri((cx,cy,z),Q[i],Q[j],(0,0,1),0.)
        if perto: m.quad(E[i],E[j],Q[j],Q[i],(nn[0]*.7,nn[1]*.7,.7),0.,[.7,.7,.95,.95])
        fz=-5.5 if abs(nn[0])>.5 or (topo and nn[1]>.3) else z-1.4; m.quad(E[i],E[j],(P[j][0],P[j][1],fz),(P[i][0],P[i][1],fz),nn,0.,[.75,.75,.16,.16] if nn[1]<.3 else .95)
def corpo(m,S): # miolo atrás das placas
    a,b=S['a'],S['b']; t=S['top']-(1.2 if not S['q'] else 1.2+max(S['q'])*.8); m.zf=-5.; y=S['base']; m.quad((a,y,-5.),(b,y,-5.),(b,t,-5.),(a,t,-5.),(0,0,1),3.,.12 if not S['q'] else .5); m.quad((a,t,-5.),(b,t,-5.),(b,t,-ESP),(a,t,-ESP),(0,1,0),0.); m.quad((a,y,-ESP),(b,y,-ESP),(b,t,-ESP),(a,t,-ESP),(0,0,-1),0.)
    for x,n in((a,-1),(b,1)): m.quad((x,max(y,t-26),-5.),(x,max(y,t-26),-ESP),(x,t,-ESP),(x,t,-5.),(n,0,0),0.,.8)
def folha(m,s,g,h,z,ao=1.,o=6.): # folha do portão: concreto armado com moldura e dentes de aço
    x0,x1=(-VX-1,-.10) if s<0 else(.10,VX+1); m.zf=z; m.caixa(x0,x1,g-.6,h+1,z-3,z,o,True,ao); e=-.10 if s<0 else .10
    for y in(g,g+31,g+63.5,h-3): m.caixa(x0,x1,y,y+1.7,z,z+.8,2.,True,ao)
    m.caixa(min(e,e+s*1.5),max(e,e+s*1.5),g,h,z,z+1.1,2.,True,ao)
    for y in(g+7,g+16,g+68,g+77,g+87): m.caixa(min(e,e+s*4.4),max(e,e+s*4.4),y,y+2.6,z+.8,z+1.7,2.,True,ao)
    if s>0: m.caixa(3.2,4.5,g,g+2.3,z,z+.25,3.,True,ao*.6) # porta de gente: dá a escala
def portal(l): # vão, corredor e fundo lacrado, em coordenadas do portão
    s,num=PORT[l]; g=PISO[l]; S=next(q for q in LJ[l] if q['t']=='batente'); m=M(l,S['top'],s); h=g+ALTP; zp=7.; m.zf=zp
    for k in(-1,1):
        m.quad((k*VX,g-2,zp),(k*VX,g-2,-ESP),(k*VX,h,-ESP),(k*VX,h,zp),(-k,0,0),0.,[1,.16,.16,1])
        for i in range(6): y=g+10+i*15; a,b=sorted((k*(VX-.02),k*(VX+.3))); m.caixa(a,b,y,y+3.2,-4.6,-1.4,3.,True,.3); m.caixa(min(k*VX,k*(VX-.7)),max(k*VX,k*(VX-.7)),y+3.4,y+4.4,-5,-1,2.,True,.7) # encaixes das trancas
        for i in range(3): z=-16-i*15; m.caixa(min(k*VX,k*(VX-1.4)),max(k*VX,k*(VX-1.4)),g-1,h,z-3,z,0.,True,.42)
        m.caixa(min(k*(VX+3.6),k*(VX+4.4)),max(k*(VX+3.6),k*(VX+4.4)),g+9,g+9.8,zp,zp+.7,4.); m.caixa(min(k*(VX+3.2),k*(VX+4.8)),max(k*(VX+3.2),k*(VX+4.8)),g+8.6,g+10.2,zp-.2,zp+.35,2.)
    m.quad((-VX,h,2),(VX,h,2),(VX,h,-ESP),(-VX,h,-ESP),(0,-1,0),0.,[.6,.6,.08,.08])
    for z0,z1,a0,a1 in((zp+4,-2,1,.8),(-2,-20,.8,.4),(-20,-ESP,.4,.16)): m.quad((-VX,g+.04,z0),(VX,g+.04,z0),(VX,g+.04,z1),(-VX,g+.04,z1),(0,1,0),0.,[a0,a0,a1,a1])
    for k in(-1,1): folha(m,k,g,h,-52,.32,0.)
    return m
SPR={k:np.array(v)/700. for k,v in dict(A=(250,402,592,700),B=(40,68,400,335),C=(405,225,692,395),D=(5,165,187,325),E=(425,35,700,215),F=(5,325,380,402),G=(10,385,152,532),H=(0,538,242,700)).items()}
def hera(SL,rng): # hera de verdade em 3D: cortina no topo, touceiras na crista, trepadeira no pé
    V=[]
    def faixa(pts,larg,k,fx,fy,luz): # pts: linha central de cima para baixo (x,y,z); larg em x
        u0,v0,u1,v1=SPR[k]; n=len(pts); u0,u1=(u1,u0) if fx else (u0,u1); v0,v1=(v1,v0) if fy else (v0,v1)
        for i in range(n-1):
            (xa,ya,za),(xb,yb,zb)=pts[i],pts[i+1]; ta,tb=i/(n-1),(i+1)/(n-1); q=[(xa-larg/2,ya,za,u0,v0+(v1-v0)*ta),(xa+larg/2,ya,za,u1,v0+(v1-v0)*ta),(xb+larg/2,yb,zb,u1,v0+(v1-v0)*tb),(xb-larg/2,yb,zb,u0,v0+(v1-v0)*tb)]; ny=.75 if abs(za-zb)>abs(ya-yb) else .25; N=(0,ny,math.sqrt(1-ny*ny))
            for j in(0,1,2,0,2,3): V.append((*q[j][:3],*N,q[j][3],q[j][4],luz,1.))
    for S in SL:
        a,b,z=S['a'],S['b'],S['d']; dens=rng.uniform(.15,1.35)
        cr=lambda x:S['top']-(float(np.interp((x-a)/(b-a),np.linspace(0,1,len(S['q'])),S['q'])) if S['q'] else 0)
        for _ in range(int((b-a)/3.1*dens+.5)): x=rng.uniform(a+2,b-2); y=cr(x); w=rng.uniform(6,11); c=rng.uniform(4,13)*(.6+.6*dens); faixa([(x,y+.25,z-3.5),(x,y+rng.uniform(.3,.9),z+.35),(x+rng.uniform(-.4,.4),y-c*.5,z+.55),(x+rng.uniform(-.8,.8),y-c,z+.2)],w,str(rng.choice(['A','A','B'])),rng.random()<.5,False,rng.uniform(.65,1.15))
        for _ in range(int((b-a)/3.4*dens+.6)): x=rng.uniform(a+1,b-1); y=cr(x); e=rng.uniform(2.4,6); zz=z-rng.uniform(.5,5); faixa([(x,y+e*.72,zz-.4),(x,y-e*.28,zz+.2)],e*1.5,str(rng.choice(['C','E','H','G'])),rng.random()<.5,False,rng.uniform(.6,1.1))
        if S['t']=='verga': continue
        d2=rng.uniform(.2,1.4)
        for _ in range(int((b-a)/3.*d2)):
            x=rng.uniform(a+2,b-2); X,Zz=w2(S['l'],x,z+1); g=h22(X,Zz)
            if g<.6: continue
            e=rng.uniform(3.5,9.5); y=g+(rng.uniform(0,9)*rng.random() if rng.random()<.5 else 0); faixa([(x,y+e*.92,z+.22),(x,y-e*.08,z+.42)],e*1.35,str(rng.choice(['C','H','E','A','D'])),rng.random()<.5,False,rng.uniform(.6,1.1))
    return V
def malha():
    D={}; T=[]; J={'f':F,'esp':ESP,'vx':VX,'alt':ALTP,'port':[],'ped':[],'lajes':[],'vig':[]}
    fe=lambda t:(lambda a:np.unique(np.round(a,4),axis=0,return_inverse=True))(np.array(t,'<f4'))
    for l in range(4):
        rng=np.random.default_rng(500+l); SL=LJ[l]; grupos={}
        for S in SL: grupos.setdefault(int(((S['a']+S['b'])/2+F)//95),[]).append(S)
        for k,G in grupos.items():
            c=round(sum(S['a']+S['b'] for S in G)/len(G)/2,1)
            for perto in(1,0):
                t=[]
                for S in G:
                    m=M(l,S['top']); [bloco(m,rng,S,b,perto) for b in S['bl']]; corpo(m,S); t+=m.t
                D[f'{l}_{k}'+('' if perto else '_l')]=t
            D[f'{l}_{k}_h']=hera(G,rng); J['ped'].append([l,f'{l}_{k}'])
        J['lajes']+=[[l,S['a'],S['b'],S['top'],S['d'],S['base'],S['t']] for S in SL]; n=0
        for i,S in enumerate(SL): # vigias na crista: cabine recuada com holofote
            if S['t']=='laje' and not S['q'] and S['b']-S['a']>19 and i%8==3: J['vig'].append([l,round((S['a']+S['b'])/2,1),S['top']])
        if l in PORT:
            s,num=PORT[l]; g=PISO[l]; J['port'].append([l,s,num,g]); D['p'+num]=portal(l).t; ref=next(q for q in SL if q['t']=='batente')['top']
            for k,nm in((-1,'e'),(1,'d')): m=M(l,ref,s); folha(m,k,g,g+ALTP,-.5); D[f'f{num}{nm}']=m.t
    m=M(0,150.); m.zf=-7; m.caixa(-4.5,4.5,-2,5.6,-15,-7); m.caixa(-5.4,5.4,5.6,6.4,-16,-6); m.caixa(-3.6,3.6,2.6,4.6,-7.05,-6.95,3.,True,.2); m.caixa(-1.2,1.2,6.4,8.6,-10,-8,2.); m.caixa(3.4,3.7,6.4,17,-13,-12.7,2.); m.caixa(3.3,3.8,17,17.5,-13.1,-12.6,4.); D['vigia']=m.t
    vb=b'';ib=b'';nv=ni=0; J['malha']={}
    for n,t in D.items(): V,ix=fe(t); ix=ix.ravel().astype('<i4'); J['malha'][n]=[nv,len(V),ni,len(ix)]; vb+=V.astype('<f4').tobytes(); ib+=ix.tobytes(); nv+=len(V); ni+=len(ix)
    J['nv']=nv; J['pecas']=espalha(); open(O+'muro.bin','wb').write(vb+ib); json.dump(J,open(O+'muro.json','w')); tri=lambda f:sum(v[3]//3 for n,v in J['malha'].items() if f(n)); print('malha placas',len(J['lajes']),'tri perto',tri(lambda n:n[1]=='_' and n[-1] not in 'lh'),'longe',tri(lambda n:n.endswith('_l')),'hera',tri(lambda n:n.endswith('_h')),'MB',len(vb+ib)/1e6,'portoes',J['port'],'topo',min(q[3] for q in J['lajes']),max(q[3] for q in J['lajes']))
def espalha(): # peças escaneadas do Fab ao pé da muralha, mais onde a crista caiu
    rng=np.random.default_rng(12); L=[]; N=['entulho','ruina','barreira','fundacao','forro','pilar']
    for l in range(4):
        for S in LJ[l]:
            if S['t']!='laje': continue
            for _ in range(rng.integers(5,9) if S['q'] else int(rng.random()<.45)+int(rng.random()<.2)):
                x,z=w2(l,rng.uniform(S['a'],S['b']),S['d']+rng.uniform(1,16 if S['q'] else 5)); g=h22(x,z)
                if g<-3.5: continue
                e=rng.uniform(2.2,5.5)*(1.25 if S['q'] else .7); L.append([str(rng.choice(N,p=[.36,.18,.12,.12,.12,.10])),x,-999,z,rng.uniform(0,6.28),rng.uniform(-.25,.25),rng.uniform(-.25,.25),e,e,e])
    return [[p[0]]+[round(float(v),3) for v in p[1:]] for p in L]
# ------------------------------------------------------------------ pele: cor única, 4 faixas de 8192 x 1024
def abre(p,n=None): im=Image.open(p).convert('RGB'); return np.asarray(im.resize((n,n),Image.LANCZOS) if n else im,np.float32)
def ruf(rng,cx,cy,o=4): # ruído 8192x1024 em células de ~cx,cy metros
    s=np.zeros((1024,8192),np.float32); A=1.;T=0
    for i in range(o): a=max(int(L2/cx*2**i),3); b=max(int(VH/cy*2**i),3); s+=up(rng.uniform(-1,1,(min(b,1024),min(a,8192))),(8192,1024))*A; T+=A; A*=.55
    return s/T
def ramos(): # ramos montados com a folha CC-BY, para a versão pública
    rng=np.random.default_rng(3); A=Image.new('RGBA',(2048,2048)); f=Image.open(R_+'game/a/tex/f_hera_a.png').convert('RGBA'); F_=[f.resize((z,z),Image.LANCZOS).rotate(a,Image.BICUBIC,True) for z in(48,62,78) for a in range(-60,61,20)]
    for v in SPR.values():
        x0,y0,x1,y1=v*2048
        for _ in range(int((x1-x0)*(y1-y0)/1500)): t=rng.normal(.5,.19,2); q=F_[int(rng.integers(len(F_)))]; A.alpha_composite(q,(int(np.clip(x0+(x1-x0)*t[0]-39,0,1960)),int(np.clip(y0+(y1-y0)*t[1]-39,0,1960))))
    return A
def pele_lado(l,pub):
    at=abre(R_+'game/a/tex/muro_a.png'); src=[at[j*1024:j*1024+1024,i*1024:i*1024+1024] for j in(0,1) for i in range(4)]; f2=lambda n:abre(glob.glob(FB+f'muro2/{n}/*BaseColor*')[0],1024)
    if not pub: src+=[f2('velho')]*3+[f2('dano')]*2+[f2('musgo')]*2
    src=[im.mean(2,keepdims=True)*.70+im*.30 for im in src]; src=[Image.fromarray(np.clip(im/im.mean()*104*np.array([1.03,1.0,.93]),0,255).astype('u1')) for im in src]; mus=[a/a.mean()*62 for a in((f2('musgo'),f2('mofo')) if not pub else (src and [np.asarray(src[2],np.float32)*[.8,1,.5],np.asarray(src[5],np.float32)*[.9,1,.45]]))]
    he=Image.open(R_+'game/a/tex/hera_p_a.png').convert('RGBA') if not pub else ramos(); hs={k:he.crop([int(c*2048) for c in v]) for k,v in SPR.items()}
    if 1:
        rng=np.random.default_rng(900+l); im=Image.new('RGB',(8192,1024),(70,68,62)); D=np.full((1024,8192),-5.5,np.float32); junta=np.zeros((1024,8192),np.float32); fonte=np.zeros((1024,8192),np.float32); cx=lambda s:int(round((s+F)*PX)); tom=1.; geo=[]
        for S in LJ[l]:
            a,b=cx(S['a']),cx(S['b']); tom=.6*tom+.4*rng.uniform(.62,1.30); inteiro=rng.random()<.78; sc=src[int(rng.integers(len(src)))]; ry=lambda y:int(np.clip(round((S['top']+3-y)*PX),0,1024)); geo.append((a,b,S))
            y1=0; Bs=[[S['bl'][-1][1]-ALTP-20 if S['t']=='verga' else -99,S['bl'][-1][0],0]] if S['t']=='verga' else []
            for y0_,y1_,dd in S['bl']+Bs:
                r0,r1=ry(y1_),ry(y0_) if y0_>S['base']+.1 or S['t']=='verga' else 1024
                if y1_==S['top']: r0=0
                if r1<=r0: continue
                if not inteiro: sc=src[int(rng.integers(len(src)))]
                w,h=b-a,r1-r0; f=rng.uniform(.62,1.); cw=1024*f*min(1,w/h); ch=1024*f*min(1,h/w); x=rng.uniform(0,1024-cw); y=rng.uniform(0,1024-ch); p=sc.resize((w,h),Image.LANCZOS,(x,y,x+cw,y+ch)); p=p.transpose(Image.FLIP_LEFT_RIGHT) if rng.random()<.5 else p; q=np.asarray(p,np.float32); m=q.mean(); q=(m+(q-m)*rng.uniform(.8,1.25))*tom*rng.uniform(.91,1.08)*np.array([1+rng.uniform(-.01,.025),1,1-rng.uniform(.0,.04)]); im.paste(Image.fromarray(np.clip(q,0,255).astype('u1')),(a,r0)); D[r0:r1,a+2:b-1]=S['d']+dd; j=rng.uniform(.25,1.)*(rng.random(w)>.10); junta[max(r1-1,0):r1+1,a:b]=j; fonte[r1:r1+2,a:b]=rng.uniform(.1,.8)
            junta[:,max(a-1,0):a+1]=1; junta[:,max(b-1,0):b+1]=1; fonte[ry(S['top']):ry(S['top'])+3,a:b]=rng.uniform(.5,1.5)
        A=np.asarray(im,np.float32).copy(); fino=ruf(rng,1.2,1.2,2); gr=ruf(rng,70,40,5); med=ruf(rng,9,34,5); col=np.repeat(ruf(rng,3.2,400,4)[:1],1024,0); E=np.zeros_like(D); s=np.zeros(8192,np.float32); pin=(rng.random(D.shape)>.99985)*rng.uniform(.5,2.2,D.shape); fo=fonte*np.clip(col*2.4+.25,0,1.8)+pin; dec=np.exp(-1/(PX*(9+38*np.clip(col[0]+.4,0,1))))
        for j in range(1024): s=s*dec+fo[j]*.34; s=s*.86+.07*(np.roll(s,1)+np.roll(s,-1)) if j%7==0 else s; E[j]=s
        E=(1-np.exp(-E))*(.75+.5*fino); y01=np.linspace(0,1,1024)[:,None]; sombra=[1.,.7,1.35,1.3][l]
        A*=(1+.20*gr+.10*med)[...,None]; A*=(1-np.clip(E,0,1)*.52)[...,None]*[1,.985,.95]; sal=ss(.35,.6,ruf(rng,9,26,4)+.25*gr)*(1-E); A=A+(np.array([150,148,138])-A)*(sal*.30)[...,None]
        fe=ss(.42,.62,ruf(rng,6,60,3)+.3*E)*ss(.1,.5,E); A=A*(1-.45*fe[...,None])+np.array([92,58,36])*.45*fe[...,None]
        mo=np.clip(ss(.08,.42,med*1.05+gr*.55+E*.34+.30*ss(.45,1.,y01)+.24*ss(.16,0,y01)-.14)*sombra,0,1); lu=A.mean(2)/100; mo=ss(.18,.62,mo*(.75+.7*fino)+.30*(1.-lu))[...,None]*.78; TT=[np.tile(np.asarray(Image.fromarray(np.clip(t,0,255).astype('u1')).resize((z,z),Image.LANCZOS),np.float32),(1024//z+1,8192//z+1,1))[:1024,:8192] for t,z in zip(mus,(431,337))]; qm=ss(-.1,.1,ruf(rng,40,30,3))[...,None]; T=TT[0]*qm+TT[1]*(1-qm); A=A*(1-mo)+T*(.75+.35*gr[...,None])*mo
        A*=(1-junta*.62)[...,None]
        # hera pintada folha a folha, com sombra, presa à placa
        I=Image.fromarray(np.clip(A,0,255).astype('u1')); PL=Image.new('L',(8192,1024),0); nr=np.interp(np.arange(8192),np.linspace(0,8191,130),rng.uniform(-1,1,130)); nb=np.interp(np.arange(8192),np.linspace(0,8191,170),rng.uniform(-1,1,170)); tot=0; cache={}
        def cola(k,z,g,lu,x,y,a,b):
            nonlocal tot
            q=(k,z//5,g//30,int(lu*6))
            if q not in cache:
                p=hs[k]; r=max(z,8)/max(p.size); p=p.resize((max(int(p.size[0]*r),3),max(int(p.size[1]*r),3)),Image.BOX).rotate(g//30*30,Image.BILINEAR,True); r_,g_,b_,al=p.split(); al=al.point(lambda v:min(255,int(v*1.55))); rgb=Image.merge('RGB',[c.point(lambda v,m=m:int(min(255,v*m*lu))) for c,m in((r_,.74),(g_,.66),(b_,.70))]); cache[q]=(rgb,al,al.point(lambda v:int(v*.5)),Image.new('RGB',p.size,(14,14,10)))
            rgb,al,so,pr=cache[q]; x=int(np.clip(x,a+al.size[0]*.35,max(b-al.size[0]*.35,a+al.size[0]*.35+1))-al.size[0]/2); y=int(y-al.size[1]/2); I.paste(pr,(x+1,y+2),so); I.paste(rgb,(x,y),al); PL.paste(255,(x,y),al); tot+=1
        for a,b,S in geo:
            r0=int(3*PX); w=b-a; pe=[h22(*w2(l,S['a']+(S['b']-S['a'])*t,S['d']+1)) for t in(.1,.5,.9)]; rp=int(np.clip((S['top']+3-max(np.mean(pe),0))*PX,0,1023)); mar=np.mean(pe)<0
            for _ in range(int(w*rng.uniform(.35,2.1))): # cortinas que caem
                x=rng.uniform(a,b); L=max(0,nr[int(x)%8192]*.75+.42)*rng.uniform(20,330); y=r0+L*rng.random()**1.15; cola(str(rng.choice(['F','C','D','H','G','E'])),int(rng.uniform(11,30)),int(rng.integers(360)),rng.uniform(.55,1.25),x,y,a,b)
            for _ in range(int(w*rng.uniform(.0,.030)+.5)): # cipó: linha comprida e fina
                x=rng.uniform(a+6,b-6); y=float(r0+rng.uniform(0,260)); 
                for _ in range(int(rng.uniform(12,46))): y+=rng.uniform(3,7); x+=rng.uniform(-2.4,2.4); cola(str(rng.choice(['G','D','C'])),int(rng.uniform(8,17)),int(rng.integers(360)),rng.uniform(.5,1.1),x,y,a,b)
            if not mar and S['t']!='verga':
                for _ in range(int(w*rng.uniform(.4,2.))): x=rng.uniform(a,b); L=max(0,nb[int(x)%8192]*.8+.5)*rng.uniform(15,210); y=rp-L*rng.random()**1.5; cola(str(rng.choice(['F','C','E','H','D'])),int(rng.uniform(10,28)),int(rng.integers(360)),rng.uniform(.5,1.15),x,y,a,b)
        A=np.asarray(I,np.float32); pl=np.asarray(PL,np.float32)/255
        for a,b,S in geo: # algas e linha d'água no mar
            if np.mean([h22(*w2(l,q,2)) for q in(S['a'],S['b'])])<0: y=S['top']+3-np.arange(1024)/PX; k=(ss(5.5,1.,y[:,None]+2.2*med[:,a:b])*.85)[...,None]; A[:,a:b]=A[:,a:b]*(1-k)+np.array([30,36,24])*k
        C=np.clip(A,0,255).astype('u1')
        # sombra do sol e oclusão a partir das saliências
        d=D[::2,::2]; sl=np.array([SUN[0]*LON[l][0]+SUN[2]*LON[l][1],SUN[1],SUN[0]*DEN[l][0]+SUN[2]*DEN[l][1]]); S_=np.ones_like(d)
        if sl[2]>.05:
            for i in range(1,64): t=i*.55; k=t*sl[2]; ox=int(round(t*sl[0]*PX/2)); oy=int(round(t*sl[1]*PX/2)); e=np.roll(d,-ox,1); e=np.vstack([np.full((oy,d.shape[1]),-9.),e[:512-oy]]) if oy else e; S_=np.where(e>d+k+.03,0,S_)
        ao=np.clip(1+(d-gblur(d,7))*.16,.35,1.12)*np.clip(1+(d-gblur(d,2))*.13,.4,1.); q=np.stack([gblur(S_,.7),np.clip(ao,0,1),np.asarray(PL.resize((4096,512),Image.BOX),np.float32)/255],2); K=(np.clip(q,0,1)*255).astype('u1'); print('lado',l,'folhagem',tot,'cor media',A.mean((0,1)).round(0)); return C,K
def pele():
    from concurrent.futures import ProcessPoolExecutor
    pub='publico' in sys.argv
    with ProcessPoolExecutor(2) as ex: Q=list(ex.map(pele_lado,range(4),[pub]*4))
    C=np.vstack([q[0] for q in Q]); K=np.vstack([q[1] for q in Q])
    n='muro_c' if not pub else 'muro_c_pub'; Image.fromarray(C).save(R_+('game/a/tex/' if not pub else 'src_assets/')+n+'.png',compress_level=3); Image.fromarray(K).save(R_+('game/a/tex/muro_m.png' if not pub else 'src_assets/muro_m_pub.png')); Image.fromarray(C[:1024]).resize((4096,512)).crop((2200,0,4096,512)).save(R_+'shots/pele.jpg',quality=90)
def gblur(a,s): return np.asarray(Image.fromarray(a.astype(np.float32)).resize((max(int(a.shape[1]/max(s/1.2,1)),1),max(int(a.shape[0]/max(s/1.2,1)),1)),Image.BOX).resize((a.shape[1],a.shape[0]),Image.BICUBIC)) if s>1 else (a*2+np.roll(a,1,1)+np.roll(a,-1,1)+np.roll(a,1,0)+np.roll(a,-1,0))/6
def detalhe(): # concreto de perto: contraste do escaneado sem o tom, que vem da cor única. RGB do velho, A do dano
    pub='publico' in sys.argv; p=lambda n,k:glob.glob(FB+f'muro2/{n}/*{k}*')[0]
    if pub: a=abre(R_+'game/a/tex/muro_a.png')[:1024,1024:2048]; n=abre(R_+'game/a/tex/muro_n.png'); k=n.shape[0]//2; n=n[:k,k:2*k]; b=a.mean(2)
    else: a=abre(p('velho','BaseColor')); n=abre(p('velho','Normal')); b=abre(p('dano','BaseColor'),2048).mean(2); ao=abre(p('velho','_AO')).mean(2)/255; a=a*(.45+.55*ao)[...,None]
    q=np.dstack([a/a.mean((0,1))*110,(b/b.mean()*110)]); s_=R_+('game/a/tex/' if not pub else 'src_assets/'); x='_pub' if pub else ''; Image.fromarray(np.clip(q,0,255).astype('u1'),'RGBA').save(s_+f'muro_d{x}.png'); Image.fromarray(n.astype('u1')).save(s_+f'muro_dn{x}.png'); print('detalhe ok')
def pecas():
    N=['entulho','ruina','barreira','fundacao','forro','viga','pilar']; import glob; A=Image.new('RGB',(4096,2048)); vb=b'';J={};nv=0
    for i,n in enumerate(N+['porta']):
        d=R_+'src_assets/dl/fab/muro/'+n; f=[q for q in glob.glob(d+'/**/*BaseColor*',recursive=True)][0]; q=[x for x in glob.glob(d+'/**/*_AO*',recursive=True)]; c=np.asarray(Image.open(f).convert('RGB').resize((1024,1024),Image.LANCZOS),float)
        if q: c=c*(.35+.65*np.asarray(Image.open(q[0]).convert('L').resize((1024,1024)),float)[...,None]/255)
        if n!='porta' and n!='viga': m=c[c.sum(2)>30].mean(0); c=c*(.5+.5*np.array([128,127,122])/m) # aproxima do tom da muralha
        A.paste(Image.fromarray(np.clip(c,0,255).astype('u1')),((i%4)*1024,(i//4)*1024))
        if n=='porta': continue
        z=np.load(d+'.npz'); p=z['p'].copy(); q=p.reshape(-1,3); p=p-[(q[:,0].min()+q[:,0].max())/2,q[:,1].min(),(q[:,2].min()+q[:,2].max())/2]; u=z['u']%1.0; u[...,1]=1-u[...,1]; u=(np.clip(u,.002,.998)+[i%4,i//4])/[4,2]; t=np.concatenate([p,z['n'],u],2); cr=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); fl=(cr*z['n'].mean(1)).sum(1)>0; t[fl]=t[fl][:,[0,2,1]]; J[n]=[nv,len(t)*3]; nv+=len(t)*3; vb+=t.astype('<f4').tobytes()
    A.save(R_+'game/a/tex/muro_p.png'); open(O+'muro_p.bin','wb').write(vb); json.dump(J,open(O+'muro_p.json','w')); print('pecas',J)
def ruido(rng,cu,cv,o,n=2048):
    s=np.zeros((n,n)); A=1.; T=0
    for i in range(o):
        a,b=cu*2**i,cv*2**i; r=rng.uniform(-1,1,(b+1,a)); r=np.concatenate([r[:,-2:],r,r[:,:3]],1); q=up(r,(int(n*(a+5)/a),n)); k=int(round(n*2.5/a)); s+=q[:,k:k+n]*A; T+=A; A*=.55
    return s/T
def numero(): # pintura gasta das folhas: número do portão, 48 x 96 m por portão
    rng=np.random.default_rng(8); f=next(R_+'game/a/font/'+f for f in os.listdir(R_+'game/a/font') if 'emi' in f and f.endswith('.ttf')); ft=lambda z:ImageFont.truetype(f,z); im=Image.new('L',(1024,1024)); d=ImageDraw.Draw(im)
    for i,(a,b) in enumerate((('01','NORTE'),('02','OESTE'))):
        c=256+i*512
        for t,z,y in((a,430,250),('PORTÃO '+b,64,720),('ABRE AO ANOITECER',44,800)): q=ft(z); d.text((c-d.textlength(t,font=q)/2,y),t,font=q,fill=255)
        for k in range(12): x=c-240+k*42; d.polygon([(x,930),(x+21,930),(x+51,975),(x+30,975)],fill=255)
    n=ruido(rng,26,14,5,1024); n2=ruido(rng,120,20,3,1024); g=np.asarray(im.filter(ImageFilter.GaussianBlur(.8)),float)/255*np.clip(1.05-2.4*np.clip(n+.02,0,1)-1.2*np.clip(n2,0,1),0,1); Image.fromarray((g*255).astype('u1')).convert('RGB').save(R_+'game/a/tex/muro_num.png'); print('numero ok')
# ------------------------------------------------------------------ mundo
def abre22(f): return np.asarray(Image.open(io.BytesIO(open(B22+f,'rb').read())))
def maximo(a,q): return np.asarray(Image.fromarray((a*255).astype('u1')).filter(ImageFilter.MaxFilter(q)),np.float32)/255
def mundo(): # o quadrado da 2.2 fica como estava: só o rente da muralha, os portões e a trilha oeste mudam
    w=json.load(open(B22+'world.json',encoding='utf8')); H=H0.copy(); v=np.arange(1025)*1.5-768; X,Z=np.meshgrid(v,v); rng=np.random.default_rng(14); hh=lambda x,z:float(H[int(np.clip((z+768)/1.5,0,1024)),int(np.clip((x+768)/1.5,0,1024))])
    t=np.linspace(0,1,170)[:,None]; p0=np.array([-556.,-60.5]); p1=np.array([-F+4,-62.]); r2=p0*(1-t)+p1*t; r2[:,1]+=np.sin(t[:,0]*math.pi)*17+np.sin(t[:,0]*2*math.pi)*7; t=np.linspace(0,1,30)[:,None]; r1=np.array([329.2,-742.])*(1-t)+np.array([329.,-F+4])*t
    yc=np.array([hh(*p) for p in r2]); yc=np.convolve(np.r_[np.full(16,yc[0]),yc,np.full(16,PISO[3])],np.ones(33)/33,'valid')
    for (x,z),y in zip(r2[6:],yc[6:]):
        i=int((x+768)/1.5); j=int((z+768)/1.5); s_=(slice(max(j-8,0),j+9),slice(max(i-8,0),i+9)); q=np.hypot(X[s_]-x,Z[s_]-z); f=ss(9,2.8,q); H[s_]=H[s_]*(1-f)+y*f
    for l,(s,_) in PORT.items(): xx=X*LON[l][0]+Z*LON[l][1]-s; zz=X*DEN[l][0]+Z*DEN[l][1]+F; f=ss(46,14,zz)*ss(44,22,np.abs(xx)); H=H*(1-f)+PISO[l]*f; H=np.where((zz<5)&(np.abs(xx)<12.6),PISO[l]-.5,H)
    H=H.astype('<f4'); H.tofile(O+'height.bin'); gz,gx=np.gradient(H,1.5); le=np.sqrt(gx**2+gz**2+1); b=io.BytesIO(); Image.fromarray((np.stack([-gx/le*.5+.5,-gz/le*.5+.5,1/le],2)*255+.5).astype('u1')).save(b,'PNG'); open(O+'nrm.pngb','wb').write(b.getvalue())
    d2=lambda x,z:np.hypot(r2[:,0]-x,r2[:,1]-z).min(); GT=[w2(l,s,0) for l,(s,_) in PORT.items()]
    def fica(q,m,pg):
        x,z=q[1],q[3]
        if max(abs(x),abs(z))>F-m: return False
        if x<-560 and d2(x,z)<3.6: return False
        return min(math.hypot(x-a,z-c) for a,c in GT)>pg
    nt,np_=len(w['trees']),len(w['props']); w['trees']=[q for q in w['trees'] if fica(q,6.5,34)]; w['props']=[q for q in w['props'] if fica(q,4,20) and not('fence' in q[0] and not fica(q,4,50)) and abs(hh(q[1],q[3])-h22(q[1],q[3]))<.35]
    for L in(w['trees'],w['props']):
        for q in L:
            d=hh(q[1],q[3])-h22(q[1],q[3])
            if abs(d)>.05: q[2]=round(q[2]+d,2)
    P=lambda n,x,z,ry,e=1.:w['props'].append([n,round(float(x),2),round(min(hh(x+i,z+j) for i in(-.6,0,.6) for j in(-.6,0,.6))-.02,2),round(float(z),2),round(float(ry),3),e,0])
    for l,(s,num) in PORT.items(): # posto abandonado na frente de cada portão
        gy=-math.atan2(DEN[l][1],DEN[l][0]); at=lambda f,a:w2(l,s+a,f)
        for a in(-11,-7.6,7.8,11.2,14.5): P('barrier_a',*at(34,a+rng.uniform(-.4,.4)),gy+math.pi/2+rng.uniform(-.15,.15))
        for a in(-13,13.5): P('sacos',*at(28,a),gy+math.pi/2+rng.uniform(-.2,.2))
        for n,f,a in(('caminhao',22,-19),('hilux',41,11.5),('generator',22,17),('crate_a',24,15.5),('crate_b',23.2,16.9),('barrel_a',26,-14.5),('barrel_b',26.8,-15.4),('ammo_box',26,12.6),('lamp',30,-16),('lamp',30,16.5),('mala_a',37,-6),('mala_b',39,5.5),('tyre',35,-9.5),('morto_a',30,-6.5),('placa_q',43,-7)): P(n,*at(f,a),gy+rng.uniform(-.5,.5))
    w['roads']+=[['portao2',3.6,np.round(r2[::4],2).tolist()]]; json.dump(w,open(O+'world.json','w',encoding='utf8'),separators=(',',':')); print('arvores',nt,'->',len(w['trees']),'props',np_,'->',len(w['props']),'predios',len(w['buildings']))
    def grava(f,A): b=io.BytesIO(); Image.fromarray(A if A.dtype==np.uint8 else (np.clip(A,0,1)*255+.5).astype('u1')).save(b,'PNG',compress_level=4); open(O+f,'wb').write(b.getvalue())
    n=2048; v=(np.arange(n)+.5)/n*1536-768; X,Z=np.meshgrid(v,v); C=abre22('ctrl.pngb').astype(np.float32)/255; Gr=abre22('grass.pngb').astype(np.float32)/255; ru=up(np.random.default_rng(3).uniform(-1,1,(400,400)),(n,n)); hn=up(H,(n,n))
    def faixa(tr):
        D=np.full((n,n),99.,np.float32); k=n/1536
        for x,z in np.concatenate([tr[:-1]+(tr[1:]-tr[:-1])*t for t in(0,.33,.66)]): i=int((x+768)*k); j=int((z+768)*k); s_=(slice(max(j-14,0),j+15),slice(max(i-14,0),i+15)); D[s_]=np.minimum(D[s_],np.hypot(X[s_]-x,Z[s_]-z))
        return D
    D1,D2=faixa(r1),faixa(r2); C[...,3]=np.maximum(C[...,3],ss(3.0,2.6,D1+.35*ru)); C[...,0]=np.maximum(C[...,0],np.maximum(ss(4.6,3.,D1+.8*ru)*.8,ss(2.9,1.2,D2+.7*ru))); Gr[...,0]*=ss(2.7,4.2,D1+.5*ru)*ss(1.2,2.9,D2+.7*ru)
    bo=F-np.maximum(np.abs(X),np.abs(Z)); pe=ss(5.5,1.5,bo+2.2*ru)*(hn>.5); C[...,0]=np.maximum(C[...,0],pe*.8); Gr[...,0]*=1-.7*pe; grava('ctrl.pngb',C); grava('grass.pngb',Gr)
    # sombra: sol fixo; encurtada (x1,8) para parar antes das casas, cuja luz já está assada
    L=abre22('lm_ter.pngb').astype(np.float32)/255; m=L.shape[0]; k=m//4; v=(np.arange(k)+.5)/k*1536-768; X,Z=np.meshgrid(v,v); Y=up(H,(k,k)); q=math.hypot(SUN[0],SUN[2]); sx,sz,tg=SUN[0]/q,SUN[2]/q,SUN[1]/q*1.8; Sm=np.ones((k,k))
    for l,t in((3,(X+F)/-sx),(2,(F-Z)/sz)):
        t=np.maximum(t,0); hx=X+sx*t; hz=Z+sz*t; s=hx*LON[l][0]+hz*LON[l][1]; xs=[(S['a']+S['b'])/2 for S in LJ[l]]; tp=np.array([S['top'] for S in LJ[l]]); ix=np.clip(np.searchsorted([S['b'] for S in LJ[l]],s),0,len(tp)-1); Sm=np.minimum(Sm,np.where(np.abs(s)<F+4,ss(-1,1,(Y+t*tg-tp[ix])/(1.2+t*.012)),1))
    Sg=gf(Sm,1.6); emb=[b['id'] for b in w['buildings'] if Sg[int((b['z']+768)/1536*k),int((b['x']+768)/1536*k)]<.5]; print('predios na sombra',len(emb),'sombra do vale %.0f%%'%(100*(1-Sg[Y>.5]).mean()),'ate x',X[(Sg<.5)&(Y>1)&(np.abs(Z)<300)].max()); Sg=np.clip(up(Sg,(m,m)),0,1); L[...,0]*=np.sqrt(Sg); L[...,2]*=np.sqrt(.35+.65*Sg); grava('lm_ter.pngb',L); np.save(R_+'src_assets/sombra_muro.npy',Sm.astype(np.float32))
    K=2048; LM=1720.; c=int(1536/LM*K); u=(K-c)//2; A=Image.open(io.BytesIO(open(B22+'mapa.pngb','rb').read())).convert('RGB').resize((c,c),Image.LANCZOS); Fm=Image.new('RGB',(K,K),(92,84,70)); g=np.random.default_rng(5).uniform(-9,9,(256,256)); Fm=Image.fromarray(np.clip(np.asarray(Fm,float)+up(g,(K,K))[...,None],0,255).astype('u1')); Fm.paste(A,(u,u)); d=ImageDraw.Draw(Fm); W2=lambda p:((p[0]/LM+.5)*K,(p[1]/LM+.5)*K)
    for tr,l0,l1 in((r2,7,5),): d.line([W2(p) for p in tr[::4]],fill=(92,78,60),width=l0,joint='curve'); d.line([W2(p) for p in tr[::4]],fill=(240,228,196),width=l1,joint='curve')
    for l in range(4):
        for S in LJ[l]: P4=[W2(w2(l,S['a']+.7,S['d']*1.6)),W2(w2(l,S['b']-.7,S['d']*1.6)),W2(w2(l,S['b']-.7,-ESP)),W2(w2(l,S['a']+.7,-ESP))]; k_=int(rng.integers(-5,6)); d.polygon(P4,fill=(66+k_,60+k_,54+k_) if S['t']!='verga' else (120,44,30),outline=(40,36,32))
        a=W2(w2(l,-F-ESP,-ESP)); b=W2(w2(l,-F,0)); d.rectangle([min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])],fill=(60,54,48),outline=(40,36,32))
    ff=next(R_+'game/a/font/'+f for f in os.listdir(R_+'game/a/font') if 'emi' in f and f.endswith('.ttf')); fo=ImageFont.truetype(ff,30)
    for l,(s,num) in PORT.items(): x,y=W2(w2(l,s,0)); d.ellipse([x-15,y-15,x+15,y+15],fill=(150,44,30),outline=(236,226,200),width=3); x,y=W2(w2(l,s,34)); tx='Portão '+num; le=d.textlength(tx,font=fo); d.text((x-le/2 if l==0 else x,y-(0 if l==0 else 46)),tx,font=fo,fill=(110,30,20),stroke_width=4,stroke_fill=(226,218,190))
    b=io.BytesIO(); Fm.save(b,'PNG'); open(O+'mapa.pngb','wb').write(b.getvalue()); Fm.resize((900,900)).save(R_+'shots/mapa.jpg')
LJ=lajes()
if __name__=='__main__':
    for f in [a for a in sys.argv[1:] if a!='publico']: globals()[f]()
