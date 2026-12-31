"""Pegada de cada mão em cada arma: fecha dedo por dedo até a luva encostar na peça. Sai game/w/pega_<p>.json (rotação local de cada junta + ponto da palma).
python tools/pega.py [vigia] [-f folha.jpg] [arma ...]"""
import sys,os,json,struct,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from mov_clips import quat,mat,nz,al
from als_clips import quadro
F=('index','middle','ring','pinky')
def glb(arq):
    b=open(arq,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); bi=b[28+n:]
    def ac(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; dt=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]); st=v.get('byteStride',0) or dt.itemsize*c
        r=np.ndarray((a['count'],c),dt,bi,o,(st,dt.itemsize)); r=np.array(r); return r/255. if a.get('normalized') and dt=='u1' else r/65535. if a.get('normalized') and dt=='<u2' else r
    return j,ac
def no_mat(x):
    M=np.eye(4)
    if 'matrix' in x: return np.array(x['matrix']).reshape(4,4).T
    if 'rotation' in x: M[:3,:3]=mat(np.array(x['rotation']))
    if 'scale' in x: M[:3,:3]=M[:3,:3]*np.array(x['scale'])
    if 'translation' in x: M[:3,3]=x['translation']
    return M
def arma(n):
    j,ac=glb(f'game/a/arma/{n}.glb'); V=[];T=[];o=0; pai={c:i for i,x in enumerate(j['nodes']) for c in x.get('children',[])}
    for i,x in enumerate(j['nodes']):
        if 'mesh' not in x or x.get('name')=='luneta': continue
        M=no_mat(x); p=pai.get(i)
        while p is not None: M=no_mat(j['nodes'][p])@M; p=pai.get(p)
        for q in j['meshes'][x['mesh']]['primitives']: v=ac(q['attributes']['POSITION'])@M[:3,:3].T+M[:3,3]; V.append(v); T.append(ac(q['indices']).reshape(-1,3).astype(int)+o); o+=len(v)
    return np.concatenate(V),np.concatenate(T)
def pontos(V,T,passo=.0035,semente=1): # amostra a superfície: ponto e normal
    a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]; N=np.cross(b-a,c-a); A=np.linalg.norm(N,axis=1)/2; ok=A>1e-10; a,b,c,N,A=a[ok],b[ok],c[ok],N[ok],A[ok]; r=np.random.default_rng(semente); m=np.maximum(1,(A/passo**2).astype(int)); i=np.repeat(np.arange(len(A)),m); u=np.sqrt(r.random(len(i))); v=r.random(len(i)); return a[i]*(1-u)[:,None]+b[i]*(u*(1-v))[:,None]+c[i]*(u*v)[:,None],nz(N)[i]
class Mao:
    def __init__(s,p,malha):
        j,ac=glb(f'game/a/char/{p}.glb'); sk=j['skins'][0]; nm=[j['nodes'][x]['name'] for x in sk['joints']]; I=ac(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float); s.G={n:np.linalg.inv(i) for n,i in zip(nm,I)}; s.V=[];s.T=[];s.W=[];s.dono=[];o=0
        for x in j['nodes']:
            if x.get('name') not in malha or 'mesh' not in x: continue
            for q in j['meshes'][x['mesh']]['primitives']:
                a=q['attributes']; v=ac(a['POSITION']).astype(float); J=ac(a['JOINTS_0']).astype(int); W=ac(a['WEIGHTS_0']).astype(float); w=np.zeros((len(v),len(nm))); np.add.at(w,(np.arange(len(v))[:,None],J),W); s.V.append(v); s.T.append(ac(q['indices']).reshape(-1,3).astype(int)+o); s.W.append(w/w.sum(1,keepdims=True)); o+=len(v)
        s.V=np.concatenate(s.V); s.T=np.concatenate(s.T); s.W=np.concatenate(s.W); s.nm=nm; s.H={k:g[:3,3] for k,g in s.G.items()}; s.R={k:nz(g[:3,:3].T).T for k,g in s.G.items()}
    def lado(s,L): # só o que pertence a esta mão
        k=[i for i,n in enumerate(s.nm) if n.endswith('_'+L) and (n.startswith(F) or n.startswith('thumb') or n.startswith('hand'))]; w=s.W[:,k]; m=w.sum(1)>.6; ix=np.cumsum(m)-1; t=s.T[m[s.T].all(1)]; w=w[m]/w[m].sum(1,keepdims=True); return s.V[m],ix[t],w,[s.nm[i] for i in k]
def solve(M,L,palma,P,N,als,alvo_,emp=None,busca=((-.03,-.02,-.01,0,.01),(-.012,0,.012),(-.25,0,.25))): # emp: para onde a mão recua quando encosta (padrão: contra a palma)
    """palma: 4x4 (dedos,polegar,normal | ponto) em espaço da arma. devolve pose"""
    V,T,W,nm=M.lado(L); hb='hand_'+L; q=quadro(M.H,L); h=M.H[hb]; pv=h+q[:,0]*.078+q[:,2]*.022; curl=np.cross(q[:,0],q[:,2]) # descanso -> palma
    X=np.eye(4); D=palma[:3,:3]@q.T; X[:3,:3]=D; X[:3,3]=palma[:3,3]-D@pv
    perto=lambda p,n: (lambda d:np.where(d.min(1)<.05,1,0))(np.linalg.norm(p[:,None]-n[None],axis=2))
    m=np.linalg.norm(P-palma[:3,3],axis=1)<.17; P=P[m];N=N[m]
    dedos=[(f,[f'{f}_0{i}_{L}' for i in(1,2,3)]) for f in F+('thumb',)]; pai={b:(B[i-1] if i else hb) for f,B in dedos for i,b in enumerate(B)}
    rl={b:M.R[pai[b]].T@M.R[b] for f,B in dedos for b in B}; loc={b:mat(np.array(als[b])) for b in rl}
    def fk(loc): # transformações descanso->pose (em espaço da arma)
        G={hb:X@np.block([[M.R[hb],M.H[hb][:,None]],[np.zeros((1,3)),1]])}
        for f,B in dedos:
            for b in B: l=np.eye(4); l[:3,:3]=loc[b]; l[:3,3]=M.R[pai[b]].T@(M.H[b]-M.H[pai[b]]); G[b]=G[pai[b]]@l
        return G
    IB={b:np.linalg.inv(np.block([[M.R[b],M.H[b][:,None]],[np.zeros((1,3)),1]])) for b in nm}
    def pele(loc,sel):
        G=fk(loc); A=np.stack([G[b]@IB[b] for b in nm]); A=np.einsum('vb,bij->vij',W[sel],A); return np.einsum('vij,vj->vi',A[:,:3,:3],V[sel])+A[:,:3,3]
    cx=palma[:3,3]; g_=.004; n_=86; org=cx-g_*n_/2 # campo de distância numa caixa de 34 cm em volta da mão: consulta instantânea
    eix=(np.arange(n_)+.5)*g_; SD=np.full((n_,)*3,.05,'f4'); cel=np.floor((P-org)/g_).astype(int); r_=4; of=np.stack(np.meshgrid(*[np.arange(-r_,r_+1)]*3,indexing='ij'),-1).reshape(-1,3); of=of[np.linalg.norm(of,axis=1)<=r_+.5]; BD=np.full(n_**3,9.,'f4'); NN=np.zeros(n_**3,int)
    for o in of:
        c=cel+o; ok=((c>=0)&(c<n_)).all(1); k=c[ok]@np.array([n_*n_,n_,1]); d=np.linalg.norm(org+(c[ok]+.5)*g_-P[ok],axis=1).astype('f4'); i=np.nonzero(ok)[0]; od=np.argsort(-d); k,d,i=k[od],d[od],i[od]; t=np.full(n_**3,9.,'f4'); ti=np.zeros(n_**3,int); t[k]=d; ti[k]=i; m_=t<BD; BD[m_]=t[m_]; NN[m_]=ti[m_]
    ce=org+(np.stack(np.unravel_index(np.arange(n_**3),(n_,)*3),1)+.5)*g_; sg_=((ce-P[NN])*N[NN]).sum(1)<0; SD=np.where(BD<9,np.where(sg_,-BD,BD),.05).reshape(n_,n_,n_)
    def dist(p): # interpola o campo (negativo: dentro da peça)
        x=np.clip((p-org)/g_-.5,0,n_-1.001); i=x.astype(int); f=x-i; r=0.
        for a in(0,1):
            for b in(0,1):
                for c in(0,1): r=r+SD[i[:,0]+a,i[:,1]+b,i[:,2]+c]*np.abs(1-a-f[:,0])*np.abs(1-b-f[:,1])*np.abs(1-c-f[:,2])
        return r
    B0=[nm.index(b) for b in nm]; dom=W.argmax(1); r=np.random.default_rng(2)
    # palma encosta sem entrar
    sp=np.nonzero(dom==nm.index(hb))[0]; sp=r.permutation(sp)[:260]; nor=palma[:3,2] if emp is None else -nz(np.array(emp,float))
    def encosta():
        for _ in range(14):
            d=dist(pele(loc,sp)); e=np.sort(d)[:14].mean()
            if -.0028<e<.0004: break
            X[:3,3]-=nor*np.clip(-.0012-e if e<0 else -(e)+.0,-.012,.012)*1.
        return e
    cur=lambda b,a:(lambda ax:np.array(a))(0)
    DOB={} # dobra que o dedo já traz esculpida no descanso: a busca parte do dedo reto
    if TIP:
        for f,B in dedos:
            if f=='thumb': continue
            p_=[M.H[b] for b in B]+[np.array(TIP[B[2]])]; ant_=q[:,0]
            for i,b in enumerate(B): dd=p_[i+1]-p_[i]; dd=nz(dd-curl*(dd@curl)); DOB[b]=float(np.arctan2(np.cross(ant_,dd)@curl,ant_@dd)); ant_=dd
        if os.environ.get('VER'): print('DOB',L,{k:round(v,2) for k,v in DOB.items()})
    def gira(b,ang): ang=ang-DOB.get(b,0.); return gira_(b,ang)
    def gira_(b,ang): # flexão em torno do eixo de fechar, no espaço local da junta
        c=curl if b[:5]!='thumb' else nz(curl*.45-q[:,0]*(1. if L=='r' else -1.)*.6); ax=M.R[b].T@c; x,y,z=ax/np.linalg.norm(ax); K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); return np.eye(3)+np.sin(ang)*K+(1-np.cos(ang))*K@K
    info={}; ex=lambda v:(lambda n:np.eye(3) if n<1e-9 else (lambda k:np.eye(3)+np.sin(n)*k+(1-np.cos(n))*k@k)(np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]])/n))(np.linalg.norm(v))
    d_m=nz(M.H['middle_02_'+L]-M.H['middle_01_'+L])
    def ponta(b):
        if b in TIP: return np.array(TIP[b])
        return M.H[b]+nz(M.H[b]-M.H[b[:-3]+'2'+b[-2:]])*.024
    # dedos longos: procura a dobra das três juntas que mais encosta a polpa inteira na peça (todas as combinações de uma vez)
    gr=np.array([(x,y,y*k) for x in np.arange(-.05,1.56,.08) for y in np.arange(.10,1.80,.085) for k in(.35,.6,.85)]); gr=gr[gr[:,2]<1.25]; PF={}
    def rodri(b,A):
        A=A-DOB.get(b,0.)
        x,y,z=nz(M.R[b].T@curl); K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); return np.eye(3)+np.sin(A)[:,None,None]*K+(1-np.cos(A))[:,None,None]*(K@K)
    def prep(f,B):
        dv=nz(M.H[B[1]]-M.H[B[0]]); nn=q[:,2]; e=np.arctan2(np.cross(dv-nn*(dv@nn),d_m-nn*(d_m@nn))@nn,dv@d_m)*.95; base_=[M.R[pai[B[0]]].T@ex(nn*e)@M.R[B[0]],rl[B[1]],rl[B[2]]]; S=[]
        for i,b in enumerate(B):
            v=np.nonzero(dom==nm.index(b))[0]; h_=(V[v]-M.H[b])@nn; S.append((r.permutation(v[h_>np.median(h_)])[:26],r.permutation(v)[:22])) # polpa, volta toda
        L_=[hb]+B; k=[nm.index(b) for b in L_]; sel=np.concatenate([np.concatenate([a,b]) for a,b in S]); w=W[sel][:,k]; w=w/w.sum(1,keepdims=True); VB=np.stack([(V[sel]-M.H[b])@M.R[b] for b in L_],1); n=[(len(a),len(b)) for a,b in S]; PF[f]=(base_,w,VB,n)
    def tenta(f,B,G_,ant,psi=None,tip=None,viz=None): # viz: dedo vizinho já fechado, para ficarem juntos; # psi: abre para o lado; tip: ponto onde a ponta quer chegar (indicador no gatilho)
        base_,w,VB,n=PF[f]; base_=base_ if psi is None else [M.R[pai[B[0]]].T@ex(q[:,2]*psi)@M.R[pai[B[0]]]@base_[0]]+list(base_[1:]); R0=X[:3,:3]@M.R[hb]; p0=X[:3,:3]@M.H[hb]+X[:3,3]; Rk=np.repeat(R0[None],len(G_),0); pk=np.repeat(p0[None],len(G_),0); O=w[None,:,0,None]*(np.einsum('kij,vj->kvi',Rk,VB[:,0])+pk[:,None])
        for i,b in enumerate(B): pk=pk+np.einsum('kij,j->ki',Rk,M.R[pai[b]].T@(M.H[b]-M.H[pai[b]])); Rk=Rk@(base_[i]@rodri(b,G_[:,i])); O=O+w[None,:,i+1,None]*(np.einsum('kij,vj->kvi',Rk,VB[:,i+1])+pk[:,None]); p2_=pk if i==1 else p2_ if i else None
        d=dist(O.reshape(-1,3)).reshape(len(G_),-1); c=0.; o=0; t=np.einsum('kij,j->ki',Rk,M.R[B[2]].T@(ponta(B[2])-M.H[B[2]]))+pk; tenta.p=(p2_,pk,t)
        if tip is not None: return np.linalg.norm(t-tip,axis=1)+12.*np.maximum(-d-.0015,0).mean(1)+.5*np.maximum(-d-.003,0).max(1)+.004*np.abs(psi)+.0015*(G_**2).sum(1)
        for i,(a,b) in enumerate(n): po=np.sort(np.abs(d[:,o:o+a]+.0012),1)[:,:a*2//3]; c=c+po.mean(1)*(.8,1.2,1.2)[i]; o+=a+b
        c=c+7.*np.maximum(-d-.0022,0).mean(1)+30.*np.maximum(-d-.005,0).max(1)*.1
        if ant is not None: c=c+.0035*((G_-ant)**2).sum(1)
        if L=='l' and CUR: c=c+CUR*(np.maximum(.95-G_[:,1],0)**2+np.maximum(.65-G_[:,2],0)**2+.6*np.maximum(G_[:,0]-.75,0)**2) # apoio com os dedos em gancho, não espalmados
        if viz is not None:
            for x_,y_,k_ in zip((p2_,pk,t),viz,(.25,.3,.35)): l_=(y_-x_)@(X[:3,:3]@q[:,1]); c=c+k_*np.maximum(l_-GRO,0)+1.2*np.maximum(GRO*.88-l_,0)
            c=c+.002*abs(psi or 0)
        return c
    longos=[(f,B) for f,B in dedos if f not in alvo_]; [prep(f,B) for f,B in longos]
    def nota():
        e=encosta(); t=abs(e); a=None
        for f,B in longos: c=tenta(f,B,gr[::3],a); k=c.argmin(); t+=c[k]; a=gr[::3][k]
        if 'index' in alvo_: b0=(X@np.append(M.H['index_01_'+L],1))[:3]; al_=sum(np.linalg.norm(M.H[f'index_0{i+1}_{L}']-M.H[f'index_0{i}_{L}']) for i in(1,2))+.024; t+=max(np.linalg.norm(np.array(alvo_['index'])-b0)-al_*.95,0)*.8+max(al_*.55-np.linalg.norm(np.array(alvo_['index'])-b0),0)*.4
        if os.environ.get('VER'): print('  e %.4f t %.4f'%(e,t),[round(float(tenta(f,B,gr[::3],None).min()),4) for f,B in longos],al_ if 'index' in alvo_ else '',np.linalg.norm(np.array(alvo_['index'])-b0) if 'index' in alvo_ else '')
        return t
    X0=X.copy(); melhor=None; ce_=palma[:3,3]
    for ro in busca[2]:
        for sf in busca[0]:
            for sp_ in busca[1]:
                Q=ex(palma[:3,1]*ro); X[:]=X0; X[:3,:3]=Q@X0[:3,:3]; X[:3,3]=Q@(X0[:3,3]-ce_)+ce_+palma[:3,0]*sf+palma[:3,1]*sp_; t=nota()+.06*abs(sf)+.06*abs(sp_)+.004*abs(ro)
                if melhor is None or t<melhor[0]: melhor=(t,X.copy(),(round(sf,3),round(sp_,3),ro))
    X[:]=melhor[1]; info['palma']=melhor[2]; info['nota']=round(melhor[0]*1000,1)
    antes=None; vz=None; GRO=np.mean([np.linalg.norm(M.H[f'{a}_02_{L}']-M.H[f'{b}_02_{L}']) for a,b in(('middle','ring'),('ring','pinky'))])*.80 # distância entre dedos juntos
    for f,B in dedos:
        sg=[np.nonzero(dom==nm.index(b))[0][::3] for b in B]
        if f=='index' and L=='r':
            prep(f,B); tp=np.array(alvo_[f]); gi=np.array([(x,y,y*k) for x in np.arange(-.30,1.4,.09) for y in np.arange(.05,1.5,.1) for k in(.4,.8)]); mel=min(((lambda c:(c.min(),p_,gi[c.argmin()]))(tenta(f,B,gi,None,p_,tp)) for p_ in np.arange(-.40,.41,.1)),key=lambda t:t[0]); fi=mel[2]+np.stack(np.meshgrid([-.05,0,.05],[-.05,0,.05],[-.1,0,.1],indexing='ij'),-1).reshape(-1,3); mel=min(((lambda c:(c.min(),p_,fi[c.argmin()]))(tenta(f,B,fi,None,p_,tp)) for p_ in mel[1]+np.array([-.05,0,.05])),key=lambda t:t[0])
            ba=PF[f][0]; ba=[M.R[pai[B[0]]].T@ex(q[:,2]*mel[1])@M.R[pai[B[0]]]@ba[0]]+list(ba[1:])
            for b,x,y in zip(B,ba,mel[2]): loc[b]=x@gira(b,y)
            info[f]=[round(float(mel[1]),2)]+[round(float(x),2) for x in mel[2]]+[f'custo {mel[0]*100:.1f}cm']; continue
        if f in alvo_: # polegar e indicador: vão até um ponto da peça, sem entrar nela
            tp=np.array(alvo_[f]); base=[loc[b].copy() for b in B] if f=='thumb' and L=='r' else [rl[b] for b in B]; pb=np.append(np.linalg.inv(np.block([[M.R[B[2]],M.H[B[2]][:,None]],[np.zeros((1,3)),1]]))@np.append(ponta(B[2]),1),[])
            def poe(x): loc[B[0]]=base[0]@ex(x[:3]); loc[B[1]]=base[1]@gira(B[1],x[3]); loc[B[2]]=base[2]@gira(B[2],x[4])
            def custo(x):
                poe(x); t=(fk(loc)[B[2]]@pb)[:3]; d=dist(pele(loc,np.concatenate(sg))); pe=np.maximum(-d-.0005,0); fo=np.maximum(np.abs(x)-np.array([.8,.6,.8,.8,.7]),0).sum()+max(-x[3]-.05,0)*2+max(-x[4]-.05,0)*2
                o_=np.cumsum([0]+[len(x) for x in sg]); ct=sum(np.sort(np.abs(d[a_:b_]+.0008))[:max(4,(b_-a_)//4)].mean() for a_,b_ in zip(o_[:-1],o_[1:]))
                return ct*32+((t-tp)**2).sum()*500+(pe**2).sum()*4e4+(x@x)*.03+fo*12.
            def desce(x,g,gm):
                c=custo(x)
                while g>gm:
                    m_=False
                    for i in range(5):
                        for z in(g,-g):
                            y=x.copy(); y[i]+=z; k=custo(y)
                            if k<c-1e-6: x,c,m_=y,k,True
                    if not m_: g*=.5
                return c,x
            ini=[np.array([0,0,0,.15,.1])]+[np.append(r.uniform(-.8,.8,3),r.uniform(0,.6,2)) for _ in range(70)]; ini=sorted(ini,key=custo)[:8]; x=min((desce(i,.3,.06) for i in ini),key=lambda t:t[0])[1]; x=desce(x,.06,.012)[1]
            poe(x); t=(fk(loc)[B[2]]@pb)[:3]; info[f]=[round(float(v),2) for v in x]+[f'erro {np.linalg.norm(t-tp)*100:.1f}cm']; continue
        ps=(0.,) if vz is None else np.arange(-PSI,PSI+.01,.08); mel=min(((lambda c:(c.min(),p_,gr[c.argmin()]))(tenta(f,B,gr,antes,p_,None,vz)) for p_ in ps),key=lambda t:t[0]); fi=mel[2]+np.stack(np.meshgrid([-.04,0,.04],[-.04,0,.04],[-.12,-.06,0,.06],indexing='ij'),-1).reshape(-1,3); c=tenta(f,B,fi,antes,mel[1],None,vz); k=c.argmin(); a=fi[k]; vz=[x[k] for x in tenta.p]
        ba=PF[f][0]; ba=[M.R[pai[B[0]]].T@ex(q[:,2]*mel[1])@M.R[pai[B[0]]]@ba[0]]+list(ba[1:])
        for b,x,y in zip(B,ba,a): loc[b]=x@gira(b,y)
        info[f]=[round(float(mel[1]),2)]+[round(float(x),2) for x in a]; antes=a
    G=fk(loc); allv=pele(loc,np.arange(len(V))); d=dist(allv[r.permutation(len(V))[:900]]); return dict(loc={b:quat(loc[b]).round(5).tolist() for b in loc},mao=[(G[hb][:3,3]).round(5).tolist(),quat(G[hb][:3,:3]).round(5).tolist()],info=info,fundo=round(float(-d.min()*1000),1),dentro=round(float((d<-.002).mean()),3)),allv,T
def base(f,p,o,normal_r): # dedos, polegar -> matriz (normal da palma com a mesma conta do jogo)
    f=nz(np.array(f,float)); p=np.array(p,float); p=nz(p-f*(p@f)); n=np.cross(p,f) if normal_r else np.cross(f,p); M=np.eye(4); M[:3,:3]=np.stack([f,p,n],1); M[:3,3]=o; return M
def desenha(L,vista,c,esc,W=460,H=400): # pintor: [(V,T,cor)]
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(W,H),(52,56,62)); D=ImageDraw.Draw(im); f=nz(np.array(vista,float)); r=nz(np.cross(f,[0,1,0])) if abs(f[1])<.95 else np.array([1.,0,0]); u=np.cross(r,f); K=[]
    for V,T,cor in L:
        P=V-c; x=P@r*esc+W/2; y=H/2-P@u*esc; z=P@f; a=T; N=nz(np.cross(V[a[:,1]]-V[a[:,0]],V[a[:,2]]-V[a[:,0]])); fr=(N@f)<0; a=a[fr]; N=N[fr]; s=np.clip(.35+.65*(N@nz(-f+u*.7-r*.35)),.12,1); ce=(x[a].mean(1)>-20)&(x[a].mean(1)<W+20)&(y[a].mean(1)>-20)&(y[a].mean(1)<H+20)
        for t,k,q in zip(a[ce],s[ce],z[a[ce]].mean(1)): K.append((q,[(x[i],y[i]) for i in t],tuple(int(v*k) for v in cor)))
    K.sort(key=lambda t:-t[0])
    for _,p,cor in K: D.polygon(p,fill=cor)
    return im
TIP={} # ponta de cada dedo, quando a receita do modelo a conhece
CUR=float(os.environ.get('CUR','0')); PSI=float(os.environ.get('PSI','.32')) # abertura máxima entre os dedos
A={ # arma: mão direita (dedos, polegar, ponto da palma), mão esquerda; ponto da peça onde vão a ponta do indicador e a do polegar
'ak':dict(d=([-.10,-.05,-.99],[.10,.97,-.10],[.020,-.056,.060]),md=[.9,-.3,.3],e=([.76,.22,-.61],[-.62,.05,-.78],[-.000,.000,-.285]),bd=((-.02,-.01,0,.01),(-.012,0,.012),(-.12,0,.12)),ad=dict(index=[.004,-.012,-.006],thumb=[-.020,-.030,.018]),ae=dict(thumb=[-.032,.018,-.350])),
'mosin':dict(d=([-.22,-.45,-.87],[.18,.87,-.50],[.024,.004,.056]),bd=((-.01,0,.01),(0,.012,.024),(-.2,0,.2)),e=([.76,.22,-.61],[-.62,.05,-.78],[-.000,.010,-.235]),ad=dict(index=[.004,.002,-.008],thumb=[-.020,.034,.022]),ae=dict(thumb=[-.030,.028,-.300])),
'revolver':dict(d=([.36,-.12,-.92],[.10,.98,-.10],[.018,-.018,.050]),md=[.2,0,.98],e=([.55,-.40,-.73],[-.25,.72,-.62],[-.030,-.036,.010]),ad=dict(index=[.004,.004,-.006],thumb=[-.024,.012,-.004]),ae=dict(thumb=[-.026,.014,-.060]))}
if 'quantum' in sys.argv: # dedos longos: palma mais para a esquerda da madeira, para darem a volta, e menos abertos
    PSI=.16; A['mosin']['e']=([.85,.15,-.50],[-.50,.05,-.86],[-.026,.000,-.235]); A['mosin']['cur']=.02; A['ak']['e']=([.76,.22,-.61],[-.62,.05,-.78],[-.022,.000,-.285])
if 'sobrevivente' in sys.argv: # mão menor: palma mais alta no punho e mais perto da peça
    A['ak']['d']=([-.10,-.05,-.99],[.10,.97,-.10],[.014,-.034,.052]); A['revolver']['d']=([.36,-.12,-.92],[.10,.98,-.10],[.012,-.012,.040])
if 'homem' in sys.argv: # palma atrás do cabo, para o polegar dar a volta pelo outro lado
    A['ak']['d']=([.42,-.05,-.90],[.10,.97,-.10],[.010,-.046,.062]); A['revolver']['d']=([.58,-.12,-.80],[.10,.98,-.10],[.006,-.014,.058])
if os.environ.get('PEGA'): [A[k].update(v) for k,v in eval(os.environ['PEGA']).items()] # teste de variante
if __name__=='__main__':
    a=sys.argv[1:]; fol=None
    if '-f' in a: i=a.index('-f'); fol=a[i+1]; del a[i:i+2]
    p=next((x for x in a if x not in A),'vigia'); quais=[x for x in a if x in A] or list(A); M=Mao(p,('vig_luva',) if p=='vigia' else ('corpo','moca_pele','su_medida_m','ho_medida_m'))
    if p=='sobrevivente': import su_juntas as SJ; TIP.update({f'{f}_03_{s_}':SJ.m(v[3]) for k_,s_ in(('D','r'),('E','l')) for f,v in SJ.J['M'][k_].items()})
    if p=='homem': import ho_juntas as HJ; TIP.update({f'{f}_03_{s_}':HJ.m(v[3]) for k_,s_ in(('D','r'),('E','l')) for f,v in HJ.J['M'][k_].items()})
    h=open(f'game/w/als_{p}.bin','rb').read(); n=struct.unpack('<I',h[:4])[0]; J=json.loads(h[4:4+n]); no=len(J['ossos']); saida=os.environ.get('SAI') or f'game/w/pega_{p}.json'; R=json.load(open(saida)) if os.path.exists(saida) else {}
    def pose(c,q): d=J['clipes'][c]; x=np.frombuffer(h,'<f4',no*4,4+n+d['o']+q*no*16).reshape(no,4); return {o:x[i] for i,o in enumerate(J['ossos'])}
    LI=[]
    for w in quais:
        CUR=A[w].get('cur',float(os.environ.get('CUR','0'))); V,T=arma(w); P,N=pontos(V,T); als=pose('props_pistol_1h_poses' if w=='revolver' else 'props_m4a1_poses',4); rd,vd,td=solve(M,'r',base(*A[w]['d'],True),P,N,als,A[w]['ad'],A[w].get('md'),**({'busca':A[w]['bd']} if 'bd' in A[w] else {})); P2,N2=P,N
        if w=='revolver': a_,b_=pontos(vd,td); P2=np.concatenate([P,a_]); N2=np.concatenate([N,b_])
        re_,ve,te=solve(M,'l',base(*A[w]['e'],False),P2,N2,als,A[w]['ae'],A[w].get('me')); R[w]=dict(r=rd,l=re_); print(w,'D',rd['info'],rd['fundo'],rd['dentro'],'| E',re_['info'],re_['fundo'],re_['dentro'])
        if fol:
            for c,v,t in(((np.array(A[w]['d'][2])),vd,td),(np.array(A[w]['e'][2]),ve,te)): LI.append([desenha([(V,T,(150,150,158)),(vd,td,(222,160,120)),(ve,te,(120,170,225))],vi,c,1500) for vi in((1,-.15,-.05),(-1,-.15,-.05),(0,-.25,-1),(.05,.95,-.2))])
    json.dump(R,open(saida,'w'))
    if fol:
        from PIL import Image
        S=Image.new('RGB',(460*4,400*len(LI))); [S.paste(m,(460*i,400*k)) for k,l in enumerate(LI) for i,m in enumerate(l)]; S.save(fol,quality=90)
