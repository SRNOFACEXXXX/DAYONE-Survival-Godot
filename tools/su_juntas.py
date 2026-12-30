"""Juntas da sobrevivente (metros, y para cima, frente +z), tiradas da receita do escultor. Usado pelo Blender e pelos pesos."""
import json,os
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); E=R+'/escultor/sobrevivente/'
J=json.load(open(E+'juntas.json')); K=1.118936089706519/100; Y0=1.5480481910874326 # cm da receita -> metros no jogo
C={'pelvis':(0,-66,-5.5),'spine_01':(0,-58,-6.5),'spine_02':(0,-47,-6.8),'spine_03':(0,-35,-7.6),'neck_01':(0,-17,-6.6),'head':(0,-7.5,-3.6)} # em cm
for k,s,sg in(('E','l',1),('D','r',-1)):
    S,L=J['BR'][k]; W=J['PU'][k]; P=J['PE'][k]; C[f'clavicle_{s}']=(2.2*sg,-19.5,-5.2); C[f'upperarm_{s}']=S; C[f'lowerarm_{s}']=L; C[f'hand_{s}']=W
    mm=lambda a,b,t:tuple(a[i]+(b[i]-a[i])*t for i in range(3)); C[f'lowerarm_twist_01_{s}']=mm(L,W,.6); C[f'upperarm_twist_01_{s}']=mm(S,L,.02); C[f'upperarm_twist_02_{s}']=mm(S,L,.5)
    C[f'thigh_{s}']=P[0][:3]; C[f'calf_{s}']=P[2][:3]
    import math
    b=dict(D=((-9.2,-8.7),-.42),E=((16.2,-3.6),.16))[k]; C[f'foot_{s}']=(b[0][0],-130.2,b[0][1]); C[f'ball_{s}']=(b[0][0]+math.sin(b[1])*11.5,-136,b[0][1]+math.cos(b[1])*11.5)
    for f,p in J['M'][k].items():
        for i in(1,2,3): C[f'{f}_0{i}_{s}']=p[i-1]
def m(p): return (p[0]*K,p[1]*K+Y0,p[2]*K)
if __name__=='__main__': print({k:[round(v,3) for v in m(p)] for k,p in C.items()})
