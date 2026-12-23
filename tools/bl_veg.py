"""Vegetação: árvore real -> tronco reduzido + cartões de folhagem renderizados + impostor 8 vistas. -- nome..."""
import bpy,sys,os,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_props import S,X,R,save,pack,export,reset,load,src,ao,deci,recenter,tris
from mathutils import Vector
O=R+'/game/a/veg/'; rng=np.random.default_rng(7); D=bpy.data
def emis(m,tint=(1,1,1)):
    """troca Principled por emissão do albedo (render sem luz)"""
    t=m.node_tree; b=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not b: return
    e=t.nodes.new('ShaderNodeEmission'); tr=t.nodes.new('ShaderNodeBsdfTransparent'); mx=t.nodes.new('ShaderNodeMixShader')
    bc=b.inputs['Base Color']
    if bc.links: t.links.new(bc.links[0].from_socket,e.inputs[0])
    else: e.inputs[0].default_value=bc.default_value
    al=b.inputs['Alpha']
    if al.links: t.links.new(al.links[0].from_socket,mx.inputs[0])
    else: mx.inputs[0].default_value=1
    t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(e.outputs[0],mx.inputs[2])
    o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL'); t.links.new(mx.outputs[0],o.inputs[0])
def render(cx,cz,w,h,rx,rz,px,py,y=0,cy=None,spp=12):
    """render ortográfico RGBA; rz=ângulo da câmera em torno de Z"""
    sc=bpy.context.scene; c=sc.camera
    if not c: c=D.objects.new('c',D.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c
    c.data.type='ORTHO'; c.data.ortho_scale=max(w,h); c.data.clip_end=500
    d=Vector((math.sin(rz),-math.cos(rz),0)); ctr=Vector((cx,cy or 0,cz)); c.location=ctr+d*100; c.rotation_euler=(math.pi/2,0,rz)
    sc.render.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0; sc.cycles.transparent_max_bounces=160; sc.render.film_transparent=True; sc.cycles.filter_width=1.0
    sc.view_settings.view_transform='Standard'; sc.render.resolution_x=px; sc.render.resolution_y=py; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
    p=bpy.app.tempdir+'r.png'; sc.render.filepath=p; bpy.ops.render.render(write_still=True)
    i=D.images.load(p); i.colorspace_settings.name='Non-Color'; i.alpha_mode='CHANNEL_PACKED'; a=np.empty(px*py*4,np.float32); i.pixels.foreach_get(a); D.images.remove(i); return a.reshape(py,px,4)
def bleed(a):
    """preenche a cor dos pixels transparentes (evita halo nos mips)"""
    def rec(c,w):
        h,k=w.shape
        if min(h,k)<=1: return c/np.maximum(w[...,None],1e-6)
        c2=c.reshape(h//2,2,k//2,2,3).sum((1,3)); w2=w.reshape(h//2,2,k//2,2).sum((1,3)); up=rec(c2,w2).repeat(2,0).repeat(2,1)
        f=np.clip(w,0,1)[...,None]; return (c/np.maximum(w[...,None],1e-6))*f+up*(1-f)
    w=(a[...,3]>.5).astype(np.float32); a=a.copy(); a[...,:3]=rec(a[...,:3]*w[...,None],w); return a
def raw(o):
    me=o.data; me.calc_loop_triangles(); nt=len(me.loop_triangles); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)
    f=np.empty(nt*3,np.int32); me.loop_triangles.foreach_get('vertices',f); l=np.empty(nt*3,np.int32); me.loop_triangles.foreach_get('loops',l); m=np.empty(nt,np.int32); me.loop_triangles.foreach_get('material_index',m)
    u=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',u); return v,f.reshape(-1,3),u.reshape(-1,2)[l].reshape(-1,3,2),m
def mk(name,v,f,uv,mats,mi=None,nor=None,col=None):
    """malha a partir de arrays (f em índices de v, uv por canto)"""
    us,inv=np.unique(f,return_inverse=True); me=D.meshes.new(name); f2=inv.reshape(-1,3); me.vertices.add(len(us)); me.vertices.foreach_set('co',v[us].astype(np.float32).ravel())
    n=len(f2); me.loops.add(n*3); me.loops.foreach_set('vertex_index',f2.ravel().astype(np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(0,n*3,3,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(n,3,np.int32))
    if mi is not None: me.polygons.foreach_set('material_index',mi.astype(np.int32))
    me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.astype(np.float32).ravel()); me.update(calc_edges=True)
    if col is not None: c=me.color_attributes.new('Col','BYTE_COLOR','POINT'); q=np.ones((len(us),4),np.float32); q[:,:3]=col[us]; c.data.foreach_set('color',q.ravel()); me.color_attributes.active_color=c
    if nor is not None: me.polygons.foreach_set('use_smooth',np.ones(n,bool)); me.normals_split_custom_set_from_vertices([tuple(x) for x in nor[us]])
    for m in mats: me.materials.append(m)
    o=D.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def comps(f,nv):
    l=np.arange(nv)
    for _ in range(200):
        m=l[f].min(1); n=l.copy()
        for k in range(3): np.minimum.at(n,f[:,k],m)
        n=n[n]
        if (n==l).all(): break
        l=n
    return l
def quads(P,Rt,U,s,cell,N,C):
    """P centro, Rt/U eixos, s tamanho, cell índice 2x2"""
    n=len(P); co=np.array([[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]]); v=(P[:,None]+Rt[:,None]*co[None,:,:1]*s[:,None,None]+U[:,None]*co[None,:,1:]*s[:,None,None]).reshape(-1,3)
    b=np.arange(n)[:,None]*4; f=np.concatenate([b+[0,1,2],b+[0,2,3]],1).reshape(-1,3); uvq=(co+.5)[None]*.5+np.stack([cell%2,cell//2],1)[:,None]*.5; uv=uvq.reshape(-1,2)[f]
    return v,f,uv,N.repeat(4,0),C.repeat(4,0)
def unit(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-6)
def mat(n): m=D.materials.new(n); m.use_nodes=True; return m
def impostor(n,o,texs,spp=6):
    """8 vistas 4x2 do LOD0 (com AO), 256px cada"""
    for m in o.data.materials:
        t=m.node_tree; b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); im=D.images.load(X+texs[m.name]+'_a.png'); ti=t.nodes.new('ShaderNodeTexImage'); ti.image=im; at=t.nodes.new('ShaderNodeVertexColor'); at.layer_name='Col'; sp=t.nodes.new('ShaderNodeSeparateColor'); mu=t.nodes.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1
        t.links.new(at.outputs[0],sp.inputs[0]); t.links.new(ti.outputs[0],mu.inputs[6]); t.links.new(sp.outputs[0],mu.inputs[7]); t.links.new(mu.outputs[2],b.inputs['Base Color']); t.links.new(ti.outputs[1],b.inputs['Alpha']); emis(m)
    c=np.array([v.co for v in o.data.vertices]); r=np.abs(c[:,:2]).max()*1.02; h=c[:,2].max()*1.02; w=max(2*r,h); A=np.zeros((512,1024,4),np.float32)
    for k in range(8):
        a=render(0,w/2,w,w,0,k*math.pi/4,256,256,spp=spp); a=bleed(a); y=(1-k//4)*256; x=(k%4)*256; A[y:y+256,x:x+256]=a
    save(A,X+n+'_imp_a.png'); return float(w)
def tree(n,s,K,cs,scale,nt=1500,nb=900):
    ms=load(s); o=ms[0]; mats=list(o.data.materials); v,f,uv,mi=raw(o); v=v.copy(); base=v[v[:,2]<v[:,2].min()+.3][:,:2].mean(0); v[:,:2]-=base; v[:,2]-=v[:,2].min()
    leaf=[i for i,m in enumerate(mats) if 'leaves' in m.name][0]; tr=[i for i,m in enumerate(mats) if 'leaves' not in m.name and 'branches' not in m.name][0]; br=[i for i,m in enumerate(mats) if 'branches' in m.name][0]
    D.objects.remove(o); lf=mi==leaf; lc=v[f[lf]].mean(1)
    # k-means dos centros de folhas
    p=lc[rng.choice(len(lc),min(24000,len(lc)),False)]; c=p[rng.choice(len(p),K,False)]
    for _ in range(8):
        i=np.argmin(((p[:,None]-c[None])**2).sum(2),1) if len(p)*K<9e6 else np.concatenate([np.argmin(((q[:,None]-c[None])**2).sum(2),1) for q in np.array_split(p,12)])
        for k in range(K):
            if (i==k).any(): c[k]=p[i==k].mean(0)
    cnt=np.bincount(i,minlength=K)
    # texturas de tronco
    pack(mats[tr],1024,n+'_bark'); 
    for m in mats: emis(m)
    # 4 recortes da copa
    fc=v[f].mean(1); A=np.zeros((1024,1024,4),np.float32); order=np.argsort(-cnt)[:40]; pick=rng.choice(order,4,False)
    for k,q in enumerate(pick):
        d=np.linalg.norm((fc-c[q])*[1,1,1.05],axis=1); an=np.arctan2(fc[:,2]-c[q][2],fc[:,0]-c[q][0]); sel=(d<cs*.46*(.8+.2*np.sin(an*5+k)))&(mi!=tr)
        t=mk('t',v,f[sel],uv[sel],mats,mi[sel]); a=render(c[q][0],c[q][2],cs,cs,0,0,512,512,cy=c[q][1]); D.objects.remove(t); A[(k//2)*512:(k//2)*512+512,(k%2)*512:(k%2)*512+512]=bleed(a)
    save(A,X+n+'_leaf_a.png'); cov=(A[...,3]>.5).mean()
    # madeira
    def wood(sel,target,name):
        w=mk('w',v,f[sel],uv[sel],[mat(name)]); bpy.context.view_layer.objects.active=w; bpy.ops.object.select_all(action='DESELECT'); w.select_set(True); deci(w,target); return w
    st=mi==tr; W=[wood(st,nt,n+'_bark')]
    sb=np.where(mi==br)[0]
    if len(sb):
        l=comps(f[sb],len(v)); g=l[f[sb][:,0]]; ids,inv=np.unique(g,return_inverse=True); vc=v[f[sb]].reshape(-1,3); inv3=inv.repeat(3); lo=np.full((len(ids),3),1e9); hi=-lo; np.minimum.at(lo,inv3,vc); np.maximum.at(hi,inv3,vc); sz=np.linalg.norm(hi-lo,axis=1); kp=np.argsort(-sz)[:60]; W.append(wood(sb[np.isin(inv,kp)],nb,n+'_bark'))
        W[-1].data.materials[0]=W[0].data.materials[0]
    ctr=lc.mean(0); ext=np.percentile(np.abs(lc-ctr),95,axis=0); q=(c-ctr)/ext; out=unit(q+[0,0,.25]); depth=np.linalg.norm(q,axis=1)
    aoq=np.clip(.35+.5*depth+.25*q[:,2],.25,1); rep=2; Pc=np.repeat(c,rep,0); Oo=np.repeat(out,rep,0); az=rng.uniform(0,6.283,len(Pc)); az[1::2]=az[::2]+1.4
    Rt=np.stack([np.cos(az),np.sin(az),rng.uniform(-.25,.25,len(Pc))],1); Rt=unit(Rt); U=unit(np.cross(np.cross(Rt,[0,0,1]),Rt)*-1); U=np.where(U[:,2:]<0,-U,U); U=unit(U+rng.normal(0,.25,U.shape))
    s_=cs*np.repeat(np.clip((cnt/cnt.mean())**.33,.75,1.35),rep)*rng.uniform(.95,1.2,len(Pc)); a3=np.repeat(aoq,rep); C=np.stack([a3,np.clip(depth.repeat(rep)*.8,0,1),rng.uniform(0,1,K).repeat(rep)],1)
    qv,qf,quv,qn,qc=quads(Pc,Rt,U,s_,rng.integers(0,4,len(Pc)),Oo,C); vn=unit(unit(qv-Pc.repeat(4,0))*.5+qn); L=mk('leaf',qv,qf,quv,[mat(n+'_leaf')],nor=vn,col=qc)
    for w in W:
        co=np.array([x.co for x in w.data.vertices]); cc=np.ones((len(co),4),np.float32); hq=np.clip(co[:,2]/max(ctr[2],1),0,1); cc[:,0]=np.clip(.75-.35*hq,.3,1); cc[:,1]=0; cc[:,2]=.5
        while w.data.color_attributes: w.data.color_attributes.remove(w.data.color_attributes[0])
        a=w.data.color_attributes.new('Col','BYTE_COLOR','POINT'); a.data.foreach_set('color',cc.ravel()); w.data.color_attributes.active_color=a; w.data.polygons.foreach_set('use_smooth',np.ones(len(w.data.polygons),bool))
    fin(n,W+[L],scale,f'cobertura {cov:.2f}')
def fin(n,obs,scale,info=''):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[-1]; bpy.ops.object.join(); o=bpy.context.object; o.name=n
    for x in o.data.vertices: x.co*=scale
    export(o,O+n+'.glb'); w=impostor(n,o,{m.name:m.name for m in o.data.materials}); h=max(x.co.z for x in o.data.vertices); print(f'OK {n} {tris(o)}t alt {h:.1f} imp {w:.2f} {info}')
def palm(n='palm'):
    reset(); sc=bpy.context.scene
    # textura da folha: folíolos em geometria
    V=[];F=[];Cc=[]
    for sd in(-1,1):
        for i in range(120):
            t=i/119; x=.04+t*.94; L=.50*math.sin(math.pi*min(1,t*.86+.14))**.7+.03; a=math.radians(62-34*t+rng.normal(0,4)); d=np.array([math.cos(a),0,sd*math.sin(a)]); pd=np.array([-d[2],0,d[0]]); w=.0052; p=np.array([x,rng.uniform(-.01,.01),0]); g=rng.uniform(.75,1.15); dry=rng.random()<.07; k=len(V)
            V+=[p-pd*w*.6,p+pd*w*.6,p+d*L*.5+pd*w,p+d*L*.5-pd*w,p+d*L+np.array([.03,0,0])]; F+=[[k,k+1,k+2],[k,k+2,k+3],[k+3,k+2,k+4]]; Cc+=[np.array([.30,.24,.09] if dry else [.115,.175,.04])*g*(1 if j<4 else 1.25) for j in range(5)]
    k=len(V); V+=[np.array(q) for q in([0,-.02,-.009],[0,-.02,.009],[1,-.02,.002],[1,-.02,-.002])]; F+=[[k,k+1,k+2],[k,k+2,k+3]]; Cc+=[np.array([.33,.3,.13])]*4
    V=np.array(V);F=np.array(F); m=mat('f'); t=m.node_tree; vc=t.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Col'; b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); t.links.new(vc.outputs[0],b.inputs['Base Color']); emis(m)
    o=mk('fr',V,F,np.zeros((len(F),3,2)),[m],col=np.array(Cc)); a=render(.5,0,1,1,0,0,1024,1024,spp=16); a=a[256:768]; save(bleed(a),X+n+'_leaf_a.png'); D.objects.remove(o)
    im=D.images.load(S+'../tex/palm_tree_bark_Diffuse.jpg'); from bl_props import arr
    A=arr(im,512); A[...,3]=1; save(A,X+n+'_bark_a.png'); N=np.zeros((512,512,4),np.float32); q=arr(D.images.load(S+'../tex/palm_tree_bark_nor_gl.jpg'),512); N[...,3]=q[...,0];N[...,1]=q[...,1];N[...,0]=.9; save(N,X+n+'_bark_n.png')
    H=8.5; sg=12; sd=9; ts=np.linspace(0,1,sg+1); ax=lambda t:np.array([1.5*t**1.8,0,H*t]); V=[];U=[]
    for t in ts:
        r=.17-.07*t+.12*math.exp(-t*14)
        for j in range(sd+1): an=j/sd*2*math.pi; V.append(ax(t)+[r*math.cos(an),r*math.sin(an),0]); U.append([j/sd*2,t*H/1.2])
    V=np.array(V);U=np.array(U);F=[]
    for i in range(sg):
        for j in range(sd): a=i*(sd+1)+j; b_=a+sd+1; F+=[[a,a+1,b_+1],[a,b_+1,b_]]
    F=np.array(F); c0=ax(0)*0+V; nr=unit(V-np.repeat(np.array([ax(t) for t in ts]),sd+1,0)); T=mk('tr',V,F,U[F],[mat(n+'_bark')],nor=nr,col=np.stack([np.repeat(np.clip(1-.5*ts**6,.4,1),sd+1),np.repeat(ts**2*.5,sd+1),np.full(len(V),.5)],1))
    top=ax(1); V=[];U=[];F=[];NN=[];C=[]
    for i in range(26):
        az=i*2.399+rng.normal(0,.12); el=math.radians(78-i*5.6+rng.normal(0,4)); L=rng.uniform(3.1,3.9); wd=1.75; cur=math.radians(rng.uniform(70,95)); d=np.array([math.cos(az),math.sin(az),0]); sdv=np.array([-d[1],d[0],0]); p=top.copy(); nseg=6; tw=rng.normal(0,.2); base=len(V)
        for s in range(nseg+1):
            t=s/nseg; e=el-cur*t**1.3; f_=d*math.cos(e)+np.array([0,0,math.sin(e)]); up=np.cross(sdv,f_)*-1; up=up if up[2]>0 or abs(e)>1.5 else -up; dr=.30+.5*t
            for side,vv in((-1,0.0),(0,.5),(1,1.0)):
                sv=unit(sdv*math.cos(tw)+up*math.sin(tw)); V.append(p+sv*side*wd*.5*math.cos(dr)-up*abs(side)*wd*.5*math.sin(dr)); U.append([t,vv]); NN.append(unit(up*.8+f_*.2+sv*side*.4+[0,0,.3])); C.append([np.clip(.5+.5*t+.1*(1-i/26),0,1)*(1 if i<20 else .8),.3+.7*t,rng.random()*.2+i/26*.8])
            p=p+f_*L/nseg
        for s in range(nseg):
            for k in range(2): a=base+s*3+k; F+=[[a,a+1,a+4],[a,a+4,a+3]]
    V,U,F,NN,C=map(np.array,(V,U,F,NN,C)); Lf=mk('lf',V,F,U[F],[mat(n+'_leaf')],nor=NN,col=C); fin(n,[T,Lf],1.0)
def fir(n='fir'):
    reset(); m=mat('f'); t=m.node_tree; vc=t.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Col'; b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); t.links.new(vc.outputs[0],b.inputs['Base Color']); emis(m); A=np.zeros((1024,1024,4),np.float32)
    for cell in range(4):
        V=[];F=[];C=[]
        def seg(a,b_,w0,w1,c): d=unit(b_-a); p=np.array([-d[1],d[0],0]); k=len(V); V.extend([a-p*w0,a+p*w0,b_+p*w1,b_-p*w1]); F.extend([[k,k+1,k+2],[k,k+2,k+3]]); C.extend([c]*4)
        def twig(a,d,L,z):
            N=int(L/.0045); br=np.array([.10,.065,.035]); pd=np.array([-d[1],d[0],0]); e=a+d*L; seg(a+[0,0,z],e+[0,0,z],.0035,.0015,br)
            for i in range(N):
                u=(i+rng.random())/N; p=a+d*L*u; sd=1 if i%2 else -1; an=math.radians(rng.uniform(34,66)); q=d*math.cos(an)+pd*sd*math.sin(an); l=rng.uniform(.026,.038)*(1-.45*u**3); g=rng.uniform(.6,1.25); tip=.35*u; c=np.array([.050+.05*tip,.088+.075*tip,.034])*g; seg(p+[0,0,z+.001+rng.random()*.004],p+q*l+[0,0,z+.002],.0017,.0008,c)
        ax=np.array([1.,0,0]); seg(np.array([.0,0,0]),np.array([.97,0,0]),.008,.003,np.array([.10,.065,.035])); nT=17
        for i in range(nT):
            u=.10+.86*i/nT
            for sd in(-1,1):
                if rng.random()<.07: continue
                an=math.radians(rng.uniform(44,60)-12*u); L=(.44*(1-u)**.75+.05)*rng.uniform(.78,1.1); d=np.array([math.cos(an),sd*math.sin(an),0]); a=np.array([u,0,0]); twig(a,d,L,.002*i)
                if L>.2:
                    for k in range(3):
                        s2=1 if k%2 else -1; an2=an*sd+s2*math.radians(38); twig(a+d*L*(.3+.2*k),np.array([math.cos(an2),math.sin(an2),0]),L*.34*(1-.18*k),.002*i+.001)
        twig(np.array([.72,0,0]),ax,.27,.05)
        V=np.array(V);F=np.array(F); V=np.stack([V[:,0],V[:,2],V[:,1]],1); o=mk('fr',V,F,np.zeros((len(F),3,2)),[m],col=np.array(C)); a=render(.5,0,1.02,1.02,0,0,512,512,spp=24); D.objects.remove(o); A[(cell//2)*512:(cell//2)*512+512,(cell%2)*512:(cell%2)*512+512]=bleed(a)
    save(A,X+n+'_leaf_a.png'); from bl_props import arr
    im=arr(D.images.load(S+'../tex/bark_willow_Diffuse.jpg'),512); im[...,:3]*=.75; im[...,3]=1; save(im,X+n+'_bark_a.png'); N=np.zeros((512,512,4),np.float32); q=arr(D.images.load(S+'../tex/bark_willow_nor_gl.jpg'),512); N[...,3]=q[...,0];N[...,1]=q[...,1];N[...,0]=.95; save(N,X+n+'_bark_n.png')
    H=15.; V=[];U=[];F=[]; sg,sd=7,8
    for i in range(sg+1):
        t_=i/sg
        for j in range(sd+1): an=j/sd*2*math.pi; r=.23*(1-t_)**.9+.012+.10*math.exp(-t_*16); V.append([r*math.cos(an),r*math.sin(an),H*t_*.985]); U.append([j/sd*2,t_*H/1.6])
    for i in range(sg):
        for j in range(sd): a=i*(sd+1)+j; b_=a+sd+1; F+=[[a,a+1,b_+1],[a,b_+1,b_]]
    V,U,F=map(np.array,(V,U,F)); nr=unit(V*[1,1,0]+[0,0,.01]); T=mk('tr',V,F,U[F],[mat(n+'_bark')],nor=nr,col=np.stack([np.clip(.8-.5*V[:,2]/6,.35,.8),(V[:,2]/H)**2*.35,np.full(len(V),.5)],1))
    V=[];U=[];F=[];NN=[];C=[]; z=1.25; ph=0; fil=0 # fil: verticilo curto entre os longos, fecha a copa e esconde o tronco
    while z<H-.25:
        t_=z/H; L0=3.1*(1-t_)**.82*(.62+.38*min(1,(z-1.)/2.2))+.28; nb=7 if t_<.6 else 6 if t_<.85 else 5; ph+=1.1; L0*=.56 if fil else 1; nb-=2*fil
        for k in range(nb):
            az=ph+k*2*math.pi/nb+rng.normal(0,.16); L=L0*rng.uniform(.70,1.2); el=math.radians(8-26*(1-t_)-12*fil+rng.normal(0,5)+(38*max(0,t_-.75)/.25)); d=np.array([math.cos(az),math.sin(az),0]); sv=np.array([-d[1],d[0],0]); wd=L*.92; p=np.array([0,0,z+rng.normal(0,.12)]); base=len(V); cell=int(rng.integers(4)); cu,cv=(cell%2)*.5,(cell//2)*.5; roll=rng.normal(0,.22); ns=2
            for s_ in range(ns+1):
                u_=s_/ns; e=el-.20*u_+.42*u_**2; f_=d*math.cos(e)+np.array([0,0,math.sin(e)]); up=np.cross(f_,sv); up=up if up[2]>0 else -up; ss_=unit(sv*math.cos(roll)+up*math.sin(roll))
                for w_ in(-1,0,1): V.append(p+ss_*w_*wd*.5-up*abs(w_)*wd*.13); U.append([cu+.5*np.clip(u_,.01,.99),cv+.25+.24*w_]); NN.append(unit(d*.75+np.array([0,0,.75])+sv*w_*.3)); C.append([np.clip((.30+.62*u_+.14*t_)*(.62 if fil else 1),0,1),.12+.5*u_*(.4+t_),rng.random()*.15+t_*.8])
                p=p+f_*L/ns
            for s_ in range(ns):
                for k2 in range(2): a=base+s_*3+k2; F+=[[a,a+1,a+4],[a,a+4,a+3]]
        z+=.33*(1-.45*t_); fil=1-fil
    for k in range(3): an=k*math.pi/3; d=np.array([math.cos(an),math.sin(an),0]); base=len(V); q=np.array([0,0,H-1.1]); V+=[q-d*.32,q+d*.32,q+d*.32+[0,0,1.35],q-d*.32+[0,0,1.35]]; U+=[[.02,.01],[.02,.49],[.49,.49],[.49,.01]]; NN+=[unit(np.array([0,0,1.])+d*.3)]*4; C+=[[.8,.4,.9]]*4; F+=[[base,base+1,base+2],[base,base+2,base+3]]
    V,U,F,NN,C=map(np.array,(V,U,F,NN,C)); fin(n,[T,mk('lf',V,F,U[F],[mat(n+'_leaf')],nor=NN,col=C)],1.0)
def grass():
    """atlas 4 células de tufos + malhas estrela"""
    A=np.zeros((512,2048,4),np.float32)
    REC=[('grass_medium_01',46,.55,1.0),('grass_medium_01',34,.75,1.5),('grass_medium_02',30,.6,1.0),('MIX',26,.7,1.0)]
    for k,(s,cnt,_,sc_) in enumerate(REC):
        ms=load('grass_medium_01' if s=='MIX' else s)
        if s=='MIX':
            for e in('weed_plant_02','dandelion_01','nettle_plant','shrub_03'):
                old=set(D.objects); bpy.ops.import_scene.gltf(filepath=f'{S}{e}/{e}.gltf'); ms+=[o for o in D.objects if o not in old and o.type=='MESH']
        for m in D.materials:
            if m.use_nodes: emis(m)
        for o in ms: o.hide_render=True
        pool=[o for o in ms if (k!=1 or 'tall' in o.name or 'large' in o.name)]
        for i in range(cnt):
            o=pool[rng.integers(len(pool))]; q=D.objects.new('g',o.data); bpy.context.scene.collection.objects.link(q); g=sc_*rng.uniform(.8,1.25)*o.matrix_world.to_scale().x; h=o.dimensions.z
            if s=='MIX' and h>.5: g*=.6/h*rng.uniform(.7,1.1)
            q.scale=(g,)*3; q.location=(rng.normal(0,.2) if i%3 else rng.uniform(-.36,.36),rng.uniform(-.2,.2),-.01); q.rotation_euler=(rng.normal(0,.12),rng.normal(0,.12),rng.uniform(0,6.28))
        a=render(0,.25,1,1,0,0,1024,1024,spp=16)[256:768]; a=a.reshape(512,512,2,4).mean(2) if 0 else np.concatenate([a[:,::2]*.5+a[:,1::2]*.5],1); A[:,k*512:k*512+512]=bleed(a); print('grama',k,'cobertura',(a[...,3]>.5).mean().round(3),'cor',a[a[...,3]>.5][:,:3].mean(0).round(2))
    save(A,X+'grass_a.png'); reset(); m=mat('grass')
    for k in range(4):
        P=[];F=[];U=[];N=[];C=[]
        for j in range(3):
            an=j*math.pi/3+.2; d=np.array([math.cos(an),math.sin(an),0])*.62; b=len(P); P+=[-d,d,d+[0,0,.62],-d+[0,0,.62]]; F+=[[b,b+1,b+2],[b,b+2,b+3]]; U+=[[.01,.004],[.99,.004],[.99,.99],[.01,.99]]; N+=[[0,0,1.]]*4; C+=[[.35,0,j/3]]*2+[[1,1,j/3]]*2
        P,F,U,N,C=map(np.array,(P,F,U,N,C)); U=U*[.25,1]+[k*.25,0]; o=mk(f'grass_{k}',P,F,U[F],[m],nor=N,col=C); export(o,O+f'grass_{k}.glb')
    print('OK grass')
def cards(n,s,obs,h):
    """planta inteira em 3 cartões cruzados (3 vistas em atlas 2x2)"""
    ms=load(s); keep=[o for o in ms if any(o.name.endswith(x) for x in obs)]
    for o in ms:
        if o not in keep: o.hide_render=True
    for m in D.materials:
        if m.use_nodes: emis(m)
    P=np.array([o.matrix_world@Vector(c) for o in keep for c in o.bound_box]); lo,hi=P.min(0),P.max(0); w=max(hi[2]-lo[2],hi[0]-lo[0],hi[1]-lo[1])*1.02; ct=(lo+hi)/2; A=np.zeros((1024,1024,4),np.float32)
    for k in range(4): A[(k//2)*512:(k//2)*512+512,(k%2)*512:(k%2)*512+512]=bleed(render(ct[0],lo[2]+w/2,w,w,0,k*math.pi/4,512,512,cy=ct[1]))
    save(A,X+n+'_leaf_a.png'); reset(); z=w*h/(hi[2]-lo[2]); V=[];F=[];U=[];N=[];C=[]
    for k in range(4):
        an=k*math.pi/4; d=np.array([math.cos(an),math.sin(an),0])*z/2; b=len(V); V+=[-d,d,d+[0,0,z],-d+[0,0,z]]; F+=[[b,b+1,b+2],[b,b+2,b+3]]; c0=np.array([(k%2)*.5,(k//2)*.5]); U+=[c0+[.004,.004],c0+[.496,.004],c0+[.496,.496],c0+[.004,.496]]; dn=d/np.linalg.norm(d); N+=[unit(-dn*.6+[0,0,.8]),unit(dn*.6+[0,0,.8])]*1+[unit(dn*.5+[0,0,1]),unit(-dn*.5+[0,0,1])]; C+=[[.45,0,k/4]]*2+[[1,.7,k/4]]*2
    V,F,U,N,C=map(np.array,(V,F,U,N,C)); o=mk(n,V,F,U[F],[mat(n+'_leaf')],nor=N,col=C); export(o,O+n+'.glb'); print('OK',n,'cob',(A[...,3]>.5).mean().round(2))
J={'jaca':lambda:tree('jaca','jacaranda_tree',170,3.6,.62,1300,900),'isl1':lambda:tree('isl1','island_tree_01',270,1.12,1.35),'isl2':lambda:tree('isl2','island_tree_02',270,1.05,1.35),'small':lambda:tree('small','tree_small_02',230,.90,1.2,900,700),'palm':palm,'fir':fir,'grass':grass,
'bush_a':lambda:cards('bush_a','searsia_lucida',['a_LOD0'],2.4),'bush_b':lambda:cards('bush_b','searsia_lucida',['c_LOD0'],1.7),'plant_a':lambda:cards('plant_a','pachira_aquatica_01',['_d'],1.9),'shrub':lambda:cards('shrub','shrub_04',['04'],1.0)}
if __name__=='__main__':
    for a in sys.argv[sys.argv.index('--')+1:]: J[a]()
