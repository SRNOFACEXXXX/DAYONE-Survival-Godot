"""Peças do Fab da muralha -> npz (triângulos com posição, normal, uv). blender -b -P tools/bl_muro.py"""
import bpy,os,glob,numpy as np
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/src_assets/dl/fab/muro/'
for n,t in {'entulho':2600,'ruina':1800,'barreira':900,'fundacao':1500,'forro':700,'viga':300,'pilar':600}.items():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=glob.glob(R+n+'/**/*.fbx',recursive=True)[0]); o=[x for x in bpy.data.objects if x.type=='MESH']; o=max(o,key=lambda x:len(x.data.polygons)); bpy.context.view_layer.objects.active=o; o.select_set(True); k=sum(len(p.vertices)-2 for p in o.data.polygons)
    if k>t: m=o.modifiers.new('d','DECIMATE'); m.ratio=t/k; m.use_collapse_triangulate=True
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.transform(o.matrix_world); e.calc_loop_triangles(); L=np.array([q.loops[:] for q in e.loop_triangles]); V=np.array([v.co[:] for v in e.vertices]); vi=np.array([l.vertex_index for l in e.loops]); N=np.array([c.vector[:] for c in e.corner_normals]); U=np.array([u.uv[:] for u in e.uv_layers[0].data])
    P=V[vi[L]]; Q=N[L]; P=P[...,[0,2,1]]*[1,1,-1]; Q=Q[...,[0,2,1]]*[1,1,-1]; np.savez(R+n+'.npz',p=P,n=Q,u=U[L]); print('PECA',n,k,'->',len(L),'tamanho',np.ptp(P.reshape(-1,3),0).round(2))
