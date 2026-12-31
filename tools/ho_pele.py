"""(gerado por ho_gera.py) Junta o modelo inteiro do homem (sem reduzir nada) ao esqueleto: um único campo de pesos no espaço vale para todas as camadas de roupa, então uma não fura a outra.
python -I tools/su_pele.py [-t]   lê escultor/.../sobrevivente_corpo.glb e src_assets/sobrevivente_rig.glb -> game/a/char/sobrevivente.glb; -t: também as texturas su_*"""
import sys,os,json,struct,io,numpy as np
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); sys.path.insert(0,R+'/tools'); import ho_juntas as S
C={k:np.array(v,float) for k,v in S.C0.items()}; J=S.J0
def abre(p): b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; return json.loads(b[20:20+n]),memoryview(b)[28+n:]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rj,rb=abre(R+'/src_assets/homem_rig.glb'); OS=[rj['nodes'][x]['name'] for x in rj['skins'][0]['joints']]; IX={n:i for i,n in enumerate(OS)}
FI=('index','middle','ring','pinky','thumb'); RD=dict(index=.95,middle=1.0,ring=.92,pinky=.8,thumb=1.35)
def seg(P,a,b): d=b-a; l=np.linalg.norm(d); u=(P-a)@(d/l); q=np.clip(u,0,l); return u,l,np.linalg.norm(P-a-q[:,None]*(d/l),axis=1)
def tronco(P,W,k): # coluna e pescoço por altura
    y=P[:,1]; h=ss(-3,3,y+10+.45*(P[:,2]+3)); h[y<-18]=0; nk=ss(-20.5,-15,y); c3=ss(-43,-32,y); c2=ss(-56,-45,y); c1=ss(-68,-57,y); W[:,IX['head']]+=k*h; r=k*(1-h); W[:,IX['neck_01']]+=r*nk; r=r*(1-nk); W[:,IX['spine_03']]+=r*c3; r=r*(1-c3); W[:,IX['spine_02']]+=r*c2; r=r*(1-c2); W[:,IX['spine_01']]+=r*c1; W[:,IX['pelvis']]+=r*(1-c1)
def campo(P,braco=1.,mao=True,puro=None): # puro='l'/'r': a peça é só braço e mão (os dedos ficam longe do antebraço e perdiam o peso)
    # # P em cm da receita
    n=len(P); W=np.zeros((n,len(OS)),np.float32); x,y,z=P.T; resto=np.ones(n)
    for s,sg in(('r',-1),('l',1)): # braços
        k='D' if s=='r' else 'E'; m=(x*sg>5)&(y>-92)&(y<-10) if puro is None else np.full(n,puro==s)
        if not m.any(): continue
        Q=P[m]; a,b,c=C['upperarm_'+s],C['lowerarm_'+s],C['hand_'+s]; u,l,d=seg(Q,a,b); v,l2,d2=seg(Q,b,c); perp=np.minimum(d,d2); fora=ss(9.2,5.6,perp)*ss(-4.5,3.5,u); fora=np.maximum(fora,ss(11,9,d2)*(v>4)*(Q[:,0]*sg>23)); fora*=braco
        if puro: fora=np.ones(len(Q))
        cl=ss(3,14,Q[:,0]*sg)*ss(-33,-24,Q[:,1])*.62*(1-fora)
        db=(b-a)/l; df=(c-b)/l2; bi=db+df; bi/=np.linalg.norm(bi); co=ss(-3.6,3.6,(Q-b)@bi) # cotovelo: plano que divide o ângulo
        mv=np.zeros((len(Q),len(OS)),np.float32); wr=ss(-2.6,2.2,(Q-c)@df) if mao else 0*u
        ub=ss(.10,.75,u/l); mv[:,IX['upperarm_twist_01_'+s]]=(1-co)*(1-ub); mv[:,IX['upperarm_twist_02_'+s]]=(1-co)*ub*(1-ss(.72,1.,u/l)); mv[:,IX['upperarm_'+s]]=(1-co)*ub*ss(.72,1.,u/l)
        t=v/l2; tw=ss(.18,.72,t); mv[:,IX['lowerarm_'+s]]=co*(1-wr)*(1-tw); mv[:,IX['lowerarm_twist_01_'+s]]=co*(1-wr)*tw
        if mao: # dedos: o mais perto manda, com passagem macia em cada junta
            hd=co*wr; best=np.full(len(Q),9.); wd=np.zeros((len(Q),len(OS)),np.float32)
            for f in FI:
                p=[np.array(q) for q in J['M'][k][f]]; D=[seg(Q,p[i],p[i+1]) for i in range(3)]; dm=np.minimum(np.minimum(D[0][2],D[1][2]),D[2][2])-RD[f]*.84
                d0=(p[1]-p[0])/np.linalg.norm(p[1]-p[0]); e=[ss(-1.5,1.2,(Q-p[0])@d0)]
                for i in(1,2): g=(p[i]-p[i-1])/np.linalg.norm(p[i]-p[i-1])+(p[i+1]-p[i])/np.linalg.norm(p[i+1]-p[i]); e.append(ss(-.6,.6,(Q-p[i])@(g/np.linalg.norm(g))))
                q=e[0]*ss(1.5,.35,dm); w=np.zeros_like(wd); w[:,IX[f'{f}_01_{s}']]=q*(1-e[1]); w[:,IX[f'{f}_02_{s}']]=q*e[1]*(1-e[2]); w[:,IX[f'{f}_03_{s}']]=q*e[1]*e[2]; tr=dm<best; wd[tr]=w[tr]; best=np.minimum(best,dm)
            mv+=wd*hd[:,None]; mv[:,IX['hand_'+s]]+=hd*(1-wd.sum(1))
        W[m]+=mv*fora[:,None]; W[np.nonzero(m)[0],IX['clavicle_'+s]]+=cl; resto[m]-=fora+cl
    yl=y-.30*(z+5); leg=ss(-68,-84,yl)*(y<-64); leg=np.maximum(leg,ss(-83,-89,y)); T=np.zeros((n,len(OS)),np.float32); tronco(P,T,np.ones(n)); T*=(1-leg)[:,None]
    e_=ss(-3.2,3.2,x)
    for s,q in(('l',e_),('r',1-e_)):
        a,b,c,d=(C[f'{n_}_{s}'] for n_ in('thigh','calf','foot','ball')); g1=(b-a)/np.linalg.norm(b-a); g2=(c-b)/np.linalg.norm(c-b); kn=ss(-5.5,5.5,(P-b)@((g1+g2)/np.linalg.norm(g1+g2))); an=ss(-3.5,3.5,(P-c)@g2-.5+.25*np.clip((P-c)@np.array([0,0,1.]),0,6)); g3=(d-c)*np.array([1,0,1]); g3/=np.linalg.norm(g3); ba=ss(-2.4,2.4,(P-d)@g3)*an; w=leg*q
        T[:,IX['thigh_'+s]]+=w*(1-kn); T[:,IX['calf_'+s]]+=w*kn*(1-an); T[:,IX['foot_'+s]]+=w*kn*an*(1-ba); T[:,IX['ball_'+s]]+=w*kn*an*ba
    return W+T*np.clip(resto,0,1)[:,None]
def so(n,**w): L=np.zeros((n,len(OS)),np.float32); [L.__setitem__((slice(None),IX[k]),v) for k,v in w.items()]; return L
MOCH=dict(spine_03=1.)
def pesa(nome,mat,P):
    n=len(P); c=P.mean(0); tam=np.linalg.norm(P.max(0)-P.min(0))
    if nome in('olhos','cabelo','bone','bone_fita','fecho_bone') or nome.startswith('orelha'): return so(n,head=1.)
    if nome in('coldre','coronha'): return so(n,thigh_r=1.)
    if nome.startswith('bolsas'): return so(n,pelvis=1.)
    if nome in('mochila','garrafa') or (c[2]<-17 and c[1]>-72 and nome not in('camisa','cinto','alca','almofada') and not nome.startswith(('calca','braco','luva'))): return so(n,**MOCH)
    if nome[:-1] in('braco','luva'): return campo(P,puro='r' if c[0]<0 else 'l')
    if nome=='camisa': return campo(P,mao=False)
    if c[1]>-70 and abs(c[0])<19 and (nome in('cinto','fivela','alca','almofada','peitoral','fita','vivo','trava','regulador','fecho','ponta','passador','argola')):
        W=campo(P,braco=0.,mao=False); return W if tam>4 else np.repeat(W.mean(0,keepdims=True),n,0)
    if tam<4.5: return np.repeat(campo(np.concatenate([c[None],P[::7]])).mean(0,keepdims=True),n,0)
    return campo(P)
GR={'pele':'cabeca','olho':'olho','cabelo':'cabelo'}
FITA=('cinto','coldre_t','calca_t','fita','alca','cinza','ziper','bone_t') # as fitas: uma folha só, a cor vai no ponto
METAL=('metal','latao')
TOM=dict(calca=.62,bota=.66,luva=.76,bolsas=.76,coldre=.76,bone=.72,mochila=.86,camisa=.88,manga=.88,cabeca=.92,braco=.90) # a luz do jogo é mais forte que a do estúdio
def grupo(nome,mat,c):
    if mat in FITA: return 'fita','fita'
    if mat in METAL: return 'metal','metal'
    if mat in GR or (mat==nome and mat not in('cadarco','cordao')): return GR.get(mat,mat),mat
    return 'liso','liso'
def fios(q,tol,fica=1.,larg=1.,semente=5,alto=0.): # cabelo é feito de fitas de dois pontos por anel: tira só anel que cai em cima da reta dos vizinhos; de longe, menos fios e mais largos cobrem o mesmo
    P,N,uv,cor,I,o,w,br,m,nm=q; P=P.copy(); cor=np.minimum(cor*.9,np.float32(.13)); T=I.reshape(-1,3).astype(int); n=len(P); hi=np.arange(n); np.maximum.at(hi,T.ravel(),np.repeat(T.max(1),3)); alc=np.maximum.accumulate(hi); fim=np.nonzero(alc==np.arange(n))[0]; ini=np.concatenate([[0],fim[:-1]+1]); tam=fim-ini+1; rg=np.random.default_rng(semente); vai=[]; ids=[]; tris=[]; tot=0; P=P.copy()
    for t in np.unique(tam):
        I0=ini[tam==t]; k=t//2
        if t%2 or k<2: continue
        cu=t<20; I0=I0 if cu else I0[rg.random(len(I0))<fica]; al=.0002 if cu else alto; ii=(I0[:,None]+np.arange(t)).ravel(); P[ii]+=N[ii]*np.float32(al); barba=np.full((len(ii),1),t==6); cor[ii]=np.where(barba,cor[ii]*.45+np.array([.30,.19,.14],np.float32)*.55,np.minimum(cor[ii],np.float32(.05))) if cu else cor[ii];  lg=1. if cu else larg # sobrancelha e cílio (fios curtos) ficam todos
        A=I0[:,None]+2*np.arange(k); C=(P[A]+P[A+1])/2; P[A],P[A+1]=C+(P[A]-C)*lg,C+(P[A+1]-C)*lg; falta=np.ones(len(I0),bool)
        for a in [x for x in range(k-1,0,-1)]:
            pos=np.unique(np.round(np.linspace(0,k-1,int(np.ceil((k-1)/a))+1)).astype(int)); x=np.arange(k); j=np.clip(np.searchsorted(pos,x,side='right')-1,0,len(pos)-2); f=((x-pos[j])/(pos[j+1]-pos[j]))[None,:,None]; idx=np.nonzero(falta)[0]
            if not len(idx): break
            c=C[idx]; d=np.linalg.norm(c-(c[:,pos[j]]*(1-f)+c[:,pos[j+1]]*f),axis=2).max(1); g=idx[(d<tol)|(a==1)]
            if not len(g): continue
            falta[g]=False; an=I0[g][:,None]+2*pos[None]; v=np.stack([an,an+1],2).reshape(len(g),-1); L=v.shape[1]; e=np.arange(0,L-2,2); tr=np.stack([np.stack([e,e+1,e+2],1),np.stack([e+1,e+3,e+2],1)],1).reshape(-1,3); tris.append((tr[None]+(tot+np.arange(len(g))*L)[:,None,None]).reshape(-1,3)); ids.append(v.ravel()); tot+=v.size
    v=np.concatenate(ids); return (P[v].astype(np.float32),N[v],uv[v],cor[v],np.concatenate(tris).ravel().astype(np.uint32),o[v],w[v],br[v],m,nm)
HEM=dict(D=18.6,E=18.6)
def estica(nm,P,W): # aplica o braço comprido: braço e luva inteiros, camisa na medida do peso que é do braço
    if nm[:-1]=='braco': # enche a parte fina antes do cotovelo (4,5 cm entre 5,3 e 4,8): o braço não afina quando estica
        s='r' if nm[-1]=='D' else 'l'; o,b=C['upperarm_'+s],C['lowerarm_'+s]; u,l,_=seg(P,o,b); q=P-o-u[:,None]*((b-o)/l); q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-6)
        return ((S.desloca(P,nm[-1],s)+q*(.62*np.exp(-((u/l-.86)/.15)**2))[:,None])*.01).astype(np.float32)
    if nm[:-1] in('braco','luva','manga'): return (S.desloca(P,nm[-1],'r' if nm[-1]=='D' else 'l')*.01).astype(np.float32)
    if nm!='camisa': return 0
    return sum(S.desloca(P,k,s)*W[:,[IX[x+s] for x in('upperarm_','upperarm_twist_01_','upperarm_twist_02_')]].sum(1,keepdims=True) for k,s in(('D','r'),('E','l'))).astype(np.float32)*np.float32(.01)
def manga(nm,P,N,I): # a manga é um tubo solto: segue só o braço. O corpo da camisa segue o tronco e o ombro, com a passagem alisada pela própria malha
    if nm!='camisa':
        s='r' if nm[-1]=='D' else 'l'; u,l,d=seg(P,C['upperarm_'+s],C['lowerarm_'+s]); q=u/l; ub=ss(.10,.75,q); W=np.zeros((len(P),len(OS)),np.float32); W[:,IX['upperarm_twist_01_'+s]]=1-ub; W[:,IX['upperarm_twist_02_'+s]]=ub*(1-ss(.72,1.,q)); W[:,IX['upperarm_'+s]]=ub*ss(.72,1.,q); return W
    W=campo(P,mao=False); _,g=np.unique(np.round(P*50).astype(np.int64),axis=0,return_inverse=True); g=g.ravel(); n=g.max()+1; ct=np.bincount(g,minlength=n); E=g[I.reshape(-1,3)]; E=np.concatenate([E[:,[0,1]],E[:,[1,2]],E[:,[2,0]]]); E=np.concatenate([E,E[:,::-1]]); T=np.zeros_like(W); tronco(P,T,np.ones(len(P))); f=ss(-30.,-33.5,P[:,1])[:,None]; W=W*(1-f)+T*f
    for s,sg in(('r',-1),('l',1)): # o toco do ombro acompanha o braço, para não sobrar um rolo de pano atrás da manga
        o,b=C['upperarm_'+s],C['lowerarm_'+s]; u,l,d=seg(P,o,b); lat=P[:,0]*sg-(o[0]+(b[0]-o[0])*np.clip(u/l,0,1))*sg; m=(ss(-2.5,2.,u)*ss(-3.5,-.5,lat)*(P[:,0]*sg>13)*(P[:,1]>-34))[:,None]; A=np.zeros_like(W); A[:,IX['upperarm_twist_01_'+s]]=1; W=W*(1-m)+A*m
    k=np.nonzero(W.sum(0)>0)[0]; V=np.stack([np.bincount(g,W[:,x],n)/ct for x in k],1); gr=np.maximum(np.bincount(E[:,0],minlength=n),1)
    for _ in range(70): V=.4*V+.6*np.stack([np.bincount(E[:,0],V[E[:,1],x],n)/gr for x in range(len(k))],1)
    W[:]=0; W[:,k]=V[g]; return W/W.sum(1,keepdims=True)
def corta(nm,P,I): # a pele que fica bem dentro da manga sai: erguendo o braço ela furava a camisa
    if nm[:-1]=='manga': T=I.reshape(-1,3); m=(P[T,1]>-45.9).all(1); print(nm,'lasca',int((~m).sum())); return T[m].ravel() # sobra do corpo da camisa
    if nm[:-1]!='braco': return I
    k=nm[-1]; s='r' if k=='D' else 'l'; u=seg(P,C['upperarm_'+s],C['lowerarm_'+s])[0]; T=I.reshape(-1,3); m=(u[T]>HEM[k]-5.).any(1); print(nm,'tira',int((~m).sum()),'de',len(T)); return T[m].ravel()
def main():
    j,bi=abre(R+'/escultor/sobrevivente2/rosto/homem_final.glb')
    def ac(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];r=np.frombuffer(bi,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c); return r/np.iinfo(r.dtype).max if a.get('normalized') else r
    G={}
    for no in j['nodes']:
        if 'mesh' not in no: continue
        assert not {'translation','rotation','scale','matrix'}&set(no)
        for p in j['meshes'][no['mesh']]['primitives']:
            mt=j['materials'][p['material']]; a=p['attributes']; P=ac(a['POSITION']).astype(np.float32); n=len(P); nm=no['name']; Pc=P.astype(float)*100; mn=mt['name']; W=pesa(nm,mn,Pc) if nm!='camisa' and nm[:-1]!='manga' else manga(nm,Pc,ac(a['NORMAL']),ac(p['indices']).ravel()); g,m=grupo(nm,mn,Pc.mean(0)); fator=np.array(mt['pbrMetallicRoughness'].get('baseColorFactor',[1,1,1,1])[:3],np.float32)
            uv=ac(a['TEXCOORD_0']).astype(np.float32) if 'TEXCOORD_0' in a else np.zeros((n,2),np.float32); cor=ac(a['COLOR_0'])[:,:3].astype(np.float32) if 'COLOR_0' in a else None
            if m in('fita','metal','liso'): cor=np.tile(fator*(.62 if m=='fita' else .8),(n,1))
            I=ac(p['indices']).ravel().astype(np.uint32); I=corta(nm,Pc,I); br=W[:,[i for i,o in enumerate(OS) if o.startswith(('upperarm','lowerarm','hand')) or o[:-5] in FI]].sum(1)
            o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1); w/=w.sum(1,keepdims=True); P=P+estica(nm,Pc,W); G.setdefault(g,[]).append((P*S.K*100+np.array([0,S.Y0,0],np.float32),ac(a['NORMAL']).astype(np.float32),uv,cor,I,o.astype(np.uint8),w.astype(np.float32),br.astype(np.float32),m,nm))
    # malha de medir (nunca desenhada): amostra leve do tronco vestido e da mochila, só para o jogo saber onde a roupa está
    def amostra(gs,cel):
        V=[];T=[];O=[];Wt=[];B=[];Nn=[];o=0
        for g in gs:
            for q in G[g]:
                k=np.floor(q[0]/cel).astype(np.int64); h=(k[:,0]+500)*4000000+(k[:,1]+500)*2000+(k[:,2]+500); _,pr,inv=np.unique(h,return_index=True,return_inverse=True); t=inv.ravel()[q[4]].reshape(-1,3); t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]; t=np.unique(np.sort(t,1),axis=0); V.append(q[0][pr]);Nn.append(q[1][pr]);O.append(q[5][pr]);Wt.append(q[6][pr]);B.append(q[7][pr]);T.append(t.astype(np.uint32)+o); o+=len(pr)
        V=np.concatenate(V); return [(V,np.concatenate(Nn),np.zeros((len(V),2),np.float32),None,np.concatenate(T).ravel().astype(np.uint32),np.concatenate(O),np.concatenate(Wt),np.concatenate(B),'medida','medida')]
    G['medida_t']=amostra(['camisa','mangaD','mangaE'],.014); G['medida_c']=amostra(['mochila','calcaD','calcaE','coldre','bolsasD','bolsasE'],.018); G['medida_s']=amostra(['cabeca','cabelo','camisa','mangaD','mangaE','calcaD','calcaE','mochila','bone','botaD','botaE','bracoD','bracoE','luvaD','luvaE','coldre'],.014); G['medida_m']=amostra(['bracoD','bracoE','luvaD','luvaE'],.0035)
    c_=G['cabelo'][0]; G['cabelo_a']=[fios(c_,.0011,.8,1.7,alto=.0011)]; G['cabelo_b']=[fios(c_,.0022,.5,2.6,alto=.0019)]
    rig=json.loads(json.dumps(rj)); bins=[bytes(rb)]; tam=[len(rb)]; assert tam[0]%4==0
    for no in rig['nodes']:
        if no.get('name')=='marca': no.pop('mesh'); no.pop('skin',None); no['name']='x_marca'
    pai=next(no for no in rig['nodes'] if no.get('name')=='Rig'); mk=next(i for i,no in enumerate(rig['nodes']) if no.get('name')=='x_marca'); pai['children'].remove(mk); rig['nodes'][mk]={'name':'x_marca'}; rig['meshes']=[]; rig['materials']=[]
    def poe(A,tipo,comp,alvo,**e):
        d=A.tobytes(); d+=b'\0'*(-len(d)%4); rig['bufferViews'].append(dict(buffer=0,byteOffset=tam[0],byteLength=len(d),target=alvo)); bins.append(d); tam[0]+=len(d); rig['accessors'].append(dict(bufferView=len(rig['bufferViews'])-1,componentType=comp,count=len(A),type=tipo,**e)); return len(rig['accessors'])-1
    tt=0
    for g,L in G.items():
        P=np.concatenate([q[0] for q in L]).astype('<f4'); N=np.concatenate([q[1] for q in L]); N=(N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)).astype('<f4'); off=np.cumsum([0]+[len(q[0]) for q in L]); I=np.concatenate([q[4]+o for q,o in zip(L,off)]).astype('<u4'); w=np.concatenate([q[6] for q in L]).astype('<f4'); w/=w.sum(1,keepdims=True); o=np.concatenate([q[5] for q in L]).copy(); o[w<=0]=0; br=np.concatenate([q[7] for q in L])
        at=dict(POSITION=poe(P,'VEC3',5126,34962,min=P.min(0).tolist(),max=P.max(0).tolist()),NORMAL=poe(N,'VEC3',5126,34962),TEXCOORD_0=poe(np.concatenate([q[2] for q in L]).astype('<f4'),'VEC2',5126,34962),TEXCOORD_1=poe(np.stack([br,br*0],1).astype('<f4'),'VEC2',5126,34962),JOINTS_0=poe(o,'VEC4',5121,34962),WEIGHTS_0=poe(w,'VEC4',5126,34962))
        if any(q[3] is not None for q in L): at['COLOR_0']=poe(np.concatenate([q[3] if q[3] is not None else np.ones((len(q[0]),3),np.float32) for q in L]).astype('<f4'),'VEC3',5126,34962)
        rig['materials'].append(dict(name='ho_'+g,doubleSided=True)); rig['meshes'].append(dict(name='ho_'+g,primitives=[dict(attributes=at,indices=poe(I,'SCALAR',5125,34963),material=len(rig['materials'])-1)])); rig['nodes'].append(dict(name='ho_'+g,mesh=len(rig['meshes'])-1,skin=0)); pai['children'].append(len(rig['nodes'])-1); print('ho_'+g,len(P),len(I)//3,'soma',float(w.sum(1).min())); tt+=len(I)//3
    rig['buffers']=[dict(byteLength=tam[0])]; t=json.dumps(rig,separators=(',',':')).encode(); t+=b' '*(-len(t)%4)
    with open(R+'/game/a/char/homem.glb','wb') as f: f.write(b'glTF'+struct.pack('<II',2,28+len(t)+tam[0])+struct.pack('<I',len(t))+b'JSON'+t+struct.pack('<I',tam[0])+b'BIN\0'); [f.write(x) for x in bins]
    print('OK',tt,'triângulos com as malhas de medir',round(tam[0]/1e6),'MB')
    if '-t' in sys.argv: texturas(j,bi)
def texturas(j,bi):
    from PIL import Image; from concurrent.futures import ThreadPoolExecutor; Image.MAX_IMAGE_PIXELS=None; X=R+'/game/a/tex/ho_'
    def im(t): v=j['bufferViews'][j['images'][j['textures'][t['index']]['source']]['bufferView']]; return Image.open(io.BytesIO(bi[v['byteOffset']:v['byteOffset']+v['byteLength']])).convert('RGB')
    def faz(m):
        p=m['pbrMetallicRoughness']; 
        if 'baseColorTexture' not in p: return
        a=im(p['baseColorTexture']); f=p.get('baseColorFactor',[1,1,1,1])
        if min(f[:3])<.999: q=[int(round(255*min(1,(((i/255+.055)/1.055)**2.4 if i>10 else i/3294.6)*f[k])**(1/2.2))) for k in range(3) for i in range(256)]; a=a.point(q)
        n=GR.get(m['name'],m['name'])
        if m['name'] in FITA: return
        t_=TOM.get(n.rstrip('DE'),1.); a=a.point([int(i*t_+.5) for i in range(256)]*3) if t_<1 else a
        a.save(X+n+'_a.png',compress_level=1); S_=a.size; r=p.get('roughnessFactor',1); me=p.get('metallicFactor',1)
        if 'metallicRoughnessTexture' in p: q=im(p['metallicRoughnessTexture']).resize(S_).split(); ru=q[1].point(lambda v:int(v*r)); mt=q[2].point(lambda v:int(v*me))
        else: ru=Image.new('L',S_,int(255*r)); mt=Image.new('L',S_,int(255*me))
        if 'normalTexture' in m: q=im(m['normalTexture']).resize(S_).split(); nx,ny=q[0],q[1]
        else: nx=ny=Image.new('L',S_,128)
        Image.merge('RGBA',(ru,ny,mt,nx)).save(X+n+'_n.png',compress_level=1); print('tex',n,S_)
    with ThreadPoolExecutor(5) as ex: list(ex.map(faz,j['materials']))
    fi=next(m for m in j['materials'] if m['name']=='fita'); p=fi['pbrMetallicRoughness']; im(p['baseColorTexture']).save(X+'fita_a.png'); a=im(fi['normalTexture']); nx,ny=a.split()[:2]; S_=a.size; Image.merge('RGBA',(Image.new('L',S_,int(.86*255)),ny,Image.new('L',S_,0),nx)).save(X+'fita_n.png')
    for n,r,mt in(('cabelo',.6,0),('liso',.68,0),('metal',.42,.8)): Image.new('RGB',(4,4),(255,)*3).save(X+n+'_a.png'); Image.new('RGBA',(4,4),(int(r*255),128,int(mt*255),128)).save(X+n+'_n.png')
main()
if '-t' in sys.argv: import subprocess; subprocess.run([sys.executable,'-I','tools/su_borda.py','ho_'],check=True) # sem isto o fundo preto do atlas risca as costuras
