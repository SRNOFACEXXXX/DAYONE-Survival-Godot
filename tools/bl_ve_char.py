"""Vê um personagem baixado: lista malhas/ossos e renderiza de frente e de costas. blender -b -P bl_ve_char.py -- arquivo saida.png [filtro de nomes]"""
import bpy,sys,math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; f=a[0]
if f.endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=f)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if f.endswith('.glb'): bpy.ops.import_scene.gltf(filepath=f)
    else: bpy.ops.wm.fbx_import(filepath=f)
S=bpy.context.scene; lo=Vector((1e9,)*3); hi=-lo
for o in list(bpy.data.objects):
    if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o); continue
    if o.type=='ARMATURE': print('ARM',o.name,len(o.data.bones),[round(x,3) for x in o.matrix_world.to_scale()],' '.join(b.name for b in o.data.bones)[:3500])
    if o.type=='MESH':
        P=[o.matrix_world@Vector(c) for c in o.bound_box]; mn=[min(p[i] for p in P) for i in range(3)]; mx=[max(p[i] for p in P) for i in range(3)]
        print('M',o.name,sum(len(p.vertices)-2 for p in o.data.polygons),[m.name if m else None for m in o.data.materials],'min',[round(x,2) for x in mn],'max',[round(x,2) for x in mx],'grupos',len(o.vertex_groups),'pai',o.parent and o.parent.name,'escond',o.hide_render)
        if not o.hide_render: lo=Vector(map(min,lo,mn)); hi=Vector(map(max,hi,mx))
c=(lo+hi)/2; h=(hi-lo).length; cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera=cam; cam.data.type='ORTHO'; cam.data.clip_end=h*20; cam.data.clip_start=h*.001
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.35,.37,.4,1); s=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); s.data.energy=3; s.rotation_euler=(.8,.1,.5); S.collection.objects.link(s)
S.render.engine='BLENDER_WORKBENCH' if 'wb' in a else 'BLENDER_EEVEE_NEXT'; S.display.shading.color_type='TEXTURE'; S.render.resolution_x=800; S.render.resolution_y=800; cam.data.ortho_scale=max(hi.z-lo.z,(hi.x-lo.x)*1.0)*1.08
for i,an in enumerate((0,math.pi)):
    d=Vector((math.sin(an),-math.cos(an),.05)); cam.location=c+d*h*3; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); S.render.filepath=a[1].replace('.png',f'_{i}.png'); bpy.ops.render.render(write_still=True)
