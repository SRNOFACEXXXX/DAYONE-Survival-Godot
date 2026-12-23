"""Prepara modelos do Fab que vêm com cenário em volta: igreja (recorta do terreno escaneado) e farol (só a torre) -> <pasta>/limpa.glb"""
import bpy,sys,os,re,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_props import R,reset,join
from mathutils import Matrix,Vector
import bmesh
F=R+'/src_assets/dl/fab/'
def abre(f):
    reset(); bpy.ops.import_scene.gltf(filepath=F+f); M=[o for o in bpy.data.objects if o.type=='MESH']
    for o in M: w=o.matrix_world.copy(); o.parent=None; o.data=o.data.copy(); o.data.transform(w); o.matrix_world=Matrix(); w.determinant()<0 and o.data.flip_normals()
    return M
def sai(p):
    for o in [o for o in bpy.data.objects if o.type!='MESH']: bpy.data.objects.remove(o)
    bpy.ops.export_scene.gltf(filepath=F+p,export_format='GLB',export_yup=True); print('OK',p)
def igreja():
    o=join(abre('igreja/old_wooden_church.glb')); P=np.array([v.co for v in o.data.vertices]); g=.35; a=P.min(0)
    n=((P.max(0)-a)[:2]/g).astype(int)+2; H=np.full(n,-9e9); L=np.full(n,9e9); q=((P[:,:2]-a[:2])/g).astype(int); np.maximum.at(H,(q[:,0],q[:,1]),P[:,2]); np.minimum.at(L,(q[:,0],q[:,1]),P[:,2])
    chao=np.median(P[:,2]); k=np.unravel_index(H.argmax(),H.shape); ok=H>chao+2.2; vis={k}; p=[k]
    while p:
        i,j=p.pop()
        for d in((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)):
            t=(i+d[0],j+d[1])
            if 0<=t[0]<n[0] and 0<=t[1]<n[1] and t not in vis and ok[t]: vis.add(t); p.append(t)
    C=np.array(sorted(vis)); XY=C*g+a[:2]+g/2; best=None
    for an in np.arange(0,90,1): # menor retângulo em volta
        e=np.radians(an); r=np.array([[math.cos(e),math.sin(e)],[-math.sin(e),math.cos(e)]]); w=XY@r.T; s=np.ptp(w,axis=0)+g; ar=s[0]*s[1]
        if best is None or ar<best[0]: best=(ar,an,w.min(0)-g/2,w.max(0)+g/2,r)
    _,an,lo,hi,r=best; s=hi-lo; tw=(np.array(P[P[:,2].argmax()][:2])@r.T-(lo+hi)/2); print('OK igreja giro',an,'pegada',s.round(2),'torre em',tw.round(2),'chao',chao.round(2))
    m=.12; mask=set(map(tuple,C)); viz={(i+x,j+y) for i,j in mask for x in(-1,0,1) for y in(-1,0,1)}
    bm=bmesh.new(); bm.from_mesh(o.data); Q=lambda f:(int((f.x-a[0])/g),int((f.y-a[1])/g))
    bm.normal_update(); anel={(i+x,j+y) for i,j in mask for x in range(-4,5) for y in range(-4,5)}-{(i+x,j+y) for i,j in mask for x in range(-2,3) for y in range(-2,3)}; z=np.array([L[t] for t in anel if 0<=t[0]<n[0] and 0<=t[1]<n[1] and L[t]<9e8]); base=np.median(z); print('OK chao em volta',np.percentile(z,[5,25,50,75,95]).round(2))
    F_=[f for f in bm.faces if Q(c:=f.calc_center_median()) not in viz or (c.z<base+.45 and f.normal.z>.45) or c.z<base-.15]; bmesh.ops.delete(bm,geom=F_,context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    # borda de baixo das paredes desce reta até o alicerce
    for _ in range(3): bmesh.ops.delete(bm,geom=[f for f in bm.faces if sum(len(e.link_faces)==1 for e in f.edges)>=2 and f.calc_center_median().z<base+1.],context='FACES')
    # sobra solta (degrau, arbusto) sai: só fica a peça grande
    bm.faces.ensure_lookup_table(); vis2=set(); G=[]
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005); bm.faces.ensure_lookup_table()
    for f in bm.faces:
        if f in vis2: continue
        p=[f]; vis2.add(f); gg=[]
        while p:
            x=p.pop(); gg.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y not in vis2: vis2.add(y); p.append(y)
        G.append(gg)
    G.sort(key=len,reverse=True); print('OK pedaços',[len(x) for x in G[:8]]); bmesh.ops.delete(bm,geom=[f for x in G[1:] if len(x)<150 for f in x],context='FACES')
    E_=[e for e in bm.edges if len(e.link_faces)==1 and max(v.co.z for v in e.verts)<base+1.4]; print('OK borda',len(E_),'z',np.percentile([v.co.z for e in E_ for v in e.verts],[0,25,50,75,100]).round(2)); ex=bmesh.ops.extrude_edge_only(bm,edges=E_); ul=bm.loops.layers.uv.active; novos={v for v in ex['geom'] if isinstance(v,bmesh.types.BMVert)}
    for v in novos: v.co.z=base-.35
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    # torre para -Y
    v=Vector((tw[0],tw[1])); M=Matrix.Rotation(-math.radians(an),4,'Z'); bmesh.ops.transform(bm,matrix=M,verts=bm.verts); ang=math.atan2(tw[1],tw[0]); ang=round(ang/(math.pi/2))*(math.pi/2); bmesh.ops.transform(bm,matrix=Matrix.Rotation(-math.pi/2-ang,4,'Z'),verts=bm.verts)
    bm.to_mesh(o.data); print('OK tri',sum(len(f.verts)-2 for f in bm.faces),'base',round(float(base),2)); bm.free(); sai('igreja/limpa.glb')
def farol():
    M=abre('farol/lighthouse.glb')
    for o in list(M):
        n=' '.join(m.name for m in o.data.materials if m)
        if re.search(r'bird|clouds|grass|Material\.001|Rock|Shells|Rope',n): bpy.data.objects.remove(o)
        else: print('OK fica',o.name,len(o.data.polygons),n)
    sai('farol/limpa.glb')
for n in sys.argv[sys.argv.index('--')+1:]: globals()[n]()
