# casa do pescador: reduz o escaneamento e tira 3 vistas em escala para decidir os cortes
import bpy,os,math,numpy as np
from mathutils import Vector,Matrix
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); D=bpy.data; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=R+'/src_assets/dl/fab/pescador/old_fishermans_house.glb')
M=[o for o in D.objects if o.type=='MESH']
for o in M: w=o.matrix_world.copy(); o.parent=None; o.matrix_world=w; m=o.modifiers.new('d','DECIMATE'); m.ratio=.12; 
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in M]; bpy.context.view_layer.objects.active=M[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); o=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
P=np.array([v.co for v in o.data.vertices]); print('RX',P.min(0),P.max(0),len(o.data.polygons))
# giro da casa: direção dominante das normais de parede
n=np.array([p.normal for p in o.data.polygons]); A=np.array([p.area for p in o.data.polygons]); c=np.array([p.center for p in o.data.polygons]); k=(abs(n[:,2])<.15)&(c[:,2]>P[:,2].min()+3); an=np.degrees(np.arctan2(n[k,1],n[k,0]))%90; h=np.histogram(an,90,(0,90),weights=A[k])[0]; g=h.argmax()+.5; print('RX giro',g); o.data.transform(Matrix.Rotation(-math.radians(g),4,'Z')); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(R+'/src_assets/pescador0.blend'),compress=True)
s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; s.display.shading.light='STUDIO'; s.display.shading.color_type='TEXTURE'; s.render.resolution_x=700; s.render.resolution_y=700
P=np.array([v.co for v in o.data.vertices]); m=(P.min(0)+P.max(0))/2; print('RX centro',m,'min',P.min(0),'max',P.max(0))
for i,d in enumerate(((0,0,1),(0,-1,0),(1,0,0),(0,1,0),(-1,0,0))):
    cam=D.objects.new('c',D.cameras.new('c')); s.collection.objects.link(cam); d=Vector(d); cam.data.type='ORTHO'; cam.data.ortho_scale=18; cam.location=Vector(m)+d*40; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.camera=cam; s.render.filepath=os.path.abspath(f'{R}/shots/pe_{i}.png'); bpy.ops.render.render(write_still=True)
