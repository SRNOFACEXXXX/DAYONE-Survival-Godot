"""Assa luz: -- <town|terrain|small> [spp]. Saída src_assets/lm_<alvo>.npy  (R sol, G céu, B rebote do sol)"""
import bpy,sys,os,math,json,time,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_props import R,X
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; WHAT=a[0]; SPP=int(a[1]) if len(a)>1 else 32
SUN=Vector((-.78,-.43,.455)).normalized() # direção ATÉ o sol, eixos Blender (oeste-sudoeste, 27°)
W=json.load(open(R+'/game/w/world.json')); TW=json.load(open(R+'/game/w/town.json')); D=bpy.data; t0=time.time()
bpy.ops.wm.open_mainfile(filepath=R+'/src_assets/town.blend'); sc=bpy.context.scene; town=D.objects['TOWN']; D=bpy.data
def grey(m,c=.55,alpha=None):
    m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); b=t.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value=(c,c,c,1); 
    if alpha:
        i=t.nodes.new('ShaderNodeTexImage'); i.image=D.images.load(alpha,check_existing=True); mx=t.nodes.new('ShaderNodeMixShader'); tr=t.nodes.new('ShaderNodeBsdfTransparent'); t.links.new(i.outputs[1],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(b.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0])
    elif c==0: tr=t.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.75,.75,.75,1); t.links.new(tr.outputs[0],o.inputs[0])
    else: t.links.new(b.outputs[0],o.inputs[0])
for m in D.materials: grey(m,0 if m.name=='glass' else .62 if m.name.startswith('plaster') else .3)
if WHAT=='small':
    from mathutils.bvhtree import BVHTree
    me=town.data; me.calc_loop_triangles(); keep=[tuple(t.vertices) for t in me.loop_triangles if me.materials[t.material_index].name!='glass']; bv=BVHTree.FromPolygons([v.co[:] for v in me.vertices],keep); P=np.load(R+'/src_assets/small_px.npy'); n=len(P); N=int(os.environ.get('PARTS','1')); k=int(os.environ.get('PART','0')); P=P[k::N]; rng=np.random.default_rng(1); out=np.zeros((len(P),5),np.float32); S=12
    d0=rng.normal(size=(64,3)); d0/=np.linalg.norm(d0,axis=1,keepdims=True)
    for i,p in enumerate(P):
        nn=Vector(p[5:8]); o=Vector(p[2:5])+nn*.015; sd=nn.dot(SUN); s=0.
        if sd>0 and bv.ray_cast(o,SUN)[0] is None: s=sd
        g=0.
        for j in range(S):
            v=nn+Vector(d0[(i*7+j*5)%64]); v.normalize()
            if v.z<-.02: g+=.30
            elif bv.ray_cast(o,v,60)[0] is None: g+=1.
            else: g+=.22
        out[i]=(p[0],p[1],s,g/S,.12+.1*s)
    np.save(f'{R}/src_assets/lm_small_{k}.npy',out); print('OK small',k,len(P),round(time.time()-t0)); sys.exit()
# prédios trocados por modelos do Fab saem do ocluidor (só na luz do terreno; a cidade precisa das faces do atlas)
if WHAT=='terrain' and os.path.exists(R+'/src_assets/troca.json'):
    import bmesh
    TR=json.load(open(R+'/src_assets/troca.json')); me=town.data; k=len(me.polygons); c=np.empty(k*3,np.float32); me.polygons.foreach_get('center',c); c=c.reshape(-1,3); x_,z_=c[:,0],-c[:,1]; rm=np.zeros(k,bool)
    def ob(x,z,w,d,a): dx,dz=x_-x,z_-z; co,si=math.cos(a),math.sin(a); return np.maximum(np.abs(dx*co-dz*si)-w/2,np.abs(dx*si+dz*co)-d/2)
    for x,z,w,d,a,y,_ in TR[0]: e=ob(x,z,w,d,a); rm|=(e<.25)|((e<1.35)&(c[:,2]>y+.35))
    for x,z,w,d,a in TR[1]: rm&=~((ob(x,z,w,d,a)<.9))
    from delta import delta,livre,calcada
    v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); lv=livre(v[:,0],-v[:,1],TR[1],1.2); iw=[i for i,m in enumerate(me.materials) if m.name.split('.')[0]=='walk']; wv=np.array(sorted({q for p in me.polygons if p.material_index in iw for q in p.vertices}),int); yw=calcada(v[wv,0],-v[wv,1],v[wv,2]) if len(wv) else 0; v[lv,2]+=delta(v[lv,0],-v[lv,1]).astype('f4'); v[wv,2]=yw; me.vertices.foreach_set('co',v.ravel())
    bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i in np.nonzero(rm)[0]],context='FACES'); bm.to_mesh(me); bm.free(); print('OK tirou',int(rm.sum()),'faces')
# terreno
H=np.fromfile(R+'/game/w/height.bin','<f4').reshape(W['n'],W['n']); n=W['n']; g=np.linspace(-W['size']/2,W['size']/2,n); xx,zz=np.meshgrid(g,g); me=D.meshes.new('T'); me.vertices.add(n*n); me.vertices.foreach_set('co',np.stack([xx,-zz,H],2).astype(np.float32).ravel()); i=np.arange(n*n).reshape(n,n); f=np.stack([i[1:,:-1],i[1:,1:],i[:-1,1:],i[:-1,:-1]],2).reshape(-1,4); q=len(f); me.loops.add(q*4); me.loops.foreach_set('vertex_index',f.ravel().astype(np.int32)); me.polygons.add(q); me.polygons.foreach_set('loop_start',np.arange(0,q*4,4,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(q,4,np.int32)); uv=np.stack([xx/W['size']+.5,zz/W['size']+.5],2).reshape(-1,2)[f.ravel()]; me.uv_layers.new(name='LM').data.foreach_set('uv',uv.astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth',np.ones(q,bool)); me.update(calc_edges=True); T=D.objects.new('T',me); sc.collection.objects.link(T); m=D.materials.new('ter'); grey(m,.22); me.materials.append(m)
# ocluidores instanciados
lib={}
def inst(nm,path,p):
    if nm not in lib:
        old=set(D.objects); bpy.ops.import_scene.gltf(filepath=path); ob=[o for o in D.objects if o not in old]; me=[o for o in ob if o.type=='MESH'][0].data
        for mm in me.materials: al=f'{X}{mm.name.split(".")[0]}_a.png'; grey(mm,.3,al if 'leaf' in mm.name and os.path.exists(al) else None)
        [D.objects.remove(o) for o in ob]; lib[nm]=me
    o=D.objects.new(nm,lib[nm]); o.location=(p[1],-p[3],p[2]); o.rotation_euler=(p[6] if len(p)>6 else 0,0,p[4]); o.scale=(p[5],)*3; sc.collection.objects.link(o)
for p in W['trees']:
    f=f'{R}/game/a/veg/{p[0]}.glb'
    if os.path.exists(f): inst(p[0],f,p)
for p in W['props']+(TW['props'] if WHAT=='town' else []):
    f=f'{R}/game/a/props/{p[0]}.glb'
    if os.path.exists(f): inst(p[0],f,p)
O=town if WHAT=='town' else T; S=4096; img=D.images.new('bk',S,S,float_buffer=True,alpha=False)
for mm in O.data.materials: nd=mm.node_tree.nodes.new('ShaderNodeTexImage'); nd.image=img; mm.node_tree.nodes.active=nd
O.data.uv_layers.active=O.data.uv_layers['LM']; O.data.uv_layers['LM'].active_render=True
bpy.ops.object.select_all(action='DESELECT'); O.select_set(True); bpy.context.view_layer.objects.active=O
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.max_bounces=3; sc.cycles.diffuse_bounces=3; sc.cycles.transparent_max_bounces=24; sc.cycles.use_adaptive_sampling=False; sc.render.bake.margin=2; sc.render.bake.use_clear=True
l=D.objects.new('s',D.lights.new('s','SUN')); l.data.energy=math.pi; l.data.angle=.02; l.rotation_euler=(-SUN).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(l); w=D.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']
def bake(sun,sky,flt,spp):
    l.hide_render=not sun; bg.inputs[0].default_value=(sky,)*3+(1,); sc.cycles.samples=spp; bpy.ops.object.bake(type='DIFFUSE',pass_filter=flt); a=np.empty(S*S*4,np.float32); img.pixels.foreach_get(a); return a.reshape(S,S,4)[...,0].copy()
o=np.zeros((S,S,3),np.float32); part=os.environ.get('PASS','012')
if '0' in part: o[...,0]=bake(1,0,{'DIRECT'},max(4,SPP//6))
if '1' in part: o[...,1]=bake(0,1.,{'DIRECT','INDIRECT'},SPP)
if '2' in part: o[...,2]=bake(1,0,{'INDIRECT'},SPP)
np.save(f'{R}/src_assets/lm_{WHAT}_{part}.npy',o); print('OK bake',WHAT,part,round(time.time()-t0),'s média',o.mean((0,1)).round(3))
