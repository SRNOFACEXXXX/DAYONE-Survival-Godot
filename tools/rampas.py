"""Depois do mobilia/patamar: onde o caminho da entrada até a rua ainda é barranco, talha uma rampa contínua no morro e reencosta objetos e árvores."""
import json,math,sys,numpy as np
P_='game/w/world.json'; W=json.load(open(P_,encoding='utf8')); T=json.load(open('game/w/town.json')); M=json.load(open('game/a/props.json')); Y0=json.load(open('tools/nivel.json'))
n=W['n']; HS=W['size']/2; q=W['size']/(n-1); H0=np.fromfile('game/w/height.bin','<f4').reshape(n,n).astype(float); H=H0.copy(); g_=np.linspace(-HS,HS,n); X,Z=np.meshgrid(g_,g_)
def h(A,x,z):
    x,z=np.asarray(x,float),np.asarray(z,float); u,v=(x+HS)/q,(z+HS)/q; i,j=np.clip(u.astype(int),0,n-2),np.clip(v.astype(int),0,n-2); a,b=u-i,v-j; return (A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b
RD=[(nm,w,np.array(p,float)) for nm,w,p in W['roads'] if nm not in('pista','taxi')]; A_=np.concatenate([p[:-1] for _,_,p in RD]); B_=np.concatenate([p[1:] for _,_,p in RD]); LW=np.concatenate([np.full(len(p)-1,w/2+(3.2 if nm in W['walk'] else .9)) for nm,w,p in RD])
def rua(k):
    e=B_-A_; t=np.clip(((k-A_)*e).sum(1)/np.maximum((e**2).sum(1),1e-6),0,1); c=A_+e*t[:,None]; d=np.hypot(*(k-c).T); m=d-LW; i=m.argmin(); return max(m[i],0),c[i]+(k-c[i])/max(d[i],1e-6)*min(LW[i],d[i])
C=[p for p in W['props'] if p[0][:2]=='c_']; core=np.zeros((n,n),bool)
def dentro(p,mg):
    w,d=M[p[0]]['d'][0]*p[5]/2+mg,M[p[0]]['d'][2]*p[5]/2+mg; dx,dz=X-p[1],Z-p[3]; c,s=math.cos(p[4]),math.sin(p[4]); return (abs(dx*c-dz*s)<w)&(abs(dx*s+dz*c)<d)
for p in C: # escombro de planta quadrada com a rua na lateral: vira a frente para a rua antes de talhar
    if p[0]=='c_escombro' and abs(p[1]+427.43)<.5 and abs(p[3]-160)<.5: p[4]=0.
for p in C:
    d=M[p[0]]['d'][2]*p[5]; c,s=math.cos(p[4]),math.sin(p[4]); g=p[2]+Y0.get(p[0],Y0['*'])*p[5]; a=np.array([p[1]+(d/2+.5)*s,p[3]+(d/2+.5)*c]); sr,k=rua(a)
    if not 1<sr<30 or p[0]=='c_galpao': continue
    t=np.linspace(0,1,max(int(sr/.5),2)); y=h(H,a[0]+(k[0]-a[0])*t,a[1]+(k[1]-a[1])*t); inc=abs(np.convolve(np.diff(y),np.ones(2)/2,'same')/max(sr/len(t),.25)).max()
    if inc<=.62: continue
    dep=float(np.clip(sr*.3,1.3,3.4)); a=np.array([p[1]+(d/2+dep-.2)*s,p[3]+(d/2+dep-.2)*c]); e=k-a; l=np.hypot(*e); yk=float(h(H,*k)); u=((X-a[0])*e[0]+(Z-a[1])*e[1])/l**2; o=abs((X-a[0])*e[1]-(Z-a[1])*e[0])/l
    f=np.clip(1-(o-2.4)/4.5,0,1); f=f*f*(3-2*f); f*=(u>-.02)&(u<1.02)
    for r in C:
        if math.hypot(r[1]-p[1],r[3]-p[3])<45: f[dentro(r,1.2)]=0
    pu=(X-p[1])*c-(Z-p[3])*s; pv=(X-p[1])*s+(Z-p[3])*c; w=M[p[0]]['d'][0]*p[5]; pl=(abs(pu)<w/2+1.6)&(pv>d/2-1.6)&(pv<d/2+dep) # patamar plano na frente inteira
    for r in C:
        if r is not p and math.hypot(r[1]-p[1],r[3]-p[3])<45: pl&=~dentro(r,1.2)
    pl&=~((f>.9)&(u>.0)); f[pl]=0; H[pl]=g;
    H+=(g+(yk-g)*np.clip(u,0,1)-H)*f; print('rampa',p[0],p[1],p[3],'compr %.1f desce %.1f inclinação %.2f'%(l,g-yk,(g-yk)/l))
D=H-H0; mv=0; ids={id(p) for p in C}
for L in(W['props'],W['trees'],T['props']):
    for p in L:
        if id(p) in ids: continue
        k=float(h(D,p[1],p[3]))
        if abs(k)>.004: p[2]=round(p[2]+k,3); mv+=1
for p in T['loot']: p[1]=round(p[1]+float(h(D,p[0],p[2])),3)
H.astype('<f4').tofile('game/w/height.bin'); np.save('src_assets/delta.npy',(np.load('src_assets/delta.npy')+D).astype(np.float32)); json.dump(W,open(P_,'w'),separators=(',',':')); json.dump(T,open('game/w/town.json','w'),separators=(',',':'))
print('OK rampas: pontos',int((abs(D)>.02).sum()),'máx',abs(D).max().round(2),'objetos',mv)
