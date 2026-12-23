"""Vistas ortogonais com grade em metros para medir portas: -- pasta nome...  -> shots/planta_<nome>.png (frente, direita, corte de cima em 1,5 m, fundo)"""
import bpy,sys,os,math,numpy as np
from mathutils import Vector
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); a=sys.argv[sys.argv.index('--')+1:]; D=bpy.data
for n in a[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{R}/{a[0]}/{n}.glb'); sc=bpy.context.scene; O=[o for o in D.objects if o.type=='MESH']
    P=np.concatenate([np.array([o.matrix_world@v.co for v in o.data.vertices]) for o in O]); lo,hi=P.min(0),P.max(0); print('DIM',n,lo.round(2),hi.round(2),[m.name for m in D.materials])
    for m in D.materials:
        m.use_nodes=True; T=m.node_tree; T.nodes.clear(); o=T.nodes.new('ShaderNodeOutputMaterial'); e=T.nodes.new('ShaderNodeEmission'); f=f'{R}/game/a/tex/{m.name.split(".")[0]}_a.png'
        if os.path.exists(f): i=T.nodes.new('ShaderNodeTexImage'); i.image=D.images.load(f); T.links.new(i.outputs[0],e.inputs[0])
        T.links.new(e.outputs[0],o.inputs[0])
    sc.render.engine='CYCLES'; sc.cycles.samples=4; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Standard'; sc.world=D.worlds.new('w'); sc.render.resolution_x=900; sc.render.resolution_y=600
    c=D.objects.new('c',D.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.data.type='ORTHO'; c.data.clip_end=300; m=(lo+hi)/2
    for k,(d,larg,alt) in dict(frente=((0,-1,0),hi[0]-lo[0],hi[2]-lo[2]),direita=((1,0,0),hi[1]-lo[1],hi[2]-lo[2]),cima=((0,0,1),hi[0]-lo[0],hi[1]-lo[1]),fundo=((0,1,0),hi[0]-lo[0],hi[2]-lo[2])).items():
        s=max(larg,alt*1.5)*1.04; c.data.ortho_scale=s; p=Vector(m)+Vector(d)*60; c.data.clip_start=.1
        if k=='cima': c.data.clip_start=60+m[2]-1.7; c.rotation_euler=(0,0,0)
        else: c.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler()
        c.location=p; sc.render.filepath=f'{R}/shots/pl_{n}_{k}.png'; bpy.ops.render.render(write_still=True); print('VISTA',n,k,s,*[round(float(x),3) for x in m])
