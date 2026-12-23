"""Armas do Fab -> padrão do jogo: frente +Y, cima +Z, origem no gatilho, peças móveis separadas, texturas _a/_n com o mesmo tratamento.
blender -b -P bl_armafab.py -- ak|mosin|revolver|binoculo"""
import bpy,sys,os,json,math,numpy as np
from mathutils import Vector,Matrix
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))+'/'; F=R+'src_assets/dl/fab/'; X=R+'game/a/tex/'; C=bpy.context; D=bpy.data
n=sys.argv[-1]
CFG={'ak':dict(f='ak/x/AK47NoSubdiv.fbx',rot=math.pi,esc=.99,gat=(0,.052,-.008),dec=.55,tex=[('AK',F+'ak/x/textures/AK_',dict(c='Base_color.png',ao='Mixed_AO.png',n='Normal_OpenGL.png',r='Roughness.png',m='Metallic.png'))]),
'mosin':dict(f='mosin/fbx/M91/M91.fbx',rot=math.pi,esc=1.0,gat=(0,.411,.063),dec=1,tex=[('M91',F+'mosin/fbx/M91/textures/M91_',dict(c='Albedo.png',ao='AO.png',n='Normal.png',r='Roughness.png',m='Metallic.png')),('M91_Scope',F+'mosin/fbx/M91/textures/M91_Scope_',dict(c='Albedo.png',ao='AO.png',n='Normal.png',r='Roughness.png',m='Metallic.png'))]),
'revolver':dict(f='revolver/x/source/SW27-2.glb',rot=math.pi/2*3,esc=.0700,gat=(.2,0,1.25),dec=.5,tex=[('Gun',F+'revolver/x/textures/',dict(c='Gun_BaseColor_1.png',n='Gun_Normal_0.png',r='Gun_Metallic-Gun_Roughness_2@channels=G.png',m='Gun_Metallic-Gun_Roughness_2@channels=B.png'))])}[n]
def img(p,S):
    i=D.images.load(p); i.colorspace_settings.name='Non-Color'; i.scale(S,S); a=np.empty(S*S*4,np.float32); i.pixels.foreach_get(a); D.images.remove(i); a=a.reshape(S,S,4); return a[::-1].copy() if n=='revolver' else a
def sv(a,f):
    i=D.images.new('o',a.shape[1],a.shape[0],alpha=True); i.colorspace_settings.name='Non-Color'; i.alpha_mode='CHANNEL_PACKED'; i.pixels.foreach_set(np.clip(a,0,1).astype(np.float32).ravel()); i.filepath_raw=X+f; i.file_format='PNG'; i.save(); D.images.remove(i)
def ruido(S,q,s): # ruído suave em escala q
    r=np.random.default_rng(s).random((q,q)); x=np.linspace(0,q-1.001,S); i=x.astype(int); f=x-i; f=f*f*(3-2*f); a=r[i][:,i]*(1-f)+r[i][:,i+1]*f; b=r[i+1][:,i]*(1-f)+r[i+1][:,i+1]*f; return a*(1-f[:,None])+b*f[:,None]
def trata(nome,base,t,S): # o "filtro" comum: mesma paleta, faixa de rugosidade e sujeira
    c=img(base+t['c'],S)[...,:3]; ao=img(base+t['ao'],S)[...,0] if 'ao' in t else np.ones((S,S)); r=img(base+t['r'],S)[...,0]; m=img(base+t['m'],S)[...,0]; nm=img(base+t['n'],S)
    c=c*(.45+.55*ao[...,None]); l=c@np.array([.3,.59,.11]); c=l[...,None]+(c-l[...,None])*.80; q=np.clip((c[...,0]-c[...,2]-.12)*6,0,1)[...,None]; c=c*(1-q*(.42 if n=='revolver' else 0)); d=.5*ruido(S,24,1)+.3*ruido(S,90,2)+.2*ruido(S,330,3); g=np.clip((d-.47)*3.2,0,1)*(1-.45*m); g=np.clip(g+np.clip((.75-ao)*1.1,0,.6),0,.75)[...,None]
    c=c*(1-g*.5)+np.array([.30,.255,.19])*g*.36; c*=(1.0-.16*m)[...,None]; r=np.clip(r*.72+.24+g[...,0]*.18,.30,.95); m=np.clip(m*(1-g[...,0]*.6),0,1)
    A=np.ones((S,S,4)); A[...,:3]=c; sv(A,nome+'_a.png'); N=np.zeros((S,S,4)); N[...,0]=r; N[...,1]=nm[...,1]; N[...,2]=m; N[...,3]=nm[...,0]; sv(N,nome+'_n.png')
bpy.ops.wm.read_factory_settings(use_empty=True); p=F+CFG['f']; (bpy.ops.import_scene.fbx if p.endswith('fbx') else bpy.ops.import_scene.gltf)(filepath=p)
[D.objects.remove(o) for o in list(D.objects) if o.type not in('MESH','EMPTY')]
def sel(L): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; C.view_layer.objects.active=L[0]
def solto(o): sel([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT'); return list(C.selected_objects)
def bb(o): q=np.array([o.matrix_world@v.co for v in o.data.vertices]); return q.min(0),q.max(0)
G={}; add=lambda k,o:G.setdefault(k,[]).append(o); O=[o for o in D.objects if o.type=='MESH']
if n=='ak':
    for o in solto(O[0]):
        a,b=bb(o); c=(a+b)/2
        k='carregador' if b[2]<.0225 and -.17<c[1]<-.012 and c[2]<.02 and b[1]<-.005 else 'ferrolho' if a[0]<-.04 else 'gatilho' if abs(c[1]-.0545)<.004 and abs(c[2]+.0095)<.004 else 'corpo'; add(k,o)
elif n=='mosin':
    for o in O: add({'M91':'corpo','sight':'corpo','sight_adjust':'corpo','scope':'luneta','bolt':'ferrolho','bolt_02':'manivela'}.get(o.name,'x'),o)
    [D.objects.remove(o) for o in G.pop('x')]
else:
    for o in O:
        if o.name=='Extra':
            for q in solto(o): a,b=bb(q); add('cao' if b[2]>2.3 and a[0]>.75 and b[0]>1.2 and len(q.data.vertices)>40 else 'corpo',q)
        else: add({'Chamber':'tambor','Bullets':'balas','RatchetMechanism':'tambor','Trigger':'gatilho'}.get(o.name,'corpo'),o)
M=Matrix.Scale(CFG['esc'],4)@Matrix.Rotation(CFG['rot'],4,'Z')@Matrix.Translation(-Vector(CFG['gat'])); J={}
for (mn,b,t) in CFG['tex']: S=2048; nm='arma_'+n+('_lun' if 'Scope' in mn else ''); trata(nm,b,t,S if 'Scope' not in mn else 1024); D.materials[mn].name=nm
for k,L in G.items():
    for o in L: o.data=o.data.copy(); o.data.transform(M@o.matrix_world); o.parent=None; o.matrix_world=Matrix()
    sel(L); bpy.ops.object.join() if len(L)>1 else None; o=C.active_object; o.name=k; o.data.name=k
    if CFG['dec']<1 and len(o.data.polygons)>400 and not(n=='revolver' and k=='corpo'): m=o.modifiers.new('d','DECIMATE'); m.ratio=CFG['dec']; bpy.ops.object.modifier_apply(modifier='d')
    q=np.array([v.co for v in o.data.vertices]); J[k]=[q.min(0).round(4).tolist(),q.max(0).round(4).tolist()]
    if k!='corpo': # pivô da peça
        c=(q.min(0)+q.max(0))/2; pv={'gatilho':(c[0],c[1],q[:,2].max()),'cao':(c[0],q[:,1].min()+.4*np.ptp(q[:,1]),q[:,2].min()),'carregador':(c[0],q[:,1].max(),q[:,2].max())}.get(k,c); 
        if k in('tambor','balas'): w=np.array([v.co for v in G['tambor'][0].data.vertices]); pv=J.get('_eixo') or c; J['_eixo']=list(map(float,pv))
        if k=='manivela': pv=((J['ferrolho'][0][0]+J['ferrolho'][1][0])/2,c[1],(J['ferrolho'][0][2]+J['ferrolho'][1][2])/2) if 'ferrolho' in J else c
        o.data.transform(Matrix.Translation(-Vector(pv))); o.location=pv; J[k+'_p']=[round(float(x),4) for x in pv]
    o.data.calc_loop_triangles(); J[k+'_t']=len(o.data.loop_triangles)
cq=np.array([v.co for v in D.objects['corpo'].data.vertices]); fr=cq[cq[:,1]>cq[:,1].max()-.012]; J['boca']=[0,round(float(cq[:,1].max()),4),round(float(fr[:,2].mean()),4)]
if n=='mosin': lq=np.array([D.objects['luneta'].matrix_world@v.co for v in D.objects['luneta'].data.vertices]); e=lq[lq[:,1]<lq[:,1].min()+.01]; J['luneta_eixo']=[round(float(x),4) for x in (e.min(0)+e.max(0))/2]
json.dump(J,open(R+f'src_assets/arma_{n}.json','w'),indent=0)
os.makedirs(R+'game/a/arma',exist_ok=True); bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=R+f'game/a/arma/{n}.glb',export_image_format='NONE',export_tangents=True,use_selection=True); print('OK',n,{k:v for k,v in J.items() if k.endswith(('_t','boca','eixo','_p'))})
