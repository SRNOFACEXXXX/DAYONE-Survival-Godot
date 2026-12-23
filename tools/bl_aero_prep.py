"""Limpa os modelos do aeródromo antes do bl_fab: armazém LOD2, tanque espelhado, helicóptero sem pá solta, contêiner por cor"""
import bpy,sys,os,math,bmesh,numpy as np
from mathutils import Matrix,Vector
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); F=R+'/src_assets/dl/fab/'; D=bpy.data; C=bpy.context
def exp(p,sel=None):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in (sel or [o for o in D.objects if o.type=='MESH'])]; bpy.ops.export_scene.gltf(filepath=F+p,export_format='GLB',use_selection=True); print('OK exp',p)
def aplica():
    for o in [o for o in D.objects if o.type=='MESH']: w=o.matrix_world.copy(); o.parent=None; o.data=o.data.copy(); o.data.transform(w); o.matrix_world=Matrix()
def ilhas(bm):
    vis=set(); I=[]
    for v in bm.verts:
        if v in vis: continue
        p=[v]; vis.add(v); g=[]
        while p:
            a=p.pop(); g.append(a)
            for e in a.link_edges:
                b=e.other_vert(a)
                if b not in vis: vis.add(b); p.append(b)
        I.append(g)
    return I
q=sys.argv[-1]
if q=='armazem':
    bpy.ops.wm.open_mainfile(filepath=F+'armazem/wse_11.blend',load_ui=False,use_scripts=False); [D.objects.remove(o) for o in list(D.objects) if o.name!='WSE_11_LOD2']; o=D.objects['WSE_11_LOD2']
    for l in C.view_layer.layer_collection.children: l.exclude=False; l.hide_viewport=False
    [setattr(c,'hide_viewport',False) for c in D.collections]; o.hide_viewport=False; o.hide_set(False); aplica(); bm=bmesh.new(); bm.from_mesh(o.data)
    for g in ilhas(bm):
        P=np.array([v.co for v in g]); a,b=P.min(0),P.max(0); m={o.data.materials[f.material_index].name for v in g for f in v.link_faces}
        if (b-a).max()>1.6: print('OK ilha',a.round(2),b.round(2),[x[:14] for x in m])
    exp('armazem/lod2.glb',[o])
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if q=='tanque':
        bpy.ops.wm.fbx_import(filepath=F+'tanque/x/Industrial_Sawmill_Fuel_Tank_Metal_Rusty_01_ybzhaix_Mid.fbx'); aplica(); o=[o for o in D.objects if o.type=='MESH'][0]; m=D.materials.new('tanque'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; o.data.materials.clear(); o.data.materials.append(m); B=F+'tanque/x/Industrial_Sawmill_Fuel_Tank_Metal_Rusty_01_ybzhaix_Mid_2K_'
        for n,s in(('BaseColor','Base Color'),('Roughness','Roughness')): i=t.nodes.new('ShaderNodeTexImage'); i.image=D.images.load(B+n+'.jpg'); i.image.colorspace_settings.name='sRGB' if s=='Base Color' else 'Non-Color'; t.links.new(i.outputs[0],b.inputs[s])
        b.inputs['Metallic'].default_value=.4; bm=bmesh.new(); bm.from_mesh(o.data); E=[e for e in bm.edges if e.is_boundary]; X=np.array([v.co for e in E for v in e.verts]); print('OK borda',len(E),X.min(0).round(3),X.max(0).round(3)); P=np.array([v.co for v in bm.verts]); print('OK caixa',P.min(0).round(3),P.max(0).round(3))
        x=P[:,0].max()-.004 if X[:,0].mean()>0 else P[:,0].min()+.004; k=o.copy(); k.data=o.data.copy(); k.data.transform(Matrix.Translation((2*x,0,0))@Matrix.Scale(-1,4,(1,0,0))); k.data.flip_normals(); C.scene.collection.objects.link(k); exp('tanque/duplo.glb')
    if q=='heli':
        bpy.ops.import_scene.gltf(filepath=F+'helicoptero/helicopter_nypd_crash_project_our_heritage.glb'); aplica()
        for o in [o for o in D.objects if o.type=='MESH']:
            bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005); fora=[]
            for g in ilhas(bm):
                P=np.array([v.co for v in g]); 
                if 0: print('OK ilha',o.name[-22:],len(g),P.min(0).round(2),P.max(0).round(2))
            G=[v for g in ilhas(bm) if (c:=np.array([v.co for v in g]).mean(0))[0]>1.6 and c[1]>3.4 for v in g]; bmesh.ops.delete(bm,geom=G,context='VERTS'); print('OK solta',len(G)); bm.to_mesh(o.data); bm.free()
        exp('helicoptero/limpo.glb')
    if q=='cont':
        bpy.ops.import_scene.gltf(filepath=F+'conteiner/kontener_txt.glb'); aplica(); [exp(f'conteiner/{n}.glb',[o]) for n,o in zip('abc',[o for o in D.objects if o.type=='MESH'])]
