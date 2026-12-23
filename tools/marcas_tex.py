"""Pichações, avisos, sangue e fuligem desenhados aqui (spray com respingo e escorrido) -> game/a/tex/marcas_{a,n}.png, 4x4 células de 512"""
import numpy as np, math, sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,'tools'); C=512; R=np.random.default_rng(5); A=np.zeros((4*C,4*C,4),np.float32); F='C:/Windows/Fonts/'
def ruido(n,s): return np.asarray(Image.fromarray((R.random((max(2,n//s),max(2,n//s)))*255).astype('uint8')).resize((n,n),Image.BICUBIC),np.float32)/255
def poe(i,cor,m,esc=1.):
    y,x=i//4*C,i%4*C; c=A[y:y+C,x:x+C]; m=np.clip(m,0,1)[...,None]; k=np.array(cor,np.float32)*(1-.25*(1-esc)); a=c[...,3:]; o=m+a*(1-m); c[...,:3]=np.where(o>0,(k*m+c[...,:3]*a*(1-m))/np.maximum(o,1e-4),k); c[...,3:]=o
def spray(i,cor,des,gota=7,larg=1.,pressao=.95):
    im=Image.new('L',(C,C)); d=ImageDraw.Draw(im); des(d); im=im.rotate(R.uniform(-5,5),resample=Image.BICUBIC); m=np.asarray(im.filter(ImageFilter.GaussianBlur(2.2)),np.float32)/255; h=np.asarray(im.filter(ImageFilter.GaussianBlur(11)),np.float32)/255
    m=np.clip(m*1.25,0,1)*(.80+.3*ruido(C,24))*pressao; m=np.maximum(m,(R.random((C,C))<h*.33)*h*.9); ys,xs=np.nonzero(m>.7)
    for _ in range(gota): # tinta que escorreu
        if not len(ys): break
        q=R.integers(len(ys)); y,x=ys[q],xs[q]; L=int(R.exponential(60))+18; w=R.uniform(1.4,3.); yy=np.arange(y,min(C-6,y+L)); 
        for k in yy: t=(k-y)/L; X=np.arange(max(0,int(x-4)),min(C,int(x+5))); m[k,X]=np.maximum(m[k,X],np.clip(w*(1.1-.5*t)-np.abs(X-x),0,1)*.9)
    m*=np.clip(ruido(C,40)*1.6+.35,0,1); poe(i,cor,m)
def txt(L,f='Inkfree.ttf',esp=9):
    def d(D):
        n=len(L); H=430//n
        for k,t in enumerate(L):
            s=H; 
            while s>20:
                q=ImageFont.truetype(F+f,s); b=D.textbbox((0,0),t,font=q,stroke_width=esp)
                if b[2]-b[0]<455 and b[3]-b[1]<H*1.02: break
                s-=6
            D.text((C/2-(b[0]+b[2])/2+R.uniform(-8,8),40+H*(k+.5)-(b[1]+b[3])/2),t,fill=255,font=q,stroke_width=esp,stroke_fill=255)
    return d
def risco(P,w):
    def d(D):
        for p in P: D.line([tuple(q) for q in p],fill=255,width=w,joint='curve'); [D.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=255) for x,y in p]
    return d
def bio(D,cx=256,cy=256,r=150,f=255):
    for a in(90,210,330):
        x,y=cx+math.cos(math.radians(a))*r*.62,cy-math.sin(math.radians(a))*r*.62; q=r*.62; D.ellipse((x-q,y-q,x+q,y+q),fill=f)
    for a in(90,210,330):
        x,y=cx+math.cos(math.radians(a))*r*.80,cy-math.sin(math.radians(a))*r*.80; q=r*.47; D.ellipse((x-q,y-q,x+q,y+q),fill=0); x,y=cx+math.cos(math.radians(a))*r*1.3,cy-math.sin(math.radians(a))*r*1.3; q=r*.20; D.ellipse((x-q,y-q,x+q,y+q),fill=0); D.line((cx,cy,cx+math.cos(math.radians(a))*r*.45,cy-math.sin(math.radians(a))*r*.45),fill=0,width=int(r*.07))
    q=r*.13; D.ellipse((cx-q,cy-q,cx+q,cy+q),fill=0); o=Image.new('L',(C,C)); e=ImageDraw.Draw(o); e.ellipse((cx-r*.62,cy-r*.62,cx+r*.62,cy+r*.62),outline=f,width=int(r*.13)); g=Image.new('L',(C,C)); e2=ImageDraw.Draw(g)
    for a in(90,210,330): x,y=cx+math.cos(math.radians(a))*r*.80,cy-math.sin(math.radians(a))*r*.80; q=r*.42; e2.ellipse((x-q,y-q,x+q,y+q),fill=255)
    D._image.paste(f,mask=Image.composite(o,Image.new('L',(C,C)),g))
V=(.42,.035,.03); P=(.025,.025,.028); B=(.80,.79,.74); Y=(.78,.55,.05); Z=(.06,.17,.36); O=(.72,.24,.03)
spray(0,V,txt(['SOCORRO'],esp=11)); spray(1,P,txt(['NÃO','ENTRE'],esp=12)); spray(2,V,txt(['MORTOS','LÁ DENTRO'],esp=9)); spray(3,B,txt(['ELES','OUVEM'],esp=11))
spray(4,O,risco([[(70,70),(440,440)],[(440,70),(70,440)]],20)); spray(4,O,lambda D:(D.text((225,40),'14/3',fill=255,font=ImageFont.truetype(F+'Inkfree.ttf',70),stroke_width=4),D.text((395,215),'0',fill=255,font=ImageFont.truetype(F+'Inkfree.ttf',90),stroke_width=4),D.text((225,380),'2 †',fill=255,font=ImageFont.truetype(F+'Inkfree.ttf',80),stroke_width=4),D.text((40,215),'EB',fill=255,font=ImageFont.truetype(F+'Inkfree.ttf',80),stroke_width=4)),2)
spray(5,P,lambda D:bio(D),9); spray(6,B,txt(['PORTO','É SEGURO?'],esp=8)); spray(6,V,risco([[(40,330),(470,300)],[(50,370),(480,345)]],16),4)
spray(7,Z,lambda D:(txt(['BASE'],esp=11)(D),risco([[(60,440),(430,440)],[(360,390),(440,440),(360,490)]],18)(D)))
spray(8,P,txt(['deus','nos deixou'],esp=6)); spray(9,V,txt(['ÁREA DE','QUARENTENA'],'impact.ttf',1),2)
# sangue: jato, poça, mãos arrastadas
def sangue(i,tipo):
    yy,xx=np.mgrid[0:C,0:C]; m=np.zeros((C,C),np.float32); n=ruido(C,18)*.6+ruido(C,60)*.4
    if tipo=='jato':
        for _ in range(260): a=R.normal(-1.2,.55); d=R.gamma(2.2,55); x,y=256+math.cos(a)*d*.9,300+math.sin(a)*d*.8; r=max(1.2,R.exponential(7)*(1-d/600)); q=(slice(max(0,int(y-40)),int(y+40)),slice(max(0,int(x-40)),int(x+40))); m[q]=np.maximum(m[q],np.clip(r-np.hypot(xx[q]-x,yy[q]-y),0,1))
        m=np.maximum(m,np.clip((70-np.hypot(xx-256,(yy-300)*1.1)+n*70-45)/6,0,1)); ys,xs=np.nonzero(m>.8)
        for _ in range(26):
            q=R.integers(len(ys)); y,x=ys[q],xs[q]; L=int(R.uniform(30,170)); w=R.uniform(1.5,4)
            for k in range(y,min(C-4,y+L)): X=np.arange(max(0,x-6),min(C,x+7)); m[k,X]=np.maximum(m[k,X],np.clip(w*(1-.5*(k-y)/L)-np.abs(X-x),0,1))
    elif tipo=='poca': m=np.clip((190-np.hypot(xx-256,(yy-256)*1.25)+(n-.5)*230)/9,0,1)
    else:
        for h in range(3):
            x0,y0=110+h*140+R.uniform(-15,15),110+R.uniform(-30,40)
            for f_ in range(5): dx=(f_-2)*17; ang=(f_-2)*.16; L=[46,62,68,60,40][f_]; [m.__setitem__((slice(None),slice(None)),np.maximum(m,np.clip(8-np.hypot(xx-(x0+dx+math.sin(ang)*t),yy-(y0-math.cos(ang)*t)),0,1)*.9)) for t in range(18,L,7)]
            m=np.maximum(m,np.clip(30-np.hypot(xx-x0,(yy-y0)*1.1),0,1)*.9); k=(yy>y0)&(np.abs(xx-x0-(yy-y0)*.12)<36); m=np.maximum(m,k*np.clip(1-(yy-y0)/260,0,1)*(ruido(C,6)*.5+.45)*(np.sin(xx*.7)*.2+.7))
    poe(i,(.034,.0045,.004),m*(.72+.3*n))
sangue(10,'jato'); sangue(11,'poca'); sangue(12,'mao')
yy,xx=np.mgrid[0:C,0:C]/C; n=ruido(C,30)*.5+ruido(C,90)*.5; poe(13,(.012,.011,.010),np.clip((1-np.abs(xx-.5)*2.1-.12+(n-.5)*.9)*1.5,0,1)*np.clip((yy-.02)*1.5+(n-.5)*.8,0,1)*.96*np.clip((1-yy)*14,0,1)) # fuligem que subiu da janela
n=ruido(C,12)*.4+ruido(C,48)*.6; q=np.hypot(xx-.5,yy-.5)+(n-.5)*.42; poe(14,(.135,.082,.060),np.clip((.40-q)*22,0,1)*(.86+.14*(np.sin(yy*C/11.)>-.75))); t=np.abs((yy*C/34.)%1-.5)<.06; u=np.abs(((xx*C/76.)+(np.floor(yy*C/34.)%2)*.5)%1-.5)<.03; y,x=3*C,2*C; w=A[y:y+C,x:x+C]; w[...,:3]=np.where((t|u)[...,None],w[...,:3]*.45,w[...,:3]*(.45+1.1*n[...,None])*np.array([1,1.02,1.05])) # reboco caído com tijolo à mostra
spray(15,V,txt(['VIVOS','AQUI'],esp=11)); spray(15,P,risco([[(60,110),(450,420)],[(450,100),(70,430)]],18),5)
a=A[...,3]; bl=np.asarray(Image.fromarray((A[...,:3]*255).clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(9)),np.float32)/255; al=np.asarray(Image.fromarray((a*255).astype('uint8')).filter(ImageFilter.GaussianBlur(9)),np.float32)/255
rgb=np.where(a[...,None]>.25,A[...,:3],np.where(al[...,None]>.004,bl/np.maximum(al[...,None],.004),A[...,:3])); I=np.dstack([np.clip(rgb,0,1)**(1/2.2)*255,a*255]).clip(0,255).astype('uint8'); Image.fromarray(I,'RGBA').save('game/a/tex/marcas_a.png'); Image.fromarray(np.full((8,8,4),(210,128,0,128),np.uint8),'RGBA').save('game/a/tex/marcas_n.png')
H='src_assets/dl/fab/hera/English_Ivy_rkEit_High_4K_Billboard_'; b=Image.open(H+'BaseColor.jpg').convert('RGB').resize((2048,2048),Image.LANCZOS); o=Image.open(H+'Opacity.jpg').convert('L').resize((2048,2048),Image.LANCZOS); b=np.asarray(b,np.float32); b=(255*(b/255)**.80*np.array([1.02,1.0,.92])).clip(0,255).astype('uint8'); Image.fromarray(np.dstack([b,np.asarray(o)]),'RGBA').save('game/a/tex/hera_p_a.png')
nn=np.asarray(Image.open(H+'Normal.jpg').convert('RGB').resize((1024,1024),Image.LANCZOS)); Image.fromarray(np.dstack([np.full(nn.shape[:2],190,np.uint8),255-nn[...,1]*0-0*nn[...,1]-(255-nn[...,1]),np.zeros(nn.shape[:2],np.uint8),nn[...,0]]),'RGBA').save('game/a/tex/hera_p_n.png')
bg=Image.new('RGB',(2048,2048),(150,140,125)); q=Image.open('game/a/tex/marcas_a.png'); bg.paste(q,mask=q); bg.resize((1000,1000)).save('shots/t.jpg')
