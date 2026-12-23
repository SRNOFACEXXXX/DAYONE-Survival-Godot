"""Prancha rápida de modelos do Fab: -- saida.png arquivo... ; mostra cada um em 3/4 (workbench com textura)"""
import bpy,sys,math,os
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; out=A[0]; bpy.ops.wm.read_factory_settings(use_empty=True); x=0; D=bpy.data; n=len(A)-1; cols=math.ceil(math.sqrt(n*1.6))
for k,p in enumerate(A[1:]):
    antes=set(D.objects)
    try: (bpy.ops.wm.fbx_import if p.lower().endswith('fbx') else bpy.ops.import_scene.gltf)(filepath=p)
    except Exception as e: print('OK falhou',os.path.basename(p),str(e)[:80]); continue
    bpy.context.view_layer.update(); nv=[o for o in D.objects if o not in antes]; ms=[o for o in nv if o.type=='MESH']; P=[o.matrix_world@Vector(c) for o in ms for c in o.bound_box]
    if not P: continue
    a=[min(q[i] for q in P) for i in range(3)]; b=[max(q[i] for q in P) for i in range(3)]; t=sum(sum(len(f.vertices)-2 for f in o.data.polygons) for o in ms); print('OK',k,os.path.basename(p),t,[round(b[i]-a[i],3) for i in range(3)],[m.name for o in ms for m in o.data.materials if m][:4],flush=True)
    s=1/max(b[i]-a[i] for i in range(3)); e=D.objects.new('e',None); bpy.context.scene.collection.objects.link(e)
    for o in nv:
        if o.parent is None or o.parent not in nv: o.parent=e
    e.scale=(s,)*3; cx,cy=(k%cols)*1.35,-(k//cols)*1.35; e.location=(cx-s*(a[0]+b[0])/2,cy-s*(a[1]+b[1])/2,-s*a[2])
sc=bpy.context.scene; r=math.ceil(n/cols); cam=D.objects.new('c',D.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=max(cols*1.35,r*1.35*1.6)+.2; cam.rotation_euler=(math.radians(52),0,math.radians(0)); c=Vector(((cols-1)*.675,-(r-1)*.675,.3)); cam.location=c+Vector((0,-math.sin(math.radians(52)),math.cos(math.radians(52))))*50
sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='TEXTURE'; sc.render.resolution_x=1500; sc.render.resolution_y=950; sc.render.filepath=out; bpy.ops.render.render(write_still=True); print('OK foto')
