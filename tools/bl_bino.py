"""binóculo do Fab -> uma malha, uma textura (bake), metros, frente +Y"""
import bpy,sys,os,math,numpy as np
from mathutils import Matrix,Vector
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))+'/'; C=bpy.context; D=bpy.data; X=R+'game/a/tex/'
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=R+'src_assets/dl/fab/binoculo/binoculars.glb')
for i in D.images: i.scale(1024,1024)
L=[o for o in D.objects if o.type=='MESH']
for o in L: o.data.transform(o.matrix_world)
for o in L: o.parent=None; o.matrix_world=Matrix()
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; C.view_layer.objects.active=L[0]; bpy.ops.object.join(); o=C.active_object; o.name=o.data.name='binoculo'
P=np.array([v.co for v in o.data.vertices]); mn,mx=P.min(0),P.max(0); print('OK limites',mn.round(2),mx.round(2)); d=mx-mn
o.data.transform(Matrix.Scale(.165/max(d),4)@Matrix.Translation(-Vector(((mn+mx)/2).tolist())))
u=o.data.uv_layers.new(name='bk'); o.data.uv_layers.active=u; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.1,island_margin=.008); bpy.ops.object.mode_set(mode='OBJECT')
S=1024; C.scene.render.engine='CYCLES'; C.scene.cycles.samples=4; r=C.scene.render.bake; r.margin=6
def bk(t,**k):
    im=D.images.new('b',S,S,float_buffer=True); im.colorspace_settings.name='Non-Color' if t!='DIFFUSE' else 'Linear Rec.709'
    for m in o.data.materials: m.use_nodes=True; n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n
    bpy.ops.object.bake(type=t,**k); a=np.empty(S*S*4,np.float32); im.pixels.foreach_get(a); return a.reshape(S,S,4)[...,:3]
r.use_pass_direct=r.use_pass_indirect=False; r.use_pass_color=True
for m in o.data.materials: # metal zera a cor difusa
    for x in m.node_tree.nodes:
        if x.type=='BSDF_PRINCIPLED':
            for l in list(x.inputs['Metallic'].links): m.node_tree.links.remove(l)
            x.inputs['Metallic'].default_value=0
c=bk('DIFFUSE'); ro=bk('ROUGHNESS')[...,0]; nn=bk('NORMAL'); c=np.where(c<.0031308,c*12.92,1.055*np.clip(c,1e-6,1)**(1/2.4)-.055)
l=(c@np.array([.3,.59,.11]))[...,None]; c=(l+(c-l)*.75)*.92; g=np.random.default_rng(1).random((64,64)); g=np.kron(g,np.ones((16,16)))[:S,:S,None]; c=c*(1-.18*g)+np.array([.30,.255,.19])*.10*g
def sv(a,f): i=D.images.new('o',S,S,alpha=True); i.colorspace_settings.name='Non-Color'; i.alpha_mode='CHANNEL_PACKED'; i.pixels.foreach_set(np.clip(a,0,1).astype(np.float32).ravel()); i.filepath_raw=X+f; i.file_format='PNG'; i.save()
A=np.ones((S,S,4)); A[...,:3]=c; sv(A,'arma_bino_a.png'); N=np.zeros((S,S,4)); N[...,0]=np.clip(ro*.72+.24,.3,.95); N[...,1]=nn[...,1]; N[...,3]=nn[...,0]; sv(N,'arma_bino_n.png')
o.data.uv_layers.remove(o.data.uv_layers[0]); o.data.materials.clear(); o.data.materials.append(D.materials.new('arma_bino')); m=o.modifiers.new('d','DECIMATE'); m.ratio=.6
bpy.ops.export_scene.gltf(filepath=R+'game/a/arma/bino.glb',export_image_format='NONE',export_tangents=True,export_apply=True); o.data.calc_loop_triangles(); print('OK bino',len(o.data.loop_triangles))
