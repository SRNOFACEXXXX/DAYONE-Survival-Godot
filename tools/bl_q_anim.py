"""Retarget 100STYLE + CMU -> qualquer personagem com ossos de nome UE; exporta game/a/char/<nome>.glb e game/w/anim_<nome>.json.
blender -b -P bl_q_anim.py -- quantum   (lê src_assets/<nome>_2.blend; quantum usa q_2.blend)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_corpo import *
from bvh import ler
from mathutils import Quaternion
NOME=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'quantum'; PX='q' if NOME=='quantum' else NOME
bpy.ops.wm.open_mainfile(filepath=R+f'/src_assets/{PX}_2.blend'); rg=D.objects['Rig']; A=rg.data; BV=R+'/src_assets/dl/bvh/'; ST=R+'/src_assets/dl/100style/'; FPS=30; C.scene.render.fps=FPS
CV=np.array([[1,0,0],[0,0,-1],[0,1,0]],float) # y-cima/z-frente -> z-cima/-y-frente
MAP={'pelvis':('Hips',None),'spine_01':('LowerBack',None),'spine_02':('Spine',None),'spine_03':('Spine1',None),'neck_01':('Neck',None),'head':('Head',None)}
for s,S in(('l','Left'),('r','Right')): MAP.update({f'clavicle_{s}':(S+'Shoulder',S+'Arm'),f'upperarm_{s}':(S+'Arm',S+'ForeArm'),f'lowerarm_{s}':(S+'ForeArm',S+'Hand'),f'hand_{s}':(S+'Hand',None),f'thigh_{s}':(S+'UpLeg',S+'Leg'),f'calf_{s}':(S+'Leg',S+'Foot'),f'foot_{s}':(S+'Foot',S+'ToeBase'),f'ball_{s}':(S+'ToeBase',None)})
MAPS={'pelvis':('Hips',None),'spine_01':('Chest',None),'spine_02':('Chest2',None),'spine_03':('Chest4',None),'neck_01':('Neck',None),'head':('Head',None)} # 100STYLE
for s,S in(('l','Left'),('r','Right')): MAPS.update({f'clavicle_{s}':(S+'Collar',S+'Shoulder'),f'upperarm_{s}':(S+'Shoulder',S+'Elbow'),f'lowerarm_{s}':(S+'Elbow',S+'Wrist'),f'hand_{s}':(S+'Wrist',None),f'thigh_{s}':(S+'Hip',S+'Knee'),f'calf_{s}':(S+'Knee',S+'Ankle'),f'foot_{s}':(S+'Ankle',S+'Toe'),f'ball_{s}':(S+'Toe',None)})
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
CACHE={}
def le(arq):
    if arq not in CACHE: CACHE[arq]=ler(ST+arq[3:]+'.bvh',.01) if arq.startswith('st:') else ler(BV+arq+'.bvh')
    return CACHE[arq]
def cyc100(b,lo,hi,vmin,vmax,eixo): # passo mais limpo de uma captura longa: anda reto, na velocidade pedida, e fecha em si mesmo
    P=b['P'][::2]; dt=b['dt']*2; Rh=b['R'][::2,0]; f=Rh@np.array([0,0,1.]); f[:,1]=0; f/=np.linalg.norm(f,axis=1,keepdims=True); la=np.stack([f[:,2],0*f[:,0],-f[:,0]],1); q=np.einsum('tk,tjk->tj',la,P-P[:,:1]),P[:,:,1]-P[:,:1,1],np.einsum('tk,tjk->tj',f,P-P[:,:1]); q=np.stack(q,2)[:,1:]; q=np.concatenate([q,(np.roll(q,-1,0)-np.roll(q,1,0))*2.5],2).reshape(len(P),-1); yaw=np.unwrap(np.arctan2(f[:,0],f[:,2])); best=(1e9,0,0); a0=int(5/dt)
    for k in range(int(lo/dt),int(hi/dt)+1):
        i=np.arange(a0,len(P)-k-a0//2); e=np.square(q[i]-q[i+k]).sum(1); m=(q[i]-q[i+k//2]); d=P[i+k,0]-P[i,0]; vf=(d*f[i]).sum(1)/(k*dt); vl=(d*la[i]).sum(1)/(k*dt); u,w=(vf,vl) if eixo=='z' else (vl,vf); e=e+np.square(w)*2.+np.square(yaw[i+k]-yaw[i])*6+np.square(np.abs(yaw[np.minimum(i+k,len(P)-1)]-yaw[i]))+np.where((u>vmin)&(u<vmax),0,1e6); j=int(e.argmin())
        if e[j]<best[0]: best=(float(e[j]),int(i[j])*2,int(i[j]+k)*2)
    return best
def espelha(b): # esquerda <-> direita
    S=np.diag([-1.,1.,1.]); tr=lambda n:n.replace('Left','#').replace('Right','Left').replace('#','Right'); n=b['n']; I=[n[tr(k)] if tr(k) in n else n[k] for k in sorted(n,key=n.get)]
    return dict(b,P=b['P'][:,I]@S,R=np.einsum('ij,tkjl,lm->tkim',S,b['R'][:,I],S),off=np.array(b['off'])[I]@S)
def abaixa(G,L,O_,k,dz,m): # agacha mais fundo sem tirar os pés do lugar: desce a bacia e recalcula coxa e canela
    O_[:,2]-=dz/k; desc=np.array([0,0,-dz])
    for s in 'lr':
        t_,c_,f_=f'thigh_{s}',f'calf_{s}',f'foot_{s}'; a=np.einsum('tij,j->ti',G['pelvis'],RM['pelvis'].T@(RH[t_]-RH['pelvis'])); kn=a+np.einsum('tij,j->ti',G[t_],RM[t_].T@(RH[c_]-RH[t_])); fo=kn+np.einsum('tij,j->ti',G[c_],RM[c_].T@(RH[f_]-RH[c_])); l1=np.linalg.norm(RH[c_]-RH[t_]); l2=np.linalg.norm(RH[f_]-RH[c_])
        for i in range(m):
            tg=fo[i]-desc; d=tg-a[i]; l=min(np.linalg.norm(d),(l1+l2)*.998); dn=d/np.linalg.norm(d); x=(l1*l1-l2*l2+l*l)/(2*l); h=math.sqrt(max(l1*l1-x*x,1e-6)); p=kn[i]-a[i]; p=p-dn*(p@dn); p+=np.array([0,-.05,0])-dn*(-.05*dn[1]); p/=np.linalg.norm(p); j=a[i]+dn*x+p*h; T1=al(kn[i]-a[i],j-a[i]); G[t_][i]=T1@G[t_][i]; T2=al(fo[i]-kn[i],a[i]+dn*l-j); G[c_][i]=T2@G[c_][i]
    for bn in B:
        p=par[bn]
        if p: L[bn]=np.einsum('ij,tjk->tik',(RM[p].T@RM[bn]).T,np.einsum('tji,tjk->tik',G[p],G[bn])) if bn[:-2] in('thigh','calf','foot') else L[bn]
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
        for bn,k in(('spine_01',.4),('spine_02',.35),('spine_03',.25),('neck_01',-.35),('head',-.3)): x_=RM[bn].T@np.array([1.,0,0]); T[bn]=vezes(Q[bn],np.broadcast_to([math.cos(a*k/2),*(math.sin(a*k/2)*x_)],(m,4)))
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
def clip(nome,arq,t0=0,t1=99,laco=None,gira=True,vel=None,fecha=True,norm=False,olha=False,esp=False,ar=False,bracos=None,reto=0,c100=None,nivel=True,baixa=0.,fixo=False):
    b=le(arq); MP=MAPS if arq.startswith('st:') else MAP; b=espelha(b) if esp else b; f=1/b['dt']; hip=b['n']['Hips']
    if c100: e,i0,i1=cyc100(b,*laco,*c100)
    elif laco: e,i0,i1=cyc(b,t0,t1,*laco)
    else: i0,i1=int(t0*f),min(int(t1*f),len(b['P'])-1); e=0
    n=max(2,round((i1-i0)/f*FPS)) if not norm else 60; fr=np.clip(np.round(np.linspace(i0,i1,n+1)).astype(int),0,len(b['P'])-1); Rg=np.einsum('ij,tkjl,ml->tkim',CV,b['R'][fr],CV); P=b['P'][fr]@CV.T
    d=P[-1,hip]-P[0,hip]; d[2]=0; T=(i1-i0)/f; v=np.linalg.norm(d)/T
    if olha: x=(Rg[:,hip]@np.array([0,-1,0])).mean(0); yaw=math.atan2(x[0],-x[1])
    elif (laco or ar) and v>.4: yaw=math.atan2(d[0],-d[1])
    else: x=Rg[:,hip]@np.array([0,-1,0]); x=x[len(x)//2 if gira else -1]; yaw=math.atan2(x[0],-x[1])
    cz,sz=math.cos(-yaw),math.sin(-yaw); Y=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]); Rg=np.einsum('ij,tkjl->tkil',Y,Rg); P=P@Y.T; d=P[-1,hip]-P[0,hip]; d[2]=0
    O_=P[:,hip].copy(); O_-= d*np.linspace(0,1,n+1)[:,None] if laco else 0; O_[:,:2]-=O_[:,:2].mean(0) if laco else O_[-1,:2]
    leg_s=sum(np.linalg.norm(b['off'][b['n'][x]]) for x in(('LeftKnee','LeftAnkle') if MP is MAPS else ('LeftLeg','LeftFoot'))); leg_t=np.linalg.norm(RH['calf_l']-RH['thigh_l'])+np.linalg.norm(RH['foot_l']-RH['calf_l']); k=leg_t/leg_s
    G={}
    for t_,(s_,c_) in MP.items():
        if t_ not in B: continue
        a=np.eye(3)
        if c_:
            sd=CV@b['off'][b['n'][c_]]; ch=CH[t_[:-2]]+t_[-2:]; td=RH[ch]-RH[t_]; a=al(td,sd)
        if t_.startswith('hand') : a=al(RH['hand'+t_[-2:]]-RH['lowerarm'+t_[-2:]],CV@b['off'][b['n'][('Left' if t_[-1]=='l' else 'Right')+('Wrist' if MP is MAPS else 'Hand')]])
        G[t_]=Rg[:,b['n'][s_]]@(a@RM[t_])
    if nivel: # olhar para a frente em média; abaixar os ombros erguidos das capturas CMU
        U,_,Vt=np.linalg.svd((G['head']@RM['head'].T).mean(0)); C_=Vt.T@np.diag([1,1,np.linalg.det(Vt.T@U.T)])@U.T; q_=Matrix(C_.tolist()).to_quaternion(); mei=np.array(Quaternion().slerp(q_,.5).to_matrix()); G['neck_01']=mei@G['neck_01']; G['head']=C_@G['head']
    if MP is MAP and 'parado' in OMBRO: # clavícula do CMU sobe demais: puxa para a postura natural, sem mexer no braço
        for s_ in 'lr':
            c_=f'clavicle_{s_}'; rel=np.einsum('tji,tjk->tik',G['spine_03'],G[c_]); alvo=Matrix(OMBRO['parado'][s_].tolist()).to_quaternion(); G[c_]=np.stack([G['spine_03'][i]@np.array(Matrix(rel[i].tolist()).to_quaternion().slerp(alvo,.8).to_matrix()) for i in range(n+1)])
    elif nome=='parado': OMBRO['parado']={s_:(G['spine_03'][0].T@G[f'clavicle_{s_}'][0]) for s_ in 'lr'}
    act=D.actions.new(nome); rg.animation_data_create(); rg.animation_data.action=act; L={}
    for bn in B: # local
        p=par[bn]; rl=RM[p].T@RM[bn] if p else RM[bn]
        if bn not in G: G[bn]=(G[p] if p else np.broadcast_to(np.eye(3),(n+1,3,3)))@rl if p else np.broadcast_to(RM[bn],(n+1,3,3))
        loc=np.einsum('ij,tjk->tik',rl.T,np.einsum('tji,tjk->tik',G[p],G[bn])) if p else np.einsum('ij,tjk->tik',RM[bn].T,G[bn]); L[bn]=loc
    if baixa: abaixa(G,L,O_,k,baixa,n+1)
    # altura: pé mais baixo encosta no chão
    pos={}; 
    pos['pelvis']=O_*k
    for bn in ('thigh_l','calf_l','foot_l','ball_l','thigh_r','calf_r','foot_r','ball_r'): p=par[bn]; pos[bn]=pos[p]+np.einsum('tij,j->ti',G[p],RM[p].T@(RH[bn]-RH[p]))
    low=np.minimum.reduce([pos[x][:,2]-RH[x][2] for x in('foot_l','foot_r','ball_l','ball_r')]); O_=O_*k; O_[:,2]-=np.percentile(low,8) if laco or n<8 else 0
    if not laco and n>=8: O_[:,2]-=np.minimum(low.min(),0)*0+low[-10:].mean()
    if fixo: O_[:,0]=0; O_[:,1]=.12*(1-ss(0.,.6,np.linspace(0,1,n+1)))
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
def eixo(ax,g): return np.array(Matrix.Rotation(math.radians(g),3,ax))
def prono(nome,seg,anda): # deitado de bruços, apoiado nos cotovelos; rastejando, perna e braço opostos puxam
    m=int(seg*FPS)+1; Q={b:np.zeros((m,4)) for b in B}; O_=np.zeros((m,3)); P0=eixo('X',90)
    for i in range(m):
        u=2*math.pi*i/(m-1); W={}; c=math.cos(u) if anda else .0; rs=math.sin(u*(1 if anda else 1))*(1. if anda else .12)
        rol=eixo('Y',7*c if anda else 0); W['pelvis']=rol@eixo('Z',6*c if anda else 0)@P0
        for bn,g in(('spine_01',80),('spine_02',70),('spine_03',62-rs*2),('neck_01',42),('head',14)): W[bn]=eixo('Z',(-5*c if anda and 'spine' in bn else 0))@eixo('X',g)
        for s_,sg in(('l',1),('r',-1)):
            f=(.5-.5*c*sg) if anda else (.12 if s_=='l' else .30); f=ss(0,1,f); a_=12+62*f; fl=6+84*f; tw=-sg*(12+70*f); T=eixo('Y',tw)@P0
            W[f'thigh_{s_}']=eixo('Z',-sg*a_)@T; W[f'calf_{s_}']=eixo('Z',-sg*(a_-fl))@T; W[f'foot_{s_}']=eixo('Z',-sg*(a_-fl))@T@eixo('X',52); W[f'ball_{s_}']=W[f'foot_{s_}']
            for x_,y_ in(('thigh','calf'),('calf','foot')): d_=RH[f'{y_}_{s_}']-RH[f'{x_}_{s_}']; q_=W[f'{x_}_{s_}']; W[f'{x_}_{s_}']=al(q_@d_,q_@np.array([0.,.0,-1.])+np.array([0,0,(-.15 if anda else -.075) if x_=='thigh' else (-.17 if anda else -.10)]))@q_ # perna de descanso torta (Lia) não levanta o pé
            g=(c*sg*.5) if anda else (.08*sg); ua=np.array([sg*.42,-.38-.55*g,-.82]); fa=np.array([-sg*(.30-.15*g),-.94,.10+.14*max(math.sin(u)*sg,0)*(1 if anda else 0)]); ha=np.array([-sg*.05,-1,-.06])
            ch=lambda x,y:RH[f'{y}_{s_}']-RH[f'{x}_{s_}']; W[f'clavicle_{s_}']=eixo('Z',-sg*10*g)@eixo('X',62)
            W[f'upperarm_{s_}']=al(W['spine_03']@ch('upperarm','lowerarm'),ua)@W['spine_03']; W[f'lowerarm_{s_}']=al(W[f'upperarm_{s_}']@ch('lowerarm','hand'),fa)@W[f'upperarm_{s_}']
            d=W[f'lowerarm_{s_}']@(RH[f'middle_01_{s_}']-RH[f'hand_{s_}']); H=al(d,ha)@W[f'lowerarm_{s_}']; n=H@np.cross(RH[f'middle_01_{s_}']-RH[f'hand_{s_}'],RH[f'index_01_{s_}']-RH[f'pinky_01_{s_}'])*sg; hd=ha/np.linalg.norm(ha); n-=hd*(n@hd); n/=np.linalg.norm(n); best=min(range(0,360,5),key=lambda z:(np.array(Matrix.Rotation(math.radians(z),3,Vector(hd)))@n)[2]); W[f'hand_{s_}']=np.array(Matrix.Rotation(math.radians(best),3,Vector(hd)))@H # dorso da mão para cima
            if best>180: best-=360
            W[f'lowerarm_{s_}']=np.array(Matrix.Rotation(math.radians(best*.5),3,Vector(fa/np.linalg.norm(fa))))@W[f'lowerarm_{s_}']
        G={}; H_={}
        for bn in B:
            p=par[bn]; G[bn]=W[bn]@RM[bn] if bn in W else (G[p]@RM[p].T@RM[bn] if p else RM[bn]); H_[bn]=(H_[p]+G[p]@(RM[p].T@(RH[bn]-RH[p]))) if p else np.zeros(3)
            q=Matrix(((RM[p].T@RM[bn]).T@G[p].T@G[bn] if p else RM[bn].T@G[bn]).tolist()).to_quaternion(); q=np.array(q[:]); Q[bn][i]=-q if i and q@Q[bn][i-1]<0 else q
        O_[i]=[0,.12,-min(H_['lowerarm_l'][2],H_['lowerarm_r'][2],H_['calf_l'][2]+.04,H_['calf_r'][2]+.04)+.07]
    pl=(O_-RH['pelvis'])@RM['pelvis']; act=D.actions.new(nome); rg.animation_data_create(); rg.animation_data.action=act; grava(act,Q,pl,m); act.use_fake_user=True; J[nome]=dict(dur=seg,vel=.62 if anda else 0.); QS[nome]=(Q,pl); print('OK prono',nome,'quadril',O_[:,2].min().round(3),O_[:,2].max().round(3))
J={}; AR={}; OMBRO={}
if __name__=='__main__':
    for b in rg.pose.bones: b.rotation_mode='QUATERNION'
    if len(sys.argv)>sys.argv.index('--')+2: # teste: nome=captura:t0:t1
        for x in sys.argv[sys.argv.index('--')+2:]: n_,a_=x.split('='); a_,t0,t1=a_.rsplit(':',2); clip(n_,a_,float(t0),float(t1),gira=False,nivel=False)
        for a in list(D.actions): a.use_fake_user=True
        bpy.ops.wm.save_as_mainfile(filepath=R+f'/src_assets/{PX}_3.blend',copy=True); sys.exit()
    clip('parado','st:Neutral_ID',11,26,(7.,11.))
    clip('levanta','140_01',0,6.9,gira=False,nivel=False)
    N=dict(norm=True)
    clip('devagar','st:Neutral_FW',laco=(.9,1.5),c100=(.7,.95,'z'),**N); clip('andar','st:Rushed_FW',laco=(.75,1.25),c100=(1.4,2.1,'z'),reto=13,**N); clip('trote','16_35',0,1.35,(.55,.95),**N); clip('correr','09_01',0,1.24,(.5,.9),**N)
    clip('tras','st:Neutral_BR',laco=(.6,1.3),c100=(-1.3,-.8,'z'),olha=True,**N); clip('lado_e','st:Neutral_SR',laco=(.6,1.3),c100=(1.,1.5,'x'),olha=True,**N); clip('lado_d','st:Neutral_SR',laco=(.6,1.3),c100=(-1.5,-1.,'x'),olha=True,**N)
    clip('ag_frente','st:Crouched_FW',laco=(.8,1.7),c100=(.65,1.,'z'),baixa=.20,reto=16,**N); clip('ag_tras','st:Crouched_BW',laco=(.8,1.9),c100=(-.7,-.45,'z'),olha=True,baixa=.20,reto=16,**N); clip('ag_lado_e','st:Crouched_SW',laco=(.8,1.9),c100=(.48,.7,'x'),olha=True,baixa=.20,reto=16,**N); clip('ag_lado_d','st:Crouched_SW',laco=(.8,1.9),c100=(-.7,-.48,'x'),olha=True,baixa=.20,reto=16,**N)
    clip('agachado','st:Crouched_ID',9.5,20,(5.,9.),baixa=.20,reto=16)
    prono('prono',4.,False); prono('rasteja',1.4,True); clip('deita','140_02',1.7,5.0,gira=False,nivel=False,fixo=True)
    clip('pulo','16_05',.35,2.3,ar=True,nivel=False); clip('pulo_corre','127_22',.1,1.75,ar=True,nivel=False); clip('salta','127_25',.15,1.85,ar=True,nivel=False)
    json.dump(J,open(R+f'/game/w/anim_{NOME}.json','w'))
    rg.animation_data.action=None
    for a in D.actions:
        if a.name in J: t=rg.animation_data.nla_tracks.new(); t.name=a.name; t.strips.new(a.name,0,a)
    bpy.ops.wm.save_as_mainfile(filepath=R+f'/src_assets/{PX}_3.blend',copy=True); os.makedirs(R+'/game/a/char',exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=R+f'/game/a/char/{NOME}.glb',export_image_format='NONE',export_tangents=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_frame_range=False,export_force_sampling=False,export_optimize_animation_size=False); print('OK glb',os.path.getsize(R+f'/game/a/char/{NOME}.glb')//1024,'KB')
