"""folha das poses de queda dos zumbis: -- zumbiN arquivo saida"""
import bpy,sys,math
from mathutils import Vector
n,f,out=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); s=bpy.context.scene; A=next(o for o in s.objects if o.type=='ARMATURE')
[bpy.data.objects.remove(o) for o in list(s.objects) if o.name.startswith('Icosphere')]
s.render.engine='BLENDER_WORKBENCH'; s.display.shading.light='STUDIO'; s.display.shading.color_type='TEXTURE'; s.render.resolution_x=320; s.render.resolution_y=220; w=bpy.data.worlds.new('w'); s.world=w; w.color=(.4,.4,.4); s.display.shading.background_type='WORLD'
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; c.type='ORTHO'; c.ortho_scale=3.2; v=Vector((.7,-1,.6)).normalized(); co.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
print('ACT',[(a.name,tuple(a.frame_range)) for a in bpy.data.actions]); print('OSSOS',[b.name for b in A.data.bones][:70])
k=0
for an in('Death','Dying'):
    a=next(x for x in bpy.data.actions if x.name.startswith(an)); A.animation_data.action=a; a.slots and setattr(A.animation_data,'action_slot',a.slots[0]); q0,q1=a.frame_range
    for t in(.3,.5,.7,1.):
        s.frame_set(int(q0+(q1-q0)*t)); bpy.context.view_layer.update(); p=A.matrix_world@A.pose.bones[1].head; co.location=p+v*8; s.render.filepath=f'{out}_{k}.png'; bpy.ops.render.render(write_still=True); k+=1
