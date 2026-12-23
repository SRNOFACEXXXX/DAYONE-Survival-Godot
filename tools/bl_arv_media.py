"""Árvore de meia distância: <n>_m.glb com metade dos cartões (os que ficam crescem) e tronco reduzido"""
import bpy,sys,os,bmesh,numpy as np
from mathutils import Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from bl_props import export,tris,R
rg=np.random.default_rng(5)
for n in ('fir','isl1','isl2','small'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{R}/game/a/veg/{n}.glb'); o=[o for o in bpy.data.objects if o.type=='MESH'][0]; w=o.matrix_world.copy(); o.parent=None; o.matrix_world=w; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); t0=tris(o)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT'); P=[q for q in bpy.data.objects if q.type=='MESH']
    for q in P:
        me=q.data; nm=me.materials[me.polygons[0].material_index].name
        if 'leaf' in nm:
            bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); vis=set(); ilhas=[]
            for v in bm.verts:
                if v.index in vis: continue
                p=[v]; vis.add(v.index); L=[]
                while p:
                    x=p.pop(); L.append(x)
                    for e in x.link_edges:
                        y=e.other_vert(x)
                        if y.index not in vis: vis.add(y.index); p.append(y)
                ilhas.append(L)
            if len(ilhas)<30: print('OK poucas ilhas',n,len(ilhas))
            fora=[]
            for L in ilhas:
                if rg.random()<.5: fora+=L
                else:
                    c=sum((v.co for v in L),Vector())/len(L); b=min(L,key=lambda v:v.co.x**2+v.co.y**2).co.copy() # cresce a partir da ponta junto ao tronco
                    for v in L: v.co=b+(v.co-b)*1.28
            bmesh.ops.delete(bm,geom=fora,context='VERTS'); bm.to_mesh(me); bm.free(); print('  ilhas',len(ilhas))
        else:
            bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); bpy.context.view_layer.objects.active=q; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.003); bpy.ops.object.mode_set(mode='OBJECT'); m=q.modifiers.new('d','DECIMATE'); m.ratio=min(1,500/tris(q)); bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in P]; bpy.context.view_layer.objects.active=P[0]; bpy.ops.object.join(); q=P[0]; q.name=n+'_m'; export(q,f'{R}/game/a/veg/{n}_m.glb'); print('OK',n,t0,'->',tris(q),[m.name for m in q.data.materials])
