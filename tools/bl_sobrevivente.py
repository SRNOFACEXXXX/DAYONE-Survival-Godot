"""Esqueleto da sobrevivente -> src_assets/sobrevivente_2.blend (as malhas entram depois, inteiras, por tools/su_pele.py). blender -b -P bl_sobrevivente.py -- sobrevivente"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from bl_pers import *
S=__import__('ho_juntas' if 'homem' in sys.argv else 'su_juntas'); NOME='homem' if 'homem' in sys.argv else 'sobrevivente'
for s in 'lr': PAI.update({f'upperarm_twist_01_{s}':f'upperarm_{s}',f'upperarm_twist_02_{s}':f'upperarm_{s}'})
H={k:Vector((q[0],-q[2],q[1])) for k,q in((k,S.m(p)) for k,p in S.C.items())}; rg=esqueleto(H)
bpy.context.view_layer.objects.active=rg; bpy.ops.object.mode_set(mode='EDIT')
for s in 'lr': # as torções apontam ao longo do osso delas
    for t,b in(('upperarm_twist_01','lowerarm'),('upperarm_twist_02','lowerarm'),('lowerarm_twist_01','hand')): e=rg.data.edit_bones[f'{t}_{s}']; e.tail=e.head+(H[f'{b}_{s}']-e.head).normalized()*.05; e.roll=rg.data.edit_bones[t.split('_')[0]+'_'+s].roll
bpy.ops.object.mode_set(mode='OBJECT')
me=D.meshes.new('marca'); v=[];f=[]
for n in PAI: i=len(v); h=H[n]; v+=[h,h+Vector((.01,0,0)),h+Vector((0,0,.01))]; f.append((i,i+1,i+2))
me.from_pydata(v,[],f); me.uv_layers.new(); o=D.objects.new('marca',me); C.scene.collection.objects.link(o); W=[{n:1.} for n in PAI for _ in range(3)]; pesos(o,W,rg); acaba(o,'marca'); pesos(o,W,rg); grava(NOME,rg)
