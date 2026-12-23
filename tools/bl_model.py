"""Modelos autorais: carros, barco, torre de rádio, caixa d'água, naufrágio. -- nome...  (exporta glb + AO)"""
import bpy,bmesh,sys,os,math,json,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_props import ao,export,R,tris,reset,join
from bl_tiles import setup_mats
from mathutils import Vector,Matrix
O=R+'/game/a/props/'; D=bpy.data; MT={}
def new(n,bm,mats,smooth=35):
    me=D.meshes.new(n); bm.to_mesh(me); bm.free(); [me.materials.append(MT[m]) for m in mats]; o=D.objects.new(n,me); bpy.context.scene.collection.objects.link(o)
    if smooth: act(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth))
    return o
def act(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def mod(o,t,**k): act(o); m=o.modifiers.new('m',t); [setattr(m,a,b) for a,b in k.items()]; bpy.ops.object.modifier_apply(modifier='m')
def box(c,h,mat,bev=.0,rot=(0,0,0),seg=2):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); [setattr(v,'co',Vector((v.co.x*h[0],v.co.y*h[1],v.co.z*h[2]))) for v in bm.verts]
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,affect='EDGES',profile=.6)
    o=new('b',bm,[mat]); o.matrix_world=Matrix.Translation(c)@Matrix.Rotation(rot[2],4,'Z')@Matrix.Rotation(rot[1],4,'Y')@Matrix.Rotation(rot[0],4,'X'); return o
def lathe(prof,n,mat,c=(0,0,0),axis='y'):
    """prof [(r,h)]"""
    bm=bmesh.new(); rg=[]
    for r,h in prof: rg.append([bm.verts.new((r*math.cos(a),h,r*math.sin(a)) if axis=='y' else (r*math.cos(a),r*math.sin(a),h)) for a in np.linspace(0,2*math.pi,n,endpoint=False)])
    for a,b in zip(rg[:-1],rg[1:]):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    for q in(rg[0],rg[-1]): 
        if prof[0][0]>.001: bm.faces.new(q)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); o=new('l',bm,[mat]); o.location=c; return o
def tube(a,b,r,mat,n=6): a,b=Vector(a),Vector(b); d=b-a; bm=bmesh.new(); bmesh.ops.create_cone(bm,segments=n,radius1=r,radius2=r,depth=d.length,cap_ends=False); o=new('t',bm,[mat]); o.matrix_world=Matrix.Translation((a+b)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4(); return o
def cut(o,c): mod(o,'BOOLEAN',operation='DIFFERENCE',solver='EXACT',object=c); D.objects.remove(c)
def uvbox(o,s=1.8):
    me=o.data
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    u=me.uv_layers.new(name='UVMap'); 
    for p in me.polygons:
        n=p.normal; k=max(range(3),key=lambda i:abs(n[i]))
        for l in p.loop_indices: c=me.vertices[me.loops[l].vertex_index].co; u.data[l].uv=((c.y,c.z) if k==0 else (c.x,c.z) if k==1 else (c.x,c.y)); u.data[l].uv/=s
def finish(n,obs,col=None,s=1.8):
    o=join(obs); act(o); uvbox(o,s); ao(o); o.name=n; export(o,O+n+'.glb'); c=np.array([v.co for v in o.data.vertices]); d=c.max(0)-c.min(0); json.dump({n:{'d':[round(float(d[0]),2),round(float(d[2]),2),round(float(d[1]),2)],'cut':[]}},open(f'{R}/src_assets/meta_m_{n}.json','w')); print('OK',n,tris(o),'tris',d.round(2)); return o
def wheel(x,y,r,flat=0.):
    sd=1 if y>0 else -1; w=.19; T=lathe([(r*.62,-w/2),(r*.8,-w/2-.008),(r*.95,-w/2+.01),(r,-w/2+.04),(r,w/2-.04),(r*.95,w/2-.01),(r*.8,w/2+.008),(r*.62,w/2)],22,'rubber'); 
    H=lathe([(.001,sd*(w/2-.055)),(r*.16,sd*(w/2-.05)),(r*.2,sd*(w/2-.07)),(r*.45,sd*(w/2-.045)),(r*.56,sd*(w/2-.02)),(r*.64,sd*(w/2)),(r*.64,sd*(w/2-.03))],22,'metal'); 
    for o in(T,H): o.location=(x,y,r-flat); 
    if flat:
        act(T); bpy.ops.object.transform_apply(location=True)
        for v in T.data.vertices:
            if v.co.z<0: v.co.y+=(v.co.y-y)*.35; v.co.z=0
    return [T,H]
CARS={ # estações: (x, meia-larg base, cintura, meia-larg teto, z base, z cintura, z teto) frente em -x→ +x traseira
'hatch':dict(st=[(-1.86,.60,.62,.50,.34,.60,.62),(-1.80,.72,.74,.62,.26,.70,.74),(-1.30,.76,.79,.70,.22,.80,.86),(-.92,.77,.80,.70,.20,.86,.94),(-.30,.77,.81,.58,.20,.89,1.38),(.35,.77,.81,.60,.20,.90,1.43),(1.15,.77,.80,.58,.20,.92,1.40),(1.62,.76,.78,.60,.26,.92,1.05),(1.82,.73,.74,.60,.32,.88,.94),(1.86,.62,.64,.5,.40,.70,.74)],wx=(-1.18,1.18),r=.29,cab=(3,7),doors=(-.62,.42),glass=True),
'sedan':dict(st=[(-2.18,.62,.66,.52,.34,.60,.63),(-2.10,.76,.79,.66,.24,.70,.75),(-1.50,.81,.85,.74,.21,.80,.87),(-1.02,.82,.86,.74,.20,.87,.95),(-.32,.82,.87,.60,.20,.90,1.36),(.35,.82,.87,.62,.20,.91,1.41),(.95,.82,.86,.60,.20,.93,1.36),(1.50,.81,.85,.68,.22,.94,1.02),(2.08,.78,.81,.66,.28,.92,.97),(2.18,.66,.70,.56,.38,.72,.76)],wx=(-1.38,1.30),r=.31,cab=(3,7),doors=(-.75,.28,1.12),glass=True),
'pickup':dict(st=[(-2.34,.70,.74,.60,.42,.74,.78),(-2.26,.82,.86,.74,.34,.86,.92),(-1.62,.86,.89,.80,.32,.98,1.05),(-1.16,.86,.90,.80,.32,1.04,1.12),(-.62,.86,.90,.66,.32,1.06,1.62),(-.05,.86,.90,.68,.32,1.07,1.67),(.42,.86,.90,.68,.32,1.07,1.63),(.50,.86,.90,.80,.32,1.05,1.06),(2.30,.86,.89,.80,.36,1.04,1.05),(2.36,.80,.82,.74,.42,.90,.92)],wx=(-1.52,1.45),r=.36,cab=(3,7),doors=(-.98,.36),glass=True,bed=(.58,2.28)),
'van':dict(st=[(-2.12,.62,.70,.50,.42,.92,1.10),(-2.05,.74,.82,.64,.30,1.06,1.42),(-1.86,.80,.85,.70,.26,1.10,1.72),(-1.50,.82,.86,.72,.24,1.12,1.88),(-.4,.83,.86,.74,.24,1.12,1.94),(.6,.83,.86,.74,.24,1.12,1.94),(1.60,.82,.86,.72,.24,1.12,1.90),(2.02,.78,.83,.68,.28,1.10,1.72),(2.12,.66,.72,.56,.40,1.0,1.40)],wx=(-1.28,1.22),r=.32,cab=(0,8),doors=(-1.62,-.72,.35),glass=True)}
def car(n):
    c=CARS[n]; S=c['st']; bm=bmesh.new(); rg=[]
    def ring(s):
        x,wb,wm,wr,zb,zc,zr=s; q=[(0,zb-.0),(wb-.10,zb),(wb,zb+.10),(wm,zb+(zc-zb)*.55),(wm-.01,zc-.05),(wm-.05,zc),(wr+.03,zr-.07),(wr-.05,zr-.012),(0,zr+.025)]; return [bm.verts.new((x,-y,z)) for y,z in q]+[bm.verts.new((x,y,z)) for y,z in q[-2:0:-1]]
    # subdivide estações (interp. linear mantém vincos do capô/para-brisa)
    for s in S: rg.append(ring(s))
    N=len(rg[0]); F={}
    for i,(a,b) in enumerate(zip(rg[:-1],rg[1:])):
        for j in range(N): F[i,j]=bm.faces.new((a[j],a[(j+1)%N],b[(j+1)%N],b[j]))
    bm.faces.new(rg[0]); bm.faces.new(rg[-1][::-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    k0,k1=c['cab']; gl=[]
    for i in range(k0,k1):
        for j in(5,10): 
            if n!='van' and i in(k0,k1-1): continue
            if n=='van' and i in(0,1,7): continue
            if n=='pickup' and i>5: continue
            gl.append([F[i,j]])
    if n=='van': gl.append([F[0,q] for q in(6,7,8,9)]+[F[1,q] for q in(6,7,8,9)])
    else: gl.append([F[k0,q] for q in(6,7,8,9)]); gl.append([F[k1-1,q] for q in(6,7,8,9)])
    if n=='van': gl.append([F[7,q] for q in(6,7,8,9)])
    for g in gl:
        rr=bmesh.ops.inset_region(bm,faces=g,thickness=.045,depth=0,use_even_offset=True); rr=bmesh.ops.inset_region(bm,faces=g,thickness=.012,depth=-.014,use_even_offset=True)
        for f in rr['faces']: f.material_index=2
        for f in g: f.material_index=1
    o=new('body',bm,['carpaint','glass','trim']); 
    if c.get('bed'):
        a,b=c['bed']; cu=box(((a+b)/2,0,1.02),((b-a)/2,.76,.42),'trim'); cut(o,cu)
    r=c['r']
    for wx in c['wx']:
        cu=lathe([(r*1.20,-1.2),(r*1.20,1.2)],24,'trim',(wx,0,r*1.02)); mid=box((wx,0,r),(r*1.4,.52,r*1.5),'trim'); cut(cu,mid); cut(o,cu)
    # vãos de porta e capô
    zs=S[4]; 
    for x in c['doors']:
        for sd in(-1,1): cut(o,box((x,sd*(zs[2]+.03),(zs[4]+.13+zs[5])/2),(.004,.05,(zs[5]-zs[4]-.13)/2),'trim'))
    a,b=min(c['doors']),max(c['doors'])
    for sd in(-1,1): cut(o,box(((a+b)/2,sd*(zs[2]+.03),zs[4]+.13),((b-a)/2,.05,.004),'trim'))
    mod(o,'BEVEL',width=.018,segments=2,limit_method='ANGLE',angle_limit=math.radians(24),use_clamp_overlap=True); act(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50)); mod(o,'WEIGHTED_NORMAL',keep_sharp=True)
    P=[o]; x0,x1=S[0][0],S[-1][0]; zf=S[1][5]; zr=S[-2][5]; w=S[1][2]
    for x,z in((x0-.02,.42 if n!='pickup' else .52),(x1+.02,.44 if n!='pickup' else .54)): P.append(box((x,0,z),(.07,w+.02,.075),'metal' if n in('van','pickup') else 'trim',.03))
    if n!='van': P.append(box((x0+.02,0,zf-.09),(.03,w*.55,.055),'trim',.01)); [P.append(box((x0+.0,0,zf-.12+k*.03),(.03,w*.53,.005),'metal')) for k in range(3)]
    for sd in(-1,1):
        P.append(lathe([(.001,-.0),(.075,-.004),(.092,.012),(.10,.05)],14,'lens',(x0+.035 if n!='van' else x0+.02,sd*w*.76,zf-.09 if n!='van' else .78))); P[-1].rotation_euler=(0,0,-math.pi/2)
        P.append(box((x1-.0,sd*S[-2][2]*.82,zr-.12),(.035,.07,.10),'tail',.012)); P.append(box((-.78 if n!='van' else -1.7,sd*(zs[2]+.09),zs[5]+.06),(.04,.07,.05),'trim',.02)); P.append(box((S[3][0]+.35 if n!='van' else -1.7,sd*(zs[2]+.03),zs[5]+.02),(.012,.05,.012),'trim'))
        for x in c['doors'][1:]: P.append(box((x-.14,sd*(zs[2]+.005),zs[5]-.10),(.07,.012,.013),'metal',.005))
    P.append(box((x0-.092,0,.44 if n!='pickup' else .54),(.004,.2,.06),'plate')); P.append(box((x1+.092,0,.46 if n!='pickup' else .56),(.004,.2,.06),'plate'))
    for sg in(-.18,.22): P.append(tube((S[3][0]+.02,sg,S[3][6]+.035),(S[3][0]+.02+.30,sg+.40,S[3][6]+.27) if n!='van' else (x0+.02,sg+.3,1.35),.008,'trim',4))
    P.append(box((0,0,.30),(abs(x0)*.86,.52,.10),'trim'))
    for i,wx in enumerate(c['wx']):
        for sd in(-1,1): P+=wheel(wx,sd*(S[3][2]-.10),r,.055 if (i,sd) in((0,1),(1,-1)) else 0)
    if n=='pickup': P.append(box((1.43,0,.62),(.83,.74,.02),'wood')); P.append(box((1.2,.25,.85),(.3,.25,.2),'wood',.01,(0,0,.3)))
    if n=='van': P.append(box((.3,0,2.0),(1.0,.6,.015),'metal')); [P.append(tube((x,-.6,2.06),(x,.6,2.06),.012,'metal')) for x in(-.6,0,.6,1.2)]; [P.append(tube((-.7,y,2.06),(1.3,y,2.06),.014,'metal')) for y in(-.6,.6)]
    e=finish(n,P); return e
def hull(L,W,H,mat,mi,t=.05,wreck=False):
    bm=bmesh.new(); rg=[]; ns=15
    for i in range(ns):
        s=i/(ns-1); x=-L/2+L*s; w=W/2*min(1,(1-(max(0,.5-s)/.5)**2.4)+.02)*(1-.22*max(0,s-.6)/.4); sh=H*(1+.38*(max(0,.55-s)/.55)**2+.05*s); k=.50*(max(0,.35-s)/.35)**2*H; rg.append([bm.verts.new((x-.45*(1-s)**4*(a),y*w,k+(sh-k)*a)) for y,a in((0,0),(.34,.05),(.68,.18),(.90,.45),(.98,.75),(1.0,1.0))])
    for a,b in zip(rg[:-1],rg[1:]): [bm.faces.new((a[j],a[j+1],b[j+1],b[j])) for j in range(5)]
    c=bm.verts.new((L/2,0,rg[-1][5].co.z)); [bm.faces.new((rg[-1][j],rg[-1][j+1],c)) for j in range(5)]
    o=new('hull',bm,[mat],60); mod(o,'MIRROR',use_axis=(False,True,False),merge_threshold=.02); mod(o,'SOLIDIFY',thickness=t,offset=-1); act(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40)); return o
def boat():
    P=[hull(7.6,2.6,1.05,'carpaint',0)]; P.append(box((.7,0,.46),(2.4,.80,.03),'wood')); 
    P+= [box((1.3,0,1.50),(.95,.82,.03),'carpaint',.01),box((1.3,0,2.42),(1.15,1.0,.04),'carpaint',.02)]
    for x,y in((.42,-.78),(.42,.78),(2.18,-.78),(2.18,.78)): P.append(box((x,y,1.42),(.05,.05,1.0),'wood',.008))
    for sd in(-1,1): P.append(box((1.3,sd*.80,.95),(.9,.025,.54),'pwood')); P.append(box((1.3,sd*.80,1.98),(.86,.012,.36),'glass'))
    P.append(box((.42,0,.95),(.025,.78,.54),'pwood')); P.append(box((.42,0,1.98),(.012,.74,.36),'glass')); P.append(box((3.55,0,.95),(.28,.24,.42),'trim',.05)); P.append(tube((3.72,0,.8),(3.85,0,-.2),.06,'metal',8))
    P.append(tube((1.3,0,2.45),(1.3,0,4.1),.035,'metal',8)); P.append(tube((1.3,0,4.0),(-3.4,0,1.55),.006,'trim',4)); P.append(tube((1.3,0,4.0),(3.7,0,1.15),.006,'trim',4)); P.append(box((-2.0,0,.75),(.45,.42,.3),'wood',.02))
    for sd in(-1,1):
        for i in range(3): P.append(lathe([(.10,-.05),(.17,-.05),(.17,.05),(.10,.05),(.10,-.05)],12,'rubber',(-1.6+i*1.7,sd*1.32,.85)))
        pts=[(-3.3,.35*sd,1.95),(-2.0,1.08*sd,1.75),(-.4,1.27*sd,1.62)]; P+=[tube(pts[0],pts[1],.016,'metal'),tube(pts[1],pts[2],.016,'metal')]+[tube(p,(p[0],p[1],p[2]-.7),.014,'metal') for p in pts]
    finish('boat',P)
def boat_wreck():
    P=[hull(6.2,2.2,.95,'pwood',0,.045)]; c=box((1.9,.9,.7),(.7,.6,.45),'wood',0,(.3,.2,.4)); cut(P[0],c); [P.append(box((-1.6+i*.75,0,.36),(.03,.60-.05*abs(i-3),.04),'wood')) for i in range(7)]; P.append(box((-.4,0,.68),(.13,1.0,.02),'wood')); P.append(box((1.0,.2,.6),(.13,1.0,.02),'wood',0,(.25,0,.1))); finish('boat_wreck',P,s=1.4)
def tower():
    P=[]; H=34; seg=12; w=lambda z:1.5-1.15*z/H; C=[(1,1),(-1,1),(-1,-1),(1,-1)]
    for i in range(seg):
        z0,z1=H*i/seg,H*(i+1)/seg
        for k in range(4):
            a=(C[k][0]*w(z0),C[k][1]*w(z0),z0); b=(C[k][0]*w(z1),C[k][1]*w(z1),z1); q=C[(k+1)%4]; c=(q[0]*w(z1),q[1]*w(z1),z1); d=(q[0]*w(z0),q[1]*w(z0),z0); P+=[tube(a,b,.055,'tw_r' if i%2 else 'tw_w',4),tube(a,c,.028,'tw_r' if i%2 else 'tw_w',3),tube(b,c,.03,'metal',3)]
            if i<8: P.append(tube(d,b,.028,'tw_r' if i%2 else 'tw_w',3))
    for z in(16.6,30.8): P.append(box((0,0,z),(w(z)+.5,w(z)+.5,.03),'metal'))
    for a,z,r in((.4,25,.75),(2.6,21,.95),(4.4,28,.6)): d=lathe([(.01,0),(r*.5,.08),(r*.85,.24),(r,.36)],18,'dish',(math.cos(a)*(w(z)+.35),math.sin(a)*(w(z)+.35),z)); d.rotation_euler=(0,0,a-math.pi/2); P.append(d)
    P.append(tube((0,0,34),(0,0,39),.04,'metal',5)); [P.append(box((sx*1.5,sy*1.5,.15),(.4,.4,.25),'conc',.03)) for sx,sy in C]; finish('tower',P)
def watertower():
    P=[]; H=11
    for k in range(6): a=k*math.pi/3; P.append(tube((2.5*math.cos(a),2.5*math.sin(a),0),(1.9*math.cos(a),1.9*math.sin(a),H),.11,'metal',8)); b=a+math.pi/3; [P.append(tube((r0*math.cos(a),r0*math.sin(a),z0),(r1*math.cos(b),r1*math.sin(b),z1),.03,'metal',4)) for r0,z0,r1,z1 in((2.5,.3,2.2,5.4),(2.2,5.5,1.92,10.8),(2.2,5.5,2.2,5.5),(1.93,10.7,1.93,10.7))]
    P.append(lathe([(.3,H-1.),(1.6,H-.1),(2.5,H+.6),(2.6,H+.9),(2.6,H+3.9),(2.68,H+3.95),(1.5,H+4.8),(.2,H+5.15)],24,'carpaint',axis='z')); P.append(tube((0,0,0),(0,0,H),.16,'metal',10)); finish('watertower',P)
def fence_wood():
    rg=np.random.default_rng(2); P=[box((x,0,1.0),(.05,.05,1.0),'wood') for x in(-1.2,1.2)]+[box((0,.05,z),(1.2,.02,.05),'wood') for z in(.4,1.5)]; x=-1.12
    while x<1.12:
        w=rg.uniform(.06,.085); h=rg.uniform(.82,.98)
        if rg.random()>.09: P.append(box((x+w,.085,h+.04),(w,.012,h),'wood',0,(0,rg.normal(0,.02),0)))
        x+=2*w+.012
    finish('fence_wood',P,s=1.6)
def fence_rail():
    P=[tube((x,0,-.3),(x+.02,0,1.2),.085,'wood',9) for x in(-1.5,)]+[tube((-1.6,.1,z),(1.6,.1,z+.03),.055,'wood',7) for z in(.45,.92)]; finish('fence_rail',P,s=1.6)
def catavento():
    P=[]; H=9.4; w=lambda z:.95-.78*z/H; C=[(1,1),(-1,1),(-1,-1),(1,-1)]
    for k in range(4):
        P.append(tube((C[k][0]*w(0),C[k][1]*w(0),-.2),(C[k][0]*w(H),C[k][1]*w(H),H),.045,'metal',5)); q=C[(k+1)%4]
        for i in range(5): z0,z1=H*i/5,H*(i+1)/5; P+=[tube((C[k][0]*w(z0),C[k][1]*w(z0),z0),(q[0]*w(z1),q[1]*w(z1),z1),.018,'metal',3),tube((C[k][0]*w(z1),C[k][1]*w(z1),z1),(q[0]*w(z1),q[1]*w(z1),z1),.02,'metal',3)]
    P+=[tube((-.35,0,H+.25),(.55,0,H+.25),.07,'metal',7),tube((.5,0,H+.25),(2.2,0,H+.32),.025,'metal',4),box((2.35,0,H+.40),(.42,.008,.30),'tw_r'),tube((0,0,0),(0,0,H),.03,'metal',4)]
    for i in range(14): # duas pás faltando
        if i in(4,9): continue
        a=i*2*math.pi/14; b=box((0,0,0),(.008,.13,.40),'metal'); b.matrix_world=Matrix.Translation((-.42,math.sin(a)*.86,H+.25+math.cos(a)*.86))@Matrix.Rotation(-a,4,'X')@Matrix.Rotation(.45,4,'Z'); P.append(b)
    for r in(.5,1.18): P+=[tube((-.42,math.sin(i*math.pi/7)*r,H+.25+math.cos(i*math.pi/7)*r),(-.42,math.sin((i+1)*math.pi/7)*r,H+.25+math.cos((i+1)*math.pi/7)*r),.012,'metal',3) for i in range(14)]
    finish('catavento',P)
def cruz():
    P=[box((0,0,.42),(.055,.035,.75),'tw_w',.008),box((0,-.002,.78),(.30,.030,.050),'tw_w',.008),box((0,.75,.03),(.40,.85,.07),'conc',.03)]; finish('cruz',P,s=1.2)
def saco(x,y,z,a,rg): 
    o=box((x,y,z),(.30,.17,.085),'pano',.07,(rg.normal(0,.05),rg.normal(0,.05),a+rg.normal(0,.08)),1); return o
def sacos():
    rg=np.random.default_rng(5); P=[]
    for k in range(6): n=5 if k<4 else 3; P+=[saco(-1.2+i*.58+(k%2)*.28,rg.normal(0,.02),.08+k*.152,0,rg) for i in range(n)]
    finish('sacos',P,s=.9)
def vigia():
    rg=np.random.default_rng(7); P=[]; H=5.2; C=[(1,1),(-1,1),(-1,-1),(1,-1)]
    for k,(x,y) in enumerate(C):
        P.append(tube((x*1.75,y*1.75,-.3),(x*1.25,y*1.25,H+2.35),.11,'wood',7)); q=C[(k+1)%4]
        for i in range(2): z0,z1=.4+i*2.4,2.6+i*2.4; f=lambda z:1.75-.5*z/(H+2.35); P+=[tube((x*f(z0),y*f(z0),z0),(q[0]*f(z1),q[1]*f(z1),z1),.055,'wood',5),tube((x*f(z1),y*f(z1),z1),(q[0]*f(z1),q[1]*f(z1),z1),.06,'wood',5)]
    P.append(box((0,0,H),(1.75,1.75,.05),'wood')); 
    for sx,sy,r in((0,-1.6,0),(0,1.6,0),(1.6,0,1.57),(-1.6,0,1.57)):
        for k in range(5): P+=[saco(sx+((-1.15+i*.58+(k%2)*.26) if r==0 else 0),sy+((-1.15+i*.58+(k%2)*.26) if r else 0),H+.13+k*.152,r,rg) for i in range(5) if not(r==0 and sy>0 and i==2)]
    P.append(box((0,.15,H+2.5),(2.0,2.1,.03),'metal',0,(.10,0,0)))
    for x in(-.32,.32): P.append(tube((x,3.0,-.1),(x,1.72,H+.4),.04,'wood',5))
    for i in range(14): t=i/14; P.append(tube((-.32,3.0-1.28*t,.25+t*5.2),(.32,3.0-1.28*t,.25+t*5.2),.025,'wood',4))
    finish('vigia',P)
J=dict(catavento=catavento,cruz=cruz,sacos=sacos,vigia=vigia,fence_wood=fence_wood,fence_rail=fence_rail,boat=boat,boat_wreck=boat_wreck,tower=tower,watertower=watertower,**{k:(lambda k=k:car(k)) for k in CARS})
def main(a,sheet=True):
    for n in a:
        reset(); MT.clear(); MT.update(setup_mats())
        for k,c in dict(rubber=(.03,.03,.03),trim=(.035,.035,.04),lens=(.7,.7,.66),tail=(.35,.03,.02),plate=(.6,.6,.58),tw_r=(.5,.08,.05),tw_w=(.7,.7,.68),dish=(.6,.6,.58),pano=(.23,.19,.12)).items(): m=D.materials.new(k); m.use_nodes=True; next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(*c,1); m.diffuse_color=(*c,1); MT[k]=m
        J[n]()
if __name__=='__main__': main(sys.argv[sys.argv.index('--')+1:])
