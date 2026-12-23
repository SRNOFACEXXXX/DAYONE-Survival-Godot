"""Aeródromo: menos terra nua, pátio de asfalto na frente dos armazéns, trilha só onde se anda, capim nas juntas da pista, contêineres, tanques e o helicóptero caído.
Roda dentro do mapa.sh, depois do quintal.py. ctrl parte sempre de src_assets/antes_aero/ctrl.pngb."""
import json,math,random,os,numpy as np
from PIL import Image,ImageDraw
from scipy_lite import borra
L=2048; K=L/1536; R=random.Random(5); W=json.load(open('game/w/world.json',encoding='utf8')); M=json.load(open('game/a/props.json')); E='src_assets/aerodromo.json'
if os.path.exists(E): v={tuple(k) for k in json.load(open(E))}; W['props']=[p for p in W['props'] if (p[0],round(p[1],2),round(p[3],2)) not in v]
n=W['n']; H=np.fromfile('game/w/height.bin','<f4').reshape(n,n)
def h(x,z): u,v=(x+768)/1.5,(z+768)/1.5; i,j=int(u),int(v); a,b=u-i,v-j; return float((H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b)
C=np.array(Image.open('src_assets/antes_aero/ctrl.pngb').convert('RGBA')).astype('f4')/255; G=np.array(Image.open('game/w/grass.pngb').convert('RGB')).astype('f4')/255
px=lambda x,z:((x+768)*K,(z+768)*K); ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
Z,X=np.mgrid[0:L,0:L]; X=(X+.5)/K-768; Z=(Z+.5)/K-768; reg=ss(-600,-570,X)*ss(-150,-175,X)*ss(-560,-535,Z)*ss(-372,-392,Z)
rg=np.random.default_rng(9); ru=np.zeros((L,L),'f4')
for q,a in((512,.5),(256,.3),(1024,.2)): t=rg.random((q,q)).astype('f4'); ru+=a*np.array(Image.fromarray((t*255).astype('u1')).resize((L,L),Image.BICUBIC))/255
ru=(ru-.5)*2.4 # ruído -1..1 em manchas de 1,5 a 6 m
def masc(f,bl): m=Image.new('L',(L,L),0); f(ImageDraw.Draw(m)); return borra(np.array(m).astype('f4')/255,bl)
def ret(d,p,m=0.,v=255): c,s=math.cos(p[4]),math.sin(p[4]); w,l=M[p[0]]['d'][0]*p[5]/2+m,M[p[0]]['d'][2]*p[5]/2+m; d.polygon([px(p[1]+u*c+k*s,p[3]-u*s+k*c) for u,k in((-w,-l),(w,-l),(w,l),(-w,l))],fill=v)
B=[p for p in W['props'] if p[0][:2]=='c_' and -600<p[1]<-150 and -560<p[3]<-372]; lin=lambda d,q,w:d.line([px(*k) for k in q],fill=255,width=max(1,round(w*K)),joint='curve')
patio=masc(lambda d:d.rectangle([*px(-409,-495),*px(-329,-479.2)],fill=255),1.)
def tri(d):
    for a in B:
        if a[0]=='c_armazem': lin(d,[(a[1]+5.2,a[3]+13),(a[1]+5.6,-430)],3.2)
        elif a[0]=='c_tenda': f=1 if math.cos(a[4])>0 else -1; lin(d,[(a[1],a[3]),(a[1]+R.uniform(-1,1),a[3]+f*6)],2.)
        elif a[0]=='c_alojamento': c,s=math.cos(a[4]),math.sin(a[4]); [lin(d,[(a[1]+u*c+2.7*s,a[3]-u*s+2.7*c),(a[1]+u*c+7*s,a[3]-u*s+7*c)],1.4) for u in(-3.4,3.4)]
    lin(d,[(-495,-464),(-470,-464.5),(-440,-464)],2.6); lin(d,[(-486,-478),(-486,-492)],3.); lin(d,[(-477,-450),(-462,-430)],2.4); lin(d,[(-440,-450),(-420,-458),(-404,-450),(-372,-446),(-340,-446),(-300,-448)],2.2); lin(d,[(-300,-452),(-262,-458),(-222,-460),(-208,-446),(-205,-430)],2.4)
    lin(d,[(-460,-411),(-400,-412.5),(-330,-412),(-290,-414)],2.); d.ellipse([*px(-268,-468),*px(-252,-452)],fill=255)
tr=masc(tri,1.2); asf=np.maximum(C[...,3],patio*reg); casa=masc(lambda d:[ret(d,p,.55) for p in B],.5)
terra=np.clip(tr*1.25+ru*.25,0,1)*ss(.18,.4,tr); terra=np.maximum(terra,ss(.2,.75,C[...,0])*np.clip(.30+ru*.55,0,.6)) # a terra velha vira mancha
C[...,0]=C[...,0]*(1-reg)+np.where(C[...,3]>.02,np.minimum(C[...,0],.85),terra)*reg; C[...,3]=np.where(patio*reg>.02,np.maximum(C[...,3],patio*np.clip(1+ru*.2,0,1)),C[...,3])
novo=np.clip(.62+ru*.45,.16,1)*ss(.55,.25,C[...,0])*(1-ss(.05,.3,asf))*(1-ss(.1,.5,casa)); G[...,0]=G[...,0]*(1-reg)+np.maximum(novo,G[...,0]*(1-ss(.05,.3,patio))*(1-ss(.1,.5,casa))*ss(.75,.4,C[...,0]))*reg
bd=((np.abs(Z+506)>10.6)&(np.abs(Z+506)<13.4)&(X>-566)&(X<-174)); jt=((np.abs(np.abs(Z+506)-6.5)<.45)&(X>-560)&(X<-180)); G[...,0]=np.where(bd,np.maximum(G[...,0],np.clip(ru*1.1-.05,0,.6)),G[...,0]); G[...,0]=np.where(jt,np.maximum(G[...,0],np.clip(ru*1.4-.75,0,.35)),G[...,0]) # mato na borda e na junta
Image.fromarray((np.clip(C,0,1)*255+.5).astype('u1')).save('game/w/ctrl.pngb',format='PNG'); Image.fromarray((np.clip(G,0,1)*255+.5).astype('u1')).save('game/w/grass.pngb',format='PNG')
A_=lambda x,z:asf[int((z+768)*K),int((x+768)*K)]*reg[int((z+768)*K),int((x+768)*K)]; W['trees']=[t for t in W['trees'] if A_(t[1],t[3])<.25]; W['props']=[p for p in W['props'] if not(p[0] in('barrel_a','barrel_b','tyre','crate_b','milcrate') and len(p)<8 and patio[int((p[3]+768)*K),int((p[1]+768)*K)]>.4)] # pátio e portões livres
O=[(p[1],p[3],max(M[p[0]]['d'][0],M[p[0]]['d'][2])*p[5]/2) for p in W['props'] if p[0] in M and p[0][:2]!='c_']; NP=[]
def poe(k,x,z,rot,dy=0.,f=0):
    d=M[k]['d']; r=max(d[0],d[2])/2; c,s=math.cos(rot),math.sin(rot); w,l=d[0]/2,d[2]/2; y=[h(x+u*c+v*s,z-u*s+v*c) for u,v in((-w,-l),(w,-l),(w,l),(-w,l),(0,0))]
    if not f and any((x-a)**2+(z-b)**2<(r*.8+q*.8)**2 for a,b,q in O): print('  sem espaço',k,x,z); return
    W['props'].append([k,round(x,3),round(min(y)+(max(y)-min(y))*.35-.02+dy,3),round(z,3),round(rot,3),1.,0.]); O.append((x,z,r)); NP.append((k,round(x,2),round(z,2)))
m=math.pi/2; hc=M['cont_a']['d'][1]
poe('cont_b',-374.4,-470.5,m); poe('cont_a',-371.6,-470.1,m+.02,0,1); poe('cont_c',-374.3,-470.2,m+.03,hc,1); poe('cont_c',-363.2,-461.,m-.06); poe('cont_a',-413.,-484.5,.08); poe('cont_b',-328.,-463.,m+.05); poe('cont_a',-328.,-470.2,m-.03,0,1) # contêineres
poe('heli',-318.,-486.5,.65,-.28) # caiu entre a pista e o pátio
for i in range(3): poe('tanque',-263.+i*.1,-441.-i*2.4,.02*i,0,1)
for k,x,z,a in(('mil_palete',-407.6,-476.,.1),('mil_airdrop',-331.,-482.6,.4),('mil_pilha',-376.6,-480.4,.2),('mil_obus',-362.,-481.,1.4),('mil_bombas',-407.8,-471.8,1.6),('mil_arma',-364.2,-480.2,.9),('barrier_b',-352.,-496.5,.1),('barrier_b',-360.,-496.2,-.1),('barrier_a',-376.,-496.4,.05),('mil_pilha',-479.,-448.5,.3),('mil_airdrop',-490.5,-448.,1.2),('mil_bau',-481.4,-449.,.1),('mil_palete',-215.,-459.,.7),('mil_obus',-228.4,-460.4,.2),('barrel_b',-259.4,-440.2,.3),('barrel_a',-259.2,-441.4,1.),('jerrycan',-259.6,-443.,2.),('caminhao',-357.5,-489.,.12),('van',-398.,-488.,3.0),('tyre',-343.,-483.,.4)): poe(k,x,z,a)
json.dump(NP,open(E,'w')); json.dump(W,open('game/w/world.json','w',encoding='utf8')); print('OK aeródromo: objetos',len(NP),'capim novo m2',int((novo*reg>.2).sum()*.5625))
