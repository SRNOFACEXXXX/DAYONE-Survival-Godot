"""Escada de parede e folha de porta (Quixel Megascans, Fab) -> game/a/props/escada_p.glb, folha.glb. blender -b --factory-startup -P bl_peca24.py [-- ver]"""
import bpy,bmesh,sys,os,math,json,glob,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_props import ao,export,R,tris,reset,pack,O
from mathutils import Matrix,Vector
def abre(d):
    reset(); f=glob.glob(f'{R}/src_assets/dl/fab/{d}/x/*.fbx')[0]; bpy.ops.import_scene.fbx(filepath=f); o=next(o for o in bpy.data.objects if o.type=='MESH'); o.data.transform(o.matrix_world); o.matrix_world=Matrix(); o.parent=None
    m=bpy.data.materials.new('f_'+d); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; pre=f[:-4]+'_2K_'
    for q,s in(('Base Color','BaseColor'),('Roughness','Roughness'),('Metallic','Metalness'),('Normal','Normal')):
        if not os.path.exists(pre+s+'.jpg'): continue
        n=t.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(pre+s+'.jpg'); n.image.colorspace_settings.name='sRGB' if s=='BaseColor' else 'Non-Color'
        if s=='Normal': k=t.nodes.new('ShaderNodeNormalMap'); t.links.new(n.outputs[0],k.inputs[1]); t.links.new(k.outputs[0],b.inputs[q])
        else: t.links.new(n.outputs[0],b.inputs[q])
    o.data.materials.clear(); o.data.materials.append(m); [setattr(p,'material_index',0) for p in o.data.polygons]; o.data.uv_layers[0].name='UVMap'; return o,m
def dec(o,n):
    bpy.context.view_layer.objects.active=o; o.select_set(True)
    if tris(o)>n: m=o.modifiers.new('d','DECIMATE'); m.ratio=n/tris(o); bpy.ops.object.modifier_apply(modifier='d')
def sai(o,m,nome,S):
    pack(m,S,'f_'+nome); m.name='f_'+nome; ao(o); o.name=nome; P=np.array([v.co for v in o.data.vertices]); d=np.ptp(P,0); export(o,O+nome+'.glb'); json.dump({nome:{'d':[round(float(d[0]),3),round(float(d[2]),3),round(float(d[1]),3)],'cut':[]}},open(f'{R}/src_assets/meta_m_{nome}.json','w')); print('OK',nome,tris(o),P.min(0).round(3),P.max(0).round(3))
def ver(o,arq):
    s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; s.display.shading.light='STUDIO'; s.display.shading.color_type='TEXTURE'; s.render.resolution_x=1200; s.render.resolution_y=800; c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera=c; c.data.type='ORTHO'; c.data.ortho_scale=5.2
    o.rotation_euler[2]=0; o.location=(-1.6,0,0); A=[o]
    for i,g in enumerate((90,180,35)): q=o.copy(); s.collection.objects.link(q); q.location=(-.4+i*1.2,0,0); q.rotation_euler[2]=math.radians(g)
    c.location=(0,-8,1.25); c.rotation_euler=(math.pi/2,0,0); s.render.filepath=f'{R}/shots/{arq}.png'; bpy.ops.render.render(write_still=True)
V='ver' in sys.argv
o,m=abre('escada'); o.data.transform(Matrix.Rotation(math.radians(90),4,'Y')); P=np.array([v.co for v in o.data.vertices]); print('eixos',np.ptp(P,0)); o.data.transform(Matrix.Translation((0,0,-P[:,2].min()))); P[:,2]-=P[:,2].min()
z=P[(np.abs(P[:,0])<.08)&(np.abs(P[:,1])<.08)][:,2]; h,e=np.histogram(z,130); print('degraus',[round(float(e[i]),2) for i in range(len(h)) if h[i]>0])
o.data.transform(Matrix.Rotation(math.radians(90),4,'Z')); dec(o,1500); ver(o,'peca1') if V else sai(o,m,'escada_p',1024)
o,m=abre('folha'); P=np.array([v.co for v in o.data.vertices])
if V: ver(o,'peca2')
else:
    W0,H0=float(os.environ.get('MEIA','.42')),float(os.environ.get('ALT','2.20')); bm=bmesh.new(); bm.from_mesh(o.data)
    for co,no in(((-W0,0,0),(-1,0,0)),((W0,0,0),(1,0,0)),((0,0,H0),(0,0,1)),((0,0,.02),(0,0,-1))): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_outer=True)
    u=bm.loops.layers.uv.active; bm.normal_update(); frente=lambda f:f.normal.y<-.0 and f.calc_center_median().y<.03 # o escaneamento tem frente boa e costas ruins: fica a frente, espelhada atrás
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.normal.y>.5],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    ys=sorted(v.co.y for v in bm.verts); fy=ys[len(ys)//2]; print('esp',ys[0],fy,ys[-1]); bmesh.ops.scale(bm,verts=bm.verts[:],vec=(1,.7,1),space=Matrix.Translation((0,-fy,0))); E=.026
    uv=min(bm.faces,key=lambda f:(f.calc_center_median()-Vector((-W0+.03,fy,1.3))).length).loops[0][u].uv.copy(); d_=bmesh.ops.duplicate(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:])['geom']
    for v in d_:
        if isinstance(v,bmesh.types.BMVert): v.co.y=2*(fy+E)-v.co.y
    bmesh.ops.reverse_faces(bm,faces=[f for f in d_ if isinstance(f,bmesh.types.BMFace)])
    for p,q in (((-W0,H0),(-W0,.02)),((W0,H0),(-W0,H0)),((W0,.02),(W0,H0))):
        f=bm.faces.new([bm.verts.new((a[0],y,a[1])) for a,y in((p,fy-.004),(q,fy-.004),(q,fy+2*E+.004),(p,fy+2*E+.004))])
        for l in f.loops: l[u].uv=uv+Vector((l.vert.co.y*.05,(l.vert.co.z+l.vert.co.x)*.04))
        f.normal_update()
        if f.normal.dot(f.calc_center_median()-Vector((0,fy+E,1.1)))<0: f.normal_flip()
    bmesh.ops.translate(bm,verts=bm.verts[:],vec=(W0,-fy-E,-.02)); bmesh.ops.scale(bm,verts=bm.verts[:],vec=(1/(2*W0),1,1/(H0-.02))); bm.normal_update(); bm.to_mesh(o.data); bm.free() # folha de 1 x 1 m: o jogo estica para o vão
    dec(o,1800); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(28)); q=o.copy(); q.data=o.data.copy(); q.location=(0,0,0); sai(o,m,'folha',1024); ver(o,'peca3')
