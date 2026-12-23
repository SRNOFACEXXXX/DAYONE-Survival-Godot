"""Depois do troca.py: assenta cada construção num patamar ligado à calçada, alisa os barrancos em volta e reencosta objetos e árvores no chão novo.
Muda game/w/height.bin, src_assets/delta.npy, world.json e town.json. Refazer sempre a partir do troca.py (ele restaura o terreno sem patamar)."""
import json,math,sys,numpy as np
sys.path.insert(0,'tools')
P_='game/w/world.json'; W=json.load(open(P_)); T=json.load(open('game/w/town.json')); M=json.load(open('game/a/props.json')); Y0=json.load(open('tools/nivel.json')); AUT=json.load(open('src_assets/troca.json'))[1]
if W.get('patamar'): sys.exit('já tem patamar: rode troca.py antes')
n=W['n']; HS=W['size']/2; q=W['size']/(n-1); H0=np.fromfile('src_assets/ruas_height.bin','<f4').reshape(n,n).astype(float); H=H0.copy(); g=np.linspace(-HS,HS,n); X,Z=np.meshgrid(g,g)
def h(A,x,z):
    x,z=np.asarray(x,float),np.asarray(z,float); u,v=(x+HS)/q,(z+HS)/q; i,j=np.clip(u.astype(int),0,n-2),np.clip(v.astype(int),0,n-2); a,b=u-i,v-j; return (A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b
RD=[(nm,w,np.array(p,float)) for nm,w,p in W['roads']]; A_=np.concatenate([p[:-1] for _,_,p in RD]); B_=np.concatenate([p[1:] for _,_,p in RD]); LW=np.concatenate([np.full(len(p)-1,w/2+(3.2 if nm in W['walk'] else .9)) for nm,w,p in RD]); VIA=np.concatenate([np.full(len(p)-1,nm not in('pista','taxi','taxi2','patio')) for nm,w,p in RD])
core=np.zeros((n,n),bool)
for a,b,l in zip(A_,B_,LW):
    lo=((np.minimum(a,b)-l-q+HS)/q).astype(int).clip(0,n-1); hi=((np.maximum(a,b)+l+q+HS)/q).astype(int).clip(0,n-1)+1; J=np.s_[lo[1]:hi[1],lo[0]:hi[0]]; e=b-a; t=np.clip(((X[J]-a[0])*e[0]+(Z[J]-a[1])*e[1])/max(e@e,1e-6),0,1); core[J]|=np.hypot(X[J]-a[0]-e[0]*t,Z[J]-a[1]-e[1]*t)<l
def rua(x,z):
    e=B_-A_; k=np.array([x,z]); t=np.clip(((k-A_)*e).sum(1)/np.maximum((e**2).sum(1),1e-6),0,1); c=A_+e*t[:,None]; d=np.hypot(*(k-c).T); m=np.where(VIA,d-LW,1e9); i=m.argmin(); s=max(m[i],0); return s,c[i]+(k-c[i])/max(d[i],1e-6)*min(LW[i]-1.6,d[i])
C=[p for p in W['props'] if p[0][:2]=='c_']; MENOR=('c_galpao','c_garagem','c_torre'); fixo=np.zeros((n,n),bool); alvo=np.zeros((n,n)); perto=np.zeros((n,n),bool)
trava=core.copy()
for x,z,w,d,a in AUT: c,s=math.cos(a),math.sin(a); dx,dz=X-x,Z-z; trava|=(abs(dx*c-dz*s)<w/2+3)&(abs(dx*s+dz*c)<d/2+3)
def caixa(p,mg):
    w,d=M[p[0]]['d'][0]*p[5],M[p[0]]['d'][2]*p[5]; r=math.hypot(w,d)/2+mg+2; i,j=int((p[1]+HS)/q),int((p[3]+HS)/q); k=int(r/q)+1; J=np.s_[max(j-k,0):j+k+1,max(i-k,0):i+k+1]; dx,dz=X[J]-p[1],Z[J]-p[3]; c,s=math.cos(p[4]),math.sin(p[4]); u,v=dx*c-dz*s,dx*s+dz*c; return J,u,v,w,d
def nivel(p):
    J,u,v,w,d=caixa(p,0); m=(abs(u)<w/2+.5)&(abs(v)<d/2+.5); med=float(np.median(H[J][m])) if m.any() else float(h(H,p[1],p[3])); c,s=math.cos(p[4]),math.sin(p[4]); b=d/2+.4; ys=[]
    for uu in(-w*.3,0,w*.3):
        sr,k=rua(p[1]+uu*c+b*s,p[3]-uu*s+b*c)
        if sr<30: ys.append((sr,float(h(H0,*k))))
    if not ys: return med
    sr=min(y[0] for y in ys); yr=max(float(np.mean([y[1] for y in ys])),max(y[1] for y in ys)-.16); return float(np.clip(med,yr+.04-(.10 if sr<8 else .3)*sr,yr+.10+(.12 if sr<8 else .33)*sr))
def marca(L):
    best=np.full((n,n),9e9)
    for p in L:
        J,u,v,w,d=caixa(p,12); e=np.maximum(np.maximum(abs(u)-w/2,0),np.maximum(np.where(v>0,v-d/2-1.3,-v-d/2),0)); m=(e<1.25)&~trava[J]&(e<best[J]); best[J]=np.where(m,e,best[J]); alvo[J]=np.where(m,p[2]+Y0.get(p[0],Y0['*'])*p[5],alvo[J]); fixo[J]|=m; perto[J]|=(np.hypot(np.maximum(abs(u)-w/2,0),np.maximum(abs(v)-d/2,0))<9)
def acesso(L): # rampa lisa da porta até a rua
    for p in L:
        d=M[p[0]]['d'][2]*p[5]; c,s=math.cos(p[4]),math.sin(p[4]); a=np.array([p[1]+(d/2+1.6)*s,p[3]+(d/2+1.6)*c]); sr,k=rua(*a)
        if not 2.5<sr<30 or p[0]=='c_posto': continue
        g=p[2]+Y0.get(p[0],Y0['*'])*p[5]; yk=float(h(H0,*k)); e=k-a; l=np.hypot(*e); m=(a+k)/2; r=int((l/2+4)/q)+1; i,j=int((m[0]+HS)/q),int((m[1]+HS)/q); J=np.s_[max(j-r,0):j+r+1,max(i-r,0):i+r+1]; t=((X[J]-a[0])*e[0]+(Z[J]-a[1])*e[1])/l**2; o=abs((X[J]-a[0])*e[1]-(Z[J]-a[1])*e[0])/l
        w=(t>0)&(t<1)&(o<1.7)&~trava[J]&~fixo[J]; alvo[J]=np.where(w,g+(yk-g)*t,alvo[J]); fixo[J]|=w; perto[J]|=(t>-.2)&(t<1.2)&(o<7)
def relaxa(A,j,i):
    cor=(i+j)%2
    for k in range(260):
        for c in(0,1): a,b=j[cor==c],i[cor==c]; al=(A[a-1,b]+A[a+1,b]+A[a,b-1]+A[a,b+1])/4; A[a,b]+=(al-A[a,b])*1.6
    return A
def alisa(): # superfície lisa entre patamar, calçada e campo; em encosta forte mantém a forma do morro
    global H
    L=perto&~fixo&~trava; L[[0,-1]]=False; L[:,[0,-1]]=False; j,i=np.nonzero(L); H=H0.copy(); H[fixo]=alvo[fixo]; Hs=relaxa(H.copy(),j,i); Dd=np.zeros((n,n)); Dd[fixo]=(alvo-H0)[fixo]; Dd=relaxa(Dd,j,i); t=np.clip((abs(Hs-H0-Dd)-.9)/1.6,0,1); t=t*t*(3-2*t); H=np.where(L,Hs*(1-t)+(H0+Dd)*t,H)
Y_ini={id(p):p[2] for p in C}
def assenta():
    global H
    H=H0.copy(); fixo[:]=False; perto[:]=False
    G=[p for p in C if p[0] not in MENOR]; K=[p for p in C if p[0] in MENOR]
    y={id(p):p[2] for p in C}
    for p in G: p[2]=nivel(p)-Y0.get(p[0],Y0['*'])*p[5]
    # vizinhos colados: aproxima os níveis para não virar paredão
    PX=np.array([[p[1],p[3]] for p in G]); base=np.array([p[2]+Y0.get(p[0],Y0['*'])*p[5] for p in G])
    for _ in range(12):
        for i,p in enumerate(G):
            for k in np.nonzero(np.hypot(*(PX-PX[i]).T)<(M[p[0]]['d'][0]+7))[0]:
                if k<=i: continue
                d=base[i]-base[k]; lim=.45
                if abs(d)>lim: t=(abs(d)-lim)*.25*np.sign(d); base[i]-=t; base[k]+=t
    for i,p in enumerate(G):
        J,u,v,w,d=caixa(p,0); c,s=math.cos(p[4]),math.sin(p[4]); sr,k=rua(p[1]+(d/2+.4)*s,p[3]+(d/2+.4)*c); yr=max(float(h(H0,*rua(p[1]+(d/2+.4)*s+o*w*c,p[3]+(d/2+.4)*c-o*w*s)[1]))-(.0 if o==0 else .14) for o in(-.27,0,.27)); b=base[i] if sr>=30 else np.clip(base[i],yr-.02-(.14 if sr<8 else .34)*sr,yr+.14+(.16 if sr<8 else .36)*sr); p[2]=float(b)-Y0.get(p[0],Y0['*'])*p[5]
    marca(G); acesso(G); alisa(); gar=[]
    for p in K:
        if p[0]=='c_garagem': gar.append(p)
        else: J,u,v,w,d=caixa(p,0); m=(abs(u)<w/2+.8)&(abs(v)<d/2+.8); p[2]=float(np.mean(H[J][m]) if m.any() else h(H,p[1],p[3]))-Y0.get(p[0],.05)*p[5]
    while gar: # garagens da mesma fila no mesmo nível
        F=[gar.pop()]
        for p in list(gar):
            if any(math.hypot(p[1]-o[1],p[3]-o[3])<22 for o in F): F.append(p); gar.remove(p)
        yy=float(np.mean([h(H,p[1],p[3]) for p in F])); 
        for p in F: p[2]=yy-Y0['c_garagem']
    marca(G+K); acesso(G); alisa()
def borda(p): # chão menos patamar em volta: frente e lados/fundo
    w,d=M[p[0]]['d'][0]*p[5],M[p[0]]['d'][2]*p[5]; c,s=math.cos(p[4]),math.sin(p[4]); g=p[2]+Y0.get(p[0],Y0['*'])*p[5]; L=lambda u,v:(p[1]+u*c+v*s,p[3]-u*s+v*c)
    f=np.array([L(u,d/2+k) for k in(.3,1.2) for u in np.linspace(-w/2,w/2,9)]); o=np.array([L(u,-d/2-.4) for u in np.linspace(-w/2,w/2,7)]+[L(k*(w/2+.4),v) for k in(-1,1) for v in np.linspace(-d/2,d/2,7)]); return h(H,*f.T)-g,h(H,*o.T)-g
for volta in range(4): # o que não tem como assentar (rua mais alta colada na parede) sai do mapa
    assenta(); R=[p for p in C if (lambda f,o:o.max()>.95 or o.min()<-2.2 or abs(np.r_[f[2:7],f[11:16]]).max()>(.2 if p[0] in MENOR else .37))(*borda(p))]
    if not R or volta==3: break
    sai=[]
    for p in R:
        if p[0] in('c_casebre','c_galpao','c_igreja','c_fabrica') or p[0] in MENOR: sai.append(p); continue
        d=M[p[0]]['d'][2]*p[5]; k=(d-M['c_casebre']['d'][2])/2; p[1]=round(p[1]+k*math.sin(p[4]),2); p[3]=round(p[3]+k*math.cos(p[4]),2); print('apertado:',p[0],'-> casebre',p[1],p[3]); p[0]='c_casebre'; p[5]=1.
    print('tirados:',[(p[0],p[1],p[3]) for p in sai]); C=[p for p in C if not any(p is r for r in sai)]; W['props']=[p for p in W['props'] if not any(p is r for r in sai)]
W['alicerce']=[]
for p in C:
    f,o=borda(p); m=min(f.min(),o.min())
    if m<-.08 and p[0] not in('c_tenda','c_torre','c_garagem'): W['alicerce'].append([p[1],p[3],round(M[p[0]]['d'][0]*p[5]*.985,2),round(M[p[0]]['d'][2]*p[5]*.985,2),p[4],round(p[2]+Y0.get(p[0],Y0['*'])*p[5]-.01,3),round(-m+.5,2)])
print('alicerces',len(W['alicerce']))
# nada tampando a entrada: tira cerca, caixote etc. do corredor entre a porta e a rua
def cruza(r,a,b,m):
    w,d=M[r[0]]['d'][0]*r[5]/2,M[r[0]]['d'][2]*r[5]/2; c,s=math.cos(r[4]),math.sin(r[4]); l=math.dist(a,b)
    for t in np.linspace(0,1,max(int(l/.35),2)):
        dx,dz=a[0]+(b[0]-a[0])*t-r[1],a[1]+(b[1]-a[1])*t-r[3]
        if abs(dx*c-dz*s)<w+m and abs(dx*s+dz*c)<d+m: return True
    return False
OB_=[r for r in W['props'] if r[0] in M and r[0][:2]!='c_' and M[r[0]]['d'][1]*r[5]>.35 and r[0] not in('pole','lamp') and not r[0].startswith(('pier','rock','boulder'))]; OX=np.array([[r[1],r[3]] for r in OB_]); tira={}; TX=np.array([[t[1],t[3]] for t in W['trees']]); arv=set(); TR_=[t[0] in('fir','isl1','isl2','small') for t in W['trees']]
for p in C:
    if p[0] in MENOR: continue
    d=M[p[0]]['d'][2]*p[5]; c,s=math.cos(p[4]),math.sin(p[4]); a=np.array([p[1]+(d/2+.3)*s,p[3]+(d/2+.3)*c]); sr,k=rua(*a); k=k if sr<30 else a+np.array([3*s,3*c]); R_=math.dist(a,k)+6
    for i in np.nonzero((np.abs(OX-a)<R_).all(1))[0]:
        if cruza(OB_[i],a,k,.75): tira[id(OB_[i])]=OB_[i][0]
    for i in np.nonzero((np.abs(TX-a)<R_).all(1))[0]:
        if not TR_[i]: continue
        t=np.clip((TX[i]-a)@(k-a)/max((k-a)@(k-a),1e-6),0,1)
        if np.hypot(*(a+(k-a)*t-TX[i]))<1.1: arv.add(i)
from collections import Counter
W['props']=[r for r in W['props'] if id(r) not in tira]; W['trees']=[t for i,t in enumerate(W['trees']) if i not in arv]; print('tirados da frente das portas:',dict(Counter(tira.values())),'árvores',len(arv))
D=H-H0; ids={id(p) for p in C}; mv=0
for L in(W['props'],W['trees'],T['props']):
    for p in L:
        if id(p) in ids: p[2]=round(p[2],3); continue
        k=float(h(D,p[1],p[3]))
        if abs(k)>.004: p[2]=round(p[2]+k,3); mv+=1
for p in T['loot']: p[1]=round(p[1]+float(h(D,p[0],p[2])),3)
W['patamar']=1; H.astype('<f4').tofile('game/w/height.bin'); np.save('src_assets/delta.npy',(np.load('src_assets/ruas_delta.npy')+D).astype(np.float32)); json.dump(W,open(P_,'w'),separators=(',',':')); json.dump(T,open('game/w/town.json','w'),separators=(',',':'))
print('OK patamar: construções',len(C),'pontos mexidos',int((abs(D)>.02).sum()),'máx',abs(D).max().round(2),'objetos reencostados',mv)
