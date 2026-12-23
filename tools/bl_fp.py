"""Armas em 1ª pessoa -> game/a/fp/<n>.glb (uma malha, esqueleto, clipes) + texturas fp_*"""
import bpy,sys,os,numpy as np
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); X=R+'/game/a/tex/'; O=R+'/game/a/fp/'; F=os.environ['V1']+'/battle_royale/game/assets/models/fp/'; D=bpy.data
def img(f,s):
    c=D.images.load(F+f); c.scale(s,s); a=np.empty(s*s*4,np.float32); c.pixels.foreach_get(a); D.images.remove(c); return a.reshape(s,s,4)
def save(a,f):
    i=D.images.new('o',a.shape[1],a.shape[0],alpha=True); i.colorspace_settings.name='Non-Color'; i.alpha_mode='CHANNEL_PACKED'; i.pixels.foreach_set(np.clip(a,0,1).astype(np.float32).ravel()); i.filepath_raw=X+f; i.file_format='PNG'; i.save(); D.images.remove(i)
def tex(n,a,nr,ro,me,s,gain=1.):
    A=img(a,s); A[...,:3]=np.clip(A[...,:3]*gain,0,1); A[...,3]=1; save(A,n+'_a.png'); N=np.full((s,s,4),.5,np.float32); l=A[...,:3].mean(2)
    if nr: q=img(nr,s); N[...,3]=q[...,0]; N[...,1]=q[...,1]
    N[...,0]=ro+(.5-l)*.25; N[...,2]=me; save(N,n+'_n.png')
if 'tex' in sys.argv:
    tex('fp_m4','m4_pack_6.png','m4_pack_7.png',.42,.35,1024,1.9); tex('fp_glove','m4_pack_3.png','m4_pack_5.png',.85,0,1024,.95); tex('fp_hand','m4_pack_0.jpg','m4_pack_2.png',.55,0,512,.82); tex('fp_round','m4_pack_8.png','m4_pack_9.png',.3,.8,256)
    tex('fp_g17','g17_pack_2.png',None,.45,.25,1024,.42); tex('fp_glove2','g17_pack_1.png',None,.85,0,1024,.62); tex('fp_hand2','g17_pack_0.png',None,.55,0,512,.82); tex('fp_round2','g17_pack_3.png',None,.3,.8,256)
    q=np.random.default_rng(1); a=np.ones((256,256,4),np.float32); y,x=np.mgrid[:256,:256]; a[...,:3]=(np.array([.17,.185,.14])*(1+.16*np.sin(x*np.pi/2)*np.sin(y*np.pi/2)+q.normal(0,.07,(256,256)))[...,None] if 0 else (np.array([.17,.185,.14])[None,None]*(1+.16*np.sin(x*np.pi/2)*np.sin(y*np.pi/2)+q.normal(0,.07,(256,256)))[...,None])); save(a,'fp_sleeve_a.png'); n=np.full((256,256,4),.5,np.float32); n[...,0]=.92; n[...,2]=0; save(n,'fp_sleeve_n.png')
MP={'m4':{'M4_D':'fp_m4','Bullet':'fp_round','Hand_D':'fp_hand','Glove_D':'fp_glove'},'g17':{'manga':'fp_sleeve','Glock':'fp_g17','Bullet':'fp_round2','Hand':'fp_hand2','Glove':'fp_glove2'}}
for n,f in(('m4','m4_pack.glb'),('g17','g17_lp.glb')):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=F+f); arm=next(o for o in D.objects if o.type=='ARMATURE'); M=[o for o in D.objects if o.type=='MESH' and 'Icosphere' not in o.name]; print('INFO',n,[(o.name,o.parent and o.parent.name,o.parent_type,len(o.vertex_groups),len(o.modifiers)) for o in M][:4])
    arm.data.pose_position='REST'; bpy.context.view_layer.update()
    for o in M: # peças rígidas presas a osso -> pele com peso 1
        if o.vertex_groups: continue
        q=o; bn=None
        while q:
            if q.parent_type=='BONE': bn=q.parent_bone; break
            q=q.parent
        mw=o.matrix_world.copy(); o.parent=arm; o.parent_type='OBJECT'; o.matrix_parent_inverse=arm.matrix_world.inverted(); o.matrix_basis=mw; g=o.vertex_groups.new(name=bn or arm.data.bones[0].name); g.add(range(len(o.data.vertices)),1.,'ADD'); o.modifiers.new('a','ARMATURE').object=arm
    bpy.context.view_layer.update()
    mt={v:D.materials.new(v) for v in MP[n].values()}
    for o in M:
        for i,m in enumerate(o.data.materials):
            for k,v in MP[n].items():
                if k in m.name: o.data.materials[i]=mt[v]; break
    # modelo de mundo (sem braços)
    G=[]
    for o in M:
        if any(k in o.name for k in('Hand','Bullet','Mag2','Object_')): continue
        c=o.copy(); c.data=o.data.copy(); c.modifiers.clear(); mw=o.matrix_world.copy(); bpy.context.scene.collection.objects.link(c); c.parent=None; c.matrix_world=mw; c.vertex_groups.clear(); G.append(c)
    bpy.ops.object.select_all(action='DESELECT'); [c.select_set(True) for c in G]; bpy.context.view_layer.objects.active=G[0]; bpy.ops.object.join(); w=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); w.data.calc_loop_triangles(); d=w.modifiers.new('d','DECIMATE'); d.ratio=min(1,2600/len(w.data.loop_triangles)); bpy.ops.object.modifier_apply(modifier='d'); bb=[tuple(round(q,3) for q in v) for v in w.bound_box]; ct=[sum(v[i] for v in bb)/8 for i in range(3)]
    for v in w.data.vertices: v.co.x-=ct[0]; v.co.y-=ct[1]; v.co.z-=ct[2]
    bpy.ops.export_scene.gltf(filepath=O+n+'_w.glb',export_format='GLB',export_image_format='NONE',use_selection=True,export_animations=False,export_yup=True); print('OK mundo',n,[round(x,3) for x in w.dimensions]); D.objects.remove(w)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in M]; bpy.context.view_layer.objects.active=max(M,key=lambda o:len(o.vertex_groups)); bpy.ops.object.join(); o=bpy.context.object; bpy.ops.object.material_slot_remove_unused()
    for x in list(D.objects):
        if 'Icosphere' in x.name: D.objects.remove(x)
    for a in D.actions: a.name=a.name.split('|')[1] if '|' in a.name else a.name
    arm.data.pose_position='POSE'
    for q in o.data.polygons: q.use_smooth=True
    for ob in D.objects:
        if ob is not arm and ob.animation_data: ob.animation_data_clear()
    arm.animation_data_create(); arm.animation_data.action=None
    for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
    for a in list(D.actions):
        src=([q for q in a.slots if q.identifier=='OB'+arm.name] or [a.slots[0]])[0]; nm=a.name; a.name='_'+nm; b=D.actions.new(nm); sl=b.slots.new('OBJECT',arm.name); sp=b.layers.new('l').strips.new(type='KEYFRAME'); bg=sp.channelbag(sl,ensure=True)
        for fc in a.layers[0].strips[0].channelbag(src).fcurves:
            v=np.empty(len(fc.keyframe_points)*2,np.float32); fc.keyframe_points.foreach_get('co',v); nf=bg.fcurves.new(fc.data_path,index=fc.array_index); nf.keyframe_points.add(len(v)//2); nf.keyframe_points.foreach_set('co',v); [setattr(k,'interpolation','LINEAR') for k in nf.keyframe_points]; nf.update()
        D.actions.remove(a)
    arm.animation_data.action=D.actions['Fire']; arm.animation_data.action_slot=D.actions['Fire'].slots[0]; bpy.context.scene.frame_set(int(D.actions['Fire'].frame_range[0])+3); bpy.context.view_layer.update(); print('POSE',[(b.name,[round(x) for x in b.matrix.translation]) for b in arm.pose.bones if 'Main_j' in b.name], arm.data.pose_position); arm.animation_data.action=None
    for a in D.actions:
        t=arm.animation_data.nla_tracks.new(); t.name=a.name; st=t.strips.new(a.name,int(a.frame_range[0]),a); sl=[q for q in a.slots if q.identifier=='OB'+arm.name] or [a.slots[0]]; st.action_slot=sl[0]; t.mute=True; print('SLOT',a.name,[q.identifier for q in a.slots],sl[0].identifier,len(a.layers[0].strips[0].channelbag(sl[0]).fcurves))
    bpy.ops.export_scene.gltf(filepath=O+n+'.glb',export_format='GLB',export_image_format='NONE',export_animations=True,export_animation_mode='NLA_TRACKS',export_yup=True,export_anim_slide_to_zero=True,export_tangents=False); o.data.calc_loop_triangles(); print('OK',n,len(o.data.loop_triangles),[m.name for m in o.data.materials],[(a.name,tuple(a.frame_range)) for a in D.actions],os.path.getsize(O+n+'.glb')//1024,'KB cam',[tuple(round(c,3) for c in b.head_local) for b in arm.data.bones if 'FPS_Camera' in b.name])
