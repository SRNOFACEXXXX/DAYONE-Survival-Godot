"""Raio-x da mochila (usdz)."""
import bpy,os,numpy as np,math
from mathutils import Vector
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); D=bpy.data
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.usd_import(filepath=f'{R}/src_assets/dl/fab/mochila/backpack_for_a_wandering_wizard.usdz',import_textures_mode='IMPORT_PACK'); bpy.context.view_layer.update(); M=[o for o in D.objects if o.type=='MESH']
P=np.concatenate([np.array([o.matrix_world@v.co for v in o.data.vertices]) for o in M]); a,b=P.min(0),P.max(0); print('## medidas',(b-a).round(3))
for o in M:
    q=np.array([o.matrix_world@v.co for v in o.data.vertices]); print('ob',o.name[:30],sum(len(p.vertices)-2 for p in o.data.polygons),q.min(0).round(2),q.max(0).round(2),[m.name[:26] for m in o.data.materials if m])
for m in D.materials: print('mat',m.name[:40],[(x.image.name[:34],tuple(x.image.size)) for x in (m.node_tree.nodes if m.node_tree else []) if x.type=='TEX_IMAGE' and x.image])
s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; s.display.shading.light='STUDIO'; s.display.shading.color_type='TEXTURE'; s.render.resolution_x=s.render.resolution_y=480; c=(a+b)/2; r=np.linalg.norm(b-a)
for k,az in enumerate((-90,0,90,180)):
    cam=D.objects.new('c',D.cameras.new('c')); s.collection.objects.link(cam); d=Vector((math.cos(math.radians(az)),math.sin(math.radians(az)),.2)).normalized(); cam.location=Vector(c)+d*r*1.6; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cam.data.clip_end=1e5; cam.data.clip_start=r*.01; s.camera=cam; s.render.filepath=f'{R}/shots/rx_mochila_{k}.png'; bpy.ops.render.render(write_still=True)
