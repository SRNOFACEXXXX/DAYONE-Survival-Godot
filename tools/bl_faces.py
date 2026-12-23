import bpy,sys,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
for o in bpy.data.objects:
    if o.type!='MESH': continue
    P=np.array([o.matrix_world@v.co for v in o.data.vertices])
    for i,m in enumerate(o.data.materials):
        s=set()
        for f in o.data.polygons:
            if f.material_index!=i or f.area<.6: continue
            q=P[list(f.vertices)]; a,b=q.min(0),q.max(0)
            if abs(f.normal.y)>.9 and a[1]*b[1]>140: s.add((tuple(a.round(2)),tuple(b.round(2))))
        for a,b in sorted(s)[:14]: print('OK',m.name,a,b)
