"""Mochila do Fab (Backpack for a wandering wizard, CC-BY) -> peças 'mochila' e 'alca' do personagem: reduz, reassa num atlas, alça assentada na camisa com os pesos dela.
etapa 1: -- assa   (grava src_assets/mochila.blend e texturas)   etapa 2: -- veste (põe em q_2.blend / q_3.blend e exporta quantum.glb)"""
import bpy,bmesh,sys,os,math,re,time,numpy as np
T0=time.time()
def log(*a): print('OK',round(time.time()-T0),'s',*a,flush=True)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..').replace('\\','/'); E=sys.argv[sys.argv.index('--')+1:]; D=bpy.data; C=bpy.context
CTRI=9000; CTOPO=1.555; CBASE=.975; CLARG=1.0; CPROF=1.0; CY=0.
ESC=.0735; ALT=.985; X=R+'/game/a/tex/'
def nt(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
def act(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C.view_layer.objects.active=o
if 'assa' in E:
    import bl_fab as F # canal(), join, save (não processa nada: argumento 'assa' é ignorado)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.usd_import(filepath=R+'/src_assets/dl/fab/mochila/backpack_for_a_wandering_wizard.usdz',import_textures_mode='IMPORT_PACK'); C.view_layer.update()
    log('importou')
    fora='Bag_stuff|Rope|Frame|Bottle|Cork|Toggle|Belt|Shoulder|Tent_Tent'; M=[o for o in D.objects if o.type=='MESH']
    for im in D.images:
        if im.size[0]>1400: im.scale(1024,1024)
    ST=next(m for m in D.materials if m.name.startswith('Shoulder_straps')); F.pack(ST,512,'q_alca')
    log('texturas'); T=Matrix.Rotation(math.pi,4,'Z')@Matrix.Scale(ESC,4)
    for o in M: w=o.matrix_world.copy(); o.parent=None; o.data=o.data.copy(); o.data.transform(T@w); o.matrix_world=Matrix(); w.determinant()<0 and o.data.flip_normals()
    for o in [o for o in D.objects if o.type!='MESH' or re.search(fora,o.name)]: D.objects.remove(o)
    M=[o for o in D.objects if o.type=='MESH']; G={}
    for o in M: G.setdefault(re.split(r'_(?=[A-Z])',o.name)[0],[]).append(o)
    ALVO={'Rucksack':(4200,.0045),'Tent_bag':(700,0),'Blanket':(700,.006)}; lo=[] # tiras e fivelas só entram na textura
    for m in D.materials:
        if 'buckle' in m.name and m.node_tree: b_=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b_.inputs['Base Color'].default_value=(.16,.12,.07,1); b_.inputs['Metallic'].default_value=.8; b_.inputs['Roughness'].default_value=.45
    for g,L in G.items():
        if g not in ALVO: continue
        q=[]
        for o in L: c=o.copy(); c.data=o.data.copy(); C.scene.collection.objects.link(c); q.append(c)
        j=F.join(q); act(j); n=nt(j); alvo,vx=ALVO[g]; 
        if vx: m=j.modifiers.new('v','REMESH'); m.mode='VOXEL'; m.voxel_size=vx; bpy.ops.object.modifier_apply(modifier='v')
        else: bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0002); bpy.ops.object.mode_set(mode='OBJECT')
        bm=bmesh.new(); bm.from_mesh(j.data); vis=set(); I=[] # só a casca de fora (maior ilha)
        for v in bm.verts:
            if v in vis: continue
            p_=[v]; vis.add(v); h=[]
            while p_:
                x=p_.pop(); h.append(x)
                for e in x.link_edges:
                    y=e.other_vert(x)
                    if y not in vis: vis.add(y); p_.append(y)
            I.append(h)
        def vol(h): c_=np.array([v.co[:] for v in h]); return np.prod(c_.max(0)-c_.min(0))
        I.sort(key=vol,reverse=True); mx=vol(I[0]); bmesh.ops.delete(bm,geom=[v for k,h in enumerate(I) for v in h if k and (vol(h)<mx*.004 or vol(h)>mx*.5)],context='VERTS'); bm.to_mesh(j.data); bm.free()
        k=nt(j); m=j.modifiers.new('d','DECIMATE'); m.ratio=alvo/k; bpy.ops.object.modifier_apply(modifier='d'); log('parte',g,n,'->',k,'->',nt(j),'ilhas',len(I)); lo.append(j)
    lo=F.join(lo); lo.name=lo.data.name='mochila'
    while len(lo.data.uv_layers): lo.data.uv_layers.remove(lo.data.uv_layers[0])
    while len(lo.data.color_attributes): lo.data.color_attributes.remove(lo.data.color_attributes[0])
    lo.data.uv_layers.new(name='UVMap'); act(lo); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.003); bpy.ops.object.mode_set(mode='OBJECT'); [setattr(p,'use_smooth',True) for p in lo.data.polygons]
    log('uv'); F.X=X; S=1024; F.assa(M,lo,S,'tmp',.014)
    log('assou')
    for k in 'an':
        if os.path.exists(X+f'q_mochila_{k}.png'): os.remove(X+f'q_mochila_{k}.png')
        os.rename(X+f'f_tmp_{k}.png',X+f'q_mochila_{k}.png')
    for o in M: D.objects.remove(o)
    lo.data.materials.clear(); lo.data.materials.append(D.materials.new('q_mochila')); [setattr(p,'material_index',0) for p in lo.data.polygons]
    for im in list(D.images): D.images.remove(im)
    for m in list(D.materials):
        if m.name!='q_mochila': D.materials.remove(m)
    bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=R+'/src_assets/mochila.blend'); print('OK assada',nt(lo))
if 'veste' in E:
    bpy.ops.wm.open_mainfile(filepath=R+'/src_assets/q_3.blend'); rg=D.objects['Rig']
    for n in('mochila','alca','colete'):
        if n in D.objects: D.objects.remove(D.objects[n])
    with D.libraries.load(R+'/src_assets/mochila.blend') as(a,b): b.objects=['mochila']
    mo=b.objects[0]; C.scene.collection.objects.link(mo); cam=D.objects['camisa']; rg.data.pose_position='REST'; C.view_layer.update()
    # tronco da camisa (sem mangas)
    gn={g.index:g.name for g in cam.vertex_groups}; braco=np.array([sum(g.weight for g in v.groups if re.match('upperarm|lowerarm|hand',gn[g.group])) for v in cam.data.vertices]); V=[v.co.copy() for v in cam.data.vertices]
    tronco=BVHTree.FromPolygons(V,[p.vertices[:] for p in cam.data.polygons if max(braco[i] for i in p.vertices)<.55]); P_=np.array([v[:] for v in V]); meio=P_[(braco<.2)&(P_[:,2]>1.15)&(P_[:,2]<1.35)]; yb,yf=meio[:,1].max(),meio[:,1].min(); yc=(yb+yf)/2; print('OK camisa costas',round(yb,3),'peito',round(yf,3),'topo',P_[:,2].max().round(3),'base',P_[:,2].min().round(3))
    def fura(o,d): # superfície mais externa na direção d
        o=Vector(o); d=Vector(d).normalized(); h=tronco.ray_cast(o+d*.6,-d,.62); return (h[0],h[1] if h[1].dot(d)>0 else -h[1]) if h[0] else None
    gn_=gn; BV=BVHTree.FromPolygons(V,[p.vertices[:] for p in cam.data.polygons]); PG=[p.vertices[:] for p in cam.data.polygons]
    def pesa(ob_,cap=1.): # copia os pesos da camisa no ponto mais perto; cap limita quanto o braço puxa
        vg={}
        for v in ob_.data.vertices:
            c,_,fi,_=BV.find_nearest(v.co); W={}; ds=[1/((V[i]-c).length+1e-4) for i in PG[fi]]; sd=sum(ds)
            for i,k in zip(PG[fi],ds):
                for g_ in cam.data.vertices[i].groups: W[gn[g_.group]]=W.get(gn[g_.group],0)+g_.weight*k/sd
            br=[n_ for n_ in W if re.match('upperarm|lowerarm',n_)]; tb=sum(W[n_] for n_ in br); tt=sum(W.values())
            if tb>cap*tt:
                f=cap*tt/tb
                for n_ in br: W[n_]*=f
                cl='clavicle_l' if v.co.x>0 else 'clavicle_r'; W[cl]=W.get(cl,0)+tb-cap*tt
            W=sorted(W.items(),key=lambda t:-t[1])[:4]; sw=sum(x for _,x in W)
            for n_,x in W: (vg.get(n_) or vg.setdefault(n_,ob_.vertex_groups.new(name=n_))).add([v.index],x/sw,'REPLACE')
    # colete (body armor flak jacket, marko1937, CC-BY): versão verde lisa
    import bl_fab as F
    velho=set(D.objects); ims=set(D.images); bpy.ops.import_scene.gltf(filepath=R+'/src_assets/dl/fab/colete/body_armor_flak_jacket_remaster.glb'); C.view_layer.update(); N_=[o for o in D.objects if o not in velho]; ms=[o for o in N_ if o.type=='MESH']
    cx=lambda o:np.mean([(o.matrix_world@v.co).x for v in o.data.vertices]); bym={}
    for o in ms: bym.setdefault(o.data.materials[0].name,[]).append(o)
    kk=max(bym,key=lambda m:np.mean([cx(o) for o in bym[m]])); q=[]
    for o in bym[kk]: w=o.matrix_world.copy(); o.parent=None; o.data=o.data.copy(); o.data.transform(w); o.matrix_world=Matrix(); w.determinant()<0 and o.data.flip_normals(); q.append(o)
    q=[o for o in q if not(.12<np.ptp([v.co.x for v in o.data.vertices])<.3 and np.mean([v.co.z for v in o.data.vertices])>max(v.co.z for p_ in q for v in p_.data.vertices)-.14)] # sem a gola: a da camisa fica
    ct=F.join(q); ct.name=ct.data.name='colete'; [D.objects.remove(o) for o in [o for o in D.objects if o not in velho and o!=ct]]; act(ct)
    mt=ct.data.materials[0]
    for im in D.images:
        if im not in ims and im.size[0]>1024: im.scale(1024,1024)
    if 'tex' in E: F.X=X; F.pack(mt,1024,'q_colete')
    ct.data.materials.clear(); ct.data.materials.append(D.materials.new('q_colete')); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0012); bpy.ops.object.mode_set(mode='OBJECT'); m=ct.modifiers.new('d','DECIMATE'); m.ratio=min(1,CTRI/nt(ct)); bpy.ops.object.modifier_apply(modifier='d')
    Q=np.array([v.co[:] for v in ct.data.vertices]); lo_,hi_=Q.min(0),Q.max(0); print('OK colete bruto',(hi_-lo_).round(3),kk)
    alt_=CTOPO-CBASE; ez=alt_/(hi_[2]-lo_[2]); Q=(Q-[(lo_[0]+hi_[0])/2,(lo_[1]+hi_[1])/2,lo_[2]])*[ez*CLARG,ez*CPROF,ez]+[0,yc+CY,CBASE]
    for v,p_ in zip(ct.data.vertices,Q): v.co=p_
    # forro sai: faces que têm outra camada do próprio colete logo por fora
    bm=bmesh.new(); bm.from_mesh(ct.data); bm.normal_update(); T_=BVHTree.FromBMesh(bm); fora_=[]
    for f in bm.faces:
        c_=f.calc_center_median(); r_=Vector((c_.x,c_.y-yc,0)); r_=r_.normalized()
        if c_.z>1.47: r_=(r_+Vector((0,0,1.2))).normalized()
        if f.normal.dot(r_)<-.05:
            h_=T_.ray_cast(c_+r_*.002,r_,.075)
            if h_[0] and h_[1].dot(r_)>0: fora_.append(f)
    bmesh.ops.delete(bm,geom=fora_,context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); print('OK forro fora',len(fora_))
    # empurrão suave: campo de deslocamento espalhado pelos vizinhos, sem rasgar
    bm.verts.ensure_lookup_table(); co=np.array([v.co[:] for v in bm.verts]); pos_={}; key=[tuple((c*2500).round().astype(int)) for c in co]
    from mathutils.kdtree import KDTree
    kd=KDTree(len(co)); [kd.insert(v.co,v.index) for v in bm.verts]; kd.balance(); viz=[[(i,d) for _,i,d in kd.find_range(v.co,.03)] for v in bm.verts]; emp=0
    for _ in range(6):
        ds_=np.zeros_like(co)
        for i,c0 in enumerate(co):
            c,n_,_,d=tronco.find_nearest(Vector(c0))
            if c is None or d>.09: continue
            q_=(Vector(c0)-c).dot(n_)
            if q_<.012: ds_[i]=np.array(n_)*(.012-q_); emp+=1
        if not ds_.any(): break
        dm=np.linalg.norm(ds_,axis=1); out=np.zeros_like(ds_)
        for i,vz in enumerate(viz): # o maior empurrão da vizinhança, atenuado pela distância
            j=max(vz,key=lambda t:dm[t[0]]*(1-t[1]/.032)); out[i]=ds_[j[0]]*(1-j[1]/.032)
        co=co+out
    for v,c0 in zip(bm.verts,co): v.co=c0
    bm.to_mesh(ct.data); bm.free()
    print('OK empurrou',emp,'tri',nt(ct)); ct.data.uv_layers[0].name='UVMap'
    while len(ct.data.uv_layers)>1: ct.data.uv_layers.remove(ct.data.uv_layers[-1])
    while len(ct.data.color_attributes): ct.data.color_attributes.remove(ct.data.color_attributes[0])
    [setattr(p,'use_smooth',True) for p in ct.data.polygons]; pesa(ct,.35)
    # daqui em diante mochila e alças assentam sobre camisa + colete
    v2=[v.co.copy() for v in ct.data.vertices]; k_=len(V); tronco=BVHTree.FromPolygons(V+v2,[p.vertices[:] for p in cam.data.polygons if max(braco[i] for i in p.vertices)<.55]+[tuple(i+k_ for i in p.vertices) for p in ct.data.polygons]); P2=np.array([v[:] for v in v2]); m2=P2[(P2[:,2]>1.15)&(P2[:,2]<1.40)&(abs(P2[:,0])<.12)]; yb=max(yb,np.percentile(m2[:,1],98))
    mo.data.transform(Matrix.Translation((0,yb+1.10*ESC+.004,ALT)))
    g=mo.vertex_groups.new(name='spine_03'); g.add(range(len(mo.data.vertices)),1,'REPLACE')
    # alças: guia por raios a partir do centro do peito
    ob=[]; pts=[]; vs=[]; fs=[]; uv=[]
    L=lambda a,b,t:a+(b-a)*t; sm=lambda t:t*t*(3-2*t)
    for s in(-1,1):
        T_=[]
        for i in range(15): # costas -> por cima do ombro -> peito
            t=i/14; f=math.radians(L(18,168,t)); T_.append(fura((s*L(.075,.098,sm(t)),yc+.01,1.29),(0,math.cos(f),math.sin(f))))
        for i in range(1,17): # peito -> por baixo do braço -> costas
            t=i/16; f=math.radians(L(-90+38,64,sm(t))); T_.append(fura((0,yc,L(1.285,1.115,t)),(s*math.cos(f),math.sin(f),0)))
        T_=[q for q in T_ if q]; p=np.array([q[0][:] for q in T_]); n=np.array([q[1][:] for q in T_])
        for _ in range(5): p[1:-1]=p[1:-1]*.5+(p[:-2]+p[2:])*.25; n[1:-1]=n[1:-1]*.4+(n[:-2]+n[2:])*.3; n/=np.linalg.norm(n,axis=1,keepdims=True)
        p+=n*.009; t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); l=np.cross(t,n); l/=np.linalg.norm(l,axis=1,keepdims=True); q=np.cross(l,t); q*=np.sign((q*n).sum(1))[:,None]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; b=len(vs); print('OK alça',s,len(p),'comp',round(d[-1],2))
        w=np.where(np.arange(len(p))<17,.027,.017)
        for _ in range(3): w[1:-1]=(w[:-2]+w[1:-1]+w[2:])/3
        for i in range(len(p)):
            for a,h,u in((-1,-.006,.02),(-.86,.004,.10),(.86,.004,.40),(1,-.006,.48)): vs.append(p[i]+l[i]*w[i]*a+q[i]*h); uv.append((u,d[i]*1.6))
        for i in range(len(p)-1):
            for k in range(3): f=[b+i*4+k,b+i*4+k+1,b+i*4+k+5,b+i*4+k+4]; e=np.cross(vs[f[1]]-vs[f[0]],vs[f[3]]-vs[f[0]]); fs.append(f if e@n[i]>0 or k!=1 else f[::-1])
        cen=fs[-3*(len(p)-1):]; ori=np.cross(vs[cen[1][1]]-vs[cen[1][0]],vs[cen[1][2]]-vs[cen[1][0]])@n[0]
    me=D.meshes.new('alca'); me.from_pydata([tuple(v) for v in vs],[],fs); u=me.uv_layers.new(name='UVMap').data
    for lp in me.loops: u[lp.index].uv=uv[lp.vertex_index]
    al=D.objects.new('alca',me); C.scene.collection.objects.link(al); al.data.materials.append(D.materials.new('q_alca')); act(al); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    nm=np.array([p.normal[:] for p in me.polygons]); ce=np.array([p.center[:] for p in me.polygons])-np.array([0,yc,1.2]); 
    if (nm*ce).sum()<0: me.flip_normals()
    for p in me.polygons: p.use_smooth=True
    # pesos da camisa no ponto mais perto
    pesa(al)
    for o in(mo,al,ct): o.parent=rg; m=o.modifiers.new('Rig','ARMATURE'); m.object=rg
    # prova: frente, lado, costas
    s=C.scene; s.render.engine='BLENDER_WORKBENCH'; s.display.shading.light='STUDIO'; s.display.shading.color_type='OBJECT'; s.render.resolution_x=420; s.render.resolution_y=560
    for o in D.objects: o.color={'mochila':(.45,.3,.2,1),'alca':(.8,.4,.1,1),'colete':(.3,.4,.25,1),'camisa':(.4,.5,.6,1),'calca':(.6,.55,.4,1)}.get(o.name,(.8,.65,.55,1))
    for k,(az,z) in enumerate(((-90,.1),(-150,.15),(180,.1),(90,.1),(35,.25))):
        c=D.objects.new('cam',D.cameras.new('cam')); s.collection.objects.link(c); d=Vector((math.cos(math.radians(az)),math.sin(math.radians(az)),z)).normalized(); c.location=Vector((0,0,1.25))+d*2.; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.camera=c; s.render.filepath=f'{R}/shots/prova_{k}.png'; bpy.ops.render.render(write_still=True); D.objects.remove(c)
    
    for im in [i for i in D.images if i not in ims]: D.images.remove(im)
    rg.data.pose_position='POSE'; print('OK mochila',nt(mo),'alca',nt(al))
    if 'pecas' in E: # só as peças + esqueleto, sem animação: entram no corpo em tempo de jogo
        for o in list(D.objects):
            if o.type=='MESH' and o.name not in('mochila','alca','colete'): D.objects.remove(o)
        rg.animation_data_clear(); [D.actions.remove(x) for x in list(D.actions)]
        bpy.ops.export_scene.gltf(filepath=R+'/game/a/char/pecas.glb',export_image_format='NONE',export_tangents=True,export_animations=False); print('OK pecas',os.path.getsize(R+'/game/a/char/pecas.glb')//1024,'KB')
    if 'grava' in E: bpy.ops.export_scene.gltf(filepath=R+'/game/a/char/quantum.glb',export_image_format='NONE',export_tangents=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_frame_range=False,export_force_sampling=False,export_optimize_animation_size=False); print('OK glb',os.path.getsize(R+'/game/a/char/quantum.glb')//1024,'KB')
