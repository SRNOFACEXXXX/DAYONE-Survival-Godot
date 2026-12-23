"""Texturas e som do ar (game/src/ar.gd): folhas secas, papel e sacola (ar_folha_a), bolas de fumaça (ar_fumo_a), zumbido (moscas_loop). Tudo gerado aqui.  python tools/ar_tex.py"""
import os,sys,math,random,numpy as np; from PIL import Image,ImageDraw,ImageFilter
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); sys.path.insert(0,R+'/tools'); from wavio import wr
rn=np.random.default_rng(22); r=random.Random(22)
def ruido(n,b,oit=4): # ruído de valor que emenda
    o=np.zeros((n,n)); a=1.; t=0
    for k in range(oit):
        g=rn.random((b,b)); g=np.pad(g,((2,2),(2,2)),'wrap'); im=Image.fromarray(g.astype('f4')).resize(((b+4)*n//b,)*2,Image.BICUBIC); m=2*n//b; o+=a*np.asarray(im)[m:m+n,m:m+n]; t+=a; a*=.5; b=min(b*2,n//2)
    return o/t
C=256; S=4
def folha(lobos,larg,dente,cor,cor2): # contorno em volta da nervura, com dobras, furos e mancha
    L=C*S; im=Image.new('L',(L,L)); d=ImageDraw.Draw(im); pts=[]
    if lobos: # bordo: pontas em leque
        for i in range(361):
            a=math.radians(i); q=abs(math.cos(a*lobos/2))**.9; e=.60+.40*max(0,-math.cos(a)); k=(.20+.62*q*(.72+.28*e))*(1+dente*math.sin(a*41)); k*=.55 if abs(i-180)>172 else 1
            pts.append((L/2+math.sin(a)*k*L*.52,L*.56+math.cos(a)*k*L*.52))
    else:
        for s in(1,-1):
            for i in range(121):
                t=i/120 if s>0 else 1-i/120; w=larg*math.sin(math.pi*t**.78)**.85*(1+dente*math.sin(t*75)); pts.append((L/2+s*w*L+math.sin(t*3)*L*.02,L*(.05+.80*t)))
    d.polygon(pts,fill=255); a=np.asarray(im.filter(ImageFilter.GaussianBlur(S*.6)).resize((C,C),Image.LANCZOS))/255.
    v=Image.new('L',(L,L)); d=ImageDraw.Draw(v); d.line([(L/2,L*.06),(L/2+L*.012,L*.5),(L/2,L*.97)],fill=255,width=S*5)
    for i in range(1,8):
        y=L*(.16+.09*i)
        for s in(1,-1): d.line([(L/2,y+L*.05),(L/2+s*L*.36,y-L*.13)],fill=150,width=S*2)
    v=np.asarray(v.filter(ImageFilter.GaussianBlur(S)).resize((C,C)))/255.; cabo=np.zeros((C,C)); cabo[int(C*.80):int(C*.96),C//2-3:C//2+3]=1; a=np.maximum(a,cabo)
    n=ruido(C,4); n2=ruido(C,16); furo=(n2>.70)&(n>.55); a=np.where(furo,0,a); m=np.clip((n-.35)*2.6,0,1)[...,None]
    c=np.array(cor)*(1-m)+np.array(cor2)*m; c=c*(.72+.55*n2[...,None]); c=c*(1-.28*v[...,None]*(a[...,None]>0)); esc=np.asarray(Image.fromarray((a*255).astype('u1')).filter(ImageFilter.GaussianBlur(9)))/255.; c*=(.55+.45*np.clip(esc*1.25,0,1))[...,None]
    return c,a
def papel(t):
    n=ruido(C,3); n2=ruido(C,24); yy,xx=np.mgrid[0:C,0:C]/C; b=.03+.02*(n2-.5); a=((xx>b)&(xx<1-b)&(yy>b)&(yy<1-b)).astype(float)
    if t==0: # impresso molhado e seco: linhas borradas
        c=np.ones((C,C,3))*np.array([.70,.66,.56]); im=Image.new('L',(C,C)); d=ImageDraw.Draw(im); d.rectangle((40,28,150,40),fill=200)
        for i in range(17):
            if i not in(5,11): d.rectangle((34,56+i*10,r.randint(150,222),59+i*10),fill=130)
        c*=1-.62*np.asarray(im.filter(ImageFilter.GaussianBlur(1)))[...,None]/255.
    elif t==1: # jornal, colunas e foto
        c=np.ones((C,C,3))*np.array([.58,.55,.47]); im=Image.new('L',(C,C)); d=ImageDraw.Draw(im); d.rectangle((18,14,238,34),fill=190); d.rectangle((92,46,164,118),fill=170)
        for q in range(3):
            for i in range(30):
                y=46+i*6.6
                if q==1 and y<124: continue
                d.rectangle((18+q*74,y,18+q*74+r.randint(52,66),y+2),fill=120)
        c*=1-.6*np.asarray(im.filter(ImageFilter.GaussianBlur(.8)))[...,None]/255.
    elif t==2: # papelão rasgado
        c=np.ones((C,C,3))*np.array([.44,.32,.20]); a*=(xx+(n2-.5)*.25<.86); c*=(.9+.1*np.sign(np.sin(xx*190)))[...,None]
    else: # sacola: enrugada, cinza-clara
        c=np.ones((C,C,3))*np.array([.66,.67,.66]); q=np.abs(ruido(C,8)-.5)*2; c*=(.62+.75*q)[...,None]; a=((((xx-.5)/.46)**2+((yy-.5)/.46)**2+(n2-.5)*.5)<1).astype(float)
    dob=1-.16*np.exp(-((xx-.5)*60)**2)-.13*np.exp(-((yy-.52)*60)**2) if t<2 else 1.; c*=(dob*np.clip(.62+.72*n,0,1.12))[...,None]; suj=np.clip((ruido(C,4)-.5)*3,0,1)[...,None]; c=c*(1-suj*.55)+np.array([.26,.21,.14])*suj*.55
    return c,a
F=[folha(0,.27,.03,(.52,.33,.10),(.30,.17,.07)),folha(5,0,.03,(.58,.26,.07),(.34,.13,.05)),folha(0,.20,.05,(.60,.44,.13),(.40,.24,.08)),folha(0,.32,.0,(.34,.21,.11),(.20,.13,.08))]+[papel(i) for i in range(4)]
A=np.zeros((C*2,C*4,4)); 
for i,(c,a) in enumerate(F):
    # cor vaza por baixo do recorte, para a borda não ficar escura no mip
    w=a[...,None]; med=(c*w).sum((0,1))/w.sum(); b=np.asarray(Image.fromarray(np.clip(np.dstack([c*w,a])*255,0,255).astype('u1')).filter(ImageFilter.GaussianBlur(7)))/255.; cb=np.where(b[...,3:]>.02,b[...,:3]/np.maximum(b[...,3:],.02),med); c=np.where(w>.5,c,cb)
    y,x=i//4*C,i%4*C; A[y:y+C,x:x+C,:3]=c; A[y:y+C,x:x+C,3]=a
Image.fromarray(np.clip(A*255,0,255).astype('u1')).save(R+'/game/a/tex/ar_folha_a.png')
P=np.zeros((512,512,4)); yy,xx=np.mgrid[0:256,0:256]/128.-1+1/256
for i in range(4): # nuvens macias de borda rasgada: cor = volume, alfa = densidade
    n=ruido(256,4,5); m=ruido(256,6,5); q=np.hypot(xx,yy); a=np.clip(1.05-q*1.12-(n-.5)*1.5,0,1)**1.3*np.clip(.35+m*1.3,0,1); a*=np.clip((1-q)*5,0,1); l=np.clip(.70+.9*(m-.5)-.18*yy,0,1); P[i//2*256:i//2*256+256,i%2*256:i%2*256+256]=np.dstack([l,l,l,a])
Image.fromarray((P*255).astype('u1')).save(R+'/game/a/tex/ar_fumo_a.png')
# moscas: três, cada uma com seu tom de asa, que chega, passa e pousa; laço de 9 s sem emenda
SR=22050; T=9; N=SR*T; t=np.arange(N)/SR; o=np.zeros(N); lento=lambda k,s: sum(np.sin(2*np.pi*j*t/T+rn.random()*6.28)*rn.normal()/(1+j*s) for j in range(1,k+1))
for f0,g in((172,1.),(205,.8),(148,.6)):
    x=lento(26,.12); x/=np.abs(x).max(); f=f0*(1+.07*x+.004*lento(200,.02)); f*=round(f.sum()/SR)*SR/f.sum(); ph=2*np.pi*np.cumsum(f)/SR; a=np.clip(lento(14,.10)*.42+.12,0,1)**1.3; s=sum(np.sin(ph*k+k*k)*w for k,w in((1,.55),(2,1.),(3,.62),(4,.42),(5,.26),(6,.20),(7,.12),(8,.09),(10,.05)))
    o+=g*a*s*(1+.22*np.sin(ph/7)*0+.12*rn.normal(size=N))
f=np.fft.rfft(o); fr=np.fft.rfftfreq(N,1/SR); o=np.fft.irfft(f/np.sqrt(1+(fr/2400)**4)/np.sqrt(1+(110/np.maximum(fr,1))**4),N); wr(R+'/game/a/som/moscas_loop.wav',o/np.abs(o).max()*.7,SR); print('OK texturas e zumbido')
