"""LOD de longe dos props pesados: -- nome:fração[:fração do próprio modelo]...  -> <nome>_l.glb (e regrava o modelo mais leve se pedido)"""
import bpy,sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_props import export,tris,O,R
def red(o,k,uv=True):
    if k>=1: return
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.004); bpy.ops.object.mode_set(mode='OBJECT'); m=o.modifiers.new('d','DECIMATE'); m.ratio=k; bpy.ops.object.modifier_apply(modifier='d'); bpy.ops.object.shade_smooth_by_angle(angle=.7)
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
def red2(o,k,am=.12): # guarda inteiras as faces grandes (paredes, telhado) e só simplifica o miúdo
    import bmesh
    if k>=1: return o
    alvo=tris(o)*k; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm,faces=bm.faces[:]); bm.to_mesh(o.data); g=[f.index for f in bm.faces if f.calc_area()>am]; bm.free()
    if len(g)<8 or len(g)>alvo*1.6: red(o,k); return o
    m=o.copy(); m.data=o.data.copy(); bpy.context.scene.collection.objects.link(m); gs=set(g)
    for x,quer in((o,True),(m,False)): b=bmesh.new(); b.from_mesh(x.data); bmesh.ops.delete(b,geom=[f for f in b.faces if (f.index in gs)!=quer],context='FACES'); b.to_mesh(x.data); b.free()
    r=max(alvo-len(g),alvo*.35); red(m,r/max(tris(m),1)); print('  grandes',len(g),'miúdo',tris(m)); bpy.ops.object.select_all(action='DESELECT'); m.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.join(); return o
for a in sys.argv[sys.argv.index('--')+1:]:
    q=a.split(':'); n=q[0]; S=f'{R}/src_assets/props_cheios/'; os.makedirs(S,exist_ok=True); src=S+n+'.glb'
    if not os.path.exists(src): import shutil; shutil.copy(O+n+'.glb',src)
    for alvo,k in ((n,float(q[2]) if len(q)>2 else 1),(n+'_l',float(q[1]))):
        if alvo==n and k>=1: continue
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); o=[o for o in bpy.data.objects if o.type=='MESH'][0]; w=o.matrix_world.copy(); o.parent=None; o.matrix_world=w; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); o.data.has_custom_normals and bpy.ops.mesh.customdata_custom_splitnormals_clear(); t=tris(o); o=red2(o,k); print('OK',alvo,t,'->',tris(o)); o.name=alvo; export(o,O+alvo+'.glb')
