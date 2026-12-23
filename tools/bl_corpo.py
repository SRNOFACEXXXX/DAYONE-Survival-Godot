"""Sobrevivente próprio e modular. Base humana CC0 (MakeHuman hm08) com rosto autoral; roupa simulada em tecido aqui.
blender -b -P bl_corpo.py -- malha [prev]  -> src_assets/corpo.blend, a/tex/{pele,camiseta,calca,tenis,olho,...}_a/_n.png"""
import bpy,bmesh,sys,os,math,json,gzip,numpy as np
from mathutils import Vector,Matrix
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); MP=R+'/src_assets/dl/mpfb/data/'; MHA=R+'/src_assets/dl/mh/'; X=R+'/game/a/tex/'; D=bpy.data; C=bpy.context
srgb=lambda x:np.where(x<.0031308,x*12.92,1.055*np.clip(x,1e-6,1)**(1/2.4)-.055); lin=lambda x:np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def base():
    V=[];UV=[];F={};g=None
    for l in open(MP+'3dobjs/base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v': V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt': UV.append([float(x) for x in p[1:3]])
        elif p[0]=='g': g=p[1]
        elif p[0]=='f': F.setdefault(g,[]).append([tuple(int(k)-1 for k in x.split('/')[:2]) for x in p[1:]])
    V=np.array(V)
    def T(n,w):
        for l in gzip.open(MP+'targets/'+n+'.target.gz','rt'):
            p=l.split()
            if len(p)==4 and p[0][0]!='#': V[int(p[0])]+=np.array([float(x) for x in p[1:]])*w
    m='macrodetails/universal-male-'
    for a,wa in(('young',.62),('old',.38)):
        for mu,wm in(('averagemuscle',.55),('maxmuscle',.45)):
            for we,ww in(('averageweight',.62),('minweight',.38)): T(f'{m}{a}-{mu}-{we}',wa*wm*ww)
        for r,wr in(('caucasian',.38),('african',.36),('asian',.26)): T(f'macrodetails/{r}-male-{a}',wa*wr)
    for n,w in(('nose/nose-hump-incr',.75),('nose/nose-point-down',.35),('nose/nose-nostrils-width-incr',.25),('chin/chin-prominent-incr',.25),('chin/chin-width-incr',.35),('cheek/l-cheek-bones-incr',.7),('cheek/r-cheek-bones-incr',.7),('cheek/l-cheek-volume-decr',.55),('cheek/r-cheek-volume-decr',.55),('eyebrows/eyebrows-trans-down',.35),('eyebrows/eyebrows-angle-down',.25),('head/head-rectangular',.45),('head/head-fat-decr',.35),('asym/asym-brown-1-l',.45),('asym/asym-cheek-1-r',.35),('asym/asym-jaw-1-l',.30)):
        T(n,w) if os.path.exists(MP+'targets/'+n+'.target.gz') else print('falta',n)
    for f in os.listdir(MP+'targets/asym'):
        if f.startswith('asym-nose-1-l'): T('asym/'+f[:-10],.55)
    lo=V[[v for q in F['body'] for v,_ in q]][:,1].min(); V[:,1]-=lo; V*=.1; H=V[[v for q in F['body'] for v,_ in q]][:,1].max(); V*=1.79/H
    return np.stack([V[:,0],-V[:,2],V[:,1]],1),np.array(UV),F
def joints(V,F):
    J={k:V[np.unique([v for q in f for v,_ in q])].mean(0) for k,f in F.items() if k.startswith('joint-')}; return J
def mesh(n,V,F,UV=None,mat=None):
    vi=np.unique([v for q in F for v,_ in q]); m=-np.ones(len(V),int); m[vi]=np.arange(len(vi)); me=D.meshes.new(n); me.from_pydata(V[vi].tolist(),[],[[int(m[v]) for v,_ in q] for q in F]); u=me.uv_layers.new(name='UVMap')
    if UV is not None: u.data.foreach_set('uv',np.array([UV[t] for q in F for _,t in q],np.float32).ravel())
    for p in me.polygons: p.use_smooth=True
    o=D.objects.new(n,me); C.scene.collection.objects.link(o); me.materials.append(D.materials.get(mat or n) or D.materials.new(mat or n)); return o,vi
def weights(o,vi):
    W=json.load(open(MP+'rigs/standard/weights.game_engine.json'))['weights']; m={int(v):i for i,v in enumerate(vi)}
    for b,l in W.items():
        g=o.vertex_groups.new(name=b)
        for v,w in l:
            if v in m and w>.002: g.add([m[v]],w,'REPLACE')
def rig(V,F,J):
    B=json.load(open(MP+'rigs/standard/rig.game_engine.json')); a=D.armatures.new('Rig'); o=D.objects.new('Rig',a); C.scene.collection.objects.link(o); C.view_layer.objects.active=o; bpy.ops.object.mode_set(mode='EDIT')
    def pt(s): return J[s['cube_name']] if s['strategy']=='CUBE' else V[s['vertex_indices']].mean(0) if s['strategy']=='MEAN' else V[s['vertex_index']]
    for n,b in B.items(): e=a.edit_bones.new(n); e.head=Vector(pt(b['head'])); e.tail=Vector(pt(b['tail'])); e.roll=b['roll']
    for n,b in B.items():
        if b['parent']: a.edit_bones[n].parent=a.edit_bones[b['parent']]
    bpy.ops.object.mode_set(mode='OBJECT'); return o
def skin(o,rg): m=o.modifiers.new('Armature','ARMATURE'); m.object=rg; o.parent=rg
def dup(o,n): q=o.copy(); q.data=o.data.copy(); q.name=n; q.data.name=n; C.scene.collection.objects.link(q); return q
def ap(o):
    dg=C.evaluated_depsgraph_get(); me=D.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); o.modifiers.clear(); o.data=me
def cloth(o,body,frames,pin=None,size=.0,stiff=8.,mass=.25):
    """simula o caimento sobre o corpo parado"""
    if not body.modifiers.get('col'): c=body.modifiers.new('col','COLLISION'); body.collision.thickness_outer=.0035; body.collision.cloth_friction=22.
    m=o.modifiers.new('cl','CLOTH'); s=m.settings; s.quality=7; s.mass=mass; s.tension_stiffness=stiff*3; s.compression_stiffness=stiff*2; s.shear_stiffness=stiff*.6; s.bending_stiffness=.35; s.air_damping=2.; s.shrink_min=-size
    if pin: s.vertex_group_mass=pin
    m.collision_settings.distance_min=.0035; m.collision_settings.use_self_collision=False; m.point_cache.frame_start=1; m.point_cache.frame_end=frames
    for f in range(1,frames+1): C.scene.frame_set(f)
    ap(o); C.scene.frame_set(1)
def offset(o,fn):
    me=o.data; n=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('normal',n); v=np.empty_like(n); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); n=n.reshape(-1,3); d=fn(v); me.vertices.foreach_set('co',(v+n*np.asarray(d)[:,None]).ravel().astype(np.float32)); me.update()
def posmap(o,S,what='Position'):
    """mapa de posição/normal do objeto em UV"""
    m=o.data.materials[0]; m.use_nodes=True; t=m.node_tree; t.nodes.clear(); out=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); g=t.nodes.new('ShaderNodeNewGeometry'); a=t.nodes.new('ShaderNodeVectorMath'); a.operation='ADD'; a.inputs[1].default_value=(2,2,2)
    if what=='AO': ao=t.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples=8; ao.inputs['Distance'].default_value=.05; t.links.new(ao.outputs['Color'],e.inputs[0])
    else: t.links.new(g.outputs[what],a.inputs[0]); t.links.new(a.outputs[0],e.inputs[0])
    t.links.new(e.outputs[0],out.inputs[0]); im=D.images.new('pm',S,S,float_buffer=True,alpha=False); im.colorspace_settings.name='Non-Color'; nd=t.nodes.new('ShaderNodeTexImage'); nd.image=im; t.nodes.active=nd
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C.view_layer.objects.active=o; C.scene.render.engine='CYCLES'; C.scene.cycles.samples=1 if what!='AO' else 12; C.scene.render.bake.margin=0 if what!='AO' else 4; C.scene.render.bake.use_selected_to_active=False; C.scene.render.bake.use_clear=True
    bpy.ops.object.bake(type='EMIT'); a=np.empty(S*S*4,np.float32); im.pixels.foreach_get(a); D.images.remove(im); a=a.reshape(S,S,4)[...,:3]
    return a if what=='AO' else np.where(a.sum(2,keepdims=True)>.5,a-2,np.nan)
def nbake(lo,hi,S):
    m=lo.data.materials[0]; m.use_nodes=True; t=m.node_tree; t.nodes.clear(); out=t.nodes.new('ShaderNodeOutputMaterial'); b=t.nodes.new('ShaderNodeBsdfDiffuse'); t.links.new(b.outputs[0],out.inputs[0]); im=D.images.new('nb',S,S,float_buffer=True,alpha=False); im.colorspace_settings.name='Non-Color'; nd=t.nodes.new('ShaderNodeTexImage'); nd.image=im; t.nodes.active=nd
    bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); lo.select_set(True); C.view_layer.objects.active=lo; r=C.scene.render.bake; r.use_selected_to_active=True; r.cage_extrusion=.012; r.max_ray_distance=.03; r.margin=6; C.scene.cycles.samples=2; bpy.ops.object.bake(type='NORMAL'); r.use_selected_to_active=False; a=np.empty(S*S*4,np.float32); im.pixels.foreach_get(a); D.images.remove(im); return a.reshape(S,S,4)[...,:3].copy()
def noise3(P,sc,seed,octv=4):
    """ruído de valor 3D vetorizado"""
    o=0;a=1;tot=0; r=np.random.default_rng(seed)
    for k in range(octv):
        L=r.random((32,32,32)).astype(np.float32); q=np.nan_to_num(P)*sc*2**k+50; i=np.floor(q).astype(int); f=q-i; f=f*f*(3-2*f); s=0
        for dx in(0,1):
            for dy in(0,1):
                for dz in(0,1): s=s+L[(i[...,0]+dx)%32,(i[...,1]+dy)%32,(i[...,2]+dz)%32]*np.where(dx,f[...,0],1-f[...,0])*np.where(dy,f[...,1],1-f[...,1])*np.where(dz,f[...,2],1-f[...,2])
        o=o+s*a; tot+=a; a*=.5
    return o/tot
def bump(h,k):
    gy,gx=np.gradient(h); n=np.stack([-gx*k,-gy*k,np.ones_like(h)],2); return n/np.linalg.norm(n,axis=2,keepdims=True)
def nadd(a,b): n=np.stack([a[...,0]+b[...,0],a[...,1]+b[...,1],a[...,2]*b[...,2]],2); return n/np.linalg.norm(n,axis=2,keepdims=True)
def bleed(a,k=10):
    a=a.copy()
    for _ in range(k):
        m=np.isnan(a[...,0]); 
        if not m.any(): break
        s=np.zeros_like(a); c=np.zeros(m.shape)
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0)): q=np.roll(a,(dy,dx),(0,1)); ok=~np.isnan(q[...,0]); s[ok]+=q[ok]; c[ok]+=1
        k_=m&(c>0); a[k_]=s[k_]/c[k_][:,None]
    return np.nan_to_num(a,nan=float(np.nanmean(a)))
def sv(a,f):
    i=D.images.new('o',a.shape[1],a.shape[0],alpha=True); i.colorspace_settings.name='Non-Color'; i.alpha_mode='CHANNEL_PACKED'; i.pixels.foreach_set(np.clip(a,0,1).astype(np.float32).ravel()); i.filepath_raw=X+f; i.file_format='PNG'; i.save(); D.images.remove(i)
def out(n,c,nr,ro,al=None,met=None):
    S=c.shape[0]; A=np.ones((S,S,4)); A[...,:3]=c; A[...,3]=1 if al is None else al; sv(A,n+'_a.png'); N=np.zeros((S,S,4)); N[...,3]=nr[...,0]*.5+.5; N[...,1]=nr[...,1]*.5+.5; N[...,0]=ro; N[...,2]=0 if met is None else met; sv(N,n+'_n.png')
def img(p,S):
    i=D.images.load(p); i.colorspace_settings.name='Non-Color'; i.scale(S,S); a=np.empty(S*S*4,np.float32); i.pixels.foreach_get(a); D.images.remove(i); return a.reshape(S,S,4)
def text(s,w,h,sz):
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im); f=ImageFont.truetype(R+'/game/a/font/BarlowCondensed-Bold.ttf',sz)
    for k,l in enumerate(s): b=d.textbbox((0,0),l,font=f); d.text(((w-b[2])/2,k*sz*.92),l,font=f,fill=255)
    return np.asarray(im,float)/255
def unwrap(o,ang=1.15):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C.view_layer.objects.active=o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=ang,island_margin=.006); bpy.ops.object.mode_set(mode='OBJECT')
def seg(P,a,b): # parâmetro e distância a um segmento
    a,b=np.asarray(a),np.asarray(b); d=b-a; t=((P-a)@d)/(d@d); return t,np.linalg.norm(P-(a+np.clip(t,0,1)[...,None]*d),axis=-1)
def sub(o,F_): # apaga vértices onde F_(co) falso
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if not F_(np.array(f.calc_center_median()))],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free()
def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True); C.scene.gravity=(0,0,-9.8); V,UV,F=base(); J=joints(V,F); rg=rig(V,F,J)
    j=lambda n:J['joint-'+n]; eyeL,eyeR=[V[np.unique([v for q in F[f'helper-{s}-eye'] for v,_ in q])].mean(0) for s in 'lr']
    corpo,vb=mesh('corpo',V,F['body'],UV,'pele'); weights(corpo,vb); jx=dict(eyeL=eyeL.tolist(),eyeR=eyeR.tolist(),**{k[6:]:v.tolist() for k,v in J.items()}); json.dump(jx,open(R+'/src_assets/corpo_j.json','w'))
    sh,el,ha=j('l-shoulder'),j('l-elbow'),j('l-hand'); M_=lambda P:np.abs(P*[1,0,0])+P*[0,1,1]
    armt=lambda c:seg(np.array([[abs(c[0]),c[1],c[2]]]),sh,el)[0][0]; pel=j('pelvis')[2]; neck=j('neck')[2]
    inarm=lambda c:abs(c[0])>abs(sh[0])*.98 and c[2]>pel-.35 and abs(c[0])>.14 and seg(np.array([[abs(c[0]),c[1],c[2]]]),sh,ha)[1][0]<.13 and armt(c)>0
    # ---- roupa: malha-base das calças/camisa vem da casca lisa do corpo
    tg=F['helper-tights']
    ctr=lambda q:V[[v for v,_ in q]].mean(0)
    cam,vi=mesh('camiseta',V,[q for q in tg if (inarm(ctr(q)) and armt(ctr(q))<.66) or (not inarm(ctr(q)) and ctr(q)[2]>pel-.075 and (abs(ctr(q)[0])<abs(sh[0])*1.05 or ctr(q)[2]>sh[2]-.12))]); weights(cam,vi)
    offset(cam,lambda v:.010+.012*ss(neck-.10,pel+.10,v[:,2])+.014*ss(abs(sh[0]),abs(el[0]),np.abs(v[:,0])))
    m=cam.modifiers.new('s','SUBSURF'); m.levels=2; ap(cam); g=cam.vertex_groups.new(name='pin'); [g.add([v.index],float(ss(neck-.075,neck-.035,v.co.z)),'REPLACE') for v in cam.data.vertices if v.co.z>neck-.075 and abs(v.co.x)<.12]; cloth(cam,corpo,34,'pin',size=.03,stiff=5.,mass=.18); cam.vertex_groups.remove(cam.vertex_groups['pin'])
    cal,vi=mesh('calca',V,[q for q in tg if ctr(q)[2]<pel+.075 and not inarm(ctr(q)) and ctr(q)[2]>j('l-ankle')[2]+.050]); weights(cal,vi)
    kn=j('l-knee')[2]; offset(cal,lambda v:.007+.016*ss(pel-.05,pel-.25,v[:,2])+.013*ss(kn+.05,.12,v[:,2]))
    m=cal.modifiers.new('s','SUBSURF'); m.levels=2; ap(cal); g=cal.vertex_groups.new(name='pin'); [g.add([v.index],1.,'REPLACE') for v in cal.data.vertices if v.co.z>pel+.045]; cloth(cal,corpo,34,'pin',size=.045,stiff=9.,mass=.35); cal.vertex_groups.remove(cal.vertex_groups['pin'])
    # ---- tênis de lona: casca do pé + sola + biqueira + cadarço
    ank=j('l-ankle'); ten,vi=mesh('tenis',V,[q for q in tg if ctr(q)[2]<ank[2]+.048]); weights(ten,vi); offset(ten,lambda v:.0065+.004*ss(.09,.0,v[:,2])); m=ten.modifiers.new('s','SUBSURF'); m.levels=1; ap(ten)
    P=np.array([v.co[:] for v in ten.data.vertices]); z0=.022; P[:,2]=np.maximum(P[:,2],z0+.001); ten.data.vertices.foreach_set('co',P.ravel().astype(np.float32)); ten.data.update()
    from mathutils import geometry
    for s in(-1,1):
        q=P[(P[:,0]*s>0)&(P[:,2]<.075)][:,:2]; h=geometry.convex_hull_2d([Vector(p) for p in q]); h=np.array([q[i] for i in h]); d=np.r_[0,np.cumsum(np.linalg.norm(np.roll(h,-1,0)-h,axis=1))]; hh=np.vstack([h,h[:1]]); t=np.linspace(0,d[-1],41)[:-1]; h=np.stack([np.interp(t,d,hh[:,k]) for k in(0,1)],1); 
        for _ in range(2): h=(np.roll(h,1,0)+2*h+np.roll(h,-1,0))/4
        ax_=(h[:,1]-h[:,1].min())/np.ptp(h[:,1]); w_=1-.10*np.exp(-((ax_-.55)/.16)**2); cx=h[:,0].mean(); h[:,0]=cx+(h[:,0]-cx)*w_; c=h.mean(0); bm=bmesh.new(); L=[]
        for z,k in((.0,.985),(.004,1.02),(.024,1.03),(.030,1.0),(.031,.93)): L.append([bm.verts.new((*(c+(p-c)*k),z+(.012*ss(.82,1.,1-a) if z<.02 else .004*ss(.8,1.,1-a)))) for p,a in zip(h,ax_)])
        for a,b in zip(L,L[1:]):
            for i in range(40): bm.faces.new((a[i],a[(i+1)%40],b[(i+1)%40],b[i]))
        bm.faces.new(L[0][::-1]); bm.faces.new(L[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=D.meshes.new('sola'); bm.to_mesh(me); bm.free(); [setattr(p,'use_smooth',True) for p in me.polygons]; me.materials.append(ten.data.materials[0]); o=D.objects.new('sola',me); C.scene.collection.objects.link(o); sd='l' if s>0 else 'r'; f=o.vertex_groups.new(name='foot_'+sd); b_=o.vertex_groups.new(name='ball_'+sd); by=j(sd+'-foot-1')[1]
        for v in me.vertices: k=float(ss(by+.02,by-.02,v.co.y)); f.add([v.index],1-k,'REPLACE'); b_.add([v.index],k,'REPLACE')
        # cadarço em X sobre o peito do pé
        from mathutils.bvhtree import BVHTree
        bv=BVHTree.FromObject(ten,C.evaluated_depsgraph_get()); a_=j(sd+'-ankle'); yf=j(sd+'-foot-1')[1]; bm=bmesh.new(); 
        def pt(x,y): 
            r=bv.ray_cast(Vector((x,y,.30)),Vector((0,0,-1))); return r[0]+r[1]*.0028 if r[0] else None
        cxs=lambda y:a_[0]+(j(sd+'-foot-1')[0]-a_[0])*np.clip((a_[1]-y)/(a_[1]-yf),0,1.2)
        ys=np.linspace(a_[1]-.052,yf+.012,6); W_=.017
        lines=[[(cxs(y)-W_,y),(cxs(y),y-.0055),(cxs(y)+W_,y-.011)] for y in ys]+[[(cxs(y)+W_,y),(cxs(y),y-.0055),(cxs(y)-W_,y-.011)] for y in ys]
        for l in lines:
            pp=[pt(*q) for q in l]
            if any(p is None for p in pp): continue
            r0=None
            for k,p in enumerate(pp):
                t=(pp[min(k+1,2)]-pp[max(k-1,0)]).normalized(); sd_=t.cross(Vector((0,0,1))).normalized(); r1=[bm.verts.new(p+sd_*.0024*math.cos(u)+Vector((0,0,1))*.0012*math.sin(u)) for u in(0,1.57,3.14,4.71)]
                if r0: [bm.faces.new((r0[i],r0[(i+1)%4],r1[(i+1)%4],r1[i])) for i in range(4)]
                r0=r1
        me=D.meshes.new('cad'); bm.to_mesh(me); bm.free(); me.materials.append(ten.data.materials[0]); o2=D.objects.new('cad',me); C.scene.collection.objects.link(o2); o2.vertex_groups.new(name='foot_'+sd).add(range(len(me.vertices)),1.,'REPLACE')
        bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in(o,o2,ten)]; C.view_layer.objects.active=ten; bpy.ops.object.join()
    # ---- cordão com apito de salva-vidas e fita do Bonfim no pulso esquerdo
    from mathutils.bvhtree import BVHTree
    bvc=BVHTree.FromObject(cam,C.evaluated_depsgraph_get()); bvb=BVHTree.FromObject(corpo,C.evaluated_depsgraph_get()); ad,_=mesh('adereco',V,F['joint-ground'][:1]); bm=bmesh.new()
    def ring(pp,r,flat=1.,close=False,n=6,up=None):
        r0=None; first=None; N=len(pp)
        for k,p in enumerate(pp):
            t=(pp[(k+1)%N if close else min(k+1,N-1)]-pp[(k-1)%N if close else max(k-1,0)]).normalized(); u=(up(p) if up else Vector((0,0,1))); s_=t.cross(u).normalized(); u=s_.cross(t); r1=[bm.verts.new(p+s_*r*math.cos(a)+u*r*flat*math.sin(a)) for a in [i/n*2*math.pi for i in range(n)]]
            if r0: [bm.faces.new((r0[i],r0[(i+1)%n],r1[(i+1)%n],r1[i])) for i in range(n)]
            else: first=r1
            r0=r1
        if close: [bm.faces.new((r0[i],r0[(i+1)%n],first[(i+1)%n],first[i])) for i in range(n)]
    nk=j('neck'); pp=[]; zc=nk[2]-.150
    for k in range(29):
        a=k/28*2*math.pi; x=.062*math.sin(a)*(1.0); f_=(1+math.cos(a))/2; z=nk[2]+.030-(nk[2]+.030-zc)*f_**1.7; d=Vector((x*2.2,-1. if f_>.35 else (1. if f_<.12 else -.2 if f_>.2 else .3),0)) ; o_=Vector((x,nk[1],z)); best=None
        d=Vector((math.sin(a),-math.cos(a),0)); hit=bvc.ray_cast(o_+d*.4,-d,.4); hb=bvb.ray_cast(o_+d*.4,-d,.4); hs=[h_ for h_ in(hit,hb) if h_[0]]; best=max(hs,key=lambda h_:(h_[0]-o_).dot(d)) if hs else None; pp.append((best[0]+d*.0035) if best else o_+d*.07)
    ring(pp[:-1],.0016,close=True,n=5); w=pp[0]; n0=len(bm.verts)
    ring([w+Vector((x,-.007,-.016)) for x in(-.008,-.0079,.0079,.008)],.0088,n=12,up=lambda p:Vector((0,1,0))); ring([w+Vector((.004,-.007,-.0085)),w+Vector((.004,-.022,-.0085)),w+Vector((.004,-.031,-.0095))],.0052,.6,n=8); ring([w+Vector((0,0,0)),w+Vector((0,-.004,-.008))],.0018,n=5)
    wr=np.array(ha)*.90+np.array(el)*.10; ax=(np.array(ha)-np.array(el)); ax/=np.linalg.norm(ax); e1=np.cross(ax,[0,1,0]); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1); nw=len(bm.verts)
    for off in(0,.0065):
        pp=[]
        for k in range(20): a=k/20*2*math.pi; d=Vector(e1*math.cos(a)+e2*math.sin(a)); o_=Vector(wr+ax*(off-.0+.003*math.sin(a+off*400))); h_=bvb.ray_cast(o_+d*.08,-d,.09); pp.append((h_[0] if h_[0] else o_+d*.028)+d*.0012)
        ring(pp,.0034,.25,True,4,up=lambda p:(p-Vector(wr)).normalized())
    kd=Vector(e1*math.cos(4.4)+e2*math.sin(4.4)); h_=bvb.ray_cast(Vector(wr)+kd*.08,-kd,.09); kp=(h_[0] if h_[0] else Vector(wr)+kd*.03)+kd*.003; ring([kp-Vector(ax)*.004,kp,kp+Vector(ax)*.004],.0032,n=6)
    for q_ in(-1,1): ring([kp,kp+kd*.007+Vector((q_*.004,0,-.012)),kp+kd*.006+Vector((q_*.009,.003,-.034)),kp+kd*.004+Vector((q_*.010,.004,-.052))],.0032,.22,n=4,up=lambda p:kd)
    bm.verts.ensure_lookup_table(); ids=(n0,nw,len(bm.verts)); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ad.data); bm.free(); [setattr(p,'use_smooth',True) for p in ad.data.polygons]; ad.vertex_groups.clear()
    for a_,b_,n in((0,ids[0],'spine_03'),(ids[0],ids[1],'spine_03'),(ids[1],ids[2],'lowerarm_l')): ad.vertex_groups.new(name=n) if n not in ad.vertex_groups else 0; ad.vertex_groups[n].add(range(a_,b_),1.,'REPLACE')
    tag=ad.data.attributes.new('tag','INT','POINT'); tag.data.foreach_set('value',np.concatenate([np.zeros(ids[0],int),np.ones(ids[1]-ids[0],int),np.full(ids[2]-ids[1],2)]))
    bpy.ops.wm.save_as_mainfile(filepath=R+'/src_assets/corpo_1.blend'); print('OK malha corpo',tris(corpo),'camiseta',tris(cam),'calca',tris(cal),'tenis',tris(ten),'adereco',tris(ad))
def prev(objs,name,cams):
    sc=C.scene; w=D.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.46,.52,1); l=D.objects.new('s',D.lights.new('s','SUN')); l.data.energy=3.2; l.data.angle=.15; l.rotation_euler=(.85,.1,-.75); sc.collection.objects.link(l); c=D.objects.new('c',D.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Standard'
    for i,(p,t,le,rx,ry) in enumerate(cams): c.location=p; c.data.lens=le; c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x=rx; sc.render.resolution_y=ry; sc.render.filepath=f'{R}/shots/{name}{i}.png'; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]
    if 'malha' in a:
        build()
        for n,c in(('pele',(.45,.28,.19)),('camiseta',(.5,.08,.05)),('calca',(.10,.13,.17)),('tenis',(.3,.3,.27)),('adereco',(.8,.6,.1))): m=D.materials[n]; m.use_nodes=True; next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(*c,1)
        prev(None,'cp',[((.9,-3.3,1.2),(0,0,.92),50,600,900),((-1.2,2.9,1.3),(0,0,.95),50,600,900),((.18,-.85,1.68),(0,0,1.64),60,600,900),((.55,-.75,.45),(.1,-.05,.05),50,600,450)])
