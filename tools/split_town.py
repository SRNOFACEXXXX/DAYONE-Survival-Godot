"""a/build/c_*.glb (bruto em src_assets/build_raw) -> a/build/c_*.glb (casca) + d_*.glb (miúdos: ripas, puxadores, caixilhos; 32 m) + i_*.glb (interiores 32 m)"""
import json,struct,sys,glob,os,shutil,numpy as np
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); B=R+'/game/a/build/'; S=R+'/src_assets/build_raw/'; os.makedirs(S,exist_ok=True)
import sys
if '--new' in sys.argv or not glob.glob(S+'*.glb'):
    for f in glob.glob(B+'c_*.glb'): shutil.copy(f,S)
TY={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def rd(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); d=b[28+n:]
    def ac(i): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; k=NC[a['type']]; return np.frombuffer(d,TY[a['componentType']],a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    for p in j['meshes'][0]['primitives']: yield j['materials'][p['material']]['name'],{k:ac(v) for k,v in p['attributes'].items()},ac(p['indices']).reshape(-1,3).astype(int)
def wr(f,L):
    bb=b''; vs=[];ac=[];pr=[];mt=[]
    def add(a,tgt):
        nonlocal bb
        k={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4'}[a.shape[1]]; c={'u1':5121,'uint8':5121,'uint16':5123,'uint32':5125,'float32':5126}[a.dtype.name]; vs.append(dict(buffer=0,byteOffset=len(bb),byteLength=a.nbytes,target=tgt)); q=dict(bufferView=len(vs)-1,componentType=c,count=len(a),type=k)
        if c in(5121,5123) and tgt==34962: q['normalized']=True
        if tgt==34962 and k=='VEC3' and c==5126: q['min']=a.min(0).tolist(); q['max']=a.max(0).tolist()
        bb+=a.tobytes(); bb+=b'\0'*(-len(bb)%4); ac.append(q); return len(ac)-1
    for n,A,I in L: mt.append(dict(name=n)); pr.append(dict(attributes={k:add(v,34962) for k,v in A.items()},indices=add(I.reshape(-1,1).astype('<u4'),34963),material=len(mt)-1))
    j=json.dumps(dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name='c')],meshes=[dict(primitives=pr)],materials=mt,accessors=ac,bufferViews=vs,buffers=[dict(byteLength=len(bb))])).encode(); j+=b' '*(-len(j)%4)
    open(f,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(bb))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(bb),0x4E4942)+bb)
IN={'plaster_in','floor_w','floor_t','floor_c','cloth'}; D={};cnt=dict(c=0,d=0,i=0)
for f in glob.glob(B+'[cdi]_*'): os.remove(f)
def cut(A,I):
    u,v=np.unique(I,return_inverse=True); return {k:a[u] for k,a in A.items()},v.reshape(-1,3)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from delta import delta,livre,calcada,encosta
TR=json.load(open(R+'/src_assets/troca.json')) if os.path.exists(R+'/src_assets/troca.json') else [[],[]]
def fora(c,n): # triângulos dos prédios trocados por modelos do Fab
    m=np.zeros(len(c),bool); dentro=m.copy()
    if n=='walk': return m
    if n in('cloth','wood','tile'): return ~m # toldos, calhas e telhas soltas dos prédios antigos
    if n=='pwood': # madeira pintada só onde sobrou prédio antigo
        f=np.ones(len(c),bool)
        for x,z,w,d,a in TR[1]: dx,dz=c[:,0]-x,c[:,2]-z; co,si=np.cos(a),np.sin(a); f&=~((np.abs(dx*co-dz*si)<w/2+3)&(np.abs(dx*si+dz*co)<d/2+3))
        if f.any(): return f
    for x,z,w,d,a,y,_ in TR[0]:
        dx,dz=c[:,0]-x,c[:,2]-z; co,si=np.cos(a),np.sin(a); u=np.abs(dx*co-dz*si)-w/2; v=np.abs(dx*si+dz*co)-d/2; e=np.maximum(u,v)<.25; dentro|=e; m|=e|((np.maximum(u,v)<(1.35 if n in('conc','plaster','plaster_in') else 9. if n in('pwood','wood','tile') else 3.4))&(c[:,1]>y+.35))
    if m.any() and (m&~dentro).any(): # nunca corta prédio que ficou
        for x,z,w,d,a in TR[1]:
            dx,dz=c[:,0]-x,c[:,2]-z; co,si=np.cos(a),np.sin(a); m&=dentro|~((np.abs(dx*co-dz*si)<w/2+2.4)&(np.abs(dx*si+dz*co)<d/2+2.4))
    return m
def saia(A,I,h=.32): # borda solta da calçada ganha lateral que entra na terra
    P=A['POSITION']; _,k=np.unique((P*100).round().astype(np.int64),axis=0,return_inverse=True); k=k.ravel(); E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]); K=k[E]; N=k.max()+1; c=K.min(1)*N+K.max(1); _,i,q=np.unique(c,return_index=True,return_counts=True); e=E[i[(q==1)]]; e=e[k[e[:,0]]!=k[e[:,1]]]
    n=len(P); v=e.ravel(); B_={}
    for a,x in A.items():
        y=x[v].copy()
        if a=='POSITION': y[:,1]-=h
        if a=='TEXCOORD_0': y=y+np.array([.12,.12],y.dtype)
        B_[a]=np.concatenate([x,y])
    m=np.arange(len(e)); a,b=e[:,0],e[:,1]; a2,b2=n+m*2,n+m*2+1; return B_,np.concatenate([I,np.stack([a,a2,b],1),np.stack([b,a2,b2],1)]),len(e)
for f in sorted(glob.glob(S+'*.glb')):
    C=[]
    for n,A,I in rd(f):
        P0=A['POSITION']; q=P0.copy(); lv=np.ones(len(q),bool) if n=='walk' else livre(q[:,0],q[:,2],TR[1],1.2); q[lv,1]+=delta(q[lv,0],q[lv,2]).astype('f4'); A['POSITION']=q
        if n=='walk': q[:,1]=calcada(q[:,0],q[:,2],P0[:,1]); NB=globals().get('NB',0)+encosta(q); A,I,ns=saia(A,I); NS=globals().get('NS',0)+ns
        if n=='conc': # meio-fio e lajes: cimento cinza, sem amarelo
            k=A['COLOR_0'].copy().astype(float); m=k[:,0]>62000; k[m,:3]=np.array([.74,.77,.86])*65535; k[~m,:3]*=(.95,.98,1.08); A['COLOR_0']=k.clip(0,65535).astype('<u2')
        P=A['POSITION'][I]; ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2; c=P.mean(1); ok=~fora(c,n); I,ar,c=I[ok],ar[ok],c[ok]; t=np.where(np.isin(n,list(IN)),2,np.where((ar<(.07 if n in('pwood','metal','wood') else .02)),1,0))
        if (t==0).any(): C.append((n,*cut(A,I[t==0]))); cnt['c']+=(t==0).sum()
        for k,l in((1,'d'),(2,'i')):
            q=np.floor(c[:,[0,2]]/32).astype(int)
            for g in np.unique(q[t==k],axis=0): s=(t==k)&(q==g).all(1); D.setdefault((l,*g),[]).append((n,*cut(A,I[s]))); cnt[l]+=s.sum()
    if C: wr(B+os.path.basename(f),C)
def merge(L):
    o={}
    for n,A,I in L:
        if n in o: a,i=o[n]; k=len(a['POSITION']); o[n]=({x:np.concatenate([a[x],A[x]]) for x in a},np.concatenate([i,I+k]))
        else: o[n]=(A,I)
    return [(n,*v) for n,v in o.items()]
for (l,a,b),L in D.items(): wr(f'{B}{l}_{a}_{b}.glb',merge(L))
print('OK bordas',globals().get('NB'),'saias',globals().get('NS'),'tris',cnt,'arquivos',len(D))
