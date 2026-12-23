"""Personagens: reduz, atlas de texturas 1024, animações Mixamo -> glb.  uso: blender -b -P bl_char.py -- soldado|civil
saida game/a/char/<n>.glb  + tex <n>_<k>_{a,n}.png"""
import bpy,sys,os,math,numpy as np
from mathutils import Matrix,Vector,Quaternion
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); X=R+'/game/a/tex/'; O=R+'/game/a/char/'
V=os.environ['V1']+'/battle_royale/game/assets/'; D=bpy.data
AN={'idle':'scary_zombie_pack/zombie idle','walk':'scary_zombie_pack/zombie walk','run':'scary_zombie_pack/zombie run','attack':'scary_zombie_pack/zombie attack','scream':'scary_zombie_pack/zombie scream','death':'scary_zombie_pack/zombie death','dying':'scary_zombie_pack/zombie dying','crawl':'scary_zombie_pack/zombie crawl'}
RF={'aim':'mixamo_source/Rifle Aiming Idle','rrun':'mixamo_source/Rifle Run','rwalk':'mixamo_source/Walk Forward'}
def img(i,s):
    c=i.copy(); c.scale(s,s); a=np.empty(s*s*4,np.float32); c.pixels.foreach_get(a); D.images.remove(c); return a.reshape(s,s,4)
def save(a,f):
    h,w=a.shape[:2]; i=D.images.new('o',w,h,alpha=True); i.colorspace_settings.name='Non-Color'; i.alpha_mode='CHANNEL_PACKED'; i.pixels.foreach_set(np.clip(a,0,1).astype(np.float32).ravel()); i.filepath_raw=f; i.file_format='PNG'; i.save(); D.images.remove(i)
def find(m,sock):
    b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not b: return None
    st=[l.from_node for l in b.inputs[sock].links]
    while st:
        n=st.pop()
        if n.type=='TEX_IMAGE' and n.image: return n.image
        for k in n.inputs: st+= [l.from_node for l in k.links]
def mats(o,n,s=1024):
    for k,m in enumerate(o.data.materials):
        a,nr,ro=find(m,'Base Color'),find(m,'Normal'),find(m,'Roughness') or find(m,'Specular IOR Level'); print('MAT',m.name,[x and (x.name,tuple(x.size)) for x in(a,nr,ro)])
        if a: A=img(a,s); A[...,3]=1 if a.depth<32 else A[...,3]; save(A,f'{X}{n}_{k}_a.png')
        N=np.zeros((s,s,4),np.float32); q=img(nr,s) if nr else np.full((s,s,4),.5); N[...,3]=q[...,0]; N[...,1]=q[...,1]; N[...,0]=(img(ro,s)[...,0]*.6+.35 if ro and 'ough' in ro.name else .8); save(N,f'{X}{n}_{k}_n.png')
        m.name=f'{n}_{k}'; m.node_tree.nodes.clear()
def anims(arm,L,conv=None):
    keep=[]
    for k,f in L.items():
        old=set(D.objects); oa=set(D.actions); bpy.ops.import_scene.fbx(filepath=V+'animations/'+f+'.fbx'); new=[o for o in D.objects if o not in old]; src=next(o for o in new if o.type=='ARMATURE'); ac=src.animation_data.action
        if conv: ac=conv(arm,src,ac,k)
        ac.name=k; ac.use_fake_user=True; keep.append(ac)
        for o in new: D.objects.remove(o)
    arm.animation_data_create(); arm.animation_data.action=None
    for a in list(D.actions):
        if a not in keep: D.actions.remove(a)
    # tira deslocamento horizontal do quadril (movimento é do código)
    for a in keep:
        for fc in a.fcurves:
            if 'Hips' in fc.data_path and 'location' in fc.data_path or 'CC_Base_Hip"' in fc.data_path and 'location' in fc.data_path:
                v=[p.co.y for p in fc.keyframe_points]
                if a.name in('walk','run','crawl','rrun','rwalk') and fc.array_index in(0,2):
                    n=len(v); d=(v[-1]-v[0])/max(n-1,1)
                    for i,p in enumerate(fc.keyframe_points): y=v[0]+0*d*i+(v[i]-v[0]-d*i); s=y-p.co.y; p.co.y=y; p.handle_left.y+=s; p.handle_right.y+=s
        t=a.name; tr=arm.animation_data.nla_tracks.new(); tr.name=t; st=tr.strips.new(t,int(a.frame_range[0]),a);
        try: st.action_slot=a.slots[0]
        except Exception: pass
        tr.mute=True
def retarget(arm,src,ac,k):
    """copia rotação global relativa ao repouso, osso a osso (Mixamo -> CC_Base)"""
    M={'Hips':'CC_Base_Hip','Spine':'CC_Base_Waist','Spine1':'CC_Base_Spine01','Spine2':'CC_Base_Spine02','Neck':'CC_Base_NeckTwist01','Head':'CC_Base_Head'}
    for a,b in(('Left','L'),('Right','R')):
        for x,y in(('Shoulder','Clavicle'),('Arm','Upperarm'),('ForeArm','Forearm'),('Hand','Hand'),('UpLeg','Thigh'),('Leg','Calf'),('Foot','Foot')): M[a+x]=f'CC_Base_{b}_{y}'
    M={k_:v for k_,v in M.items() if v in arm.pose.bones}
    if k=='idle': print('MAPA',len(M))
    na=D.actions.new(k); arm.animation_data_create(); arm.animation_data.action=na; sc=bpy.context.scene; f0,f1=map(int,ac.frame_range); src.animation_data.action=ac
    sr={a:(src.matrix_world@src.data.bones['mixamorig:'+a].matrix_local).to_quaternion() for a in M}; tr={b:(arm.matrix_world@arm.data.bones[b].matrix_local).to_quaternion() for b in M.values()}
    hs=(src.matrix_world@src.data.bones['mixamorig:Hips'].matrix_local).translation.z; ht=(arm.matrix_world@arm.data.bones['CC_Base_Hip'].matrix_local).translation.z
    order=[b.name for b in arm.data.bones if b.name in M.values()]; inv={v:k_ for k_,v in M.items()}
    for pb in arm.pose.bones: pb.rotation_mode='QUATERNION'
    # corrige pose de repouso dos membros: alinha direção
    def dr(ob,b,c): return ((ob.matrix_world@ob.data.bones[c].head_local)-(ob.matrix_world@ob.data.bones[b].head_local)).normalized()
    fix={}
    ch={'Arm':'ForeArm','ForeArm':'Hand','UpLeg':'Leg','Leg':'Foot'}
    for s in('Left','Right'):
        for a,b in ch.items(): fix[M[s+a]]=dr(arm,M[s+a],M[s+b]).rotation_difference(dr(src,'mixamorig:'+s+a,'mixamorig:'+s+b))
        fix[M[s+'Hand']]=fix[M[s+'ForeArm']]
    for f in range(f0,f1+1,2):
        sc.frame_set(f); G={}
        for b in order:
            a=inv[b]; q=(src.matrix_world@src.pose.bones['mixamorig:'+a].matrix).to_quaternion()@sr[a].inverted(); G[b]=q@fix.get(b,Quaternion())@tr[b]
        wq=arm.matrix_world.to_quaternion(); P={}
        def glob(bn): # orientação global do pai já com pose
            b=arm.data.bones[bn]
            if bn in G: return G[bn]
            if b.parent is None: return wq@b.matrix_local.to_quaternion()
            return glob(b.parent.name)@(b.parent.matrix_local.inverted()@b.matrix_local).to_quaternion()
        for b in order:
            B=arm.data.bones[b]; base=(glob(B.parent.name)@(B.parent.matrix_local.inverted()@B.matrix_local).to_quaternion()) if B.parent else wq@B.matrix_local.to_quaternion()
            pb=arm.pose.bones[b]; pb.rotation_quaternion=base.inverted()@G[b]; pb.keyframe_insert('rotation_quaternion',frame=f)
        hp=(src.matrix_world@src.pose.bones['mixamorig:Hips'].matrix).translation-(src.matrix_world@src.data.bones['mixamorig:Hips'].matrix_local).translation; hp*=ht/hs
        if k in('walk','run','crawl'): hp.x=0; hp.y=0
        B=arm.data.bones['CC_Base_Hip']; pq=(glob(B.parent.name) if B.parent else wq)@((B.parent.matrix_local.inverted()@B.matrix_local).to_quaternion() if B.parent else B.matrix_local.to_quaternion())
        pb=arm.pose.bones['CC_Base_Hip']; pb.location=(pq.inverted()@hp)/arm.matrix_world.to_scale().x; pb.keyframe_insert('location',frame=f)
    arm.animation_data.action=None; return na
def go(n):
    bpy.ops.wm.read_factory_settings(use_empty=True); soldier=n=='soldado'
    bpy.ops.import_scene.fbx(filepath=V+('models/zombies/scary_zombie_pack/Ch35_nonPBR.fbx' if soldier else 'models/zombies/szombie_variant_1/SZombie_Variant_1/SK_SZombie_Variant_1.fbx'))
    arm=next(o for o in D.objects if o.type=='ARMATURE'); o=max((o for o in D.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices)); print([x.name for x in arm.data.bones] if not soldier else '')
    if soldier: mats(o,n)
    else:
        T=V+'models/zombies/szombie_variant_1/SZombie_Variant_1/Textures/T_SZombie_Variant_1_'; L=lambda f:D.images.load(T+f+'.png'); A=img(L('A_Albedo'),1024); A2=img(L('B_Albedo'),1024); A[...,3]=1; A2[...,3]=1; save(A,X+n+'_0_a.png'); save(A2,X+n+'2_0_a.png')
        N=np.zeros((1024,1024,4),np.float32); q=img(L('OpenGL_Normal'),1024); N[...,3]=q[...,0]; N[...,1]=q[...,1]; N[...,0]=img(L('Roughness'),1024)[...,0]; save(N,X+n+'_0_n.png'); save(N,X+n+'2_0_n.png'); o.data.materials[0].name=n+'_0'; o.data.materials[0].node_tree.nodes.clear()
        if o.data.shape_keys: o.shape_key_clear()
    o.data.calc_loop_triangles(); t=len(o.data.loop_triangles); tgt=8500
    if t>tgt*1.1:
        bpy.context.view_layer.objects.active=o; m=o.modifiers.new('d','DECIMATE'); m.ratio=tgt/t; m.use_collapse_triangulate=True
        while o.modifiers[0].name!='d': bpy.ops.object.modifier_move_up(modifier='d')
        bpy.ops.object.modifier_apply(modifier='d')
    # máximo 4 influências
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.vertex_group_limit_total(limit=4); bpy.ops.object.vertex_group_normalize_all()
    anims(arm,dict(AN,**RF) if soldier else AN,None if soldier else retarget)
    for x in list(D.objects):
        if x not in(arm,o): D.objects.remove(x)
    bpy.ops.export_scene.gltf(filepath=O+n+'.glb',export_format='GLB',export_image_format='NONE',export_animations=True,export_animation_mode='NLA_TRACKS',export_materials='EXPORT',export_yup=True,export_anim_slide_to_zero=True,export_optimize_animation_size=True,export_tangents=False)
    o.data.calc_loop_triangles(); print('OK',n,len(o.data.loop_triangles),'t',os.path.getsize(O+n+'.glb')//1024,'KB',[a.name for a in D.actions])
for a in sys.argv[sys.argv.index('--')+1:]: go(a)
