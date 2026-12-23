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
if __name__=='__main__': [globals()[k]() for k in(sys.argv[1:] or ['moca','fazendeiro','jaqueta'])]
