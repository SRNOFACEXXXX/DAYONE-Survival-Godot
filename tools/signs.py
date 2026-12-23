"""Placas e cartazes (texto próprio, gasto). 8 placas 1024x128 em sign_a.png; pichações em decal_a.png"""
from PIL import Image,ImageDraw,ImageFont,ImageFilter; import numpy as np,os
X=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../game/a/tex/'); F='C:/Windows/Fonts/'; r=np.random.default_rng(4)
def noise(w,h,c): 
    o=np.zeros((h,w))
    for i in range(5): k=c*2**i; o+=np.asarray(Image.fromarray(r.random((max(2,h*k//w+2),k+2)).astype('f')).resize((w,h),3))*.5**i
    return (o-o.min())/(o.max()-o.min())
L=[('MERCEARIA TAUÁ','impact.ttf',(214,196,150),(130,34,26)),('FARMÁCIA POPULAR','arialbd.ttf',(222,226,220),(26,92,70)),('BAR DO PORTO','georgiab.ttf',(46,66,82),(226,200,140)),('PADARIA AURORA','georgiaz.ttf',(196,150,84),(70,34,20)),('PESCADOS & GELO','impact.ttf',(60,104,124),(232,232,220)),('OFICINA MARÉ','arialbd.ttf',(52,52,50),(214,164,50)),('HOTEL ATLÂNTICO','georgiab.ttf',(226,218,200),(40,60,88)),('MATERIAL DE CONSTRUÇÃO','impact.ttf',(190,90,40),(240,230,210)),('POSTO TAUÁ','impact.ttf',(150,34,26),(238,230,210)),('ZONA DE QUARENTENA','arialbd.ttf',(206,170,40),(24,22,20))]
A=Image.new('RGB',(1024,1280))
for i,(t,f,b,c) in enumerate(L):
    im=Image.new('RGB',(1024,256),b); d=ImageDraw.Draw(im); s=150
    while True:
        ft=ImageFont.truetype(F+f,s); bb=d.textbbox((0,0),t,font=ft)
        if bb[2]-bb[0]<900: break
        s-=4
    d.rectangle([14,14,1009,241],outline=c,width=6); d.text((512-(bb[0]+bb[2])/2,128-(bb[1]+bb[3])/2),t,font=ft,fill=c); a=np.asarray(im).astype(float); n=noise(1024,256,6); n2=noise(1024,256,30); rust=np.array([86,56,38]); k=np.clip((n-.62)*7+(n2-.5)*1.2,0,1)[...,None]; a=a*(.72+.35*n2[...,None])*(1-k)+rust*(.6+.6*n2[...,None])*k; A.paste(Image.fromarray(np.clip(a,0,255).astype('u1')).resize((1024,128),Image.LANCZOS),(0,i*128))
A.save(X+'sign_a.png'); N=np.zeros((64,64,4),'u1'); N[:]=(170,128,0,128); Image.fromarray(N,'RGBA').save(X+'sign_n.png'); Image.fromarray(N,'RGBA').save(X+'cloth_n.png')
n=noise(512,512,8); w=(np.indices((512,512)).sum(0)%4<2)*.06; c=np.clip(.72+.25*n-.0+w,0,1); Image.fromarray((np.dstack([c]*3+[np.ones_like(c)])*255).astype('u1'),'RGBA').save(X+'cloth_a.png')
