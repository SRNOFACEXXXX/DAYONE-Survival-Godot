"""Animais do 0 A.D. (CC BY-SA 3.0): malha + animações separadas -> game/a/fauna/<bicho>.glb no tamanho real, frente em -z do jogo. -- sonda|faz"""
import bpy,sys,os,math,numpy as np
from mathutils import Matrix,Vector
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); F=R+'/src_assets/dl/0ad/'; O=R+'/game/a/fauna/'; os.makedirs(O,exist_ok=True)
# bicho: malha, textura, animações, dimensão real (m) no maior eixo
B={'cervo':('deer_mesh','animal_deer_01',{'parado':'deer_idle_01','pasta':'deer_idle_02','olha':'deer_idle_03','anda':'deer_walk_01','corre':'deer_run_01'},1.4),
'raposa':('fox','animal_fox_red',{'parado':'fox_idle','come':'fox_feeding','anda':'fox_walk','corre':'fox_run'},1.05),
'coelho':('rabbit_01','animal_rabbit_01',{'parado':'rabbit_idle_01','olha':'rabbit_idle_02','corre':'rabbit_walk'},.42),
'corvo':('crow','animal_crow',{'voa':'crow_flight','plana':'crow_glide'},.95),
'gaviao':('hawk','animal_hawk',{'voa':'hawk_flight','plana':'hawk_glide'},1.25)}
GZ={'cervo':180,'raposa':180,'coelho':180,'gaviao':180}
def imp(f): a=set(bpy.data.objects); bpy.ops.wm.collada_import(filepath=F+f+'.dae'); return [o for o in bpy.data.objects if o not in a]
def lim(o,dg): e=o.evaluated_get(dg); m=e.to_mesh(); P=np.array([e.matrix_world@v.co for v in m.vertices]); e.to_mesh_clear(); return P
import xml.etree.ElementTree as ET
def dae(f): return ET.fromstring(__import__('re').sub(r' xmlns="[^"]*"','',open(F+f+'.dae',encoding='utf8').read(),count=1))
nums=lambda e:np.array(e.text.split(),float)
def cervo(ms,an): # o importador erra o repouso deste arquivo: esqueleto montado pela matriz inversa de ligação, animação lida direto das chaves
    x=dae(ms); sk=x.find('.//skin'); ju=sk.find('joints'); src={q.get('id'):q for q in sk.findall('source')}; g=lambda e,s:src[next(i.get('source') for i in e.findall('input') if i.get('semantic')==s)[1:]]
    J=[i.replace('-node','') for i in g(ju,'JOINT').find('Name_array').text.split()]; IB=nums(g(ju,'INV_BIND_MATRIX').find('float_array')).reshape(-1,4,4); W=nums(g(sk.find('vertex_weights'),'WEIGHT').find('float_array')); BS=nums(sk.find('bind_shape_matrix')).reshape(4,4)
    m=x.find('.//geometry/mesh'); sm={q.get('id'):q for q in m.findall('source')}; vs=m.find('vertices/input').get('source')[1:]; V=nums(sm[vs].find('float_array')).reshape(-1,3); V=(np.c_[V,np.ones(len(V))]@BS.T)[:,:3]
    T=m.find('triangles'); T=T if T is not None else m.find('polylist'); inp=T.findall('input'); st=max(int(i.get('offset')) for i in inp)+1; I=nums(T.find('p')).astype(int).reshape(-1,st); of={i.get('semantic'):(int(i.get('offset')),i.get('source')[1:]) for i in inp}
    uvs=sm[of['TEXCOORD'][1]]; UV=nums(uvs.find('float_array')).reshape(-1,int(uvs.find('.//accessor').get('stride'))); fv=I[:,of['VERTEX'][0]].reshape(-1,3)
    me=bpy.data.meshes.new('cervo'); me.from_pydata(V.tolist(),[],fv.tolist()); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',UV[I[:,of['TEXCOORD'][0]],:2].astype('f4').ravel()); o=bpy.data.objects.new('cervo',me); sc=bpy.context.scene; sc.collection.objects.link(o)
    a=bpy.data.armatures.new('arm'); A=bpy.data.objects.new('arm',a); sc.collection.objects.link(A); bpy.context.view_layer.objects.active=A; bpy.ops.object.mode_set(mode='EDIT'); RE={}
    for j,ib in zip(J,IB): b=a.edit_bones.new(j); b.head=(0,0,0); b.tail=(0,.1,0); q=Matrix(np.linalg.inv(ib).tolist()); b.matrix=q; RE[j]=q
    bpy.ops.object.mode_set(mode='OBJECT'); K=nums(sk.find('vertex_weights/v')).astype(int).reshape(-1,2); p=0
    for i,c in enumerate(nums(sk.find('vertex_weights/vcount')).astype(int)):
        for j,w in K[p:p+c]: (o.vertex_groups.get(J[j]) or o.vertex_groups.new(name=J[j])).add([i],float(W[w]),'ADD')
        p+=c
    o.modifiers.new('a','ARMATURE').object=A; feitas=[]; BR={j:a.bones[j].matrix_local.copy() for j in J}
    for k,f in an.items():
        y=dae(f); C={}
        for q in y.iter('animation'):
            c=q.find('channel')
            if c is None or not c.get('target').endswith('transform'): continue
            C[c.get('target').split('/')[0].replace('-node','')]=next(nums(s.find('float_array')).reshape(-1,4,4) for s in q.findall('source') if s.find('float_array') is not None and int(s.find('.//accessor').get('stride','1'))==16)
        nf=max(len(v) for v in C.values()); A.animation_data_create(); ac=bpy.data.actions.new(k); A.animation_data.action=ac; ac.use_fake_user=True
        for t in range(nf):
            M={}
            def anda(e,P):
                nm=e.get('name') or ''; idn=(e.get('id') or nm).replace('-node',''); mx=e.find('matrix'); L_=C[idn][min(t,len(C[idn])-1)] if idn in C else nums(mx).reshape(4,4) if mx is not None else np.eye(4); X=P@L_; M[idn]=X
                for c in e.findall('node'): anda(c,X)
            for e in y.findall('.//visual_scene/node'): anda(e,np.eye(4))
            for j in J:
                pb=A.pose.bones[j]; pb.rotation_mode='QUATERNION'
                if j not in M: continue
                q=Matrix(M[j].tolist())@RE[j].inverted(); pb.matrix_basis=BR[j].inverted()@q@BR[j]
                for d in('location','rotation_quaternion','scale'): pb.keyframe_insert(d,frame=t)
        feitas.append((k,ac,0,nf-1)); print('  cervo',k,nf,'faltam',[j for j in J if j not in M])
    return A,[o],feitas
for n,(ms,tx,an,L) in B.items():
    if len(sys.argv)>1 and sys.argv[-1] in B and sys.argv[-1]!=n: continue
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=30
    if n=='cervo': A,me,feitas=cervo(ms,an); an={}
    else: N=imp(ms); me=[o for o in N if o.type=='MESH']; A=[o for o in N if o.type=='ARMATURE'][0]; [bpy.data.objects.remove(o) for o in N if o.type not in('MESH','ARMATURE')]
    if n!='cervo': feitas=[]
    for k,f in an.items():
        X=imp(f); a=[o for o in X if o.type=='ARMATURE'][0]; act=a.animation_data.action; f0,f1=[round(v) for v in act.frame_range]
        A.animation_data_create(); A.animation_data.action=None; bpy.context.view_layer.objects.active=A; [o.select_set(o is A) for o in bpy.data.objects]; falta=[]
        for b in A.pose.bones:
            b.rotation_mode='QUATERNION'
            if b.name in a.pose.bones: c=b.constraints.new('COPY_TRANSFORMS'); c.target=a; c.subtarget=b.name
            else: falta.append(b.name)
        bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT'); bpy.ops.nla.bake(frame_start=f0,frame_end=f1,step=1,only_selected=False,visual_keying=True,clear_constraints=True,use_current_action=False,bake_types={'POSE'}); bpy.ops.object.mode_set(mode='OBJECT')
        ac=A.animation_data.action; ac.name=k; ac.use_fake_user=True; feitas.append((k,ac,f0,f1)); print('  ',n,k,f0,f1,'sem osso',falta)
        for o in X: bpy.data.objects.remove(o)
        for q in list(bpy.data.actions):
            if q not in [z[1] for z in feitas]: bpy.data.actions.remove(q)
    # tamanho real, pés no chão, frente em +y do Blender (= -z do jogo)
    dg=bpy.context.evaluated_depsgraph_get(); usa=lambda ac:(setattr(A.animation_data,'action',ac),setattr(A.animation_data,'action_slot',ac.slots[0]))
    usa(feitas[0][1]); sc.frame_set(feitas[0][2]); dg.update(); P=np.concatenate([lim(o,dg) for o in me]); d=np.ptp(P,axis=0); print(n,'antes',P.min(0).round(2),P.max(0).round(2))
    raiz=bpy.data.objects.new(n,None); sc.collection.objects.link(raiz)
    for o in [A]+me:
        if o.parent is None: w=o.matrix_world.copy(); o.parent=raiz; o.matrix_world=w
    g=Matrix.Rotation(math.radians(GZ.get(n,0)),4,'Z'); k_=L/(max(d[0],d[1])); raiz.matrix_world=Matrix.Scale(k_,4)@g; dg.update(); P=np.concatenate([lim(o,dg) for o in me]); voa=n in('corvo','gaviao'); raiz.matrix_world=Matrix.Translation((-(P[:,0].min()+P[:,0].max())/2,-(P[:,1].min()+P[:,1].max())/2,0 if voa else -P[:,2].min()))@raiz.matrix_world
    for o in me:
        o.name='corpo'; md=o.modifiers.new('s','SUBSURF'); md.levels=1; md.render_levels=1; o.modifiers.move(len(o.modifiers)-1,0); bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='s'); [setattr(p,'use_smooth',True) for p in o.data.polygons]; o.data.materials.clear(); m=bpy.data.materials.new('fauna_'+n); o.data.materials.append(m); im=bpy.data.images.load(F+tx+'.png'); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; m.node_tree.nodes.active=t
        o.data.calc_loop_triangles(); print(n,'triângulos',len(o.data.loop_triangles))
    c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.type='ORTHO'; c.ortho_scale=L*1.5; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.color_type='TEXTURE'; sc.render.resolution_x=380; sc.render.resolution_y=300
    for i,(k,ac,f0,f1) in enumerate(feitas):
        usa(ac); sc.frame_set((f0*2+f1)//3); v=Vector((1,.45,.3)).normalized() if not voa else Vector((.5,.45,1)).normalized(); co.location=v*L*4+Vector((0,0,0 if voa else L*.4)); co.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{R}/shots/b_{n}_{i}.png'; bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co); [m.node_tree.nodes.clear() for m in bpy.data.materials if m.name.startswith('fauna_')]
    bpy.ops.export_scene.gltf(filepath=O+n+'.glb',export_animations=True,export_animation_mode='ACTIONS',export_image_format='NONE',export_yup=True,export_force_sampling=True,export_optimize_animation_size=True); print('OK',n,os.path.getsize(O+n+'.glb')//1024,'KB')
