"""gltf_mov.py : lê esqueleto e animações de um .gltf/.glb sem Blender.  M=Mov(arq); G=M.pose(clipe,tempos) -> {osso: (posição[n,3], rotação[n,3,3])} em metros do arquivo, y para cima."""
import json,struct,os,numpy as np
TIPO={5126:'<f4',5123:'<u2',5121:'<u1',5122:'<i2',5120:'<i1',5125:'<u4'}; NUM={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16,'VEC2':2}
def q2m(q):
    q=q/(np.linalg.norm(q,axis=-1,keepdims=True)+1e-12); x,y,z,w=np.moveaxis(q,-1,0)
    return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(q.shape[:-1]+(3,3))
class Mov:
    def __init__(s,arq):
        b=open(arq,'rb').read()
        if b[:4]==b'glTF': n=struct.unpack('<I',b[12:16])[0]; s.j=json.loads(b[20:20+n]); s.bin=[b[28+n:]]
        else: s.j=json.loads(b.decode('utf8')); s.bin=[open(os.path.join(os.path.dirname(arq),x['uri']),'rb').read() for x in s.j['buffers']]
        N=s.j['nodes']; s.pai=[-1]*len(N)
        for i,x in enumerate(N):
            for c in x.get('children',[]): s.pai[c]=i
        s.nome=[x.get('name',str(i)) for i,x in enumerate(N)]; s.ord=[]; f=[i for i,p in enumerate(s.pai) if p<0]
        while f: i=f.pop(); s.ord.append(i); f+=N[i].get('children',[])
        s.clipes={a.get('name',str(i)):a for i,a in enumerate(s.j.get('animations',[]))}
    def acc(s,i):
        a=s.j['accessors'][i]; v=s.j['bufferViews'][a['bufferView']]; k=NUM[a['type']]; t=np.dtype(TIPO[a['componentType']]); o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride') or t.itemsize*k
        r=np.ndarray((a['count'],k),t,s.bin[v['buffer']],o,(st,t.itemsize)).astype(np.float64); return r/np.iinfo(t).max if a.get('normalized') else r
    def dur(s,c): a=s.clipes[c]; T=[s.j['accessors'][x['input']] for x in a['samplers']]; return min(x['min'][0] for x in T),max(x['max'][0] for x in T)
    def pose(s,c,T):
        T=np.asarray(T,float); n=len(T); C={}
        if c is not None:
            a=s.clipes[c]
            for ch in a['channels']:
                k=ch['target']; q=a['samplers'][ch['sampler']]; t=s.acc(q['input'])[:,0]; v=s.acc(q['output'])
                if k.get('path') not in('translation','rotation','scale') or 'node' not in k: continue
                if q.get('interpolation')=='CUBICSPLINE': v=v[1::3]
                if len(t)==1: r=np.repeat(v[:1],n,0)
                else:
                    i=np.clip(np.searchsorted(t,T,'right')-1,0,len(t)-2); f=np.clip((T-t[i])/(t[i+1]-t[i]+1e-12),0,1)[:,None]; A,B=v[i],v[i+1]
                    if k['path']=='rotation': B=np.where((A*B).sum(1,keepdims=True)<0,-B,B)
                    r=A if q.get('interpolation')=='STEP' else A*(1-f)+B*f
                C[k['node'],k['path']]=r
        P=[None]*len(s.pai); R=[None]*len(s.pai); O={}
        for i in s.ord:
            x=s.j['nodes'][i]
            if 'matrix' in x: m=np.array(x['matrix'],float).reshape(4,4).T; t=np.repeat(m[None,:3,3],n,0); L=np.repeat(m[None,:3,:3],n,0)
            else:
                t=C.get((i,'translation'),np.repeat([x.get('translation',[0,0,0])],n,0)); q=C.get((i,'rotation'),np.repeat([x.get('rotation',[0,0,0,1])],n,0)); e=C.get((i,'scale'),np.repeat([x.get('scale',[1,1,1])],n,0)); L=q2m(np.asarray(q,float))*np.asarray(e,float)[:,None,:]
            p=s.pai[i]
            if p<0: P[i],R[i]=np.asarray(t,float),L
            else: P[i]=P[p]+np.einsum('nij,nj->ni',R[p],t); R[i]=R[p]@L
            O[s.nome[i]]=(P[i],R[i])
        return O
