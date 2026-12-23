"""Props: importa glTF do Poly Haven, reduz, assa AO por vértice, empacota 2 texturas. -- [filtro...]"""
import bpy,sys,os,re,numpy as np,json
from mathutils import Vector
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); S=R+'/src_assets/models/'; O=R+'/game/a/props/'; X=R+'/game/a/tex/'
# nome: (fonte, tris, tex, modo) modo j=junta tudo, s=separa variantes, o:<regex>=só objetos que casam
P={
'barrel_a':('Barrel_01',900,512,'j'),'barrel_b':('barrel_03',900,512,'j'),'barrel_stove':('barrel_stove',1800,512,'j'),'cardboard':('cardboard_box_01',500,512,'j'),
'barrier_a':('concrete_road_barrier',700,1024,'j'),'barrier_b':('concrete_road_barrier_02',700,1024,'j'),'trashcan':('metal_trash_can',1200,512,'j'),'tyre':('old_tyre',900,512,'j'),
'utility_box':('utility_box_01',1200,512,'j'),'lamp':('street_lamp_01',2200,512,'j'),'car':('covered_car',4500,1024,'j'),'aircon':('exterior_aircon_unit',1200,512,'j'),
'trashbag':('trashbag',700,512,'j'),'crate_a':('wooden_crate_01',900,512,'j'),'crate_b':('wooden_crate_02',900,512,'j'),'milcrate':('old_military_crate',1500,1024,'j'),'milcrate_b':('wooden_military_crate',1500,1024,'j'),
'picnic':('wooden_picnic_table',1200,512,'j'),'bench':('painted_wooden_bench',500,512,'j'),'sofa_a':('Sofa_01',1500,512,'j'),'sofa_b':('sofa_02',1500,512,'j'),'table':('painted_wooden_table',500,512,'j'),
'chair':('painted_wooden_chair_01',500,512,'j'),'cabinet':('painted_wooden_cabinet',900,512,'j'),'shelves':('painted_wooden_shelves',500,512,'j'),'dinner':('WoodenTable_03',900,512,'j'),'bed':('vintage_day_bed',1500,512,'j'),
'steelshelf':('steel_frame_shelves_01',1500,512,'j'),'rack':('worn_metal_rack',1500,512,'j'),'stove':('electric_stove',1800,512,'j'),'tv':('Television_01',900,512,'j'),'armchair':('modern_arm_chair_01',1800,512,'j'),
'desk':('metal_office_desk',1500,512,'j'),'plastic_chair':('plastic_monobloc_chair_01',1200,512,'j'),
'ammo_box':('ammo_box',1200,512,'j'),'jerrycan':('metal_jerrycan_green',1500,512,'j'),'food_a':('long_life_food',900,512,'j'),'cans':('russian_food_cans_01',900,512,'j'),'medbox':('medical_box',1200,512,'j'),
'crowbar':('crowbar_01',900,512,'j'),'gasmask':('old_gas_mask',2000,512,'j'),'water':('plastic_bottle_gallon',1200,512,'j'),'generator':('portable_generator',3500,1024,'j'),
'radio':('vintage_radio_transceiver',3500,1024,'j'),'lpg':('small_lpg_tank',1500,512,'j'),'lifebuoy':('lifebuoy',900,512,'j'),'buoy':('ocean_buoy',1500,512,'j'),
'boulder':('boulder_01',1400,1024,'j'),'rock_big':('namaqualand_boulder_03',1200,1024,'j'),'rock_set':('rock_moss_set_01',700,1024,'s'),'tape':('medical_tape',400,512,'j'),'stump':('tree_stump_01',1200,512,'j'),'log':('dead_tree_trunk',900,512,'j'),
'shutter_door':('rollershutter_door',300,1024,'s'),'shutter_win':('rollershutter_window_01',300,1024,'s'),
'pole':('modular_electricity_poles',2600,512,'pole'),'fence':('modular_chainlink_fence',500,512,'s'),'pier':('modular_wooden_pier',2500,1024,'s'),
}
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def src(sock,ch=None):
    """imagem ligada ao soquete, atravessando nós"""
    seen=set(); q=[l.from_node for l in sock.links]
    while q:
        n=q.pop(0)
        if n.type=='TEX_IMAGE': return n.image
        if n in seen: continue
        seen.add(n); q+=[l.from_node for i in n.inputs for l in i.links]
def arr(im,s):
    im=im.copy(); im.scale(s,s); a=np.empty(s*s*4,np.float32); im.pixels.foreach_get(a); return a.reshape(s,s,4)
def save(a,p):
    s=a.shape[0]; im=bpy.data.images.new('t',a.shape[1],s,alpha=True); im.alpha_mode='CHANNEL_PACKED'; im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(np.clip(a,0,1).astype(np.float32).ravel()); im.filepath_raw=p; im.file_format='PNG'; im.save()
def pack(m,s,name):
    b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    A=np.ones((s,s,4),np.float32)*.5; A[...,3]=1; N=np.zeros((s,s,4),np.float32); N[:]=(.7,.5,0,.5); alpha=False
    if b:
        i=src(b.inputs['Base Color'])
        if i: A[...,:3]=arr(i,s)[...,:3]
        else: A[...,:3]=np.array(b.inputs['Base Color'].default_value[:3])**(1/2.2)
        i=src(b.inputs['Alpha'])
        if i: al=arr(i,s); A[...,3]=al[...,3]; alpha=bool((al[...,3]<.5).mean()>.02)
        if not alpha: A[...,3]=1
        i=src(b.inputs['Normal'])
        if i: n=arr(i,s); N[...,3]=n[...,0]; N[...,1]=n[...,1]
        i=src(b.inputs['Roughness'])
        if i: r=arr(i,s); N[...,0]=r[...,1]; 
        else: N[...,0]=b.inputs['Roughness'].default_value
        i=src(b.inputs['Metallic'])
        if i: N[...,2]=arr(i,s)[...,2]
        else: N[...,2]=b.inputs['Metallic'].default_value
    save(A,f'{X}{name}_a.png'); save(N,f'{X}{name}_n.png'); return alpha
def ao(o,ground=True,dist=.6):
    """AO por vértice (Cycles) no canal COLOR"""
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.device='CPU'
    if not sc.world: sc.world=bpy.data.worlds.new('w')
    sc.world.light_settings.distance=dist
    me=o.data
    while me.color_attributes: me.color_attributes.remove(me.color_attributes[0])
    c=me.color_attributes.new('Col','BYTE_COLOR','POINT'); me.color_attributes.active_color=c
    g=None
    if ground: bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,-.002)); g=bpy.context.object
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    sc.render.bake.target='VERTEX_COLORS'; bpy.ops.object.bake(type='AO')
    if g: bpy.data.objects.remove(g)
def export(o,p):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.gltf(filepath=p,use_selection=True,export_materials='EXPORT',export_image_format='NONE',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_tangents=False,export_animations=False,export_yup=True)
def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
def join(l):
    bpy.ops.object.select_all(action='DESELECT')
    for o in l: o.select_set(True)
    bpy.context.view_layer.objects.active=l[0]
    if len(l)>1: bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); return l[0]
def deci(o,t):
    n=tris(o)
    if n>t:
        import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.to_mesh(o.data); bm.free(); n=max(tris(o),t)
        bpy.context.view_layer.objects.active=o; m=o.modifiers.new('d','DECIMATE'); m.ratio=t/n; bpy.ops.object.modifier_apply(modifier='d')
def recenter(o):
    c=[Vector(v.co) for v in o.data.vertices]; lo=Vector(map(min,*c)); hi=Vector(map(max,*c)); s=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
    for v in o.data.vertices: v.co-=s
    return hi-lo
def load(src_):
    reset(); bpy.ops.import_scene.gltf(filepath=f'{S}{src_}/{src_}.gltf'); bpy.context.view_layer.update()
    ms=[o for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('Icosphere')]
    for o in ms:
        mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mw
        if o.data.users>1: o.data=o.data.copy()
    return ms
def main(f):
    meta={}; mp=R+f'/src_assets/meta_{(f or ["all"])[0]}.json'
    if os.path.exists(mp): meta=json.load(open(mp))
    for n,(s,t,tx,mode) in P.items():
        if f and n not in f: continue
        ms=load(s); mats={m for o in ms for m in o.data.materials if m}
        if mode=='pole':
            ms2=[o for o in ms if o.name.startswith('preset_01')]; [bpy.data.objects.remove(o) for o in ms if o not in ms2]; ms=ms2
        groups=[(n,ms)] if mode in('j','pole') else [(f'{n}_{i}',[o]) for i,o in enumerate(sorted(ms,key=lambda o:o.name))]
        mats={m for _,g in groups for o in g for m in o.data.materials if m}; al={}
        for i,m in enumerate(sorted(mats,key=lambda m:m.name)):
            nn=f'{n}_{i}' ; al[nn]=pack(m,tx,nn); m.name=nn
        res=[]
        for gn,g in groups:
            nm=g[0].name; o=join(g); deci(o,t); d=recenter(o); ao(o); o.name=gn; export(o,f'{O}{gn}.glb')
            meta[gn]={'d':[round(d.x,2),round(d.z,2),round(d.y,2)],'cut':[k for k,v in al.items() if v]}; res.append(f'{gn}<{nm} {tris(o)}t {d.x:.1f}x{d.y:.1f}x{d.z:.1f}'); o.hide_render=True
        print('OK',' | '.join(res)); json.dump(meta,open(mp,'w'))
if __name__=='__main__': main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
