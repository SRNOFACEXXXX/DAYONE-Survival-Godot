"""Materiais de tile (tex PBR -> _a/_n do jogo) e conversão M -> objeto Blender."""
import bpy,os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_props import arr,save,X,R
T={'plaster':('plastered_wall',2.),'plaster_old':('worn_mossy_plasterwall',3.),'plaster_crk':('worn_cracked_plaster',2.5),'plaster_in':('grey_plaster_02',2.5),'brick':('red_brick_03',2.),'conc':('concrete_wall_008',3.),'tile':('clay_roof_tiles_02',2.2),'zinc':('rusty_corrugated_iron',2.5),
'wood':('weathered_planks',1.6),'pwood':('distressed_painted_planks',1.4),'floor_w':('old_wooden_floor_01',2.4),'floor_t':('brown_floor_tiles',2.),'floor_c':('concrete_floor_worn_001',3.),'shutter':('rusty_metal_shutter',2.),'metal':('green_metal_rust',1.5),'metal_blue':('rusty_painted_metal',2.),'carpaint':('rusty_painted_metal',1.8),
'walk':('pavement_02',2.4),'g_grass':('leafy_grass',3.),'g_forest':('forrest_ground_01',3.),'g_dirt':('brown_mud_leaves_01',3.),'g_sand':('coast_sand_01',3.),'g_rock':('rock_face',4.),'g_asphalt':('asphalt_02',4.)}
NEU={'plaster','plaster_old','plaster_crk','plaster_in','pwood','carpaint'} # neutraliza cor média para aceitar tinta
def bake_tiles():
    S=R+'/src_assets/tex/'
    for n,(t,_) in T.items():
        s=512 if n in('metal','metal_blue','shutter','pwood','floor_c') else 1024; L=lambda k:bpy.data.images.load(f'{S}{t}_{k}.jpg')
        A=arr(L('Diffuse'),s); 
        if n in NEU: l=A[...,:3]@np.array([.3,.59,.11],np.float32); A[...,:3]=np.clip((A[...,:3]*.25+l[...,None]*.75)/l.mean()*.80,0,1)
        A[...,3]=1
        if n=='carpaint':
            D0=arr(L('Diffuse'),s); k=np.clip((D0[...,0]-D0[...,2]-.10)*6,0,1); A[...,:3]=np.where(k[...,None]>.35,D0[...,:3],A[...,:3]); A[...,3]=1-k
        if n.startswith('g_') and os.path.exists(f'{S}{t}_Displacement.jpg'): A[...,3]=arr(L('Displacement'),s)[...,0]
        N=np.zeros((s,s,4),np.float32); q=arr(L('nor_gl'),s); r=arr(L('arm'),s); N[...,3]=q[...,0]; N[...,1]=q[...,1]; N[...,0]=r[...,1]; N[...,2]=r[...,2]
        if n.startswith('g_'): N[...,2]=r[...,0]
        save(A,f'{X}{n}_a.png'); save(N,f'{X}{n}_n.png'); print('OK',n,A[...,:3].mean((0,1)).round(2))
def setup_mats():
    o={}
    for n in list(T)+['glass','sign','cloth']:
        m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); p=f'{X}{n}_a.png'
        vc=t.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Col'
        if n=='glass': b.inputs['Base Color'].default_value=(.03,.04,.045,1); b.inputs['Roughness'].default_value=.08
        elif os.path.exists(p):
            i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(p,check_existing=True); mu=t.nodes.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; t.links.new(i.outputs[0],mu.inputs[6]); t.links.new(vc.outputs[0],mu.inputs[7])
            gr=t.nodes.new('ShaderNodeMix'); gr.data_type='RGBA'; gr.inputs[7].default_value=(.05,.04,.03,1); ma=t.nodes.new('ShaderNodeMath'); ma.operation='MULTIPLY'; ma.inputs[1].default_value=.7; t.links.new(vc.outputs[1],ma.inputs[0]); t.links.new(ma.outputs[0],gr.inputs[0]); t.links.new(mu.outputs[2],gr.inputs[6]); t.links.new(gr.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.85
        else: t.links.new(vc.outputs[0],b.inputs['Base Color'])
        o[n]=m
    return o
def to_obj(m,mats,name='h',lm=None,xf=None):
    """quads -> malha; lm = uv2 por quad (n,4,2)"""
    nm=sorted({q[0] for q in m.q}); n=len(m.q); P=np.concatenate([q[1] for q in m.q]); 
    if xf is not None: P=xf(P)
    me=bpy.data.meshes.new(name); me.vertices.add(n*4); me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.loops.add(n*4); me.loops.foreach_set('vertex_index',np.arange(n*4,dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(0,n*4,4,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(n,4,np.int32)); me.polygons.foreach_set('material_index',np.array([nm.index(q[0]) for q in m.q],np.int32))
    uv=np.concatenate([q[2]/(T[q[0]][1] if q[0] in T else 1.) for q in m.q]); me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.astype(np.float32).ravel())
    if lm is not None: me.uv_layers.new(name='LM').data.foreach_set('uv',lm.astype(np.float32).ravel())
    c=np.concatenate([np.concatenate([np.tile(q[3],(4,1)),q[4][:,None]],1) for q in m.q]); ca=me.color_attributes.new('Col','BYTE_COLOR','POINT'); ca.data.foreach_set('color_srgb',np.clip(c,0,1).astype(np.float32).ravel()); me.color_attributes.active_color=ca
    me.update(calc_edges=True); [me.materials.append(mats[k]) for k in nm]; o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def signs():
    from PIL import Image,ImageDraw,ImageFont,ImageFilter
if __name__=='__main__': bake_tiles()
