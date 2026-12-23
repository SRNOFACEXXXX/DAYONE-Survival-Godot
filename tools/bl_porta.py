"""Abre as casas do Fab: corta porta, vira a folha para dentro, faz cômodos com luz do céu assada por vértice.
-- nome...   lê src_assets/antes_interior/, grava game/a/props/  (medidas em metros do modelo original; esc = escala final)"""
import bpy,sys,os,math,json,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from bl_props import export,R
D=bpy.data; C=bpy.context
from bl_porta_dados import CASA
TILE={'int_pwood':1.6,'int_floor_w':1.8,'int_plaster_in':2.4,'int_plaster_old':2.4,'int_floor_c':2.4,'int_conc':2.,'int_vidro':1.,'int_wood':1.,'int_f_armazem_0':3.}
def corta(T,c,s): # polígono [(vetor de atributos)] contra coordenada c<=/>= ; devolve dentro,fora
    k,v,sg=c; I=[];Ou=[]; n=len(T)
    for i in range(n):
        a,b=T[i],T[(i+1)%n]; da=(a[k]-v)*sg; db=(b[k]-v)*sg
        (I if da>=0 else Ou).append(a)
        if (da>=0)!=(db>=0): m=a+(b-a)*(da/(da-db)); I.append(m); Ou.append(m)
    return I,Ou
def carrega(n):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{R}/src_assets/antes_interior/{n}.glb'); S=[]
    for o in [o for o in D.objects if o.type=='MESH']:
        me=o.data; me.calc_loop_triangles(); M=np.array(o.matrix_world); V=np.array([v.co for v in me.vertices])@M[:3,:3].T+M[:3,3]; N=np.array([x.vector for x in me.corner_normals])@np.linalg.inv(M[:3,:3]); uv=me.uv_layers.active.data; ca=me.color_attributes[0] if me.color_attributes else None
        for t in me.loop_triangles:
            P_=[]
            for l,v in zip(t.loops,t.vertices): c=ca.data[l if ca.domain=='CORNER' else v].color[0] if ca else 1.; P_.append(np.array([*V[v],*N[l],*uv[l].uv,c]))
            S.append((P_,me.materials[t.material_index].name.split('.')[0]))
        D.objects.remove(o)
    return S
def quad(L,p,n,mat,uvk=None):
    p=[np.array(x,float) for x in p]; n=np.array(n,float); g=np.cross(p[1]-p[0],p[2]-p[0])
    if g@n<0: p=p[::-1]
    ax=int(np.argmax(np.abs(n))); u=[(1,2),(0,2),(0,1)][ax]; t=TILE.get(mat,1.); L.append(([np.array([*q,*n,q[u[0]]/t,-q[u[1]]/t,1.]) for q in p],mat))
def linhas(a,b,ps,cel): # subdivide respeitando as bordas dos vãos
    X=sorted({a,b,*[p for p in ps if a<p<b]}); o=[a]
    for q,r in zip(X,X[1:]): k=max(1,math.ceil((r-q)/cel)); o+=[q+(r-q)*i/k for i in range(1,k+1)]
    return o
def parede(L,eixo,p,u0,u1,z0,z1,nn,mat,furos,cel=.62):
    U=linhas(u0,u1,[x for f in furos for x in f[:2]],cel); Z=linhas(z0,z1,[x for f in furos for x in f[2:]],cel); nv=[0,0,0]; nv[0 if eixo=='x' else 1]=nn
    for a,b in zip(U,U[1:]):
        for c,d in zip(Z,Z[1:]):
            m=((a+b)/2,(c+d)/2)
            if any(f[0]<m[0]<f[1] and f[2]<m[1]<f[3] for f in furos): continue
            q=[(a,c),(b,c),(b,d),(a,d)]; quad(L,[(p,u,z) if eixo=='x' else (u,p,z) for u,z in q],nv,mat)
def caixa(L,x0,x1,y0,y1,z0,z1,mat):
    quad(L,[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],(0,0,1),mat)
    for p,s in((x0,-1),(x1,1)): quad(L,[(p,y0,z0),(p,y1,z0),(p,y1,z1),(p,y0,z1)],(s,0,0),mat)
    for p,s in((y0,-1),(y1,1)): quad(L,[(x0,p,z0),(x1,p,z0),(x1,p,z1),(x0,p,z1)],(0,s,0),mat)
def batente(L,e,a,b,u0,u1,z0,z1,mat,piso=None): # laterais, topo e soleira do vão
    f=lambda p,u,z:(p,u,z) if e=='x' else (u,p,z); nu=lambda s:(0,s,0) if e=='x' else (s,0,0)
    quad(L,[f(a,u0,z0),f(b,u0,z0),f(b,u0,z1),f(a,u0,z1)],nu(1),mat); quad(L,[f(a,u1,z0),f(b,u1,z0),f(b,u1,z1),f(a,u1,z1)],nu(-1),mat)
    quad(L,[f(a,u0,z1),f(b,u0,z1),f(b,u1,z1),f(a,u1,z1)],(0,0,-1),mat); quad(L,[f(a,u0,z0),f(b,u0,z0),f(b,u1,z0),f(a,u1,z0)],(0,0,1),piso or mat)
def malha(nome,S):
    V=[];F=[];N=[];U=[];K=[];M=[];I=[]
    for P_,m in S:
        if len(P_)<3: continue
        if m not in M: M.append(m)
        for i in range(1,len(P_)-1):
            t=[P_[0],P_[i],P_[i+1]]
            if np.linalg.norm(np.cross(t[1][:3]-t[0][:3],t[2][:3]-t[0][:3]))<1e-7: continue
            k=len(V); V+=[x[:3] for x in t]; F.append((k,k+1,k+2)); N+=[x[3:6]/max(np.linalg.norm(x[3:6]),1e-6) for x in t]; U+=[x[6:8] for x in t]; K+=[x[8] for x in t]; I.append(M.index(m))
    me=D.meshes.new(nome); me.from_pydata([tuple(v) for v in V],[],F)
    for m in M: me.materials.append(D.materials.get(m) or D.materials.new(m))
    me.polygons.foreach_set('material_index',I); uv=me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',np.array(U,np.float32).ravel()); c=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.stack([K,K,K,np.ones(len(K))],1).astype(np.float32).ravel()); me.color_attributes.active_color=c
    me.polygons.foreach_set('use_smooth',[True]*len(F)); me.normals_split_custom_set([tuple(x) for x in N]); o=D.objects.new(nome,me); C.collection.objects.link(o); return o
def faz(n):
    J=CASA[n]; S=carrega(n); s0=len(S); folhas=[]
    S=[t for t in S if not any(all(r[0]<x[0]<r[1] and r[2]<x[1]<r[3] and r[4]<x[2]<r[5] for x in t[0]) for r in J.get('tira',[]))]
    def esvazia(S): # tira do miolo dos cômodos tudo que era do modelo original
        for r in J['salas']:
            c=[(0,r[0]-.01,1),(0,r[1]+.01,-1),(1,r[2]-.01,1),(1,r[3]+.01,-1),(2,r[4]-.02,1),(2,r[5]+.02,-1)]; N=[]
            for P_,m in S:
                if any(all((x[k]-v)*g<=0 for x in P_) for k,v,g in c): N.append((P_,m)); continue
                T=P_
                for q in c:
                    if len(T)<3: break
                    T,o=corta(T,q,0)
                    if len(o)>2: N.append((o,m))
            S=N
        return S
    for e,a,b,u0,u1,z0,z1,fl in J['vaos']:
        k=0 if e=='x' else 1; q=1-k; lo,hi=(a-.16,b+.35) if b>a else (b-.35,a+.16); N=[]; fo=[]
        for P_,m in S:
            if min(x[k] for x in P_)<lo or max(x[k] for x in P_)>hi: N.append((P_,m)); continue
            T=P_
            for c in((q,u0,1),(q,u1,-1),(2,z0,1),(2,z1,-1)):
                if len(T)<3: break
                T,o=corta(T,c,0)
                if len(o)>2: N.append((o,m))
            if len(T)>2: fo.append((T,m))
        S=N
        if fl and fo: # folha aberta: gira na dobradiça
            hu=u0 if fl>0 else u1; se=1 if b>a else -1; an=math.radians(98)*fl*se*(1 if k==1 else -1); ca,sa=math.cos(an),math.sin(an); hb=b+se*.03
            for T,m in fo:
                if abs(np.mean([x[3+k] for x in T]))<.5: continue
                R_=[]
                for x in T:
                    y=x.copy(); d=np.zeros(2); d[q]=x[q]-hu; d[k]=(x[k]-a)*.6; r=np.array([ca*d[0]-sa*d[1],sa*d[0]+ca*d[1]]); y[q]=hu+fl*.05+r[q]; y[k]=hb+r[k]; nr=x[3:5]; y[3]=ca*nr[0]-sa*nr[1]; y[4]=sa*nr[0]+ca*nr[1]; R_.append(y)
                folhas.append((R_,m)); v=[]
                for y in R_: z=y.copy(); z[:3]-=y[3:6]*.035; z[3:6]*=-1; v.append(z)
                folhas.append((v[::-1],m))
    L=[]
    for x0,x1,y0,y1,zf,zc,(mp,mf,mt) in J['salas']:
        for e,p,u0,u1,nn in(('x',x0,y0,y1,1),('x',x1,y0,y1,-1),('y',y0,x0,x1,1),('y',y1,x0,x1,-1)):
            fu=[v[3:7] for v in J['vaos'] if v[0]==e and min(v[1],v[2])-.02<=p<=max(v[1],v[2])+.02]+[v[3:7] for v in J.get('jan',[]) if v[0]==e and abs(v[2]-p)<.02]
            parede(L,e,p,u0-.02,u1+.02,zf-.02,zc+.02,nn,mp,[f for f in fu if f[1]>u0 and f[0]<u1],J.get('cel',.62)); parede(L,e,p+nn*.014,u0,u1,zf,zf+.11,nn,'int_wood',[(f[0]-.05,f[1]+.05,f[2]-.1,f[3]) for f in fu if f[1]>u0 and f[0]<u1],9.)
        for z,nz,m in((zf,1,mf),(zc,-1,mt)):
            cl=J.get('clar',[]) if nz<0 else []; X=linhas(x0-.03,x1+.03,[v for q in cl for v in q[:2]]+[u for v in J['vaos'] if v[0]=='y' and nz>0 for u in v[3:5]],J.get('cel',.75)); Y=linhas(y0-.03,y1+.03,[v for q in cl for v in q[2:]]+[u for v in J['vaos'] if v[0]=='x' and nz>0 for u in v[3:5]],J.get('cel',.75)) # clar = telha translúcida
            for a,b in zip(X,X[1:]):
                for c,d in zip(Y,Y[1:]): quad(L,[(a,c,z),(b,c,z),(b,d,z),(a,d,z)],(0,0,nz),'int_vidro' if any(q[0]<(a+b)/2<q[1] and q[2]<(c+d)/2<q[3] for q in cl) else m)
    for v in J['vaos']: batente(L,*v[:7],'int_wood','int_wood')
    for e,a,b,u0,u1,z0,z1 in J.get('jan',[]):
        se=1 if b>a else -1; k=0 if e=='x' else 1; q=1-k; fu=[x[k]*se for P_,m in S if max(x[q] for x in P_)>u0 and min(x[q] for x in P_)<u1 and max(x[2] for x in P_)>z0 and min(x[2] for x in P_)<z1 for x in P_ if abs(x[k]-a)<.3]; p=min(max(fu+[a*se])+.015,b*se-.012)*se; batente(L,e,p,b,u0,u1,z0,z1,'int_wood'); f=lambda pp,u,z:(pp,u,z) if e=='x' else (u,pp,z); nv=(se,0,0) if e=='x' else (0,se,0)
        quad(L,[f(p,u0,z0),f(p,u1,z0),f(p,u1,z1),f(p,u0,z1)],nv,'int_vidro'); um=(u0+u1)/2; zm=z0+(z1-z0)*.62
        for r in((um-.03,um+.03,z0,z1),(u0,u1,zm-.03,zm+.03),(u0,u0+.05,z0,z1),(u1-.05,u1,z0,z1),(u0,u1,z0,z0+.05),(u0,u1,z1-.05,z1)): quad(L,[f(p+se*.025,r[0],r[2]),f(p+se*.025,r[1],r[2]),f(p+se*.025,r[1],r[3]),f(p+se*.025,r[0],r[3])],nv,'int_wood')
    LB=[]
    for x in J.get('bloco',[]): caixa(LB,*x)
    S=esvazia(S); casca=malha('casca',S+folhas); den=malha('dentro',L); blo=malha('blocos',LB) if LB else None
    # luz do céu por vértice: porta aberta e vidraças
    sc=C.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=160; sc.cycles.max_bounces=6; sc.world=D.worlds.new('w'); sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
    for m in D.materials:
        m.use_nodes=True; T=m.node_tree; T.nodes.clear(); o=T.nodes.new('ShaderNodeOutputMaterial'); s=T.nodes.new('ShaderNodeEmission' if m.name=='int_vidro' else 'ShaderNodeBsdfDiffuse'); s.inputs[0].default_value=(.55,.55,.55,1) if m.name!='int_vidro' else (.6,.6,.6,1); T.links.new(s.outputs[0],o.inputs[0])
    mc=D.materials.new('ceu'); mc.use_nodes=True; T=mc.node_tree; T.nodes.clear(); o_=T.nodes.new('ShaderNodeOutputMaterial'); e_=T.nodes.new('ShaderNodeEmission'); T.links.new(e_.outputs[0],o_.inputs[0]); bpy.ops.mesh.primitive_uv_sphere_add(radius=28); ceu=C.object; ceu.data.materials.append(mc)
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-.3)); g=C.object; g.data.materials.append(D.materials['int_wood'])
    bpy.ops.object.select_all(action='DESELECT'); den.select_set(True); C.view_layer.objects.active=den; sc.render.bake.target='VERTEX_COLORS'; sc.render.bake.use_pass_color=False; sc.render.bake.use_pass_direct=True; sc.render.bake.use_pass_indirect=True
    if blo: blo.hide_render=True # pilar e degrau não mancham a parede (luz por vértice é grossa)
    bpy.ops.object.bake(type='DIFFUSE')
    if blo: blo.hide_render=False; bpy.ops.object.select_all(action='DESELECT'); blo.select_set(True); C.view_layer.objects.active=blo; bpy.ops.object.bake(type='DIFFUSE'); den.select_set(True); C.view_layer.objects.active=den; bpy.ops.object.join(); den=C.object
    if os.environ.get('VE'):
        s0_=J['salas'][-1]; cam=D.objects.new('c',D.cameras.new('c')); C.collection.objects.link(cam); sc.camera=cam; cam.data.lens=18; cam.location=(s0_[1]-.4,s0_[3]-.4,s0_[4]+1.6); print("CAM",tuple(cam.location),[(o.name,tuple(round(x,1) for x in o.dimensions),tuple(round(x,1) for x in o.location),o.hide_render) for o in D.objects])
        from mathutils import Vector
        cam.rotation_euler=(Vector((s0_[0],s0_[2],s0_[4]+1.))-cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x=640; sc.render.resolution_y=400; sc.cycles.samples=24; sc.view_settings.view_transform='Standard'; sc.render.filepath=R+'/shots/ve_int.png'; bpy.ops.render.render(write_still=True)
    D.objects.remove(g); D.objects.remove(ceu)
    # mistura o que é igual em posição e normal (tira ruído do cozimento)
    me=den.data; co=np.array([v.co for v in me.vertices]); nn=np.zeros((len(co),3)); 
    for l in me.loops: nn[l.vertex_index]=me.corner_normals[l.index].vector
    c=np.zeros(len(co)*4,np.float32); a=me.color_attributes['Col']; a.data.foreach_get('color',c); c=c.reshape(-1,4); ky=np.round(np.concatenate([co*200,nn*4],1)).astype(int); _,iv=np.unique(ky,axis=0,return_inverse=True); iv=iv.ravel(); w=np.bincount(iv); md=np.bincount(iv,c[:,0])/w; v=np.clip(md[iv]*2.2,0,1)**.62; v=np.clip(v*float(np.clip(.30/np.median(v),1.,1.8)),0,1); # casa escura demais clareia até dar para ver a parede
    for e_,a_,b_,u0,u1,z0,z1,_ in J['vaos'][:1]+[q for q in J['vaos'][1:] if q[7] or abs(q[1]-q[2])>.4]: # soleira de porta para a rua: o vértice fica debaixo da parede e saía preto
        k_=0 if e_=='x' else 1; so=(np.abs(co[:,k_]-b_)<.06)&(co[:,1-k_]>u0-.05)&(co[:,1-k_]<u1+.05)&(np.abs(co[:,2]-z0)<.05)&(nn[:,2]>.7); v[so]=np.maximum(v[so],.82)
    print('luz',n,'mediana %.3f p90 %.3f max %.3f'%(np.median(v),np.percentile(v,90),v.max())); c[:,:3]=v[:,None]; a.data.foreach_set('color',c.ravel())
    bpy.ops.object.select_all(action='DESELECT'); casca.select_set(True); den.select_set(True); C.view_layer.objects.active=casca; bpy.ops.object.join(); o=C.object; o.data.color_attributes.active_color=o.data.color_attributes['Col']
    k=J.get('esc',1.); o.scale=(k,k,k); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.name=n; SD=os.environ.get('SAIDA',f'{R}/game/a/props'); export(o,f'{SD}/{n}.glb')
    json.dump(dict(salas=[[x*k for x in s[:6]] for s in J['salas']],vaos=[[v[0]]+[x*k for x in v[1:7]] for v in J['vaos']],esc=k),open(f'{R}/src_assets/interior_{n}.json','w')); print('OK',n,'tri antes',s0,'depois',len(o.data.polygons),'interior',len(L))
if __name__=='__main__':
    for n in sys.argv[sys.argv.index('--')+1:]: faz(n)
