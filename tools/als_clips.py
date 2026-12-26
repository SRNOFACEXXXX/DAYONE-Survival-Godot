"""Clipes do ALS V4 -> game/w/als_<p>.bin (corpo + dedos, locais aos ossos do personagem). Licença Fab: NÃO vai para o GitHub.
python tools/als_clips.py [personagem ...]"""
import sys,os,json,struct,glob,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import mov_clips as M
from mov_clips import nz,al,quat,Cg,ALVO,CH
DD=[f'{f}_0{i}_{s}' for s in 'lr' for f in('index','middle','ring','pinky','thumb') for i in(1,2,3)]; TODOS=ALVO+DD; N='src_assets/dl/anim/npz/als/'; FPS=30
FORA=('bow','barrel','_box','handstied','feminine','injured','nocurves','flail','sprint_f_impulse','additive')
def quadro(H,s,k='hand_'): # dedos, lado do polegar, normal (mesma conta do corpo.gd)
    f=nz(H['middle_01_'+s]-H['hand_'+s]); a=H['index_01_'+s]-H['pinky_01_'+s]; a=nz(a-f*(a@f)); n=np.cross(a,f) if s=='r' else np.cross(f,a); return np.stack([f,a,n],1)
class Pers(M.Alvo):
    def __init__(s,arq):
        super().__init__(arq)
        for d in DD: p=d[:-4]+f'0{int(d[-3])-1}'+d[-2:] if d[-3]!='1' else 'hand'+d[-2:]; s.pai[d]=p; s.real[d]=p
def carrega(n):
    z=np.load(N+n+'.npz'); B=[str(b) for b in z['B']]; ix={b:i for i,b in enumerate(B)}; P=z['P'].astype(float)@Cg.T; RP=z['RP'].astype(float)@Cg.T
    R=np.einsum('ij,tkjl,lm->tkim',Cg,z['R'].astype(float),Cg.T); R0=np.einsum('ij,kjl,lm->kim',Cg,z['RR'].astype(float),Cg.T); D=np.einsum('tkij,klj->tkil',R,R0)
    f=D[:,ix['root']]@np.array([0,0,1.]); yaw=np.unwrap(np.arctan2(f[:,0],f[:,2])) # giro da raiz (clipes de girar no lugar)
    c,s=np.cos(-yaw),np.sin(-yaw); o=c*0; Y=np.stack([c,o,s,o,o+1,o,-s,o,c],-1).reshape(-1,3,3); P=np.einsum('tij,tkj->tki',Y,P); D=np.einsum('tij,tkjl->tkil',Y,D); return ix,P,RP,D,yaw
def alinha(T,ix,RP):
    HS={k:RP[ix[k]] for k in TODOS}; A={}
    for t in ALVO:
        b0,s_=t[:-2],t[-2:]
        if b0 in CH: A[t]=al(T.H[CH[b0]+s_]-T.H[t],HS[CH[b0]+s_]-HS[t])
        elif b0=='hand': A[t]=quadro(HS,s_[1])@quadro(T.H,s_[1]).T
        else: A[t]=np.eye(3)
    for t in DD:
        h=A['hand'+t[-2:]]; prox=t[:-3]+str(int(t[-3])+1)+t[-2:]
        if t[-3]=='3': A[t]=A[t[:-3]+'2'+t[-2:]]
        else: A[t]=al(h@(T.H[prox]-T.H[t]),HS[prox]-HS[t])@h
    return A
def clip(T,n):
    ix,P,RP,D,yaw=carrega(n); A=alinha(T,ix,RP); k=T.perna/(np.linalg.norm(RP[ix['calf_l']]-RP[ix['thigh_l']])+np.linalg.norm(RP[ix['foot_l']]-RP[ix['calf_l']]))
    G={t:D[:,ix[t]]@(A[t]@T.R[t]) for t in TODOS}; O=P[:,ix['pelvis']]*k; O[:,1]+=T.H['pelvis'][1]-RP[ix['pelvis'],1]*k; Q=np.zeros((len(P),len(TODOS),4)) # altura do quadril medida a partir do descanso de cada um
    for i,t in enumerate(TODOS):
        p=T.pai[t]; q=quat(np.einsum('tji,tjk->tik',G[p]@(T.R[p].T@T.R[T.real[t]]) if T.real[t] in T.R else G[p],G[t]) if p else G[t])
        for r in range(1,len(q)):
            if q[r]@q[r-1]<0: q[r]=-q[r]
        Q[:,i]=q
    return dict(q=Q,p=O,yaw=yaw,G=G,k=k)
def fk(T,c):
    H={}
    for t in TODOS: p=T.pai[t]; H[t]=H[p]+np.einsum('tij,j->ti',c['G'][p],T.R[p].T@(T.H[t]-T.H[p])) if p else c['p']
    return H
def veloc(T,H,n): # velocidade do pé de apoio: quanto o chão anda para trás
    V=[]
    for s in 'lr':
        b=H['ball_'+s]; v=np.diff(b,axis=0)*FPS; y=b[:-1,1]; m=y<=np.percentile(y,30); V+=list(v[m][:,[0,2]])
    v=np.median(np.array(V),0); return [round(float(-v[0]),3),round(float(-v[1]),3)]
def grava(p):
    T=Pers(f'game/a/char/{p}.glb'); J={}; bi=b''; E={}
    for f in sorted(glob.glob(N+'als_*.npz')):
        n=os.path.basename(f)[4:-4]
        if any(x in n for x in FORA): continue
        c=clip(T,'als_'+n); H=fk(T,c); m=len(c['q']); v=veloc(T,H,n) if m>10 and any(x in n for x in('walk_','run_','sprint')) else [0,0]
        pe=np.min([H[x+s][:,1]-T.H[x+s][1] for x in('foot_','ball_') for s in 'lr'],0); d=H['foot_l'][:,1]-H['foot_r'][:,1]; fase=round(float((-np.angle(np.fft.fft(d[:-1])[1])/(2*np.pi))%1.),4) if m>10 else 0.
        J[n]=dict(o=len(bi),n=m,vel=v,fase=fase,dur=round((m-1)/FPS,4),pe=round(float(pe.min()),3)); bi+=c['q'].astype('<f4').tobytes()+c['p'].astype('<f4').tobytes()+c['yaw'].astype('<f4').tobytes(); E[n]=(c,H)
        if '-v' in sys.argv: print(f"{n:34}{m:4} vel {v} fase {fase} pé {pe.min():.3f}..{pe.max():.3f} quadril {c['p'][:,1].min():.2f} yaw {np.degrees(c['yaw'][-1]):.0f}")
    peg={}
    for nome,n,q in(('longa','props_m4a1_poses',4),('curta','props_pistol_1h_poses',4),('longa_pronta','props_m4a1_poses',2),('longa_calma','props_m4a1_poses',0),('curta_calma','props_pistol_1h_poses',0)):
        c,H=E[n]; h={k:v[q] for k,v in H.items()}; r={}
        for s in 'rl': F=quadro(h,s); r[s]=dict(dedos=F[:,0].round(3).tolist(),polegar=F[:,1].round(3).tolist(),palma=(h['hand_'+s]+F[:,0]*.078+F[:,2]*.022).round(3).tolist())
        r['l_r']=(np.array(r['l']['palma'])-np.array(r['r']['palma'])).round(3).tolist(); peg[nome]=r
    h=json.dumps(dict(ossos=TODOS,fps=FPS,clipes=J,pega=peg)).encode(); h+=b' '*(-len(h)%4); open(f'game/w/als_{p}.bin','wb').write(struct.pack('<I',len(h))+h+bi); print(p,len(J),'clipes',round(len(bi)/2**20,1),'MB'); [print(k,v) for k,v in peg.items()]
if __name__=='__main__': [grava(p) for p in ([a for a in sys.argv[1:] if a[0]!='-'] or ['vigia'])]
