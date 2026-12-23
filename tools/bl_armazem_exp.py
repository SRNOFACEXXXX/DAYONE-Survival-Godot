import bpy,sys
p=sys.argv[-1]; bpy.ops.wm.open_mainfile(filepath=p,load_ui=False,use_scripts=False)
for o in list(bpy.data.objects):
    if o.name!='WSE_11_LOD1': bpy.data.objects.remove(o)
o=bpy.data.objects['WSE_11_LOD1']; [setattr(l,'exclude',False) for l in bpy.context.view_layer.layer_collection.children]; o.hide_viewport=False; o.hide_set(False)
import numpy as np
for i,m in enumerate(o.data.materials):
    f=[q for q in o.data.polygons if q.material_index==i]
    if f: P=np.array([o.matrix_world@o.data.vertices[v].co for q in f for v in q.vertices]); print('OK',m.name,len(f),P.min(0).round(2),P.max(0).round(2))
bpy.ops.export_scene.gltf(filepath=p.replace('wse_11.blend','lod1.glb'),export_format='GLB'); print('OK exp')
