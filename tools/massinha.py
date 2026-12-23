"""Mede o que dá cara de massinha: normal suavizada em face plana, e textura rala (px/m). uso: python tools/massinha.py [nomes]"""
import json,struct,glob,sys,os,re,numpy as np
from PIL import Image
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def abre(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t=np.dtype(CT[a['componentType']]); c=NC[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',t.itemsize*c)
        x=np.lib.stride_tricks.as_strided(np.frombuffer(B,t,offset=o,count=((a['count']-1)*st+t.itemsize*c)//t.itemsize),(a['count'],c),(st,t.itemsize)).astype(float)
        return x/np.iinfo(t).max if a.get('normalized') else x
    return j,acc
if __name__=='__main__':
    R=[]
    for p in ([f'game/a/props/{n}.glb' for n in sys.argv[1:]] or [q for q in glob.glob('game/a/props/*.glb') if not re.search(r'_(l|lod)\.glb$',q)]):
        j,acc=abre(p); S=A=0; D=[]; mt=set()
        for m in j['meshes']:
            for q in m['primitives']:
                at=q['attributes']; P=acc(at['POSITION']); I=acc(q['indices']).astype(int).reshape(-1,3) if 'indices' in q else np.arange(len(P)).reshape(-1,3); a,b,c=P[I[:,0]],P[I[:,1]],P[I[:,2]]; fn=np.cross(b-a,c-a); ar=np.linalg.norm(fn,axis=1)/2; fn=fn/np.maximum(ar[:,None]*2,1e-9)
                N=acc(at['NORMAL']); co=np.abs((N[I]*fn[:,None]).sum(2)).min(1); S+=(ar*(co<.94)*(ar>.02)).sum(); A+=ar.sum(); mat=j['materials'][q['material']]['name'] if 'material' in q else '?'; mt.add(mat)
                u=[k for k in at if k=='TEXCOORD_0']; f=next((f for f in(f'game/a/tex/{mat}_a.png',) if os.path.exists(f)),None)
                if u and f:
                    U=acc(at[u[0]])[:, :2]; e,g=U[I[:,1]]-U[I[:,0]],U[I[:,2]]-U[I[:,0]]; ua=np.abs(e[:,0]*g[:,1]-e[:,1]*g[:,0])/2; w,h=Image.open(f).size; D.append((ar.sum(),np.sqrt(max((ua.sum()*w*h)/max(ar.sum(),1e-6),0))))
        R.append((100*S/max(A,1e-6),os.path.basename(p)[:-4],A,min((d for a,d in D if a>.12*A),default=0),len(mt)))
    for r in sorted(R,reverse=True): print('%5.1f%% normal torta  %-15s %7.1f m2  %5.0f px/m  mat %d'%r)
