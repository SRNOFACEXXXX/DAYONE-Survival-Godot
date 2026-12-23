"""Carro escaneado: tira a rua em volta, tapa a placa real e grava src_assets/dl/fab/carro_holandes/limpo.glb"""
import bpy,bmesh,os,math,numpy as np
from mathutils import Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')+'/src_assets/dl/fab/carro_holandes/'
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=R+'scan.glb'); o=next(o for o in bpy.data.objects if o.type=='MESH'); m=o.matrix_world.copy(); o.parent=None; o.data.transform(m); o.matrix_world.identity()
P=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',P); P=P.reshape(-1,3); z0=np.percentile(P[:,2],2); A=P[P[:,2]>z0+.55]; c=(A[:,:2].min(0)+A[:,:2].max(0))/2; q=A[:,:2]-A[:,:2].mean(0); w,V=np.linalg.eigh(np.cov(q.T)); e=V[:,1]; f=np.array([-e[1],e[0]])
u=(P[:,:2]-c)@e; v=(P[:,:2]-c)@f; au=(A[:,:2]-c)@e; av=(A[:,:2]-c)@f; u0,u1=np.percentile(au,[.02,99.98]); v0,v1=np.percentile(av[A[:,2]<z0+1.],[.3,99.7]); print('CARRO',u0,u1,v0,v1,'chao',z0)
h=P[:,2]; esp=(h>z0+.8)&(h<z0+1.35)
fora=(u<u0-.05)|(u>u1+.05)|((v<v0-.03)|(v>v1+.03))&~esp
# altura do chão por célula: superfície mais baixa -> tira o que está rente ao calçamento
g=.25; I=np.floor((u-u.min())/g).astype(int); J=np.floor((v-v.min())/g).astype(int); K=I*1000+J; borda=(u<u0-.1)|(u>u1+.1)|(v<v0-.1)|(v>v1+.1); X=np.c_[u,v,np.ones(len(u))]; b=borda&(h<z0+.25); co=np.linalg.lstsq(X[b],h[b],rcond=None)[0]; alt=h-X@co; fora|=(alt<.035)|((alt<.16)&((v<v0+.10)|(v>v1-.10)|(u<u0+.12)|(u>u1-.12))); print('plano',co,'fica',(~fora).mean())
bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.nonzero(fora)[0]],context='VERTS')
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5)
# maior ilha
bm.verts.ensure_lookup_table(); vis=set(); G=[]
for s in bm.verts:
    if s in vis: continue
    p=[s]; vis.add(s); gr=[]
    while p:
        a=p.pop(); gr.append(a)
        for l in a.link_edges:
            t=l.other_vert(a)
            if t not in vis: vis.add(t); p.append(t)
    G.append(gr)
G.sort(key=len,reverse=True); print('ilhas',[len(g) for g in G[:6]]); bmesh.ops.delete(bm,geom=[v for g in G if len(g)<800 for v in g],context='VERTS'); bm.to_mesh(o.data); bm.free()
for k in(0,1): # gira para o comprimento ficar em X, apoia no chão
    pass
import mathutils
a=math.atan2(e[1],e[0]); o.data.transform(mathutils.Matrix.Rotation(-a,4,'Z')@mathutils.Matrix.Translation((-c[0],-c[1],0)))
[setattr(i,'name','im') for i in bpy.data.images]
for i in bpy.data.images: i.size[0]>4096 and i.scale(4096,4096)
o.select_set(True); bpy.ops.export_scene.gltf(filepath=R+'limpo.glb',use_selection=True,export_image_format='JPEG',export_jpeg_quality=92); print('OK limpo')
