"""Armas próprias (modelagem + texturas assadas).  blender -b -P bl_gun.py -- fuzil|revolver [prev]
Frente=+Y, cima=+Z, direita=+X, gatilho na origem. Partes móveis em objetos separados (nome = osso)."""
import bpy,bmesh,sys,os,math,numpy as np
from mathutils import Vector,Matrix
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); X=R+'/game/a/tex/'; O=R+'/game/a/arma/'; os.makedirs(O,exist_ok=True); D=bpy.data; C=bpy.context
bpy.ops.wm.read_factory_settings(use_empty=True); PARTS={}; MAT={}
def mat(n):
    if n not in MAT: MAT[n]=D.materials.new(n); MAT[n].use_nodes=True
    return MAT[n]
def obj(bm,m,part,bev=.0012,seg=2,smooth=True):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=D.meshes.new(part); bm.to_mesh(me); bm.free(); o=D.objects.new(part,me); C.scene.collection.objects.link(o); me.materials.append(mat(m))
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=.6; b.use_clamp_overlap=True
    PARTS.setdefault(part,[]).append(o); return o
def prism(prof,w,m,part='corpo',x=0,bev=.0015,taper=1.,seg=2):
    """perfil (y,z) extrudado em x"""
    bm=bmesh.new(); a=[bm.verts.new((x-w/2*taper,y,z)) for y,z in prof]; b=[bm.verts.new((x+w/2*taper,y,z)) for y,z in prof]; n=len(prof); bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
    return obj(bm,m,part,bev,seg)
def box(x0,x1,y0,y1,z0,z1,m,part='corpo',bev=.0012): return prism([(y0,z0),(y1,z0),(y1,z1),(y0,z1)],x1-x0,m,part,(x0+x1)/2,bev)
def lathe(prof,m,part='corpo',c=(0,0),n=24,axis='y',at=0,sx=1.,sz=1.):
    """perfil [(pos,raio)] ao redor do eixo"""
    bm=bmesh.new(); rg=[]
    for p,r in prof:
        rg.append([bm.verts.new({'y':(c[0]+r*sx*math.cos(a),p,c[1]+r*sz*math.sin(a)),'x':(p,c[0]+r*math.cos(a),c[1]+r*math.sin(a)),'z':(c[0]+r*math.cos(a),c[1]+r*math.sin(a),p)}[axis]) for a in [k/n*2*math.pi for k in range(n)]])
    for a,b in zip(rg,rg[1:]):
        for k in range(n): bm.faces.new((a[k],a[(k+1)%n],b[(k+1)%n],b[k]))
    bm.faces.new(rg[0]); bm.faces.new(rg[-1][::-1]); return obj(bm,m,part,.0006,1)
def cut(o,cs):
    for c in cs:
        PARTS[c.name.split('.')[0]].remove(c) if c in PARTS.get(c.name.split('.')[0],[]) else [v.remove(c) for v in PARTS.values() if c in v]
        c.modifiers.clear(); m=o.modifiers.new('c','BOOLEAN'); m.object=c; m.operation='DIFFERENCE'; m.solver='EXACT'; o.modifiers.move(len(o.modifiers)-1,0); c.hide_render=True; c['corte']=1
def loft(secs,m,part='corpo',bev=0,n=20):
    """seções (y, zc, larg, alt, expo) superelipse; coronha, punho, guarda-mão"""
    bm=bmesh.new(); rg=[]
    for s in secs:
        y,zc,w,h,e=s[:5]; tl=s[5] if len(s)>5 else 0
        r=[]
        for k in range(n):
            a=k/n*2*math.pi; ca,sa=math.cos(a),math.sin(a); px=math.copysign(abs(ca)**(2/e),ca)*w/2; pz=math.copysign(abs(sa)**(2/e),sa)*h/2; r.append(bm.verts.new((px,y+pz*tl,zc+pz)))
        rg.append(r)
    for a,b in zip(rg,rg[1:]):
        for k in range(n): bm.faces.new((a[k],a[(k+1)%n],b[(k+1)%n],b[k]))
    bm.faces.new(rg[0]); bm.faces.new(rg[-1][::-1]); return obj(bm,m,part,bev,2)
def loftz(secs,m,part='corpo',n=20):
    """seções (z, yc, larg x, prof y, expo)"""
    bm=bmesh.new(); rg=[]
    for z,yc,w,h,e in secs:
        r=[]
        for k in range(n): a=k/n*2*math.pi; ca,sa=math.cos(a),math.sin(a); r.append(bm.verts.new((math.copysign(abs(ca)**(2/e),ca)*w/2,yc+math.copysign(abs(sa)**(2/e),sa)*h/2,z)))
        rg.append(r)
    for a,b in zip(rg,rg[1:]):
        for k in range(n): bm.faces.new((a[k],a[(k+1)%n],b[(k+1)%n],b[k]))
    bm.faces.new(rg[0]); bm.faces.new(rg[-1][::-1]); return obj(bm,m,part,0)
def tube(path,r,m,part='corpo',n=8):
    bm=bmesh.new(); P=[Vector(p) for p in path]; rg=[]; up=Vector((0,0,1))
    for i,p in enumerate(P):
        t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); s=t.cross(up if abs(t.z)<.9 else Vector((1,0,0))).normalized(); u=s.cross(t); rg.append([bm.verts.new(p+s*r*math.cos(k/n*2*math.pi)+u*r*math.sin(k/n*2*math.pi)) for k in range(n)])
    for a,b in zip(rg,rg[1:]):
        for k in range(n): bm.faces.new((a[k],a[(k+1)%n],b[(k+1)%n],b[k]))
    bm.faces.new(rg[0]); bm.faces.new(rg[-1][::-1]); return obj(bm,m,part,0)
def screw(x,y,z,r=.0035,s=1): 
    o=lathe([(x,r),(x+s*.0013,r),(x+s*.0018,r*.8)],'aco',c=(y,z),n=14,axis='x'); a=.6+y*40; c=box(-1,1,-.0005,.0005,-r*1.1,r*1.1,'aco','cc',0); c.data.transform(Matrix.Scale(.002,4,(1,0,0))@Matrix.Rotation(a,4,'X')); c.data.transform(Matrix.Translation((x+s*.0018,y,z))); cut(o,[c])
def fuzil():
    # caixa inferior com poço do carregador
    lo=prism([(-.112,.012),(-.105,.052),(.172,.052),(.172,.020),(.150,.004),(.148,-.022),(.060,-.022),(.054,.002),(-.060,.002),(-.085,.004)],.035,'aco'); cut(lo,[box(-.0135,.0135,.066,.142,-.05,.045,'aco','cc',0)])
    # reforços laterais fresados (rebaixo)
    for s in(-1,1): 
        c=prism([(.062,.008),(.140,.008),(.140,.030),(.062,.030)],.003,'aco','cc',s*.0182,0); cut(lo,[c]); c=prism([(-.045,.014),(.045,.014),(.052,.024),(.045,.034),(-.045,.034)],.0024,'aco','cc',s*.0180,0); cut(lo,[c])
    up=prism([(-.108,.052),(-.100,.082),(-.082,.0895),(.150,.0895),(.172,.084),(.172,.052)],.033,'aco',bev=.004,seg=3); cut(up,[box(.006,.03,.040,.118,.060,.082,'aco','cc',0),box(-.03,-.0155,.020,.168,.066,.071,'aco','cc',0)])
    # tampa superior com nervuras
    for y in np.linspace(-.07,.02,9): box(-.009,.009,y-.0018,y+.0018,.0885,.0912,'aco',bev=.0006)
    # ferrolho visível + alavanca de manejo
    f=box(-.0125,.0142,.036,.150,.058,.080,'claro','ferrolho',.002); lathe([(.0142,.0045),(.0152,.0045),(.0153,.003)],'aco','ferrolho',(.105,.070),12,'x')
    box(-.0195,-.0150,.128,.146,.063,.074,'aco','manejo',.0012); lathe([(-.0195,.0045),(-.024,.0042),(-.026,.0062),(-.043,.0068),(-.0455,.0052)],'aco','manejo',(.137,.0685),16,'x')
    # guarda do gatilho, gatilho, seletor, retém
    tube([(0,.058,-.002),(0,.058,-.020),(0,.052,-.030),(0,.040,-.0345),(0,.012,-.0345),(0,.000,-.030),(0,-.005,-.018),(0,-.006,.002)],.0026,'aco')
    g=prism([(.022,.004),(.029,.004),(.0275,-.008),(.0305,-.020),(.0270,-.0215),(.0225,-.010)],.0075,'aco','gatilho',0,.0016)
    lathe([(-.0175,.006),(-.0205,.006),(-.0215,.0045)],'aco','corpo',(-.012,.016),16,'x'); prism([(-.014,.0125),(.012,.0135),(.014,.0165),(.012,.0195),(-.014,.0195)],.0032,'aco',x=-.0215); box(-.0225,-.0175,.150,.158,-.004,.022,'aco')
    box(-.007,.007,.143,.150,-.030,-.010,'aco'); lathe([(-.0195,.0052),(.0195,.0052)],'aco',c=(.158,.034),n=16,axis='x'); lathe([(-.0188,.0042),(.0188,.0042)],'aco',c=(-.088,.030),n=16,axis='x')
    for y,z in((.052,.040),(-.040,.040)): screw(.0175,y,z); screw(-.0175,y,z,s=-1)
    # punho de madeira/polímero
    p=loftz([(.004,-.024,.028,.040,3),(-.012,-.029,.0275,.041,2.8),(-.035,-.038,.029,.040,2.5),(-.060,-.049,.031,.041,2.4),(-.085,-.060,.032,.044,2.4),(-.098,-.066,.031,.046,2.6),(-.103,-.068,.026,.041,2.6)],'polim')
    for k in range(9): z=-.022-k*.0075; loftz([(z-.0009,-.0335-(-z-.022)*.45,.0305+(-z-.02)*.03,.0425,2.4),(z+.0009,-.0335-(-z-.022)*.45,.0305+(-z-.02)*.03,.0425,2.4)],'polim')
    # coronha de madeira remendada
    loft([(-.108,.043,.031,.052,3),(-.130,.042,.030,.050,2.8),(-.165,.037,.031,.054,2.5),(-.215,.026,.034,.074,2.5),(-.270,.013,.037,.098,2.6),(-.330,.004,.039,.118,2.8),(-.352,.002,.039,.122,2.9)],'madeira',n=28)
    loft([(-.352,.002,.040,.123,3),(-.358,.002,.0405,.125,3),(-.368,.001,.039,.123,3),(-.372,.001,.034,.117,3)],'borracha',n=28)
    for k in range(7): y=-.188-k*.0062; zc=.031-(k*.0062)*.235; h=.066+k*.0026; loft([(y-.0032,zc,.0350,h,2.5),(y-.0016,zc,.0378,h+.0032,2.5),(y+.0016,zc,.0378,h+.0032,2.5),(y+.0032,zc,.0350,h,2.5)],'corda',n=20)
    # guarda-mão com frestas
    for s in(-1,1):
        h=loft([(.174,.060,.044,.050,3),(.190,.060,.047,.054,2.8),(.300,.0595,.046,.053,2.7),(.392,.0595,.043,.049,2.7),(.402,.0595,.039,.045,2.7)],'madeira',n=28) if s==1 else None
        if h: cut(h,[loft([(y,.070,.09,.0085,6),(y+.036,.070,.09,.0085,6)],'aco','cc',0,16) for y in(.206,.254,.302,.350)])
    prism([(.300,.032),(.348,.032),(.348,.088),(.300,.088)],.001,'fita','cc2',0,0); PARTS.pop('cc2')[0].hide_render=True
    for k,(y,w) in enumerate(((.196,.028),(.214,.024))): loft([(y-w/2,.0600,.0482,.0554,2.8),(y+w/2,.0598+.0006*k,.0484,.0556,2.8)],'fita',n=28)
    # cano, gases, maça e alça, quebra-chamas
    lathe([(.150,.0125),(.175,.0125),(.176,.0098),(.430,.0092),(.432,.0084),(.612,.0080)],'aco',c=(0,.0590),n=20); lathe([(.172,.0072),(.440,.0072)],'aco',c=(0,.0830),n=16)
    gb=prism([(.424,.048),(.462,.048),(.462,.072),(.458,.094),(.452,.100),(.436,.100),(.430,.094),(.424,.072)],.022,'aco',bev=.003,seg=3); lathe([(.462,.0085),(.474,.0085),(.476,.0070),(.486,.0070)],'aco',c=(0,.0835),n=16)
    lathe([(.440,.0100),(.449,.0100)],'aco',c=(0,.0835),n=12)
    for s in(-1,1): prism([(.434,.098),(.453,.098),(.4505,.1215),(.4465,.1255),(.4400,.1255),(.4370,.1215)],.0026,'aco',x=s*.0088,bev=.0007)
    lathe([(.098,.0030),(.108,.0030),(.1085,.00115),(.1185,.0010)],'aco','corpo',(0,.4435),10,'z')
    fh=lathe([(.606,.0095),(.610,.0112),(.624,.0112),(.626,.0104),(.690,.0104),(.695,.0092)],'aco',c=(0,.0590),n=24); cut(fh,[lathe([(.640,.0072),(.700,.0072)],'aco','cc',(0,.0590),16)]+[c for k in range(5) for c in [box(-.0013,.0013,.636,.681,.0,.02,'aco','cc',0)] if not c.data.transform(Matrix.Translation((0,0,.0590))@Matrix.Rotation(k*2*math.pi/5+.3,4,'Y'))])
    lathe([(.545,.0118),(.553,.0118)],'aco',c=(0,.0590),n=20)
    # alça de mira traseira (dióptro)
    prism([(-.100,.080),(-.070,.0885),(-.072,.0945),(-.098,.0945)],.021,'aco'); r=prism([(-.0905,.093),(-.0845,.093),(-.0850,.1140),(-.0865,.1170),(-.0890,.1170),(-.0900,.1140)],.0125,'aco',bev=.0008); cut(r,[lathe([(-.1,.0021),(-.07,.0021)],'aco','cc',(0,.1110),14)])
    for s in(-1,1): prism([(-.0965,.090),(-.0785,.090),(-.0795,.1115),(-.0835,.1155),(-.0915,.1155),(-.0955,.1115)],.0026,'aco',x=s*.0092,bev=.0007)
    lathe([(.0100,.0050),(.0150,.0050),(.0155,.0042)],'aco',c=(-.0880,.0965),n=14,axis='x')
    # alça de transporte dobrada no lado direito
    tube([(.0165,.150,.080),(.0215,.146,.078),(.0225,.120,.052),(.0225,.050,.046),(.0215,.040,.048)],.0030,'aco'); tube([(.0225,.112,.0515),(.0225,.058,.0465)],.0068,'madeira',n=12)
    # argolas e bandoleira de lona
    for y,z in((.415,.0505),(-.315,-.0475)): tube([(.0,y-.010,z),(.0,y-.011,z-.010),(.0,y+.011,z-.010),(.0,y+.010,z)],.0016,'aco')
    # carregador
    mg=prism([(.0705,.040),(.1370,.040),(.1385,-.010),(.1425,-.070),(.1490,-.122),(.0850,-.134),(.0775,-.074),(.0715,-.012)],.0245,'aco','carregador',0,.0022)
    for s in(-1,1):
        for yy in(.088,.104,.120): c=prism([(yy-.0022,.0-.004),(yy+.0022,-.004),(yy+.0092,-.112),(yy+.0048,-.113)],.0018,'aco','carregador',s*.0125,.0007)
    prism([(.0835,-.131),(.1510,-.1185),(.1518,-.1230),(.0838,-.1360)],.0280,'aco','carregador',0,.001)
    for k,z in enumerate((.046,)): lathe([(.080,.0052),(.112,.0052),(.116,.0040),(.121,.0038)],'latao','carregador',(.003,z),12); lathe([(.121,.0038),(.128,.0030),(.137,.0010)],'cobre','carregador',(.003,z),12)
    return dict(nome='fuzil',mira=(0,-.0874,.1110),boca=(0,.70,.059),janela=(.02,.08,.071))
def revolver():
    # .38 de serviço, cano 4", armação média
    fr=prism([(-.040,.014),(-.046,.030),(-.042,.044),(-.030,.0535),(.047,.0535),(.047,.008),(.040,.000),(-.010,.000),(-.022,-.004)],.0175,'aco2',bev=.0028,seg=3); cut(fr,[box(-.03,.03,-.0085,.0365,.0085,.0455,'aco2','cc',0)])
    lathe([(.044,.0098),(.050,.0092),(.140,.0084),(.143,.0078)],'aco2',c=(0,.0415),n=22); PARTS['corpo'][-1].name='cano'; cut(PARTS['corpo'][-1],[lathe([(.12,.0046),(.15,.0046)],'aco2','cc',(0,.0415),16)])
    prism([(.046,.020),(.106,.0235),(.110,.029),(.110,.036),(.046,.036)],.0105,'aco2',bev=.003,seg=3); lathe([(.052,.0030),(.108,.0030),(.112,.0022)],'aco2',c=(0,.0275),n=12)
    prism([(.046,.0500),(.138,.0490),(.138,.0530),(.046,.0545)],.0062,'aco2',bev=.0006); prism([(.114,.0525),(.137,.0525),(.1365,.0555),(.1290,.0620),(.1265,.0620)],.0030,'aco2',bev=.0005)
    cut(PARTS['corpo'][0],[box(-.0016,.0016,-.045,-.010,.0508,.06,'aco2','cc',0)])
    # tambor
    t=lathe([(-.0080,.0165),(-.0068,.0182),(.0285,.0182),(.0355,.0168),(.0358,.0150)],'aco2','tambor',(0,.0265),36); cs=[]
    for k in range(6):
        a=k*math.pi/3; cs.append(lathe([(-.02,.0047),(.05,.0047)],'aco2','cc',(.0118*math.sin(a),.0265+.0118*math.cos(a)),14)); b=a+math.pi/6; cs.append(loft([(.010,.0265,.0062,.0062,2),(.050,.0265,.0062,.0062,2)],'aco2','cc',0,12)); cs[-1].data.transform(Matrix.Translation((.0205*math.sin(b),0,.0205*math.cos(b))))
    cut(t,cs)
    for k in range(6): a=k*math.pi/3; q=(.0118*math.sin(a),.0265+.0118*math.cos(a)); lathe([(-.0096,.0055),(-.0084,.0055),(-.0083,.0047),(.021,.0047)],'latao','balas',q,14); lathe([(.021,.0045),(.026,.0042),(.0305,.0020)],'cobre','balas',q,12); lathe([(-.0100,.0021),(-.0095,.0021)],'cobre','balas',q,10)
    lathe([(-.012,.0026),(.050,.0026)],'aco2','tambor',(0,.0265),10)
    prism([(-.0395,.036),(-.0300,.034),(-.0290,.044),(-.0330,.0560),(-.0440,.0640),(-.0540,.0655),(-.0545,.0620),(-.0455,.0560),(-.0410,.0470)],.0072,'aco2','cao',0,.0012)
    for k in range(5): box(-.0044,.0044,-.0535+k*.0020,-.0527+k*.0020,.0640,.0662,'aco2','cao',0)
    prism([(.0115,.001),(.0195,.001),(.0185,-.009),(.0215,-.0215),(.0185,-.0225),(.0130,-.012)],.0072,'aco2','gatilho',0,.0016)
    tube([(0,.039,.003),(0,.0415,-.008),(0,.038,-.021),(0,.027,-.0272),(0,.012,-.0268),(0,-.001,-.020),(0,-.007,-.006),(0,-.010,.002)],.0027,'aco2')
    lathe([(-.0088,.0040),(-.0120,.0040),(-.0125,.0032)],'aco2',c=(-.020,.030),n=12,axis='x'); prism([(-.028,.024),(-.013,.024),(-.013,.033),(-.028,.033)],.0035,'aco2',x=-.0105,bev=.0012)
    loftz([(.030,-.044,.0170,.016,3),(.018,-.037,.0215,.031,2.7),(.002,-.032,.0262,.037,2.5),(-.018,-.036,.0290,.034,2.4),(-.040,-.047,.0315,.034,2.4),(-.062,-.058,.0335,.039,2.5),(-.076,-.064,.0330,.043,2.7),(-.081,-.066,.0290,.040,2.7)],'madeira',n=28)
    for s in(-1,1): lathe([(s*.0148,.0052),(s*.0162,.0052),(s*.0168,.0040)],'latao',c=(-.040,-.022),n=18,axis='x')
    for k in range(4): z=-.052-k*.0055; yc=-.053-(-z-.052)*.5; loftz([(z-.0028,yc,.0336,.0372,2.4),(z-.0012,yc,.0356,.0392,2.4),(z+.0012,yc,.0356,.0392,2.4),(z+.0028,yc,.0336,.0372,2.4)],'corda')
    for y,z in((-.030,.018),(.030,.004)): screw(.0088,y,z,.0028); 
    return dict(nome='revolver',mira=(0,-.045,.0538),boca=(0,.143,.0415),janela=(0,0,.03))
# ---- materiais procedurais assados
def nodes(m,kind,mode):
    t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L=t.links.new; out=N('ShaderNodeOutputMaterial'); em=N('ShaderNodeEmission'); L(em.outputs[0],out.inputs[0])
    tc=N('ShaderNodeTexCoord')
    def noise(sc,det=6,st=None):
        n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det
        if st: mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=st; L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],n.inputs[0])
        else: L(tc.outputs['Object'],n.inputs[0])
        return n.outputs['Fac'] if 'Fac' in n.outputs else n.outputs[0]
    def ma(op,a,b=None,c=None,cl=True):
        n=N('ShaderNodeMath'); n.operation=op; n.use_clamp=cl
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L(v,n.inputs[i])
        return n.outputs[0]
    def ss(x,a,b): n=N('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'; L(x,n.inputs[0]); n.inputs[1].default_value=a; n.inputs[2].default_value=b; return n.outputs[0]
    def mix(f,a,b):
        n=N('ShaderNodeMix'); n.data_type='RGBA'
        for i,v in((0,f),(6,a),(7,b)):
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            elif isinstance(v,tuple): n.inputs[i].default_value=(*v,1)
            else: L(v,n.inputs[i])
        return n.outputs[2]
    bv=N('ShaderNodeBevel'); bv.samples=4; bv.inputs[0].default_value=.0022; ge=N('ShaderNodeNewGeometry'); dt=N('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; L(bv.outputs[0],dt.inputs[0]); L(ge.outputs['Normal'],dt.inputs[1]); edge=ma('SUBTRACT',1.,dt.outputs['Value']); 
    ao=N('ShaderNodeAmbientOcclusion'); ao.samples=4; ao.inputs['Distance'].default_value=.035; AO=ao.outputs['AO']; n1=noise(38); n2=noise(260); scr=noise(90,3,(1,9,14)); big=noise(9)
    wear=ss(ma('ADD',ma('MULTIPLY',edge,7.),ma('MULTIPLY',n1,.75)),.62,.92); dirt=ma('MULTIPLY',ss(AO,.75,.25),ss(n1,.30,.62)); met=0.; 
    if kind in('aco','aco2','claro'):
        base={'aco':(.030,.031,.033),'aco2':(.040,.042,.048),'claro':(.20,.195,.185)}[kind]; c=mix(ss(n2,.35,.7),base,tuple(x*1.5 for x in base)); c=mix(ma('MULTIPLY',ss(big,.52,.70),.55),c,(.075,.060,.046)); c=mix(wear,c,(.34,.33,.31)); s_=ss(scr,.665,.72); c=mix(ma('MULTIPLY',s_,.5),c,(.22,.215,.20)); rst=ma('MULTIPLY',ss(n1,.60,.70),ss(AO,.9,.5)); c=mix(ma('MULTIPLY',rst,.8),c,(.16,.065,.025)); c=mix(ma('MULTIPLY',dirt,.7),c,(.045,.036,.024)); ro=ma('SUBTRACT',ma('ADD',.44 if kind!='claro' else .30,ma('MULTIPLY',n2,.24)),ma('MULTIPLY',wear,.16)); ro=ma('ADD',ro,ma('MULTIPLY',rst,.35)); met=ma('SUBTRACT',.85,ma('MULTIPLY',rst,.7))
    elif kind=='madeira':
        gr=noise(26,8,(5,.55,5)); g2=noise(120,4,(6,.5,6)); c=mix(ss(gr,.33,.68),(.085,.034,.014),(.23,.105,.045)); c=mix(ma('MULTIPLY',ss(g2,.5,.62),.5),c,(.045,.018,.008)); c=mix(ma('MULTIPLY',wear,.75),c,(.33,.19,.10)); c=mix(ma('MULTIPLY',ss(scr,.67,.70),.6),c,(.36,.22,.12)); c=mix(ma('MULTIPLY',dirt,.85),c,(.022,.013,.008)); ro=ma('ADD',.42,ma('MULTIPLY',gr,.25))
    elif kind=='polim': c=mix(ss(n2,.3,.7),(.028,.027,.026),(.050,.048,.045)); c=mix(ma('MULTIPLY',wear,.5),c,(.13,.125,.115)); c=mix(ma('MULTIPLY',dirt,.8),c,(.085,.066,.042)); ro=ma('ADD',.58,ma('MULTIPLY',n2,.2))
    elif kind=='borracha': c=mix(ss(n1,.3,.7),(.018,.017,.016),(.045,.040,.034)); ro=.86
    elif kind=='fita': fb=noise(420,2,(1,1,1)); c=mix(ss(fb,.35,.65),(.045,.085,.115),(.085,.135,.165)); c=mix(ma('MULTIPLY',ss(n1,.45,.62),.6),c,(.13,.115,.085)); c=mix(ma('MULTIPLY',wear,.6),c,(.22,.24,.23)); ro=.8
    elif kind=='corda': fb=noise(300,2,(3,12,3)); c=mix(ss(fb,.3,.7),(.075,.080,.045),(.19,.185,.115)); c=mix(ma('MULTIPLY',dirt,.9),c,(.03,.026,.016)); ro=.92
    elif kind=='latao': c=mix(ss(n1,.35,.7),(.42,.27,.085),(.25,.145,.05)); ro=.30; met=.9
    else: c=mix(ss(n1,.35,.7),(.42,.19,.10),(.24,.10,.055)); ro=.34; met=.9
    a=ma('ADD',.34,ma('MULTIPLY',AO,.66)); 
    if mode=='cor': L(mix(1.,(0,0,0),c) if 0 else c,em.inputs[0]) if not isinstance(c,tuple) else None; m2=N('ShaderNodeVectorMath'); m2.operation='SCALE'; L(c,m2.inputs[0]); L(a,m2.inputs[3]); L(m2.outputs[0],em.inputs[0])
    elif mode=='rm':
        cb=N('ShaderNodeCombineColor'); 
        for i,v in enumerate((ro,a,met)):
            if isinstance(v,(int,float)): cb.inputs[i].default_value=v
            else: L(v,cb.inputs[i])
        L(cb.outputs[0],em.inputs[0])
    elif mode=='nor':
        t.nodes.remove(em); b=N('ShaderNodeBsdfDiffuse'); bp=N('ShaderNodeBump'); bp.inputs['Distance'].default_value=.0004; bp.inputs['Strength'].default_value=.55; h={'madeira':noise(26,8,(5,.55,5)),'corda':noise(300,2,(3,12,3)),'fita':noise(420,2)}.get(kind,noise(300,4)); L(h,bp.inputs['Height']); L(bv.outputs[0],bp.inputs['Normal']); L(bp.outputs[0],b.inputs['Normal']); L(b.outputs[0],out.inputs[0])
    return t
def finish(inf,S=2048):
    n=inf['nome']; dg=C.evaluated_depsgraph_get(); parts=[]
    for p,l in list(PARTS.items()):
        if p=='cc': continue
        ms=[]
        for o in l:
            me=D.meshes.new_from_object(o.evaluated_get(dg)); q=D.objects.new(p,me); C.scene.collection.objects.link(q); ms.append(q)
        bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in ms]; C.view_layer.objects.active=ms[0]; bpy.ops.object.join(); q=C.object; q.name='P_'+p; parts.append(q)
    for o in list(D.objects):
        if not o.name.startswith('P_'): D.objects.remove(o)
    for o in parts:
        for f in o.data.polygons: f.use_smooth=True
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5); bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=2e-5); bm.to_mesh(o.data); bm.free(); o.data.set_sharp_from_angle(angle=.65)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in parts]; C.view_layer.objects.active=parts[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0015,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    sc=C.scene; sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.use_denoising=False; sc.render.bake.margin=6; sc.render.bake.use_selected_to_active=False; res={}
    for mode in('cor','rm','nor'):
        im=D.images.new(mode,S,S,float_buffer=True,alpha=False); im.colorspace_settings.name='Non-Color'
        for k,m in MAT.items(): t=nodes(m,k,mode); nd=t.nodes.new('ShaderNodeTexImage'); nd.image=im; t.nodes.active=nd
        bpy.ops.object.bake(type='NORMAL' if mode=='nor' else 'EMIT',use_clear=(True)); a=np.empty(S*S*4,np.float32); im.pixels.foreach_get(a); res[mode]=a.reshape(S,S,4)
    srgb=lambda x:np.where(x<.0031308,x*12.92,1.055*np.clip(x,1e-6,1)**(1/2.4)-.055)
    def sv(a,f):
        i=D.images.new('o',a.shape[1],a.shape[0],alpha=True); i.colorspace_settings.name='Non-Color'; i.alpha_mode='CHANNEL_PACKED'; i.pixels.foreach_set(np.clip(a,0,1).astype(np.float32).ravel()); i.filepath_raw=X+f; i.file_format='PNG'; i.save()
    A=res['cor'].copy(); A[...,:3]=srgb(np.clip(A[...,:3],0,1)); A[...,3]=1; sv(A,'arma_'+n+'_a.png'); N=np.ones((S,S,4),np.float32); N[...,3]=res['nor'][...,0]; N[...,1]=res['nor'][...,1]; N[...,0]=res['rm'][...,0]; N[...,2]=res['rm'][...,2]; sv(N,'arma_'+n+'_n.png')
    mm=D.materials.new('arma_'+n); tt=0
    for o in parts: o.data.materials.clear(); o.data.materials.append(mm); [setattr(f,'material_index',0) for f in o.data.polygons]; o.name=o.name[2:]; o.data.calc_loop_triangles(); tt+=len(o.data.loop_triangles)
    bpy.ops.wm.save_as_mainfile(filepath=R+f'/src_assets/arma_{n}.blend'); import json; json.dump(inf,open(R+f'/src_assets/arma_{n}.json','w'))
    bpy.ops.export_scene.gltf(filepath=O+n+'.glb',export_format='GLB',export_image_format='NONE',export_yup=True); print('OK',n,tt,'tris',[o.name for o in parts])
def prev(n):
    m=D.materials['arma_'+n]; m.use_nodes=True; t=m.node_tree; b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); a=t.nodes.new('ShaderNodeTexImage'); a.image=D.images.load(X+f'arma_{n}_a.png'); a.image.alpha_mode='NONE'; t.links.new(a.outputs[0],b.inputs['Base Color']); q=t.nodes.new('ShaderNodeTexImage'); q.image=D.images.load(X+f'arma_{n}_n.png'); q.image.colorspace_settings.name='Non-Color'; q.image.alpha_mode='CHANNEL_PACKED'; s=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(q.outputs[0],s.inputs[0]); t.links.new(s.outputs[0],b.inputs['Roughness']); t.links.new(s.outputs[2],b.inputs['Metallic'])
    sc=C.scene; cb=t.nodes.new('ShaderNodeCombineColor'); t.links.new(q.outputs[1],cb.inputs[0]); t.links.new(s.outputs[1],cb.inputs[1]); cb.inputs[2].default_value=1; nm=t.nodes.new('ShaderNodeNormalMap'); t.links.new(cb.outputs[0],nm.inputs[1]); t.links.new(nm.outputs[0],b.inputs['Normal'])
    w=D.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.40,.46,1); l=D.objects.new('s',D.lights.new('s','SUN')); l.data.energy=4; l.data.angle=.1; l.rotation_euler=(.7,.3,.8); sc.collection.objects.link(l)
    c=D.objects.new('c',D.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.data.type='ORTHO'; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=False; L=1.12 if n=='fuzil' else .26; ct=Vector((0,.165,.0) if n=='fuzil' else (0,.04,-.005)); c.data.ortho_scale=L; sc.render.resolution_x=1400; sc.render.resolution_y=560 if n=='fuzil' else 900
    for i,d in enumerate(((1,.0,.12),(-1,.35,.35))): c.location=ct+Vector(d).normalized()*3; c.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=R+f'/shots/arma_{n}_{i}.png'; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]; inf={'fuzil':fuzil,'revolver':revolver}[a[0]](); finish(inf); 
    if 'prev' in a: prev(a[0])
