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
        w=sorted(w.items(),key=lambda t:-t[1])[:4]; s=sum(x for _,x in w) or 1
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
