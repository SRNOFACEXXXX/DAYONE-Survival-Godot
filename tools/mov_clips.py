"""Movimentos novos: passa qualquer captura (npz de bl_mocap.py/cmu_npz.py) para os ossos dos nossos personagens, sem Blender.
python tools/mov_clips.py [personagem ...]  -> game/w/mov_<p>_livre.bin (licença aberta) e game/w/mov_<p>_fab.bin (feitos a partir de arquivo do Fab: não vão para o GitHub)"""
import sys,os,json,struct,numpy as np
N='src_assets/dl/anim/npz/'; FPS=30
Cg=np.array([[1,0,0],[0,0,1],[0,-1,0]],float); nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def al(a,b): # menor rotação a->b
    a,b=nz(a),nz(b); v=np.cross(a,b); c=a@b
    if c<-.9999: return np.diag([-1.,1,-1])
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def quat(M): # (...,3,3)->(...,4) xyzw
    m=M; K=np.empty(m.shape[:-2]+(4,4)); a,b,c,d,e,f,g,h,i=[m[...,r,s] for r in range(3) for s in range(3)]
    K[...,0,0]=a-e-i; K[...,1,1]=e-a-i; K[...,2,2]=i-a-e; K[...,3,3]=a+e+i; K[...,0,1]=K[...,1,0]=b+d; K[...,0,2]=K[...,2,0]=c+g; K[...,1,2]=K[...,2,1]=f+h; K[...,0,3]=K[...,3,0]=h-f; K[...,1,3]=K[...,3,1]=c-g; K[...,2,3]=K[...,3,2]=d-b
    return np.linalg.eigh(K)[1][...,3]
def mat(q): x,y,z,w=np.moveaxis(q,-1,0); return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(q.shape[:-1]+(3,3))
def macio(x,s): r=int(s*3+1); k=np.exp(-.5*(np.arange(-r,r+1)/s)**2); return np.convolve(np.pad(x,r,mode='reflect',reflect_type='odd'),k/k.sum(),'valid')
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
ALVO=['pelvis','spine_01','spine_02','spine_03','neck_01','head']+[f'{b}_{s}' for s in 'lr' for b in('clavicle','upperarm','lowerarm','hand','thigh','calf','foot','ball')]; CH={'clavicle':'upperarm','upperarm':'lowerarm','lowerarm':'hand','thigh':'calf','calf':'foot','foot':'ball'}
def nomes(B): # osso nosso -> osso da captura
    b=set(B); m={}
    if 'thigh_l' in b: m={k:k for k in ALVO if k in b}; m['head']=next((x for x in('head','Head','neck_02') if x in b)); m['spine_03']='spine_05' if 'spine_05' in b else 'spine_03'; m['spine_02']='spine_03' if 'spine_05' in b else 'spine_02'
    elif 'DEF-hips' in b:
        m={'pelvis':'DEF-hips','spine_01':'DEF-spine.001','spine_02':'DEF-spine.002','spine_03':'DEF-spine.003','neck_01':'DEF-neck','head':'DEF-head'}
        for s in 'lr': m.update({f'{a}_{s}':f'DEF-{c}.{s.upper()}' for a,c in(('clavicle','shoulder'),('upperarm','upper_arm'),('lowerarm','forearm'),('hand','hand'),('thigh','thigh'),('calf','shin'),('foot','foot'),('ball','toe'))})
    else:
        sp=['LowerBack','Spine','Spine1'] if 'LowerBack' in b else ['Spine1','Spine2','Chest'] if 'Chest' in b else ['Spine','Spine1','Spine3'] if 'Spine3' in b else ['Spine','Spine1','Spine2']
        m=dict(zip(ALVO[:6],['Hips']+sp+['Neck' if 'Neck' in b else 'Neck1','Head']))
        for s,S in(('l','Left'),('r','Right')): cx,cn=('UpLeg','Leg') if 'LeftUpLeg' in b else ('Leg','Shin'); m.update({f'clavicle_{s}':S+'Shoulder',f'upperarm_{s}':S+'Arm',f'lowerarm_{s}':S+'ForeArm',f'hand_{s}':S+'Hand',f'thigh_{s}':S+cx,f'calf_{s}':S+cn,f'foot_{s}':S+'Foot',f'ball_{s}':S+'ToeBase'})
    return m
class Alvo:
    def __init__(s,arq):
        f=open(arq,'rb').read(); n=struct.unpack('<I',f[12:16])[0]; j=json.loads(f[20:20+n]); bi=f[28+n:]; sk=j['skins'][0]; a=j['accessors'][sk['inverseBindMatrices']]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0)
        I=np.frombuffer(bi,np.float32,a['count']*16,o).reshape(-1,4,4).transpose(0,2,1).astype(float); nm=[j['nodes'][x]['name'] for x in sk['joints']]; G=[np.linalg.inv(x) for x in I]
        s.R={k:np.stack(nz(g[:3,:3].T)).T for k,g in zip(nm,G)}; s.H={k:g[:3,3] for k,g in zip(nm,G)}; pai={j['nodes'][c]['name']:x['name'] for x in j['nodes'] for c in x.get('children',[])}; s.pai={}
        for k in ALVO:
            p=pai.get(k)
            while p is not None and p not in ALVO: p=pai.get(p)
            s.pai[k]=p
        s.real={k:pai.get(k) for k in ALVO}; s.perna=np.linalg.norm(s.H['calf_l']-s.H['thigh_l'])+np.linalg.norm(s.H['foot_l']-s.H['calf_l'])
CACHE={}
def le(a):
    if a not in CACHE:
        z=np.load(N+a+'.npz'); B=[str(b) for b in z['B']]; CACHE[a]=dict(P=z['P'].astype(float),R=z['R'].astype(float),RP=z['RP'].astype(float),RR=z['RR'].astype(float),i={b:i for i,b in enumerate(B)},m=nomes(B))
    return CACHE[a]
def laco(P,hip,q,lo,hi): # melhor laço: mesma pose e mesma velocidade no começo e no fim
    X=P[:,q]-P[:,hip][:,None]*np.array([1,1,0]); X=np.concatenate([X.reshape(len(P),-1),(np.roll(X,-1,0)-np.roll(X,1,0)).reshape(len(P),-1)*2.5],1); best=(1e9,0,0)
    for k in range(max(2,int(lo*FPS)),int(hi*FPS)+1):
        for i in range(1,len(P)-k-1): e=np.square(X[i]-X[i+k]).sum(); best=min(best,(e,i,i+k))
    return best
def clip(T,arq,t0=0,t1=99,ciclo=None,rumo='inicio',chao='pe',espelho=False,suave=5,vira=0.,sobe=False,cam=True,alt=None,queixo=0):
    """rumo: inicio (olha para a frente no 1º quadro) | anda (sentido do deslocamento) | fim | meio; chao: pe (pé mais baixo no chão) | livre (altura crua) | tudo (qualquer osso)"""
    s=le(arq); m=s['m']; ix=s['i']; g=lambda k:ix[m[k]]; a,b=int(t0*FPS),min(int(t1*FPS),len(s['P'])-1); P=s['P'][a:b+1]; R=s['R'][a:b+1]; e=0.
    if ciclo: e,i,j=laco(P,g('pelvis'),[g(k) for k in('head','hand_l','hand_r','calf_l','calf_r','foot_l','foot_r')],*ciclo); P=P[i:j+1]; R=R[i:j+1]
    P=P@Cg.T; RP=s['RP']@Cg.T; n=len(P)
    up=nz(RP[g('head')]-(RP[g('thigh_l')]+RP[g('thigh_r')])/2); le_=RP[g('thigh_l')]-RP[g('thigh_r')]; le_=nz(le_-up*(le_@up)); M0=np.stack([le_,up,np.cross(le_,up)]) # descanso da captura -> x esquerda, y cima, z frente
    RPc=RP@M0.T; D=np.einsum('ij,tkjl,lm->tkim',Cg,R,Cg.T) # rotação global em eixos do jogo
    R0=np.einsum('ij,kjl,lm->kim',Cg,s['RR'],Cg.T); D=np.einsum('tkij,kjl,lm->tkim',D,R0.transpose(0,2,1),M0.T)
    f=D[:,g('pelvis')]@np.array([0,0,1.]); f=np.arctan2(f[:,0],f[:,2]); d=P[-1,g('pelvis')]-P[0,g('pelvis')]
    yaw=np.arctan2(d[0],d[2]) if rumo=='anda' else {'inicio':f[0],'cabeca':(lambda h:np.arctan2(h[0],h[2]))((P[:,g('head')]-P[:,g('pelvis')]).mean(0)),'fim':f[-1],'meio':f[n//2]}.get(rumo,f[0]); yaw+=np.radians(vira); c,z=np.cos(-yaw),np.sin(-yaw); Y=np.array([[c,0,z],[0,1,0],[-z,0,c]]); P=P@Y.T; D=np.einsum('ij,tkjl->tkil',Y,D)
    G={}; k=T.perna/(np.linalg.norm(RPc[g('calf_l')]-RPc[g('thigh_l')])+np.linalg.norm(RPc[g('foot_l')]-RPc[g('calf_l')]))
    for t in ALVO:
        if t not in m: continue
        b0=t[:-2]; A=np.eye(3); s_=t[-2:]
        if b0 in CH and CH[b0]+s_ in m: A=al(T.H[CH[b0]+s_]-T.H[t],RPc[g(CH[b0]+s_)]-RPc[g(t)])
        elif b0=='hand': A=al(T.H[t]-T.H['lowerarm'+s_],RPc[g(t)]-RPc[g('lowerarm'+s_)])
        G[t]=D[:,g(t)]@(A@T.R[t])
    for t in ALVO:
        if t not in G: p=T.pai[t]; G[t]=G[p]@(T.R[p].T@T.R[t])
    if queixo: # abaixa cabeça e pescoço
        for t,k_ in(('spine_03',.35),('neck_01',.6),('head',1.)): a_=np.radians(queixo*k_); G[t]=np.array([[1,0,0],[0,np.cos(a_),-np.sin(a_)],[0,np.sin(a_),np.cos(a_)]])@G[t]
    if espelho: # troca esquerda e direita (no espaço do nosso esqueleto, que é simétrico)
        S=np.diag([-1.,1,1]); tr=lambda t:t[:-1]+{'l':'r','r':'l'}[t[-1]] if t[-2:] in('_l','_r') else t; G={t:S@(G[tr(t)]@T.R[tr(t)].T)@S@T.R[t] for t in ALVO}; P=P*np.array([-1.,1,1])
    O=P[:,g('pelvis')]*k; pos={'pelvis':np.zeros((n,3))}
    for t in ALVO[1:]: p=T.pai[t]; pos[t]=pos[p]+G[p]@(T.R[p].T@(T.H[t]-T.H[p]))
    if chao!='livre':
        if chao=='pe': low=np.min([pos[t][:,1]-T.H[t][1] for t in('foot_l','foot_r','ball_l','ball_r')],0)
        else: low=np.min([pos[t][:,1]-dict(foot_l=T.H['foot_l'][1],foot_r=T.H['foot_r'][1],ball_l=T.H['ball_l'][1],ball_r=T.H['ball_r'][1],head=.10,spine_03=.13,spine_01=.12,pelvis=.11,upperarm_l=.085,upperarm_r=.085,clavicle_l=.10,clavicle_r=.10).get(t,.05) for t in pos],0)
        low=low+O[:,1]; O[:,1]-=np.percentile(low,8)
        if chao=='tudo': O[:,1]+=macio(np.maximum(-(low-np.percentile(low,8)),0),2) # nada entra no chão
        if chao=='gruda': O[:,1]-=macio(low-np.percentile(low,8),1.4) # o ponto mais baixo encosta sempre no chão
    O-=O[0]*np.array([1,0,1]); cx=O[:,[0,2]].copy(); y0=O[:,1].copy()
    if ciclo: C=np.linspace(0,1,n)[:,None]*(cx[-1]-cx[0])
    else: C=np.stack([macio(cx[:,0],suave),macio(cx[:,1],suave)],1); C-=C[0]
    if not cam: C=C*0
    L=O.copy(); L[:,[0,2]]=cx-C; dy=np.zeros(n)
    if ciclo: L[:,[0,2]]-=L[:-1][:,[0,2]].mean(0)
    if sobe=='y': dy=macio(y0,4); dy-=dy[0]; L[:,1]=y0-dy
    elif sobe: dy=np.linspace(0,1,n)*(y0[-1]-y0[0]); L[:,1]=y0-dy; L[:,1]+=T.H['pelvis'][1]*.97-L[:,1].mean()
    if alt: L[:,1]+=alt-L[:,1].mean()
    Q=np.zeros((n,len(ALVO),4))
    for i,t in enumerate(ALVO):
        p=T.pai[t]; q=quat(np.einsum('tji,tjk->tik',G[p]@(T.R[p].T@T.R[T.real[t]]),G[t]) if p else G[t]) # ossos do meio (spine_04, neck_02) ficam em descanso
        for r in range(1,n):
            if q[r]@q[r-1]<0: q[r]=-q[r]
        if ciclo: # fecha o laço no terço final
            w=ss(.62,1.,np.linspace(0,1,n))[:,None]; z=q[0] if q[0]@q[-1]>0 else -q[0]; q=q+(z-q[-1])*w; q=nz(q)
        Q[:,i]=q
    if ciclo: L=L+(L[0]-L[-1])*ss(.62,1.,np.linspace(0,1,n))[:,None]
    v=float(np.linalg.norm(C[-1])/((n-1)/FPS)); return dict(q=Q,p=L,c=np.stack([C[:,0],dy,C[:,1]],1),laco=bool(ciclo),vel=round(v,3),erro=round(float(e),3),pos=pos)
def fk(T,c):
    G={};H={}; 
    for i,t in enumerate(ALVO):
        r=mat(c['q'][:,i]); p=T.pai[t]
        if p: G[t]=G[p]@(T.R[p].T@T.R[T.real[t]])@r; H[t]=H[p]+G[p]@(T.R[p].T@(T.H[t]-T.H[p]))
        else: G[t]=r; H[t]=c['p']+c['c']
    return H
def fase(T,c): # em que ponto do laço o pé esquerdo está no alto: põe o clipe no mesmo compasso do andar
    H=fk(T,c); d=(H['foot_l'][:,1]-H['foot_r'][:,1])[:-1]; return round(float((-np.angle(np.fft.fft(d)[1])/(2*np.pi))%1.),4)
R_='rola/rm_roll_'; S_='rola/'; U='ual/animationlibrary_godot_standard__'; U2='ual/ual2_standard__'; X='__anima_layer'; BL='__baselayer'; BA='_baseanimation'
# nome: (arquivo, opções, licença) — livre = CC0/CMU, pode ir para o GitHub; fab = feito a partir de pacote do Fab
CL={
**{f'rola_{n}':(R_+a+X,dict(chao='gruda',suave=4),'fab') for n,a in(('f','front'),('fe','front_left_45'),('fd','front_right_45'),('e','left'),('d','right'),('t','back'),('te','back_left_45'),('td','back_right_45'))},
'sprint':(S_+'sprinting_forward_v1__sprinting_forward'+BA,dict(ciclo=(.5,.8),rumo='anda'),'fab'),
'morre_tiro':(S_+'he_was_hit_by_a_bullet_and_died_3_v1__as'+BA,dict(chao='tudo'),'fab'),
'morre_joelho':(S_+'kneel_down_and_dead_v1__as'+BA,dict(t0=2.0,t1=4.7,chao='tudo'),'fab'),
'morre_chao':(S_+'dying_2_v1__as'+BA,dict(chao='tudo'),'fab'),
'morre_costas':(U+'death01',dict(chao='tudo'),'livre'),
'dirige':(S_+'going_somewhere_in_vehicle_v1',dict(t0=1,t1=12,ciclo=(3,6),chao='pe',cam=False),'fab'),
'freia':('mob/01_02_002_jogging_to_stop'+BL,dict(rumo='inicio'),'fab'),
'arranca':('mob/01_02_001_start_jogging'+BL,dict(rumo='fim'),'fab'),
'vira180':('mob/01_02_003_180_turn_jogging'+BL,dict(rumo='inicio'),'fab'),
'parede':('mot/back_to_wall',dict(ciclo=(4,8),cam=False),'fab'),
'parede_e':('mot/back_to_wall',dict(ciclo=(4,8),cam=False,espelho=True),'fab'),
'porta':('mot/push_open_door',dict(t0=.3,t1=4.),'fab'),
'sobe_beira':('mot/climb_ledge',dict(t0=2.2,t1=4.6,chao='livre',sobe='y'),'fab'),
'levanta_chao':('mot/get_up_from_floor',dict(chao='tudo',rumo='fim'),'fab'),
'pega_chao':('mot/pick_up_object_floor',dict(),'fab'),
'sobe_1m':(U2+'climbup_1m_rm',dict(chao='livre',rumo='anda',sobe='y'),'livre'),
'nada_f':('cmu/cmu_126_10',dict(t0=2,t1=9.5,ciclo=(1.2,3.2),chao='livre',cam=False,rumo='cabeca',alt=.96),'livre'),
'nada_peito':('cmu/cmu_125_01',dict(t0=7,t1=26,ciclo=(1.,2.6),chao='livre',cam=False,rumo='cabeca',alt=.85),'livre'),
'boia':(U+'swim_idle_loop',dict(chao='livre',cam=False,ciclo=(3.2,3.3),alt=.60),'livre'),
'escada':('cmu/cmu_14_33',dict(t0=1.8,t1=6.4,ciclo=(1.4,3.2),chao='livre',sobe=True,cam=False),'livre'),
'espera':('idle/crowd_idle_ue5_smooth057',dict(cam=False,queixo=13,ciclo=(11,18)),'livre'),
'rola_l':(U+'roll_rm',dict(chao='gruda',suave=4),'livre'),'sprint_l':(U+'sprint_loop',dict(ciclo=(.6,.67),cam=False),'livre'),'porta_l':(U+'interact',dict(),'livre'),
'apanha':(U+'hit_chest',dict(cam=False),'livre'),'apanha_cab':(U+'hit_head',dict(cam=False),'livre'),
}
def grava(p,T):
    for lic in('livre','fab'):
        J={}; bi=b''
        for n,(a,o,l) in CL.items():
            if l!=lic: continue
            c=clip(T,a,**o); m=len(c['q']); J[n]=dict(o=len(bi),n=m,laco=c['laco'],vel=c['vel'],fase=fase(T,c) if c['laco'] else 0.,dur=round((m-1)/FPS,4)); bi+=c['q'].astype('<f4').tobytes()+c['p'].astype('<f4').tobytes()+c['c'].astype('<f4').tobytes()
            if p=='quantum': print(f"{n:13} {m:4} q  {J[n]['dur']:.2f}s  vel {c['vel']:.2f}  desloca {np.round(c['c'][-1],2)}  bacia {c['p'][:,1].min():.2f}..{c['p'][:,1].max():.2f}  fecha {c['erro']}  {l}")
        h=json.dumps(dict(ossos=ALVO,fps=FPS,clipes=J)).encode(); h+=b' '*(-len(h)%4); open(f'game/w/mov_{p}_{lic}.bin','wb').write(struct.pack('<I',len(h))+h+bi)
def folha(T,saida,quais): # confere no corpo já convertido
    from PIL import Image,ImageDraw
    W,H_,NC=128,150,12; S=Image.new('RGB',(W*NC,H_*len(quais)*1),(28,30,34)); D=ImageDraw.Draw(S)
    for r,nn in enumerate(quais):
        a,o,l=CL[nn]; c=clip(T,a,**o); H=fk(T,c); n=len(c['q']); base=c['c']
        for k in range(NC):
            i=int(round((n-1)*k/(NC-1)))
            for ax,cx in((2,W*.5),): 
                pr=lambda t:(k*W+cx+(H[t][i][ax]-base[i][ax])*62,(r+1)*H_-14-(H[t][i][1]-base[i][1]*(0 if nn=='sobe_1m' else 1))*62)
                D.line([(k*W,(r+1)*H_-14),((k+1)*W,(r+1)*H_-14)],fill=(70,74,80))
                for t in ALVO:
                    if T.pai[t]: D.line([pr(T.pai[t]),pr(t)],fill=(255,140,90) if t.endswith('_l') else (110,180,255) if t.endswith('_r') else (225,225,225),width=2)
                x,y=pr('head'); D.ellipse([x-5,y-10,x+5,y],outline=(225,225,225))
        D.text((4,r*H_+2),f'{nn} {(n-1)/30:.2f}s {c["vel"]:.2f} m/s',fill=(255,240,150))
    S.save(saida,quality=88)
if __name__=='__main__' and '-f' in sys.argv: folha(Alvo('game/a/char/quantum.glb'),sys.argv[2],sys.argv[3:]); sys.exit()
if __name__=='__main__':
    for p in sys.argv[1:] or ['quantum','jaqueta','moca','fazendeiro','elias']: grava(p,Alvo(f'game/a/char/{p}.glb'))
