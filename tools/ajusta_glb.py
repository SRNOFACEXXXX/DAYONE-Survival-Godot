"""Ajusta glb já convertido: python tools/ajusta_glb.py nome [ver] | piso de AO e escala de UV por material (tabela AJ)"""
import json,struct,sys,os,numpy as np
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/game/a/props/'
AJ={'c_celeiro':dict(ao=.5,m={'f_celeiro_2':('caixa',2.6),'f_celeiro_1':('caixa',2.2),'f_celeiro_10':('caixa',2.),'f_celeiro_11':('caixa',2.),'f_celeiro_14':('caixa',3.),'f_celeiro_0':('caixa',3.2)}),'c_galpao':dict(ao=.45,m={}),'c_tenda':dict(ao=.4,m={}),'c_casebre':dict(ao=.4,m={}),'c_cabana':dict(ao=.4,m={})}
T={5121:'u1',5123:'<u2',5126:'<f4',5125:'<u4'}; K={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}; M={'<u2':65535,'u1':255,'<f4':1}
nome=sys.argv[1]; ver='ver' in sys.argv
for f in(nome,nome+'_l'):
    b=bytearray(open(R+f+'.glb','rb').read()); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n])
    def ac(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; k=K[a['type']]; t=np.dtype(T[a['componentType']]); st=v.get('byteStride') or k*t.itemsize; o=28+n+v.get('byteOffset',0)+a.get('byteOffset',0); return np.ndarray((a['count'],k),t,b,o,(st,t.itemsize))
    for p in j['meshes'][0]['primitives']:
        m=j['materials'][p['material']]['name']; at=p['attributes']; P=ac(at['POSITION']); I=ac(p['indices']).reshape(-1,3); U=ac(at['TEXCOORD_0']); C=ac(at['COLOR_0']); g=M[C.dtype.str.replace('|','')]
        e=np.linalg.norm(P[I[:,1]]-P[I[:,0]],axis=1).sum()/max(np.linalg.norm(U[I[:,1]]-U[I[:,0]],axis=1).sum(),1e-6)
        if ver: A=np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1).sum()/2; print(f,m,'área',A.round(1),'m por volta da textura',e.round(2),U.dtype); continue
        a=AJ[nome]; C[:,0]=np.maximum(C[:,0]/g,a['ao']+(1-a['ao'])*C[:,0]/g)*g
        if m in a['m']: # projeção em caixa, tábuas na vertical
            N=ac(at['NORMAL']); L=a['m'][m][1]; x=abs(N[:,2])<.7; U[:,0]=np.where(x,P[:,2],P[:,0])/L; U[:,1]=np.where(x,-P[:,0]*-N[:,1]*np.sign(N[:,0]+1e-6)-P[:,1]*abs(N[:,0]),-P[:,1])/L
            if m=='f_celeiro_2': U[:]=np.stack([U[:,1],U[:,0]],1) # tábuas em pé
            if 'TANGENT' in at: t=ac(at['TANGENT']); t[:,:3]=np.where(x[:,None],(0,0,1),(1,0,0)); t[:,3]=1
    if not ver: open(R+f+'.glb','wb').write(b); print('OK',f)
