"""Retarget CMU -> sobrevivente e exporta game/a/char/quantum.glb (peças modulares + animações).
blender -b -P bl_anim.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_corpo import *
from bvh import ler
from mathutils import Quaternion
bpy.ops.wm.open_mainfile(filepath=R+'/src_assets/q_2.blend'); rg=D.objects['Rig']; A=rg.data; BV=R+'/src_assets/dl/bvh/'; FPS=30; C.scene.render.fps=FPS
CV=np.array([[1,0,0],[0,0,-1],[0,1,0]],float) # y-cima/z-frente -> z-cima/-y-frente
MAP={'pelvis':('Hips',None),'spine_01':('LowerBack',None),'spine_02':('Spine',None),'spine_03':('Spine1',None),'neck_01':('Neck',None),'head':('Head',None)}
for s,S in(('l','Left'),('r','Right')): MAP.update({f'clavicle_{s}':(S+'Shoulder',S+'Arm'),f'upperarm_{s}':(S+'Arm',S+'ForeArm'),f'lowerarm_{s}':(S+'ForeArm',S+'Hand'),f'hand_{s}':(S+'Hand',None),f'thigh_{s}':(S+'UpLeg',S+'Leg'),f'calf_{s}':(S+'Leg',S+'Foot'),f'foot_{s}':(S+'Foot',S+'ToeBase'),f'ball_{s}':(S+'ToeBase',None)})
CH={'clavicle':'upperarm','upperarm':'lowerarm','lowerarm':'hand','thigh':'calf','calf':'foot','foot':'ball'}
def al(a,b): # menor rotação a->b
    return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())
B=[b.name for b in A.bones]; par={b.name:b.parent.name if b.parent else None for b in A.bones}; RM={b.name:np.array(b.matrix_local)[:3,:3] for b in A.bones}; RH={b.name:np.array(b.head_local) for b in A.bones}
def cyc(b,t0,t1,lo,hi): # melhor laço dentro da janela (s)
    f=1/b['dt']; a,z=int(t0*f),min(int(t1*f),len(b['P'])-1); q=(b['P']-b['P'][:,:1])[:,1:]; q=np.concatenate([q,(np.roll(q,-3,0)-q)*3],2); best=(1e9,0,0)
    for i in range(a,z,2):
        for k in range(int(lo*f),int(hi*f),2):
            if i+k<z:
                e=np.square(q[i]-q[i+k]).sum(); best=min(best,(e,i,i+k))
    return best
def espelha(b): # esquerda <-> direita
    S=np.diag([-1.,1.,1.]); tr=lambda n:n.replace('Left','#').replace('Right','Left').replace('#','Right'); n=b['n']; I=[n[tr(k)] if tr(k) in n else n[k] for k in sorted(n,key=n.get)]
    return dict(b,P=b['P'][:,I]@S,R=np.einsum('ij,tkjl,lm->tkim',S,b['R'][:,I],S),off=np.array(b['off'])[I]@S)
def macio(x,s): r=int(s*3+1); k=np.exp(-.5*(np.arange(-r,r+1)/s)**2); return np.convolve(np.pad(x,r,mode='edge'),k/k.sum(),'valid')
QS={}
def grava(act,Q,pl,m):
    for bn in B:
        if bn!='pelvis' and np.abs(Q[bn]-Q[bn][0]).max()<1e-4 and np.abs(Q[bn][0]-[1,0,0,0]).max()<1e-3: continue
        for c in range(4): fc=act.fcurves.new(f'pose.bones["{bn}"].rotation_quaternion',index=c,action_group=bn); fc.keyframe_points.add(m); fc.keyframe_points.foreach_set('co',np.stack([np.arange(m),Q[bn][:,c]],1).ravel().astype(np.float32)); [setattr(x,'interpolation','LINEAR') for x in fc.keyframe_points]
    for c in range(3): fc=act.fcurves.new('pose.bones["pelvis"].location',index=c,action_group='pelvis'); fc.keyframe_points.add(m); fc.keyframe_points.foreach_set('co',np.stack([np.arange(m),pl[:,c]],1).ravel().astype(np.float32)); [setattr(x,'interpolation','LINEAR') for x in fc.keyframe_points]
def braco(Q,src,m): # braço solto ao lado do corpo: média do balanço de quem anda, com um respiro bem leve
    for bn in B:
        if not bn[:-2] in('clavicle','upperarm','lowerarm','hand'): continue
        q=QS[src][0][bn]; q=np.where((q@q[0])[:,None]<0,-q,q).mean(0); q/=np.linalg.norm(q); t=np.linspace(0,2*np.pi,m); a=np.sin(t+(.5 if bn[-1]=='l' else 0))*(.012 if 'arm' in bn else .004)
        Q[bn]=vezes(np.broadcast_to(q,(m,4)),np.stack([np.cos(a),np.sin(a),0*a,0*a],1))
def vezes(a,b): w,x,y,z=a.T; W,X,Y,Z=b.T; return np.stack([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W],1)
def fk(Q,i):
    G={}; H={}
    for bn in B:
        pa=par[bn]; r=np.array(Quaternion(Q[bn][i]).to_matrix()); rl=RM[pa].T@RM[bn] if pa else RM[bn]; G[bn]=(G[pa] if pa else np.eye(3))@rl@r; H[bn]=(H[pa]+G[pa]@(RM[pa].T@(RH[bn]-RH[pa]))) if pa else np.zeros(3)
    return H
def ergue(Q,graus): # endireita o tronco de quem anda agachado, e devolve o olhar para a frente
    m=len(Q['head']); melhor=None
    for sg in(1,-1):
        T=dict(Q); a=math.radians(graus)*sg
        for bn,k in(('spine_01',.4),('spine_02',.35),('spine_03',.25),('neck_01',-.35),('head',-.3)): T[bn]=vezes(Q[bn],np.broadcast_to([math.cos(a*k/2),math.sin(a*k/2),0,0],(m,4)))
        h=fk(T,0)['spine_03'][2]+fk(T,0)['neck_01'][2]
        if melhor is None or h>melhor[0]: melhor=(h,T)
    Q.update(melhor[1])
def parada(nome,src,seg): # postura parada tirada de um quadro de src: os dois pés no chão e mais juntos
    q,pl=QS[src]; n=len(pl)-1; m=int(seg*FPS)+1; best=(9,0)
    for i in range(n):
        G={}; H={}
        for bn in B:
            pa=par[bn]; r=np.array(Quaternion(q[bn][i]).to_matrix()); rl=RM[pa].T@RM[bn] if pa else RM[bn]; G[bn]=(G[pa] if pa else np.eye(3))@rl@r; H[bn]=(H[pa]+G[pa]@(RM[pa].T@(RH[bn]-RH[pa]))) if pa else np.zeros(3)
        a_,b_=H['foot_l'],H['foot_r']; best=min(best,(abs(a_[2]-b_[2])*4+abs(abs(a_[1]-b_[1])-.22),i))
    i=best[1]; t=np.linspace(0,2*np.pi,m); act=D.actions.new(nome); rg.animation_data_create(); rg.animation_data.action=act; Q={bn:np.broadcast_to(q[bn][i],(m,4)).copy() for bn in B}; braco(Q,'ag_frente',m)
    for bn,k in(('spine_02',.012),('spine_03',.010),('head',-.012)): a=np.sin(t)*k; Q[bn]=vezes(Q[bn],np.stack([np.cos(a),np.sin(a),0*a,0*a],1))
    P=np.broadcast_to(pl[i],(m,3)).copy(); P+=np.stack([.004*np.sin(t),.003*np.sin(2*t),0*t],1); grava(act,Q,P,m); act.use_fake_user=True; J[nome]=dict(dur=seg,vel=0.); print('OK parada',nome,'quadro',i,'erro',round(best[0],3))
def clip(nome,arq,t0=0,t1=99,laco=None,gira=True,vel=None,fecha=True,norm=False,olha=False,esp=False,ar=False,bracos=None,reto=0):
    b=ler(BV+arq+'.bvh'); b=espelha(b) if esp else b; f=1/b['dt']; hip=b['n']['Hips']
    if laco: e,i0,i1=cyc(b,t0,t1,*laco)
    else: i0,i1=int(t0*f),min(int(t1*f),len(b['P'])-1); e=0
    n=max(2,round((i1-i0)/f*FPS)) if not norm else 60; fr=np.clip(np.round(np.linspace(i0,i1,n+1)).astype(int),0,len(b['P'])-1); Rg=np.einsum('ij,tkjl,ml->tkim',CV,b['R'][fr],CV); P=b['P'][fr]@CV.T
    d=P[-1,hip]-P[0,hip]; d[2]=0; T=(i1-i0)/f; v=np.linalg.norm(d)/T
    if olha: x=(Rg[:,hip]@np.array([0,-1,0])).mean(0); yaw=math.atan2(x[0],-x[1])
    elif (laco or ar) and v>.4: yaw=math.atan2(d[0],-d[1])
    else: x=Rg[:,hip]@np.array([0,-1,0]); x=x[len(x)//2 if gira else -1]; yaw=math.atan2(x[0],-x[1])
    cz,sz=math.cos(-yaw),math.sin(-yaw); Y=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]); Rg=np.einsum('ij,tkjl->tkil',Y,Rg); P=P@Y.T; d=P[-1,hip]-P[0,hip]; d[2]=0
    O_=P[:,hip].copy(); O_-= d*np.linspace(0,1,n+1)[:,None] if laco else 0; O_[:,:2]-=O_[:,:2].mean(0) if laco else O_[-1,:2]
    leg_s=sum(np.linalg.norm(b['off'][b['n'][x]]) for x in('LeftLeg','LeftFoot')); leg_t=np.linalg.norm(RH['calf_l']-RH['thigh_l'])+np.linalg.norm(RH['foot_l']-RH['calf_l']); k=leg_t/leg_s
    G={}
    for t_,(s_,c_) in MAP.items():
        a=np.eye(3)
        if c_:
            sd=CV@b['off'][b['n'][c_]]; ch=CH[t_[:-2]]+t_[-2:]; td=RH[ch]-RH[t_]; a=al(td,sd)
        if t_.startswith('hand') : a=al(RH['hand'+t_[-2:]]-RH['lowerarm'+t_[-2:]],CV@b['off'][b['n'][('Left' if t_[-1]=='l' else 'Right')+'Hand']])
        G[t_]=Rg[:,b['n'][s_]]@(a@RM[t_])
    act=D.actions.new(nome); rg.animation_data_create(); rg.animation_data.action=act; L={}
    for bn in B: # local
        p=par[bn]; rl=RM[p].T@RM[bn] if p else RM[bn]
        if bn not in G: G[bn]=(G[p] if p else np.broadcast_to(np.eye(3),(n+1,3,3)))@rl if p else np.broadcast_to(RM[bn],(n+1,3,3))
        loc=np.einsum('ij,tjk->tik',rl.T,np.einsum('tji,tjk->tik',G[p],G[bn])) if p else np.einsum('ij,tjk->tik',RM[bn].T,G[bn]); L[bn]=loc
    # altura: pé mais baixo encosta no chão
    pos={}; 
    pos['pelvis']=O_*k
    for bn in ('thigh_l','calf_l','foot_l','ball_l','thigh_r','calf_r','foot_r','ball_r'): p=par[bn]; pos[bn]=pos[p]+np.einsum('tij,j->ti',G[p],RM[p].T@(RH[bn]-RH[p]))
    low=np.minimum.reduce([pos[x][:,2]-RH[x][2] for x in('foot_l','foot_r','ball_l','ball_r')]); O_=O_*k; O_[:,2]-=np.percentile(low,8) if laco or n<8 else 0
    if not laco and n>=8: O_[:,2]-=np.minimum(low.min(),0)*0+low[-10:].mean()
    m=n+1
    Q={}
    for bn in B:
        q=[Matrix(x.tolist()).to_quaternion() for x in L[bn]]
        for i in range(1,m):
            if q[i].dot(q[i-1])<0: q[i]=-q[i]
        q=np.array([x[:] for x in q])
        if laco and fecha: # fecha o laço distribuindo o erro no terço final
            w=ss(.6,1.,np.linspace(0,1,m))[:,None]; z=q[0] if q[0]@q[-1]>0 else -q[0]; q=q+(z-q[-1])*w; q/=np.linalg.norm(q,axis=1,keepdims=True)
        Q[bn]=q
    if laco and fecha: O_=O_+(O_[0]-O_[-1])*ss(.6,1.,np.linspace(0,1,m))[:,None]
    if ar: # pulo: o jogo cuida da trajetória; aqui fica só o corpo
        c=np.maximum(macio(np.maximum(low-np.percentile(low,5),0),1.6)-.02,0); O_[:,2]=pos['pelvis'][:,2]-np.percentile(low,5)-c
        for a_ in(0,1): O_[:,a_]=(O_[:,a_]-macio(O_[:,a_],5))*.6
        q_=np.nonzero(c>.05)[0]; pico=int(c.argmax()); i_=pico
        while i_>0 and c[i_]>.05: i_-=1
        f_=pico
        while f_<m-1 and c[f_]>.05: f_+=1
        AR[nome]=dict(sai=round(i_/FPS,3),cai=round(f_/FPS,3),alt=round(float(c.max()),2),curva=[round(float(x),3) for x in np.interp(np.linspace(0,m-1,31),np.arange(m),c/c.max())])
    if norm: # laço de 1 s com o pé esquerdo na mesma fase em todos os clipes
        df=(pos['foot_l'][:,2]-pos['foot_r'][:,2])[:-1]; fz=np.angle(np.fft.fft(df)[1]); ini=(-fz/(2*np.pi))%1.; m=31; t_=((np.linspace(0,1,m)+ini)%1.)*n; a_=np.floor(t_).astype(int)%n; w_=(t_-np.floor(t_))
        O_=O_[a_]*(1-w_)[:,None]+O_[a_+1]*w_[:,None]
        for bn in B:
            u=Q[bn][a_]; z=Q[bn][a_+1]; z=np.where((u*z).sum(1,keepdims=True)<0,-z,z); u=u*(1-w_)[:,None]+z*w_[:,None]; u/=np.linalg.norm(u,axis=1,keepdims=True)
            for i in range(1,m):
                if u[i]@u[i-1]<0: u[i]=-u[i]
            Q[bn]=u
    pl=(O_-RH['pelvis'])@RM['pelvis']
    if bracos: braco(Q,bracos,m)
    if reto: ergue(Q,reto)
    QS[nome]=(Q,pl); grava(act,Q,pl,m)
    act.use_fake_user=True; J[nome]=dict(dur=round((i1-i0)/f if norm else n/FPS,3),vel=round(v*k,3),**AR.get(nome,{})); print('OK clip',nome,J[nome],'erro',round(float(e),4),'quadros',i0,i1)
J={}; AR={}
if __name__=='__main__':
    for b in rg.pose.bones: b.rotation_mode='QUATERNION'
    clip('levanta','140_01',0,6.9,gira=False)
    N=dict(norm=True)
    clip('devagar','07_04',.2,3.7,(1.0,1.6),**N); clip('andar','07_01',.1,2.6,(.8,1.4),**N); clip('trote','16_35',0,1.35,(.55,.95),**N); clip('correr','09_01',0,1.24,(.5,.9),**N)
    clip('parado','82_08',0,6,(3.0,4.8),bracos='devagar')
    clip('tras','143_39',1.6,4.2,(.8,1.4),olha=True,**N); clip('lado_e','143_40',.9,3.6,(.7,1.4),olha=True,**N); clip('lado_d','143_40',4.3,7.4,(.7,1.4),olha=True,**N)
    clip('ag_frente','136_09',3.5,9.3,(1.0,2.0),reto=34,**N); clip('ag_tras','136_11',2.5,9.5,(1.0,2.0),olha=True,reto=34,**N); clip('ag_lado_d','139_14',1.0,4.0,(.8,1.8),olha=True,reto=34,**N); clip('ag_lado_e','139_14',4.4,8.2,(.8,1.8),olha=True,reto=34,**N)
    parada('agachado','ag_frente',4.)
    clip('pulo','16_05',.35,2.3,ar=True); clip('pulo_corre','127_22',.1,1.75,ar=True); clip('salta','127_25',.15,1.85,ar=True)
    json.dump(J,open(R+'/src_assets/q_anim.json','w')); json.dump(J,open(R+'/game/w/anim.json','w'))
    rg.animation_data.action=None
    for a in D.actions:
        if a.name in J: t=rg.animation_data.nla_tracks.new(); t.name=a.name; t.strips.new(a.name,0,a)
    bpy.ops.wm.save_as_mainfile(filepath=R+'/src_assets/q_3.blend',copy=True); os.makedirs(R+'/game/a/char',exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=R+'/game/a/char/quantum.glb',export_image_format='NONE',export_tangents=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_frame_range=False,export_force_sampling=False,export_optimize_animation_size=False); print('OK glb',os.path.getsize(R+'/game/a/char/quantum.glb')//1024,'KB')
