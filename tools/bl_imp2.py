"""Árvore de longe com relevo: 8 vistas de 512 px do MESMO modelo do jogo. _imp_a = cor sem sombra; _imp_n = normal do objeto (eixos do Godot) + oclusão no alfa.
uso: blender -b -P tools/bl_imp2.py -- fir isl1 isl2 small"""
import bpy,sys,os,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bl_veg as V
from bl_props import R,X,reset,save
D=bpy.data; W={"fir":15.55,"isl1":8.21,"isl2":9.76,"small":8.64}; C=512
def dil(a,al): # leva a cor para fora do contorno
    b=a.copy(); b[...,3]=al; return V.bleed(b)[...,:3]
for n in sys.argv[sys.argv.index('--')+1:]:
    reset(); bpy.ops.import_scene.gltf(filepath=f'{R}/game/a/veg/{n}.glb'); bpy.context.view_layer.update(); o=max((x for x in D.objects if x.type=='MESH'),key=lambda x:len(x.data.vertices)); me=o.data; print(n,o.rotation_euler[:],o.scale[:],[m.name for m in me.materials],[c.name for c in me.color_attributes],[round(max(v.co[i] for v in me.vertices),2) for i in range(3)])
    L=len(me.loops); q=np.empty(L*3,np.float32); me.corner_normals.foreach_get('vector',q); q=q.reshape(-1,3); vi=np.empty(L,np.int32); me.loops.foreach_get('vertex_index',vi)
    ca=me.color_attributes[0]; c=np.empty(len(ca.data)*4,np.float32); ca.data.foreach_get('color_srgb' if ca.data_type=='BYTE_COLOR' and '--s' in sys.argv else 'color',c); c=c.reshape(-1,4); ao=c[:,0] if ca.domain=='CORNER' else c[vi,0]; print('oclusao',ao.min(),ao.mean(),ao.max())
    N=np.ones((L,4),np.float32); N[:,0]=q[:,0]*.5+.5; N[:,1]=q[:,2]*.5+.5; N[:,2]=-q[:,1]*.5+.5; O=np.ones((L,4),np.float32); O[:,:3]=ao[:,None]
    for k,v in (('nn',N),('oo',O)): a=me.color_attributes.new(k,'FLOAT_COLOR','CORNER'); a.data.foreach_set('color',v.ravel())
    E=[]
    for m in me.materials:
        m.use_nodes=True; t=m.node_tree; t.nodes.clear(); ti=t.nodes.new('ShaderNodeTexImage'); ti.image=D.images.load(f'{R}/game/a/tex/{m.name}_a.png'); e=t.nodes.new('ShaderNodeEmission'); tr=t.nodes.new('ShaderNodeBsdfTransparent'); mx=t.nodes.new('ShaderNodeMixShader'); ou=t.nodes.new('ShaderNodeOutputMaterial'); at=t.nodes.new('ShaderNodeVertexColor')
        if m.name.endswith('bark'): mx.inputs[0].default_value=1
        else: t.links.new(ti.outputs[1],mx.inputs[0])
        t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(e.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],ou.inputs[0]); E.append((t,ti,at,e))
    F=[np.zeros((C*2,C*4,4),np.float32) for _ in range(2)]; w=W[n]; sc=bpy.context.scene
    for k in range(8):
        P=[]
        for modo in ('cor','nn','oo'):
            for t,ti,at,e in E:
                if modo=='cor': t.links.new(ti.outputs[0],e.inputs[0])
                else: at.layer_name=modo; t.links.new(at.outputs[0],e.inputs[0])
            # cor: sRGB direto; dados: sem curva
            class _: pass
            vs=sc.view_settings; orig=V.render
            a=orig(0,w/2,w,w,0,k*math.pi/4,C,C,spp=10); P.append(a)
        al=P[0][...,3]; y=(1-k//4)*C; x=(k%4)*C; F[0][y:y+C,x:x+C,:3]=dil(P[0],al); F[0][y:y+C,x:x+C,3]=al
        lin=lambda s: np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4) # a gravação em PNG aplica a curva sRGB: desfaz
        F[1][y:y+C,x:x+C,:3]=dil(np.dstack([lin(P[1][...,:3]),al]),al); F[1][y:y+C,x:x+C,3]=dil(np.dstack([lin(P[2][...,:3]),al]),al)[...,0]
    for s,a in zip('an',F): save(a,X+n+'_imp_'+s+'.png')
    print('OK',n,flush=True)
