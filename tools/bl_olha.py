import bpy,sys; p=sys.argv[sys.argv.index('--')+1]
if p.endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=p,load_ui=False,use_scripts=False)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=p)
for o in bpy.data.objects:
    if o.type=='MESH': o.data.calc_loop_triangles(); print('OK',o.name,len(o.data.loop_triangles),[round(x,2) for x in o.dimensions],[m.name for m in o.data.materials if m],[c.name for c in o.users_collection])
print('OK img',[(i.name,tuple(i.size)) for i in bpy.data.images])
