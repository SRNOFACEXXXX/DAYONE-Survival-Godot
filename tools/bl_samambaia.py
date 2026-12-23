"""Touceiras de samambaia (Megascans/Fab) -> game/a/veg/fern{1,2,3}.glb ; cor do vértice: r=sombra g=vento b=sorteio por folha"""
import bpy,sys,glob,os,math,numpy as np
from mathutils import Matrix,Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from bl_props import export,tris,R
S=[('fern1','samambaia','fern_a',[('VarA_LOD0',0,0,0,1.),('VarF_LOD0',.35,.45,2.1,.8)]),('fern2','samambaia','fern_a',[('VarC_LOD0',0,0,.4,1.1),('VarD_LOD0',-.3,.35,1.2,.95)]),('fern3','samambaia_verde','fern_b',[('VarI_LOD1',-.1,-.1,0,1.15),('VarB_LOD1',.4,.35,2.4,.9)])]
rg=np.random.default_rng(3)
for n,q,mt,vs in S:
    bpy.ops.wm.read_factory_settings(use_empty=True); L=[]
    for v,x,y,a,s in vs:
        f=glob.glob(f'{R}/src_assets/dl/fab/{q}/x/*_{v}.fbx')[0]; b=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f); o=[p for p in bpy.data.objects if p not in b and p.type=='MESH'][0]; M=o.matrix_world.copy(); o.parent=None; o.data.transform(M); o.matrix_world=Matrix.Translation((x,y,-.03))@Matrix.Rotation(a,4,'Z')@Matrix.Scale(s,4); L.append(o)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]; bpy.ops.object.join(); o=L[0]; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); me=o.data
    while me.color_attributes: me.color_attributes.remove(me.color_attributes[0])
    pai=list(range(len(me.vertices)))
    def ac(i):
        while pai[i]!=i: pai[i]=pai[pai[i]]; i=pai[i]
        return i
    for e in me.edges: pai[ac(e.vertices[0])]=ac(e.vertices[1])
    sr={}; cs=[]; H=max(v.co.z for v in me.vertices)
    for v in me.vertices: k=ac(v.index); sr.setdefault(k,rg.random()); r=math.hypot(v.co.x,v.co.y); cs.append((min(1,.45+.55*min(1,max(v.co.z/H,r*.9))),min(1,max(0,v.co.z)*.5+r*.35),sr[k],1))
    c=me.color_attributes.new('Col','BYTE_COLOR','POINT'); c.data.foreach_set('color',np.array(cs,np.float32).ravel()); me.color_attributes.active_color=c
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.normals_split_custom_set_from_vertices([tuple((v.normal*(1 if v.normal.z>=0 else -1)*.45+Vector((v.co.x*.35,v.co.y*.35,.75))).normalized()) for v in me.vertices])
    m=bpy.data.materials.new(mt); m.use_nodes=True; me.materials.clear(); me.materials.append(m); o.name=n; export(o,f'{R}/game/a/veg/{n}.glb'); print('OK',n,tris(o),'folhas',len(sr),'alt %.2f'%H)
