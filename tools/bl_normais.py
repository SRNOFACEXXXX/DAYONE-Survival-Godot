"""Conserta 'cara de massinha': joga fora a normal herdada torta e refaz por ângulo (parede plana = plana). -- nome[:graus]..."""
import bpy,sys,os,shutil,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_props import export,tris,O,R
for a in sys.argv[sys.argv.index('--')+1:]:
    q=a.split(':'); n=q[0]; g=float(q[1]) if len(q)>1 else 38; b=f'{R}/src_assets/normais_antes/{n}.glb'
    if not os.path.exists(b): shutil.copy(O+n+'.glb',b)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=b); o=[o for o in bpy.data.objects if o.type=='MESH'][0]; w=o.matrix_world.copy(); o.parent=None; o.matrix_world=w; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); t=tris(o)
    if o.data.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.mark_sharp(clear=True); bpy.ops.mesh.remove_doubles(threshold=.0005,use_sharp_edge_from_normals=False); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(g),keep_sharp_edges=False); o.name=n; export(o,O+n+'.glb'); print('OK',n,t,'->',tris(o))
