"""Casas tomadas pelo tempo: hera subindo parede e telhado, pichação, sangue, reboco caído e tábuas nas janelas, encaixados por raio na malha de cada modelo. -- modelo... -> game/a/props/v_<modelo>_{0,1}.glb"""
import bpy,sys,os,math,json,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_props import export,O,R,reset
import bl_porta_dados as DD
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
HE={'massa':(.375,.0,.81,.425),'canto':(.055,.525,.575,.90),'base':(.61,.44,.99,.675),'base2':(0,.0,.345,.215),'tufo':(.02,.55,.265,.76),'tufo2':(.02,.235,.22,.445),'alto':(.61,.69,.995,.95),'fio':(.855,.0,.91,.42),'faixa':(.0,.43,.55,.53)}
cel=lambda i:(i%4/4+.006,1-(i//4+1)/4+.006,i%4/4+.244,1-(i//4)/4-.006)
MADEIRA=('c_cabana','c_casebre','c_celeiro','c_galpao','c_torre','c_serraria','c_igreja')
TORTA=('c_igreja','c_cabana') # assentam rente ao chão; a parede da igreja é torta uns 8 graus em relação ao eixo
def faz(nome,var):
    reset(); bpy.ops.import_scene.gltf(filepath=O+nome+'.glb'); V=[];F=[]
    for o in [o for o in bpy.data.objects if o.type=='MESH']:
        b=len(V); V+=[o.matrix_world@v.co for v in o.data.vertices]; F+=[[b+i for i in p.vertices] for p in o.data.polygons if not o.data.materials[p.material_index].name.startswith('int_')]
    T=BVHTree.FromPolygons(V,F); P=np.array(V); lo=P.min(0); hi=P.max(0); r=np.random.default_rng(hash_(nome)+var*77); Q=[]; d=dict(DD.CASA.get(nome,{})); e=d.get('esc',1.)
    if e!=1: d['vaos']=[(v[0],*[q*e for q in v[1:7]],*v[7:]) for v in d.get('vaos',[])]; d['jan']=[(v[0],*[q*e for q in v[1:]]) for v in d.get('jan',[])]; d['salas']=[(*[q*e for q in v[:6]],*v[6:]) for v in d['salas']] # medidas da casa -> metros do modelo pronto
    portas=[]; chao=max(0.,float(np.percentile(P[:,2],1)))
    for v in d.get('vaos',[]): portas.append((v[0],(v[1]+v[2])/2,v[3]-.35,v[4]+.35,v[6]))
    def livre(p,w=0): return not any((abs((p.x if ax=='x' else p.y)-k)<1.1 and a-w<(p.y if ax=='x' else p.x)<b+w and p.z<t+.5) for ax,k,a,b,t in portas)
    LADO=((Vector((0,1,0)),Vector((1,0,0)),0,1),(Vector((0,-1,0)),Vector((-1,0,0)),0,1),(Vector((1,0,0)),Vector((0,-1,0)),1,0),(Vector((-1,0,0)),Vector((0,1,0)),1,0)) # direção do raio, tangente u
    C=Vector((lo+hi)/2)
    def raio(l,u,z):
        D,U,iu,idr=LADO[l]; o=C+U*u; o.z=max(z,chao+.32) if nome in TORTA else z; o=o-D*60; h=T.ray_cast(o,D,120)
        return (h[0],h[1],h[3]) if h[0] is not None else None
    meia=[(hi[i]-lo[i])/2 for i in(0,0,1,1)]
    def quad(l,u,z,w,h,uv,mat,off,flip=False,tol=.14,curva=False):
        D,U,_,_=LADO[l]; H=[[raio(l,u+a*w/2*.92,z+b*h/2*.92) for a in(-1,0,1)] for b in(-1,0,1)]; L=[x for q in H for x in q]
        if any(x is None for x in L): return False
        z_=[x[2] for x in L]; inc=0.
        if nome=='c_igreja': # acompanha a parede: tira a inclinação medida nos nove raios
            inc=float(np.mean([q[2][2]-q[0][2] for q in H]))/(w*.92); inc=0. if abs(inc)>.3 else inc; z_=[q[i][2]-inc*(i-1)*w*.46 for q in H for i in range(3)]
        solto=nome in TORTA and mat=='hera_p' # tora redonda e tábua fora do prumo
        if max(z_)-min(z_)>(max(tol,.5) if solto else .16 if nome in TORTA else tol) or any(abs(x[1].dot(D))<(.12 if solto else .6) for x in L) or not all(livre(x[0]) for x in L): return False
        n=-D; k=min(z_); base=C+U*u; base.z=z; base=base-D*60+D*(k-off); c=[base+U*(a*w/2)+D*(inc*a*w/2)+Vector((0,0,b*h/2)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; 
        if curva: c[2]=c[2]+n*r.uniform(.03,.12); c[3]=c[3]+n*r.uniform(.03,.12)
        x0,y0,x1,y1=uv; u4=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; u4=[(x1-(a-x0),b) for a,b in u4] if flip else u4
        Q.append((c,u4,mat,n)); return True
    chao=max(0.,float(np.percentile(P[:,2],1)))
    # hera: âncoras no chão, sobe em massa e solta fios
    na=[(3,5),(5,8)][var]; alt=[]
    quer=int(r.integers(*na))
    for _ in range(45):
        if len(alt)>=quer: break
        l=int(r.integers(4)); m=meia[l]; u=r.choice([-1,1])*m*r.uniform(.55,.93) if r.random()<.65 else r.uniform(-m,m)*.8; w=r.uniform(1.7,2.7); z=chao+w*.45; ok=False
        for k in range(int(r.integers(1,4+var))):
            h=w*r.uniform(.85,1.05)
            if not quad(l,u,z,w,h,HE['massa'],'hera_p',.07+.015*k,r.random()<.5,.34,True): break
            ok=True; topo=z+h/2; z+=h*.72; u+=r.normal()*.25; w*=r.uniform(.72,.95)
        if not ok: continue
        if ok:
            for _ in range(int(r.integers(2,5))): fh=r.uniform(1.,2.); quad(l,u+r.uniform(-.7,.7)*w,topo+fh*.32,.25*fh/1.9*1.2,fh,HE['fio'],'hera_p',.05,r.random()<.5)
            for s in(-1,1): quad(l,u+s*w*.55,topo-.3,1.3,.85,HE[r.choice(['alto','base','tufo2'])],'hera_p',.10,s<0,.34,True)
        for s in(-1,0,1): b=r.uniform(1.1,1.9); quad(l,u+s*b*.9+r.normal()*.2,chao+b*.27,b,b*.6,HE[r.choice(['base','base2'])],'hera_p',.11+.02*s,r.random()<.5,.4,True)
        alt.append((l,u))
    # mato no telhado: raio de cima
    for _ in range([5,10][var]):
        x=r.uniform(lo[0]+.4,hi[0]-.4); y=r.uniform(lo[1]+.4,hi[1]-.4); g=T.ray_cast(Vector((x,y,hi[2]+5)),Vector((0,0,-1)))
        if g[0] is None or g[0].z<chao+2. or g[1].z<.45: continue
        n=g[1]; b=r.uniform(1.1,2.2); U=Vector((1,0,0)); U=(U-n*U.dot(n)).normalized(); W=n.cross(U); a=r.uniform(0,6.28); U,W=U*math.cos(a)+W*math.sin(a),W*math.cos(a)-U*math.sin(a); c=[g[0]+n*.06+U*(p*b/2)+W*(q*b*.32) for p,q in((-1,-1),(1,-1),(1,1),(-1,1))]
        s=[T.ray_cast(k+Vector((0,0,1)),Vector((0,0,-1)))[0] for k in c]
        if any(k is None for k in s) or max(abs((k-g[0]).dot(n)) for k in s)>.13: continue
        x0,y0,x1,y1=HE[r.choice(['base','base2','alto','massa'])]; Q.append((c,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],'hera_p',n))
    # pichação, sangue, reboco
    esc=[0,1,2,3,4,6,7,8,15]; r.shuffle(esc); n=0
    for i in ([14,14,14] if nome not in MADEIRA else [])+[13]+esc[:3+var]+[10,12]:
        for _ in range(26):
            l=int(r.integers(4)); u=r.uniform(-1,1)*meia[l]*.9; w=r.uniform(1.3,2.3) if i not in(10,12,14) else r.uniform(.8,1.6); z=chao+(r.uniform(1.15,1.75) if i not in(14,13) else r.uniform(.8,3.2))
            if any(q[4:]==(l,) and 0 for q in Q): continue
            if i==14 and any(abs((u if (ax=='y')==(l==0 or l==3) else -u)+((lo[0]+hi[0])/2 if ax=='y' else (lo[1]+hi[1])/2)-(a+b)/2)<(b-a)/2+w*.5 and z<t1+w*.5 and z>t0-w*.5 for ax,_,_,a,b,t0,t1 in d.get('jan',[])): continue
            if quad(l,u,z,w,w,cel(i),'marcas',.022+.004*n,tol=.05): n+=1; break
    # cartazes colados perto das portas e da frente (sorteio separado: não muda o resto da casa)
    r2=np.random.default_rng(hash_(nome)+var*31+9); feitos=[]; quer=int(r2.integers(2,5))
    for _ in range(160):
        if len(feitos)>=quer: break
        if feitos and r2.random()<.6: l,u,z=feitos[-1]; u+=r2.choice([-1,1])*r2.uniform(.44,.56); z+=r2.normal()*.07 # em grupo
        else:
            v=[v for v in d.get('vaos',[]) if abs(v[1]-(hi[0 if v[0]=='x' else 1]+lo[0 if v[0]=='x' else 1])/2)>1.5]; l=0; u=r2.uniform(-1,1)*meia[0]*.9
            if v and r2.random()<.7: v=v[r2.integers(len(v))]; m=(v[3]+v[4])/2+r2.choice([-1,1])*((v[4]-v[3])/2+r2.uniform(.62,.95)); l=(0 if v[1]<v[2] else 1) if v[0]=='y' else (2 if v[1]<v[2] else 3); ux=LADO[l][1]; u=(m-C[0 if v[0]=='y' else 1])*(ux.x+ux.y)
            z=(d['salas'][0][4] if 'salas' in d else chao)+r2.uniform(1.42,1.62)
        w=r2.uniform(.36,.42)
        if any(a==l and abs(b-u)<.42 for a,b,_ in feitos): continue
        x=C[0 if l<2 else 1]+u*(LADO[l][1].x+LADO[l][1].y)
        if any(ax==('y' if l<2 else 'x') and a-w*.6<x<b+w*.6 for ax,_,_,a,b,t0,t1 in d.get('jan',[])): continue
        if quad(l,u,z,w,w*1.42,cel(int(r2.integers(4))),'avisos',.03+.004*len(feitos),tol=.045): feitos.append((l,u,z))
    # tábuas pregadas nas janelas (medidas de bl_porta_dados)
    B=[]
    for j in d.get('jan',[]):
        if r.random()<(.55,.35)[var]: continue
        ax,fo,den,u0,u1,z0,z1=j; sg=1 if fo>den else -1; nt=max(2,int((z1-z0)/.42))
        for k in range(nt):
            if r.random()<.2: continue
            zc=z0+(z1-z0)*(k+.5)/nt+r.normal()*.04; g=r.normal()*.09; L=(u1-u0)/2+r.uniform(.10,.22); B.append((ax,fo+sg*r.uniform(.035,.05),(u0+u1)/2+r.normal()*.03,zc,L,.075,g,sg))
    me=bpy.data.meshes.new(nome); vv=[]; ff=[]; uu=[]; mm=[]; mats=['hera_p','marcas','tabua','avisos']
    for c,u,mt,n in Q:
        b=len(vv); vv+=[tuple(p) for p in c]; q=[0,1,2,3]; nn=(c[1]-c[0]).cross(c[3]-c[0]); q=q if nn.dot(n)>0 else q[::-1]; ff.append([b+i for i in q]); uu+=[u[i] for i in q]; mm.append(mats.index(mt))
    for ax,k,uc,zc,L,h,g,sg in B:
        b=len(vv); ca,sa=math.cos(g),math.sin(g); 
        for t in(0,.028):
            for a,q in((-L,-h),(L,-h),(L,h),(-L,h)): U=uc+a*ca-q*sa; Z=zc+a*sa+q*ca; vv.append((k+sg*t,U,Z) if ax=='x' else (U,k+sg*t,Z))
        v0=r.random(); fs=[(4,5,6,7),(0,3,2,1),(3,7,6,2),(0,1,5,4),(0,4,7,3),(1,2,6,5)]; inv=(sg<0)==(ax=='x')
        for f in fs:
            q=[b+i for i in (f[::-1] if inv else f)]; ff.append(q); 
            for i in q: co=vv[i]; a=(co[1] if ax=='x' else co[0])-uc; uu.append((v0+(co[2]-zc)*1.0,a*.5+v0)); 
            mm.append(2)
    if not ff: print('VAZIO',nome); return
    me.from_pydata(vv,[],ff); us=[m for m in mats if mats.index(m) in mm]; 
    for m in us: x=bpy.data.materials.new(m); me.materials.append(x); x.name=m
    me.polygons.foreach_set('material_index',[us.index(mats[i]) for i in mm]); ul=me.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv',np.array(uu,np.float32).ravel()); ca=me.color_attributes.new('Color','BYTE_COLOR','CORNER'); ca.data.foreach_set('color',np.ones(len(uu)*4,np.float32)); me.update()
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; o=bpy.data.objects.new(f'v_{nome}_{var}',me); bpy.context.scene.collection.objects.link(o); export(o,f'{O}v_{nome}_{var}.glb'); D=hi-lo
    json.dump({f'v_{nome}_{var}':{'d':[round(float(D[0]),2),round(float(D[2]),2),round(float(D[1]),2)],'cut':['hera_p','marcas','avisos']}},open(f'{R}/src_assets/meta_m_v_{nome}_{var}.json','w')); print('OK',nome,var,'hera',sum(q[2]=='hera_p' for q in Q),'marcas',sum(q[2]=='marcas' for q in Q),'tabuas',len(B),'cartazes',len(feitos))
def hash_(s): return sum((i+3)*ord(c) for i,c in enumerate(s))
for n in sys.argv[sys.argv.index('--')+1:]: faz(n,0); faz(n,1)
