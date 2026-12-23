"""Retarget CMU -> sobrevivente e exporta game/a/char/sobrev.glb (peças modulares + animações).
blender -b -P bl_anim.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_corpo import *
from bvh import ler
bpy.ops.wm.open_mainfile(filepath=R+'/src_assets/corpo_2.blend'); rg=D.objects['Rig']; A=rg.data; BV=R+'/src_assets/dl/bvh/'; FPS=30; C.scene.render.fps=FPS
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
def clip(nome,arq,t0=0,t1=99,laco=None,gira=True,vel=None,fecha=True):
    b=ler(BV+arq+'.bvh'); f=1/b['dt']; hip=b['n']['Hips']
    if laco: e,i0,i1=cyc(b,t0,t1,*laco)
    else: i0,i1=int(t0*f),min(int(t1*f),len(b['P'])-1); e=0
    n=max(2,round((i1-i0)/f*FPS)); fr=np.clip(np.round(np.linspace(i0,i1,n+1)).astype(int),0,len(b['P'])-1); Rg=np.einsum('ij,tkjl,ml->tkim',CV,b['R'][fr],CV); P=b['P'][fr]@CV.T
    d=P[-1,hip]-P[0,hip]; d[2]=0; T=(i1-i0)/f; v=np.linalg.norm(d)/T
    if laco and v>.4: yaw=math.atan2(d[0],-d[1])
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
    from mathutils import Quaternion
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
    pl=(O_-RH['pelvis'])@RM['pelvis']
    for bn in B:
        if bn!='pelvis' and np.abs(Q[bn]-Q[bn][0]).max()<1e-4 and np.abs(Q[bn][0]-[1,0,0,0]).max()<1e-3: continue
        for c in range(4): fc=act.fcurves.new(f'pose.bones["{bn}"].rotation_quaternion',index=c,action_group=bn); fc.keyframe_points.add(m); fc.keyframe_points.foreach_set('co',np.stack([np.arange(m),Q[bn][:,c]],1).ravel().astype(np.float32)); [setattr(x,'interpolation','LINEAR') for x in fc.keyframe_points]
    for c in range(3): fc=act.fcurves.new('pose.bones["pelvis"].location',index=c,action_group='pelvis'); fc.keyframe_points.add(m); fc.keyframe_points.foreach_set('co',np.stack([np.arange(m),pl[:,c]],1).ravel().astype(np.float32)); [setattr(x,'interpolation','LINEAR') for x in fc.keyframe_points]
    act.use_fake_user=True; J[nome]=dict(dur=round(n/FPS,3),vel=round(v*k,3)); print('OK clip',nome,J[nome],'erro',round(float(e),4),'quadros',i0,i1)
J={}
if __name__=='__main__':
    for b in rg.pose.bones: b.rotation_mode='QUATERNION'
    clip('parado','82_08',0,6,(3.0,4.8)); clip('devagar','07_04',.2,3.7,(1.0,1.6)); clip('andar','07_01',.1,2.6,(.8,1.4)); clip('trote','16_35',0,1.35,(.55,.95)); clip('correr','09_01',0,1.24,(.5,.9)); clip('agachado','139_01',7.2,9.05,(.9,1.7)); clip('agacha_anda','136_09',2.5,9.3,(1.0,2.0)); clip('levanta','140_01',0,6.9,gira=False)
    json.dump(J,open(R+'/src_assets/anim.json','w'))
    co_=D.objects['corpo']; nz=json.load(open(R+'/src_assets/corpo_j.json'))['neck'][2]; h=dup(co_,'cabeca'); sub(h,lambda c:c[2]>nz+.012 and abs(c[0])<.13); sub(co_,lambda c:not(c[2]>nz+.012 and abs(c[0])<.13))
    rg.animation_data.action=None
    for a in D.actions:
        if a.name in J: t=rg.animation_data.nla_tracks.new(); t.name=a.name; t.strips.new(a.name,0,a)
    bpy.ops.wm.save_as_mainfile(filepath=R+'/src_assets/corpo_3.blend',copy=True); os.makedirs(R+'/game/a/char',exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=R+'/game/a/char/sobrev.glb',export_image_format='NONE',export_tangents=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_frame_range=False,export_force_sampling=False,export_optimize_animation_size=False); print('OK glb',os.path.getsize(R+'/game/a/char/sobrev.glb')//1024,'KB')
