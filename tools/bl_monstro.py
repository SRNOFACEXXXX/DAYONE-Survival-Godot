"""Malhas leves do monstro para o jogo: blender -b -P tools/bl_monstro.py -- estudio/m/ferrao.glb shots/monstro/malha  -> malha_0.npz (perto) e malha_1.npz (longe), só geometria e pesos"""
import bpy,sys,numpy as np
ent,sai=sys.argv[sys.argv.index('--')+1:][:2]
for k,alvo in enumerate((52000,9000)):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=ent); o=max((x for x in bpy.data.objects if x.type=='MESH'),key=lambda x:len(x.data.polygons)); o.animation_data_clear()
    for a in [x for x in bpy.data.objects if x.type=='ARMATURE']: a.data.pose_position='REST'
    for m in list(o.modifiers): o.modifiers.remove(m)
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0004); bpy.ops.object.mode_set(mode='OBJECT')
    if o.data.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
    n=len(o.data.polygons); m=o.modifiers.new('d','DECIMATE'); m.ratio=alvo/n; bpy.ops.object.modifier_apply(modifier='d'); bpy.ops.object.shade_smooth()
    d=o.data; d.calc_loop_triangles(); V=np.array([v.co[:] for v in d.vertices]); mw=np.array(o.matrix_world); V=V@mw[:3,:3].T+mw[:3,3]
    L=np.array([t.loops[:] for t in d.loop_triangles]).ravel(); VI=np.array([l.vertex_index for l in d.loops])[L]; UV=np.array([u.uv[:] for u in d.uv_layers[0].data])[L]; NR=np.array([c.vector[:] for c in d.corner_normals])[L]@np.linalg.inv(mw[:3,:3])
    nomes=[g.name for g in o.vertex_groups]; J=np.zeros((len(V),4),int); W=np.zeros((len(V),4))
    for v in d.vertices:
        g=sorted(((x.weight,x.group) for x in v.groups),reverse=True)[:4]
        for i,(w,j) in enumerate(g): J[v.index,i]=j; W[v.index,i]=w
    W/=np.maximum(W.sum(1,keepdims=True),1e-6); f=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],-1); UV[:,1]=1-UV[:,1]
    np.savez(f'{sai}_{k}.npz',P=f(V)[VI],N=f(NR),UV=UV,J=J[VI],W=W[VI],nomes=nomes); print('OK',k,n,'->',len(d.loop_triangles),V.min(0).round(2),V.max(0).round(2))
