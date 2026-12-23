"""Cartazes, avisos pintados, marcas de pneu, rastro, cinza, papéis e roupas (avisos_*) e tecidos/lonas/malas (panos_*). Tudo desenhado aqui. 4x4 células de 512."""
import numpy as np, math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
C=512; R=np.random.default_rng(22); F='C:/Windows/Fonts/'; f=lambda n,s:ImageFont.truetype(F+n,s)
def ru(s,n=C,k=None): q=k or R; return np.asarray(Image.fromarray((q.random((max(2,n//s),max(2,n//s)))*255).astype('uint8')).resize((n,n),Image.BICUBIC),np.float32)/255
A=np.zeros((4*C,4*C,4),np.float32)
def grava(i,im): y,x=i//4*C,i%4*C; A[y:y+C,x:x+C]=np.asarray(im,np.float32) if not isinstance(im,np.ndarray) else im
def cab(D,t,y,cor,fonte,larg,alt,W): # texto centralizado que cabe na largura
    s=alt
    while s>10:
        q=f(fonte,s); b=D.textbbox((0,0),t,font=q)
        if b[2]-b[0]<=larg: break
        s-=2
    D.text(((W-(b[2]-b[0]))/2-b[0],y-b[1]),t,fill=cor,font=q); return y+(b[3]-b[1])
def velho(im,claro=.9): # papel molhado, desbotado, rasgado na beira; e 6 px de respiro em volta
    W=C-24; im=im.convert('RGB').resize((W,W),Image.LANCZOS); a=np.asarray(im,np.float32); n=ru(90)[:W,:W]*.6+ru(24)[:W,:W]*.4; g=a.mean(2,keepdims=True); a=g*.42+a*.58; a=a*(.62+.45*n[...,None])*claro; a=a*np.array([1.,.955,.82]); a+=np.clip(n[...,None]-.62,0,1)*np.array([-70,-95,-130]) 
    yy,xx=np.mgrid[0:W,0:W]; e=np.minimum.reduce([xx,W-1-xx,yy,W-1-yy]).astype('f4'); b=ru(20)[:W,:W]*16+ru(7)[:W,:W]*6; al=np.clip((e-b+7)/2,0,1)
    cx,cy=[(0,W),(W,W)][R.integers(2)]; al*=np.clip((np.hypot(xx-cx,yy-cy)+ru(30)[:W,:W]*50-R.uniform(50,120))/2,0,1)
    o=np.zeros((C,C,4),np.float32); o[...,:3]=np.array([150,140,115]); o[12:12+W,12:12+W,:3]=np.clip(a,6,235); o[12:12+W,12:12+W,3]=al*255; return o
def rosto(D,cx,cy,s,mulher,kk): # retrato 3x4 xerocado
    c=lambda v:(v,v,v); D.rectangle((cx-s,cy-s*1.25,cx+s,cy+s*1.25),fill=c(168)); 
    if mulher: D.ellipse((cx-s*.62,cy-s*.98,cx+s*.62,cy+s*.75),fill=c(34))
    D.pieslice((cx-s*.95,cy+s*.55,cx+s*.95,cy+s*2.2),180,360,fill=c(70+kk*40)); D.rectangle((cx-s*.2,cy+s*.3,cx+s*.2,cy+s*.75),fill=c(118)); D.ellipse((cx-s*.44,cy-s*.72,cx+s*.44,cy+s*.46),fill=c(142))
    D.pieslice((cx-s*.5,cy-s*.86,cx+s*.5,cy+s*.2),180,360,fill=c(38)); 
    if not mulher: D.pieslice((cx-s*.40,cy-s*.05,cx+s*.40,cy+s*.5),10,170,fill=c(98))
    for k in(-1,1): D.ellipse((cx+k*s*.18-s*.07,cy-s*.2,cx+k*s*.18+s*.07,cy-s*.12),fill=c(30)); D.line((cx+k*s*.08,cy-s*.27,cx+k*s*.29,cy-s*.28),fill=c(45),width=3)
    D.line((cx,cy-s*.12,cx-s*.05,cy+.06*s),fill=c(100),width=3); D.line((cx-s*.13,cy+s*.2,cx+s*.13,cy+s*.2),fill=c(66),width=4)
def desap(tit,nome,l,mulher,kk,papel=(228,224,210)):
    W,H=420,600; im=Image.new('RGB',(W,H),papel); D=ImageDraw.Draw(im); D.rectangle((0,0,W,86),fill=(150,24,18)); cab(D,tit,20,(240,235,225),'impact.ttf',380,56,W); rosto(D,W//2,238,112,mulher,kk); q=ImageFilter.GaussianBlur(1.4); im=im.filter(q); n=(R.random((H,W))*46-23); a=np.asarray(im,np.float32); a[96:386]+=n[96:386,:,None]; im=Image.fromarray(np.clip(a,0,255).astype('uint8')); D=ImageDraw.Draw(im)
    y=cab(D,nome,396,(20,20,20),'arialbd.ttf',390,46,W)+16
    for t in l: y=cab(D,t,y,(30,30,34),'arial.ttf',380,27,W)+12
    for k in range(8): D.line((k*W/8,H-30,k*W/8,H),fill=(120,115,100),width=2) # tirinhas de telefone
    return velho(im)
grava(0,desap('DESAPARECIDA','MARINA, 9 ANOS',['vista no cais dia 11/3','casaco amarelo, sem sapato','quem achar: casa verde, r. 3'],True,1))
grava(1,desap('DESAPARECIDO','SEU ANTENOR',['saiu para buscar remédio','não ouve bem. NÃO ATIREM.','avisar Lúcia, na igreja'],False,0,(214,216,196)))
def oficial(cor,tit,sub,linhas,rod):
    W,H=420,600; im=Image.new('RGB',(W,H),(226,222,206)); D=ImageDraw.Draw(im); D.rectangle((0,0,W,128),fill=cor); y=cab(D,tit,18,(240,236,220),'impact.ttf',385,62,W); cab(D,sub,y+14,(240,236,220),'arialbd.ttf',380,26,W); y=156
    for k,t in enumerate(linhas):
        D.ellipse((22,y+2,52,y+32),fill=cor); cab_=f('arialbd.ttf',22); D.text((30,y+4),str(k+1),fill=(235,230,215),font=cab_); s=25
        while D.textlength(t,font=f('arialbd.ttf',s))>340: s-=1
        D.text((66,y+3),t,fill=(24,24,26),font=f('arialbd.ttf',s)); y+=58
    D.rectangle((0,H-76,W,H),fill=(28,28,30)); cab(D,rod,H-56,(230,222,190),'arialbd.ttf',390,28,W); return velho(im)
grava(2,oficial((142,92,14),'FEBRE CINZA','CONHEÇA OS SINAIS',['Febre alta e tosse seca','Pele acinzentada','Confusão e fala enrolada','Olhos vermelhos, sem dor','Agressividade: AFASTE-SE'],'ISOLE O DOENTE. NÃO TOQUE.'))
grava(3,oficial((26,58,84),'TOQUE DE RECOLHER','das 18h às 6h, por ordem militar',['Fique em casa, luz apagada','Janelas e portas travadas','Água: só fervida','Não enterre seus mortos','Marque a porta com um X'],'QUEM SAIR SERÁ DETIDO'))
def tinta(cor,des,esc=.4,gota=6): # pincel largo na tábua: falhado e escorrido, sem fundo
    im=Image.new('L',(C,C)); des(ImageDraw.Draw(im)); m=np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)),np.float32)/255; k=ru(6)*.45+ru(40)*.55; m=np.clip(m*1.3-.1,0,1)*np.clip((k-.22)*4.5,0,1); ys,xs=np.nonzero(m>.8)
    for _ in range(gota): q=R.integers(len(ys)); y,x=ys[q],xs[q]; L=int(R.uniform(14,60)); m[y:min(C-3,y+L),x:x+3]=np.maximum(m[y:min(C-3,y+L),x:x+3],.8)
    o=np.zeros((C,C,4),np.float32); o[...,:3]=np.array(cor); o[...,3]=m*255; return o
def soma(a,b): t=b[...,3:]/255; o=a.copy(); o[...,:3]=np.where(a[...,3:]>4,a[...,:3]*(1-t)+b[...,:3]*t,b[...,:3]); o[...,3]=np.maximum(a[...,3],b[...,3]); return o
def lin(L,fonte='impact.ttf'):
    def d(D):
        n=len(L); H=(C-30)/sum(p for _,p in L); y=15
        for t,p in L: cab(D,t,y+H*p*.10,255,fonte,480,int(H*p*.98),C); y+=H*p
    return d
VM=(150,26,18); BR=(205,200,184); PR=(24,23,24)
grava(4,soma(tinta(BR,lin([('VOLTE',1.5),(' ',1.05)])),tinta(VM,lin([(' ',1.75),('PORTO FECHADO',.8)]))))
def cruz(D): D.rectangle((206,20,306,250),fill=255); D.rectangle((141,85,371,185),fill=255)
grava(5,soma(tinta((30,92,58),cruz),tinta(PR,lin([(' ',1.25),('POSTO MÉDICO',.62),('só com febre',.42)],'arialbd.ttf'))))
grava(6,tinta(BR,lin([('SEM ÁGUA',1),('SEM COMIDA',1),('SEM NADA. SIGA.',.8)],'arialbd.ttf')))
grava(7,tinta(BR,lin([('BARCO 3',1.2),('SÓ CRIANÇAS',.8),('ESPERE A CHAMADA',.6)],'arialbd.ttf')))
yy,xx=np.mgrid[0:C,0:C]/C
def dec(i,cor,a): o=np.zeros((C,C,4),np.float32); o[...,:3]=np.array(cor); o[...,3]=np.clip(a,0,1)*255; grava(i,o)
n1=ru(26)*.5+ru(5)*.5; per=lambda s:(lambda q:np.minimum(1,q))(1)
fx=sum(np.clip(1-np.abs(xx-c)/.062,0,1)**.55 for c in(.16,.84)); ran=.72+.28*np.sin(xx*C*.95); dec(8,(14,13,13),fx*ran*(.75+.5*n1)*.97) # duas marcas de pneu
g=np.cos(yy*2*math.pi)*.012+.5; m=np.clip(1-np.abs(xx-g)/(.17+.03*np.sin(yy*4*math.pi)),0,1); fio=.55+.45*np.sin((xx*60+np.sin(yy*6.283)*1.5)); dec(9,(44,6,5),np.clip(m*2.2,0,1)*(.35+.65*fio)*np.clip((n1-.20)*2.4,0,1)*.93)
d=np.hypot(xx-.5,yy-.5)+(ru(60)-.5)*.16+(ru(16)-.5)*.07; o=np.zeros((C,C,4),np.float32); cz=np.clip((ru(9)*.6+ru(40)*.4-.42)*3,0,1)*np.clip((.26-d)*8,0,1); o[...,:3]=np.array([15,14,13])*(1-cz[...,None])+np.array([112,108,101])*cz[...,None]; o[...,3]=np.clip((.45-d)*6,0,1)*240; grava(10,o)
im=Image.new('RGBA',(C,C),(150,142,120,0))
for _ in range(17):
    kp=R.uniform(.62,1); w,h=(46,64) if R.random()<.7 else (60,40); q=Image.new('RGBA',(w,h),tuple(int(v*kp) for v in(206,196,168))+(255,)); D=ImageDraw.Draw(q); [D.line((6,y,w-R.integers(6,20),y),fill=(84,80,74,255),width=1) for y in range(8,h-6,5)]; q=q.rotate(R.uniform(0,360),expand=True,resample=Image.BICUBIC); im.alpha_composite(q,(int(R.uniform(10,C-q.width-10)),int(R.uniform(10,C-q.height-10))))
grava(11,im)
def roupa(i,des,cor,estampa=None,suja=.5,mancha=None):
    im=Image.new('L',(C*2,C*2)); des(ImageDraw.Draw(im)); m=np.asarray(im.resize((C,C),Image.LANCZOS),np.float32)/255; e=np.asarray(im.resize((C,C),Image.LANCZOS).filter(ImageFilter.GaussianBlur(7)),np.float32)/255
    dob=np.asarray(Image.fromarray((R.random((8,34))*255).astype('uint8')).resize((C,C),Image.BICUBIC),np.float32)/255; c=np.ones((C,C,3),np.float32)*np.array(cor); c=c if estampa is None else c*estampa[...,None]; c=c*(.55+.55*dob[...,None])*(.62+.38*np.clip(e*1.6-.5,0,1))[...,None]*(1-suja*.55*np.clip(ru(34)*1.6-.65,0,1))[...,None]*(.93+.07*np.sin(xx*C*2.1)*np.sin(yy*C*2.1))[...,None]
    if mancha is not None: k=np.clip((mancha-np.hypot(xx-.5,(yy-.55)*.8)+(ru(40)-.5)*.3)*9,0,1)[...,None]; c=c*(1-k)+np.array([58,10,8])*k*(.6+.5*dob[...,None])
    o=np.zeros((C,C,4),np.float32); o[...,:3]=np.clip(c,0,255); o[...,3]=m*255; grava(i,o)
def camisa(D): D.polygon([(330,40),(430,20),(512,80),(594,20),(694,40),(990,300),(850,440),(740,330),(752,980),(272,980),(284,330),(174,440),(34,300)],fill=255)
def calca(D): D.polygon([(270,30),(754,30),(800,990),(580,994),(512,330),(444,994),(224,990)],fill=255)
def lencol(D): D.polygon([(20,20),(1004,20),(1000,940),(860,985),(700,950),(520,1000),(320,955),(120,990),(24,950)],fill=255)
def vestido(D): D.polygon([(360,30),(420,20),(512,110),(604,20),(664,30),(700,190),(630,330),(860,930),(700,985),(512,1000),(324,985),(164,930),(394,330),(324,190)],fill=255)
xad=(.55+.45*(np.sin(xx*70)>0))*(.55+.45*(np.sin(yy*70)>0)); flo=1-.35*(np.hypot((xx*9)%1-.5,(yy*9)%1-.5)<.24)
roupa(12,camisa,(166,62,48),xad*1.3); roupa(13,calca,(62,80,108)); roupa(14,lencol,(196,190,172),None,.6,.16); roupa(15,vestido,(206,172,92),flo)
b=A[...,:3]; g_=b[3*C:].mean(2,keepdims=True); b[3*C:]=(g_*.42+b[3*C:]*.58)*.92; I=np.dstack([np.clip(b,0,255),A[...,3]]).astype('uint8'); Image.fromarray(I,'RGBA').save('game/a/tex/avisos_a.png')
Image.fromarray(np.full((8,8,4),(225,128,0,128),np.uint8),'RGBA').save('game/a/tex/avisos_n.png')
# tecidos opacos
B=np.zeros((4*C,4*C,3),np.float32); Hh=np.zeros((4*C,4*C),np.float32); tr=.90+.10*np.sin(xx*C*1.6)*np.sin(yy*C*1.6)
def pano(i,cor,est=None,suj=.6,amassa=1.,risco=0.):
    h=ru(70)*.6+ru(26)*.3+ru(10)*.1; c=np.ones((C,C,3))*np.array(cor); c=c if est is None else (est if est.ndim==3 else c*est[...,None]); s=np.clip(ru(80)*.7+ru(14)*.5-.45,0,1)*suj; c=c*(1-s[...,None])+np.array([74,62,44])*s[...,None]*.8; c=c*(.72+.5*h[...,None]*amassa+(1-amassa)*.25)*tr[...,None]
    if risco: c=c+np.clip(ru(3)-.86,0,1)[...,None]*risco
    y,x=i//4*C,i%4*C; B[y:y+C,x:x+C]=c; Hh[y:y+C,x:x+C]=h*amassa
col=lambda *p:np.stack([np.full((C,C),float(v)) for v in p],2)
lis=np.where((np.sin(xx*50)>.2)[...,None],col(176,170,150),col(58,82,118)); xz=np.where((np.sin(xx*42)>0)[...,None],col(120,40,34),col(150,132,104))*np.where((np.sin(yy*42)>0),1.,.66)[...,None]; est=np.where((np.abs((yy*6)%1-.5)<.09)[...,None],col(166,150,116),col(92,96,98))
pano(0,(0,0,0),xz); pano(1,(0,0,0),lis); pano(2,(54,70,98)); pano(3,(0,0,0),est); pano(4,(92,54,30),None,.35,.45,120); pano(5,(36,58,74),.86+.14*(np.sin(xx*90)>.4),.45,.2,120); pano(6,(168,152,120)); pano(7,(176,142,84),flo)
gr=.86+.14*((xx*16)%1>.08)*((yy*16)%1>.08); pano(8,(44,86,128),gr,.75); pano(9,(62,78,54),gr,.75); pano(10,(150,94,84)); pano(11,(188,182,164),None,.7); pano(12,(17,16,15),None,.15); n3=ru(46)*.25+ru(9)*.3+ru(3)*.45; pano(13,(92,62,42),.30+1.5*np.clip(n3-.14,0,1),.25,.4); pano(14,(74,74,48)); pano(15,(30,30,33),None,.3)
L_=B.mean(2,keepdims=True); B=L_*.38+B*.62
Image.fromarray(np.clip(B,0,255).astype('uint8')).convert('RGBA').save('game/a/tex/panos_a.png')
gy,gx=np.gradient(Hh*34); k=1/np.sqrt(gx*gx+gy*gy+1); N=np.dstack([np.full(Hh.shape,205.),127.5+gy*k*127*1.,np.zeros(Hh.shape),127.5-gx*k*127]).clip(0,255).astype('uint8'); Image.fromarray(N,'RGBA').resize((1024,1024),Image.LANCZOS).save('game/a/tex/panos_n.png')
v=Image.new('RGB',(2048,1024),(96,112,84)); q=Image.fromarray(I,'RGBA').resize((1024,1024)); v.paste(q,(0,0),q); v.paste(Image.open('game/a/tex/panos_a.png').convert('RGB').resize((1024,1024)),(1024,0)); v.save('shots/enf_tex.jpg')
