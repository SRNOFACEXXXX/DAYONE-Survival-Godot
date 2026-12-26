"""Personagem modular Quantum (Fab) -> src_assets/corpo_2.blend no mesmo padrão do bl_anim (que põe as animações e exporta).
blender -b -P bl_quantum.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_corpo import *
F=R+'/src_assets/dl/fab/quantum/x/FBX/'
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.fbx_import(filepath=F+'SKM_Character.fbx',use_anim=False)
rg=next(o for o in D.objects if o.type=='ARMATURE'); print('objs',[(o.name,o.type,o.parent_type) for o in D.objects])
MW={o:o.matrix_world.copy() for o in D.objects}
for o in list(D.objects):
    if o.type=='MESH' and o.name.split('.')[0] not in ('Jeans_Tactic','Quantum_Arms','Shirt_RolledUp','Head','Eye','Eyelashes','Cap','Bulletproof','Drops_1'): D.objects.remove(o)
for o in [o for o in D.objects if o.type=='MESH']:
    w=MW[o]; bn=o.parent_bone if o.parent_type=='BONE' else None; o.modifiers.clear(); o.parent=None; o.data.transform(w); o.matrix_world=Matrix()
    if w.determinant()<0: o.data.flip_normals()
    if not o.vertex_groups: g=o.vertex_groups.new(name='head'); g.add(range(len(o.data.vertices)),1,'REPLACE'); print('sem peso',o.name,bn)
rg.data.transform(MW[rg]); rg.matrix_world=Matrix(); rg.name='Rig'
for o in [o for o in D.objects if o.type not in('MESH','ARMATURE')]: D.objects.remove(o)
# frente = -Y
b=rg.data.bones; print('nariz? foot->ball',[round(x,3) for x in b['ball_l'].head_local-b['foot_l'].head_local],'altura cabeça',round(b['head'].head_local.z,3),'mao_l',[round(x,2) for x in b['hand_l'].head_local])
d=b['ball_l'].head_local-b['foot_l'].head_local; ang=-math.pi/2-math.atan2(d.y,d.x); ang=round(ang/(math.pi/2))*math.pi/2
if abs(math.sin(ang/2))>.01:
    m=Matrix.Rotation(ang,4,'Z'); [o.data.transform(m) for o in D.objects]; print('girou',math.degrees(ang))
# ossos: mantém os que animam + torção
keep={'root','pelvis','spine_01','spine_03','spine_05','neck_01','head'} # mesma espinha do outro personagem: 5 vértebras viram 3
REN={'spine_03':'spine_02','spine_05':'spine_03'}
for s in 'lr':
    keep|={f'{x}_{s}' for x in('clavicle','upperarm','lowerarm','hand','thigh','calf','foot','ball','lowerarm_twist_01','lowerarm_twist_02','upperarm_twist_01','upperarm_twist_02')}
    for f in('index','middle','ring','pinky'): keep|={f'{f}_0{i}_{s}' for i in(1,2,3)}
    keep|={f'thumb_0{i}_{s}' for i in(1,2,3)}
par={x.name:x.parent.name if x.parent else None for x in rg.data.bones}
def dono(n):
    while n and n not in keep: n=par.get(n)
    return n or 'pelvis'
for o in [o for o in D.objects if o.type=='MESH']:
    nm={g.index:(lambda k:REN.get(k,k))(dono(g.name)) if g.name in par else 'head' for g in o.vertex_groups}; W=[{} for _ in o.data.vertices]
    for v in o.data.vertices:
        for g in v.groups: W[v.index][nm[g.group]]=W[v.index].get(nm[g.group],0)+g.weight
    o.vertex_groups.clear(); G={}
    for i,w in enumerate(W):
        w=sorted(w.items(),key=lambda t:-t[1])[:4]; s=sum(x for _,x in w) or 1
        for n,x in w:
            if n not in G: G[n]=o.vertex_groups.new(name=n)
            G[n].add([i],x/s,'REPLACE')
bpy.context.view_layer.objects.active=rg; bpy.ops.object.mode_set(mode='EDIT')
for e in list(rg.data.edit_bones):
    if e.name not in keep:
        q=e.parent
        while q and q.name not in keep: q=q.parent
        for c in e.children: c.use_connect=False; c.parent=q
        rg.data.edit_bones.remove(e)
for a_,b_ in REN.items(): rg.data.edit_bones[a_].name=b_
bpy.ops.object.mode_set(mode='OBJECT')
# peças: um material cada
def so(o,mats): # só as faces desses materiais
    ix={i for i,m in enumerate(o.data.materials) if m.name.split('.')[0] in mats}; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index not in ix],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); 
    for f in bm.faces: f.material_index=0
    bm.to_mesh(o.data); bm.free()
O={o.name.split('.')[0]:o for o in D.objects if o.type=='MESH'}
for n,o in O.items(): print(n,tris(o),[(m.name,sum(1 for p in o.data.polygons if p.material_index==i)) for i,m in enumerate(o.data.materials)],'z',round(min(v.co.z for v in o.data.vertices),3),round(max(v.co.z for v in o.data.vertices),3))
so(O['Quantum_Arms'],{'M_Quantum_Arms'}); so(O['Eye'],{'M_Eyeball'})
for a,n,r in(('Quantum_Arms','corpo',.9),('Head','cabeca',1),('Shirt_RolledUp','camisa',1),('Jeans_Tactic','calca',1),('Bulletproof','placa',.24),('Drops_1','equip',.6),('Eye','olho',.35),('Eyelashes','cilio',1),('Cap','bone_',1)):
    if a not in O: print('FALTA',a); continue
    o=O[a]; o.name=n; o.data.name=n
    if any(len(p.vertices)>4 for p in o.data.polygons): m=o.modifiers.new('t','TRIANGULATE'); C.view_layer.objects.active=o; ap(o)
    if a=='Bulletproof': alta=o.copy(); alta.data=o.data.copy(); alta.name='placa_alta'; C.scene.collection.objects.link(alta)
    if r<1: m=o.modifiers.new('d','DECIMATE'); m.ratio=r; C.view_layer.objects.active=o; ap(o)
    o.data.materials.clear(); o.data.materials.append(D.materials.new('q_'+n)); [setattr(p,'use_smooth',True) for p in o.data.polygons]; o.parent=rg; md=o.modifiers.new('Rig','ARMATURE'); md.object=rg
    u=o.data.uv_layers[0].data; z=np.empty(len(u)*2,np.float32); u.foreach_get('uv',z); z=z.reshape(-1,2); u0=np.array([[u[l].uv[:] for l in p.loop_indices][:3] for p in o.data.polygons]); p0=np.array([[o.data.vertices[i].co[:] for i in list(p.vertices)[:3]] for p in o.data.polygons]); ar=np.linalg.norm(np.cross(p0[:,1]-p0[:,0],p0[:,2]-p0[:,0]),axis=1); d1,d2=u0[:,1]-u0[:,0],u0[:,2]-u0[:,0]; au=np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]); k_=au>1e-10; print('m/uv',round(float(np.median(np.sqrt(ar[k_]/au[k_]))),2),end=' '); print(n,tris(o),'uv',z.min(0).round(2),z.max(0).round(2)); z-=np.floor(z.mean(0)); u.foreach_set('uv',z.ravel())
for l in list(rg.data.collections): pass
# colete: o pacote grátis não traz a textura dele; a sombra e o relevo saem da malha cheia (111 mil faces) para a leve
sc=C.scene; sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.device='CPU'; pl=D.objects['placa']; mt=pl.data.materials[0]; mt.use_nodes=True; nt=mt.node_tree
if not alta.data.materials: alta.data.materials.append(D.materials.new('alta'))
for tp,nm in(('NORMAL','n'),('AO','ao')):
    im=D.images.new('b_'+nm,1024 if tp=='AO' else 2048,1024 if tp=='AO' else 2048); im.colorspace_settings.name='Non-Color'; no=nt.nodes.new('ShaderNodeTexImage'); no.image=im; nt.nodes.active=no; [q.select_set(False) for q in D.objects]; pl.select_set(True); C.view_layer.objects.active=pl
    if tp=='NORMAL': alta.select_set(True); bpy.ops.object.bake(type='NORMAL',use_selected_to_active=True,cage_extrusion=.006,max_ray_distance=.02,margin=8)
    else: alta.hide_render=True; bpy.ops.object.bake(type='AO',margin=8)
    im.filepath_raw=R+f'/src_assets/pers/q_placa_{nm}.png'; im.file_format='PNG'; im.save(); print('OK assou',tp)
D.objects.remove(alta); mt.use_nodes=False
bpy.ops.wm.save_as_mainfile(filepath=R+'/src_assets/q_2.blend'); print('OK q_2')
for n in('camisa','calca','corpo','bone_','placa'): # mapas de posição para a sujeira
    if n in D.objects: 
        for o in D.objects: o.hide_render=o.type=='MESH' and o.name!=n
        np.save(R+f'/src_assets/q_pos_{n}.npy',bleed(posmap(D.objects[n],512),8).astype(np.float32))
print('OK pos')
