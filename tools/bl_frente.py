"""Fachadas em escala (ortográfica, 60 px/m) para achar portas e janelas. -- nome... -> shots/frente/<nome>_<lado>.png"""
import bpy,sys,os,math,glob
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=bpy.data; C=bpy.context
TX={}
for r,_,fs in os.walk(R+'/game/a'):
    for f in fs:
        if f.endswith('_a.png'): TX[f[:-6]]=os.path.join(r,f)
os.makedirs(R+'/shots/frente',exist_ok=True)
for n in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{R}/game/a/props/{n}.glb'); S=C.scene
    for m in D.materials:
        m.use_nodes=True; T=m.node_tree; b=next((x for x in T.nodes if x.type=='BSDF_PRINCIPLED'),None); p=TX.get(m.name) or TX.get(m.name.split('.')[0])
        if b and p: i=T.nodes.new('ShaderNodeTexImage'); i.image=D.images.load(p,check_existing=True); T.links.new(i.outputs[0],b.inputs['Base Color']); T.nodes.active=i
        print('MAT',n,m.name,bool(p))
    P=[o.matrix_world@v.co for o in D.objects if o.type=='MESH' for v in o.data.vertices]; lo=[min(p[k] for p in P) for k in range(3)]; hi=[max(p[k] for p in P) for k in range(3)]
    S.render.engine='BLENDER_WORKBENCH'; S.display.shading.light='FLAT'; S.display.shading.color_type='TEXTURE'; S.view_settings.view_transform='Standard'
    cam=D.objects.new('c',D.cameras.new('c')); C.collection.objects.link(cam); S.camera=cam; cam.data.type='ORTHO'
    W=max(hi[0]-lo[0],hi[1]-lo[1])+1; H=min(hi[2],7)+.5; S.render.resolution_x=int(W*60); S.render.resolution_y=int(H*60); cam.data.ortho_scale=max(W,H)
    for lado,a in(('frente',0),('dir',90),('fundo',180),('esq',270)):
        r=math.radians(a); d=(math.sin(r),-math.cos(r)); cx=(lo[0]+hi[0])/2; cy=(lo[1]+hi[1])/2; cam.location=(cx+d[0]*60,cy+d[1]*60,H/2-.25); cam.rotation_euler=(math.pi/2,0,r); cam.data.clip_end=200; S.render.filepath=f'{R}/shots/frente/{n}_{lado}.png'; bpy.ops.render.render(write_still=True)
    print('DIM',n,[round(x,2) for x in lo+hi],'cx',round(cx,2),'cy',round(cy,2))
