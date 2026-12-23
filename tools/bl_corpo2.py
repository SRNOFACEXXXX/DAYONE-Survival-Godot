"""Etapa 2 do sobrevivente: cabelo/olhos CC0 do MakeHuman, tênis gasto (Antoine Dresen, Fab), malhas de jogo e texturas próprias.
blender -b -P bl_corpo2.py -- prep | pele | camiseta | calca | fim ; usa src_assets/corpo_1.blend -> src_assets/corpo_2.blend + a/tex/sv_*"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_corpo import *
import bl_corpo as K
from mathutils.bvhtree import BVHTree
C.scene.render.engine="CYCLES"; MODO=sys.argv[-1]; Jt=json.load(open(R+'/src_assets/corpo_j.json')); O=lambda n:D.objects[n]; TMP=R+'/src_assets/corpo_t.blend'
if MODO=='prep':
    V,UV,F=base(); bpy.ops.wm.open_mainfile(filepath=R+'/src_assets/corpo_1.blend'); rg=D.objects['Rig']
    corpo,cam,cal,ad=map(O,('corpo','camiseta','calca','adereco')); corpo.modifiers.clear(); D.objects.remove(O('tenis'))
    def co(o): a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
    def nor(o): a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('normal',a); return a.reshape(-1,3)
    def setco(o,P): o.data.vertices.foreach_set('co',P.astype(np.float32).ravel()); o.data.update()
    def veste(p,nome,mat):
        """prende um acessório .mhclo do MakeHuman no nosso rosto"""
        d=os.path.dirname(MHA+p); L=[l.split() for l in open(MHA+p+'.mhclo') if l.strip() and l[0]!='#']; sc=[1,1,1]; vs=[]; on=False
        for l in L:
            if l[0] in('x_scale','y_scale','z_scale'): k='xyz'.index(l[0][0]); ax=(0,2,1)[k]; sc[k]=abs(V[int(l[1]),ax]-V[int(l[2]),ax])/float(l[3])
            elif l[0]=='verts': on=True
            elif on:
                if len(l)==1: vs.append(V[int(l[0])])
                elif len(l)==9: i=[int(x) for x in l[:3]]; w=[float(x) for x in l[3:]]; q=sum(V[a]*b for a,b in zip(i,w)); vs.append(q+np.array([w[3]*sc[0],-w[5]*sc[2],w[4]*sc[1]]))
                elif vs: break
        uv=[];f=[]
        for l in open(MHA+p+'.obj'):
            q=l.split()
            if q and q[0]=='vt': uv.append([float(x) for x in q[1:3]])
            elif q and q[0]=='f': f.append([tuple(int(k)-1 for k in x.split('/')[:2]) for x in q[1:]])
        o,_=mesh(nome,np.array(vs),f,uv,mat); o.vertex_groups.new(name='head').add(range(len(o.data.vertices)),1.,'REPLACE'); return o
    def dentro(o,alvo,d,mx=.05): # empurra para dentro o que a peça de cima cobre
        t=BVHTree.FromObject(alvo,C.evaluated_depsgraph_get()); P=co(o); N=nor(o); k=0
        for i in range(len(P)):
            h=t.ray_cast(Vector(P[i])-Vector(N[i])*.022,Vector(N[i]),mx+.022)
            if h[0]: g=(h[0]-Vector(P[i])).dot(Vector(N[i])); m=min(0,g-d); P[i]+=N[i]*m; k+=1
        setco(o,P); print('coberto',o.name,k)
    dentro(cal,cam,.007); dentro(corpo,cam,.006); dentro(corpo,cal,.006)
    def baixa(o,r): h=dup(o,o.name+'_hi'); m=o.modifiers.new('d','DECIMATE'); m.ratio=r; C.view_layer.objects.active=o; ap(o); unwrap(o,1.25); return h
    hc=baixa(cam,.26); hk=baixa(cal,.27)
    # pés saem (ficam dentro do tênis)
    an=np.array(Jt['l-ankle']); foot=co(corpo); pe=foot[(foot[:,0]>0)&(foot[:,2]<an[2]*.8)]; sub(corpo,lambda c:c[2]>an[2]-.012)
    # ---- tênis do Fab: usa o esquerdo e espelha
    ant=set(D.objects); bpy.ops.import_scene.gltf(filepath=R+'/src_assets/dl/fab/tenis/worn_out_shoes.glb'); nv=[o for o in D.objects if o not in ant]; t=next(o for o in nv if o.name.startswith('Object_3')); P=np.array([t.matrix_world@v.co for v in t.data.vertices])
    im=[n.image for n in t.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE']; TI={}
    for l in t.data.materials[0].node_tree.links:
        if l.from_node.type=='TEX_IMAGE': TI[l.to_node.name.split('.')[0]+l.to_socket.name]=l.from_node.image
    ic,irm,inn=TI['Principled BSDFBase Color'],TI['Separate ColorColor'],TI['Normal MapColor']
    for i_,n_ in((ic,'tn_c'),(irm,'tn_rm'),(inn,'tn_n')): i_.name=n_; i_.use_fake_user=True
    ten=dup(t,'tenis'); ten.parent=None; ten.matrix_world=Matrix(); hi=P[:,2]>np.percentile(P[:,2],97); toe=1 if P[hi][:,1].mean()<(P[:,1].min()+P[:,1].max())/2 else -1
    c=(P.min(0)+P.max(0))/2; P-=[c[0],c[1],P[:,2].min()]; P=P*[1,1,1] if toe<0 else P*[-1,-1,1]; Lp=np.ptp(pe[:,1])+.022; e=Lp/np.ptp(P[:,1]); P*=e
    d=np.array(Jt['l-foot-1'])-an; a=math.atan2(d[0],-d[1])*.75; Rz=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); P=P@Rz.T; cp=(pe.min(0)+pe.max(0))/2; P+=[cp[0],cp[1],0]; setco(ten,P)
    print('tenis comprimento',round(Lp,3),'altura',round(float(np.ptp(P[:,2])),3),'ang',round(a,2),'dedo',toe)
    m=ten.modifiers.new('d','DECIMATE'); m.ratio=.17; C.view_layer.objects.active=ten; ap(ten); ten.data.materials.clear(); ten.data.materials.append(D.materials.new('tenis'))
    r=dup(ten,'ten_r'); r.data.transform(Matrix.Scale(-1,4,(1,0,0))); r.data.flip_normals()
    for o,s in((ten,'l'),(r,'r')):
        by=Jt[s+'-foot-1'][1]; P=co(o); k=ss(by+.02,by-.02,P[:,1]); z=ss(an[2]+.0,an[2]+.05,P[:,2])*.0; f=o.vertex_groups.new(name='foot_'+s); b=o.vertex_groups.new(name='ball_'+s)
        for i in range(len(P)): f.add([i],float(1-k[i]),'REPLACE'); b.add([i],float(k[i]),'REPLACE')
    bpy.ops.object.select_all(action='DESELECT'); r.select_set(True); ten.select_set(True); C.view_layer.objects.active=ten; bpy.ops.object.join(); [D.objects.remove(o) for o in nv]
    PA=co(ad); r_=PA-np.array([0,Jt['neck'][1],0]); r_[:,2]=0; k_=(np.abs(PA[:,0])<.2)[:,None]; setco(ad,PA+k_*r_/np.maximum(np.linalg.norm(r_,axis=1,keepdims=True),1e-4)*.005)
    cab=veste('hair/short04/short04','cabelo','cabelo'); sob=veste('eyebrows/eyebrow004/eyebrow004','sobr','sobr'); olho=veste('eyes/low-poly/low-poly','olho','olho')
    bpy.ops.wm.save_as_mainfile(filepath=TMP); print('OK prep')
else:
    bpy.ops.wm.open_mainfile(filepath=TMP); C.scene.render.engine="CYCLES"; rg=O('Rig'); corpo,cam,cal,ad,ten,cab,sob,olho,hc,hk=map(O,('corpo','camiseta','calca','adereco','tenis','cabelo','sobr','olho','camiseta_hi','calca_hi'))
# ============ texturas
def noi(P,s,k,o=3):
    if s<100 and P.shape[0]>=1024: # baixa frequência: metade da resolução, 4x mais rápido
        a=noise3(P[::2,::2].astype(np.float32),s,k,o).astype(np.float32); return np.repeat(np.repeat(a,2,0),2,1)
    return noise3(P.astype(np.float32),s,k,min(o,2)).astype(np.float32)
def suja(c,P,ao,alt=.8,k=1.,cor=(.23,.185,.13)): # sujeira comum a tudo: barro de baixo para cima + encardido nas dobras
    n=noi(P,7.,3); f=noi(P,38.,5); b=np.clip(ss(.44,.62,n)*.55+ss(alt+.12,alt-.35,P[...,2]+(n-.5)*.35)*.65,0,1)*(.55+.45*f)+np.clip(1-ao,0,1)*.45; b=np.clip(b*k,0,.86)[...,None]; return c*(1-b)+np.array(cor)*(.75+.5*f[...,None])*b
def tecido(lo,hi,nome,S,fn,alt,k):
    nb=nbake(lo,hi,S)*2-1; nb/=np.linalg.norm(nb,axis=2,keepdims=True)+1e-6; [setattr(o,'hide_render',o is not lo) for o in D.objects if o.type=='MESH']; ao=posmap(lo,S,'AO')[...,0]; P=bleed(posmap(lo,S),8); c,ro,h,al=fn(P,ao); n=nadd(nb,bump(h,1.)); c=suja(c,P,ao,alt,k)*(.55+.45*ao[...,None]); out(nome,c,n,ro,al)
def f_cam(P,ao):
    x,y,z=P[...,0],P[...,1],P[...,2]; n=noi(P,9.,11); g=noi(P,60.,12); f=noi(P,240.,13,2); nk=Jt['neck']; frente=y<nk[1]
    c=np.array([.44,.135,.095])*(1+(n-.5)[...,None]*.55)*(1+(f-.5)[...,None]*.35); c=c*(1-ss(.5,.8,n)[...,None]*.25)+np.array([.62,.42,.34])*ss(.5,.8,n)[...,None]*.25 # desbotado
    T=np.load(R+'/src_assets/estampa.npy'); u=((x+.155)/.31*899).astype(int); v=((nk[2]-.155-z)/.193*559).astype(int); ok=frente&(u>=0)&(u<900)&(v>=0)&(v<560); t=np.zeros(x.shape); t[ok]=T[v[ok],u[ok]]; t*=ss(.40,.56,g*.6+n*.4); c=c*(1-t[...,None]*.8)+np.array([.70,.66,.55])*t[...,None]*.8
    suor=ss(.10,.02,np.abs(np.abs(x)-.155))*ss(.26,.12,np.abs(z-(Jt['l-shoulder'][2]-.10)))+ss(.11,.03,np.abs(x))*ss(.20,.05,np.abs(z-(nk[2]-.13)))*.8; c*=(1-.34*np.clip(suor*(.6+n),0,1))[...,None]
    hem=z-np.nanmin(z); borda=.012+.10*ss(.55,.78,noi(P*[1,1,.18],26.,21))+.05*ss(.5,.8,noi(P,14.,22)); fur=hem<borda*.75
    def rasgo(cx,cz,w,h,fr,an=0.,s=1): dx=(x-cx)*math.cos(an)+(z-cz)*math.sin(an); dz=-(x-cx)*math.sin(an)+(z-cz)*math.cos(an); return (np.hypot(dx/w,dz/h)+(noi(P,55.,30+s)-.5)*1.5+(noi(P,180.,31+s)-.5)*.6<.8)&(frente if fr else ~frente)
    sx,sz=Jt['l-shoulder'][0],Jt['l-shoulder'][2]; bur=[rasgo(.085,nk[2]-.42,.045,.010,True,.5,1),rasgo(-.10,nk[2]-.33,.012,.034,True,.2,2),rasgo(sx*.98,sz+.0,.040,.030,True,.3,3),rasgo(-.05,nk[2]-.22,.05,.012,False,-.6,4),rasgo(.09,nk[2]-.40,.014,.05,False,.1,5)]; fur=fur|np.any(bur,0)
    lim=nk[2]+.006-.050*ss(nk[1]+.02,nk[1]-.07,y); gola=(np.abs(x)<.13)&(z>lim-.017)&(z<lim); c=c*np.where(gola,.72,1.)[...,None]; dec=(np.abs(x)<.13)&(z>lim)
    fi=fur&(noi(P*[1,1,.05],420.,44,1)>.72); al=np.where((fur&~fi)|dec,0.,1.); b=al.copy()
    for _ in range(5): b=np.minimum.reduce([b,np.roll(b,1,0),np.roll(b,-1,0),np.roll(b,1,1),np.roll(b,-1,1)])
    c=c*np.where((b<.5)&(al>.5),1.28,1.)[...,None];  ro=.86+.08*f-.10*np.clip(suor,0,1); return c,ro,g*.25+f*.45+(b<.5)*.4,al
def f_cal(P,ao):
    x,y,z=P[...,0],P[...,1],P[...,2]; n=noi(P,8.,51); g=noi(P,70.,52); f=noi(P*[1,1,.12],260.,53,2); kn=Jt['l-knee'][2]; frente=y<Jt['l-knee'][1]
    c=np.array([.150,.165,.175])*(1+(n-.5)[...,None]*.5)*(1+(f-.5)[...,None]*.55); w=np.clip(ss(.17,.03,np.abs(z-kn))*frente+ss(.20,.0,np.abs(z-(kn+.26)))*frente*.6+ss(.93,.86,z)*ss(.78,.86,z)*(~frente)*.7,0,1)*(.45+.8*g); c=c*(1-w[...,None]*.55)+np.array([.40,.40,.37])*w[...,None]*.55
    kx=Jt['r-knee'][0]; e=np.hypot((x-kx)/.050,(z-kn-.01)/.020)+(noi(P,60.,57)-.5)*1.4; fur=(e<.75)&frente; hem=z-np.nanmin(z); fur|=hem<.004+.030*ss(.5,.8,noi(P*[1,1,.2],30.,58)); fi=(noi(P*[.06,.06,1],520.,59,1)>.60)&frente; al=np.where(fur&~fi,0.,1.); c=np.where((fur&fi)[...,None],np.array([.55,.54,.48]),c)
    cost=(np.abs(np.abs(x)-np.abs(np.interp(z,[.08,kn,.95],[Jt['l-ankle'][0]+.062,Jt['l-knee'][0]+.078,.165])))<.0022)&(np.abs(y-Jt['l-knee'][1])<.03); c=c*np.where(cost,.55,1.)[...,None]
    return c,.90+.06*f,g*.2+f*.5-cost*.8,al
def pele(S=2048):
    a=img(MHA+'skins/middleage_african_male/middleage_darkskinned_male_diffuse.png',S)[...,:3]; b=img(MHA+'skins/middleage_caucasian_male/middleage_lightskinned_male_diffuse.png',S)[...,:3]; c=a*.44+b*.56; l0=c@np.array([.3,.59,.11]); P=bleed(posmap(corpo,S),8); [setattr(o,'hide_render',o is not corpo) for o in D.objects if o.type=='MESH']; ao=posmap(corpo,S,'AO')[...,0]; x,y,z=P[...,0],P[...,1],P[...,2]
    m=l0[...,None]; c=m+(c-m)*.86; c*=np.array([.88,.80,.72]); n=noi(P,30.,71); poro=noi(P,900.,72,2); verm=noi(P,16.,73); c*=(1+(n-.5)[...,None]*np.array([.22,.28,.30])); nk=Jt['neck'][2]; eye=np.array(Jt['eyeL']); cab_=z>nk+.02
    sol=ss(.62,.40,np.abs(x))*(z<nk-.05)*(z>.95); c=c*(1-sol[...,None]*.0) # barba por fazer
    boca=eye[2]-.068; q=ss(eye[2]-.030,eye[2]-.055,z+.35*(np.abs(x)-.03).clip(-.02,.05))*ss(nk+.005,nk+.035,z)*(y<Jt['neck'][1]+.012)*(1-ss(.012,.006,np.abs(z-boca)*1.)*(np.abs(x)<.024)); pel=noi(P,1500.,74,1); q=np.clip(q,0,1)*(.42+.55*ss(.35,.65,pel)); c=c*(1-q[...,None]*.62)+np.array([.085,.070,.060])*q[...,None]*.62
    T0=np.array([[-.020,eye[2]-.012],[-.052,eye[2]-.060]]); d=T0[1]-T0[0]; s_=((x-T0[0,0])*d[0]+(z-T0[0,1])*d[1])/(d@d); di=np.abs((x-T0[0,0])*d[1]-(z-T0[0,1])*d[0])/np.linalg.norm(d)+(noi(P,120.,75)-.5)*.004; ci=ss(.0024,.0008,di)*(s_>0)*(s_<1)*(y<eye[1]+.03)*(x<0); c=c*(1-ci[...,None]*.6)+np.array([.70,.47,.40])*ci[...,None]*.6 # cicatriz
    ol=ss(.017,.007,np.hypot((np.abs(x)-abs(eye[0]))*.75,z-(eye[2]-.013)))*(y<eye[1]+.03); c*=(1-ol[...,None]*np.array([.20,.30,.24]))
    el,ha=np.array(Jt['r-elbow']),np.array(Jt['r-hand']); t,dd=seg(P,el,ha); ax=(ha-el)/np.linalg.norm(ha-el); up=np.cross(ax,[0,-1,0]); up/=np.linalg.norm(up); u=(P-el)@ax/np.linalg.norm(ha-el); w=(P-el)@up; tat=np.zeros(u.shape); nt=noi(P,70.,80,2) # 47 riscos no antebraço direito
    for i in range(47):
        gi,k=divmod(i,5); col,lin_=gi%5,gi//5; uo=.30+col*.088; wo=.012-lin_*.021
        if k<4: tat=np.maximum(tat,ss(.0016,.0006,np.abs((u-uo-k*.013)*.25+(nt-.5)*.0016))*(np.abs(w-wo)<.0075))
        else: tat=np.maximum(tat,ss(.0016,.0006,np.abs((w-wo)-((u-uo-.02)*.22)))*(np.abs(u-uo-.02)<.030))
    tat*=(y<np.interp(u,[0,1],[el[1],ha[1]])+.004)*(dd<.07)*(x*el[0]>0)*(u>.2)*(u<.85); c=c*(1-tat[...,None]*.68)+np.array([.10,.13,.15])*tat[...,None]*.68
    mao=ss(ha[0]*.0+abs(ha[0])*.93,abs(ha[0])*1.02,np.abs(x)); c=suja(c,P,ao,.45,.30); s=(mao*ss(.38,.62,noi(P,85.,88))*.42)[...,None]; c=c*(1-s)+np.array([.13,.10,.08])*s; c*=(.60+.40*ao[...,None]); l=c@np.array([.3,.59,.11]); h=(poro-.5)*.12+(l0-.5)*2.2+ci*.7; ro=np.clip(.60+.10*n-.12*ss(.03,.0,np.abs(x))*cab_+s[...,0]*.3,.38,.95); out('sv_pele',c,bump(h,1.6),ro)
def fab(img_,S): i=img_.copy(); i.colorspace_settings.name='Non-Color'; i.scale(S,S); a=np.empty(S*S*4,np.float32); i.pixels.foreach_get(a); return a.reshape(S,S,4)
cor_=lambda c,s,g:(c@np.array([.3,.59,.11]))[...,None]*(1-s)+c*s*g
if MODO=='pele': pele(); print('OK pele')
if MODO=='camiseta': tecido(cam,hc,'sv_camiseta',2048,f_cam,.95,.62); print('OK camiseta')
if MODO=='calca': tecido(cal,hk,'sv_calca',2048,f_cal,.42,.85); print('OK calca')
if MODO=='fim':
    S=1024; c=fab(D.images['tn_c'],S)[...,:3]; rm=fab(D.images['tn_rm'],S); nn=fab(D.images['tn_n'],S); out('sv_tenis',cor_(c,.8,np.array([.86,.82,.76])),nn[...,:3]*2-1,np.clip(rm[...,1]*.7+.28,.4,.96))
    h=img(MHA+'hair/short04/short04_diffuse.png',1024); l=h[...,:3]@np.array([.3,.59,.11]); out('sv_cabelo',np.array([.085,.066,.054])*(.35+l/(l[h[...,3]>.5].mean())*.75)[...,None],bump(l,2.),np.full(l.shape,.62),h[...,3])
    h=img(MHA+'eyebrows/eyebrow004/eyebrow004.png',512); out('sv_sobr',np.ones((512,512,3))*np.array([.07,.055,.045]),bump(h[...,3],1.),np.full((512,512),.8),h[...,3]); h=img(MHA+'eyes/materials/brown_eye.png',512); out('sv_olho',h[...,:3]*np.array([.80,.74,.68]),np.dstack([np.zeros((512,512,2)),np.ones((512,512))]),np.full((512,512),.30),h[...,3])
    # adereços: 4 amostras de cor
    A=np.ones((64,64,3)); A[:32,:32]=(.16,.15,.13); A[:32,32:]=(.66,.40,.07); A[32:,:32]=(.10,.30,.42); A[32:,32:]=(.3,.3,.3); A*=1-.25*np.random.default_rng(3).random((64,64,1)); out('sv_adereco',A,np.dstack([np.zeros((64,64,2)),np.ones((64,64))]),np.full((64,64),.62))
    tg=[d.value for d in ad.data.attributes['tag'].data]; ul=(ad.data.uv_layers[0] if ad.data.uv_layers else ad.data.uv_layers.new(name="UVMap")).data
    for l in ad.data.loops: ul[l.index].uv=((.25,.25),(.75,.25),(.25,.75))[tg[l.vertex_index]]
    for o in(hc,hk): D.objects.remove(o)
    for o in(corpo,cam,cal,ten,cab,sob,olho,ad):
        o.modifiers.clear(); skin(o,rg); o.data.materials.clear(); o.data.materials.append(D.materials.get('sv_'+o.name) or D.materials.new('sv_'+{'corpo':'pele'}.get(o.name,o.name)))
        for p in o.data.polygons: p.use_smooth=True
    print('OK tris',{o.name:tris(o) for o in D.objects if o.type=='MESH'}); bpy.ops.wm.save_as_mainfile(filepath=R+'/src_assets/corpo_2.blend')
