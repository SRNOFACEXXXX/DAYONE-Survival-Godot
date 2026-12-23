"""Parede de uma face só virada para dentro (some vista de fora e deixa passar): ganha a face de fora. blender -b -P tools/vira_parede.py -- [ver] nome…"""
import json,struct,sys,os,numpy as np
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/game/a/props/'
T={5121:'u1',5120:'i1',5122:'<i2',5123:'<u2',5126:'<f4',5125:'<u4'}; K={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
from mathutils.bvhtree import BVHTree
def livre(O,d,A,E1,E2): return np.array([BV.ray_cast(tuple(o+k*.02),tuple(k))[0] is None for o,k in zip(O,d)],bool)
sys.argv=sys.argv[sys.argv.index('--'):]
ver='ver' in sys.argv
for nome in [a for a in sys.argv[1:] if a not in('ver','tudo','solto')]:
    b=bytearray(open(R+nome+'.glb','rb').read()); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); bi=b[28+n:]; 
    def ac(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; k=K[a['type']]; t=np.dtype(T[a['componentType']]); st=v.get('byteStride') or k*t.itemsize; return np.ndarray((a['count'],k),t,bytes(bi),v.get('byteOffset',0)+a.get('byteOffset',0),(st,t.itemsize)).copy()
    def novo(x,i,alvo): # troca o acessor por outro, no fim do arquivo
        a=dict(j['accessors'][i]); it=x.dtype.itemsize*x.shape[1]; st=(it+3)//4*4 if alvo==34962 else it; w=np.zeros((len(x),st),np.uint8); w[:,:it]=x.copy().view(np.uint8).reshape(len(x),it)
        while len(bi)%4: bi.append(0)
        v={'buffer':0,'byteOffset':len(bi),'byteLength':w.size,'target':alvo}; 
        if alvo==34962: v['byteStride']=st
        bi.extend(w.tobytes()); j['bufferViews'].append(v); a.update(bufferView=len(j['bufferViews'])-1,byteOffset=0,count=len(x)); j['accessors'].append(a); return len(j['accessors'])-1
    pr=[p for m in j['meshes'] for p in m['primitives']]; tri=[]
    for p in pr: P=ac(p['attributes']['POSITION']).astype(float); I=ac(p['indices']).reshape(-1,3); tri.append(P[I])
    X=np.concatenate(tri); A,E1,E2=X[:,0],X[:,1]-X[:,0],X[:,2]-X[:,0]; tot=0; BV=BVHTree.FromPolygons(X.reshape(-1,3).tolist(),np.arange(len(X)*3).reshape(-1,3).tolist())
    for p,t in zip(pr,tri):
        mt=j['materials'][p['material']]['name']
        if mt.startswith('int_'): continue
        c=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); ar=np.linalg.norm(c,axis=1)/2; N=c/np.maximum(ar*2,1e-12)[:,None]; cand=np.where((abs(N[:,1])<.5)&(ar>.02))[0]; ex=np.zeros(len(cand),bool); de=np.zeros(len(cand),bool)
        for w in((1/3,1/3,1/3),(.8,.1,.1),(.1,.8,.1),(.1,.1,.8)):
            O=(t[cand]*np.array(w)[None,:,None]).sum(1); ex|=livre(O-N[cand]*.001,-N[cand],A,E1,E2); de|=~livre(O+N[cand]*.001,N[cand],A,E1,E2)
        q=cand[ex&(de|('solto' in sys.argv))] if 'tudo' not in sys.argv else np.arange(len(t))
        if not len(q): continue
        tot+=ar[q].sum(); print(nome,mt,len(q),'tri',ar[q].sum().round(1),'m²',np.unique(N[q].round(1)+0.,axis=0).tolist()[:6])
        if ver: continue
        I=ac(p['indices']).reshape(-1,3); at=p['attributes']; V=I[q][:,::-1].reshape(-1); nv=j['accessors'][at['POSITION']]['count']; off=np.repeat(N[q],3,0)
        for k in list(at):
            x=ac(at[k]); y=x[V].copy()
            if k=='POSITION': y=(y-off*(.03 if 'tudo' not in sys.argv else .008)).astype(x.dtype)
            if k=='NORMAL': y=(-off*(1 if x.dtype.kind=='f' else np.iinfo(x.dtype).max)).astype(x.dtype); y=y if y.shape[1]==3 else np.c_[y,np.zeros(len(y))]
            at[k]=novo(np.concatenate([x,y]),at[k],34962)
            if k=='POSITION': z=np.concatenate([x,y]); j['accessors'][at[k]].update(min=z.min(0).tolist(),max=z.max(0).tolist())
        I2=np.concatenate([I.reshape(-1),nv+np.arange(len(V))]); dt='<u4' if I2.max()>65535 else '<u2'; p['indices']=novo(I2.astype(dt)[:,None],p['indices'],34963); j['accessors'][p['indices']]['componentType']=5125 if dt=='<u4' else 5123; [j['accessors'][p['indices']].pop(k,0) for k in('min','max')]
    if tot>.9 and not ver:
        while len(bi)%4: bi.append(0)
        j['buffers'][0]['byteLength']=len(bi); s=json.dumps(j,separators=(',',':')).encode(); s+=b' '*(-len(s)%4); open(R+nome+'.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(s)+len(bi))+struct.pack('<I4s',len(s),b'JSON')+s+struct.pack('<I4s',len(bi),b'BIN\0')+bytes(bi)); print('OK',nome,round(tot,1),'m²')
