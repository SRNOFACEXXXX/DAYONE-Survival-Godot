import bpy,sys
for p in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: (bpy.ops.import_scene.fbx if p.endswith('fbx') else bpy.ops.import_scene.gltf)(filepath=p)
    except Exception as e: print('INFO ERR',p,e); continue
    print('INFO',p.split('/')[-1],[(a.name,[int(x) for x in a.frame_range]) for a in bpy.data.actions][:12])
    for o in bpy.data.objects:
        if o.type=='ARMATURE': print('INFO  ARM',o.name,[round(x,3) for x in o.scale],len(o.data.bones),[b.name for b in o.data.bones][:14])
        if o.type=='MESH': o.data.calc_loop_triangles(); print('INFO  M',o.name,len(o.data.loop_triangles),[round(x,2) for x in o.dimensions],[m.name for m in o.data.materials if m])
