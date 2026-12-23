import bpy,sys,numpy as np,collections
a=sys.argv[sys.argv.index('--')+1:]
for f in a:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); c=collections.Counter(); P=[]
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        o.data.calc_loop_triangles(); uv=o.data.uv_layers[0].data if o.data.uv_layers else None; P+=[o.matrix_world@v.co for v in o.data.vertices]
        for t in o.data.loop_triangles: c[o.data.materials[t.material_index].name if o.data.materials else '-']+=1
    P=np.array(P); print('ARQ',f.split('/')[-1],(P.max(0)-P.min(0)).round(1),dict(c))
    for m in bpy.data.materials:
        b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None); im=[n.image.size[:] for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]; print('  MAT',m.name,im,b and [round(x,2) for x in b.inputs['Base Color'].default_value],b and round(b.inputs['Alpha'].default_value,2),b and [b.inputs[k].is_linked for k in('Base Color','Alpha','Roughness','Normal')])
