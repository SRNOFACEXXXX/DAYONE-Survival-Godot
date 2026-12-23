"""Sobrado de tijolo (c_sorvete): leva janelas e cornija da frente para as duas paredes cegas; tira o meio-fio solto. Roda uma vez (original em props_antes)."""
import bpy,bmesh,sys,os,shutil,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_props import export,tris,O,R
from mathutils import Matrix,Vector
A=R+'/src_assets/props_antes/c_sorvete.glb'
if not os.path.exists(A): shutil.copy(O+'c_sorvete.glb',A)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=A); o=[o for o in bpy.data.objects if o.type=='MESH'][0]; o.data.transform(o.matrix_world); o.parent=None; o.matrix_world=Matrix()
mt=[m.name for m in o.data.materials]; tj=mt.index('f_sorvete_0'); bm=bmesh.new(); bm.from_mesh(o.data); T=np.array([v.co[:] for f in bm.faces if f.material_index==tj and f.calc_area()>.3 and f.calc_center_median().z>1 for v in f.verts]); a,b=T.min(0),T.max(0); print('OK tijolo',a.round(2),b.round(2))
c=(a+b)/2; cont=lambda s,e:sum(1 for f in bm.faces if f.material_index==mt.index('f_sorvete_2') and abs((f.calc_center_median()[e]-(a if s<0 else b)[e]))<.5)
n={(s,e):cont(s,e) for s in(-1,1) for e in(0,1)}; print('OK janelas por lado',n)
g=[f for f in bm.faces if f.calc_center_median().z<.35 and any((p:=f.calc_center_median())[e]<a[e]-.5 or p[e]>b[e]+.5 for e in(0,1))]; print('OK meio-fio',len(g)); bmesh.ops.delete(bm,geom=g,context='FACES')
fr=[f for f in bm.faces if f.calc_center_median().y<a[1]+.55]; jan=[f for f in fr if f.material_index!=tj and mt[f.material_index]!='f_sorvete_3' and 3.6<f.calc_center_median().z<6.62 and -7.4<f.calc_center_median().x-0<-4.7]; cor=[f for f in fr if mt[f.material_index]=='f_sorvete_1' and f.calc_center_median().z>6.62]; jx=np.mean([f.calc_center_median().x for f in jan]); print('OK janela',len(jan),'cornija',len(cor),'x',jx.round(2),'larg',b[0]-a[0])
for (s,e),k in n.items():
    if k>4: continue
    M=Matrix.Rotation({(1,1):math.pi,(1,0):math.pi/2,(-1,0):-math.pi/2,(-1,1):0}[(s,e)],4,'Z'); L=(b-a)[1-e]; m=6 if L>14 else 4
    prof=float((b if s>0 else a)[e]) # plano da parede cega
    def poe(fs,dx,dy):
        d=bmesh.ops.duplicate(bm,geom=fs); vs=[v for v in d['geom'] if isinstance(v,bmesh.types.BMVert)]
        for v in vs:
            p=M@Vector((v.co.x-dx,v.co.y-a[1]-dy,v.co.z)); p[1-e]+=c[1-e]; p[e]+=prof; v.co=p
    for i in range(m):
        for z in(0,1): # duas fileiras
            u=(i-(m-1)/2)*L/m*.94
            if z: continue
            poe(jan,jx-u,.14)
    poe(cor,c[0],0)
bm.to_mesh(o.data); bm.free(); o.name='c_sorvete'; export(o,O+'c_sorvete.glb'); shutil.copy(O+'c_sorvete.glb',R+'/src_assets/props_cheios/c_sorvete.glb'); print('OK',tris(o))
