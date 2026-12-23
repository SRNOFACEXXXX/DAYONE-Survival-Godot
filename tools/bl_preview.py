"""Prévia: -- saida.png estilo:andares:semente ...  Renderiza prédios com luz de sol."""
import bpy,sys,os,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import houses; from bl_tiles import setup_mats,to_obj
a=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; mats=setup_mats(); X=0
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
for q in a[1:]:
    st,fl,sd=q.split(':'); b=dict(id=int(sd),w={'igreja':13,'galpao':24}.get(st,10),d={'igreja':26,'galpao':20}.get(st,10),style=st,fl=int(fl),seed=int(sd)); m=houses.build(b); o=to_obj(m,mats); X+=b['w']/2+1.5; o.location.x=X; X+=b['w']/2+(4.5 if st=='igreja' else 1.5); print('OK',q,len(m.q)*2,'tris',len(m.ch),'cartas area',round(sum(x*y for x,y in m.ch)))
bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,-.35)); 
s=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); s.data.energy=4; s.data.angle=.01; s.data.color=(1,.85,.65); s.rotation_euler=(math.radians(58),0,math.radians(-38)); sc.collection.objects.link(s); sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.42,.52,.65,1)
cam.location=(X*.42,-X*.62-5,4.2+X*.05); from mathutils import Vector; cam.rotation_euler=(Vector((X*.5,0,2.8+X*.03))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=26
sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; sc.render.resolution_x=1200; sc.render.resolution_y=620; sc.view_settings.view_transform='AgX'; sc.render.filepath=a[0]; bpy.ops.render.render(write_still=True)
