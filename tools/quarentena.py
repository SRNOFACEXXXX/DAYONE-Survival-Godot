# executado dentro de apocalipse.py: a Base Aérea virou zona de quarentena e caiu. Barreira na estrada, triagem cercada, mortos ensacados, última defesa na pista.
pi=math.pi; bx,bz,ba=-282.1,-413.5,-.20
def gl(x,z,a,u,v): c,s=math.cos(a),math.sin(a); return x+u*c+v*s,z-u*s+v*c
base=min(h(*gl(bx,bz,ba,u,0)) for u in range(-14,15,2))
limpo=[]
def livra(x,z,r_): limpo.append((x,z,r_))
# 1 barreira militar na estrada (muro com guaritas e uma folha de portão)
poe('c_postoq',bx,bz,ba,base-.05); [livra(*gl(bx,bz,ba,u,0),3.4) for u in range(-14,15,3)]
x,z=gl(bx,bz,ba,-3.55,.0); poe('portao_q',x,z,ba,base)
x,z=gl(bx,bz,ba,5.9,-3.2); poe('portao_q',x,z,ba+1.25,h(x,z)-.03) # folha aberta, encostada
for u,v,a in((9.5,9,.2),(11.2,9.4,-.1),(1.2,14,.05),(-.6,14.3,.3),(9,19.5,-.15),(10.7,19.2,.1)): x,z=gl(bx,bz,ba,u,v); poe('barrier_b' if u>5 else 'barrier_a',x,z,ba+a)
for u,v,a in((-9,4.5,0),(-5.6,4.6,.08),(12.4,-6,1.5)): x,z=gl(bx,bz,ba,u,v); poe('sacos',x,z,ba+a)
for n,u,v,a in(('placa_q',7.4,5.6,-.1),('placa_n',-1.9,6.,.12),('placa_b',-13,5,.1)): x,z=gl(bx,bz,ba,u,v); poe(n,x,z,ba+a)
x,z=gl(bx,bz,ba,-3.4,11); poe('m725',x,z,ba+1.45); x,z=gl(bx,bz,ba,3.9,24); poe('policia',x,z,ba+1.2)
def sangue(x,z,s=1.): add.append(['poca',round(x+.1,2),round(h(x,z)+.03,3),round(z,2),r.uniform(0,6.28),s,0.])
def morto(n,x,z,a,s=1.): poe(n,x,z,a,h(x,z)+.015); sangue(x,z,s)
for n,u,v,a in(('morto_b',6.6,8,1.),('morto_d',-7,6.6,.3),('morto_a',5.2,12.4,2.),('morto_c',8.2,14.6,4.),('morto_a',2.4,17.6,5.2),('morto_c',5.8,-5.6,.4)): x,z=gl(bx,bz,ba,u,v); morto(n,x,z,a,r.uniform(.9,1.4))
# 2 triagem: cercado entre os armazéns e o pátio
X0,X1,Z0,Z1=-376,-344,-451,-436.5; PX=-361.
def cerca(xa,za,xb,zb,vao=()):
    L=math.hypot(xb-xa,zb-za); k=int(round(L/1.92)); a=-math.atan2(zb-za,xb-xa)
    for i in range(k+1):
        t=i/k; poe('fence_13',xa+(xb-xa)*t,za+(zb-za)*t,a) if not any(p+.4<t*L<q-.4 for p,q in vao) else None
        if i==k: break
        m=(i+.5)/k*L
        if any(p<m<q for p,q in vao): continue
        poe('fence_10',xa+(xb-xa)*(i+.5)/k,za+(zb-za)*(i+.5)/k,a)
cerca(X0,Z1,X1,Z1,((PX-X0-2.6,PX-X0+2.6),)); cerca(X0,Z0,X1,Z0,((11.4,15.2),)); cerca(X0,Z0,X0,Z1); cerca(X1,Z0,X1,Z1,((8,10.4),))
for x in range(X0,X1+1,3):
    for z in(-451,-447,-443,-439,-436): livra(x,z,2.4)
poe('c_tenda',-371.2,-444.5,pi/2); poe('c_tenda',-349.2,-444.8,-pi/2) # bocas viradas para o centro
for i in range(9): poe('corpo_saco' if i%4!=3 else 'corpo_coberto',-366.4+i*1.35,-448.7+r.uniform(-.12,.12),pi/2+r.uniform(-.08,.08))
for i in range(4): poe('corpo_saco',-363.9+i*1.4,-445.6+r.uniform(-.15,.15),pi/2+r.uniform(-.1,.1))
poe('generator',-353.6,-438.6,.3); poe('mil_bau',-355.2,-438.4,.1); poe('barrel_stove',-364.6,-439.8,0); poe('mil_pilha',-374.2,-438.4,.1); poe('medbox',-366.3,-442.4,.5); poe('medbox',-354.2,-443.4,1.5)
poe('placa_q',PX-3.7,Z1+.7,0.); poe('placa_b',PX+3.8,Z1+.6,.05); poe('ambulancia',-352.4,-433.6,.12); poe('sacos',PX-5.8,Z1+2.2,.1)
for n,x,z,a in(('morto_b',-359.,-439.2,2.2),('morto_a',-361.8,-434.8,.7),('morto_c',-357.4,-441.4,5.),('morto_d',-368.,-434.2,3.6)): morto(n,x,z,a,r.uniform(.9,1.4))
# 3 última defesa junto da pista, em volta do helicóptero
for u,v,a in((-324.,-493.6,.5),(-320.2,-494.6,0.),(-316.4,-494.2,-.35),(-329.6,-490.6,1.3)): poe('sacos',u,v,a)
poe('m725',-341.,-497.5,.35); poe('hilux',-352.,-503.5,2.3)
for n,x,z,a in(('morto_b',-321.,-492.4,.2),('morto_d',-317.6,-492.,1.8),('morto_b',-337.4,-494.6,4.2),('morto_a',-322.,-498.6,1.),('morto_c',-318.2,-500.4,2.4),('morto_a',-326.4,-501.,3.),('morto_c',-313.6,-497.6,5.),('morto_a',-346.,-500.6,.6)): morto(n,x,z,a,r.uniform(.9,1.5))
W['trees']=[t for t in W['trees'] if not any((t[1]-a)**2+(t[3]-b)**2<c*c for a,b,c in limpo)]
W['props']=[p for p in W['props'] if p[0].startswith('c_') or p[0].startswith('fence') or p[0]=='pole' or not any((p[1]-a)**2+(p[3]-b)**2<c*c*.5 for a,b,c in limpo)]

# capim pisado na triagem e em volta da barreira (parte sempre da cópia)
from PIL import Image
g0=R+'/src_assets/w21/grass.pngb'
if not os.path.exists(g0): shutil.copy(R+'/game/w/grass.pngb',g0)
G_=np.array(Image.open(g0).convert('RGB')).astype('f4'); L_=G_.shape[0]; k_=L_/1536
Zg,Xg=np.mgrid[0:L_,0:L_]; Xg=(Xg+.5)/k_-768; Zg=(Zg+.5)/k_-768; f_=np.zeros((L_,L_),'f4')
f_=np.clip((np.minimum.reduce([Xg-X0+1,X1+1-Xg,Zg-Z0+1,Z1+2-Zg]))/2.5,0,1); d_=np.hypot(Xg-bx,(Zg-bz)*1.5); f_=np.maximum(f_,np.clip((17-d_)/7,0,1)*.8)
f_*=np.clip(.75+np.random.default_rng(3).random((L_,L_))*.5,0,1); G_[...,0]*=1-f_*.94
Image.fromarray(np.clip(G_,0,255).astype('u1')).save(R+'/game/w/grass.pngb',format='PNG')
