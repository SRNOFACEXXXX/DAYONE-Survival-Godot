"""Juntas do sobrevivente homem (metros, y para cima, frente +z), da receita do escultor."""
import json,os,math
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); J=json.load(open(R+'/escultor/sobrevivente2/juntas.json')); K=.01; Y0=1.66 # cm da receita -> metros (olhos a 1,66 do chão)
C={'pelvis':(0,-70,-5),'spine_01':(0,-61,-6.4),'spine_02':(0,-50,-6.8),'spine_03':(0,-37,-7.6),'neck_01':(0,-18,-6.6),'head':(0,-8,-3.6)}
mm=lambda a,b,t:tuple(a[i]+(b[i]-a[i])*t for i in range(3))
for k,s,sg in(('E','l',1),('D','r',-1)):
    S,L,W=J['OMB'][k],J['COT'][k],J['PUL'][k]; C[f'clavicle_{s}']=(2.2*sg,-20,-5.4); C[f'upperarm_{s}']=S; C[f'lowerarm_{s}']=L; C[f'hand_{s}']=W
    C[f'lowerarm_twist_01_{s}']=mm(L,W,.6); C[f'upperarm_twist_01_{s}']=mm(S,L,.02); C[f'upperarm_twist_02_{s}']=mm(S,L,.5)
    C[f'thigh_{s}']=(9.3*sg,-75,-4.2); C[f'calf_{s}']=(12.7*sg,-112,-5.2); C[f'foot_{s}']=(14.8*sg,-156,-10); C[f'ball_{s}']=(14.8*sg+math.sin(.36*sg)*12,-163,-10+math.cos(.36)*12)
    for f,p in J['M'][k].items():
        for i in(1,2,3): C[f'{f}_0{i}_{s}']=p[i-1]
def m(p): return (p[0]*K,p[1]*K+Y0,p[2]*K)
# braço na medida de um homem de 1,79 m: a receita saiu com 25+23 cm, curta demais para segurar arma comprida sem arrancar o ombro
KB,KA=1.20,1.125; C0=dict(C); J0=json.loads(json.dumps(J))
def desloca(P,k,s): # quanto cada ponto (cm) anda quando o braço cresce ao longo do próprio osso; a mão vai inteira
    import numpy as np
    a,b,c=(np.array(C0[n+s],float) for n in('upperarm_','lowerarm_','hand_')); d1,d2=b-a,c-b; l1,l2=np.linalg.norm(d1),np.linalg.norm(d2); d1,d2=d1/l1,d2/l2; P=np.asarray(P,float); u=np.clip((P-a)@d1,0,l1); v=np.clip((P-b)@d2,0,l2); return u[...,None]*d1*(KB-1)+v[...,None]*d2*(KA-1)
for k,s in(('E','l'),('D','r')):
    for n in[n for n in C if n[-2:]=='_'+s and n.split('_')[0] in('upperarm','lowerarm','hand','index','middle','ring','pinky','thumb')]:
        q=C0['hand_'+s] if n.split('_')[0] in('hand','index','middle','ring','pinky','thumb') else C0[n]; C[n]=tuple(float(x) for x in C0[n]+desloca(q,k,s))
    for f in J['M'][k]: J['M'][k][f]=[[float(x) for x in q+desloca(C0['hand_'+s],k,s)] for q in J0['M'][k][f]]
