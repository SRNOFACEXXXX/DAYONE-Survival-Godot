import bpy,sys,glob,os
F=sys.argv[sys.argv.index('--')+1]
for f in ['SKM_Body_Full','SKM_Head','SKM_Arms','SKM_Shirt_RolledUp','SKM_Jeans','SKM_Character_NoHead','SM_Cap']:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.fbx_import(filepath=F+'/'+f+'.fbx',use_anim=False)
    for o in bpy.data.objects:
        if o.type=='MESH': 
            m=o.data; print('M',f,o.name,'tri',sum(len(p.vertices)-2 for p in m.polygons),'dim',[round(x,2) for x in o.dimensions],'mats',[x.name for x in m.materials],'uv',len(m.uv_layers),'g',len(o.vertex_groups),'sk',m.shape_keys and len(m.shape_keys.key_blocks),'par',o.parent and o.parent.name)
        elif o.type=='ARMATURE': 
            print('A',f,o.name,len(o.data.bones),[round(x,3) for x in o.scale],[round(x,2) for x in o.rotation_euler])
            if f=='SKM_Character_NoHead' or f=='SKM_Head': print(' '.join(b.name for b in o.data.bones))
