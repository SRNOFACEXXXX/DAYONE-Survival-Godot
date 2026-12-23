"""Alicerce no contorno real das paredes (não na caixa do telhado): até 4 retângulos por modelo. Rodar depois de patamar/mobilia; pode repetir."""
import json,math,os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from massinha import abre
from PIL import Image,ImageDraw
W=json.load(open('game/w/world.json',encoding='utf8')); M=json.load(open('game/a/props.json')); Y0=json.load(open('tools/nivel.json')); H=np.fromfile('game/w/height.bin','<f4').reshape(1025,1025); q=.1
def h(x,z):
    a,b=(x+768)/1.5,(z+768)/1.5; i,j=int(a),int(b); u,v=a-i,b-j; return float((H[j,i]*(1-u)+H[j,i+1]*u)*(1-v)+(H[j+1,i]*(1-u)+H[j+1,i+1]*u)*v)
def planta(n):
    j,acc=abre(f'game/a/props/{n}.glb'); y0=Y0.get(n,Y0['*']); T=[]
    for m in j['meshes']:
        for p in m['primitives']:
            if j['materials'][p.get('material',0)]['name'].startswith('int_'): continue
            P=acc(p['attributes']['POSITION']); T.append(P[acc(p['indices']).astype(int).reshape(-1,3)])
    T=np.concatenate(T); a,b=y0+.45,y0+1.25; N=int(max(abs(T[:,:,0]).max(),abs(T[:,:,2]).max())/q)+6; im=Image.new('L',(2*N,2*N)); d=ImageDraw.Draw(im)
    # só o que é parede: triângulo que atravessa a faixa de 45 a 125 cm acima do piso e é quase vertical
    n_=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(n_,axis=1); V_=T[(abs(n_[:,1])<.35*np.maximum(ar,1e-9))&(ar>.004)]
    def corte(a,b,im):
        d=ImageDraw.Draw(im)
        for t in V_[(V_[:,:,1].min(1)<b)&(V_[:,:,1].max(1)>a)]:
            c=[]
            for i in range(3):
                A,B=t[i],t[(i+1)%3]
                if a<=A[1]<=b: c.append(A)
                for y in(a,b):
                    if (A[1]-y)*(B[1]-y)<0: c.append(A+(B-A)*(y-A[1])/(B[1]-A[1]))
            for A in c:
                for B in c: d.line([(A[0]/q+N,A[2]/q+N),(B[0]/q+N,B[2]/q+N)],fill=1)
        return np.array(im)>0
    G=corte(a,b,im)
    f=lambda X,e:np.maximum.accumulate(X,e); g=lambda X,e:np.flip(f(np.flip(X,e),e),e)
    F=(f(G,0).astype(int)+g(G,0)+f(G,1)+g(G,1))>=3; R=[]; C=F.copy(); C[1:-1,1:-1]&=~(F[:-2,1:-1]&F[2:,1:-1]&F[1:-1,:-2]&F[1:-1,2:])
    pe=0.
    for k in range(-3,9): # altura em que a parede começa: abaixo disso o alicerce tem de aparecer
        X=corte(y0+k*.08,y0+k*.08+.03,Image.new('L',(2*N,2*N))); X=X|np.roll(X,1,0)|np.roll(X,-1,0)|np.roll(X,1,1)|np.roll(X,-1,1); X=X|np.roll(X,1,0)|np.roll(X,-1,0)|np.roll(X,1,1)|np.roll(X,-1,1)
        if (X&C).sum()>.6*C.sum(): pe=max(0.,k*.08); break
    else: pe=0.
    F=F.copy()
    while len(R)<4: # maior retângulo cheio, guloso
        best=(0,); al=np.zeros(2*N,int)
        for r in range(2*N):
            al=np.where(F[r],al+1,0); st=[]
            for c in range(2*N+1):
                k=al[c] if c<2*N else 0; s=c
                while st and st[-1][1]>=k:
                    s,hh=st.pop(); A=hh*(c-s)
                    if A>best[0]: best=(A,s,c,r-hh+1,r+1)
                st.append((s,k))
        if best[0]*q*q<2.: break
        _,x0,x1,z0,z1=best; F[z0:z1,x0:x1]=False; R.append((((x0+x1)/2-N)*q,((z0+z1)/2-N)*q,(x1-x0)*q-.12,(z1-z0)*q-.12))
    return R,pe
K={}; PE={}; L=[]
for p in W['props']:
    n=p[0]
    if n[:2]!='c_' or n in('c_tenda','c_torre','c_garagem'): continue
    if n not in K: K[n],PE[n]=planta(n); d=M[n]['d']; print(n,'caixa %.0f m²'%(d[0]*d[2]),'parede começa em %.2f'%PE[n],[tuple(round(float(x),1) for x in r) for r in K[n]])
    e=p[5]; c,s=math.cos(p[4]),math.sin(p[4]); g=p[2]+Y0.get(n,Y0['*'])*e
    for x,z,w,l in K[n]:
        f=lambda u,v:(p[1]+u*c+v*s,p[3]-u*s+v*c); m=min(h(*f((x+i*w/2)*e,(z+k*l/2)*e)) for i in(-1,-.5,0,.5,1) for k in(-1,-.5,0,.5,1))-g
        if m<-.06 or PE[n]>.07: X,Z=f(x*e,z*e); L.append([round(X,2),round(Z,2),round(w*e,2),round(l*e,2),p[4],round(g+PE[n]*e-.01+(.03 if PE[n]>.07 else 0),3),round(max(-m,0)+PE[n]*e+.5,2)])
print('OK alicerces',len(W['alicerce']),'->',len(L)); W['alicerce']=L; json.dump(W,open('game/w/world.json','w',encoding='utf8'),separators=(',',':'))
