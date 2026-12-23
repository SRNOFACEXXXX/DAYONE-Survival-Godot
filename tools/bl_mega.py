"""Megascans (fbx já otimizado) -> prop do jogo. -- nome   (texturas: tools/mega_tex.py)"""
import bpy,sys,os,glob,json,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_props import export,tris,ao,O,R
from mathutils import Matrix,Vector
# nome: pasta, triângulos, comprimento X (None = tamanho real), altura de afundar
P={'sacos':('sacos',620,None,.04),'cruz':('lapide',520,None,.05),'caminhao':('caminhao',7500,None,.05)}
for n in sys.argv[sys.argv.index('--')+1:]:
    p,alvo,L,af=P[n]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=glob.glob(f'{R}/src_assets/dl/fab/{p}/x/*.fbx')[0]); o=max([o for o in bpy.data.objects if o.type=='MESH'],key=tris); w=o.matrix_world.copy(); o.parent=None; o.data.transform(w); o.matrix_world=Matrix(); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; t=tris(o)
    if t>alvo: m=o.modifiers.new('d','DECIMATE'); m.ratio=alvo/t; bpy.ops.object.modifier_apply(modifier='d')
    if o.data.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(55),keep_sharp_edges=False)
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    V=[v.co for v in o.data.vertices]; a=[min(v[i] for v in V) for i in range(3)]; b=[max(v[i] for v in V) for i in range(3)]; T=Matrix.Translation(Vector((-(a[0]+b[0])/2,-(a[1]+b[1])/2,-a[2]-af))); d=[b[i]-a[i] for i in range(3)]
    if d[1]>d[0]: T=Matrix.Rotation(math.pi/2,4,'Z')@T; d=[d[1],d[0],d[2]]
    o.data.transform(T)
    if n=='sacos': # três fiadas empilhadas
        L_=[o]
        for i in(1,2): c=o.copy(); c.data=o.data.copy(); bpy.context.scene.collection.objects.link(c); c.data.transform(Matrix.Translation(Vector((.09*(-1)**i,0,.27*i)))@Matrix.Rotation(math.pi*(i%2),4,'Z')); L_.append(c)
        bpy.ops.object.select_all(action='DESELECT'); [c.select_set(True) for c in L_]; bpy.context.view_layer.objects.active=o; bpy.ops.object.join(); d[2]+=.54
    k=o.data.uv_layers; k[0].name='UVMap'; [k.remove(k[-1]) for _ in range(len(k)-1)]
    while len(o.data.color_attributes): o.data.color_attributes.remove(o.data.color_attributes[0])
    ao(o); m=bpy.data.materials.new('f_'+p); o.data.materials.clear(); o.data.materials.append(m); o.name=n; export(o,O+n+'.glb'); json.dump({n:{'d':[round(d[0],2),round(d[2]-af,2),round(d[1],2)],'cut':[]}},open(f'{R}/src_assets/meta_m_{n}.json','w')); print('OK',n,t,'->',tris(o),[round(x,2) for x in d])
