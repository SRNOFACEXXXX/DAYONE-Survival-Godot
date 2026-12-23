"""Modelos do Fab -> prop do jogo: junta, reduz, reassa cor/normal/rugosidade num atlas só, AO por vértice. -- nome"""
import bpy,bmesh,sys,os,re,json,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_props import ao,export,R,tris,reset,join,save,pack,O,X
from mathutils import Matrix,Vector
F=R+'/src_assets/dl/fab/'; D=bpy.data; C=bpy.context
# nome: arquivo, objetos usados, objetos fora, triângulos, atlas, comprimento em X (m), hera
P={
'ambulancia':dict(f='ambulancia/ambulance.glb',usa='.',fora_mat='^BASE',tri=6500,S=2048,L=5.7,ext=.03),
'policia':dict(f='policia/police_car.glb',usa='.',fora_mat='headlightglass^',tri=8500,S=2048,L=5.2,ext=.04),
'hilux':dict(f='hilux/hilux_like_pick_up_truck.glb',usa='.',tri=8000,S=2048,L=5.1,ext=.03),
'm725':dict(f='m725/retextured_m725_military_ambulance.glb',usa='.',tri=9e9,S=2048,L=5.2,ext=.01),
'sucata2':dict(f='sucata2/abandoned_junk_car.glb',usa='.',tri=8000,S=2048,L=4.6,ext=.04),
'carro_scan':dict(f='carro_holandes/limpo.glb',usa='.',tri=9000,S=2048,L=4.35,ext=.05),
'corpo_saco':dict(f='corpo_saco/corpo.glb',usa='.',tri=3000,S=1024,L=2.05,ext=.04),
'corpo_coberto':dict(f='corpo_coberto/low_poly_dead_body_covered_game_ready.glb',usa='.',tri=9e9,S=1024,L=2.3,ext=.01),
**{n:dict(f=f'mortos/{n}.glb',usa='.',tri=2600,S=1024,k=1.,ext=.03,z=0) for n in('morto_a','morto_b','morto_c','morto_d','morto_senta','morto_senta_b','morto_senta_c')},
'c_postoq':dict(f='posto_partes/muro.glb',usa='.',tri=9e9,S=2048,L=29.,ext=.03,z=0),'portao_q':dict(f='posto_partes/folha.glb',usa='.',tri=3000,S=1024,L=5.,ext=.03,z=0),
'c_igreja':dict(f='igreja/limpa.glb',usa='.',tri=9500,S=4096,L=10.2,ext=.12,z=0),
'c_farol':dict(f='farol/limpa.glb',usa='.',tri=9000,S=2048,L=9.,ext=.08,z=0),
'c_alojamento':dict(f='alojamento/small_building.glb',usa='.',tri=7000,L=14.6,mat={'Material.002':2048,'Material.003':1024},z=0),
'c_serraria':dict(f='serraria/warehouse_building.glb',usa='.',tri=9e9,L=20.,mat={'20_-_Default':1024,'11_-_Default':1024,'WindowsIndustrial-front_Mat':1024,'WindowsIndustrial-frontDoorclosed_Mat':1024,'WindowsIndustrial-frontDoorOpen_Mat':1024,'WindowsIndustrial-frontSolid-OpenWindows_Mat':1024,'WindowsIndustrial-frontSolid_Mat':1024},z=0),
'c_armazem':dict(f='armazem/lod2.glb',usa='.',tri=9e9,L=25.,mat={'Corrugated_PVC_Grey':1024,'Brick':1024,'Corrugated Plates':1024,'Metal Tiles':512,'Glass':64,'Black Garage Wndow Frame':64,'Garage_Pole':256,'Black Box':64,'Fire Exit Sign':64,'Vent Blue':128,'Eevee Glass':64,'Flood Lamp 2 Warm lsrc (30;25;20)':64},z=0),
'heli':dict(f='helicoptero/limpo.glb',usa='.',fora='dakhel sim',tri=9000,S=2048,L=9.,ext=.05),
'tanque':dict(f='tanque/duplo.glb',usa='.',tri=3200,S=1024,L=5.3),
'cont_a':dict(f='conteiner/a.glb',usa='.',tri=1500,S=1024,L=6.06,ext=.06),'cont_b':dict(f='conteiner/b.glb',usa='.',tri=1500,S=1024,L=6.06,ext=.06),'cont_c':dict(f='conteiner/c.glb',usa='.',tri=1500,S=1024,L=6.06,ext=.06),
'mil_palete':dict(f='suprimentos/x/VV_MilitaryCrate.fbx',usa='.',tri=3600,S=1024,L=2.3,ext=.05),
'mil_airdrop':dict(f='suprimentos/x/VV_airdrop_001.fbx',usa='.',tri=9e9,S=1024,L=1.9),
'mil_bombas':dict(f='suprimentos/x/VV_crate_bomb_rack.fbx',usa='.',tri=3600,S=1024,L=2.1),
'mil_pilha':dict(f='suprimentos/x/VV_ammobox_002.fbx',usa='.',tri=9e9,S=1024,L=1.75),
'mil_obus':dict(f='suprimentos/x/VV_ArtyShellCrateStack.fbx',usa='.',tri=2200,S=1024,L=1.6),
'mil_arma':dict(f='suprimentos/x/VV_WeaponBox3.fbx',usa='.',tri=9e9,S=512,L=1.5),
'mil_bau':dict(f='suprimentos/x/VV_FootLocker.fbx',usa='.',tri=9e9,S=512,L=.95),
'boat_wreck':dict(f='barco/shipwrecked_boat_raw_model.glb',usa='.',tri=5000,S=2048,L=6.6,ext=.05,lente=.1),
'pickup':dict(f='caminhonete/pick_up_truck_improvised_fighting_vehicle.glb',usa='.',fora='machinegun|mg stand|ammo|box',tri=6500,S=2048,L=4.95),
'sedan':dict(f='sucata/sucata.glb',usa='.',tri=8000,S=2048,L=4.45),
'hatch':dict(f='furgao2/x/gltf/gltf.gltf',usa='asset_03',tri=6000,S=2048,L=4.1),
'van':dict(f='furgao2/x/gltf/gltf.gltf',usa='asset_04',tri=7000,S=2048,L=4.25),
'van_hera':dict(f='furgao2/x/gltf/gltf.gltf',usa='asset_04',tri=7000,S=2048,L=4.25,hera=('ivy_0[579]',3400),atlas='van'),
'onibus':dict(f='onibus_paz/paz_652.glb',usa='.',fora='Belts|Panel|SWheel|DriverSeat|Wipers|Glass',tri=13000,S=2048,L=7.15),
# construções: modo mat = mantém UV e materiais (textura ladrilhada fica nítida); L = largura da fachada
'c_fazenda':dict(f='casa_fazenda/farm_house.glb',usa='.',tri=9e9,L=11.4,mat={'Farm_house_D':1024,'House_Side_D':512,'Roof_D':512},z=180),
'c_verde':dict(f='casa_verde/house.glb',usa='.',fora='ground',tri=9e9,L=12.5,mat={'windows':1024,'details':1024,'roof':1024,'walls':2048},z=0),
'c_vila':dict(f='casa_vila/village_house_ussr_cis.glb',usa='.',tri=9e9,L=12.,mat={'material_1':2048,'material_6':512,'material_9':256,'material_11':512},z=180),
'c_tijolo':dict(f='casa_tijolo/rural_brick_house_with_barn_and_chicken_coop.glb',usa='.',tri=9e9,L=11.8,mat={'TT_checker_2048x2048_UV_GRID':512,'UV2_4096x4096_UV_GRID':2048,'UV1_2048x2048_UV_GRID.001':2048},z=180),
'c_hangar':dict(f='hangar/sci_fi_hangar.glb',usa='.',tri=9e9,L=20.,mat={'Hangar1SG':2048,'Hangar1SG1':2048},z=0),
'c_fabrica':dict(f='industrial/old_industrial_building.glb',usa='.',tri=22000,L=11.6,mat={'building_':2048,'building_floor':1024,'building_windows':2048},z=0),
'c_esquina':dict(f='esquina/old_mexican_building_facade_50k_mp.glb',usa='Mexican',tri=6500,L=13.2,mat={'4K_Old_Mexican_House_Facade_IBCwt5':2048},z=0,par180=1),
'c_sorvete':dict(f='sorveteria/city_building_downtown.glb',usa='.',limpa=1,fora=r'\.008$|\.009$|\.010$',tri=9e9,L=22.5,mat={'tfrlcegr_8K_Albedo':1024,'uk2nchalw_2K_Albedo':1024,'tjzjeaaaw_2K_Albedo':1024,'sinobcga_2K_Albedo':1024,'tj4ldakbw_2K_Albedo':512,'vbsieik_2K_Albedo':512,'signn':512,'Translucent_Glass_Gray':64,'material':64,'material_0':64},z=0),
'c_cabana':dict(f='cabana/wooden_house_house_in_the_woods_project.glb',usa='.',tri=9500,L=8.4,mat={'Material':1024,'Material.001':512,'Material.003':1024,'Material.006':512,'Material.007':512,'Material.008':512},z=0),
'c_celeiro':dict(f='celeiro/old_wooden_barn_house_4.glb',usa='.',fora_mat='straw|Pngtree|Wet_ground|Fabric',tri=9e9,L=8.2,mat={'Corrugated_Metal_Roofs':1024,'Wood_Planks':1024,'Wood_Planks_Variation_1':1024},z=0),
'c_posto':dict(f='posto/abandoned_petrol_station.glb',usa='.',fora_mat='Sign_sign_letters|Main_sign',tri=9e9,L=17.77,saia='Ground',duplo='Forecourt_roof',cor={'Glass':(.035,.045,.05,1)},mat={'Forecourt_roof':1024,'Bricks':1024,'Roof':1024,'Ground':1024},z=0),
'c_torre':dict(f='torre/source/ruined_house_3.glb',usa='.',fora_mat='Pngtree',tri=9e9,L=3.1,mat={'Wood Planks':512,'Old wood':512,'Corrugated Metal Roofs.001':512,'wood_trunk_wall':512},z=0),
'c_tenda':dict(f='barracas/camp_props.glb',usa='.',so_mat='Tent_2|Tent_doors_2',tri=3600,S=1024,L=5.4,ext=.04,z=0),
'c_galpao':dict(f='galpao/backyard_utility_shed.glb',usa='.',fora_mat='^material|Slate',tri=3500,L=3.4,mat={'Wood02':1024,'Roof01':1024},z=0),
'c_escombro':dict(f='escombro/abandoned_house.glb',usa='.',raio=5.2,tri=7500,L=8.6,mat={'Material.001':2048},z=0),
'c_casebre':dict(f='casebre/western_town_house_1.glb',usa='House 1_House 1_0',tri=9e9,L=6.4,mat={'House_1':1024},z=0),
'c_garagem':dict(f='garagem/old_garage.glb',usa='.',tri=2600,S=2048,L=5.2,ext=.08,z=0),
}
def act(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C.view_layer.objects.active=o
def limites(L_):
    P_=np.concatenate([np.array([o.matrix_world@v.co for v in o.data.vertices]) for o in L_]); return P_.min(0),P_.max(0)
def canal(m,q): # liga um canal do material direto na emissão
    t=m.node_tree; b=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None); im=None if b or q!='Base Color' else next((n for n in t.nodes if n.type=='TEX_IMAGE' and n.image),None); e=t.nodes.get('EMI') or t.nodes.new('ShaderNodeEmission'); e.name='EMI'; [t.links.remove(l) for l in list(e.inputs[0].links)]
    s=b.inputs[q] if b else None
    if im: t.links.new(im.outputs[0],e.inputs[0])
    elif s and s.is_linked: t.links.new(s.links[0].from_socket,e.inputs[0])
    else: v=s.default_value if s else (0 if q=='Metallic' else .85); e.inputs[0].default_value=tuple(v) if hasattr(v,'__len__') else (v,v,v,1)
    out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output); t.links.new(e.outputs[0],out.inputs[0]); return b,out
def assa(hi,lo,S,nome,ext=.03):
    sc=C.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=1; sc.cycles.use_denoising=False; r=sc.render.bake; r.use_selected_to_active=True; r.cage_extrusion=ext; r.max_ray_distance=ext*2.5; r.margin=10; r.use_clear=True
    lm=D.materials.new('lo'); lm.use_nodes=True; lo.data.materials.clear(); lo.data.materials.append(lm); [setattr(p,'material_index',0) for p in lo.data.polygons]; nd=lm.node_tree.nodes.new('ShaderNodeTexImage'); lm.node_tree.nodes.active=nd
    M={m for o in hi for m in o.data.materials if m}; A={}
    def bake(t,cor=False):
        im=D.images.new('b',S,S,float_buffer=False,alpha=False); im.colorspace_settings.name='sRGB' if cor else 'Non-Color'; nd.image=im; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in hi]; lo.select_set(True); C.view_layer.objects.active=lo
        bpy.ops.object.bake(type=t); a=np.empty(S*S*4,np.float32); im.pixels.foreach_get(a); return a.reshape(S,S,4)
    N=bake('NORMAL')
    for m in M: m.use_nodes=True
    G={}
    for q,c in(('Base Color',1),('Roughness',0),('Metallic',0)): [canal(m,q) for m in M]; G[q]=bake('EMIT',c)
    c=np.ones((S,S,4),np.float32); c[...,:3]=G['Base Color'][...,:3]; n=np.stack([G['Roughness'][...,0],N[...,1],G['Metallic'][...,0]*.75,N[...,0]],2); save(c,f'{X}f_{nome}_a.png'); save(n,f'{X}f_{nome}_n.png'); print('OK atlas',nome,'cor média',c[...,:3].mean().round(3))
def ilhas(o,alvo,seed=3): # sorteia ilhas (folhas) até o alvo de triângulos
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); vis=set(); I=[]
    for f in bm.faces:
        if f.index in vis: continue
        p=[f]; vis.add(f.index); g=[]
        while p:
            a=p.pop(); g.append(a)
            for e in a.edges:
                for b in e.link_faces:
                    if b.index not in vis: vis.add(b.index); p.append(b)
        I.append(g)
    r=np.random.default_rng(seed); r.shuffle(I); I.sort(key=lambda g:-sum(f.calc_area() for f in g)*r.uniform(.4,1.)); n=0; fora=[]
    for g in I:
        k=sum(len(f.verts)-2 for f in g)
        if n+k<=alvo: n+=k
        else: fora+=g
    print('ilhas',len(I),'fica tri',n); bmesh.ops.delete(bm,geom=fora,context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free()
def limpa(o,m=.12): # tira calçada/meio-fio que sobra fora das paredes
    P_=np.array([v.co for v in o.data.vertices if 1.2<v.co.z<2.6]); a,b=np.percentile(P_,.3,0),np.percentile(P_,99.7,0); bm=bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if (p:=f.calc_center_median()).z<(3.4 if 'par180' in P.get(NOME,{}) else .5) and (p.x<a[0]-m or p.x>b[0]+m or p.y<a[1]-m or p.y>b[1]+m)],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free()
def fecha(o): # duas fachadas escaneadas -> quarteirão fechado: tira a calçada, duplica girado 180 e põe laje
    bm=bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z<.45 and f.normal.z>.55],context='FACES')
    n=max(range(4),key=lambda k:sum(f.calc_area() for f in bm.faces if f.normal.dot((Vector((0,-1,0)),Vector((0,1,0)),Vector((1,0,0)),Vector((-1,0,0)))[k])>.8)); print('fachada maior olha para',('-y','+y','+x','-x')[n])
    P_=np.array([v.co for v in bm.verts if v.co.z>1.2]); a,b=np.percentile(P_,.5,0),np.percentile(P_,99.5,0); bm.verts.ensure_lookup_table(); T=Matrix.Translation(Vector((-(a[0]+b[0])/2,-(a[1]+b[1])/2,0))); bmesh.ops.transform(bm,matrix=T,verts=bm.verts); bm.to_mesh(o.data); bm.free()
    q=o.copy(); q.data=o.data.copy(); q.data.transform(Matrix.Rotation(math.pi,4,'Z')); C.scene.collection.objects.link(q); h=float(b[2])*.86; hx,hy=(b[0]-a[0])/2-.05,(b[1]-a[1])/2-.05
    me=D.meshes.new('laje'); ix,iy=hx-.38,hy-.38; me.from_pydata([(-hx,-hy,h),(hx,-hy,h),(hx,hy,h),(-hx,hy,h)]+[(x,y,z) for z in(-.9,.75) for x,y in((-ix,-iy),(ix,-iy),(ix,iy),(-ix,iy))],[],[(0,1,2,3)]+[(4+i,4+(i+1)%4,8+(i+1)%4,8+i) for i in range(4)]); u=me.uv_layers.new(name=o.data.uv_layers[0].name); m=D.materials.new('laje'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.16,.15,.14,1); me.materials.append(m); l=D.objects.new('laje',me); C.scene.collection.objects.link(l); act(o); q.select_set(True); l.select_set(True); bpy.ops.object.join(); print('fechado',ix,iy,'fechado',2*hx,2*hy)
def lente(o,m): # barco escaneado: tira o chão em volta, fica só o contorno do casco
    P_=np.array([v.co for v in o.data.vertices]); q=P_[P_[:,2]>np.percentile(P_[:,2],72)][:,:2]; c0=(q.min(0)+q.max(0))/2; w_,V_=np.linalg.eigh(np.cov((q-q.mean(0)).T)); e=V_[:,1]; f=np.array([-e[1],e[0]]); u=(q-c0)@e; v=(q-c0)@f; u0=(np.percentile(u,.3)+np.percentile(u,99.7))/2; LL=np.ptp(np.percentile(u,[.3,99.7]))/2; v0=(np.percentile(v,1)+np.percentile(v,99))/2; WW=np.ptp(np.percentile(v,[1,99]))/2
    print('OK casco',round(LL*2,2),round(WW*2,2)); bm=bmesh.new(); bm.from_mesh(o.data); R_=[]
    for a in bm.verts:
        p=np.array(a.co[:2])-c0; x=(p@e-u0)/(LL+m); y=p@f-v0
        if abs(x)>1 or abs(y)>WW*(1-abs(x)**2.4)+m: R_.append(a)
    bmesh.ops.delete(bm,geom=R_,context='VERTS'); bm.to_mesh(o.data); bm.free()
def fazer(nome):
    global NOME; NOME=nome
    c=P[nome]; reset(); p=F+c['f']; (bpy.ops.import_scene.gltf if not p.endswith('fbx') else bpy.ops.wm.fbx_import)(filepath=p); M=[o for o in D.objects if o.type=='MESH']
    for o in M: w=o.matrix_world.copy(); o.parent=None; o.data=o.data.copy(); o.data.transform(w); o.matrix_world=Matrix(); w.determinant()<0 and o.data.flip_normals()
    hi=[o for o in M if re.search(c['usa'],o.name) and not re.search(c.get('fora','$^'),o.name)]; he=[o for o in M if c.get('hera') and re.search(c['hera'][0],o.name)]; a,b=limites(hi)
    if 'fora_mat' in c or 'so_mat' in c: # filtra por material
        N_=lambda o:' '.join(m.name for m in o.data.materials if m)
        hi=[o for o in hi if not('fora_mat' in c and re.search(c['fora_mat'],N_(o))) and ('so_mat' not in c or re.search(c['so_mat'],N_(o)))]; a,b=limites(hi)
    if 'raio' in c: # tábuas soltas longe da casa saem
        m0=(a+b)/2; Z=lambda o:np.array([v.co for v in o.data.vertices]).mean(0); hi=[o for o in hi if np.abs((Z(o)-m0)[:2]).max()<c['raio']]; a,b=limites(hi)
    T=Matrix.Translation(Vector((-(a[0]+b[0])/2,-(a[1]+b[1])/2,-a[2]))); d=b-a
    if d[1]>d[0] and 'z' not in c: T=Matrix.Rotation(math.pi/2,4,'Z')@T; d=d[[1,0,2]]
    if c.get('z'): T=Matrix.Rotation(math.radians(c['z']),4,'Z')@T; d=d[[1,0,2]] if c['z']%180 else d
    k=c.get('k') or c['L']/d[0]; T=Matrix.Scale(k,4)@T; [o.data.transform(T) for o in hi+he]; [D.objects.remove(o) for o in M if o not in hi+he]
    L=[]
    for o in hi: q=o.copy(); q.data=o.data.copy(); C.scene.collection.objects.link(q); L.append(q)
    lo=join(L); lo.name='lo'; act(lo); lo.data.has_custom_normals and bpy.ops.mesh.customdata_custom_splitnormals_clear(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0008); bpy.ops.object.mode_set(mode='OBJECT'); n=tris(lo)
    if n>c['tri']: m=lo.modifiers.new('d','DECIMATE'); m.ratio=c['tri']/n; bpy.ops.object.modifier_apply(modifier='d')
    if c.get('par180'): fecha(lo)
    if 'lente' in c: lente(lo,c['lente'])
    if c.get('par180') or c.get('limpa'): limpa(lo)
    if c.get('saia'): # borda do piso desce 60 cm e entra na terra
        gi=next(i for i,m in enumerate(lo.data.materials) if m.name==c['saia']); bm=bmesh.new(); bm.from_mesh(lo.data); E_=[e for e in bm.edges if len([f for f in e.link_faces if f.material_index==gi])==1 and all(f.material_index==gi for f in e.link_faces)]; ex=bmesh.ops.extrude_edge_only(bm,edges=E_)
        ul=bm.loops.layers.uv.active
        for v in ex['geom']:
            if isinstance(v,bmesh.types.BMVert):
                v.co.z-=.6
                for l in v.link_loops: l[ul].uv.x+=.034; l[ul].uv.y+=.034
        bm.to_mesh(lo.data); bm.free(); print('OK saia',len(E_))
    if c.get('duplo'): # chapa vista por baixo: face nos dois lados
        gi={i for i,m in enumerate(lo.data.materials) if m.name.startswith(c['duplo'])}; bm=bmesh.new(); bm.from_mesh(lo.data); d_=bmesh.ops.duplicate(bm,geom=[f for f in bm.faces if f.material_index in gi]); F_=[f for f in d_['geom'] if isinstance(f,bmesh.types.BMFace)]; bmesh.ops.reverse_faces(bm,faces=F_)
        for v in {v for f in F_ for v in f.verts}: v.co.z-=.02
        bm.to_mesh(lo.data); bm.free()
    for mn,cr in c.get('cor',{}).items():
        m=D.materials[mn]; b_=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b_.inputs['Base Color'].default_value=cr; b_.inputs['Roughness'].default_value=.25
    if c.get('mat'):
        act(lo); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38),keep_sharp_edges=False) # normal por ângulo: sem isto a parede vira massinha
        for m in list(lo.data.materials):
            q=next((v for a,v in c['mat'].items() if m.name==a),512); nm=f'f_{nome[2:]}_{list(c["mat"]).index(m.name) if m.name in c["mat"] else 10+list(lo.data.materials).index(m)}'; pack(m,q,nm); m.name=nm; print('MAT',m.name)
        [D.objects.remove(o) for o in hi]; lo.data.uv_layers[0].name='UVMap'; [lo.data.uv_layers.remove(lo.data.uv_layers[-1]) for _ in range(len(lo.data.uv_layers)-1)]; ao(lo,dist=2.5); fim(nome,lo,[]); return
    while len(lo.data.uv_layers): lo.data.uv_layers.remove(lo.data.uv_layers[0])
    lo.data.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0025); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40)); print(nome,'tri',n,'->',tris(lo),'dim',(d*k).round(2))
    for m in list(lo.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    [setattr(o,'hide_render',True) for o in he]; at=c.get('atlas')
    if not at: assa(hi,lo,c['S'],nome,c.get('ext',.03))
    [D.objects.remove(o) for o in hi]; C.scene.render.bake.use_selected_to_active=False; act(lo); ao(lo); m=D.materials.new('f_'+(at or nome)); lo.data.materials.clear(); lo.data.materials.append(m); cut=[]
    if he:
        h=join(he); ilhas(h,c['hera'][1]); mt=next(m for m in h.data.materials if 'Mi_015' in m.name); h.data.materials.clear(); h.data.materials.append(mt); [setattr(p,'material_index',0) for p in h.data.polygons]; pack(mt,512,'f_hera'); mt.name='f_hera'; cut=['f_hera']
        while len(h.data.color_attributes): h.data.color_attributes.remove(h.data.color_attributes[0])
        h.data.uv_layers[0].name='UVMap'; ca=h.data.color_attributes.new(lo.data.color_attributes[0].name,lo.data.color_attributes[0].data_type,lo.data.color_attributes[0].domain); ca.data.foreach_set('color',np.ones(len(ca.data)*4,np.float32)*.85); lo=join([lo,h])
    fim(nome,lo,cut)
def fim(nome,lo,cut):
    lo.name=nome; export(lo,O+nome+'.glb'); a,b=limites([lo]); d=b-a; json.dump({nome:{'d':[round(float(d[0]),2),round(float(d[2]),2),round(float(d[1]),2)],'cut':cut}},open(f'{R}/src_assets/meta_m_{nome}.json','w')); print('OK',nome,tris(lo),d.round(2))
if os.path.basename(__file__) in " ".join(sys.argv): [fazer(n) for n in sys.argv[sys.argv.index("--")+1:]]
