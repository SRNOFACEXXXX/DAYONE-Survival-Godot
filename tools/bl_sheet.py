"""Folha de contato: blender -b -P bl_sheet.py -- saida.png arq1 arq2 ... (1 render por lote, Cycles CPU)"""
import bpy,sys,os,math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; fs=a[1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; n=math.ceil(math.sqrt(len(fs)*1.6)); rows=math.ceil(len(fs)/n)
for i,f in enumerate(fs):
    old=set(bpy.data.objects)
    try:
        if f.endswith('.fbx'): bpy.ops.import_scene.fbx(filepath=f)
        else: bpy.ops.import_scene.gltf(filepath=f)
    except Exception as e: print('ERRO',f,e); continue
    new=[o for o in bpy.data.objects if o not in old]; ms=[o for o in new if o.type=='MESH' and not o.name.startswith('Icosphere')]
    for o in new:
        if o.name.startswith('Icosphere'): o.hide_render=True
    bpy.context.view_layer.update()
    if not ms: continue
    P=[o.matrix_world@Vector(c) for o in ms for c in o.bound_box]
    lo=Vector(map(min,*P)); hi=Vector(map(max,*P)); d=hi-lo; s=.88/max(max(d.x,d.y)*1.1,d.z,1e-4)
    print('INFO',os.path.basename(f),'dim %.2f %.2f %.2f'%tuple(d),'tris',sum(len(o.data.loop_triangles) or (o.data.calc_loop_triangles() or len(o.data.loop_triangles)) for o in ms),'objs',len(ms))
    e=bpy.data.objects.new('e',None); sc.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent=e
    e.scale=(s,)*3; c=(lo+hi)/2; e.location=Vector(((i%n)*1.0,0,-(i//n)*1.0))-c*s
    t=bpy.data.curves.new('t','FONT'); t.body=os.path.splitext(os.path.basename(f))[0][:22]; t.size=.075; to=bpy.data.objects.new('t',t); to.location=((i%n)-.48,-1,-(i//n)-.5); to.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(to)
    m=bpy.data.materials.new('w'); m.use_nodes=True; m.node_tree.nodes.clear(); em=m.node_tree.nodes.new('ShaderNodeEmission'); ou=m.node_tree.nodes.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(em.outputs[0],ou.inputs[0]); t.materials.append(m)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=n+.05; 
ctr=Vector(((n-1)/2,0,-(rows-1)/2)); cam.location=ctr+Vector((0,-20,0)); cam.rotation_euler=(math.pi/2,0,0)
l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); l.data.energy=3.5; l.rotation_euler=(.9,.2,.6); sc.collection.objects.link(l)
sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.4,.5,1)
COR=dict(carpaint=(.45,.5,.5),glass=(.02,.03,.03),trim=(.03,.03,.03),rubber=(.02,.02,.02),metal=(.35,.33,.3),wood=(.25,.18,.12),pwood=(.3,.4,.45),lens=(.8,.8,.7),tail=(.5,.02,.02),tw_r=(.6,.07,.04),conc=(.4,.4,.38))
for m in bpy.data.materials:
    c=COR.get(m.name.split('.')[0])
    if c and m.use_nodes:
        for x in m.node_tree.nodes:
            if x.type=='BSDF_PRINCIPLED':
                for l in list(x.inputs['Base Color'].links): m.node_tree.links.remove(l)
                x.inputs['Base Color'].default_value=(*c,1); x.inputs['Roughness'].default_value=.1 if m.name[:5]=='glass' else .45
if os.environ.get('VIEW3'): 
    for o in bpy.data.objects:
        if o.name.startswith('e') and o.type=='EMPTY' and o.name[:2] in('e','e.'): o.rotation_euler=(math.radians(14),0,math.radians(float(os.environ['VIEW3'])))
sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=False; sc.cycles.max_bounces=2; sc.view_settings.view_transform='Standard'
sc.render.resolution_x=1500; sc.render.resolution_y=int(1500*rows/n); sc.render.filepath=out; bpy.ops.render.render(write_still=True)
