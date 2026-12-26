import bpy,sys
p=sys.argv[sys.argv.index('--')+1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=p,use_anim=False)
for o in bpy.data.objects:
    if o.type=='MESH': c=[o.matrix_world@v.co for v in o.data.vertices]; print('MALHA',o.name,len(o.data.polygons),'tri',sum(len(p.vertices)-2 for p in o.data.polygons),[m.name if m else None for m in o.data.materials],'uv',[u.name for u in o.data.uv_layers],'caixa',[[round(f(v[i] for v in c),2) for i in range(3)] for f in(min,max)],'gr',len(o.vertex_groups))
    elif o.type=='ARMATURE':
        print('OSSOS',o.name,len(o.data.bones),[round(x,3) for x in o.matrix_world.to_scale()])
        for b in o.data.bones: h=o.matrix_world@b.head_local; print(' ',b.name,'<',b.parent.name if b.parent else '-',[round(x,3) for x in h])
for m in bpy.data.materials:
    if m.use_nodes: print('MAT',m.name,[(l.from_node.image.name if l.from_node.image else None,l.to_socket.name) for l in m.node_tree.links if l.from_node.type=='TEX_IMAGE'])
