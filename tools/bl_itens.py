"""Itens do inventário (Fab) -> prop do jogo. Feitos 10x maiores (a escala volta em G.ITEMS) para não perder detalhe miúdo. -- nome..."""
import bpy,sys,os,glob,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bl_fab as B
from mathutils import Vector
F=B.F; D=bpy.data
I={ # pasta, arquivo, comprimento horizontal em cm, triângulos, atlas
'i_machadinha':('machadinha','cc0_hatchet.glb',38,2200,512),'i_faca':('faca','tactical_knife.glb',27,2000,512),'i_bussola':('bussola','compass.glb',7.5,2200,512),'i_fosforo':('fosforo','cc0_match_box.glb',5.5,900,512),
'i_isqueiro':('isqueiro','vintage_lighter.glb',4,2000,512),'i_lanterna':('lanterna','tactical_flashlight.glb',16,2200,512),'i_ifak':('ifak','individual_first_aid_kit_ifakdesert_color.glb',17,3200,512),
'i_comprimido':('comprimido',None,4.5,1600,512),'i_cantil':('cantil',None,15,2600,512),'i_corda':('corda',None,34,4200,512),'i_pano':('pano',None,30,1600,512),'i_atadura':('atadura','',10,1800,512)}
def mat(t): # t: dicionário canal->arquivo
    m=D.materials.new('item'); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']
    for k,f in t.items():
        i=n.nodes.new('ShaderNodeTexImage'); i.image=D.images.load(f)
        if k!='Base Color': i.image.colorspace_settings.name='Non-Color'
        if k=='Normal': q=n.nodes.new('ShaderNodeNormalMap'); n.links.new(i.outputs[0],q.inputs['Color']); n.links.new(q.outputs[0],b.inputs['Normal'])
        else: n.links.new(i.outputs[0],b.inputs[k])
    return m
def rolo(): # rolo de atadura: espiral de gaze com a ponta solta, trama desenhada no material
    V=[];Fc=[];uv=[];N=420;r0,r1,h=1.0,4.2,7.0
    for i in range(N+1):
        t=i/N
        if t<.93: a=t/.93*math.tau*9; r=r0+(r1-r0)*t/.93+.05*math.sin(a*3.1)*t; x,z=r*math.cos(a),r*math.sin(a)
        else: q=(t-.93)/.07; x,z=xe+q*5.2,ze-(ze+r1)*min(1,q*1.6)**1.5+.12*math.sin(q*9)
        if t<.93: xe,ze=x,z
        for j in range(9): y=(j/8-.5)*h; V.append((x,y+.06*math.sin(i*.31+j),z)); uv.append((i*.12,j/8*h*.5))
    Fc=[(i*9+j,i*9+j+1,i*9+j+10,i*9+j+9) for i in range(N) for j in range(8)]; me=D.meshes.new('rolo'); me.from_pydata(V,[],Fc); u=me.uv_layers.new(name='UVMap'); [setattr(u.data[l.index],'uv',uv[l.vertex_index]) for l in me.loops]
    o=D.objects.new('rolo',me); bpy.context.scene.collection.objects.link(o); B.act(o); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.09; bpy.ops.object.modifier_apply(modifier='s'); bpy.ops.object.shade_smooth()
    m=D.materials.new('gaze'); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.93; w=[]
    for d in('X','Y'): k=n.nodes.new('ShaderNodeTexWave'); k.bands_direction=d; k.inputs['Scale'].default_value=9; k.inputs['Distortion'].default_value=1.2; c=n.nodes.new('ShaderNodeTexCoord'); n.links.new(c.outputs['UV'],k.inputs['Vector']); w.append(k)
    x=n.nodes.new('ShaderNodeMath'); x.operation='MAXIMUM'; n.links.new(w[0].outputs['Fac'],x.inputs[0]); n.links.new(w[1].outputs['Fac'],x.inputs[1]); r=n.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.34,.32,.27,1); r.color_ramp.elements[1].color=(.70,.68,.61,1); n.links.new(x.outputs[0],r.inputs[0]); n.links.new(r.outputs[0],b.inputs['Base Color']); bp=n.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.4; bp.inputs['Distance'].default_value=.05; n.links.new(x.outputs[0],bp.inputs['Height']); n.links.new(bp.outputs[0],b.inputs['Normal']); me.materials.append(m)
for nome in sys.argv[sys.argv.index('--')+1:]:
    p,f,L,tri,S=I[nome]
    if not f:
        B.reset(); d=F+p+'/x/'; f='limpo.glb'
        if p=='atadura': os.makedirs(F+p,exist_ok=True); rolo()
        else:
            q=[x for x in glob.glob(d+'**/*.fbx',recursive=True)][0]; bpy.ops.wm.fbx_import(filepath=q); t={}
            for k,e in(('Base Color','BaseColor'),('Normal','Normal'),('Roughness','Roughness'),('Metallic','Metalness')):
                g=glob.glob(d+f'*_{e}.jpg')
                if g: t[k]=g[0]
            if p=='comprimido': t={'Base Color':d+'textures/PillBottle.png'}
            m=mat(t)
            for o in D.objects:
                if o.type=='MESH': o.data.materials.clear(); o.data.materials.append(m)
        bpy.ops.export_scene.gltf(filepath=F+p+'/'+f,export_format='GLB')
    B.P[nome]=dict(f=p+'/'+f,usa='.',tri=tri,S=S,L=L/10.,ext=.02); B.fazer(nome)
