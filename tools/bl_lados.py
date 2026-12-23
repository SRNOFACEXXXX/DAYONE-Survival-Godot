"""4 lados + vista 3/4 de cada prop: -- prefixo nome..."""
import bpy,sys,math,os; from mathutils import Vector
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); a=sys.argv[sys.argv.index('--')+1:]
for n in a[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{R}/game/a/props/{n}.glb'); o=[o for o in bpy.data.objects if o.type=='MESH'][0]
    for m in o.data.materials:
        m.use_nodes=True; t=m.node_tree; t.nodes.clear(); i=t.nodes.new('ShaderNodeTexImage'); p=f'{R}/game/a/tex/{m.name}_a.png'; i.image=bpy.data.images.load(p) if os.path.exists(p) else None; t.nodes.active=i
    c=[o.matrix_world@Vector(v) for v in o.bound_box]; lo=Vector(map(min,*c)); hi=Vector(map(max,*c)); r=(hi-lo).length; sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.color_type='TEXTURE'; sc.display.shading.light='STUDIO'; sc.render.resolution_x=480; sc.render.resolution_y=300; cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.lens=50
    for k,(az,el) in enumerate(((0,8),(90,8),(180,8),(270,8),(35,25))):
        z=math.radians(az-90); d=Vector((math.cos(z)*math.cos(math.radians(el)),math.sin(z)*math.cos(math.radians(el)),math.sin(math.radians(el)))); cam.location=(lo+hi)/2+d*r*1.45; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cd.clip_end=500; sc.render.filepath=f'{a[0]}_{n}_{k}.png'; bpy.ops.render.render(write_still=True)
