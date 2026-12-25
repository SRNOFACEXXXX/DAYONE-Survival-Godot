"""Olha um personagem baixado: lista objetos, ossos, materiais e tira 3 retratos. blender -b --factory-startup -P ve_pers.py -- arquivo.blend saida.png"""
import bpy,sys,math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; D=bpy.data; bpy.ops.wm.open_mainfile(filepath=a[0],use_scripts=False); S=bpy.context.scene
for o in D.objects: print('OBJ',o.name,o.type,o.parent and o.parent.name,[m.type for m in o.modifiers],sum(len(p.vertices)-2 for p in o.data.polygons) if o.type=='MESH' else '',[m and m.name for m in o.data.materials] if o.type=='MESH' else '',o.hide_render, len(o.vertex_groups) if o.type=='MESH' else '',[round(x,2) for x in o.dimensions],[round(x,2) for x in o.matrix_world.translation])
for o in D.objects:
    if o.type=='ARMATURE': print('OSSOS',o.name,[(b.name,[round(x,2) for x in o.matrix_world@b.head_local]) for b in o.data.bones])
for m in D.materials:
    if m.use_nodes: print('MAT',m.name,[(l.from_node.image and l.from_node.image.name,l.to_node.type,l.to_socket.name) for l in m.node_tree.links if l.from_node.type=='TEX_IMAGE'])
P=[o.matrix_world@Vector(c) for o in D.objects if o.type=='MESH' and not o.hide_render for c in o.bound_box]; lo=Vector([min(p[i] for p in P) for i in range(3)]); hi=Vector([max(p[i] for p in P) for i in range(3)]); c=(lo+hi)/2; h=hi.z-lo.z; print('CAIXA',lo,hi)
for o in list(D.objects):
    if o.type in('LIGHT','CAMERA'): D.objects.remove(o)
cam=D.objects.new('c',D.cameras.new('c')); S.collection.objects.link(cam); S.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=h*1.05; cam.data.clip_end=h*20; cam.data.clip_start=h*.01
l=D.objects.new('l',D.lights.new('l','SUN')); l.data.energy=3; l.rotation_euler=(.8,.2,.5); S.collection.objects.link(l)
S.render.engine='BLENDER_WORKBENCH'; S.display.shading.light='STUDIO'; S.display.shading.color_type='TEXTURE'; S.render.resolution_x=600; S.render.resolution_y=800; S.render.resolution_percentage=100
for i,g in enumerate((0,90,180)):
    r=math.radians(g); cam.location=c+Vector((math.sin(r),-math.cos(r),0))*h*4; cam.rotation_euler=(math.pi/2,0,r); S.render.filepath=a[1].replace('.png',f'_{i}.png'); bpy.ops.render.render(write_still=True)
