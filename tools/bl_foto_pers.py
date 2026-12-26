"""foto crua de um <nome>_2.blend com as texturas originais: blender -b -P bl_foto_pers.py -- vigia saida.png"""
import bpy,sys,math,glob
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=f'src_assets/{a[0]}_2.blend'); T=bpy.path.abspath('//dl/danly/x/textures/'); S=bpy.context.scene
TX={'vig_bone':'Cap_albedo.png','vig_rosto':'Mil_Suit_R5_Head_albedo.png','vig_olho':'Mil_Suit_R5_Head_albedo.png','vig_touca':'Mil_Suit_R5_Head_albedo.png','vig_colete':'Mil_Suit_R5__Plate_albedo.jpeg','vig_joelho':'Mil_Suit_Pads__R5_Albedo.png','vig_bolsa':'Mil_Suit_R5_Puches_albedo.jpeg','vig_cinto':'Mil_Suit_R5_Puches_albedo.jpeg','vig_pochete':'Mil_Suit_R5_Puches_albedo.jpeg'}
for o in bpy.data.objects:
    if o.type=='MESH':
        m=o.data.materials[0]; m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(T+TX.get(o.name,'Mil_Suit_R5_albedo.png')); nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.8
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=1.; su=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); su.data.energy=3; su.rotation_euler=(.8,.3,-.5); S.collection.objects.link(su)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera=cam; S.render.engine='CYCLES'; S.cycles.samples=12; S.cycles.use_denoising=False; S.render.resolution_x=520; S.render.resolution_y=1000; S.view_settings.view_transform='Standard'
for i,(ang,d,al,fo) in enumerate([(20,3.6,.95,50),(200,3.6,.95,50),(15,.9,1.68,50),(-70,.9,1.68,50)]):
    c=Vector((0,0,al)); cam.location=c+Vector((math.sin(math.radians(ang))*d,-math.cos(math.radians(ang))*d,0)); cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler(); S.render.filepath=bpy.path.abspath(f'//../shots/{a[1]}{i}.png'); bpy.ops.render.render(write_still=True)
