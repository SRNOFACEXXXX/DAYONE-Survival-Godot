"""Raio-x de modelos baixados: objetos, triângulos, medidas, materiais e tamanho das texturas + 1 foto. -- pasta..."""
import bpy,sys,os,glob,numpy as np,math
from mathutils import Vector
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); D=bpy.data
for n in sys.argv[sys.argv.index('--')+1:]:
    f=glob.glob(f'{R}/src_assets/dl/fab/{n}/**/*.glb',recursive=True)[0]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); bpy.context.view_layer.update(); M=[o for o in D.objects if o.type=='MESH']
    P=np.concatenate([np.array([o.matrix_world@v.co for v in o.data.vertices]) for o in M]); a,b=P.min(0),P.max(0); print('##',n,'medidas',(b-a).round(2),'objs',len(M),'tri',sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in M))
    for o in sorted(M,key=lambda o:-len(o.data.polygons))[:14]:
        q=np.array([o.matrix_world@v.co for v in o.data.vertices]); print('  ob',o.name[:32],sum(len(p.vertices)-2 for p in o.data.polygons),(q.max(0)-q.min(0)).round(1),[m.name[:26] for m in o.data.materials if m][:4])
    for m in D.materials: print('  mat',m.name[:44],m.users,[(x.image.name[:18],tuple(x.image.size)) for x in (m.node_tree.nodes if m.node_tree else []) if x.type=='TEX_IMAGE' and x.image][:4])
    s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; s.display.shading.light='STUDIO'; s.display.shading.color_type='TEXTURE'; s.render.resolution_x=640; s.render.resolution_y=420; s.render.film_transparent=False; c=(a+b)/2; r=np.linalg.norm(b-a)
    for k,az in enumerate((-60,30,120,210)):
        cam=D.objects.new('c',D.cameras.new('c')); s.collection.objects.link(cam); d=Vector((math.cos(math.radians(az)),math.sin(math.radians(az)),.12)).normalized(); cam.location=Vector(c)+d*r*.8; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cam.data.clip_end=1e5; cam.data.clip_start=r*.01; s.camera=cam; s.render.filepath=os.path.abspath(f'{R}/shots/rx_{n}_{k}.png'); bpy.ops.render.render(write_still=True)
