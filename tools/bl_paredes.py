"""Parede que some vista de fora: raios horizontais de cada lado para dentro. blender -b -P bl_paredes.py -- pasta nome…"""
import bpy,sys,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:]
for n in a[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.import_scene.gltf(filepath=f'{a[0]}/{n}.glb')
    except Exception as e: print('PA',n,'ERRO'); continue
    V=[];F=[];M=[]
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        k=len(V); V+=[o.matrix_world@v.co for v in o.data.vertices]; F+=[[k+i for i in p.vertices] for p in o.data.polygons]; M+=[(o.data.materials[p.material_index].name if o.data.materials else '?') for p in o.data.polygons]
    if not F: continue
    T=BVHTree.FromPolygons(V,F); lo=[min(v[i] for v in V) for i in range(3)]; hi=[max(v[i] for v in V) for i in range(3)]; H=hi[2]-lo[2]; r=[]
    for nm,ax,sg in(('-x',0,1),('+x',0,-1),('-y',1,1),('+y',1,-1)):
        ot=1-ax; tot=ok=cost=vaz=0; mat={}
        for i in range(40):
            for z in(.9,1.6,2.4):
                if z>H*.7: continue
                p=[0,0,lo[2]+z]; p[ot]=lo[ot]+(hi[ot]-lo[ot])*(.08+.84*(i+.5)/40); p[ax]=(lo[ax] if sg>0 else hi[ax])-sg*1; d=Vector((sg,0,0) if ax==0 else (0,sg,0)); tot+=1; h=T.ray_cast(Vector(p),d)
                if h[0] is None: vaz+=1; continue
                if h[1].dot(d)>0: cost+=1; mat[M[h[2]]]=mat.get(M[h[2]],0)+1
                elif h[3]-1>(hi[ax]-lo[ax])*.45: vaz+=1
                else: ok+=1
        if tot: r.append(f'{nm}: ok{100*ok//tot} costas{100*cost//tot} vazio{100*vaz//tot}'+(f' {max(mat,key=mat.get)}' if mat else ''))
    print('PA',n,[round(hi[i]-lo[i],1) for i in range(3)],' | '.join(r))
