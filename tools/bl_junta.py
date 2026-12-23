"""Junta os materiais da malha de longe (_l) num só, assando num atlas: um desenho por casa em vez de 14. -- nome[:lado]...
Lê a cópia em src_assets/lod_antes (criada na 1ª vez; apague se refizer o _l com bl_lod). Grava <nome>_l.glb e <mat>_{a,n}.png"""
import bpy,sys,os,re,shutil,time,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_props import export,tris,O,R
TX=f'{R}/game/a/tex/'; S=f'{R}/src_assets/lod_antes/'; os.makedirs(S,exist_ok=True)
g=open(f'{R}/game/src/g.gd',encoding='utf8').read(); CL={k:float(v) for k,v in re.findall(r'"(\w+)":([\d.]+)',re.search(r'const CLARO:=\{(.*?)\}',g).group(1))}; TOM=re.findall(r'"(\w+)"',re.search(r'const TOM:=\[(.*?)\]',g).group(1))
def bake(o,ms,img,modo):
    for m,n in ms:
        t=m.node_tree; t.nodes.clear(); N=t.nodes.new; out=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); t.links.new(e.outputs[0],out.inputs[0]); uv=N('ShaderNodeUVMap'); uv.uv_map=o.data.uv_layers[0].name
        p=TX+n+('_a.png' if modo=='cor' else '_n.png')
        if not os.path.exists(p): raise Exception('sem textura '+p)
        i=N('ShaderNodeTexImage'); i.image=bpy.data.images.load(p,check_existing=True); i.image.alpha_mode='CHANNEL_PACKED'; i.image.colorspace_settings.name='sRGB' if modo=='cor' else 'Non-Color'; t.links.new(uv.outputs[0],i.inputs[0])
        if modo=='cor': x=N('ShaderNodeVectorMath'); x.operation='SCALE'; x.inputs['Scale'].default_value=CL.get(n,1.); t.links.new(i.outputs[0],x.inputs[0]); t.links.new(x.outputs[0],e.inputs[0])
        else: s=N('ShaderNodeSeparateColor'); c=N('ShaderNodeCombineColor'); t.links.new(i.outputs[0],s.inputs[0]); t.links.new(s.outputs[0],c.inputs[0]); t.links.new(s.outputs[2],c.inputs[2]); c.inputs[1].default_value=1. if n in TOM else 0.; t.links.new(c.outputs[0],e.inputs[0])
        a=N('ShaderNodeTexImage'); a.image=img; t.nodes.active=a
    bpy.ops.object.bake(type='EMIT',margin=6,use_clear=True); q=np.empty(len(img.pixels),np.float32); img.pixels.foreach_get(q); return q.reshape(-1,4)
def salva(q,L,p):
    im=bpy.data.images.new('s',L,L,alpha=True); im.alpha_mode='CHANNEL_PACKED'; im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(q.ravel()); im.filepath_raw=p; im.file_format='PNG'; im.save()
for a in sys.argv[sys.argv.index('--')+1:]:
    q=a.split(':'); n=q[0]; L=int(q[1]) if len(q)>1 else 1024; t0=time.time(); src=S+n+'_l.glb'
    if not os.path.exists(src): shutil.copy(O+n+'_l.glb',src)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); o=[o for o in bpy.data.objects if o.type=='MESH'][0]; w=o.matrix_world.copy(); o.parent=None; o.matrix_world=w; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    ms=[]
    for m in o.data.materials: m.use_nodes=True; ms.append((m,m.name.split('.')[0]))
    u=o.data.uv_layers.new(name='atlas'); o.data.uv_layers.active=u; u.active_render=True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.002,area_weight=0.,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=4
    img=bpy.data.images.new('c',L,L,alpha=True); im2=bpy.data.images.new('r',L,L,alpha=True); im2.colorspace_settings.name='Non-Color'
    c=bake(o,ms,img,'cor'); r=bake(o,ms,im2,'rug'); mn=('f_'+n[2:] if n.startswith('c_') else n)+'_lod'
    ch=c[:,3]>.5; print('OK',n,'área usada %.2f'%ch.mean(),'cor média',c[ch][:,:3].mean(0).round(3),'preto %.3f'%(c[ch][:,:3].max(1)<.01).mean())
    A=c.copy(); A[:,3]=r[:,1]; salva(A,L,TX+mn+'_a.png'); B=np.empty_like(r); B[:,0]=np.where(r[:,3]>.5,r[:,0],.8); B[:,1]=.5; B[:,2]=r[:,2]; B[:,3]=.5; salva(B,L,TX+mn+'_n.png')
    # um material só, uma UV só
    while o.data.uv_layers[0].name!='atlas': o.data.uv_layers.remove(o.data.uv_layers[0])
    while len(o.data.uv_layers)>1: o.data.uv_layers.remove(o.data.uv_layers[-1])
    nm=bpy.data.materials.new(mn); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons)); o.data.materials.clear(); o.data.materials.append(nm); nm.use_nodes=True; o.name=n+'_l'; export(o,O+n+'_l.glb'); print('OK',n,len(ms),'-> 1 material, tri',tris(o),'%.0f s'%(time.time()-t0))
