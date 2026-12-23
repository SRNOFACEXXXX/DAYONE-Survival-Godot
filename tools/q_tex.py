"""texturas do personagem Quantum -> game/a/tex/q_*_{a,n}.png (padrão do jogo), com sujeira de estrada e uso por cima"""
import numpy as np,sys,os
from PIL import Image,ImageFilter
Image.MAX_IMAGE_PIXELS=None
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); T=R+'/src_assets/dl/fab/quantum/x/PBR_Textures/'; X=R+'/game/a/tex/'
def ld(p,S): i=Image.open(T+p).convert('RGB').resize((S,S),Image.LANCZOS); return np.asarray(i,np.float32)/255
def rs(a,S): return np.stack([np.asarray(Image.fromarray(a[...,k]).resize((S,S),Image.BILINEAR)) for k in range(a.shape[2])],2)
def ru(S,f,s): # ruído em oitavas
    g=np.random.default_rng(s); o=np.zeros((S,S),np.float32); w=1;t=0
    for k in range(5): n=min(f*2**k,S); o+=w*np.asarray(Image.fromarray(g.random((n,n),np.float32)).resize((S,S),Image.BICUBIC)); t+=w; w*=.55
    return o/t
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def faz(n,bc,orm,nr,S,barro=0.,enc=0.,cor=None,sat=1.,alt=(.0,.55),am=.0,escala=1.):
    c=ld(bc,S); o=ld(orm,S); N=ld(nr,S); ao=o[...,0]; r=o[...,1]; m=o[...,2]; l=c.mean(2,keepdims=True); c=l+(c-l)*sat
    if cor is not None: c=c*np.array(cor)
    c=c*escala
    f=R+f'/src_assets/q_pos_{n[2:]}.npy'
    if barro and os.path.exists(f):
        P=rs(np.load(f)[::-1].copy(),S); z=P[...,2]; a=ru(S,10,3); b=ru(S,70,5); cx=1-ao; k=np.clip(barro*(1-ss(alt[0],alt[1],z+(a-.5)*.45))*(.35+1.1*b)+enc*(ss(.42,.72,a)*.55*(.4+b)+cx*1.1),0,.88)[...,None]
        t=np.array([.36,.30,.225])*(.75+.5*b[...,None]); c=c*(1-k)+t*(.55*k+.45*k*(.35+c)); r=r*(1-k[...,0])+.95*k[...,0]
        # desbotado do sol nos ombros e joelhos
        s=ss(.35,.65,ru(S,6,9))*.10; c=c+(c.mean(2,keepdims=True)*1.25-c)*s[...,None]
    c=c*(.45+.55*ao[...,None]); A=np.ones((S,S,4)); A[...,:3]=c
    if am: A[...,3]=np.asarray(Image.open(T+bc).getchannel('A').resize((S,S),Image.LANCZOS),np.float32)/255
    B=np.stack([r,1-N[...,1],m,N[...,0]],2) # normal do Unreal: verde invertido
    for q,s in((A,'_a'),(B,'_n')): Image.fromarray((np.clip(q,0,1)*255).astype(np.uint8),'RGBA').save(X+n+s+'.png',optimize=False)
    print('OK',n,S)
J={
'camisa':lambda:faz('q_camisa','Shirt_RolledUp/T_Shirt_RolledUp_Blue_BaseColor.png','Shirt_RolledUp/T_Shirt_RolledUp_OcclusionRoughnessMetallic.png','Shirt_RolledUp/T_Shirt_RolledUp_Normal.png',2048,barro=.75,enc=1.15,alt=(.85,1.30),sat=1.05,cor=(.80,.86,.92),escala=.70),
'calca':lambda:faz('q_calca','Jeans/T_Jeans_Bege_BaseColor.png','Jeans/T_Jeans_OcclusionRoughnessMetallic.png','Jeans/T_Jeans_Normal.png',2048,barro=1.,enc=.95,alt=(.05,.75),escala=.8),
'corpo':lambda:faz('q_corpo','Arms/T_Quantum_Basemesh_Arms_BaseColor.1003.png','Arms/T_Quantum_Basemesh_Arms_OcclusionRoughnessMetallic.1003.png','Arms/T_Quantum_Basemesh_Arms_Normal.1003.png',2048,barro=.2,enc=.45,alt=(.85,1.1),cor=(.84,.79,.76),escala=.86),
'cabeca':lambda:faz('q_cabeca','Body/T_Head_BaseColor.png','Body/T_Head_OcclusionRoughnessMetallic.png','Body/T_Head_Normal.png',2048,cor=(.88,.84,.81),escala=.88),
'olho':lambda:faz('q_olho','Body/T_Eyeball_BaseColor.png','Body/T_Eyeball_OcclusionRoughnessMetallic.png','Body/T_Eyeball_Normal.png',256,escala=.62),
'cilio':lambda:faz('q_cilio','Body/T_Eyelashesh_BaseColor.png','Body/T_Eyelashesh_OcclusionRoughnessMetallic.png','Body/T_Eyelashesh_Normal.png',256,am=1),
'bone_':lambda:faz('q_bone_','Cap/T_Cap_Bege_BaseColor.png','Cap/T_Cap_OcclusionRoughnessMetallic.png','Cap/T_Cap_Normal.png',1024,barro=.3,enc=.7,alt=(1.6,1.8),escala=.8)}
for k in(sys.argv[1:] or J): J[k]()
