# escreve tools/ho_pele.py e game/ferr/ho_jogo.gd a partir dos da sobrevivente (mesma conta, medidas e nomes dele)
import re,io
s=open('tools/su_pele.py',encoding='utf-8').read()
def t(a,b,n=1):
    global s
    assert s.count(a)==n,(a,s.count(a)); s=s.replace(a,b)
i=s.index('def tronco(P,W,k):'); j=s.index('def campo(P,braco')
s=s[:i]+"""def tronco(P,W,k): # coluna e pescoço por altura
    y=P[:,1]; h=ss(-3,3,y+10+.45*(P[:,2]+3)); h[y<-18]=0; nk=ss(-20.5,-15,y); c3=ss(-43,-32,y); c2=ss(-56,-45,y); c1=ss(-68,-57,y); W[:,IX['head']]+=k*h; r=k*(1-h); W[:,IX['neck_01']]+=r*nk; r=r*(1-nk); W[:,IX['spine_03']]+=r*c3; r=r*(1-c3); W[:,IX['spine_02']]+=r*c2; r=r*(1-c2); W[:,IX['spine_01']]+=r*c1; W[:,IX['pelvis']]+=r*(1-c1)
"""+s[j:]
t("m=(x*sg>4)&(y>-82)&(y<-10)","m=(x*sg>5)&(y>-92)&(y<-10)")
t("fora=np.maximum(fora,ss(10.5,8.5,d2)*(v>4)*(Q[:,0]*sg>18))","fora=np.maximum(fora,ss(11,9,d2)*(v>4)*(Q[:,0]*sg>23))")
t("cl=ss(3,12.5,Q[:,0]*sg)*ss(-31,-23,Q[:,1])","cl=ss(3,14,Q[:,0]*sg)*ss(-33,-24,Q[:,1])")
t("yl=y-.30*(z+5); leg=ss(-62.5,-77.5,yl)*(y<-58); leg=np.maximum(leg,ss(-77,-82,y))","yl=y-.30*(z+5); leg=ss(-68,-84,yl)*(y<-64); leg=np.maximum(leg,ss(-83,-89,y))")
t("e_=ss(-3.2,3.2,x-np.interp(-y,[70,97,138],[0,1.7,3.]))","e_=ss(-3.2,3.2,x)")
i=s.index("MOCH=dict(spine_03=1.)"); j=s.index("def fios(")
s=s[:i]+"""MOCH=dict(spine_03=1.)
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
"""+s[j:]
t("R+'/escultor/sobrevivente/entrega/sobrevivente_corpo.glb'","R+'/escultor/sobrevivente2/rosto/homem_final.glb'")
t("W=pesa(nm,mt['name'],Pc); g,m=grupo(nm,mt['name'],Pc.mean(0))","mn=mt['name']; W=pesa(nm,mn,Pc); g,m=grupo(nm,mn,Pc.mean(0)); fator=np.array(mt['pbrMetallicRoughness'].get('baseColorFactor',[1,1,1,1])[:3],np.float32)")
t("            if m in('metal','escuro','aco'): uv=np.tile(np.array([[dict(metal=.17,escuro=.5,aco=.83)[m],.5]],np.float32),(n,1)) # três tons numa textura só\n","            if m in('fita','metal','liso'): cor=np.tile(fator*(.62 if m=='fita' else .8),(n,1))\n")
s=s.replace("(P*S.K*100+","(P*S.K*100+")
t("G['medida_t']=amostra(['jaquetaE','jaquetaD','camisa','regata'],.014); G['medida_c']=amostra(['mochila','rolo','calcaD','calcaE','coldre'],.018); G['medida_s']=amostra(['cabeca','cabelo','jaquetaE','jaquetaD','calcaD','calcaE','capuz','mochila','rolo','cantil','botaD','botaE','bracoD','bracoE','luvaD','luvaE','bracadeira','joelheiras','coldre'],.014)","G['medida_t']=amostra(['camisa','mangaD','mangaE'],.014); G['medida_c']=amostra(['mochila','calcaD','calcaE','coldre','bolsasD','bolsasE'],.018); G['medida_s']=amostra(['cabeca','cabelo','camisa','mangaD','mangaE','calcaD','calcaE','mochila','bone','botaD','botaE','bracoD','bracoE','luvaD','luvaE','coldre'],.014)")
t("name='su_'+g,doubleSided=True","name='ho_'+g,doubleSided=True"); t("name='su_'+g,primitives","name='ho_'+g,primitives"); t("name='su_'+g,mesh=","name='ho_'+g,mesh="); t("print('su_'+g,","print('ho_'+g,")
t("R+'/game/a/char/sobrevivente.glb'","R+'/game/a/char/homem.glb'"); t("R+'/src_assets/sobrevivente_rig.glb'","R+'/src_assets/homem_rig.glb'")
t("I=ac(p['indices']).ravel().astype(np.uint32);","I=ac(p['indices']).ravel().astype(np.uint32); I=corta(nm,Pc,I);")
t("def main():\n","HEM=dict(D=18.6,E=18.6)\ndef corta(nm,P,I): # a pele que fica bem dentro da manga sai: erguendo o braço ela furava a camisa\n    if nm[:-1]=='manga': T=I.reshape(-1,3); m=(P[T,1]>-45.9).all(1); print(nm,'lasca',int((~m).sum())); return T[m].ravel() # sobra do corpo da camisa\n    if nm[:-1]!='braco': return I\n    k=nm[-1]; s='r' if k=='D' else 'l'; u=seg(P,C['upperarm_'+s],C['lowerarm_'+s])[0]; T=I.reshape(-1,3); m=(u[T]>HEM[k]-5.).any(1); print(nm,'tira',int((~m).sum()),'de',len(T)); return T[m].ravel()\ndef main():\n")
t("W=pesa(nm,mn,Pc);","W=pesa(nm,mn,Pc) if nm!='camisa' and nm[:-1]!='manga' else manga(nm,Pc,ac(a['NORMAL']),ac(p['indices']).ravel());")
t("HEM=dict(D=18.6,E=18.6)\n","""HEM=dict(D=18.6,E=18.6)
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
""")
t("P,N,uv,cor,I,o,w,br,m,nm=q; T=I","P,N,uv,cor,I,o,w,br,m,nm=q; P=P.copy(); cor=np.minimum(cor*.9,np.float32(.13)); T=I")
t("lg=1. if cu else larg","al=.0002 if cu else alto; ii=(I0[:,None]+np.arange(t)).ravel(); P[ii]+=N[ii]*np.float32(al); barba=np.full((len(ii),1),t==6); cor[ii]=np.where(barba,cor[ii]*.45+np.array([.30,.19,.14],np.float32)*.55,np.minimum(cor[ii],np.float32(.05))) if cu else cor[ii];  lg=1. if cu else larg")
t("G.setdefault(g,[]).append((P*S.K*100+","P=P+estica(nm,Pc,W); G.setdefault(g,[]).append((P*S.K*100+")
t("def fios(q,tol,fica=1.,larg=1.,semente=5):","def fios(q,tol,fica=1.,larg=1.,semente=5,alto=0.):")
t("fios(c_,.0011,.55,1.7)","fios(c_,.0011,.8,1.7,alto=.0011)"); t("fios(c_,.0022,.38,2.3)","fios(c_,.0022,.5,2.6,alto=.0019)")
t("C={k:np.array(v,float) for k,v in S.C.items()}; J=S.J","C={k:np.array(v,float) for k,v in S.C0.items()}; J=S.J0")
t("import su_juntas as S","import ho_juntas as S"); t("X=R+'/game/a/tex/su_'","X=R+'/game/a/tex/ho_'")
i=s.index("    s=lambda c:tuple(int(round(255*v**(1/2.2)))"); j=s.index("\nmain()",i)
s=s[:i]+"""    fi=next(m for m in j['materials'] if m['name']=='fita'); p=fi['pbrMetallicRoughness']; im(p['baseColorTexture']).save(X+'fita_a.png'); a=im(fi['normalTexture']); nx,ny=a.split()[:2]; S_=a.size; Image.merge('RGBA',(Image.new('L',S_,int(.86*255)),ny,Image.new('L',S_,0),nx)).save(X+'fita_n.png')
    for n,r,mt in(('cabelo',.6,0),('liso',.68,0),('metal',.42,.8)): Image.new('RGB',(4,4),(255,)*3).save(X+n+'_a.png'); Image.new('RGBA',(4,4),(int(r*255),128,int(mt*255),128)).save(X+n+'_n.png')"""+s[j:]
t("n=GR.get(m['name'],m['name']); a.save","n=GR.get(m['name'],m['name'])\n        if m['name'] in FITA: return\n        t_=TOM.get(n.rstrip('DE'),1.); a=a.point([int(i*t_+.5) for i in range(256)]*3) if t_<1 else a\n        a.save")
t("[sys.executable,'-I','tools/su_borda.py']","[sys.executable,'-I','tools/su_borda.py','ho_']")
s=s.replace('"""Junta o modelo inteiro da sobrevivente','"""(gerado por ho_gera.py) Junta o modelo inteiro do homem',1)
open('tools/ho_pele.py','w',encoding='utf-8').write(s)
g=open('game/ferr/su_jogo.gd',encoding='utf-8').read()
i=g.index('const ERRO:='); j=g.index('func _init():')
g=g[:i]+'''const ERRO:={"ho_cabeca":.0007,"ho_olho":.0005,"ho_bracoD":.0009,"ho_bracoE":.0009,"ho_luvaD":.0009,"ho_luvaE":.0009,"ho_bone":.0012,"ho_camisa":.0018,"ho_mangaD":.0012,"ho_mangaE":.0012,"ho_coldre":.0018,"ho_fita":.0018,"ho_liso":.0012,"ho_metal":.0007}
const BASE:=.0022
const LONGE:={"ho_cabeca":.0015,"ho_olho":.0007,"ho_metal":.0017,"ho_fita":.0045,"ho_mochila":.0040,"ho_liso":.0030}
'''+g[j:]
g=g.replace('sobrevivente_jogo.scn','homem_jogo.scn').replace('sobrevivente.glb','homem.glb').replace('"su_','"ho_').replace('n=="ho_cabelo"','n=="ho_cabelo"')
g=g.replace('if n.begins_with("ho_jaqueta")','if n.begins_with("ho_jaqueta")').replace('Sobrevivente inteira','(gerado por tools/ho_gera.py) Homem inteiro')
open('game/ferr/ho_jogo.gd','w',encoding='utf-8').write(g)
