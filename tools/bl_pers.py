"""Personagem baixado -> src_assets/<nome>_2.blend no padrão do jogo: olhando para -Y, em metros, ossos com nome UE, uma malha por peça (material = textura).
blender -b -P bl_pers.py -- moca|fazendeiro"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh,math,numpy as np
from mathutils import Matrix,Vector
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); D=bpy.data; C=bpy.context; F=R+'/src_assets/dl/fab/'; X=R+'/src_assets/pers/'; os.makedirs(X,exist_ok=True); N=sys.argv[sys.argv.index('--')+1]
FI=('thumb','index','middle','ring','pinky')
PAI={'pelvis':None,'spine_01':'pelvis','spine_02':'spine_01','spine_03':'spine_02','neck_01':'spine_03','head':'neck_01'}
for s in 'lr':
    PAI.update({f'clavicle_{s}':'spine_03',f'upperarm_{s}':f'clavicle_{s}',f'lowerarm_{s}':f'upperarm_{s}',f'lowerarm_twist_01_{s}':f'lowerarm_{s}',f'hand_{s}':f'lowerarm_{s}',f'thigh_{s}':'pelvis',f'calf_{s}':f'thigh_{s}',f'foot_{s}':f'calf_{s}',f'ball_{s}':f'foot_{s}'})
    for f in FI: PAI.update({f'{f}_01_{s}':f'hand_{s}',f'{f}_02_{s}':f'{f}_01_{s}',f'{f}_03_{s}':f'{f}_02_{s}'})
FILHO={'pelvis':'spine_01','spine_01':'spine_02','spine_02':'spine_03','spine_03':'neck_01','neck_01':'head'}
for s in 'lr': FILHO.update({f'clavicle_{s}':f'upperarm_{s}',f'upperarm_{s}':f'lowerarm_{s}',f'lowerarm_{s}':f'hand_{s}',f'hand_{s}':f'middle_01_{s}',f'thigh_{s}':f'calf_{s}',f'calf_{s}':f'foot_{s}',f'foot_{s}':f'ball_{s}'}); FILHO.update({f'{f}_0{i}_{s}':f'{f}_0{i+1}_{s}' for f in FI for i in(1,2)})
def esqueleto(H): # H: nome -> ponto da junta
    a=D.armatures.new('Rig'); rg=D.objects.new('Rig',a); C.scene.collection.objects.link(rg); C.view_layer.objects.active=rg; bpy.ops.object.mode_set(mode='EDIT'); E={}
    for n in PAI:
        b=a.edit_bones.new(n); b.head=H[n]; c=FILHO.get(n); t=Vector(H[c]) if c else None
        if t is None or (t-b.head).length<.005: d=(b.head-Vector(H[PAI[n]])) if PAI[n] else Vector((0,0,1)); d=Vector((0,0,1)) if n=='head' else (Vector((0,-1,0)) if n.startswith('ball') else d); t=b.head+d.normalized()*(.12 if n=='head' else .03)
        b.tail=t; E[n]=b
    for n,p in PAI.items():
        if p: E[n].parent=E[p]
    bpy.ops.object.mode_set(mode='OBJECT'); return rg
def pesos(o,W,rg): # W[i]={osso:peso}
    o.vertex_groups.clear(); G={}
    for i,w in enumerate(W):
        w=sorted(((k,x) for k,x in w.items() if x>1e-4),key=lambda t:-t[1])[:4]; s=sum(x for _,x in w) or 1
        for n,x in w or [('pelvis',1)]:
            if n not in G: G[n]=o.vertex_groups.new(name=n)
            G[n].add([i],x/s,'REPLACE')
    o.modifiers.clear(); o.parent=rg; m=o.modifiers.new('Rig','ARMATURE'); m.object=rg
def le_pesos(o,mapa):
    g={x.index:mapa(x.name) for x in o.vertex_groups}; W=[]
    for v in o.data.vertices:
        w={}
        for x in v.groups: w[g[x.group]]=w.get(g[x.group],0)+x.weight
        W.append(w)
    return W
def acaba(o,n):
    o.name=n; o.data.name=n; o.data.materials.clear(); o.data.materials.append(D.materials.new(n))
    for p in o.data.polygons: p.material_index=0; p.use_smooth=True
    if any(len(p.vertices)>4 for p in o.data.polygons): m=o.modifiers.new('t','TRIANGULATE'); C.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='t')
def separa(o,grupos): # grupos: nome -> materiais
    sai={}
    for n,ms in grupos.items():
        q=o.copy(); q.data=o.data.copy(); C.scene.collection.objects.link(q); ix={i for i,m in enumerate(q.data.materials) if m and m.name in ms}; bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index not in ix],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(q.data); bm.free(); acaba(q,n); sai[n]=q
    D.objects.remove(o); return sai
def assenta(ob,T):
    for o in ob: w=T@o.matrix_world; o.parent=None; o.data.transform(w); o.matrix_world=Matrix(); (o.data.flip_normals() if w.determinant()<0 else None)
def grava(nome,rg):
    for o in list(D.objects):
        if o!=rg and not(o.type=='MESH' and o.parent==rg): D.objects.remove(o)
    print('OK',nome,[(o.name,sum(len(p.vertices)-2 for p in o.data.polygons)) for o in D.objects if o.type=='MESH'],'alt',round(max(v.co.z for o in D.objects if o.type=='MESH' for v in o.data.vertices),2)); bpy.ops.wm.save_as_mainfile(filepath=R+f'/src_assets/{nome}_2.blend')
if N=='moca':
    bpy.ops.wm.open_mainfile(filepath=F+'moca/x/girl.blend'); o=D.objects['civilian_girl']; r=D.objects['root']; T=Matrix.Scale(.895,4); H={b.name:T@r.matrix_world@b.head_local for b in r.data.bones}; par={b.name:b.parent.name if b.parent else None for b in r.data.bones}
    def mp(n):
        while n and n not in PAI: n=par.get(n)
        return n or 'pelvis'
    W=le_pesos(o,mp); assenta([o],T); rg=esqueleto(H); pesos(o,W,rg); separa(o,{'moca_roupa':['body'],'moca_pele':['body_skin'],'moca_cabeca':['head','head_eyes'],'moca_cabelo':['hair'],'moca_cilio':['eyelashes']}); grava('moca',rg)
if N=='fazendeiro':
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=F+'fazendeiro/x/f.glb'); r=next(o for o in D.objects if o.type=='ARMATURE'); par={b.name:b.parent.name if b.parent else None for b in r.data.bones}; B={b.name:b for b in r.data.bones}; T=Matrix.Scale(.2065,4)
    M={'root.x':'pelvis','spine_01.x':'spine_01','spine_02.x':'spine_03','neck.x':'neck_01','head.x':'head','c_root_bend.x':'pelvis'}
    for s in 'lr':
        M.update({f'shoulder.{s}':f'clavicle_{s}',f'c_arm_twist_offset.{s}':f'upperarm_{s}',f'arm_twist.{s}':f'upperarm_{s}',f'arm_stretch.{s}':f'upperarm_{s}',f'forearm_stretch.{s}':f'lowerarm_{s}',f'forearm_twist.{s}':f'lowerarm_twist_01_{s}',f'hand.{s}':f'hand_{s}',f'thigh_twist.{s}':f'thigh_{s}',f'thigh_stretch.{s}':f'thigh_{s}',f'leg_stretch.{s}':f'calf_{s}',f'leg_twist.{s}':f'calf_{s}',f'foot.{s}':f'foot_{s}',f'toes_01.{s}':f'ball_{s}'})
        for f in FI:
            for i in(1,2,3): M[f'c_{f}{i}.{s}']=f'{f}_0{i}_{s}'
            M[f'{f}1.{s}']=f'{f}_01_{s}'; M[f'c_{f}1_base.{s}']=f'hand_{s}'
    lim=lambda n:n.rsplit('_',1)[0]
    def mp(n):
        while n and lim(n) not in M: n=par.get(n)
        return M[lim(n)] if n else 'pelvis'
    H={}; J={lim(n):T@r.matrix_world@b.head_local for n,b in B.items()}
    for a,b in M.items():
        if a in J and (b not in H or a.startswith(('c_arm','thigh_twist','leg_stretch','root'))): H[b]=J[a]
    for s in 'lr': H[f'hand_{s}']=J.get(f'hand.{s}',H.get(f'hand_{s}'))
    H['spine_02']=(H['spine_01']+H['spine_03'])/2; H['pelvis']=H['pelvis']-Vector((0,0,.05)); print('falta',[n for n in PAI if n not in H]); print({n:[round(x,2) for x in H[n]] for n in PAI if n[-2:]!='_r'})
    NM={'Object_8':'faz_pele','Object_10':'faz_olho','Object_13':'faz_bigode','Object_15':'faz_chapeu','Object_17':'faz_sapato','Object_21':'faz_camisa','Object_6':'faz_calca'}; L=[]
    for k,n in NM.items(): o=D.objects[k]; W=le_pesos(o,mp); mt=o.data.materials[0].name; L.append((o,W,n,mt))
    assenta([l[0] for l in L],T)
    for im in D.images: # texturas embutidas
        if im.size[0]: im.filepath_raw=X+f'faz_{im.name}.png'; im.file_format='PNG'; im.save()
    for m in D.materials:
        if m.use_nodes: print('MAT',m.name,[(l.from_node.image.name,l.to_socket.name,l.to_node.type) for l in m.node_tree.links if l.from_node.type=='TEX_IMAGE'])
    rg=esqueleto(H)
    for o,W,n,_ in L:
        if n=='faz_pele': # a cabeça vira peça separada: some em primeira pessoa e as mãos ficam
            cb=[sum(w.get(k,0) for k in('head','neck_01'))/(sum(w.values()) or 1)>.6 for w in W]; o.data.materials.append(D.materials.new('cab'))
            for p in o.data.polygons: p.material_index=1 if all(cb[v] for v in p.vertices) else 0
            pesos(o,W,rg); m0,m1=[m.name for m in o.data.materials]; separa(o,{'faz_pele':[m0],'faz_cabeca':[m1]}); continue
        pesos(o,W,rg); acaba(o,n); pesos(o,W,rg)
    grava('fazendeiro',rg)
if N=='jaqueta': # boneco estático: esqueleto medido no corpo, pesos por calor no corpo nu e passados para a roupa; mãos (de luva) vêm do Quantum
    bpy.ops.wm.open_mainfile(filepath=R+'/src_assets/pers/mod.blend'); K=.945
    H={'pelvis':(0,.045,1.02),'spine_01':(0,.03,1.09),'spine_02':(0,.03,1.22),'spine_03':(0,.045,1.36),'neck_01':(0,.07,1.60),'head':(0,.015,1.70),'clavicle_l':(.03,.03,1.53),'upperarm_l':(.225,.075,1.51),'lowerarm_l':(.302,.085,1.235),'hand_l':(.322,-.04,1.005),'thigh_l':(.11,.02,1.0),'calf_l':(.145,.01,.55),'foot_l':(.165,.05,.12),'ball_l':(.20,-.10,.03)}
    H={k:Vector(v) for k,v in H.items()}; H['lowerarm_twist_01_l']=(H['lowerarm_l']+H['hand_l'])/2; H.update({k[:-1]+'r':Vector((-v.x,v.y,v.z)) for k,v in H.items() if k.endswith('_l')})
    with D.libraries.load(R+'/src_assets/q_2.blend') as (a,b): b.objects=['corpo','Rig','cabeca','olho','cilio','bone_']
    qc,qr,*rosto=[o for o in b.objects]; [C.scene.collection.objects.link(o) for o in(qc,qr,*rosto)]; C.view_layer.update(); Q={x.name:qr.matrix_world@x.head_local for x in qr.data.bones}
    def quadro_(f,a): f=f.normalized(); a=(a-f*a.dot(f)).normalized(); return Matrix((f,a,f.cross(a))).transposed()
    TM={}
    for s,k in(('l',1),('r',-1)):
        A=quadro_(Q[f'middle_01_{s}']-Q[f'hand_{s}'],Q[f'index_01_{s}']-Q[f'pinky_01_{s}']); T_=quadro_(Vector((.03*k,-.36,-.93)),Vector((-.18*k,-1,.36))); M=(T_@A.transposed()).to_4x4()@Matrix.Scale(1.06,4); TM[s]=Matrix.Translation(H[f'hand_{s}'])@M@Matrix.Translation(-Q[f'hand_{s}'])
        for f in FI:
            for i in(1,2,3): n=f'{f}_0{i}_{s}'; H[n]=TM[s]@Q[n]
    def mq(n):
        if n in PAI and not n.startswith(('upperarm','clavicle')): return n
        if 'metacarpal' in n: return 'hand_'+n[-1]
        if n.startswith('lowerarm'): return 'lowerarm_twist_01_'+n[-1]
        return 'X'
    Wq=le_pesos(qc,mq); bm=bmesh.new(); bm.from_mesh(qc.data); bm.transform(qc.matrix_world); bm.verts.ensure_lookup_table(); fora=[]
    for v in bm.verts:
        s='l' if v.co.x>0 else 'r'; dist=(v.co-Q[f'hand_{s}']).dot((Q[f'middle_01_{s}']-Q[f'hand_{s}']).normalized())
        if Wq[v.index].get('X',0)>.3 or dist<-.06: fora.append(v)
    fica=[v.index for v in bm.verts if v not in set(fora)]
    for v in bm.verts: v.co=TM['l' if v.co.x>0 else 'r']@v.co
    bmesh.ops.delete(bm,geom=fora,context='VERTS'); lum=D.meshes.new('jaq_luva'); bm.to_mesh(lum); bm.free(); lu=D.objects.new('jaq_luva',lum); C.scene.collection.objects.link(lu); Wl=[{k:x for k,x in Wq[i].items() if k!='X'} for i in fica]
    Wr=[]; mv=H['head']*K-Q['head']+Vector((0,.012,.004)) # rosto real do Quantum no corpo de jaqueta
    for o in rosto:
        w=le_pesos(o,lambda n:'head' if n in('head','neck_02') else 'neck_01' if n=='neck_01' else 'spine_03'); Wr.append(w); m=o.matrix_world.copy(); o.parent=None; o.modifiers.clear(); o.data.transform(Matrix.Translation(mv)@m); o.matrix_world=Matrix()
        for v in o.data.vertices: # o pescoço inclina até a gola
            k=min(max((H['head'].z*K-.01-v.co.z)/.12,0),1.6); v.co.y+=k*.022; c0=Vector((0,.05,0)); e=1+.42*max(0,k-.25); v.co.x*=e; v.co.y=c0.y+(v.co.y-c0.y)*(1+.25*max(0,k-.25))
    D.objects.remove(qc); D.objects.remove(qr); E=Matrix.Scale(K,4); H={k:E@v for k,v in H.items()}
    nu=D.objects['N_M_Body1_Inst_0']; pecas={'J_M_Belt_0':('jaq_cinto',.35),'J_M_blazer_0':('jaq_jaqueta',.75),'J_M_pant_0':('jaq_calca',.9),'J_M_shirt2_0':('jaq_camisa',1),'J_M_shoes_0':('jaq_bota',1)}; cab=next(o for o in D.objects if o.name.startswith('J_MaterialInst'))
    assenta([nu,lu,cab]+[D.objects[k] for k in pecas],E); rg=esqueleto(H)
    for x in rg.data.bones: x.use_deform=not x.name.startswith(FI)
    bpy.ops.object.select_all(action='DESELECT'); bm=bmesh.new(); bm.from_mesh(nu.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0004); bm.to_mesh(nu.data); bm.free()
    nu.select_set(True); rg.select_set(True); C.view_layer.objects.active=rg; bpy.ops.object.parent_set(type='ARMATURE_AUTO'); Wn=le_pesos(nu,lambda n:n); print('OK calor, sem peso:',sum(1 for w in Wn if not w),len(Wn))
    from mathutils.kdtree import KDTree
    kd=KDTree(len(Wn)); [kd.insert(v.co,i) for i,v in enumerate(nu.data.vertices) if Wn[i]]; kd.balance()
    ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1))
    def suave(o,W,n):
        viz=[[] for _ in W]
        for e in o.data.edges: a,b=e.vertices; viz[a].append(b); viz[b].append(a)
        for _ in range(n):
            N2=[]
            for i,w in enumerate(W):
                s=dict((k,x*.5) for k,x in w.items())
                for j in viz[i]:
                    for k,x in W[j].items(): s[k]=s.get(k,0)+x*.5/len(viz[i])
                N2.append(s if viz[i] else w)
            W=N2
        return W
    for k,(n,dz) in pecas.items():
        o=D.objects[k]
        if dz<1: m=o.modifiers.new('d','DECIMATE'); m.ratio=dz; C.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
        W=[]
        for v in o.data.vertices:
            w={}
            for co,i,d in kd.find_n(v.co,6):
                for b_,x in Wn[i].items(): w[b_]=w.get(b_,0)+x/(d+.004)
            t=sum(w.values()); w={b_:x/t for b_,x in w.items()}
            if n in('jaq_jaqueta','jaq_camisa'): # gola fica no tronco; barra da jaqueta segue o quadril mais que a coxa
                w['spine_03']=w.get('spine_03',0)+w.pop('neck_01',0)+w.pop('head',0)
                for s in 'lr':
                    if f'thigh_{s}' in w: q=w[f'thigh_{s}']*.5; w[f'thigh_{s}']-=q; w['pelvis']=w.get('pelvis',0)+q
            W.append(w)
        W=suave(o,W,6 if n!='jaq_bota' else 1); pesos(o,W,rg); acaba(o,n); pesos(o,W,rg)
    m=cab.modifiers.new('d','DECIMATE'); m.ratio=.42; C.view_layer.objects.active=cab; bpy.ops.object.modifier_apply(modifier='d'); W=[]
    for v in cab.data.vertices: z=v.co.z/K-v.co.y/K*.55; h=ss(1.60,1.70,z); nk=ss(1.545,1.62,v.co.z/K)*(1-h); W.append({'head':h,'neck_01':nk,'spine_03':1-h-nk})
    pesos(cab,W,rg); acaba(cab,'jaq_cabeca'); pesos(cab,W,rg); pesos(lu,Wl,rg); acaba(lu,'jaq_luva'); pesos(lu,Wl,rg)
    for x in rg.data.bones: x.use_deform=True
    for o,w in zip(rosto,Wr): n='dv_'+o.name.split('.')[0]; pesos(o,w,rg); acaba(o,n); pesos(o,w,rg)
    D.objects.remove(nu); grava('jaqueta',rg)
if N=='elias': # soldado da 2a guerra (Patromes, CC-BY) sem capacete, fuzil nem insígnia: casaco de lã, polaina e bota; gorro feito aqui sobre a cabeça dele
    bpy.ops.wm.open_mainfile(filepath=F+'ww2/ww2_soldier_blend.blend',use_scripts=False); r=D.objects['Armature']; par={b.name:b.parent.name if b.parent else None for b in r.data.bones}
    for o in D.objects: (o.animation_data_clear() if o.animation_data else None)
    J={b.name:r.matrix_world@b.head_local for b in r.data.bones}; M={'CC_Base_Hip':'pelvis','CC_Base_Pelvis':'pelvis','CC_Base_BoneRoot':'pelvis','CC_Base_Waist':'spine_01','CC_Base_Spine01':'spine_02','CC_Base_Spine02':'spine_03','CC_Base_NeckTwist01':'neck_01','CC_Base_Head':'head'}
    for s in 'lr':
        X_='CC_Base_'+s.upper()+'_'; M.update({X_+a:f'{b}_{s}' for a,b in dict(Clavicle='clavicle',Upperarm='upperarm',Forearm='lowerarm',ForearmTwist02='lowerarm_twist_01',Hand='hand',Thigh='thigh',Calf='calf',Foot='foot',ToeBase='ball').items()})
        for a,f in(('Thumb','thumb'),('Index','index'),('Mid','middle'),('Ring','ring'),('Pinky','pinky')):
            for i in(1,2,3): M[f'{X_}{a}{i}']=f'{f}_0{i}_{s}'
    print('sem osso',[k for k in M if k not in J],[k for k in J if 'Hand' in k or 'Forearm' in k or 'Index' in k])
    def mp(n):
        while n and n not in M: n=par.get(n)
        return M.get(n,'pelvis')
    H={b:J[a] for a,b in M.items() if a in J and a not in('CC_Base_BoneRoot','CC_Base_Pelvis')}
    # cada peça: objeto, materiais, quadro do atlas [x,y,tamanho] em UV, fração de triângulos
    Q={'eli_casaco':('Vest',{'Vest_1__Vest_1__0_4':(0,0,1)},.62),'eli_cinto':('Vest',{'Vest_1__Vest_1__0_1':(0,0,.5),'Vest_1__Vest_1__0_0':(.5,0,.5)},.6),'eli_calca':('Pants',{'textile':(0,0,1)},.62),
       'eli_bota':('Boots',{'default20':(0,0,.5),'default21':(.5,0,.5),'default22':(0,.5,.5),'default23':(.5,.5,.5)},.34),'eli_mao':('CC_Base_Body',{'Std_Skin_Arm':(0,0,1),'Std_Nails':(.38,.01,.23)},1),
       'eli_cabeca':('CC_Base_Body',{'Std_Skin_Head':(0,0,1)},.8),'eli_peito':('CC_Base_Body',{'Std_Skin_Body':(0,0,1)},1),'eli_cilio':('CC_Base_Body',{'Std_Eyelash':(0,0,1)},1),'eli_olho':('CC_Base_Eye',{'Std_Eye_L':(0,0,1),'Std_Eye_R':(0,0,1)},1)}
    R2=[]
    for n,(ob,ms,dz) in Q.items():
        o=D.objects[ob].copy(); o.data=o.data.copy(); C.scene.collection.objects.link(o); w=o.matrix_world.copy(); o.modifiers.clear(); o.parent=None; o.data.transform(w); o.matrix_world=Matrix()
        if o.data.shape_keys: o.shape_key_clear()
        nm=[m.name if m else '' for m in o.data.materials]; uv=o.data.uv_layers.active.data; faixa=[9,-9]
        for p in o.data.polygons:
            q=ms.get(nm[p.material_index])
            if q:
                for l in p.loop_indices: u=uv[l].uv; faixa=[min(faixa[0],*u),max(faixa[1],*u)]; uv[l].uv=(q[0]+q[2]*(u[0]%1 if u[0]!=1 else 1),q[1]+q[2]*(u[1]%1 if u[1]!=1 else 1))
        bm=bmesh.new(); bm.from_mesh(o.data); fora=[f for f in bm.faces if nm[f.material_index] not in ms]
        if n=='eli_mao':
            for f in bm.faces:
                c=f.calc_center_median(); s='l' if c.x>0 else 'r'; ax=(H[f'middle_01_{s}']-H[f'hand_{s}']).normalized()
                if f not in fora and (c-H[f'hand_{s}']).dot(ax)<-.10: fora.append(f)
        if n=='eli_peito': fora+=[f for f in bm.faces if f not in fora and ((c:=f.calc_center_median()).z<1.455 or abs(c.x)>.085)]
        bmesh.ops.delete(bm,geom=list(set(fora)),context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free()
        if n in('eli_casaco','eli_calca','eli_mao'):
            bm=bmesh.new(); bm.from_mesh(o.data); a_=len(bm.verts); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0012 if n!='eli_mao' else .0002); print('SOLDA',n,a_,len(bm.verts),'bordas',sum(1 for x in bm.edges if x.is_boundary)); bm.to_mesh(o.data); bm.free()
        if dz<1: m=o.modifiers.new('d','DECIMATE'); m.ratio=dz; C.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
        W=le_pesos(o,mp)
        if n in('eli_casaco','eli_calca'):
            viz=[set() for _ in W]
            for x in o.data.edges: a_,b_=x.vertices; viz[a_].add(b_); viz[b_].add(a_)
            from mathutils.kdtree import KDTree
            kd=KDTree(len(W)); [kd.insert(v.co,v.index) for v in o.data.vertices]; kd.balance()
            for v in o.data.vertices: viz[v.index].update(i for _,i,_ in kd.find_range(v.co,.012) if i!=v.index) # camadas coladas andam juntas
            for _ in range(7):
                N2=[]
                for w,q in zip(W,viz):
                    s={k:x*.45 for k,x in w.items()}
                    for j in q:
                        for k,x in W[j].items(): s[k]=s.get(k,0)+x*.55/len(q)
                    N2.append(s if q else w)
                W=N2
        R2.append((o,W,n)); print('PECA',n,len(o.data.polygons),'uv',[round(x,2) for x in faixa])
    # gorro: raio da cabeça visto de dentro, alisado, com barra dobrada
    from mathutils.bvhtree import BVHTree
    cab=next(o for o,_,n in R2 if n=='eli_cabeca'); T_=BVHTree.FromPolygons([v.co for v in cab.data.vertices],[p.vertices[:] for p in cab.data.polygons]); c0=Vector((0,.012,1.70)); NT,NF=56,20
    topo=max(v.co.z for v in cab.data.vertices); print('topo',topo,'olho',[round(x,3) for x in J['CC_Base_L_Eye']]); Rr=np.zeros((NF+1,NT)); lim_=np.zeros(NT); Dr=np.zeros((NF+1,NT,3))
    for t in range(NT):
        a=2*math.pi*t/NT; fy=-math.cos(a); z0=1.708+.014*max(-fy,0)-.040*max(fy,0) # testa mais alta, nuca mais baixa
        e0=math.atan2(z0-c0.z,.095); lim_[t]=e0
        for f in range(NF+1):
            e=e0+(math.pi/2-e0)*f/NF; d=Vector((math.sin(a)*math.cos(e),fy*math.cos(e),math.sin(e))); Dr[f,t]=d; h=T_.ray_cast(c0+d*.3,-d,.3); Rr[f,t]=.3-h[3] if h[0] else .1
    med=np.median(np.stack([np.roll(Rr,k,1) for k in range(-4,5)]),0)
    for _ in range(4): med=(med+np.roll(med,1,1)+np.roll(med,-1,1))/3; med[1:-1]=(med[1:-1]*2+med[:-2]+med[2:])/4
    med=np.maximum(med,Rr-.012); alto=med[NF-5].mean()
    for i in range(NF-5,NF+1): k=(i-NF+5)/5; med[i]=med[i]*(1-k)+(alto-.004*k)*k # copa redonda, sem bico
    V=[]; UV=[]; perfil=[(0,.001),(0,.012)]+[(f,.0125 if f<=5 else .0065+.009*math.sin(math.pi*min(f/NF,1)*.5)**2) for f in range(1,NF+1)]; perfil.insert(7,(5.15,.0065)) # borda, dobra, copa
    for f,g in perfil:
        i=min(int(f),NF-1); k=f-i
        for t in range(NT+1): u=t%NT; d=Dr[i,u]*(1-k)+Dr[i+1,u]*k; q=med[i,u]*(1-k)+med[i+1,u]*k; p=c0+Vector(d)*(q+g); p.y+=.010*(f/NF); V.append(p)
        UV.append(f/NF)
    F_=[(j*(NT+1)+t,j*(NT+1)+t+1,(j+1)*(NT+1)+t+1,(j+1)*(NT+1)+t) for j in range(len(perfil)-1) for t in range(NT)]; me=D.meshes.new('eli_gorro'); me.from_pydata(V,[],F_); ul=me.uv_layers.new(name='uv').data
    for p in me.polygons:
        for l in p.loop_indices: v=me.loops[l].vertex_index; ul[l].uv=((v%(NT+1))/NT,(v//(NT+1))/(len(perfil)-1))
    go=D.objects.new('eli_gorro',me); C.scene.collection.objects.link(go); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if sum(f.normal.dot(f.calc_center_median()-c0) for f in bm.faces)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.to_mesh(me); bm.free(); R2.append((go,[{'head':1.} for _ in V],'eli_gorro'))
    m=cab.data; m.calc_loop_triangles(); np.savez(X+'eli_cab.npz',uv=np.array([[m.uv_layers.active.data[l].uv[:] for l in t.loops] for t in m.loop_triangles]),p=np.array([[m.vertices[v].co[:] for v in t.vertices] for t in m.loop_triangles]))
    H['lowerarm_twist_01_l']=(H['lowerarm_l']+H['hand_l'])/2; H['lowerarm_twist_01_r']=(H['lowerarm_r']+H['hand_r'])/2; print('falta',[n for n in PAI if n not in H]); rg=esqueleto(H)
    for o,W,n in R2: pesos(o,W,rg); acaba(o,n); pesos(o,le_pesos(o,lambda x:x) if len(W)!=len(o.data.vertices) else W,rg)
    grava('elias',rg)
def punho_manga(co,bra,W,A,B,s): # manga justa, centrada no antebraço, com punho de malha que acaba antes da junta: a mão dobra sem rasgar nem abrir o tecido
    ab=B-A; lg=np.linalg.norm(ab); u=ab/lg; t=(co-A)@u/lg; k=(t>-.05)&(np.sign(co[:,0])==np.sign(A[0]))&(bra>.5)&(np.linalg.norm(co-A-np.outer(t*lg,u),axis=1)<.12); T=t[k]; r=co[k]-A-np.outer(T*lg,u); te=np.quantile(T,.995); g=np.linspace(0,te,30); c=[]; m=[]
    for x in g:
        w=np.exp(-((T-x)/.05)**2); c.append((r*w[:,None]).sum(0)/w.sum())
    c=np.array(c); C_=np.stack([np.interp(T,g,c[:,i]) for i in range(3)],1); r2=r-C_; rn=np.linalg.norm(r2,axis=1)
    for x in g: w=np.exp(-((T-x)/.05)**2); m.append((rn*w).sum()/w.sum())
    M=np.interp(T,g,m); q=np.clip((T+.05)/.45,0,1); q=q*q*(3-2*q); alvo=np.interp(T/te,[0,.35,.62,.80,.86,1],[.050,.046,.041,.0365,.0335,.0335]); solto=np.interp(T/te,[0,.6,.82,1],[1,.85,.35,.22]) # solto: quanto da dobra sobra
    rn2=alvo+(rn-M)*solto*alvo/np.maximum(M,.02); f=rn2/np.maximum(rn,.004); novo=r2*f[:,None]+C_*.15*np.clip(1-T/te,0,1)[:,None]; r=r*(1-q)[:,None]+novo*q[:,None]; tn=np.where(T>.5,.5+(T-.5)*(.955-.5)/(te-.5),T)
    co[k]=A+np.outer(tn*lg,u)+r; print('MANGA',s,'fim',round(float(te),2),'raio antes',np.round(m[::6],3))
    for i,x in zip(np.nonzero(k)[0],tn):
        h_=f'hand_{s}'; w=W[i]
        if h_ in w: w[f'lowerarm_{s}']=w.get(f'lowerarm_{s}',0)+w.pop(h_)
        for z in [z for z in w if z[-2:]=='_'+s and z.split('_')[0] in('thumb','index','middle','ring','pinky')]: w[f'lowerarm_{s}']=w.get(f'lowerarm_{s}',0)+w.pop(z)
def estica_luva(o,H): # a luva original acaba na junta; aqui ela sobe 6 cm por dentro da manga
    bm=bmesh.new(); bm.from_mesh(o.data)
    for s in 'lr':
        A,B=H[f'lowerarm_{s}'],H[f'hand_{s}']; u=(B-A).normalized(); sg=1 if A.x>0 else -1; ra_=lambda v:(v.co-B-u*(v.co-B).dot(u)).length; an=[v for v in bm.verts if v.co.x*sg>0 and (v.co-B).dot(u)<.022]; me_=sorted(ra_(v) for v in an)[int(len(an)*.75)]; tampa=[f for f in bm.faces if all(v.co.x*sg>0 and (v.co-B).dot(u)<.03 for v in f.verts) and abs(f.normal.dot(u))>.75]; print('LUVA tampa',s,len(an),round(me_,4),len(tampa)); bmesh.ops.delete(bm,geom=tampa,context='FACES')
        ed=[e for e in bm.edges if e.is_boundary and all(v.co.x*sg>0 and (v.co-B).dot(u)<.045 for v in e.verts)]; print('LUVA borda',s,len(ed))
        base=[(v.co-B).dot(u) for e in ed for v in e.verts]; b0=sum(base)/len(base)
        for d,ra in((.010,.0275),(.022,.0270),(.036,.0275),(.050,.0285),(.064,.0290)):
            g=bmesh.ops.extrude_edge_only(bm,edges=ed)['geom']; ed=[x for x in g if isinstance(x,bmesh.types.BMEdge) and x.is_boundary and all(v in set(y for y in g if isinstance(y,bmesh.types.BMVert)) for v in x.verts)]
            for v in {v for e in ed for v in e.verts}: r=v.co-B; r=r-u*r.dot(u); k=min(d/.022,1.); v.co=B+u*(b0-d)+r.normalized()*(r.length*(1-k)+ra*k)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
def dobra(o,W,n,H): # dobras de verdade na malha, tiradas da normal do autor (tools/relevo_tecido.py); manga mais justa do cotovelo ao punho
    h=np.load(X+'alt_roupa.npy'); S=h.shape[0]; me=o.data; nv=len(me.vertices); uv=np.zeros(len(me.loops)*2,np.float32); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2); vi=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',vi)
    x=np.clip(uv[:,0]*S,0,S-1).astype(int); y=np.clip((1-uv[:,1])*S,0,S-1).astype(int); q=h[y,x]; q[np.abs(q)>.013]=0; ct=np.bincount(vi,minlength=nv); d=np.bincount(vi,q,nv)/np.maximum(ct,1)
    a=np.full((nv,2),9.); b=np.full((nv,2),-9.); np.minimum.at(a,vi,uv); np.maximum.at(b,vi,uv); d[(b-a).max(1)>.004]=0 # emenda do molde: sem degrau
    e=np.zeros(len(me.edges)*2,int); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2); g=np.bincount(e.ravel(),minlength=nv); m=(np.bincount(e[:,0],d[e[:,1]],nv)+np.bincount(e[:,1],d[e[:,0]],nv))/np.maximum(g,1); d=d*.6+m*.4
    bra=np.array([sum(x for k,x in w.items() if k[:5] in('upper','lower','hand_')) for w in W]); teto=np.where(bra>.6,.0045,0.) if n=='vig_jaqueta' else np.full(nv,.0035); d=np.clip(d*.85-(.0005 if n=='vig_jaqueta' else 0),-.007,teto)
    no=np.zeros(nv*3); me.vertices.foreach_get('normal',no); co=np.zeros(nv*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)+no.reshape(-1,3)*d[:,None]
    if n=='vig_jaqueta':
        for s in 'lr':
            punho_manga(co,bra,W,np.array(H[f'lowerarm_{s}']),np.array(H[f'hand_{s}']),s)
    me.vertices.foreach_set('co',co.ravel()); me.update(); print('DOBRA',n,nv,'mm',(np.percentile(d,[2,50,98])*1000).round(1))
if N=='vigia': # sobrevivente (Military tactical suit, DanlyVostok, CC-BY): boné, balaclava, jaqueta, colete, bolsas, luvas e botas; sem fone, emblema nem cotoveleira
    import glob
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=glob.glob(R+'/src_assets/dl/danly/x/source/*/*.fbx')[0],use_anim=False); r=next(o for o in D.objects if o.type=='ARMATURE'); par={b.name:b.parent.name if b.parent else None for b in r.data.bones}; K=.905; T=Matrix.Scale(K,4); OY,OZ=-.0785,1.706
    J={b.name.replace('mixamorig:',''):T@r.matrix_world@b.head_local for b in r.data.bones}; M={'Hips':'pelvis','Spine':'spine_01','Spine1':'spine_02','Spine2':'spine_03','Neck':'neck_01','Head':'head'}
    for s,S in(('l','Left'),('r','Right')):
        M.update({S+a:f'{b}_{s}' for a,b in dict(Shoulder='clavicle',Arm='upperarm',ForeArm='lowerarm',Hand='hand',UpLeg='thigh',Leg='calf',Foot='foot',ToeBase='ball').items()})
        for a,f in(('Thumb','thumb'),('Index','index'),('Middle','middle'),('Ring','ring'),('Pinky','pinky')):
            for i in(1,2,3): M[f'{S}Hand{a}{i}']=f'{f}_0{i}_{s}'
    def mp(n):
        while n and n.replace('mixamorig:','') not in M: n=par.get(n)
        return M[n.replace('mixamorig:','')] if n else 'pelvis'
    H={b:J[a].copy() for a,b in M.items()}
    for s in 'lr':
        H[f'lowerarm_twist_01_{s}']=(H[f'lowerarm_{s}']+H[f'hand_{s}'])/2; PAI.update({f'upperarm_twist_01_{s}':f'upperarm_{s}',f'upperarm_twist_02_{s}':f'upperarm_{s}'}) # ombro: a torção do braço se reparte em três, a manga não afina
        for k_,f_ in((1,.02),(2,.40)): H[f'upperarm_twist_0{k_}_{s}']=H[f'upperarm_{s}'].lerp(H[f'lowerarm_{s}'],f_)
    PC={'Cap':('vig_bone',1),'Mil_R5_Ch_Head':('vig_rosto',0),'Mil_R5_Eye':('vig_olho',0),'Mil_Suit_R5':('vig_jaqueta',1),'Mil_Suit_R5.001':('vig_calca',1),'Mil_Suit_R5.002':('vig_bota',1),'Mil_Suit_R5__Plate':('vig_colete',0),'Mil_Suit_R5_Gloves':('vig_luva',1),'Mil_Suit_R5_Head':('vig_touca',1),'Mil_Suit_R5_Pads_Leg':('vig_joelho',0),'Mil_Suit_R5_Puches':('vig_bolsa',0),'Mil_Suit_R5_Puches.001':('vig_cinto',0),'Mil_Suit_R5_Puches.002':('vig_pochete',0)}
    L=[]; Z={}
    for k,(n,sub) in PC.items():
        o=D.objects[k]; print('PC',n,[u.name+('*' if u.active_render else '') for u in o.data.uv_layers],[g.name for g in o.vertex_groups][:8],[m.type for m in o.modifiers]); o.modifiers.clear(); o.shape_key_clear() if o.data.shape_keys else None
        for u in [u.name for u in o.data.uv_layers if not u.active_render]: o.data.uv_layers.remove(o.data.uv_layers[u])
        if sub: # mais malha: dobra de braço, joelho e dedo sem quina
            m=o.modifiers.new('s','SUBSURF'); m.levels=2 if n in('vig_jaqueta','vig_calca') else 1; m.boundary_smooth='PRESERVE_CORNERS'; C.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='s')
        L.append((o,n))
    assenta([o for o,_ in L],T); rg=None; R2=[]
    ro,ol=D.objects['Mil_R5_Ch_Head'],D.objects['Mil_R5_Eye']; cx=sum(v.co.x for v in ol.data.vertices)/len(ol.data.vertices); ol.data.transform(Matrix.Translation((-cx,0,0))) # o autor deixou os olhos ao lado da cabeça
    for s_ in(1,-1):
        ox=[v.co for v in ol.data.vertices if v.co.x*s_>0]; ce=Vector([(min(c[i] for c in ox)+max(c[i] for c in ox))/2 for i in range(3)]); av=[v.co for v in ro.data.vertices if (v.co.x-ce.x)**2+(v.co.z-ce.z)**2<.019**2]; print('OLHO',s_,ce,'raio',max(c.z for c in ox)-ce.z,'pálpebra y',[round(f(c.y for c in av),4) for f in(min,max)],len(av))
        for v in ol.data.vertices:
            if v.co.x*s_>0: v.co.x+=.0315*s_-ce.x; v.co.y+=OY-ce.y; v.co.z+=OZ-ce.z
    bm=bmesh.new(); jo=D.objects['Mil_Suit_R5_Pads_Leg']; bm.from_mesh(jo.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.x<0],context='VERTS'); bm.to_mesh(jo.data); bm.free() # uma joelheira só: equipamento catado
    for k,fora in(('Mil_Suit_R5_Puches',lambda v,g:v.co.z<.93),('Mil_Suit_R5_Puches.002',lambda v,g:g in('Left_Pouch.2','Right_Pouch.2'))): # coldre da coxa e bolsas do lado saem: era ali que a mão batia
        o=D.objects[k]; gn=[g.name for g in o.vertex_groups]; mau={v.index for v in o.data.vertices if fora(v,gn[max(v.groups,key=lambda g:g.weight).group] if v.groups else '')}; bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in mau],context='VERTS'); bm.to_mesh(o.data); bm.free(); print('OK tirou',k,len(mau),'sobra',len(o.data.vertices))
    for o in(ro,ol): # rosto e olho ganham textura própria: recorte do atlas
        d=o.data.uv_layers.active.data; u=np.array([l.uv for l in d]); a_,b_=u.min(0)-.004,u.max(0)+.004; Z[('rosto' if o is ro else 'olho')+'_rec']=np.array([a_,b_]); [setattr(l,'uv',((l.uv[0]-a_[0])/(b_[0]-a_[0]),(l.uv[1]-a_[1])/(b_[1]-a_[1]))) for l in d]
    estica_luva(D.objects['Mil_Suit_R5_Gloves'],H)
    for o,n in L:
        W=le_pesos(o,mp) if o.vertex_groups else [{'head':1.} for _ in o.data.vertices]
        if n=='vig_olho': cx=sum(v.co.x for v in o.data.vertices)/len(W); print('olho',cx,[[round(f(v.co[i] for v in o.data.vertices),3) for i in range(3)] for f in(min,max)])
        if n in('vig_jaqueta','vig_calca'): # junta mais larga: dobra sem amassar
            viz=[[] for _ in W]
            for e in o.data.edges: a,b=e.vertices; viz[a].append(b); viz[b].append(a)
            for _ in range(8):
                N2=[]
                for w,q in zip(W,viz):
                    s={k:x*.5 for k,x in w.items()}
                    for j in q:
                        for k,x in W[j].items(): s[k]=s.get(k,0)+x*.5/len(q)
                    N2.append(s if q else w)
                W=N2
        if n in('vig_jaqueta','vig_calca'): dobra(o,W,n,H)
        if n=='vig_luva': # atrás da junta a luva fica no antebraço
            for v,w in zip(o.data.vertices,W):
                s='l' if v.co.x>0 else 'r'; a,b=H[f'lowerarm_{s}'],H[f'hand_{s}']; d=(v.co-b).dot((b-a).normalized())
                if d<.022: q=min(max((d+.024)/.046,0),1); q=q*q*(3-2*q); t_=sum(w.values()) or 1; [w.__setitem__(z,w[z]/t_*q) for z in list(w)]; w[f'lowerarm_twist_01_{s}']=w.get(f'lowerarm_twist_01_{s}',0)+1-q
        if n=='vig_calca': from mathutils.kdtree import KDTree; kc=KDTree(len(W)); [kc.insert(v.co,i) for i,v in enumerate(o.data.vertices)]; kc.balance(); Wc=W
        if n=='vig_joelho': # joelheira costurada na calça: dobra junto com o pano, sem descolar
            W=[]
            for v in o.data.vertices:
                w={}
                for _,i,d in kc.find_n(v.co,10):
                    for b_,x in Wc[i].items(): w[b_]=w.get(b_,0)+x/(d+.01)
                t_=sum(w.values()); W.append({b_:x/t_ for b_,x in w.items()})
        for v,w in zip(o.data.vertices,W): # torção do punho repartida pelo antebraço
            for s in 'lr':
                x=w.get(f'lowerarm_{s}',0)
                if x: a,b=H[f'lowerarm_{s}'],H[f'hand_{s}']; t=min(max((v.co-a).dot(b-a)/(b-a).length_squared,0),1); q=min(max((t-.2)/.6,0),1); w[f'lowerarm_{s}']=x*(1-q); w[f'lowerarm_twist_01_{s}']=w.get(f'lowerarm_twist_01_{s}',0)+x*q
                x=w.get(f'upperarm_{s}',0)
                if x:
                    a,b=H[f'upperarm_{s}'],H[f'lowerarm_{s}']; t=min(max((v.co-a).dot(b-a)/(b-a).length_squared,0),1); q0=1-min(max((t-.10)/.32,0),1); q2=min(max((t-.45)/.35,0),1); w[f'upperarm_{s}']=x*q2; w[f'upperarm_twist_01_{s}']=x*q0; w[f'upperarm_twist_02_{s}']=x*(1-q0-q2)
        R2.append((o,W,n)); m=o.data; m.calc_loop_triangles(); Z[n+'_uv']=np.array([[m.uv_layers.active.data[l].uv[:] for l in t.loops] for t in m.loop_triangles],np.float32); Z[n+'_p']=np.array([[m.vertices[v].co[:] for v in t.vertices] for t in m.loop_triangles],np.float32)
        ar3=np.linalg.norm(np.cross(Z[n+'_p'][:,1]-Z[n+'_p'][:,0],Z[n+'_p'][:,2]-Z[n+'_p'][:,0]),axis=1); d1,d2=Z[n+'_uv'][:,1]-Z[n+'_uv'][:,0],Z[n+'_uv'][:,2]-Z[n+'_uv'][:,0]; aru=np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]); ok=aru>1e-9; print('METROS por UV',n,round(float(np.median(np.sqrt(ar3[ok]/aru[ok]))),2),'p10/p90',[round(float(x),2) for x in np.percentile(np.sqrt(ar3[ok]/aru[ok]),[10,90])],'uv',Z[n+'_uv'].min().round(2),Z[n+'_uv'].max().round(2))
    np.savez_compressed(X+'vig.npz',**Z); print('falta',[n for n in PAI if n not in H]); rg=esqueleto(H)
    for o,W,n in R2: pesos(o,W,rg); acaba(o,n); pesos(o,W,rg)
    grava('vigia',rg)
