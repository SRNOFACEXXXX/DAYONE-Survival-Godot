"""Tira um boneco completo (posição XY na vitrine) do pacote modular -> src_assets/pers/mod_<nome>.blend + texturas; e folha de prova de todos."""
import bpy,bmesh,sys,os,math
from mathutils import Vector
W,modo=sys.argv[-2:]; F=W+'/src_assets/dl/fab/modular/x/m.glb'
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=F); D=bpy.data; S=bpy.context.scene
if modo=='mat':
    for m in D.materials: print('MM',m.name,[(l.from_node.image.name,l.to_socket.name,l.to_node.type) for l in m.node_tree.links if l.from_node.type=='TEX_IMAGE'])
if modo=='ve':
    S.render.engine='BLENDER_WORKBENCH'; S.display.shading.color_type='TEXTURE'; S.display.shading.light='STUDIO'; S.render.resolution_x=2000; S.render.resolution_y=1100
    c=D.objects.new('c',D.cameras.new('c')); S.collection.objects.link(c); S.camera=c; c.data.lens=50
    for i,(p,a) in enumerate([((-9,-.5,3.2),(1.5,-.5,.9)),((1.2,-9.5,2.6),(1.2,-1,.9))]): c.location=p; c.rotation_euler=(Vector(a)-Vector(p)).to_track_quat('-Z','Y').to_euler(); S.render.filepath=W+f'/shots/mod{i}.png'; bpy.ops.render.render(write_still=True)
if modo=='tira': # guarda leve: um boneco de jaqueta e um sem camisa (medida do corpo), virados para -Y na origem
    from mathutils import Matrix
    H=[o for o in D.objects if o.type=='MESH' and o.name.split('Demo_')[-1].startswith('MaterialInstanceDynamic')]; L={}
    for h in H:
        P=[h.matrix_world@v.co for v in h.data.vertices]; c=Vector((sum(p.x for p in P)/len(P),sum(p.y for p in P)/len(P),0)); dx=max(p.x for p in P)-min(p.x for p in P); L[h.name]=(c,dx)
    G={k:{} for k in L}
    for o in D.objects:
        if o.type!='MESH' or 'Text' in o.name: continue
        import numpy as np
        P=np.array([o.matrix_world@v.co for v in o.data.vertices])[:, :2]
        for k,(c,_) in L.items():
            n=int((np.hypot(P[:,0]-c.x,P[:,1]-c.y)<.45).sum())
            if n>300: G[k][o.name.split('Demo_')[-1]]=n
    for k in G: print('MM',k.split('Demo_')[-1],[round(x,2) for x in L[k][0][:2]],round(L[k][1],2),G[k])
if modo=='extrai':
    from mathutils import Matrix
    def corta(c,pre,only=None):
        T=Matrix.Rotation(-math.pi/2,4,'Z')@Matrix.Translation(Vector((-c[0],-c[1],0))); R_=[]
        for o in [o for o in D.objects if o.type=='MESH' and not o.get('feito') and 'Text' not in o.name]:
            k=o.name.split('Demo_')[-1]
            if only and not k.startswith(only): continue
            bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.delete(bm,geom=[v for v in bm.verts if math.hypot(v.co.x-c[0],v.co.y-c[1])>.47],context='VERTS')
            if len(bm.verts)<300: bm.free(); continue
            bm.transform(T); m=D.meshes.new(pre+k); bm.to_mesh(m); bm.free(); q=D.objects.new(pre+k,m); q['feito']=1; m.materials.append(o.data.materials[0]); S.collection.objects.link(q); R_.append(q); print('MM',q.name,len(m.vertices),[round(max(v.co[i] for v in m.vertices),3) for i in range(3)],[round(min(v.co[i] for v in m.vertices),3) for i in range(3)])
        return R_
    a=corta((2.17,-2.06),'J_'); b=corta((-1.73,-4.96),'N_',('M_Body1','MaterialInst'))
    os.makedirs(W+'/src_assets/pers/mod',exist_ok=True)
    for i in D.images:
        if i.size[0] and i.name.split('_')[-1] in ('0','1','2','6','7','8','13','14','15','16','17','18','23','11','9','21'): i.filepath_raw=W+f'/src_assets/pers/mod/{i.name}.png'; i.file_format='PNG'; i.save()
    for o in list(D.objects):
        if not o.get('feito'): D.objects.remove(o)
    for m in list(D.materials): m.use_nodes=False
    for i in list(D.images): D.images.remove(i)
    bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=W+'/src_assets/pers/mod.blend',compress=True)
    S.render.engine='BLENDER_WORKBENCH'; S.display.shading.light='STUDIO'; S.display.shading.color_type='RANDOM'; S.render.resolution_x=1000; S.render.resolution_y=1000; c=D.objects.new('c',D.cameras.new('c')); S.collection.objects.link(c); S.camera=c; c.data.type='ORTHO'; c.data.ortho_scale=2.
    for nm,h in(('N',a),('J',b)):
        for o in h: o.hide_render=True
        for o in (b if nm=='N' else a): o.hide_render=False
        for v,p,r in(('f',(0,-5,1),(math.pi/2,0,0)),('l',(5,0,1),(math.pi/2,0,math.pi/2))): c.location=p; c.rotation_euler=r; S.render.filepath=W+f'/shots/mo_{nm}{v}.png'; bpy.ops.render.render(write_still=True)
