import bpy,sys,os,math
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; out=A[0]; p=A[1]
bpy.ops.wm.read_factory_settings(use_empty=True); (bpy.ops.import_scene.gltf if p.endswith('b') else bpy.ops.wm.fbx_import)(filepath=p)
M=[o for o in bpy.data.objects if o.type=='MESH']; lo=Vector((1e9,)*3); hi=-lo
for o in M:
    print('OBJ',o.name[:40],'tri',sum(len(q.vertices)-2 for q in o.data.polygons),[round(x,2) for x in o.dimensions],[m and m.name[:24] for m in o.data.materials][:6])
    for c in o.bound_box: w=o.matrix_world@Vector(c); lo=Vector(map(min,lo,w)); hi=Vector(map(max,hi,w))
print('BB',[round(x,2) for x in lo],[round(x,2) for x in hi]); print('IMG',[(i.name[:26],i.size[0]) for i in bpy.data.images])
s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; s.display.shading.light='STUDIO'; s.display.shading.color_type='TEXTURE'; s.render.resolution_x=640; s.render.resolution_y=400
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; ce=(lo+hi)/2; d=(hi-lo).length; c.clip_end=1e5; c.clip_start=d*.01
for k,a in enumerate((.7,3.8)):
    v=Vector((math.sin(a),-math.cos(a),.45)).normalized(); co.location=ce+v*d*1.25; co.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'{out}_{k}.png'; bpy.ops.render.render(write_still=True)
