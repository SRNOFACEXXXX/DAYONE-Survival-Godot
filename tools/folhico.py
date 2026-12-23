"""Chão da mata: humo escuro, agulha de pinheiro, folha seca e graveto, sem emenda -> game/a/tex/g_forest_a.png (rgb + altura no alfa)"""
import numpy as np,math,random
from PIL import Image,ImageDraw,ImageFilter
S=2048; R=random.Random(9); rg=np.random.default_rng(9)
def ru(c): a=rg.random((c,c)).astype('f4'); a=np.pad(a,2,mode='wrap'); im=Image.fromarray(a).resize(((c+4)*S//c,)*2,Image.BICUBIC); o=2*S//c; return np.asarray(im)[o:o+S,o:o+S]
b=ru(8)*.25+ru(32)*.3+ru(128)*.25+ru(512)*.2; b=(b-b.min())/(b.max()-b.min()); im=Image.fromarray((np.stack([26+b*46,20+b*36,13+b*24],2)).astype('u1')); alt=Image.fromarray((b*70).astype('u1'))
def camada(f,n,sb,h0,h1): # desenha n peças com sombra embaixo, repetindo na borda
    global im,alt
    cor=Image.new('RGB',(S,S)); m=Image.new('L',(S,S),0); dc=ImageDraw.Draw(cor); dm=ImageDraw.Draw(m)
    for _ in range(n):
        x,y=R.random()*S,R.random()*S; P=f(x,y)
        for ox in(-S,0,S):
            for oy in(-S,0,S):
                if -140<x+ox<S+140 and -140<y+oy<S+140:
                    for pol,c in P: q=[(a+ox,b_+oy) for a,b_ in pol]; dc.polygon(q,fill=c); dm.polygon(q,fill=255)
    a=np.asarray(m.filter(ImageFilter.GaussianBlur(4)),'f4')/255; a=np.roll(a,(sb,sb),(0,1)); im=Image.fromarray((np.asarray(im,'f4')*(1-.62*a[...,None])).astype('u1')); im.paste(cor,(0,0),m); alt=Image.fromarray(np.where(np.asarray(m)>0,h1,(np.asarray(alt,'f4')*(1-.2*a))).astype('u1'))
def risca(x,y,l,w,c,cv=0):
    a=R.random()*6.283; n=6; e=[];d=[]
    for i in range(n+1): t=i/n-.5; aa=a+cv*t; px,py=x+math.cos(aa)*l*t,y+math.sin(aa)*l*t; ww=w*(1-.5*abs(t)*1.4)/2; e.append((px-math.sin(aa)*ww,py+math.cos(aa)*ww)); d.append((px+math.sin(aa)*ww,py-math.cos(aa)*ww))
    return [(e+d[::-1],c)]
def var(c,v=.25): k=1+R.uniform(-v,v); return tuple(int(max(0,min(255,q*k*(1+R.uniform(-.06,.06))))) for q in c)
AG=((112,72,38),(134,92,50),(88,54,30),(70,46,27),(150,112,66)); FO=((128,78,32),(150,98,40),(98,58,28),(120,92,46),(74,48,28),(158,116,54),(84,74,36))
def agulha(x,y): return risca(x,y,R.uniform(34,70),R.uniform(3,4.6),var(R.choice(AG)),R.uniform(-.5,.5))
def folha(x,y):
    a=R.random()*6.283; l=R.uniform(34,62); w=l*R.uniform(.24,.36); c=var(R.choice(FO)); ca,sa=math.cos(a),math.sin(a); g=lambda u,v:(x+u*ca-v*sa,y+u*sa+v*ca); n=9; T=[i/n for i in range(n+1)]; f=lambda t:w*math.sin(math.pi*t**.8)*(1+R.uniform(-.13,.13)); cu=R.uniform(-9,9)
    e=[g((t-.5)*2*l*.9,-f(t)+cu*math.sin(math.pi*t)) for t in T]; d=[g((t-.5)*2*l*.9,f(t)+cu*math.sin(math.pi*t)) for t in T]; mm=[g((t-.5)*2*l*.9,cu*math.sin(math.pi*t)) for t in T]
    es=tuple(int(q*.74) for q in c); cl=tuple(min(255,int(q*1.3)) for q in c); P=[(e+mm[::-1],c),(mm+d[::-1],es)]; mm2=[(p[0]+1.8,p[1]+1.8) for p in mm]; return P+[(mm+mm2[::-1],cl)]
def graveto(x,y): return risca(x,y,R.uniform(90,230),R.uniform(7,13),var((92,74,56)),R.uniform(-.5,.5))
camada(agulha,5200,3,0,95); camada(folha,420,5,0,130); camada(agulha,3800,3,0,140); camada(folha,300,6,0,180); camada(graveto,34,8,0,235); camada(agulha,1300,3,0,200)
o=im.resize((1024,1024),Image.LANCZOS); o.putalpha(alt.resize((1024,1024),Image.BOX)); o.save('game/a/tex/g_forest_a.png'); print('OK folhiço',np.asarray(im).reshape(-1,3).mean(0).round())
