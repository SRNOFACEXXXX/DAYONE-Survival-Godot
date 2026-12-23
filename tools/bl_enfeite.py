"""Objetos das cenas do colapso: barricada, avisos, mural, malas, varal, covas, lonas, macas, fogueira, tapume... -- [nome...] -> game/a/props + src_assets/meta_m_<nome>.json (texturas: tools/enfeite_tex.py)"""
import bpy,sys,os,json,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_props import export,O,R,reset,ao,tris
from mathutils import Vector as Ve,Matrix as Mx
cel=lambda i,m=.004:(i%4/4+m,1-(i//4+1)/4+m,(i%4+1)/4-m,1-(i//4)/4-m)
class K:
    def __init__(s): s.V=[];s.F=[];s.U=[];s.M=[];s.S=[];s.mt=[]
    def m(s,n):
        if n not in s.mt: s.mt.append(n)
        return s.mt.index(n)
    def f(s,P,uv,mat,liso=False): k=len(s.V); s.V+=[tuple(p) for p in P]; s.F.append(tuple(range(k,k+len(P)))); s.U+=uv; s.M.append(s.m(mat)); s.S.append(liso)
    def cx(s,c,t,rot=(0,0,0),mat='wood',uv=None,g=.9): # caixa centrada; tábua: fibra no lado maior; uv=célula de panos
        X=Mx.Translation(Ve(c))@(Mx.Rotation(rot[2],4,'Z')@Mx.Rotation(rot[1],4,'Y')@Mx.Rotation(rot[0],4,'X')); a,b,d=[v/2 for v in t]; L=max(range(3),key=lambda i:t[i]); o=rnd.random(),rnd.random()
        for q in(((-a,-b,-d),(a,-b,-d),(a,-b,d),(-a,-b,d)),((a,b,-d),(-a,b,-d),(-a,b,d),(a,b,d)),((a,-b,-d),(a,b,-d),(a,b,d),(a,-b,d)),((-a,b,-d),(-a,-b,-d),(-a,-b,d),(-a,b,d)),((-a,-b,d),(a,-b,d),(a,b,d),(-a,b,d)),((-a,b,-d),(a,b,-d),(a,-b,-d),(-a,-b,-d))):
            if uv is None: U=[(sum(p[i] for i in range(3) if i!=L)*g+o[0],p[L]*g+o[1]) for p in q]
            else: x0,y0,x1,y1=cel(uv); e=max(t); fx=[i for i in range(3) if max(p[i] for p in q)-min(p[i] for p in q)>1e-6] or [0]; fx=(fx+fx)[:2]; U=[(x0+(x1-x0)*(.5+p[fx[0]]/e*.98),y0+(y1-y0)*(.5+p[fx[1]]/e*.98)) for p in q]
            s.f([X@Ve(p) for p in q],U,mat)
    def tubo(s,P,r,n=6,mat='metal',uv=None,tampa=True): # tubo por pontos; r número ou lista
        P=[Ve(p) for p in P]; A=[]; r=r if isinstance(r,(list,tuple)) else [r]*len(P); L=0; D0=None
        for i,p in enumerate(P):
            d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); u=d.cross(Ve((0,0,1)) if abs(d.z)<.9 else Ve((1,0,0))).normalized() if D0 is None else (D0-d*D0.dot(d)).normalized(); D0=u; w=d.cross(u); L+=(p-P[i-1]).length if i else 0; A.append(([p+u*math.cos(k*6.2832/n)*r[i]+w*math.sin(k*6.2832/n)*r[i] for k in range(n)],L))
        def q(k,l): 
            if uv is None: return (k/n*.35,l*.9)
            x0,y0,x1,y1=cel(uv); return (x0+(x1-x0)*k/n,y0+(y1-y0)*min(1,l/max(L,.01)))
        for (a,l0),(b,l1) in zip(A,A[1:]):
            for k in range(n): j=(k+1)%n; s.f([a[k],a[j],b[j],b[k]],[q(k,l0),q(k+1,l0),q(k+1,l1),q(k,l1)],mat,True)
        if tampa: s.f(A[0][0][::-1],[q(k,0) for k in range(n)],mat); s.f(A[-1][0],[q(k,L*.2) for k in range(n)],mat)
    def grade(s,fn,nu,nv,mat,uv,dup=False,rep=1.): # superfície fn(u,v)
        x0,y0,x1,y1=cel(uv) if isinstance(uv,int) else uv
        for i in range(nu):
            for j in range(nv):
                q=[(i/nu,j/nv),((i+1)/nu,j/nv),((i+1)/nu,(j+1)/nv),(i/nu,(j+1)/nv)]; P=[Ve(fn(*a)) for a in q]; U=[(x0+(x1-x0)*a,y0+(y1-y0)*b) for a,b in q]; s.f(P,U,mat,True)
                if dup: n=(P[1]-P[0]).cross(P[3]-P[0]).normalized()*.004; s.f([p-n for p in P[::-1]],U[::-1],mat,True)
    def papel(s,c,w,h,uv,rot=(0,0,0),mat='avisos',dz=.0,n=3): # folha de frente para -y, canto solto
        X=Mx.Translation(Ve(c))@(Mx.Rotation(rot[2],4,'Z')@Mx.Rotation(rot[0],4,'X')@Mx.Rotation(rot[1],4,'Y')); e=rnd.uniform(.0,.05); l=rnd.choice((0,1)); s.grade(lambda u,v:X@Ve(((u-.5)*w,-.004-dz-e*max(0,abs(u-l)*2-1.3)*(1.2-v)*2,(v-.5)*h)),n,2,mat,uv)
    def chao(s,w,l,uv,z=.015,nl=2): s.grade(lambda u,v:((u-.5)*w,(v-.5)*l,z),1,nl,'avisos',uv)
def pedra(k,c,r,mat='f_lapide',ach=.7,uv=None):
    P=[(0,0,-1)]+[(math.cos(a*1.2566)*.9,math.sin(a*1.2566)*.9,-.4) for a in range(5)]+[(math.cos(a*1.2566+.63)*.92,math.sin(a*1.2566+.63)*.92,.4) for a in range(5)]+[(0,0,.95)]; g=rnd.uniform(0,6.28); J=[Ve(p)*rnd.uniform(.8,1.15) for p in P]; J=[Ve(((p.x*math.cos(g)-p.y*math.sin(g))*r+c[0],(p.x*math.sin(g)+p.y*math.cos(g))*r+c[1],p.z*r*ach+c[2])) for p in J]; F=[]
    for a in range(5): b=(a+1)%5; F+=[(0,1+b,1+a),(1+a,1+b,6+a),(1+b,6+b,6+a),(6+a,6+b,11)]
    o=rnd.random(),rnd.random()
    if mat=='panos': x0,y0,x1,y1=cel(13,.03); [k.f([J[i] for i in f],[(x0+(x1-x0)*(.5+P[i][0]*.12),y0+(y1-y0)*(.5+P[i][1]*.12+P[i][2]*.1)) for i in f],mat,True) for f in F]; return
    for f in F: s_=[(P[i][0]*.12+P[i][2]*.07+o[0],P[i][1]*.12+P[i][2]*.1+o[1]) for i in f]; k.f([J[i] for i in f],s_,mat,True)
def monte(k,w,l,h,mat='panos',g=.55,nu=8,nv=8,x=0,y=0,esc=(.06,.52)): # leira de terra revolvida
    N={}
    def fn(u,v):
        q=(round(u*nu),round(v*nv)); a,b=u*2-1,v*2-1; b_=max(0,1-abs(a)**2.6)*max(0,1-abs(b)**3.4)
        if q not in N: N[q]=rnd.uniform(-1,1)
        return (x+a*w/2*(1+N[q]*.05*b_),y+b*l/2*(1+N[q]*.03),h*b_**.55*(1+N[q]*.16)-.06*(1-b_)-.02)
    for i in range(nu):
        for j in range(nv): q=[(i/nu,j/nv),((i+1)/nu,j/nv),((i+1)/nu,(j+1)/nv),(i/nu,(j+1)/nv)]; P=[Ve(fn(*a)) for a in q]; x0,y0,x1,y1=cel(13,.02); e=.66/max(w,l); k.f(P,[(x0+(x1-x0)*(.5+(p_[0]-x)*e+(p_[2] if p_[0]>x else -p_[2])*e*.62),y0+(y1-y0)*(.5+(p_[1]-y)*e+(p_[2] if p_[1]>y else -p_[2])*e*.62)) for p_ in P],mat,True)
def trapo(k,c,w,l,uv,ondas=.06,n=6,mat='panos',z0=.02): # pano caído, amassado
    N=[[rnd.random() for _ in range(n+1)] for _ in range(n+1)]; g=rnd.uniform(0,6.28)
    def fn(u,v):
        i,j=round(u*n),round(v*n); b=min(u,v,1-u,1-v)*2; x=(u-.5)*w*(1-.25*N[i][j]*(1-b)); y=(v-.5)*l*(1-.25*N[j][i]*(1-b)); return (c[0]+x*math.cos(g)-y*math.sin(g),c[1]+x*math.sin(g)+y*math.cos(g),c[2]+z0+ondas*(N[i][j]*.5+b)*(.4+.6*N[j][i]))
    k.grade(fn,n,n,mat,uv)
def mala(k,w=.62,d=.24,h=.44,uv=4,deita=False,aberta=False,x=0,y=0,g=0,alca=True): # mala com quinas, frisos, alça
    X=Mx.Translation((x,y,0))@Mx.Rotation(g,4,'Z')@(Mx.Translation((0,0,d/2))@Mx.Rotation(math.pi/2,4,'X')@Mx.Translation((0,0,-h/2)) if deita else Mx.Identity(4)); c=.05; b=len(k.V)
    def anel(z,e): W,D=w/2-e,d/2-e; q=c*.8; return [(-W+q,-D,z),(W-q,-D,z),(W,-D+q,z),(W,D-q,z),(W-q,D,z),(-W+q,D,z),(-W,D-q,z),(-W,-D+q,z)]
    A=[anel(.0,.035),anel(.03,0),anel(h-.03,0),anel(h,.035)]; x0,y0,x1,y1=cel(uv,.01); per=2*(w+d); acc=[0]
    for i in range(8): p,q=A[1][i],A[1][(i+1)%8]; acc.append(acc[-1]+math.dist(p,q)/per)
    for a_,b_ in zip(A,A[1:]):
        for i in range(8): j=(i+1)%8; k.f([X@Ve(v) for v in(a_[i],a_[j],b_[j],b_[i])],[(x0+(x1-x0)*t,y0+(y1-y0)*(.1+.8*z/h)) for t,z in((acc[i],a_[i][2]),(acc[i+1],a_[j][2]),(acc[i+1],b_[j][2]),(acc[i],b_[i][2]))],'panos')
    for q,r in((A[3],0),(A[0],1)): k.f([X@Ve(v) for v in(q if not r else q[::-1])],[(x0+(x1-x0)*(.5+v[0]/w*.9),y0+(y1-y0)*(.5+v[1]/w*.9)) for v in(q if not r else q[::-1])],'panos')
    for sx in(-.3,.3): # cintas e fecho
        for yy in(-1,1): P=[(sx*w-.018,yy*(d/2+.006),.02),(sx*w+.018,yy*(d/2+.006),.02),(sx*w+.018,yy*(d/2+.006),h-.01),(sx*w-.018,yy*(d/2+.006),h-.01)]; P=P if yy<0 else P[::-1]; k.f([X@Ve(v) for v in P],[(cel(15)[0]+a,cel(15)[1]+b) for a,b in((0,0),(.03,0),(.03,.2),(0,.2))],'panos')
        P=[(sx*w-.018,-d/2-.006,h+.006),(sx*w+.018,-d/2-.006,h+.006),(sx*w+.018,d/2+.006,h+.006),(sx*w-.018,d/2+.006,h+.006)]; k.f([X@Ve(v) for v in P],[(cel(15)[0]+a,cel(15)[1]+b) for a,b in((0,0),(.03,0),(.03,.1),(0,.1))],'panos')
    if alca: k.tubo([X@Ve(p) for p in((-.09,0,h),(-.08,0,h+.05),(.08,0,h+.05),(.09,0,h))],.013,5,'trim')
def cruz(k,x,y,h=1.05,inc=.06,pano=False,gira=0,torto=0): # cruz de duas tábuas amarradas
    c=math.cos(gira),math.sin(gira); k.cx((x,y,h/2-.12),(.075,.03,h+.24),(inc,torto,gira)); k.cx((x-c[1]*0+math.sin(torto)*h*.2,y-.03-math.sin(inc)*h*.22,h*.70),(.52,.028,.07),(inc,torto+rnd.uniform(-.08,.08),gira))
    for a in(-1,1): k.cx((x+math.sin(torto)*h*.2,y-.03-math.sin(inc)*h*.22,h*.70),(.012,.075,.15),(inc,a*.8,gira),'panos',11)
    if pano: k.grade(lambda u,v:(x-.22+.16*u,y-.055-.03*math.sin(u*5+v*2),h*.70+.03-.42*v+.02*math.sin(u*6)),3,4,'panos',10)
def placa(k,w,h,alt,uv,inc=0.,n=4,tab='wood'): # tábuas com pintura, dois pés
    for x in(-w*.38,w*.38): k.cx((x,.045,(alt+h)/2-.12),(.08,.07,alt+h+.2))
    for j in range(n): e=h/n; k.cx((rnd.uniform(-.02,.02),0,alt+e*(j+.5)),(w+rnd.uniform(-.05,.05),.028,e-.012),(0,rnd.uniform(-.012,.012),0),tab)
    if uv is not None: k.papel((0,-.02,alt+h/2),w*.94,h*.95,uv,n=1)
def raio_varal(k,xs,itens,h=1.75,L=5.2):
    for s in(-1,1): k.tubo([(s*L/2,0,-.3),(s*L/2+s*.05,0,h+.16)],.045,6,'wood'); k.tubo([(s*L/2+s*.05,0,h+.05),(s*(L/2+.95),0,.0)],.008,4,'panos',11)
    flecha=lambda x:h-.20*(1-(2*x/L)**2); P=[(-L/2+L*i/8,0,flecha(-L/2+L*i/8)) for i in range(9)]; k.tubo(P,.007,4,'panos',11)
    for x,cl,w,hh in itens:
        mt,cl=('panos',cl-100) if cl>=100 else ('avisos',cl); v0=rnd.uniform(-1,1)*.10; k.grade(lambda u,v:(x+(u-.5)*w,.012*math.sin(u*9+x)+(1-v)*(v0+.05*math.sin(u*7+x*3)),flecha(x+(u-.5)*w)-hh*(1-v)+.015),4,4,mt,cl,mt=='panos')
        for u in(-.32,.32): k.cx((x+u*w,0,flecha(x+u*w)+.01),(.012,.03,.07))
T={}
def P_(f): T[f.__name__]=f; return f
@P_
def barricada(k): # porta velha, tábuas cruzadas e cavaletes: 3 m
    for x in(-1.15,.1,1.2):
        for s in(-1,1): k.cx((x+rnd.uniform(-.05,.05),s*.34,.58),(.09,.06,1.42),(s*.52,rnd.uniform(-.1,.1),0))
    for z,y,g,L in((.36,-.52,.03,2.9),(.66,-.37,-.07,3.1),(.93,-.22,.05,2.7),(1.2,-.1,-.03,3.),(.5,.46,.10,2.8),(.92,.24,-.05,2.6)): k.cx((rnd.uniform(-.1,.1),y,z),(L,.032,.17),(-.5 if y<0 else .5,g,0))
    k.cx((.62,-.76,.62),(1.0,.045,1.35),(-.42,.12,.05),'pwood'); k.cx((-.95,-.72,.5),(.16,.035,1.7),(-.5,.75,0)); k.cx((-.7,.72,.46),(.15,.035,1.8),(.62,-.85,0)); k.cx((1.2,.7,.4),(1.25,.10,.95),(.62,.0,-.1))
    for a in(-.9,-.2,.4,1.05): k.tubo([(a,-.45,.85),(a+rnd.uniform(-.1,.1),-1.02,1.18)],[.032,.006],5,'wood') # estacas pontudas
@P_
def barricada_b(k): # móveis: porta deitada, estrado, tábuas soltas
    k.cx((0,.1,.55),(2.1,.05,.9),(-.32,.04,0),'wood'); k.cx((.35,-.32,.42),(.9,.04,2.),(-.62,1.35,.1),'pwood')
    for i in range(7): k.cx((-.9+i*.3,.42,.62),(.11,.022,1.35),(.42,.02*i-.05,0))
    for z in(.25,1.0): k.cx((0,.40+.2*(1-z),z),(2.1,.05,.07),(.42,0,0))
    for x,g in((-.8,.9),(.1,-1.1),(.9,.7)): k.cx((x,-.55,.3),(1.7,.03,.14),(-.6,g,.1))
@P_
def aviso_v(k): placa(k,2.3,1.35,.55,4,n=5)
@P_
def aviso_m(k): placa(k,1.5,1.5,.75,5,n=5,tab='pwood')
@P_
def aviso_s(k): placa(k,1.7,1.25,.7,6,n=5)
@P_
def aviso_barco(k): placa(k,1.6,1.3,.7,7,n=5)
@P_
def mural(k): # painel dos desaparecidos, com velas e papéis no chão
    placa(k,3.0,1.45,.65,None,n=6); k.cx((0,-.06,2.24),(3.3,.42,.03),(.22,0,0),'zinc'); 
    for x in(-1.14,1.14): k.cx((x,-.02,2.14),(.06,.3,.06))
    y=[(-1.2,1.72,0),(-.72,1.78,2),(-.26,1.66,1),(.22,1.76,0),(.70,1.70,3),(1.17,1.76,1),(-1.0,1.10,1),(-.52,1.16,0),(-.02,1.04,3),(.45,1.14,0),(.93,1.08,2),(1.28,1.2,0),(-1.33,1.2,2)]
    for i,(x,z,c) in enumerate(y): e=rnd.uniform(.86,1.06); k.papel((x,-.02-.003*i,z),.40*e,.56*e,c,(0,rnd.uniform(-.11,.11),0))
    for _ in range(11): x,yy=rnd.uniform(-1.3,1.3),rnd.uniform(-.62,-.22); h=rnd.uniform(.04,.16); k.tubo([(x,yy,0),(x,yy,h)],.024,6,'panos',11)
    for x,cl in((-.5,7),(.75,10)): trapo(k,(x,-.42,0),.34,.24,cl,.06,3)
    k.papel((.1,-.33,.13),.20,.27,0,(-.35,.1,.2),n=1); k.papel((-.95,-.4,.13),.20,.27,1,(-.35,-.1,-.2),n=1)
@P_
def cartaz_a(k): # presos em poste: tábua fina com dois papéis
    k.cx((0,.015,1.62),(.56,.018,.82),(0,.02,0),'pwood'); k.papel((-.02,0,1.64),.46,.66,2,(0,.03,0)); k.papel((.06,-.012,1.10),.36,.5,0,(0,-.06,0))
    for z in(1.36,1.88): k.cx((0,.09,z),(.20,.17,.03),(0,0,0),'trim')
@P_
def cartaz_b(k):
    k.papel((0,-.004,1.72),.40,.56,3,(0,-.03,0)); k.cx((0,.01,1.72),(.44,.012,.60),(0,-.03,0),'pwood'); k.papel((.02,-.02,1.18),.38,.54,1,(0,.07,0)); k.cx((0,.012,1.2),(.36,.012,.5),(0,.05,0),'pwood')
    for z in(1.3,1.8): k.cx((0,.09,z),(.20,.17,.03),(0,0,0),'trim')
@P_
def freada(k): k.chao(1.75,2.5,8,.012,1)
@P_
def rastro(k): k.chao(.95,1.5,9,.012,1)
@P_
def cinza(k): k.chao(3.4,3.4,10,.014,1)
@P_
def papeis(k): k.chao(2.3,2.3,11,.014,1)
@P_
def cova_a(k):
    monte(k,.98,2.15,.36); cruz(k,.03,.98,1.1,-.05,True)
    for i in range(7): pedra(k,(rnd.choice((-1,1))*rnd.uniform(.42,.52),rnd.uniform(-1,.9),.03),rnd.uniform(.07,.13))
@P_
def cova_b(k): # mais velha: baixa, cruz torta, pá fincada
    monte(k,.92,2.05,.24); cruz(k,-.05,1.0,.95,-.10,False,.12,.16); pa(k,.62,-.55,.12)
    for i in range(4): pedra(k,(rnd.uniform(-.5,.5),rnd.uniform(-1.05,1),.08),rnd.uniform(.05,.10))
@P_
def cova_c(k): # pequena
    monte(k,.66,1.15,.24,nu=7,nv=7); cruz(k,0,.55,.68,-.04,False); trapo(k,(.05,-.05,.22),.34,.42,7,.05,4)
    for a in range(9): t=a/9*6.283; pedra(k,(math.cos(t)*.40,math.sin(t)*.62,.02),rnd.uniform(.05,.08))
def pa(k,x,y,t=.1): k.tubo([(x,y,.12),(x+t,y+.03,1.12)],.017,6,'wood'); k.cx((x-.02,y,.02),(.21,.02,.30),(0,t,0),'trim'); k.tubo([(x+t-.07,y+.03,1.13),(x+t+.07,y+.03,1.13)],.016,5,'wood')
@P_
def terra(k): # monte solto da cova aberta, com pá
    monte(k,2.0,1.6,.50,nu=9,nv=9); monte(k,1.1,1.3,.36,nu=6,nv=6,x=.75,y=-.55); pa(k,-.45,.35,.16)
    for i in range(16): t=rnd.uniform(0,6.28); q=rnd.uniform(.75,1.25); pedra(k,(math.cos(t)*q*.95,math.sin(t)*q*.8,.03),rnd.uniform(.05,.12),'panos') if i%2 else pedra(k,(math.cos(t)*q*.95,math.sin(t)*q*.8,.03),rnd.uniform(.05,.11))
@P_
def varal_a(k): raio_varal(k,0,((-1.85,12,.72,.74),(-1.05,13,.66,1.0),(-.05,14,1.15,1.05),(1.0,15,.60,.88),(1.85,12,.60,.62)))
@P_
def varal_b(k): raio_varal(k,0,((-1.7,101,1.25,1.15),(-.55,15,.46,.66),(.1,15,.42,.6),(1.55,111,1.1,1.0)),1.8)
@P_
def mala_a(k): mala(k,uv=4)
@P_
def mala_b(k): mala(k,.70,.26,.48,5,True); mala(k,.44,.18,.32,3,False,x=.62,y=.12,g=.5)
@P_
def mala_c(k): # aberta e revirada
    for s,yy in((0,.0),(1,.47)):
        g=.14 if s else 0; X=Mx.Translation((0,yy,0))@Mx.Rotation(-g*3,4,'X'); w,l,h=.66,.44,.13
        for c,t in(((0,0,.012),(w,l,.02)),((0,-l/2,h/2),(w,.02,h)),((0,l/2,h/2),(w,.02,h)),((-w/2,0,h/2),(.02,l,h)),((w/2,0,h/2),(.02,l,h))): b=len(k.V); k.cx(c,t,(0,0,0),'panos',4); k.V[b:]=[tuple(X@Ve(v)) for v in k.V[b:]]
    trapo(k,(-.1,.02,.07),.55,.4,0,.09,4); trapo(k,(.18,-.02,.09),.4,.36,11,.10,4); trapo(k,(.1,-.55,0),.8,.6,2,.07,5); trapo(k,(-.55,-.35,0),.6,.5,7,.07,5); k.papel((.45,-.5,.03),.2,.26,0,(-1.45,0,.6),n=1)
@P_
def roupas(k): trapo(k,(0,0,0),1.1,.8,2,.10); trapo(k,(.55,.35,0),.8,.7,0,.09); trapo(k,(-.5,.3,0),.7,.7,10,.09); trapo(k,(.1,-.55,0),.9,.55,1,.08); trapo(k,(.1,.1,.09),.6,.5,6,.10,5)
def cano(k,P,r=.016): k.tubo(P,r,6,'trim')
@P_
def maca(k): # cama de campanha com lençol sujo e cobertor
    for s in(-1,1): cano(k,[(-.98,s*.34,.44),(.98,s*.34,.44)]); [cano(k,[(x,s*.34,.44),(x+.22,-s*.30,0)]) for x in(-.75,.0,.55)]
    k.grade(lambda u,v:(-.95+1.9*u,(v-.5)*.70,.455-.045*math.sin(v*math.pi)),6,4,'panos',14); k.grade(lambda u,v:(-.93+1.45*u,(v-.5)*.74,.475-.03*math.sin(v*math.pi)-(.10*max(0,abs(v-.5)*2-.8)*5)),6,6,'avisos',14); N=[rnd.random() for _ in range(80)]
    k.grade(lambda u,v:(.15+.78*u+.06*v,(v-.5)*.86,.52+.05*N[round(u*5)*7+round(v*6)]-.24*max(0,abs(v-.5)*2-.7)*3.3*.5),5,6,'panos',3); k.grade(lambda u,v:(-.92+.32*u,(v-.5)*.5,.47+.10*math.sin(u*math.pi)**.6*math.sin(v*math.pi)**.5),4,5,'panos',11)
@P_
def soro(k): # suporte de soro com bolsa e mangueira
    cano(k,[(0,0,.04),(0,0,1.82)],.012); cano(k,[(-.13,0,1.78),(0,0,1.82),(.13,0,1.78)],.008)
    for a in range(4): cano(k,[(0,0,.09),(math.cos(a*1.57+.4)*.27,math.sin(a*1.57+.4)*.27,.02)],.012)
    k.tubo([(-.13,0,1.74),(-.13,0,1.71),(-.13,0,1.52),(-.13,0,1.46)],[.012,.055,.06,.014],7,'lens'); k.tubo([(-.13,0,1.46),(-.10,-.05,1.0),(.05,-.16,.62),(.18,-.30,.5)],.005,4,'lens')
@P_
def lona_a(k): # toldo de lona verde em quatro paus, um lado mais baixo e embarrigado
    C=((-2.4,-1.8,2.25),(2.4,-1.8,2.35),(2.45,1.8,1.7),(-2.45,1.8,1.62)); N=[rnd.uniform(-1,1) for _ in range(120)]
    for x,y,z in C: k.tubo([(x,y,-.35),(x+rnd.uniform(-.04,.04),y,z+.12)],.045,6,'wood'); s=1 if x>0 else -1; t=1 if y>0 else -1; k.tubo([(x,y,z+.02),(x+s*.75,y+t*.7,.0)],.007,4,'panos',11)
    def fn(u,v): z=(C[0][2]*(1-u)+C[1][2]*u)*(1-v)+(C[3][2]*(1-u)+C[2][2]*u)*v; b=16*u*(1-u)*v*(1-v); return (-2.42+4.84*u,-1.8+3.6*v,z-.34*b-.05*abs(math.sin(u*9.42))*(1-b)+.02*N[round(u*8)*7+round(v*6)])
    k.grade(fn,8,6,'panos',9,True); k.grade(lambda u,v:(-2.42+4.84*u,1.8+.25*v*(1+.4*math.sin(u*11)),fn(u,1)[2]-1.45*v+.02),8,3,'panos',9,True)
@P_
def lona_b(k): # barraca de lona azul em cima de uma corda
    for y in(-1.35,1.35): k.tubo([(0,y,-.2),(0,y,1.42)],.035,6,'wood'); k.tubo([(0,y,1.36),(0,y*1.75,0)],.007,4,'panos',11)
    k.tubo([(0,-1.35,1.36),(0,1.35,1.36)],.008,4,'panos',11)
    for s in(-1,1): k.grade(lambda u,v:((s*1.25*(1-v)+0*v)+s*.12*math.sin(v*3.14)*-1,-1.3+2.6*u,.03+1.34*v-.10*math.sin(v*3.14)*(1+.5*math.sin(u*8))),6,4,'panos',8,True); [k.cx((s*1.27,y,.03),(.05,.05,.2),(0,s*.4,0)) for y in(-1.2,0,1.2)]
    k.grade(lambda u,v:((u-.5)*1.5,-1.05+2.1*v,.02+.03*math.sin(u*9)*math.sin(v*8)),4,4,'panos',6); trapo(k,(-.3,.3,.03),.7,1.2,3,.14); trapo(k,(.35,.8,.03),.5,.36,11,.16,4)
@P_
def leito(k): # colchonete, cobertor e trouxa de roupa como travesseiro
    k.cx((0,0,.045),(.72,1.85,.08),(0,0,0),'panos',1); trapo(k,(.05,-.35,.08),.85,1.25,3,.10); k.grade(lambda u,v:((u-.5)*.5,.62+.32*v,.09+.13*math.sin(u*3.14)**.5*math.sin(v*3.14)**.6),5,4,'panos',10)
@P_
def fogueira(k):
    for i in range(11): t=i/11*6.283+rnd.uniform(-.1,.1); r=rnd.uniform(.46,.54); pedra(k,(math.cos(t)*r,math.sin(t)*r,.05),rnd.uniform(.11,.16))
    for i in range(6): t=i*1.05+rnd.uniform(-.2,.2); k.tubo([(math.cos(t)*rnd.uniform(.36,.6),math.sin(t)*.42,.05),(math.cos(t+3)*.12,math.sin(t+3)*.12,rnd.uniform(.16,.24))],[.045,.03],6,'panos',12)
    k.grade(lambda u,v:((u-.5)*.9,(v-.5)*.9,.02+.05*math.sin(u*3.14)*math.sin(v*3.14)),3,3,'avisos',(.60,.36,.65,.40)); 
    for s in(-1,1): k.tubo([(s*.75,.05,-.1),(s*.62,.0,.95)],.022,5,'wood'); 
    k.tubo([(-.72,.0,.93),(.72,.0,.95)],.02,5,'wood'); k.tubo([(0,0,.92),(0,0,.66)],.005,4,'trim'); k.tubo([(0,0,.40),(0,0,.42),(0,0,.62)],[.10,.13,.135],9,'trim')
@P_
def tapume(k): # porta pregada por fora
    for z,g,L in((.22,.05,1.42),(.52,-.07,1.36),(.86,.03,1.5),(1.18,-.03,1.38),(1.52,.09,1.46),(1.86,-.04,1.4)): k.cx((rnd.uniform(-.04,.04),-.02,z),(L,.03,.17),(0,g,0))
    k.cx((0,-.055,1.05),(.16,.03,2.35),(0,.48,0)); k.cx((.05,-.085,1.05),(.16,.03,2.3),(0,-.50,0)); k.papel((.02,-.11,1.32),.40,.56,2,(0,.06,0))
@P_
def pira(k): # fogueira de corpos que não acabou de queimar
    for c in range(3):
        for i in range(5):
            t=-.8+i*.4+rnd.uniform(-.05,.05); z=.14+c*.25; L=rnd.uniform(1.05,1.3); a=[(-L,t,z),(0,t+rnd.uniform(-.04,.04),z+rnd.uniform(-.02,.02)),(L,t,z)]; a=a if c%2==0 else [(p[1],p[0]*.85,p[2]) for p in a]; k.tubo(a,[.12,.135,.115],7,'panos',12) if (i+c)%3 else k.tubo(a,[.12,.135,.115],7,'wood')
    for x,uv in((-.45,11),(.4,12)): trapo(k,(x,0,.80),.75,1.9,uv,.22,7)
@P_
def carrinho(k): # carrinho de mão com terra
    b=len(k.V); T_=[(-.28,-.42),(.28,-.42),(.33,.42),(-.33,.42)]; B=[(-.20,-.24),(.20,-.24),(.22,.30),(-.22,.30)]
    for i in range(4): j=(i+1)%4; P=[(*B[i],.32),(*B[j],.32),(*T_[j],.60),(*T_[i],.60)]; U=[(0,0),(.4,0),(.4,.3),(0,.3)]; k.f(P,U,'metal'); k.f([(p[0]*.97,p[1]*.97,p[2]+.004) for p in P[::-1]],U,'metal')
    k.f([(*p,.32) for p in B[::-1]],[(0,0),(.4,0),(.4,.5),(0,.5)],'metal'); monte(k,.62,.85,.16,nu=5,nv=5); k.V=[(v[0],v[1],v[2]+.50) if i>=len(k.V)-25*4 else v for i,v in enumerate(k.V)]
    for s in(-1,1): k.tubo([(s*.05,-.62,.20),(s*.22,-.1,.31),(s*.27,.45,.40),(s*.29,1.0,.60)],.018,6,'trim'); k.tubo([(s*.22,.32,.32),(s*.25,.36,.0)],.016,5,'trim')
    k.tubo([(-.045,-.62,.19),(.045,-.62,.19)],.19,12,'rubber')
def letra(k,L):
    for (ax,ay),(bx,by) in zip(L,L[1:]):
        n=max(1,round(math.dist((ax,ay),(bx,by))/.27))
        for i in range(n): t=i/n; pedra(k,(ax+(bx-ax)*t+rnd.uniform(-.04,.04),ay+(by-ay)*t+rnd.uniform(-.04,.04),.06),rnd.uniform(.13,.19),'plaster_old',.75)
@P_
def letra_s(k): letra(k,[(.7,.85),(.35,1.2),(-.45,1.2),(-.75,.75),(-.45,.15),(.45,-.1),(.75,-.7),(.45,-1.2),(-.4,-1.2),(-.75,-.85),(-.78,-.8)])
@P_
def letra_o(k): letra(k,[(math.cos(a*.5236)*.82,math.sin(a*.5236)*1.22) for a in range(13)])
@P_
def panela(k): # almoço que ficou: caixote-mesa, panela, pratos, garrafa
    for z in(.06,.2,.34): [k.cx((s*.40,0,z),(.02,.5,.11)) for s in(-1,1)]; [k.cx((0,s*.25,z),(.8,.02,.11)) for s in(-1,1)]
    for i in range(5): k.cx((-.33+i*.165,0,.42),(.15,.56,.02))
    k.tubo([(-.12,.05,.43),(-.12,.05,.445),(-.12,.05,.60)],[.12,.14,.145],10,'metal'); 
    for x,y in((.2,-.12),(.24,.14),(-.28,-.17)): k.tubo([(x,y,.43),(x,y,.45)],[.06,.105],9,'plate')
    k.tubo([(.05,.2,.43),(.05,.2,.60),(.05,.2,.65),(.05,.2,.73)],[.036,.036,.014,.013],7,'glass')
NC=('freada','rastro','cinza','papeis') # só no chão: sem sombra de contato
for nome in(sys.argv[sys.argv.index('--')+1:] or list(T)):
    rnd=random.Random(sum(map(ord,nome))); reset(); k=K(); T[nome](k); me=bpy.data.meshes.new(nome); me.from_pydata(k.V,[],k.F); [me.materials.append(bpy.data.materials.new(m)) for m in k.mt]; me.polygons.foreach_set('material_index',k.M); me.polygons.foreach_set('use_smooth',k.S); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',[c for q in k.U for c in q]); me.update()
    o=bpy.data.objects.new(nome,me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)
    if any(k.S): # solda para sombrear liso
        import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0006); bm.to_mesh(me); bm.free()
    if nome in NC: c=me.color_attributes.new('Col','BYTE_COLOR','POINT'); [setattr(q,'color',(1,1,1,1)) for q in c.data]
    else: ao(o,dist=.7)
    P=[v.co for v in me.vertices]; d=[max(p[i] for p in P)-min(p[i] for p in P) for i in range(3)]; zt=max(p[2] for p in P); export(o,O+nome+'.glb'); json.dump({nome:{'d':[round(d[0],2),round(zt,2),round(d[1],2)],'cut':[m for m in k.mt if m=='avisos']}},open(f'{R}/src_assets/meta_m_{nome}.json','w')); print('OK',nome,tris(o),'t',[round(x,2) for x in(d[0],zt,d[1])],k.mt)
