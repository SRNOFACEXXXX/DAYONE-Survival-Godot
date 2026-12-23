"""Poste sem buracos: cada peça simplificada por conta própria (o mastro quase inteiro). -> pole.glb e pole_l.glb"""
import bpy,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_props import load,deci,tris,join,recenter,ao,export,O
for nome,frac,minimo in(('pole',.13,60),('pole_l',.02,24)):
    ms=load('modular_electricity_poles'); k=[o for o in ms if o.name.startswith('preset_01')]; [bpy.data.objects.remove(o) for o in ms if o not in k]; ms=k
    for i,m in enumerate(sorted({m for o in ms for m in o.data.materials if m},key=lambda m:m.name)): m.name=f'pole_{i}'
    P=[]
    for o in ms: # separa em ilhas soltas
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT'); P+=list(bpy.context.selected_objects)
    P=sorted(set(P),key=lambda o:-max(o.dimensions)); Z=[]
    for i,o in enumerate(P):
        n=tris(o); g=max(o.dimensions)
        if g<(.09 if nome=='pole' else .43): bpy.data.objects.remove(o); continue
        alvo=max(int(n*frac),(160 if nome=='pole' else 48) if g>3 else (minimo if g>.5 else minimo//2 if nome=='pole' else 12)); deci(o,alvo)
        if i<14: print('PECA',nome,round(g,2),n,'->',tris(o))
        Z.append(o)
    o=join(Z); d=recenter(o); ao(o); o.name=nome; export(o,f'{O}{nome}.glb'); print('OK',nome,tris(o),'t',tuple(round(x,2) for x in d))
