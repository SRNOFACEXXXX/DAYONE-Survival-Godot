"""Gerador autoral de prédios (numpy puro). Saída: por material, quads com uv, cor(tinta+sujeira), carta de lightmap."""
import numpy as np,math
V3=lambda *a:np.array(a,float)
PAL=[(.93,.86,.70),(.86,.62,.42),(.62,.74,.76),(.90,.78,.50),(.75,.55,.50),(.70,.78,.62),(.92,.90,.86),(.55,.66,.74),(.88,.70,.60)]
WPAL=[(.30,.42,.40),(.24,.33,.48),(.45,.28,.18),(.62,.60,.55),(.36,.45,.28),(.50,.20,.16)]
class M:
    def __init__(s,rng): s.q=[]; s.ch=[]; s.floor=None; s.props=[]; s.loot=[]; s.r=rng; s.lights=[]
    def chart(s,w,h): s.ch.append((max(w,.02),max(h,.02))); return len(s.ch)-1
    def quad(s,m,p,uv,col,c=None,cuv=None,g=(0,0,0,0)):
        """p 4 pontos CCW visto de fora; uv metros; c carta"""
        p=[np.asarray(x,float) for x in p]
        if c is None: w=max(np.linalg.norm(p[1]-p[0]),np.linalg.norm(p[2]-p[3])); h=max(np.linalg.norm(p[3]-p[0]),np.linalg.norm(p[2]-p[1])); c=s.chart(w,h); cuv=[(0,0),(w,0),(w,h),(0,h)]
        s.q.append((m,np.array(p),np.array(uv,float),tuple(col[:3]),np.array(g,float),c,np.array(cuv,float)))
    def face(s,m,o,u,v,w,h,col,uo=(0,0),step=99,g=None,holes=()):
        """retângulo o+u*[0,w]+v*[0,h] com furos (u0,u1,v0,v1), uma carta só"""
        us=sorted({0,w,*[x for a in holes for x in a[:2]]}); vs=sorted({0,h,*[x for a in holes for x in a[2:4]],*( [min(.7,h)] if g else [])})
        def sub(l): 
            r=[]
            for a,b in zip(l[:-1],l[1:]): n=max(1,int(math.ceil((b-a)/step-1e-6))); r+=[a+(b-a)*i/n for i in range(n)]
            return r+[l[-1]]
        us,vs=sub(us),sub(vs); c=s.chart(w,h); gf=g or (lambda a,b:0)
        if m.startswith('floor'): s.floor=[c,float(o[0]),float(o[1]),w,h]
        for a,b in zip(us[:-1],us[1:]):
            for d,e in zip(vs[:-1],vs[1:]):
                if b-a<1e-4 or e-d<1e-4 or any(H[0]<(a+b)/2<H[1] and H[2]<(d+e)/2<H[3] for H in holes): continue
                k=[(a,d),(b,d),(b,e),(a,e)]; s.quad(m,[o+u*x+v*y for x,y in k],[(uo[0]+x,uo[1]+y) for x,y in k],col,c,k,[gf(x,y) for x,y in k])
    def box(s,m,c,h,col,R=None,g=.15,skip=''):
        """caixa: centro, meias-medidas, eixos R (linhas)"""
        c=np.asarray(c,float); R=np.eye(3) if R is None else R; x,y,z=[R[i]*h[i] for i in range(3)]
        for nm,n,a,b,wa,wb in(('+x',x,y,z,h[1],h[2]),('-x',-x,-y,z,h[1],h[2]),('+y',y,-x,z,h[0],h[2]),('-y',-y,x,z,h[0],h[2]),('+z',z,x,y,h[0],h[1]),('-z',-z,x,-y,h[0],h[1])):
            if nm in skip: continue
            o=c+n; f=(wa>wb); uv=[(-wa,-wb),(wa,-wb),(wa,wb),(-wa,wb)]; uv=[(q[1],q[0]) for q in uv] if f and m in('wood','pwood') else uv
            off=float(c[0]+c[1])*1.7; s.quad(m,[o-a-b,o+a-b,o+a+b,o-a+b],[(u+off,v+c[2]) for u,v in uv],col,g=(g,)*4)
    def cyl(s,m,a,b,r0,r1,n,col,cap=True,g=.1,uvs=1.):
        a,b=map(lambda q:np.asarray(q,float),(a,b)); d=b-a; L=np.linalg.norm(d); d/=L; x=np.cross(d,[0,0,1.]) if abs(d[2])<.9 else V3(1,0,0); x/=np.linalg.norm(x); y=np.cross(d,x); c=s.chart(2*math.pi*max(r0,r1),L); w=2*math.pi*max(r0,r1)
        P=[x*math.cos(t)+y*math.sin(t) for t in np.linspace(0,2*math.pi,n+1)]
        for i in range(n): k=[(i/n*w,0),((i+1)/n*w,0),((i+1)/n*w,L),(i/n*w,L)]; s.quad(m,[a+P[i]*r0,a+P[i+1]*r0,b+P[i+1]*r1,b+P[i]*r1],[(p*uvs,q*uvs) for p,q in k],col,c,k,(g,)*4)
        if cap and r1>.01:
            for i in range(0,n-2,2): j=[P[0],P[i+1],P[i+2],P[min(i+3,n)]]; s.quad(m,[b+q*r1 for q in j],[(q@x*r1,q@y*r1) for q in j],col,g=(g,)*4)
def rotz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,s,0],[-s,c,0],[0,0,1.]])
def wall(m,a,b,z,h,t,ops,mo,mi,co,ci,grime=True,plinth=None,seedo=0,inner=True):
    """parede de a até b (2D, exterior à direita de a->b), aberturas (u0,u1,v0,v1)"""
    a=V3(a[0],a[1],z); b=V3(b[0],b[1],z); u=b-a; w=np.linalg.norm(u); u/=w; n=V3(u[1],-u[0],0); up=V3(0,0,1); H=[o[:4] for o in ops]
    def gf(x,y):
        q=.55*math.exp(-y/.45) if z<1 else 0; q+=.28*math.exp(-(h-y)/.5)
        for o in ops:
            if o[0]-.2<x<o[1]+.2 and y<o[2]+.05: q+=.18
        return min(q,1)
    if plinth and z<1: # barrado pintado
        ph,pc=plinth; lo=[(x0,x1,v0,min(v1,ph)) for x0,x1,v0,v1 in H if v0<ph]; m.face(mo,a+n*.012,u,up,w,ph,pc,(seedo,0),1.6,gf,lo); m.face(mo,a+up*ph+n*.0,u,up,w,h-ph,co,(seedo,ph),1.6,lambda x,y:gf(x,y+ph),[(x0,x1,max(v0-ph,0),v1-ph) for x0,x1,v0,v1 in H if v1>ph]); 
        for x0,x1 in segs(w,lo): m.box('plaster',a+u*(x0+x1)/2+up*ph+n*.02,(abs(x1-x0)/2,.02,.03),(.9,.88,.82),np.array([u,n,up]),.3)
    else: m.face(mo,a,u,up,w,h,co,(seedo,z),1.6,gf if grime else None,H)
    if inner: m.face(mi,a-n*t+u*w,-u,up,w,h,ci,(seedo+3,z),2.5,lambda x,y:.3*math.exp(-y/.3)+.2*math.exp(-(h-y)/.3),[(w-x1,w-x0,v0,v1) for x0,x1,v0,v1 in H])
    for x0,x1,v0,v1 in H:
        o=a+u*x0+up*v0; W,Q=x1-x0,v1-v0; k=dict(col=co)
        m.face(mo,o-n*t,n,up,t,Q,co); m.face(mo,o+u*W,-n,up,t,Q,co); m.face(mo,o+up*Q,u,-n,W,t,co) 
        if v0>.01: m.face(mo,o-n*t+u*W,-u,n,W,t,co)
    return a,u,n
def segs(w,holes):
    x=0;r=[]
    for a in sorted(holes):
        if a[0]>x+.02: r.append((x,a[0]))
        x=max(x,a[1])
    if w>x+.02: r.append((x,w))
    return r
def window(m,a,u,n,o,t,wc,tc,kind,glassy=True):
    x0,x1,v0,v1=o[:4]; W,Q=x1-x0,v1-v0; c=a+u*(x0+x1)/2+V3(0,0,(v0+v1)/2); up=V3(0,0,1); R=np.array([u,n,up]); d=c-n*t*.45
    if tc is not None: # moldura
        f=.09
        for q,h in((c+up*(Q/2+f/2),(W/2+f,.03,f/2)),(c-up*(Q/2+f/2),(W/2+f+.03,.055,f/2)),(c+u*(W/2+f/2),(f/2,.03,Q/2)),(c-u*(W/2+f/2),(f/2,.03,Q/2))): m.box('plaster',q+n*h[1]*.9,h,tc,R,.28,'-y')
    f=.045
    for q,h in((d+up*(Q/2-f/2),(W/2,.035,f/2)),(d-up*(Q/2-f/2),(W/2,.035,f/2)),(d+u*(W/2-f/2),(f/2,.035,Q/2-f)),(d-u*(W/2-f/2),(f/2,.035,Q/2-f))): m.box('pwood',q,h,wc,R)
    if kind!='open':
        m.box('pwood',d,(.018,.022,Q/2-f),wc,R); m.box('pwood',d+up*Q*.17,(W/2-f,.02,.016),wc,R)
        if kind!='broken': g=c-n*t*.45; o_=g-u*(W/2-f)-up*(Q/2-f); m.face('glass',o_,u,up,W-2*f,Q-2*f,(1,1,1) if glassy else (.35,.35,.35))
    if kind=='boards':
        for i in range(int(m.r.integers(2,5))): an=m.r.normal(0,.13); uu=u*math.cos(an)+up*math.sin(an); vv=np.cross(n,uu)*1; m.box('wood',c+n*(.045+.012*i)+up*m.r.uniform(-Q*.4,Q*.4),(W/2+.14,.012,.075),(.8,.75,.7),np.array([uu,n,np.cross(uu,n)]),.25)
def shutters(m,a,u,n,o,wc,rng):
    x0,x1,v0,v1=o[:4]; W,Q=(x1-x0)/2,v1-v0; up=V3(0,0,1)
    for sd in(-1,1):
        an=rng.choice([.12,.3,1.1,2.6],p=[.6,.2,.12,.08]); hinge=a+(u*x0 if sd<0 else u*x1)+up*(v0+Q/2)+n*.05; di=(u*sd)*math.cos(an)+n*math.sin(an); nn=np.cross(up,di)*sd*-1; c=hinge+di*W/2; R=np.array([di,nn,up])
        if rng.random()<.08: continue
        for q,h in((c+up*(Q/2-.04),(W/2,.02,.04)),(c-up*(Q/2-.04),(W/2,.02,.04)),(c+di*(W/2-.035),(.035,.02,Q/2-.08)),(c-di*(W/2-.035),(.035,.02,Q/2-.08)),(c,(W/2-.07,.02,.03))): m.box('pwood',q,h,wc,R)
        k=9
        for i in range(k): zz=-Q/2+.1+(Q-.2)*(i+.5)/k; r2=np.array([di,nn*math.cos(.6)-up*math.sin(.6),up*math.cos(.6)+nn*math.sin(.6)]); m.box('pwood',c+up*zz,(W/2-.07,.006,(Q-.2)/k*.62),tuple(np.array(wc)*.85),r2,.1,'+x-x+z-z')
def door(m,a,u,n,o,t,wc,ang,tc=None):
    x0,x1,v0,v1=o[:4]; W,Q=x1-x0,v1-v0; up=V3(0,0,1); R=np.array([u,n,up]); c=a+u*(x0+x1)/2+up*(v0+Q/2); d=c-n*t*.5
    for q,h in((d+up*(Q/2-.03),(W/2,t*.52,.03)),(d+u*(W/2-.03),(.03,t*.52,Q/2-.06)),(d-u*(W/2-.03),(.03,t*.52,Q/2-.06))): m.box('pwood',q,h,wc,R)
    if tc is not None:
        for q,h in((c+up*(Q/2+.05),(W/2+.1,.03,.05)),(c+u*(W/2+.05),(.05,.03,Q/2)),(c-u*(W/2+.05),(.05,.03,Q/2))): m.box('plaster',q+n*.027,h,tc,R,.3,'-y')
    if ang is None: return
    w=W-.08; h=a+u*(x0+.04)+up*(v0+Q/2-.02)-n*t*.8; di=u*math.cos(ang)-n*math.sin(ang); nn=np.cross(up,di); c=h+di*w/2; R=np.array([di,nn,up]); H=Q/2-.05
    m.box('pwood',c,(w/2,.02,H),wc,R)
    for sd in(-1,1):
        for zz,hh in((-H*.48,H*.36),(H*.42,H*.42)):
            for q,b in((c+up*(zz+hh),(w*.36,.008,.025)),(c+up*(zz-hh),(w*.36,.008,.025)),(c+up*zz+di*w*.34,(.025,.008,hh)),(c+up*zz-di*w*.34,(.025,.008,hh))): m.box('pwood',q+nn*sd*.026,b,tuple(np.array(wc)*1.12),R,.1,'-y' if sd>0 else '+y')
        m.box('metal',c+di*w*.42+nn*sd*.045-up*.05,(.05,.012,.012),(.8,.7,.5),R)
def gable(m,w,d,z,pitch,ov,mat,col,cw,axis,tri_mat,tri_col,seed,t=.0):
    """telhado duas águas; axis 'x' = cumeeira ao longo de x"""
    A,Bk=(w,d) if axis=='x' else (d,w); S=(lambda a,b,c:V3(a,b,c)) if axis=='x' else (lambda a,b,c:V3(-b,a,c)); hb=Bk/2; r=hb*pitch; e=ov; th=.10; L=math.hypot(hb+e,(hb+e)*pitch); l=A/2+ov*.7
    for sd in(-1,1):
        lo=S(-l*sd*-1 if False else (l if sd>0 else -l),-0+sd*(hb+e),z-e*pitch); hi=S((l if sd>0 else -l),0,z+r); u=S(-sd,0,0); v=(hi-lo)/L; nr=np.cross(u,v)
        m.face(mat,lo+nr*th,u,v,2*l,L,col,(seed,0),2.4,lambda x,y:.25*math.exp(-(L-y)/.6)+.35*math.exp(-y/.5)); m.face('wood',lo+u*2*l,-u,v,2*l,L,(.5,.42,.36))
        m.box('wood',lo+u*l+nr*th/2,(l,.02,th*.75),cw,np.array([u,np.cross(v,u)*0+v*-1,nr]))
        for q in(lo,lo+u*2*l): m.box('wood',q+v*L/2+nr*th/2,(L/2,.02,th*.8),cw,np.array([v,u,np.cross(v,u)]))
        n=int(2*l/.75) if mat=='tile' else 0
        for i in range(n+1): m.box('wood',lo+u*(2*l*i/max(n,1))+v*(e+.1)*.5-nr*.05,((e+.1)*.6,.03,.045),(.45,.36,.3),np.array([v,u,np.cross(v,u)]),.1,'+z')
    m.cyl(mat,S(-l,0,z+r+th*.75),S(l,0,z+r+th*.75),.13,.13,7,col,False)
    for sx in(-1,1): # oitões
        x=sx*A/2; p=[S(x,-hb*sx*-1 if sx>0 else hb,z),S(x,hb if sx>0 else -hb,z)]; p=[S(x,-hb*sx,z),S(x,hb*sx,z),S(x,0,z+r),S(x,0,z+r)]; k=[(0,0),(Bk,0),(hb,r),(hb,r)]; m.quad(tri_mat,p,k,tri_col,g=(.05,.05,.35,.35))
def parapet(m,w,d,z,h,t,mat,col,tc):
    P=[(-w/2,d/2),(-w/2,-d/2),(w/2,-d/2),(w/2,d/2)]; P=P[::-1]
    P=[(-w/2,d/2),(w/2,d/2),(w/2,-d/2),(-w/2,-d/2)]
    P=P[::-1] if False else [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
    for i in range(4): wall(m,P[i],P[(i+1)%4],z,h,t,[],mat,mat,col,col)
    for cx,cy,hx,hy in((0,d/2-t/2+.03,w/2+.1,t/2+.07),(0,-d/2+t/2-.03,w/2+.1,t/2+.07),(w/2-t/2+.03,0,t/2+.07,d/2-t),(-w/2+t/2-.03,0,t/2+.07,d/2-t)): m.box('plaster',(cx,cy,z+h+.04),(hx,hy,.05),tc,None,.4)
    m.face('conc',V3(-w/2+t,-d/2+t,z+.12),V3(1,0,0),V3(0,1,0),w-2*t,d-2*t,(.75,.74,.72),(0,0),3,lambda x,y:.4)
def sign(m,k,c,w,u,n): h=w*.25; o=c-u*w/2-V3(0,0,h/2); m.box('wood',c-n*.02,(w/2+.04,.02,h/2+.04),(.5,.45,.4),np.array([u,n,V3(0,0,1)])); cs=m.chart(w,h); up=V3(0,0,1); p=[o,o+u*w,o+u*w+up*h,o+up*h]; m.quad('sign',[q+n*.012 for q in p],[(0,(9-k)/10),(1,(9-k)/10),(1,(10-k)/10),(0,(10-k)/10)],(1,1,1),cs,[(0,0),(w,0),(w,h),(0,h)],(.1,)*4)
def rooms(w,d): return w/2-.2,d/2-.2
def build(b):
    """retorna M em coordenadas locais (x direita, y para o FUNDO=-z do jogo → frente em -y), z cima"""
    r=np.random.default_rng(b['seed']); m=M(r); w,d,st,fl=b['w'],b['d'],b['style'],b['fl']; t=.18; so=float(r.uniform(0,9)); C=lambda a:tuple(np.array(a)*r.uniform(.92,1.04))
    col=C(PAL[r.integers(len(PAL))]); wc=C(WPAL[r.integers(len(WPAL))]); tc=C((.93,.91,.86)); ic=C([(.86,.84,.74),(.74,.80,.76),(.85,.76,.66),(.80,.80,.80)][r.integers(4)]); mo=str(r.choice(['plaster','plaster','plaster_old','plaster_crk'])); f=lambda k:str(r.choice(['ok','broken','broken','boards'])) 
    # contorno CCW visto de cima: frente (-y) de -x p/ +x => exterior à direita
    P=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]; LN=[w,d,w,d]
    m.box('conc',(0,0,-.55),(w/2+.12,d/2+.12,.5),(.8,.78,.74),None,.5,'-z'); m.box('conc',(0,-d/2-.45,-.1),(1.1,.4,.06),(.8,.78,.74),None,.4)
    H=3.05
    if st in('casa','predio'):
        shop=st=='predio'; dx=w/2+float(r.uniform(-1,1))*(w*.12 if not shop else .0); fm='floor_t' if shop or r.random()<.5 else 'floor_w'; pl=(float(r.choice([.8,1.0,1.1])),tuple(np.array(col)*r.uniform(.45,.62))) if r.random()<.75 else None
        for F in range(fl):
            z=F*(H+.12); 
            for i in range(4):
                L=LN[i]; ops=[]; kinds=[]
                if i==0 and F==0:
                    if shop: ops=[(w*.12,w*.12+2.5,0,2.5),(w-w*.12-1.05,w-w*.12,0,2.2)]; kinds=['roll','door']
                    else:
                        ops=[(dx-.5,dx+.5,0,2.15)]; kinds=['door']
                        for x in((dx-.5)/2-.55,(dx+.5+w)/2-.55): ops.append((x,x+1.1,.95,2.2)); kinds.append('win')
                elif i==2 and F==0: ops=[(w*.68,w*.68+.95,0,2.1),(w*.2,w*.2+1.1,1.,2.1)]; kinds=['door','win']
                elif i in(0,2): n=max(2,int(w/3)); ops=[((k+.5)*w/n-.55,(k+.5)*w/n+.55,.9 if (i or F!=1) else .05,2.25) for k in range(n)]; kinds=['win']*n
                else: ops=[(L*q-.5,L*q+.5,1.,2.15) for q in((.27,.74) if r.random()<.7 else(.5,))]; kinds=['win']*len(ops)
                srt=sorted(range(len(ops)),key=lambda k:ops[k][0]); ops=[ops[k] for k in srt]; kinds=[kinds[k] for k in srt]
                a,u,n=wall(m,P[i],P[(i+1)%4],z,H+.12,t,ops,mo,'plaster_in',col,ic,True,pl if F==0 else None,so+i*3,F==0)
                for o,k in zip(ops,kinds):
                    if k=='win':
                        kd=f(0) if F==0 else str(r.choice(['ok','ok','boards'])); 
                        if F>0 and kd!='ok': kd='ok'
                        window(m,a,u,n,o,t,wc,tc,kd,F==0)
                        if r.random()<(.7 if i==0 else .35) and kd!='boards': shutters(m,a,u,n,o,wc,r)
                    elif k=='door': door(m,a,u,n,o,t,wc,float(r.uniform(1.2,1.9)),tc)
                    elif k=='roll':
                        q=float(r.choice([.35,.5,.9])) ; W=o[1]-o[0]; m.face('shutter',a+u*o[0]-n*.09+V3(0,0,2.5-q),u,V3(0,0,1),W,q,(.9,.9,.9)); m.face('shutter',a+u*o[1]-n*.092+V3(0,0,2.5-q),-u,V3(0,0,1),W,q,(.7,.7,.7)); m.box('metal',a+u*(o[0]+W/2)-n*.09+V3(0,0,2.5-q),(W/2,.025,.03),(.6,.6,.6))
            if F>0:
                m.face('conc',V3(-w/2,-d/2,z),V3(1,0,0),V3(0,1,0),.01,.01,(1,1,1))
                m.box('plaster',(0,-d/2-.04,z-.04),(w/2+.05,.06,.07),tc,None,.4,'+y')
                if F==1 and r.random()<.75: # sacada
                    bw=w/2-.5; m.box('conc',(0,-d/2-.5,z-.02),(bw,.5,.06),(.85,.83,.78),None,.4)
                    for x in np.arange(-bw+.04,bw,.16): m.box('metal',(x,-d/2-.96,z+.5),(.008,.008,.45),(.25,.27,.27),None,.3,'+z-z')
                    for sx in(-1,1):
                        for y in np.arange(.1,.95,.17): m.box('metal',(sx*(bw-.04),-d/2-y,z+.5),(.008,.008,.45),(.25,.27,.27),None,.3,'+z-z')
                        m.box('metal',(sx*(bw-.04),-d/2-.5,z+.97),(.02,.48,.02),(.25,.27,.27))
                    m.box('metal',(0,-d/2-.96,z+.97),(bw,.022,.022),(.25,.27,.27))
        zt=fl*(H+.12); e1,e2=rooms(w,d)
        m.face(fm,V3(-w/2+t,-d/2+t,.0),V3(1,0,0),V3(0,1,0),w-2*t,d-2*t,(1,1,1),(so,so),2.5,lambda x,y:.25); m.face('plaster_in',V3(-w/2+t,d/2-t,H),V3(1,0,0),V3(0,-1,0),w-2*t,d-2*t,(.8,.79,.76),(0,0),3,lambda x,y:.2)
        pr=lambda n,x,y,ry,z=0.,s=1.:m.props.append([n,x,y,z,ry,s]); lt=lambda x,y,z,k:m.loot.append([x,y,z,k])
        if shop:
            sg=int(r.integers(0,8)); b['sign']=sg; sign(m,sg,V3(0,-d/2-.06,2.86),min(w*.55,5.),V3(1,0,0),V3(0,-1,0))
            aw=w*.42 # toldo
            y0=-d/2; zz=2.62; ac=C([(.55,.18,.14),(.16,.32,.24),(.62,.5,.28),(.2,.28,.42)][r.integers(4)])
            if r.random()<.6:
                x0=-w/2+w*.12-.2; W=2.9; v=V3(0,1.05,.5); lv=np.linalg.norm(v); m.face('cloth',V3(x0,y0-1.05,zz-.55),V3(1,0,0),v/lv,W,lv,ac,(0,0),1,lambda x,y:.35); m.face('cloth',V3(x0+W,y0-1.05,zz-.555),V3(-1,0,0),v/lv,W,lv,tuple(np.array(ac)*.6)); m.face('cloth',V3(x0,y0-1.05,zz-.8),V3(1,0,0),V3(0,0,1),W,.25,ac,(0,0),1,lambda x,y:.5)
            pr('desk',e1-1.2,-e2+2.2,math.pi/2)
            for k in range(3): x=-e1+1.3+k*2.1; pr(str(r.choice(['rack','rack','shelves'])),x,e2-.35,0,0,1.1); lt(x,e2-.4,1.0,'loja'); pr('rack',x,.4+r.uniform(-.2,.2),r.choice([0,math.pi]),0,1.05); lt(x,.4,.55,'loja')
            for k in range(4): pr(str(r.choice(['cardboard','crate_a','trashbag','cans','water'])),r.uniform(-e1+.6,e1-.6),r.uniform(-e2+.8,e2-1),r.uniform(0,6))
            lt(e1-1.2,-e2+2.2,.82,'loja')
            parapet(m,w,d,zt,.75,t,mo,col,tc)
            if r.random()<.7: m.cyl('carpaint',(w*.2,d*.2,zt+.15),(w*.2,d*.2,zt+1.25),.72,.8,14,(.25,.42,.60)); m.cyl('carpaint',(w*.2,d*.2,zt+1.25),(w*.2,d*.2,zt+1.45),.84,.3,14,(.25,.42,.60))
            for k in range(int(r.integers(1,4))): m.props.append(['aircon',float(r.uniform(-w*.35,w*.35)),d/2+.3,H+.6+3.2*(k%max(fl-1,1)),0,.8])
        else:
            y1=float(r.uniform(-.2,.6)); xd=float(r.uniform(-.2,.2))*w
            def part(a,b_,op): 
                aa,u,n=wall(m,a,b_,0,H,.12,[op],'plaster_in','plaster_in',ic,ic,False); door(m,aa,u,n,op,.12,wc,None)
            L=w-2*t; part((-w/2+t,y1),(w/2-t,y1),(L*.5+xd-.45,L*.5+xd+.45,0,2.1)); D2=d/2-t-y1-.12; part((xd*.2+.9,y1+.12),(xd*.2+.9,d/2-t),(.35,1.2,0,2.1))
            # sala
            pr(str(r.choice(['sofa_a','sofa_b'])),-e1+.65,-e2/2-.3,-math.pi/2 if False else math.pi/2); pr('armchair',-e1+2.3,y1-.75,.4+math.pi); pr('tv',e1-.45,-e2/2,-math.pi/2,.8); pr('cabinet',e1-.4,-e2/2,-math.pi/2,0,.95); pr('dinner',.4,-e2/2-.1,r.uniform(0,.5)); pr('chair',.4,-e2/2+.75,.2); pr('chair',1.3,-e2/2-.2,1.9); lt(.4,-e2/2-.1,.78,'casa'); lt(e1-.45,-e2/2+.5,1.15,'casa')
            # quarto / cozinha
            pr('bed',-e1+1.1,e2-.6,0); pr('shelves',-e1+.3,y1+.6,math.pi/2); lt(-e1+.35,y1+.6,.6,'casa'); pr('stove',e1-.45,e2-.4,0); pr('table',e1-.7,y1+.95,math.pi/2,0,.6); lt(e1-.7,y1+1.0,.62,'cozinha'); pr('cans',e1-.6,y1+1.3,0,.6)
            for k in range(3): pr(str(r.choice(['cardboard','trashbag','plastic_chair','crate_a'])),r.uniform(-e1+.6,e1-.6),r.uniform(-e2+.7,e2-.7),r.uniform(0,6))
            if r.random()<.72: gable(m,w,d,H+.12,float(r.uniform(.42,.55)),.5,'tile' if r.random()<.8 else 'zinc',C((1,.95,.9)),(.5,.42,.36),'x',mo,col,so)
            else: parapet(m,w,d,H+.12,.7,t,mo,col,tc)
    elif st=='igreja':
        col=(.95,.93,.87); bl=(.42,.55,.68); h=6.4; ops=[[(w/2-1.1,w/2+1.1,0,3.4)],[(q*d/5-.45,q*d/5+.45,2.4,4.6) for q in(1,2,3,4)],[],[(q*d/5-.45,q*d/5+.45,2.4,4.6) for q in(1,2,3,4)]]
        for i in range(4):
            a,u,n=wall(m,P[i],P[(i+1)%4],0,h,.45,ops[i],'plaster_old','plaster_in',col,(.88,.86,.8),True,(1.0,bl),i*3)
            for o in ops[i]:
                if i==0: door(m,a,u,n,o,.45,(.30,.40,.52),1.5,bl); x0,x1,v0,v1=o
                else: window(m,a,u,n,o,.45,(.30,.40,.52),bl,'ok' if r.random()<.5 else 'broken')
            for x in(0,LN[i]): m.box('plaster',a+u*x+V3(0,0,h/2)+n*.03,(.28,.09,h/2),bl,np.array([u,n,V3(0,0,1)]),.35)
            m.box('plaster',a+u*LN[i]/2+V3(0,0,h-.12)+n*.07,(LN[i]/2+.15,.12,.12),bl,np.array([u,n,V3(0,0,1)]),.4)
        gable(m,w,d,h,.62,.35,'tile',(1,.94,.9),(.4,.34,.3),'y','plaster_old',col,1)
        # frontão + torre
        for k,(hw,z0,z1) in enumerate(((w/2+.1,h,h+1.4),(w/2-1.4,h+1.4,h+2.8),(w/2-2.9,h+2.8,h+4.1),(w/2-4.4,h+4.1,h+5.1))): m.box('plaster_old',(0,-d/2-.1,(z0+z1)/2),(hw,.28,(z1-z0)/2),col,None,.25); m.box('plaster',(0,-d/2-.1,z1),(hw+.1,.36,.08),bl,None,.4)
        m.box('wood',(0,-d/2-.1,h+6.0),(.06,.06,.95),(.3,.25,.2)); m.box('wood',(0,-d/2-.1,h+6.35),(.42,.06,.06),(.3,.25,.2))
        m.cyl('glass',(0,-d/2-.30,h+1.2),(0,-d/2-.40,h+1.2),.75,.75,12,(1,1,1)); 
        tx,ty,tw=-w/2-1.95,-d/2+1.9,1.9; T=[(tx-tw,ty-tw),(tx+tw,ty-tw),(tx+tw,ty+tw),(tx-tw,ty+tw)]; m.box('conc',(tx,ty,-.55),(tw+.1,tw+.1,.5),(.8,.78,.74),None,.5)
        for i in range(4):
            for z,hh,op in((0,5.,[(1.5,2.3,2,3.6)] if i==0 else []),(5,4.4,[(1.5,2.3,1.2,3.)] if i%2==0 else []),(9.4,3.8,[(1.05,2.75,.7,3.0)])):
                a,u,n=wall(m,T[i],T[(i+1)%4],z,hh,.35,op,'plaster_old','plaster_in',col,col,True,(1.0,bl) if z==0 else None,i*2+z)
                if z<9:
                    for o in op: window(m,a,u,n,o,.35,(.3,.4,.52),bl,'ok',False)
                m.box('plaster',a+u*tw+V3(0,0,hh)+n*.08,(tw+.2,.14,.13),bl,np.array([u,n,V3(0,0,1)]),.4)
        for i in range(4): a=T[i];b_=T[(i+1)%4]; e=.35; f_=lambda p:V3(tx+(p[0]-tx)*(1+e/tw),ty+(p[1]-ty)*(1+e/tw),13.2); m.quad('tile',[f_(a),f_(b_),V3(tx,ty,16.6),V3(tx,ty,16.6)],[(0,0),(4.5,0),(2.2,4.1),(2.2,4.1)],(1,.94,.9),g=(.3,.3,.1,.1))
        m.box('wood',(tx,ty,17.2),(.05,.05,.7),(.3,.25,.2)); m.box('wood',(tx,ty,17.45),(.32,.05,.05),(.3,.25,.2)); m.cyl('metal',(tx,ty,10.9),(tx,ty,11.8),.55,.3,12,(.7,.55,.3)); m.box('wood',(tx,ty,11.95),(tw-.3,.09,.09),(.4,.3,.25))
        m.face('floor_t',V3(-w/2+.45,-d/2+.45,0),V3(1,0,0),V3(0,1,0),w-.9,d-.9,(1,1,1),(0,0),3,lambda x,y:.2)
        for k in range(7):
            for sx in(-1,1):
                if r.random()<.12: continue
                y=-d/2+5+k*2.1+r.uniform(-.1,.1); an=r.uniform(-.06,.06) if r.random()<.8 else r.uniform(-.5,.5); R=rotz(an); c=V3(sx*3.1,y,0); wd=(.55,.42,.32)
                m.box('wood',c+V3(0,0,.45),(1.9,.2,.025),wd,R); m.box('wood',c+R[1]*-.2+V3(0,0,.7),(1.9,.02,.22),wd,R)
                for q in(-1.7,1.7): m.box('wood',c+R[0]*q+V3(0,0,.25),(.04,.2,.22),wd,R)
        m.box('conc',(0,d/2-3,.12),(w/2-.6,2.4,.12),(.8,.78,.74)); m.box('wood',(0,d/2-2.6,.72),(1.4,.45,.48),(.6,.45,.35)); m.box('wood',(0,d/2-.6,3.2),(.09,.06,1.3),(.35,.25,.18)); m.box('wood',(0,d/2-.6,3.7),(.7,.06,.09),(.35,.25,.18)); m.loot+=[[0,d/2-2.6,1.24,'medico'],[-3,d/2-3.2,.3,'militar'],[3,d/2-3.2,.3,'medico']]
        m.props+=[['medbox',.6,d/2-2.6,1.2,.4,1],['bed',-4,d/2-3.2,.24,0,1],['bed',4,d/2-3.4,.24,math.pi,1]]
    elif st=='posto':
        red=(.52,.10,.07); wh=(.86,.84,.78); cy=-d/2+4.2; hx,hy,z0=8.6,3.9,4.7
        m.box('conc',(0,cy,-.03),(w/2,4.4,.07),(.82,.81,.78),None,.35)
        for x in(-5.6,5.6):
            for y in(-2.2,2.2): m.cyl('conc',(x,cy+y,0),(x,cy+y,z0),.24,.24,12,wh,False,.35)
            m.box('conc',(x,cy,.12),(.75,2.9,.12),(.8,.78,.72),None,.5)
            for y in(-1.15,1.15): # bombas
                m.box('carpaint',(x,cy+y,.95),(.42,.3,.72),red,None,.3); m.box('carpaint',(x,cy+y,1.86),(.47,.34,.2),wh,None,.3); m.box('glass',(x,cy+y,1.32),(.30,.31,.16),(.4,.4,.4)); m.cyl('metal',(x+.46,cy+y,1.5),(x+.62,cy+y+.12,.5),.018,.018,5,(.1,.1,.1),False); m.box('metal',(x+.47,cy+y,1.2),(.05,.05,.12),(.15,.15,.15))
        m.box('plaster',(0,cy,z0+.36),(hx,hy,.34),wh,None,.35)
        for zz,cc,h in((z0+.20,red,.10),(z0+.56,red,.12)): m.box('carpaint',(0,cy,zz),(hx+.03,hy+.03,h),cc,None,.35,'+z-z')
        for x in(-4,0,4): m.box('glass',(x,cy,z0+.01),(.9,.25,.015),(1,1,1))
        sign(m,8,V3(0,cy-hy-.05,z0+.38),2.6,V3(1,0,0),V3(0,-1,0))
        # totem
        tx=-w/2+.4; ty=-d/2-1.2; [m.box('carpaint',(tx+sx*.95,ty,2.6),(.09,.12,2.6),red,None,.3) for sx in(-1,1)]; m.box('carpaint',(tx,ty,4.6),(1.05,.14,.62),red,None,.3); sign(m,8,V3(tx,ty-.16,4.6),1.9,V3(1,0,0),V3(0,-1,0)); 
        for k,cc in enumerate((wh,(.7,.68,.6),wh,(.7,.68,.6))): m.box('plaster',(tx,ty,3.6-k*.55),(.86,.1,.24),cc,None,.45)
        # loja
        sw,sd_,sy=11.,6.,d/2-3.; q=[(-sw/2,sy-sd_/2),(sw/2,sy-sd_/2),(sw/2,sy+sd_/2),(-sw/2,sy+sd_/2)]; m.box('conc',(0,sy,-.45),(sw/2+.1,sd_/2+.1,.44),(.8,.78,.74),None,.5)
        opz=[[(.8,3.6,.6,2.4),(4.,5.1,0,2.3),(5.5,10.2,.6,2.4)],[],[(8.,8.95,0,2.1)],[(2.4,3.6,1.1,2.2)]]
        for i in range(4):
            a,u,n=wall(m,q[i],q[(i+1)%4],0,3.4,t,opz[i],'plaster_old','plaster_in',wh,(.8,.8,.76),True,(.55,red),i*3)
            for o in opz[i]:
                if o[2]<.1: door(m,a,u,n,o,t,(.45,.46,.44),1.5)
                else: window(m,a,u,n,o,t,(.45,.46,.44),None,str(r.choice(['broken','boards','ok'])))
        parm=[(0,sy-sd_/2+.05,sw/2+.1,.14),(0,sy+sd_/2-.05,sw/2+.1,.14)]; [m.box('carpaint',(x,y,3.62),(a,b_,.24),red,None,.35) for x,y,a,b_ in parm]; [m.box('carpaint',(sx*(sw/2-.05),sy,3.62),(.14,sd_/2-.1,.24),red,None,.35) for sx in(-1,1)]
        m.face('conc',V3(-sw/2,sy-sd_/2,3.45),V3(1,0,0),V3(0,1,0),sw,sd_,(.7,.7,.68),(0,0),3,lambda x,y:.4); m.face('floor_t',V3(-sw/2+t,sy-sd_/2+t,0),V3(1,0,0),V3(0,1,0),sw-2*t,sd_-2*t,(1,1,1),(0,0),3,lambda x,y:.3); m.face('plaster_in',V3(-sw/2+t,sy+sd_/2-t,3.),V3(1,0,0),V3(0,-1,0),sw-2*t,sd_-2*t,(.8,.8,.78))
        for k in range(3): x=-3.6+k*2.4; m.props.append(['rack',x,sy+.3,0,math.pi/2,1.]); m.loot.append([x,sy+.3,1.,'loja'])
        m.props+=[['desk',3.9,sy+1.6,0,0,1],['shelves',4.8,sy-1.,0,-math.pi/2,1.1],['lpg',-sw/2-.6,sy-1.5,0,0,1],['lpg',-sw/2-.6,sy-1.,0,1,1],['tyre',sw/2+.6,sy-1.8,0,0,1],['tyre',sw/2+.7,sy-1.1,0,.6,1],['barrel_a',sw/2+.8,sy,0,0,1]]; m.loot+=[[3.9,sy+1.6,.82,'ferramenta'],[5.6,cy+2.6,.28,'ferramenta']]
    elif st=='tenda':
        ol=(.40,.42,.27); hh,rg=1.7,2.75; L_=math.hypot(w/2+.25,(rg-hh)*(1+.25/(w/2)))
        for sx in(-1,1):
            lo=V3(sx*(w/2+.25),sx*d/2*-1 if sx>0 else d/2,hh-.12); lo=V3(sx*(w/2+.25),(-d/2 if sx>0 else d/2),hh-.12); u=V3(0,sx,0); v=V3(-sx*(w/2+.25),0,rg-hh+.12); lv=np.linalg.norm(v); m.face('cloth',lo,u,v/lv,d,lv,ol,(0,0),1.5,lambda x,y:.3*math.exp(-y/.5)); m.face('cloth',lo+u*d,-u,v/lv,d,lv,(.3,.31,.2))
            o=V3(sx*w/2,(-d/2 if sx>0 else d/2),0); m.face('cloth',o,u,V3(0,0,1),d,hh,ol,(0,0),1.5,lambda x,y:.7*math.exp(-y/.5)); m.face('cloth',o+u*d,-u,V3(0,0,1),d,hh,(.3,.31,.2))
            for y in np.linspace(-d/2,d/2,4): m.cyl('wood',(sx*(w/2+.05),y,0),(sx*(w/2+.05),y,hh),.035,.035,6,(.6,.55,.45),False); m.cyl('metal',(sx*(w/2+.2),y,hh-.1),(sx*(w/2+1.5),y,0),.012,.012,4,(.5,.5,.45),False)
        for y,sg in((-d/2,-1),(d/2,1)):
            x0=.9 if sg<0 else 0
            for sx in(-1,1):
                a=[V3(sx*w/2,y,0),V3(sx*x0,y,0),V3(sx*x0,y,rg-(rg-hh)*x0/(w/2)),V3(sx*w/2,y,hh)]; k=[(abs(p[0]),p[2]) for p in a]
                for inv in(0,1): p=a[::-1] if inv else a; m.quad('cloth',p,[(q[0]*1.,q[2]) for q in p],ol if not inv else (.3,.31,.2),g=(.3,.3,.1,.1))
        m.face('wood',V3(-w/2,-d/2,.0),V3(1,0,0),V3(0,1,0),w,d,(.6,.55,.5),(0,0),3,lambda x,y:.4)
        m.props+=[['bed',-w/2+.7,d/2-1.4,0,math.pi/2,1],['bed',w/2-.7,d/2-1.4,0,math.pi/2,1],['milcrate',-w/2+.8,-1,0,math.pi/2,1],['milcrate_b',w/2-.8,-1.2,0,math.pi/2,1],['desk',w/2-.9,.9,0,math.pi/2,.9]]; m.loot+=[[w/2-.9,.9,.75,'medico'],[-w/2+.8,-1,.36,'militar'],[w/2-.8,-1.2,.5,'militar']]
    elif st=='galpao':
        h=5.6; mo='brick' if b['id']%2 else 'conc'; ops=[[(w/2-2.4,w/2+2.4,0,4.2),(2,4.5,3.6,4.8),(w-4.5,w-2,3.6,4.8)],[(q*d/4-1.2,q*d/4+1.2,3.6,4.8) for q in(1,2,3)],[(w*.7,w*.7+1,0,2.15)],[(q*d/4-1.2,q*d/4+1.2,3.6,4.8) for q in(1,2,3)]]
        for i in range(4):
            a,u,n=wall(m,P[i],P[(i+1)%4],0,h,.3,ops[i],mo,mo,(.92,.9,.88),(.8,.79,.77),True,None,i*3)
            for o in ops[i]:
                if o[2]>3: window(m,a,u,n,o,.3,(.35,.38,.36),None,str(r.choice(['ok','broken'])))
                elif i==2: door(m,a,u,n,o,.3,(.35,.42,.40),1.4)
                else: m.face('shutter',a+u*o[0]-n*.1+V3(0,0,3.3),u,V3(0,0,1),4.8,.9,(.8,.8,.8)); m.box('metal',a+u*w/2+V3(0,0,3.3)-n*.1,(2.4,.04,.05),(.5,.5,.5))
            for q in range(int(LN[i]/4)+1): m.box('conc',a+u*min(q*4+.2,LN[i]-.2)+n*.08+V3(0,0,h/2),(.2,.12,h/2),(.85,.83,.8),np.array([u,n,V3(0,0,1)]),.35)
        gable(m,w,d,h,.24,.4,'zinc',(1,1,1),(.4,.4,.4),'x' if w>d else 'x',mo,(.92,.9,.88),2)
        m.face('floor_c',V3(-w/2+.3,-d/2+.3,0),V3(1,0,0),V3(0,1,0),w-.6,d-.6,(1,1,1),(0,0),4,lambda x,y:.25)
        for x in np.arange(-w/2+4,w/2-3,4): m.box('metal',(x,0,h+.1),(.06,d/2-.3,.08),(.45,.42,.4)); [m.box('metal',(x,sy*d/4,h+.1+d*.06),(.05,d/4*1.02,.05),(.45,.42,.4),np.array([V3(1,0,0),V3(0,.972,-.235*sy),V3(0,.235*sy,.972)])) for sy in(-1,1)]
        for k in range(26):
            x,y=r.uniform(-w/2+1.2,w/2-1.2),r.uniform(-d/2+1.2,d/2-1)
            if abs(x)<2.2 and y<d/4: continue
            m.props.append([str(r.choice(['milcrate','crate_a','crate_b','barrel_a','barrel_b','rack','tyre','cardboard','milcrate_b','generator','lpg'])),x,y,0,float(r.choice([0,math.pi/2]))+r.normal(0,.1),1.])
        m.loot+=[[r.uniform(-w/3,w/3),r.uniform(-d/3,d/3),.05,str(r.choice(['militar','ferramenta']))] for _ in range(6)]
    elif st in('quartel','celeiro','serraria','hangar','controle','farol','bunker'): special(m,b,st,w,d,r,so,P,LN)
    return m
AX=np.eye(3)
def deck(m,mat,x0,x1,y0,y1,z,col,up=1,g=.25,step=3):
    if up>0: m.face(mat,V3(x0,y0,z),V3(1,0,0),V3(0,1,0),x1-x0,y1-y0,col,(x0,y0),step,lambda x,y:g)
    else: m.face(mat,V3(x0,y1,z),V3(1,0,0),V3(0,-1,0),x1-x0,y1-y0,col,(x0,y0),step,lambda x,y:g)
def special(m,b,st,w,d,r,so,P,LN):
    U3=lambda u,n:np.array([u,n,V3(0,0,1)]); pr=lambda n,x,y,ry=0.,z=0.,s=1.:m.props.append([n,float(x),float(y),float(z),float(ry),float(s)]); ch=lambda *a:str(r.choice(list(a)))
    if st=='quartel':
        h=3.3; olive=(.50,.54,.42); cr=(.80,.79,.70); ops=[]
        for i in range(4):
            L=LN[i]; lng=L==max(w,d); k=int(L/3.2)
            o=[(L*(q+.5)/k-.6,L*(q+.5)/k+.6,1.05,2.35) for q in range(k)] if lng else [(L/2-.6,L/2+.6,0,2.2),(L*.17-.5,L*.17+.5,1.05,2.35),(L*.83-.5,L*.83+.5,1.05,2.35)]; o.sort()
            a,u,n=wall(m,P[i],P[(i+1)%4],0,h,.22,o,'plaster_old','plaster_in',cr,(.72,.76,.68),True,(1.0,olive),so+i*3)
            for q in o:
                if q[2]<.1: door(m,a,u,n,q,.22,(.30,.36,.28),float(r.uniform(.6,1.9)),olive)
                else: window(m,a,u,n,q,.22,(.36,.40,.34),None,ch('ok','ok','broken','boards'))
            if not lng: m.box('conc',a+u*L/2+n*.7+V3(0,0,-.1),(1.1,.7,.07),(.8,.78,.74),U3(u,n),.4); m.box('conc',a+u*L/2+n*.75+V3(0,0,2.5),(1.2,.75,.05),(.8,.78,.74),U3(u,n),.4)
        deck(m,'floor_t',-w/2+.22,w/2-.22,-d/2+.22,d/2-.22,0,(.85,.86,.80)); deck(m,'plaster_in',-w/2+.22,w/2-.22,-d/2+.22,d/2-.22,h,(.8,.8,.76),-1)
        gable(m,w,d,h,.32,.55,'zinc',(.86,.90,.84),(.4,.42,.36),'x' if w>d else 'y','plaster_old',cr,so)
        lx=w>d; n=int((max(w,d)-5)/2.6)
        for k in range(n):
            t=-max(w,d)/2+3.2+k*2.6
            for sd in(-1,1):
                if r.random()<.14: continue
                q=sd*(min(w,d)/2-1.35); x,y=(t,q) if lx else (q,t); pr('bed',x,y,(math.pi/2 if lx else 0)+(math.pi if sd>0 else 0)+r.normal(0,.05)); 
                if r.random()<.6: x,y=(t+1.2,sd*(min(w,d)/2-.6)) if lx else (sd*(min(w,d)/2-.6),t+1.2); pr(ch('milcrate_b','cabinet','milcrate_b','crate_b'),x,y,0 if lx else math.pi/2,0,.8); m.loot.append([float(x),float(y),.6,'militar'])
        for k in range(6): pr(ch('trashbag','cardboard','chair','plastic_chair','cans'),r.uniform(-w/2+2,w/2-2),r.uniform(-d/2+2,d/2-2),r.uniform(0,6))
    elif st in('celeiro','serraria'):
        serr=st=='serraria'; h=3.6 if not serr else 4.6; cw=(.62,.50,.42) if not serr else (.70,.62,.54); red=(.72,.30,.22)
        for i in range(4):
            if serr and i in(0,1): # aberto: pilares e viga
                a=V3(*P[i],0); q=V3(*P[(i+1)%4],0); u=(q-a)/LN[i]; n=V3(u[1],-u[0],0); k=max(2,int(LN[i]/4.6))
                for j in range(k+1): m.box('wood',a+u*(.15+(LN[i]-.3)*j/k)-n*.1+V3(0,0,h/2),(.14,.14,h/2),cw,U3(u,n),.35)
                m.box('wood',a+u*LN[i]/2-n*.1+V3(0,0,h-.16),(LN[i]/2,.1,.16),cw,U3(u,n),.25); continue
            L=LN[i]; o=[(L/2-1.7,L/2+1.7,0,3.0)] if i in(0,2) and not serr else []
            a,u,n=wall(m,P[i],P[(i+1)%4],0,h,.08,o,'wood','wood',red if not serr and b['seed']%2 else cw,cw,True,None,so+i*3)
            k=int(L/2.4)
            for j in range(k+1):
                x=min(max(L*j/k,.1),L-.1)
                if any(q[0]-.05<x<q[1]+.05 for q in o): continue
                m.box('wood',a+u*x+n*.04+V3(0,0,h/2),(.08,.05,h/2),cw,U3(u,n),.35)
            for q in o: # portão de correr
                di=1 if r.random()<.5 else -1; off_=float(r.uniform(1.6,3.3))*di; m.box('wood',a+u*(L/2+off_)+n*.12+V3(0,0,1.52),(1.7,.035,1.5),(.55,.42,.34),U3(u,n),.35); m.box('metal',a+u*L/2+n*.12+V3(0,0,3.12),(3.4,.03,.04),(.35,.34,.32),U3(u,n)); m.box('wood',a+u*(L/2+off_)+n*.165+V3(0,0,1.52),(2.15,.012,.07),(.45,.35,.28),np.array([(u*3.3+V3(0,0,2.7))/4.264,n,np.cross((u*3.3+V3(0,0,2.7))/4.264,n)]))
        gable(m,w,d,h,.5 if not serr else .36,.6,'zinc' if serr or r.random()<.6 else 'tile',(1,.96,.92),(.42,.34,.28),'x' if w>d else 'y','wood',red if not serr and b['seed']%2 else cw,so)
        deck(m,'floor_c',-w/2+.1,w/2-.1,-d/2+.1,d/2-.1,0,(.86,.78,.68))
        for k in range(int(max(w,d)/4)+1):
            t=-max(w,d)/2+.3+(max(w,d)-.6)*k/int(max(w,d)/4); R=np.eye(3) if w<d else np.array([V3(0,1,0),V3(-1,0,0),V3(0,0,1)]); c=V3(0,t,h) if w<d else V3(t,0,h); m.box('wood',c,(min(w,d)/2-.1,.08,.1),cw,R,.2)
        if serr: # bancada da serra, pilhas de tábuas
            m.box('wood',(0,0,.78),(1.0,4.2,.06),(.7,.6,.5)); [m.box('wood',(sx*.85,y,.38),(.07,.07,.38),(.6,.5,.42)) for sx in(-1,1) for y in(-3.8,-1.3,1.3,3.8)]; m.cyl('zinc',(-.015,0,.86),(.015,0,.86),.62,.62,20,(.95,.95,.95)); m.box('metal',(1.4,.3,.45),(.35,.5,.45),(.32,.42,.34))
            for k in range(7):
                x,y=r.uniform(-w/2+2,w/2-2),r.uniform(-d/2+2.5,d/2-2.5)
                if abs(x)<2.2: x+=3.2*np.sign(x+.01)
                if abs(x)>w/2-1: continue
                nl=int(r.integers(3,8)); an=r.normal(0,.05)
                for j in range(nl): m.box('wood',(x+r.normal(0,.03),y,.1+j*.13),(.62,1.8,.045),(.95,.80,.62),rotz(an+r.normal(0,.015)),.15)
            for k in range(6): pr(ch('barrel_a','crate_a','tyre','log','log','jerrycan'),r.uniform(-w/2+1,w/2-1),r.uniform(-d/2+1,d/2-1),r.uniform(0,6))
        else:
            for k in range(9): # fardos
                x=float(r.choice([-1,1]))*(w/2-1.1-.1*r.random()); y=r.uniform(-d/2+1.6,d/2-1.6); m.box('cloth',(x,y,.32+.6*(k%2)*(r.random()<.5)),(.62,.42,.31),(.72,.60,.32),rotz(r.normal(0,.2)),.35)
            for k in range(8): x=r.uniform(-w/2+1,w/2-1); pr(ch('crate_a','barrel_b','tyre','jerrycan','crate_b','cardboard'),x if abs(x)>1.8 else x+2.4,r.uniform(-d/2+1.4,d/2-1.4),r.uniform(0,6))
        for k in range(3): m.loot.append([float(r.uniform(-w/3,w/3)),float(r.uniform(-d/3,d/3)),.05,'ferramenta'])
    elif st=='hangar':
        R_=w/2; sq=.72; N_=18; A=[(-R_*math.cos(t),R_*sq*math.sin(t)) for t in np.linspace(0,math.pi,N_+1)]; ol=(.62,.66,.58); th=.12
        L=0
        for i in range(N_):
            (x0,z0),(x1,z1)=A[i],A[i+1]; q=math.hypot(x1-x0,z1-z0); n=V3(-(z1-z0),0,(x1-x0))/q; n=n if n@V3(x0+x1,0,z0+z1)>0 else -n; v=V3(x1-x0,0,z1-z0)/q
            for y0 in np.arange(-d/2,d/2-.1,6): 
                k=[(L,y0),(L,y0+6),(L+q,y0+6),(L+q,y0)]; p=[V3(x0,y0+6,z0),V3(x0,y0,z0),V3(x1,y0,z1),V3(x1,y0+6,z1)]; gg=(.5,.5,.35,.35) if i in(0,N_-1) else (.2,)*4; m.quad('zinc',[c+n*th for c in p],[(y0+6,L),(y0,L),(y0,L+q),(y0+6,L+q)],ol,g=gg); m.quad('zinc',p[::-1],[(y0+6,L+q),(y0,L+q),(y0,L),(y0+6,L)],(.50,.52,.48),g=(.25,)*4)
            for y0 in np.linspace(-d/2+.2,d/2-.2,6): m.box('metal',V3((x0+x1)/2,y0,(z0+z1)/2)-n*.09,(q/2+.02,.06,.09),(.36,.38,.34),np.array([v,V3(0,1,0),np.cross(v,V3(0,1,0))]),.2)
            L+=q
        for sy,op in((1,None),(-1,5.6)): # tímpanos
            y=sy*d/2
            for i in range(N_):
                (x0,z0),(x1,z1)=A[i],A[i+1]; lo=op if op and abs((x0+x1)/2)<R_-2.4 else 0
                if min(z0,z1)<=lo: continue
                p=[V3(x0,y,lo),V3(x1,y,lo),V3(x1,y,z1),V3(x0,y,z0)]; k=[(x0,lo),(x1,lo),(x1,z1),(x0,z0)]
                f,bk=(p,k),(p[::-1],k[::-1]); f,bk=(f,bk) if sy<0 else (bk,f); m.quad('zinc',f[0],f[1],(.56,.60,.52),g=(.45,.45,.15,.15)); m.quad('zinc',[c-V3(0,sy*.05,0) for c in bk[0]],bk[1],(.46,.48,.44),g=(.4,.4,.2,.2))
        for sx,o in((-1,r.uniform(.2,.9)),(1,r.uniform(.05,.8))): # portas corrediças
            for j in range(2): x=sx*(R_-2.4-2.5-(1-o)*(2.6+j*4.2)*.9); m.box('zinc',(x,-d/2-.12-.1*j,2.75),(2.5,.05,2.75),(.52,.56,.48),None,.4); [m.box('metal',(x+q,-d/2-.19-.1*j,2.75),(.05,.03,2.75),(.34,.36,.32)) for q in(-2.4,0,2.4)]
        m.box('metal',(0,-d/2-.15,5.62),(R_-2,.16,.10),(.34,.36,.32)); deck(m,'floor_c',-w/2+.1,w/2-.1,-d/2,d/2,0,(.92,.92,.9),1,.25,4)
        for k in range(24):
            x,y=r.uniform(-w/2+2,w/2-2),r.uniform(-d/2+3,d/2-1.5)
            if abs(x)<6 and y<5: continue
            pr(ch('milcrate','milcrate','milcrate_b','ammo_box','generator','barrel_a','crate_b','rack','jerrycan','tyre'),x,y,float(r.choice([0,math.pi/2]))+r.normal(0,.1))
        pr('van',r.uniform(-4,4),r.uniform(-3,4),r.uniform(1.2,1.9)); m.loot+=[[float(r.uniform(-9,9)),float(r.uniform(4,12)),.4,'militar'] for _ in range(6)]
    elif st=='controle':
        h=4*3.1; cr=(.82,.81,.74); ol=(.46,.50,.40); q=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
        for f in range(4):
            for i in range(4):
                o=[(w*.5-.55,w*.5+.55,0,2.15)] if f==0 and i==0 else [(w*.5-.9,w*.5+.9,1.1,2.2)] if (f+i)%2 else []
                a,u,n=wall(m,q[i],q[(i+1)%4],f*3.1,3.1,.25,o,'conc','plaster_in',cr,(.72,.74,.68),True,(1.,ol) if f==0 else None,so+i)
                for k in o:
                    if k[2]<.1: door(m,a,u,n,k,.25,(.3,.36,.28),1.5,ol)
                    else: window(m,a,u,n,k,.25,(.36,.40,.34),None,ch('ok','broken'))
                m.box('conc',a+u*w/2+V3(0,0,3.05)+n*.05,(w/2+.08,.07,.09),(.7,.69,.62),U3(u,n),.4)
        nst=16; sw=1.25 # escada em volta das paredes: 4 lances por andar
        In=w/2-.25; z=0.
        for f in range(4):
            for i in range(4):
                a=V3([-1,1,1,-1][i]*In,[-1,-1,1,1][i]*In,0); u=[V3(1,0,0),V3(0,1,0),V3(-1,0,0),V3(0,-1,0)][i]; nn=V3(-u[1],u[0],0)
                if f==0 and i==0: continue
                rise=3.1/4 if f else 3.1/3; run=2*In-2*sw; k=5
                for j in range(k): zz=z+rise*(j+1)/k; m.box('conc',a+u*(sw+run*(j+.5)/k)+nn*sw/2+V3(0,0,zz-.09),(run/k/2,sw/2,.09),(.78,.77,.72),U3(u,nn),.3)
                z+=rise; m.box('conc',a+u*(2*In-sw/2)+nn*sw/2+V3(0,0,z-.09),(sw/2,sw/2,.09),(.78,.77,.72),U3(u,nn),.3); m.box('metal',a+u*(sw+run/2)+nn*(sw-.03)+V3(0,0,z-rise/2+.92),(math.hypot(run,rise)/2,.02,.025),(.35,.37,.33),np.array([(u*run+V3(0,0,rise))/math.hypot(run,rise),nn,np.cross((u*run+V3(0,0,rise))/math.hypot(run,rise),nn)]))
        deck(m,'floor_t',-In,In,-In,In,0,(.85,.85,.8))
        # laje do mirante com vão da escada + cabine envidraçada
        e=w/2+.9; hole=(e-In,e-In+sw+.05,e-In,e+In-sw); m.face('conc',V3(-e,-e,h),V3(1,0,0),V3(0,1,0),2*e,2*e,(.8,.79,.74),(0,0),3,lambda x,y:.3,[hole]); m.face('conc',V3(-e,e,h-.2),V3(1,0,0),V3(0,-1,0),2*e,2*e,(.7,.69,.64),(0,0),3,lambda x,y:.4,[(hole[0],hole[1],2*e-hole[3],2*e-hole[2])])
        for i in range(4): u=[V3(1,0,0),V3(0,1,0),V3(-1,0,0),V3(0,-1,0)][i]; n=V3(u[1],-u[0],0); m.box('conc',n*e+V3(0,0,h-.1),(e,.06,.12),(.72,.71,.65),U3(u,n),.4); m.box('metal',n*(e-.05)+V3(0,0,h+1.05),(e,.025,.025),(.35,.37,.33),U3(u,n)); [m.box('metal',n*(e-.05)+u*t+V3(0,0,h+.5),(.02,.02,.55),(.35,.37,.33)) for t in np.linspace(-e+.05,e-.05,8)]
        c=w/2-.1
        for i in range(4):
            u=[V3(1,0,0),V3(0,1,0),V3(-1,0,0),V3(0,-1,0)][i]; n=V3(u[1],-u[0],0); o=[(.35,c-.6,.85,2.5),(c+.6 if i else c+1.35,2*c-.35,.85,2.5)]; o+=[(c-.5,c+.5,0,2.15)] if i==0 else []; o=sorted(o); o=o if i else [(.35,c-1.35,.85,2.5),(c-.5,c+.5,0,2.15),(c+1.35,2*c-.35,.85,2.5)]
            a,uu,nn=wall(m,(n*c-u*c)[:2],(n*c+u*c)[:2],h+.01,2.9,.12,o,'conc','plaster_in',cr,(.7,.72,.66),True,None,i)
            for k in o:
                if k[2]>.1: window(m,a,uu,nn,k,.12,(.32,.36,.30),None,ch('ok','ok','broken'))
        e2=w/2+.5; m.box('conc',(0,0,h+3.0),(e2,e2,.12),(.74,.73,.67),None,.4); m.cyl('metal',(1,1,h+3.1),(1,1,h+7.5),.05,.02,6,(.6,.2,.15),False); m.cyl('metal',(-1.4,.6,h+3.1),(-1.4,.6,h+4.6),.04,.04,6,(.5,.5,.46),False); m.cyl('metal',(-1.4,.6,h+4.3),(-1.1,.3,h+4.6),.1,.6,12,(.6,.6,.56))
        pr('desk',1.2,-2.6,math.pi,h+.02); pr('radio',1.2,-2.6,math.pi,h+.80); pr('chair',1.1,-1.6,.3,h+.02); pr('desk',2.4,1.6,math.pi/2,h+.02); m.loot+=[[1.8,-2.6,h+.85,'militar']]
    elif st=='farol':
        rd_,wh=(.60,.14,.10),(.88,.87,.82); H_=21.; n=20; ra=lambda z:2.9-1.15*z/H_; m.cyl('conc',(0,0,-1.),(0,0,.35),4.2,4.0,n,(.78,.77,.72),True,.5)
        for k in range(6): z0,z1=.35+k*(H_-.35)/6,.35+(k+1)*(H_-.35)/6; m.cyl('plaster_old',(0,0,z0),(0,0,z1),ra(z0),ra(z1),n,wh if k%2 else rd_,False,.35)
        for k in range(4): z=3.8+k*4.6; a=k*1.7; di=V3(math.cos(a),math.sin(a),0); u=V3(-di[1],di[0],0); m.box('plaster',di*(ra(z)-.02)+V3(0,0,z),(.42,.14,.65),wh,U3(u,di),.4); m.box('glass',di*(ra(z)+.10)+V3(0,0,z),(.28,.04,.5),(.4,.4,.4),U3(u,di))
        m.box('plaster',(0,-ra(1)-.05,1.35),(.85,.4,1.25),wh,None,.4); m.box('pwood',(0,-ra(1)-.44,1.28),(.5,.03,1.0),(.30,.40,.52),None,.3); m.box('conc',(0,-3.9,.12),(1.,.6,.12),(.8,.78,.74),None,.4)
        m.cyl('conc',(0,0,H_-.5),(0,0,H_),1.7,2.9,n,wh,False,.35); m.cyl('conc',(0,0,H_),(0,0,H_+.18),2.95,2.95,n,(.75,.74,.7))
        for k in range(24): a=k/24*2*math.pi; m.box('metal',(2.82*math.cos(a),2.82*math.sin(a),H_+.68),(.018,.018,.5),(.3,.31,.3))
        for z in(.65,1.18): 
            for k in range(24): a=(k+.5)/24*2*math.pi; m.box('metal',(2.80*math.cos(a),2.80*math.sin(a),H_+z),(.37,.018,.02),(.3,.31,.3),rotz(a+math.pi/2))
        m.cyl('plaster_old',(0,0,H_+.18),(0,0,H_+1.1),1.5,1.5,14,rd_,False); m.cyl('glass',(0,0,H_+1.1),(0,0,H_+3.),1.35,1.35,14,(.9,.9,.9),False); m.cyl('metal',(0,0,H_+1.2),(0,0,H_+2.7),.42,.42,10,(.85,.75,.45))
        for k in range(7): a=k/7*2*math.pi; m.box('metal',(1.38*math.cos(a),1.38*math.sin(a),H_+2.05),(.03,.03,.95),(.25,.26,.25))
        m.cyl('metal',(0,0,H_+3.),(0,0,H_+4.2),1.75,.12,14,rd_); m.cyl('metal',(0,0,H_+4.2),(0,0,H_+5.6),.05,.02,5,(.3,.3,.3),False)
    elif st=='bunker':
        F=b['F']; h=2.75; cc=(.80,.80,.76); ci=(.66,.70,.64); t=.4; hx,hy=7.,9.; g_=(.42,.46,.36)
        def iw(a,q,ops=()): return wall(m,a,q,0,h,.24,list(ops),'plaster_in','plaster_in',ci,ci,True,(1.1,g_))
        # casca (só por dentro) e piso
        q=[(-hx,-hy),(hx,-hy),(hx,hy),(-hx,hy)]
        for i in range(4):
            o=[(hx-.65,hx+.65,0,2.15)] if i==0 else []; a,u,n=wall(m,q[i],q[(i+1)%4],0,h,t,o,'conc','plaster_in',cc,ci,True,None,i*4)
            if o: door(m,a,u,n,o[0],t,(.34,.38,.32),None); hg=a+u*(hx-.62)-n*.30; di=u*math.cos(1.9)-n*math.sin(1.9); nn=np.cross(V3(0,0,1),di); c=hg+di*.62+V3(0,0,1.05); m.box('metal',c,(.62,.05,1.03),(.36,.42,.34),np.array([di,nn,V3(0,0,1)]),.35); [m.box('metal',c+V3(0,0,z)+nn*s_*.06,(.56,.02,.05),(.28,.32,.27),np.array([di,nn,V3(0,0,1)])) for z in(-.7,0,.7) for s_ in(-1,1)]; [m.cyl('metal',c+nn*s_*.05+di*.2,c+nn*s_*.14+di*.2,.17,.17,12,(.55,.20,.15)) for s_ in(-1,1)]
        deck(m,'floor_c',-hx+t,hx-t,-hy+t,hy-t,0,(.86,.87,.82),1,.3); deck(m,'conc',-hx+t,hx-t,-hy+t,hy-t,h,(.7,.7,.66),-1,.4)
        o=lambda a:[(a-.55,a+.55,0,2.1)]; X_=hx-t
        iw((-1.2,-hy+t),(-1.2,hy-t),o(4.)+o(11.8)); iw((1.44,hy-t),(1.44,-hy+t),o(5.2)+o(13.)); iw((-X_,-1.),(-1.44,-1.)); iw((1.44,1.5),(X_,1.5))
        for y in np.linspace(-hy+1.2,hy-1.2,6): m.box('conc',(.0,y,h-.12),(1.3,.14,.12),(.66,.66,.62),None,.3)
        for x in(-.95,1.0): m.cyl('metal',(x,-hy+t,h-.32),(x,hy-t,h-.32),.07,.07,7,(.45,.30,.22),False)
        for y in(-5,0,5): m.box('glass',(0,y,h-.27),(.12,.5,.03),(1,1,1))
        # salas: dormitório, enfermaria, arsenal, rádio
        for k in range(3): pr('bed',-5.6+k*0,-7.4+k*2.1,0); pr('milcrate_b',-3.4,-7.9+k*2.2,math.pi/2)
        for k in range(4): pr(ch('rack','steelshelf','rack'),-5.9,.6+k*2.0,math.pi/2); m.loot.append([-5.8,.6+k*2.,1.,'militar'])
        for k in range(4): pr(ch('milcrate','ammo_box','milcrate_b'),-3.0+r.uniform(-.3,.3),1.2+k*1.9,r.normal(0,.2)); m.loot.append([-3.,1.2+k*1.9,.55,'militar'])
        pr('desk',5.6,-7.6,math.pi/2); pr('radio',5.7,-7.5,-math.pi/2,.78); pr('chair',4.6,-7.4,1.4); pr('tv',5.8,-5.6,-math.pi/2,.0); pr('cabinet',5.9,-3.6,-math.pi/2); pr('generator',5.2,-.4,.1); pr('jerrycan',4.2,-.2,.5); pr('barrel_a',5.9,.7,0)
        pr('bed',5.0,3.2,0); pr('bed',5.0,5.6,0); pr('medbox',2.6,8.0,.3); pr('shelves',5.9,7.9,-math.pi/2); m.loot+=[[5.8,7.9,1.,'medico'],[2.6,7.9,.4,'medico'],[5.5,-7.8,.85,'militar']]
        for k in range(5): pr(ch('cans','trashbag','cardboard','crate_a'),r.uniform(-.8,1.),r.uniform(-7,8),r.uniform(0,6))
        # rampa com muros de arrimo
        y0,y1=-hy,-hy-10.4; n=11; W=1.7
        for i in range(n): a=y0+(y1-y0)*i/n; zz=F*max(i-.5,0)/(n-1.); m.box('conc',(0,(a+a+(y1-y0)/n)/2,zz-.4 if i else -.4),(W,abs(y1-y0)/n/2+.001,.4),(.82,.81,.76),None,.35)
        for k in range(n*2): 
            pass
        for sx in(-1,1):
            u=V3(0,-1,0) if sx<0 else V3(0,1,0); L=abs(y1-y0); y_=y0 if sx<0 else y1; nrm_=V3(-sx,0,0); m.face('conc',V3(sx*W,y0 if sx>0 else y1,0) if False else V3(sx*W,y0 if sx>0 else y1,0),V3(0,-1,0) if sx>0 else V3(0,1,0),V3(0,0,1),L,F+.35,cc,(so,0),2,lambda x,y:.3+.3*math.exp(-y/.8)); m.box('conc',(sx*(W+.14),(y0+y1)/2,F+.38),(.16,L/2+.1,.05),cc,None,.4)
        m.face('conc',V3(-W,y0-.02,h-.02),V3(1,0,0),V3(0,0,1),2*W,F-h+.9,cc,(0,0),2,lambda x,y:.4); m.box('conc',(0,y0-.45,F+.75),(W+.4,.5,.12),(.72,.71,.66),None,.5); m.box('metal',(0,y0-.05,2.38),(.55,.03,.14),(.62,.52,.20))
        # aterro com folhas cobrindo o poço (bordas mergulham no terreno)
        ax=np.array([-13.,-11.,-9.,-7.,-5.,-3.4,-W-.28,W+.28,3.4,5.,7.,9.,11.,13.]); ay=np.array([y1-3.2,y1-1.2,y1,-17.,-14.5,-12.,-10.,-hy-.55,-7.,-4.5,-2.,.5,3.,5.5,8.,10.5,12.6,14.6])
        nz=np.random.default_rng(b['seed']+1); bump=nz.normal(0,.05,(len(ax),len(ay)))
        def zt(i,j):
            x,y=ax[i],ay[j]; e=max(abs(x)-8.6,y-10.2,-(y+9.)); k=max(0.,min(1.,1-e/4.2)); k=k*k*(3-2*k); edge=max(abs(x)-10.5,y-12.,-(y-(y1-1.))); z=F+.03+1.05*k+bump[i,j]
            if abs(x)<2.2 and y<=-hy+.0: z=F+.36+(.45 if y>-10.1 else 0)
            return z-(max(0,edge)*.16)
        for i in range(len(ax)-1):
            for j in range(len(ay)-1):
                if ax[i]>=-W-.3 and ax[i+1]<=W+.3 and ay[j+1]<=-hy-.5: continue
                p=[V3(ax[i],ay[j],zt(i,j)),V3(ax[i+1],ay[j],zt(i+1,j)),V3(ax[i+1],ay[j+1],zt(i+1,j+1)),V3(ax[i],ay[j+1],zt(i,j+1))]; m.quad('g_forest',p,[(c[0],c[1]) for c in p],(.80,.78,.62),g=(.1,)*4)
