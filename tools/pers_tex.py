"""texturas dos personagens baixados -> game/a/tex/<peça>_{a,n}.png no padrão do jogo (r=aspereza g=normal y b=metal a=normal x), com sujeira de estrada"""
import numpy as np,os,sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); X=R+'/game/a/tex/'; M=R+'/src_assets/dl/fab/moca/x/'; P=R+'/src_assets/pers/faz_Image_%d.png'
def L(p,S,m='RGB'): return np.asarray(Image.open(p).convert(m).resize((S,S),Image.LANCZOS),np.float32)/255
def ru(S,f,s):
    g=np.random.default_rng(s); o=np.zeros((S,S),np.float32); w=1;t=0
    for k in range(6): n=min(f*2**k,S); o+=w*np.asarray(Image.fromarray(g.random((n,n),np.float32)).resize((S,S),Image.BICUBIC)); t+=w; w*=.58
    return o/t
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def faz(n,c,r,N,S,m=None,ao=None,al=None,enc=0.,cor=(1,1,1),sat=1.,gl=True,fio=0.):
    l=c.mean(2,keepdims=True); c=(l+(c-l)*sat)*np.array(cor); m=np.zeros((S,S)) if m is None else m; ao=np.ones((S,S)) if ao is None else ao
    if enc: # poeira e uso
        a=ru(S,7,3); b=ru(S,60,5); k=np.clip(enc*(ss(.45,.68,a)*(.3+.7*b)+(1-ao)*.8),0,.75)[...,None]; c=c*(1-k)+np.array([.34,.29,.22])*(.55+.6*b[...,None])*(.4*k+.6*k*(.35+c)); r=r*(1-k[...,0])+.95*k[...,0]
    if fio: c=c*(1+fio*(np.random.default_rng(1).random((S,S,1))-.5)*2) # trama fina do tecido
    A=np.ones((S,S,4)); A[...,:3]=c*(.5+.5*ao[...,None])
    if al is not None: A[...,3]=al
    B=np.stack([r,N[...,1] if gl else 1-N[...,1],m,N[...,0]],2)
    for q,s in((A,'_a'),(B,'_n')): Image.fromarray((np.clip(q,0,1)*255).astype(np.uint8),'RGBA').save(X+n+s+'.png')
    print('OK',n,S)
def orm(i,S): o=L(P%i,S); return dict(r=o[...,1],m=o[...,2],ao=None)
def moca():
    S=2048; c=L(M+'body_Diffuse.tga',S); r=L(M+'body_Roughness.tga',S,'L'); m=L(M+'body_Metallic.tga',S,'L'); a=L(M+'body_AO.tga',S,'L'); N=L(M+'body_Normal.tga',S)
    faz('moca_roupa',c,r,N,S,m,a,enc=.55,cor=(1,1,1),sat=.82,gl=False,fio=.05); faz('moca_pele',c,r,N,S,m*0,a,enc=.16,gl=False)
    faz('moca_cabeca',L(M+'head_Diffuse.tga',S),L(M+'head_Roughness.tga',S,'L'),L(M+'head_Normal.tga',S),S,None,L(M+'head_AO.tga',S,'L'),enc=.06,cor=(.97,.95,.93),sat=.9,gl=False)
    faz('moca_cabelo',L(M+'hair_Diffuse.tga',1024)*1.25,np.full((1024,1024),.62),L(M+'hair_Normal.tga',1024),1024,al=L(M+'hair_Alpha.tga',1024,'L'),gl=False)
    S=512; e=np.zeros((S,S,3))+.03; faz('moca_cilio',e,np.full((S,S),.8),np.dstack([np.full((S,S),.5)]*2+[np.ones((S,S))]),S,al=L(M+'eyelashes_Alpha.tga',S,'L'))
def fazendeiro():
    S=1024
    faz('faz_calca',L(P%0,S)*1.15,**orm(1,S),N=L(P%2,S),S=S,enc=.5,fio=.06); faz('faz_pele',L(P%3,S),**orm(4,S),N=L(P%5,S),S=S,enc=.0,cor=(.74,.66,.61),sat=.82)
    q=np.asarray(Image.open(P%10).convert('RGBA').resize((512,512)),np.float32)/255; al=q[...,3] if q[...,3].min()<.9 else q[...,0]; print('alfa bigode',al.min(),al.mean())
    faz('faz_bigode',L(P%7,512),**orm(8,512),N=L(P%9,512),S=512,al=al); faz('faz_chapeu',L(P%11,S),**orm(12,S),N=L(P%13,S),S=S,enc=.55,cor=(.85,.8,.75)); faz('faz_sapato',L(P%14,S),np.full((S,S),.8),L(P%15,S),S,enc=.5); faz('faz_camisa',L(P%16,S),np.full((S,S),.88),L(P%17,S),S,enc=.55,sat=.85,cor=(1.05,1.02,.98),fio=.07)
    c=L(P%3,S); faz('faz_olho',c*.6,np.full((S,S),.18),L(P%5,S),S)
def trama(S,p): # sarja: diagonal fina com falhas
    y,x=np.mgrid[0:S,0:S]; t=np.sin((x+y)*2*np.pi/p)*.6+np.sin(x*2*np.pi/(p*.8))*.4; return t*(.6+.8*np.random.default_rng(4).random((S,S)))
def relevo(N,S,k): # relevo grande da normal vira sombra e desgaste de cor
    from PIL import ImageFilter
    h=(N[...,0]-.5)*-.6+(N[...,1]-.5); a=np.asarray(Image.fromarray(np.clip(h*255+128,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)),np.float32)/255-.5; return np.clip(a*k,-.35,.35)
def jaqueta():
    Q=R+'/src_assets/pers/mod/Image_%d.png'; S=2048
    def pano(n,c,N,rug,enc,fio=0,man=.18,cor=None,claro=None,m=None,sat=1.):
        a=ru(S,5,8); b=ru(S,120,9); c=c*(1+(a-.5)[...,None]*man*2+(b-.5)[...,None]*man)
        if fio: t=trama(S,5); c=c*(1+t[...,None]*fio); N=N.copy(); N[...,0]+=t*fio*.35
        e=relevo(N,S,1.6); c=c*(1+e[...,None])
        if claro is not None: k=(ss(.10,.26,e)*.6+ss(.60,.75,b)*ss(.5,.7,a)*.35)[...,None]; c=c*(1-k)+np.array(claro)*k
        faz(n,c,np.clip(rug+(a-.5)*.25+(b-.5)*.2,0,1),N,S,m,None,enc=enc,sat=sat)
    j=L(Q%6,S); l=j.mean(2,keepdims=True)/j.mean(); pano('jaq_jaqueta',np.array([.125,.082,.052])*(.45+.55*l),L(Q%7,S),.50,.16,man=.30,claro=(.25,.17,.105)) # couro marrom gasto nas quinas
    pano('jaq_calca',L(Q%13,S)*np.array([.62,.60,.60]),L(Q%14,S),.86,.45,fio=.10,man=.16,sat=.62)
    N=L(Q%8,S); pano('jaq_camisa',np.ones((S,S,3))*np.array([.235,.235,.215]),N,.9,.40,fio=.07,man=.14)
    pano('jaq_bota',L(Q%17,S)*np.array([.85,1.30,1.05]),L(Q%18,S),.6,.22,man=.3,sat=.75); pano('jaq_cinto',L(Q%15,S)*1.1,L(Q%16,S),.5,.2,man=.2)
    o=L(Q%1,S); c=L(Q%0,S)
    from PIL import ImageFilter
    im=Image.fromarray((c*255).astype(np.uint8)); mole=np.asarray(im.filter(ImageFilter.GaussianBlur(13)),np.float32)/255; w=(ss(.0,.06,np.abs(c-mole).mean(2)))[...,None]; c=mole*(1-w*.45)+c*w*.45 # tira o corte duro do cabelo raspado e da sobrancelha pintada
    l=c.mean(2); fr=(c[...,2]>c[...,0]*.9)&(l<.35); c[fr]=c[fr]*np.array([1.1,.85,.65]); pelo=ss(.47,.33,c[...,0])*(np.random.default_rng(8).random((S,S))>.45); c=c*(1-.35*pelo[...,None]); a=ru(S,40,3); b=ru(S,240,6); c=c*(1+((a-.5)*.16+(b-.5)*.22)[...,None])*np.array([.66,.62,.60]); N=L(Q%2,S); g=np.random.default_rng(2).random((S//2,S//2)); g=np.asarray(Image.fromarray(g.astype(np.float32)).resize((S,S),Image.BICUBIC)); N[...,:2]+=((g-.5)*.10)[...,None] # poros
    faz('jaq_cabeca',c,np.clip(o[...,1]*.9+(b-.5)*.2,0,1),N,S,None,None,enc=.10,sat=.92)
def elias(): # lã, lona e couro do soldado (Patromes, CC-BY) recoloridos: nada de farda; barba e cabelo raspado pintados pela posição 3D
    T=R+'/src_assets/dl/fab/ww2/x/textures/'; from PIL import ImageFilter
    def cinza(c): l=c.mean(2,keepdims=True); return np.clip(l/np.median(l),.25,2.2)
    def pano(n,c,N,S,rug,enc,cor,fio,man,claro):
        a=ru(S,5,8); b=ru(S,130,9); e=relevo(N,S,1.5); q=(.45+.55*cinza(c))*np.array(cor)*(1+(a-.5)*man*2+(b-.5)*man*1.3+e)[...,None]
        q=q*(1+fio*(np.random.default_rng(3).random((S,S,1))-.5)*2+trama(S,6)[...,None]*fio*.6); k=(ss(.10,.26,e)*.55+ss(.62,.76,b)*ss(.52,.7,a)*.4)[...,None]; q=q*(1-k)+np.array(claro)*k
        faz(n,q,np.clip(rug+(b-.5)*.12,0,1),N,S,None,None,enc=enc)
    S=2048; v='Vest_1__Vest_1__0_'
    pano('eli_casaco',L(T+v+'4_Diffuse.png',S),L(T+v+'4_Normal.png',S),S,.93,.34,(.170,.158,.112),.10,.20,(.27,.245,.185)) # lã verde-oliva desbotada
    pano('eli_calca',L(T+'textile_Diffuse.png',S),L(T+'textile_Normal.png',S),S,.92,.48,(.150,.128,.104),.09,.20,(.27,.235,.19)) # lona marrom
    S=1024; h=S//2
    def atlas(P): # quadros em UV (y para cima): (0,0) (1,0) (0,1) (1,1)
        C=np.zeros((S,S,3),np.float32)+.05; N=np.zeros((S,S,3),np.float32)+np.array([.5,.5,1.]); r=np.ones((S,S))*.6; m=np.zeros((S,S))
        for (x,y),(d,nn,cor,rug,met) in P.items():
            f=(slice(S-(y+1)*h,S-y*h),slice(x*h,(x+1)*h)); c=L(T+d,h); C[f]=np.clip(cinza(c),.4,1.8)*np.array(cor); r[f]=rug; m[f]=met
            if nn: N[f]=L(T+nn,h)
        return C,N,r,m
    C,N,r,m=atlas({(0,0):('default20_Diffuse.png','default20_Normal.png',(.225,.205,.155),.92,0),(1,0):('default21_Diffuse.png','default21_Normal.png',(.10,.07,.045),.6,0),(0,1):('default22_Diffuse.png','default22_Normal.png',(.090,.058,.036),.55,0),(1,1):('default23_Diffuse.png','default23_Normal.png',(.17,.16,.15),.5,.7)}); faz('eli_bota',C,r,N,S,m,None,enc=.58)
    C,N,r,m=atlas({(0,0):(v+'1_Diffuse.png',v+'1_Normal.png',(.145,.090,.052),.62,0),(1,0):(v+'0_Diffuse.png',v+'0_Normal.png',(.15,.135,.11),.5,.7)}); faz('eli_cinto',C,r,N,S,m,None,enc=.25)
    # pele: menos rosada, com poeira; unhas no vão da folha dos braços
    pele=lambda c,s,k=1.:np.clip((c.mean(2,keepdims=True)+(c-c.mean(2,keepdims=True))*.80)*np.array([.62,.575,.545])*k*(1+((ru(s,40,3)-.5)*.18+(ru(s,240,6)-.5)*.16)[...,None]),0,1)
    c=L(T+'Std_Skin_Arm_Diffuse.jpg',S); N=L(T+'Std_Skin_Arm_Normal.jpg',S); u=int(.23*S); x0=int(.38*S); y1=S-int(.01*S); c[y1-u:y1,x0:x0+u]=L(T+'Std_Nails_Diffuse.jpg',u)*np.array([.86,.80,.74]); N[y1-u:y1,x0:x0+u]=L(T+'Std_Nails_Normal.jpg',u); faz('eli_mao',pele(c,S),np.full((S,S),.62),N,S,enc=.22)
    faz('eli_peito',pele(L(T+'Std_Skin_Body_Diffuse.jpg',512),512),np.full((512,512),.62),L(T+'Std_Skin_Body_Normal.jpg',512),512,enc=.10)
    S=2048; c=L(T+'Std_Skin_Head_Diffuse.jpg',S); N=L(T+'Std_Skin_Head_Normal.jpg',S); z=np.load(R+'/src_assets/pers/eli_cab.npz'); P3=np.zeros((S,S,3),np.float32); P3[...,2]=-9
    for uv,p in zip(z['uv'],z['p']): # posição 3D de cada ponto da textura
        q=np.stack([uv[:,0]*S,(1-uv[:,1])*S],1); a=np.maximum(np.floor(q.min(0)).astype(int)-2,0); b=np.minimum(np.ceil(q.max(0)).astype(int)+3,S)
        if (b<=a).any(): continue
        yy,xx=np.mgrid[a[1]:b[1],a[0]:b[0]]; d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-9: continue
        w0=((q[1,1]-q[2,1])*(xx-q[2,0])+(q[2,0]-q[1,0])*(yy-q[2,1]))/d; w1=((q[2,1]-q[0,1])*(xx-q[2,0])+(q[0,0]-q[2,0])*(yy-q[2,1]))/d; w2=1-w0-w1; t=(w0>-.06)&(w1>-.06)&(w2>-.06); P3[yy[t],xx[t]]=w0[t][:,None]*p[0]+w1[t][:,None]*p[1]+w2[t][:,None]*p[2]
    X_,Y,Z=np.abs(P3[...,0]),P3[...,1],P3[...,2]; np.save(R+'/src_assets/pers/eli_p3.npy',P3.astype(np.float16))
    lin=1.640+np.clip((Y+.075)/.075,0,1)*.030 # linha da barba: canto da boca -> costeleta
    onda=(ru(S,30,12)-.5)*.022
    barba=ss(.008,-.010,Z-lin+onda)*ss(1.535,1.556,Z+onda)*ss(.030,.010,Y)
    labio=ss(.06,.13,(c[...,0]-c[...,1])-np.median((c[...,0]-c[...,1])[Z>1.7])); labio=labio*(X_<.030)*(Z<1.640)*(Z>1.600); labio=np.asarray(Image.fromarray((labio*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)),np.float32)/255
    barba=barba*(1-np.clip(labio*1.6,0,1)); cab=ss(1.625,1.650,Z+onda)*ss(.018,.040,Y)+ss(1.735,1.75,Z); cab=np.clip(cab,0,1)
    g=np.random.default_rng(8); fio=np.asarray(Image.fromarray((g.random((S,S))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)),np.float32)/255; fio=ss(.44,.60,(fio-fio.mean())/fio.std()*.12+.5)
    q=pele(c,S); k=(barba*(.42+.50*fio)+cab*(.35+.45*fio)); k=np.clip(k,0,.9)[...,None]; q=q*(1-k)+np.array([.062,.047,.036])*k; l=c.mean(2); so=(ss(.52,.40,l)*(Z>1.688)*(Z<1.722)*(Y<-.02))[...,None]; q=q*(1-.62*so); ol=np.exp(-((X_-.031)/.017)**2-((Z-1.668)/.008)**2)*(Y<-.03); q*=1-.22*ol[...,None] # olheira
    N=N.copy(); N[...,:2]+=((fio-.5)*(barba*.8+cab*.6+.12)*.16)[...,None]; faz('eli_cabeca',q,np.clip(.58+.25*k[...,0]+(ru(S,240,6)-.5)*.15,0,1),N,S,enc=.09)
    S=512; e=np.zeros((S,S,3))+.03; faz('eli_cilio',e,np.full((S,S),.8),np.dstack([np.full((S,S),.5)]*2+[np.ones((S,S))]),S,al=L(T+'Std_Eyelash_Opacity.jpg',S,'L'))
    o=L(T+'Std_Eye_L_Diffuse.jpg',S); y,x=np.mgrid[0:S,0:S]/S-.5; f=ss(.13,.15,np.hypot(x,y))[...,None]; o=o*(1-f)*np.array([.55,.48,.40])+f*(o.mean(2,keepdims=True)*.55+o*.45)*.44; faz('eli_olho',o,np.full((S,S),.16),np.dstack([np.full((S,S),.5)]*2+[np.ones((S,S))]),S)
    # gorro: malha canelada
    S=1024; y,x=np.mgrid[0:S,0:S]/S; f=96; fa=(x*f)%1-.5; al_=np.sqrt(np.clip(1-(fa/.5)**2,0,1)); ln=((y*70+np.abs(fa)*1.1)%1); pt=np.sin(ln*np.pi); a=ru(S,6,4); b=ru(S,160,5); nx=.5+.40*fa/.5*.8; ny=.5+.16*np.cos(ln*np.pi)
    c=np.array([.088,.066,.050])*((.42+.58*al_)*(.72+.28*pt)*(1+(a-.5)*.45+(b-.5)*.5))[...,None]; faz('eli_gorro',c,np.full((S,S),.95),np.dstack([nx,ny,np.ones((S,S))]),S,enc=.28)
def raster(uv,p,S,marg=3): # posição 3D de cada ponto da textura; -9 onde não há malha
    P3=np.full((S,S,3),-9,np.float32); Q=np.stack([uv[...,0]*S,(1-uv[...,1])*S],2)
    for q,v in zip(Q,p):
        a=np.maximum(np.floor(q.min(0)).astype(int)-marg,0); b=np.minimum(np.ceil(q.max(0)).astype(int)+marg+1,S)
        d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if (b<=a).any() or abs(d)<1e-6: continue
        yy,xx=np.mgrid[a[1]:b[1],a[0]:b[0]]+.5; w0=((q[1,1]-q[2,1])*(xx-q[2,0])+(q[2,0]-q[1,0])*(yy-q[2,1]))/d; w1=((q[2,1]-q[0,1])*(xx-q[2,0])+(q[0,0]-q[2,0])*(yy-q[2,1]))/d; w2=1-w0-w1
        l=[np.hypot(*(q[(i+1)%3]-q[(i+2)%3])) for i in range(3)]; t=(w0*abs(d)/max(l[0],1e-3)>-marg)&(w1*abs(d)/max(l[1],1e-3)>-marg)&(w2*abs(d)/max(l[2],1e-3)>-marg); de=(np.minimum(np.minimum(w0,w1),w2)>=0)
        f=P3[a[1]:b[1],a[0]:b[0]]; t&=de|(f[...,2]<-8); f[t]=(w0[...,None]*v[0]+w1[...,None]*v[1]+w2[...,None]*v[2])[t]
    return P3
def detalhe(): # tecidos escaneados (Quixel Megascans, Fab): r=cor relativa, g/a=relevo, b=sombra do fio. Não vão para o GitHub
    import glob
    for n in('algodao','sarja','lona','couro','la'):
        g=lambda k,m='RGB':L([q for q in glob.glob(R+f'/src_assets/dl/tecido/{n}/*') if q.lower().endswith(k+'.jpg')][0],2048,m); c=g('basecolor').mean(2); N=g('normal'); k=np.clip(.12/N[...,:2].std(),.6,4.) if n!='couro' else 3.; N=(N[...,:2]-N[...,:2].mean((0,1)))*k+.5
        ao=g('cavity','L'); ao=ao/ao.mean(); c=c/c.mean(); Image.fromarray((np.clip(np.dstack([c*.5,N[...,1],np.clip(ao*.5,0,1),N[...,0]]),0,1)*255).astype(np.uint8),'RGBA').save(X+f'dt_{n}.png'); print('OK dt',n,'cor',g('basecolor').mean((0,1)).round(3),'k',k)
def vigia(): # cor média de cada tecido escaneado + dobra, costura e sombra do autor + lama e poeira pela altura no corpo
    from PIL import ImageFilter
    T=R+'/src_assets/dl/danly/x/textures/'; Z=np.load(R+'/src_assets/pers/vig.npz')
    bl=lambda a,r:np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),np.float32)/255
    def monta(n,S,alb,nor,ao,zonas,rugf=None,met=None):
        c=L(T+alb,S); N=L(T+nor,S); A=L(T+ao,S,'L') if ao else np.ones((S,S),np.float32); l=c.mean(2); e=relevo(N,S,1.); F=np.zeros((S,S,3),np.float32)+.2; r=np.full((S,S),.92,np.float32); a=ru(S,6,8); b=ru(S,40,9); f=ru(S,300,11); m=np.zeros((S,S),np.float32); cv=np.zeros((S,S),np.float32); al_=R+f'/src_assets/pers/alt_{n[4:]}.npy'
        if os.path.exists(al_): # sombra no fundo da dobra e da costura, luz na crista: em três tamanhos
            h=np.load(al_); z_=lambda q:np.asarray(Image.fromarray(q).resize((S,S),Image.BICUBIC),np.float32); G_=lambda q,g:(lambda k:np.fft.irfft2(np.fft.rfft2(q)*np.exp(-2*(np.pi*g)**2*(np.fft.rfftfreq(q.shape[1])**2+np.fft.fftfreq(q.shape[0])[:,None]**2)),s=q.shape))(0).astype(np.float32); u_=h.shape[0]/2048; cv=z_(sum(np.clip((h-G_(h,g*u_))/t_,-1,1)*w_ for g,t_,w_ in((3,.0006,.42),(11,.0025,.35),(40,.008,.25))))
        for pc,cor,man,des,orig,rug in zonas: # peça, cor do pano, manchas, desgaste, quanto da cor do autor fica, aspereza
            P3=raster(Z[pc+'_uv'],Z[pc+'_p'],S); t=P3[...,2]>-8; md=np.median(l[t]); rl=np.clip(l/md,.35,1.9); q=np.array(cor)*(.30+.70*rl)[...,None]; q=q*(1-orig)+c*(np.mean(cor)/md)*orig
            q=q*(1+(a-.5)*man*2+(b-.5)*man*1.2)[...,None]*(1+e*1.1)[...,None]*np.where(cv<0,1+cv*.52,1+cv*.18)[...,None]
            k=(ss(.05,.20,e+cv*.03)*des+ss(.60,.76,b)*ss(.48,.66,a)*des*.7)[...,None]; q=q*(1-k)+(np.array(cor)*1.55+.05)*k # quina desbotada
            z=P3[...,2]; y=P3[...,1]; pe=ss(.34,.02,z+(b-.5)*.30+(f-.5)*.08); jo=np.exp(-((z-.50)/.085)**2)*ss(.02,-.05,y); po=np.exp(-((z-1.02)/.05)**2)*.25; an=ss(.55,.8,a)*.30+ss(.62,.8,b)*.18
            lama=np.clip(pe*(.80 if rug>.8 else .52)+jo*.55*(.5+b)+an*(.6+.6*f),0,.85)[...,None]*(1 if rug<1.5 else 0); ter=np.array([.225,.178,.126])*(.62+.76*f)[...,None]; q=q*(1-lama)+ter*lama
            oleo=(ss(.66,.80,ru(S,16,21))*.40)[...,None]; q*=1-oleo*.6 # mancha escura velha
            F[t]=q[t]; r[t]=np.clip(rug-(1-lama[...,0])*0+(b-.5)*.10+lama[...,0]*.10,0,1)[t]
            if met: m[t]=(L(T+met,S,'L')[t]>.6)*.6
        ao_=(.35+.65*A)[...,None]; X4=np.ones((S,S,4)); X4[...,:3]=F*ao_; B=np.stack([r,N[...,1],m,N[...,0]],2)
        for q,s in((X4,'_a'),(B,'_n')): Image.fromarray((np.clip(q,0,1)*255).astype(np.uint8),'RGBA').save(X+n+s+'.png')
        print('OK',n,S)
    q=dict(roupa=lambda:monta('vig_roupa',4096,'Mil_Suit_R5_albedo.png','Mil_Suit_R5_normal.png','Mil_Suit_R5_AO.png',[('vig_jaqueta',(.262,.262,.176),.16,.40,.10,.93),('vig_calca',(.215,.188,.150),.18,.45,.08,.93),('vig_bota',(.175,.112,.070),.22,.55,.06,.66),('vig_luva',(.185,.122,.076),.20,.55,.08,.62)]),
     colete=lambda:monta('vig_colete',2048,'Mil_Suit_R5__Plate_albedo.jpeg','Mil_Suit_R5__Plate_normal.png','Mil_Suit_R5__Plate_AO.jpeg',[('vig_colete',(.185,.160,.118),.16,.45,.08,.92)]),
     bolsa=lambda:monta('vig_bolsa',2048,'Mil_Suit_R5_Puches_albedo.jpeg','Mil_Suit_R5_Puches_normal.png','Mil_Suit_R5_Puches_AO.jpeg',[('vig_bolsa',(.245,.192,.128),.16,.45,.12,.92),('vig_cinto',(.150,.105,.070),.2,.5,.10,.70),('vig_pochete',(.225,.182,.124),.16,.45,.12,.92)]),
     bone=lambda:monta('vig_bone',2048,'Cap_albedo.png','Cap_normal.png',None,[('vig_bone',(.225,.172,.110),.18,.55,.08,.93)]),
     touca=lambda:monta('vig_touca',2048,'Mil_Suit_R5_Head_albedo.png','Mil_Suit_R5_Head_normal.png',None,[('vig_touca',(.125,.108,.094),.12,.22,.05,.96)]),
     joelho=lambda:monta('vig_joelho',1024,'Mil_Suit_Pads__R5_Albedo.png','Mil_Suit_Pads__R5_Normal.png',None,[('vig_joelho',(.150,.140,.112),.2,.6,.25,.70)]),rosto=lambda:rosto())
    def rosto():
        c=Image.open(T+'Mil_Suit_R5_Head_albedo.png').convert('RGB'); N=Image.open(T+'Mil_Suit_R5_Head_normal.png').convert('RGB'); W=c.size[0]
        for n,S in(('rosto',1024),('olho',512)):
            a_,b_=Z[n+'_rec']; bx=(a_[0]*W,(1-b_[1])*W,b_[0]*W,(1-a_[1])*W); q=np.asarray(c.resize((S,S),Image.LANCZOS,box=bx),np.float32)/255; nn=np.asarray(N.resize((S,S),Image.LANCZOS,box=bx),np.float32)/255
            if n=='rosto':
                l=q.mean(2,keepdims=True); q=(l+(q-l)*.72)*np.array([.60,.555,.525]); p=ru(S,90,3); g=ru(S,420,6); q=q*(1+((p-.5)*.30+(g-.5)*.35)[...,None]); nn=nn.copy(); nn[...,0]+=np.gradient(g,axis=1)*1.6; nn[...,1]-=np.gradient(g,axis=0)*1.6; su=ss(.48,.66,ru(S,9,14))[...,None]*.32; q=q*(1-su)+np.array([.23,.185,.14])*su; faz('vig_rosto',q,np.full((S,S),.60),nn,S)
            else: l=q.mean(2,keepdims=True); q=l+(q-l)*.6; q=q*np.array([.62,.60,.57]); faz('vig_olho',q,np.full((S,S),.16),np.dstack([np.full((S,S),.5)]*2+[np.ones((S,S))]),S)
    for k in(os.environ.get('SO') or ' '.join(q)).split(): q[k]()
if __name__=='__main__': [globals()[k]() for k in(sys.argv[1:] or ['moca','fazendeiro','jaqueta'])]
