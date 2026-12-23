"""Folha de contato das animações: uma linha por clipe, 8 quadros de lado e 4 de frente. blender -b -P bl_ve_clip.py -- quantum saida.png clipe clipe..."""
import bpy,sys,math,os,numpy as np
from mathutils import Vector
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); a=sys.argv[sys.argv.index('--')+1:]; PX='q' if a[0]=='quantum' else a[0]
bpy.ops.wm.open_mainfile(filepath=R+f'/src_assets/{PX}_3.blend'); S=bpy.context.scene; rg=bpy.data.objects['Rig']; rg.animation_data_create()
for t in list(rg.animation_data.nla_tracks): t.mute=True
S.render.engine='BLENDER_WORKBENCH'; S.display.shading.light='STUDIO'; S.display.shading.color_type='RANDOM'; S.display.render_aa='OFF'; W=170; H=220; S.render.resolution_x=W; S.render.resolution_y=H; S.render.image_settings.file_format='PNG'
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=2.15
bpy.ops.mesh.primitive_plane_add(size=6)
T=R+f'/shots/_{os.path.basename(a[1])}'; F=np.zeros((H*len(a[2:]),W*12,3),np.float32)
for r,n in enumerate(a[2:]):
    act=bpy.data.actions[n]; rg.animation_data.action=act
    try: rg.animation_data.action_slot=act.slots[0]
    except Exception: pass
    f0,f1=act.frame_range
    for i in range(12):
        lado=i<8; u=i/8 if lado else (i-8)/4; S.frame_set(int(round(f0+(f1-f0)*u))); d=Vector((-1,0,.08)) if lado else Vector((0,-1,.08)); cam.location=d*8+Vector((0,0,.95)); cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); S.render.filepath=T; bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(T); p=np.array(im.pixels[:],np.float32).reshape(H,W,4)[::-1,:,:3]; bpy.data.images.remove(im); F[r*H:(r+1)*H,i*W:(i+1)*W]=p
im=bpy.data.images.new('f',W*12,F.shape[0]); im.pixels.foreach_set(np.concatenate([F[::-1],np.ones(F.shape[:2]+(1,),np.float32)],2).ravel()); im.filepath_raw=a[1]; im.file_format='PNG'; im.save(); print('OK',a[1])
