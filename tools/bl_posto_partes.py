"""separa o posto de controle (CC-BY a9908244) em muro com guaritas e uma folha do portão"""
import bpy,bmesh,os
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src_assets/dl/fab/')
for sai,nomes,cx in(('muro',('Object_12','Object_14'),None),('folha',('Object_4',),0)):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=F+'posto_controle/zombie_checkpoint.glb'); bpy.ops.object.select_all(action='DESELECT')
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.name in nomes:
            w=o.matrix_world.copy(); o.parent=None; o.matrix_world=w
            if cx is not None:
                b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b,geom=[v for v in b.verts if (w@v.co).x<cx],context='VERTS'); b.to_mesh(o.data); b.free()
            o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=F+f'posto_partes/{sai}.glb',use_selection=True,export_yup=True); print('OK',sai)
