"""Casa do pescador (escaneada): corta chão e bolhas do telhado, refaz o telhado de zinco, assa num atlas -> c_pescador"""
import bpy,bmesh,sys,os,math,json,numpy as np
sys.argv=sys.argv[:1]+['--']; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bl_fab as F
from bl_props import ao,tris,join,R,O
from mathutils import Matrix
D=bpy.data; C=bpy.context; bpy.ops.wm.open_mainfile(filepath=R+'/src_assets/pescador0.blend'); D=F.D=bpy.data; C=F.C=bpy.context
hi=[o for o in D.objects if o.type=='MESH'][0]; hi.name='hi'
X0,X1,Y0,Y1,RX,RZ,INC=-1.9,5.9,-5.2,4.35,2.0,9.25,.55; AX,AY0,AY1=-4.3,-1.75,.85
def teto(x,y): # altura do telhado novo
    z=RZ-abs(x-RX)*INC
    return z if x>X0-.02 else 7.0+(x-X0)*.42
def corta(o,quer):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if not quer(*f.calc_center_median(),f)],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free()
def fora(x,y,z): return not(X0-.3<x<X1+.3 and Y0-.3<y<Y1+.3 or AX-.3<x<=X0 and AY0-.3<y<AY1+.3)
es=hi.copy(); es.data=hi.data.copy(); C.scene.collection.objects.link(es); corta(es,lambda x,y,z,f:fora(x,y,z) and .85<z<3.4 and X0-4.4<x<X1+2.1 and Y0-.6<y<Y1+1.6 and f.calc_area()<.5)
corta(hi,lambda x,y,z,f:not fora(x,y,z) and z<teto(x,y)-.03 and not(f.normal.z>.6 and z>6))
# paredes: planos limpos que recebem a foto do escaneamento
K=1/19.6; V=[];Q=[];U=[]
def par(p,uv): k=len(V); V.extend(p); Q.append(tuple(range(k,k+len(p)))); U.extend([(u*K,v*K) for u,v in uv])
z0=.25; zb=lambda x:RZ-abs(x-RX)*INC-.02; L=Y1-Y0; Wd=X1-X0; e=.15
par([(X1,Y0,z0),(X1,Y1,z0),(X1,Y1,zb(X1)),(X1,Y0,zb(X1))],[(e,e),(e+L,e),(e+L,e+zb(X1)-z0),(e,e+zb(X1)-z0)])
o2=L+2*e; par([(X0,Y1,z0),(X0,Y0,z0),(X0,Y0,zb(X0)),(X0,Y1,zb(X0))],[(o2,e),(o2+L,e),(o2+L,e+zb(X0)-z0),(o2,e+zb(X0)-z0)])
v2=e+zb(X1)-z0+.2; pr=RX-X0; hg=RZ-.02-z0
par([(X0,Y0,z0),(X1,Y0,z0),(X1,Y0,zb(X1)),(RX,Y0,RZ-.02),(X0,Y0,zb(X0))],[(e,v2),(e+Wd,v2),(e+Wd,v2+zb(X1)-z0),(e+pr,v2+hg),(e,v2+zb(X0)-z0)])
o3=Wd+2*e; par([(X1,Y1,z0),(X0,Y1,z0),(X0,Y1,zb(X0)),(RX,Y1,RZ-.02),(X1,Y1,zb(X1))],[(o3,v2),(o3+Wd,v2),(o3+Wd,v2+zb(X0)-z0),(o3+X1-RX,v2+hg),(o3,v2+zb(X1)-z0)])
o4=2*Wd+3*e; ta,tb=teto(AX,0)-.02,6.98; La=AY1-AY0; Wa=X0-AX
par([(AX,AY1,z0),(AX,AY0,z0),(AX,AY0,ta),(AX,AY1,ta)],[(o4,v2),(o4+La,v2),(o4+La,v2+ta-z0),(o4,v2+ta-z0)])
v3=v2+hg+.2; par([(AX,AY0,z0),(X0,AY0,z0),(X0,AY0,tb),(AX,AY0,ta)],[(e,v3+Wa),(e,v3),(e+tb-z0,v3),(e+ta-z0,v3+Wa)]); o5=e+tb-z0+.2; par([(X0,AY1,z0),(AX,AY1,z0),(AX,AY1,ta),(X0,AY1,tb)],[(o5,v3+Wa),(o5,v3),(o5+ta-z0,v3),(o5+tb-z0,v3+Wa)])
print('OK altura do atlas (m)',v3+Wa,'de',1/K)
me=D.meshes.new('par'); me.from_pydata(V,[],Q); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.array(U,np.float32).ravel()); lo=D.objects.new('par',me); C.scene.collection.objects.link(lo); es.hide_render=True
F.assa([hi],lo,2048,'pescador',.32); D.objects.remove(hi)
m=D.materials.new('f_pescador'); lo.data.materials.clear(); lo.data.materials.append(m)
es.hide_render=False; el=es.copy(); el.data=es.data.copy(); C.scene.collection.objects.link(el); F.act(el); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.01); bpy.ops.object.mode_set(mode='OBJECT'); m=el.modifiers.new('d','DECIMATE'); m.ratio=min(1,3200/tris(el)); bpy.ops.object.modifier_apply(modifier='d')
while len(el.data.uv_layers): el.data.uv_layers.remove(el.data.uv_layers[0])
el.data.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT'); F.assa([es],el,1024,'pescador_1',.05); D.objects.remove(es); m=D.materials.new('f_pescador_1'); el.data.materials.clear(); el.data.materials.append(m); C.scene.render.bake.use_selected_to_active=False; lo=join([lo,el])
# telhado novo: duas águas + anexo, com espessura e beiral
V=[];Q=[];U=[]
def aba(a,b,c,d,lu,lv,e=.09): # a-b beiral, c-d cumeeira
    k=len(V); V.extend([a,b,c,d]+[(p[0],p[1],p[2]-e) for p in(a,b,c,d)]); q=[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(3,7,4,0),(2,6,7,3)]
    for i,f in enumerate(q): Q.append(tuple(k+j for j in f)); U.extend([(0,0),(lu,0),(lu,lv),(0,lv)] if i<2 else [(0,0),(.04,0),(.04,.04),(0,.04)])
b=.42; g=.38; ze=RZ-(X1+b-RX)*INC; L=Y1-Y0+2*g; s=(X1+b-RX)*1.14
aba((X1+b,Y0-g,ze),(X1+b,Y1+g,ze),(RX,Y1+g,RZ),(RX,Y0-g,RZ),L/2.4,s/2.4); aba((X0-b,Y1+g,ze),(X0-b,Y0-g,ze),(RX,Y0-g,RZ),(RX,Y1+g,RZ),L/2.4,s/2.4)
aba((AX-.3,AY1+.25,teto(AX-.3,0)),(AX-.3,AY0-.25,teto(AX-.3,0)),(X0+.05,AY0-.25,7.02),(X0+.05,AY1+.25,7.02),1.25,1.2)
me=D.meshes.new('telha'); me.from_pydata(V,[],Q); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.array(U,np.float32).ravel()); mt=D.materials.new('f_celeiro_0'); me.materials.append(mt); t=D.objects.new('telha',me); C.scene.collection.objects.link(t)
lo=join([lo,t]); F.act(lo); lo.data.transform(Matrix.Rotation(-math.pi/2,4,'Z')); P=np.array([v.co for v in lo.data.vertices]); a,b_=P.min(0),P.max(0); lo.data.transform(Matrix.Translation((-(a[0]+b_[0])/2,-(a[1]+b_[1])/2,-.62))); ao(lo,dist=2.); F.fim('c_pescador',lo,[])
