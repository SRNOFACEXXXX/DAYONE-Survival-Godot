"""Monta a cidade: prédios -> malhas por célula/material com UV2 de lightmap. Gera a/build/*.glb, w/town.json e src_assets/town.blend"""
import bpy,sys,os,math,json,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import houses; from bl_props import R,export; from bl_tiles import setup_mats,to_obj
W=json.load(open(R+'/game/w/world.json')); CELL=64.; ATL=4096; DEN=11.0; SM=.32
bpy.ops.wm.read_factory_settings(use_empty=True); mats=setup_mats(); MM=[]; 
for b in W['buildings']: MM.append((b,houses.build(b)))
# calçadas e meio-fio
H=np.fromfile(R+'/game/w/height.bin','<f4').reshape(W['n'],W['n']); rds=[(n,w,np.array(q)) for n,w,q in W['roads']]
def hgt(x,z): u=(x+W['size']/2)/1.5; v=(z+W['size']/2)/1.5; i,j=int(u),int(v); a,b=u-i,v-j; return float((H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b)
def rdist(x,z,ex): return min(np.hypot(q[:,0]-x,q[:,1]-z).min()-w/2 for n,w,q in rds if n!=ex)
sw=houses.M(np.random.default_rng(3))
for n,w,q in rds:
    if n not in W['walk']: continue
    d=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(q,axis=0).T))]); L=int(d[-1]/2); S=np.linspace(0,d[-1],L+1); C=np.stack([np.interp(S,d,q[:,0]),np.interp(S,d,q[:,1])],1); tn=np.gradient(C,axis=0); tn/=np.linalg.norm(tn,axis=1)[:,None]; no=np.stack([-tn[:,1],tn[:,0]],1)
    for sd in(-1,1):
        def pt(i,o): x,z=C[i]+no[i]*sd*o; return x,z
        for i in range(L):
            mx,mz=pt(i,w/2+1); 
            if rdist(mx,mz,n)<1.6: continue
            jt=sw.r.uniform(0,.035,4) if sw.r.random()<.3 else np.zeros(4)
            P=[]
            for (k,o) in((i,w/2+.22),(i+1,w/2+.22),(i+1,w/2+2.),(i,w/2+2.)): x,z=pt(k,o); P.append(np.array([x,-z,max(hgt(x,z),hgt(*pt(k,w/2+.1)))+.12]))
            P=[p+np.array([0,0,j]) for p,j in zip(P,jt)]; f=P if sd<0 else P[::-1]
            if np.cross(f[1]-f[0],f[2]-f[1])[2]<0: f=f[::-1]
            sw.quad('walk',f,[(p[0],p[1]) for p in f],(1,1,1),g=(.3,.3,.45,.45))
            K=[]
            for k in(i,i+1): x,z=pt(k,w/2+.02); x2,z2=pt(k,w/2+.22); y=hgt(x,z)+.125; K.append([np.array([x,-z,y]),np.array([x2,-z2,y+.005]),np.array([x,-z,y-.3])])
            for f in([K[0][0],K[1][0],K[1][1],K[0][1]],[K[0][2],K[1][2],K[1][0],K[0][0]]):
                nn=np.cross(f[1]-f[0],f[2]-f[1]); out=np.array([-no[i][0]*sd,no[i][1]*sd,0.]) if f[0] is K[0][2] else np.array([0,0,1.])
                if nn@out<0: f=f[::-1]
                sw.quad('conc',f,[((i+(p is K[1][0] or p is K[1][1] or p is K[1][2]))*2.,p[2]*1. if f[0] is K[0][2] else (0 if (p is K[0][0] or p is K[1][0]) else .2)) for p in f],(1.05,1.0,.85),g=(.35,)*4)
# reparte a calçada por célula: cada célula vira um "prédio" de identidade
from collections import defaultdict
gp=defaultdict(list)
for qd in sw.q: c=qd[1].mean(0); gp[int(c[0]//CELL),int(-c[1]//CELL)].append(qd)
for (i,j),l in gp.items():
    mm=houses.M(None); mp={}
    for qd in l:
        if qd[5] not in mp: mp[qd[5]]=mm.chart(*sw.ch[qd[5]])
        mm.q.append((*qd[:5],mp[qd[5]],qd[6]))
    MM.append((dict(x=0.,y=0.,z=0.,rot=0.,cell=(i,j)),mm))
ch=[(bi,ci,w,h) for bi,(b,m) in enumerate(MM) for ci,(w,h) in enumerate(m.ch)]
def pack(den):
    sz=[(max(1,math.ceil(min(w,40)*den))+3,max(1,math.ceil(h*den))+3) if min(w,h)>=SM else (max(1,round(w/1.2)),max(1,round(h/1.2))) for _,_,w,h in ch]; od=sorted(range(len(ch)),key=lambda i:(-sz[i][1],-sz[i][0])); x=y=rh=0; pos=[None]*len(ch)
    for i in od:
        w,h=sz[i]
        if x+w>ATL: x=0; y+=rh; rh=0
        if rh==0: rh=h
        pos[i]=(x,y); x+=w
        if y+rh>ATL: return None,None
    return pos,sz
PX=[]
def small(i,q,P,L):
    n=np.cross(P[1]-P[0],P[2]-P[1]); n=n/(np.linalg.norm(n)+1e-9); a=sz[i][0]; b=sz[i][1]; l0,l1=L[0],L[2]
    for x in range(int(min(l0[0],l1[0])),int(max(l0[0],l1[0]))+1):
        for y in range(int(min(l0[1],l1[1])),int(max(l0[1],l1[1]))+1):
            u=(x+.5-l0[0])/(l1[0]-l0[0]) if abs(l1[0]-l0[0])>.5 else .5; v=(y+.5-l0[1])/(l1[1]-l0[1]) if abs(l1[1]-l0[1])>.5 else .5; p=(P[0]*(1-u)+P[1]*u)*(1-v)+(P[3]*(1-u)+P[2]*u)*v; PX.append((x,y,*p,*n))
while True:
    pos,sz=pack(DEN)
    if pos: break
    DEN*=.95
idx={(bi,ci):i for i,(bi,ci,_,_) in enumerate(ch)}; cells={}; out=dict(props=[],loot=[],floors=[],den=DEN)
for bi,(b,m) in enumerate(MM):
    c,s=math.cos(b['rot']),math.sin(b['rot']); T=lambda P:np.stack([b['x']+P[:,0]*c-P[:,1]*s,-(b['z'])+P[:,0]*s+P[:,1]*c,b['y']+P[:,2]],1)
    lm=[]
    for q in m.q: i=idx[bi,q[5]]; w,h=ch[i][2:]; big=min(w,h)>=SM; e=np.array([(sz[i][0]-(3 if big else 1))/w,(sz[i][1]-(3 if big else 1))/h]); L_=np.array(pos[i])+(1.5 if big else .5)+q[6]*e; lm.append(L_/ATL); big or small(i,q,T(q[1]),L_)

    k=b.get('cell') or (int(math.floor(b['x']/CELL)),int(math.floor(b['z']/CELL))); o=to_obj(m,mats,'b',np.concatenate(lm),T); cells.setdefault(k,[]).append(o)
    for n,x,y,z,ry,sc in m.props: g=T(np.array([[x,y,z]]))[0]; out['props'].append([n,round(g[0],2),round(g[2],3),round(-g[1],2),round(ry+b['rot'],3),round(sc,2)])
    for x,y,z,kd in m.loot: g=T(np.array([[x,y,z]]))[0]; out['loot'].append([round(g[0],2),round(g[2],3),round(-g[1],2),kd])
    if m.floor: ci,x,y,w,h=m.floor; i=idx[bi,ci]; out['floors'].append([bi,x,y,w,h,*[(p+1.5)/ATL for p in pos[i]],(sz[i][0]-3)/ATL,(sz[i][1]-3)/ATL])
import glob
for f in glob.glob(R+'/game/a/build/*.glb'): os.remove(f)
tot=0; allo=[]
for (i,j),obs in cells.items():
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active=obs[0]
    if len(obs)>1: bpy.ops.object.join()
    o=bpy.context.object; o.name=f'c_{i}_{j}'; tot+=len(o.data.polygons)*2; export(o,f'{R}/game/a/build/c_{i}_{j}.glb'); allo.append(o)
np.save(R+'/src_assets/small_px.npy',np.array(PX,np.float32)); json.dump(out,open(R+'/game/w/town.json','w'),separators=(',',':')); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in allo]; bpy.context.view_layer.objects.active=allo[0]; bpy.ops.object.join(); bpy.context.object.name='TOWN'; bpy.ops.wm.save_as_mainfile(filepath=R+'/src_assets/town.blend')
print('OK cidade',tot,'tris',len(cells),'células',len(ch),'cartas densidade',round(DEN,2),'px/m props',len(out['props']),'loot',len(out['loot']))
