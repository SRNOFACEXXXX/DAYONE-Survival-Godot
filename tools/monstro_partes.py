"""Peças arrancáveis do monstro, carne e atlas de sangue/clarão.
-> game/a/char/ferrao_partes.glb (uma malha por osso cortável, tocos e nacos), game/w/ferrao_pts.json (pontos da pele para achar onde a bala entrou), game/a/tex/gore_*.png (Fab Standard: fora do público), game/a/tex/clarao.png (CC-BY)"""
import json,struct,glob,numpy as np
from PIL import Image,ImageFilter
R=np.random.default_rng(5); b=open('estudio/m/ferrao.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]
osso=[J['nodes'][i]['name'] for i in J['skins'][0]['joints']]; a=J['accessors'][J['skins'][0]['inverseBindMatrices']]; v=J['bufferViews'][a['bufferView']]; M=np.frombuffer(B,'<f4',a['count']*16,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,4,4).transpose(0,2,1); pos=np.linalg.inv(M)[:,:3,3]
z=np.load('shots/monstro/malha_0.npz'); de=np.array([osso.index(x) for x in z['nomes']]); W=z['W']; dom=de[z['J'][np.arange(len(W)),W.argmax(1)]]; P,N,UV=z['P'],np.nan_to_num(z['N']),z['UV']; T=np.arange(len(P)).reshape(-1,3); assert len(P)%3==0
bin_=bytearray(); BV=[]; AC=[]; MS=[]; ND=[]
def poe(v,ct,tipo,alvo,mm=False):
    while len(bin_)%4: bin_.append(0)
    BV.append({'buffer':0,'byteOffset':len(bin_),'byteLength':v.nbytes,'target':alvo}); bin_.extend(v.tobytes()); a={'bufferView':len(BV)-1,'componentType':ct,'count':len(v),'type':tipo}
    if mm: a['min']=v.min(0).tolist(); a['max']=v.max(0).tolist()
    AC.append(a); return len(AC)-1
def malha(nome,p,nn,uv,ix):
    l=np.linalg.norm(nn,axis=1,keepdims=True); nn=np.where(l>1e-6,nn/np.maximum(l,1e-6),[0,1.,0]); MS.append({'name':nome,'primitives':[{'attributes':{'POSITION':poe(p.astype('<f4'),5126,'VEC3',34962,True),'NORMAL':poe(nn.astype('<f4'),5126,'VEC3',34962),'TEXCOORD_0':poe(uv.astype('<f4'),5126,'VEC2',34962)},'indices':poe(ix.astype('<u4'),5125,'SCALAR',34963),'material':0}]}); ND.append({'name':nome,'mesh':len(MS)-1})
raio={}
for o,nm in enumerate(osso):
    if nm in('raiz','quadril','torax','pescoco','cabeca') or nm.startswith('abdome') : continue
    td=dom[T]; f=T[(td==o).sum(1)>=2]
    if len(f)<4: print('vazio',nm,len(f)); continue
    q=np.c_[np.round(P[f.ravel()],5),np.round(N[f.ravel()],2),np.round(UV[f.ravel()],5)]; _,i,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); g=f.ravel()[i]; pp=P[g]-pos[o]; malha(nm,pp,N[g],UV[g],inv.ravel())
    d=np.linalg.norm(pp,axis=1); c=pp[d<np.quantile(d,.18)]; raio[nm]=round(float(np.clip(np.linalg.norm(c-c.mean(0),axis=1).mean()*1.05,.025,.26)),3)
def esfera(k):
    t=(1+5**.5)/2; V=np.array([[-1,t,0],[1,t,0],[-1,-t,0],[1,-t,0],[0,-1,t],[0,1,t],[0,-1,-t],[0,1,-t],[t,0,-1],[t,0,1],[-t,0,-1],[-t,0,1]],float); F=np.array([[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],[3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]])
    for _ in range(k):
        E={}; V=list(V); G=[]
        def m(a,b):
            e=(min(a,b),max(a,b))
            if e not in E: E[e]=len(V); V.append((np.array(V[a])+np.array(V[b]))/2)
            return E[e]
        for a,b,c in F: x,y,w=m(a,b),m(b,c),m(c,a); G+=[[a,x,w],[b,y,x],[c,w,y],[x,y,w]]
        F=np.array(G); V=np.array(V)
    V=np.array(V); return V/np.linalg.norm(V,axis=1,keepdims=True),F
def lombo(V,s,f,amp): # ruído suave por somas de senos
    r=np.random.default_rng(s); y=np.zeros(len(V))
    for k in range(9): d=r.normal(size=3); y+=np.sin(V@d*f*(1+k*.35)+r.uniform(0,6))/(1+k*.45)
    return y*amp
def fecha(nome,V,F,esc=1.2):
    nn=np.zeros_like(V); c=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); [np.add.at(nn,F[:,k],c) for k in range(3)]; malha(nome,V,nn,np.c_[V[:,0]+V[:,2]*.6,V[:,1]+V[:,2]*.5]*esc*.35+.3,F.ravel())
S,F=esfera(3)
for i in range(3): # toco: disco de carne rasgada, com fiapos e osso partido
    V=S*np.array([1.,1.,.5]); r=1+lombo(S,10+i,3.2,.10)+lombo(S,40+i,8.,.05); V=V*r[:,None]; fi=np.maximum(0,lombo(S,70+i,6.5,.34))**2*(S[:,2]>-.2); V[:,2]+=fi*.42; os=np.exp(-((S[:,0]-.1)**2+(S[:,1])**2)/.03)*(S[:,2]>0); V[:,2]+=os*.7; fecha(f'toco_{i+1}',V,F)
S2,F2=esfera(2)
for i in range(5): e=R.uniform(.45,1.,3); V=S2*(1+lombo(S2,100+i,2.6,.22)+lombo(S2,130+i,7.,.08))[:,None]*e; fecha(f'naco_{i+1}',V,F2)
while len(bin_)%4: bin_.append(0)
G={'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':list(range(len(ND)))}],'nodes':ND,'meshes':MS,'accessors':AC,'bufferViews':BV,'buffers':[{'byteLength':len(bin_)}],'materials':[{'name':'m'}]}; js=json.dumps(G,separators=(',',':')).encode(); js+=b' '*(-len(js)%4)
open('game/a/char/ferrao_partes.glb','wb').write(struct.pack('<III',0x46546c67,2,28+len(js)+len(bin_))+struct.pack('<II',len(js),0x4e4f534a)+js+struct.pack('<II',len(bin_),0x4e4942)+bytes(bin_)); print(len(ND),'peças',len(bin_)//1024,'KB')
i=R.permutation(np.unique(np.round(P,3),axis=0,return_index=True)[1]); cel={}; [cel.setdefault((tuple(np.floor(P[k]/.10).astype(int)),int(dom[k])),k) for k in i]; k=np.array(list(cel.values())); print('pontos',len(k)); json.dump({'osso':osso,'raio':raio,'p':np.round(P[k],3).ravel().tolist(),'o':dom[k].tolist()},open('game/w/ferrao_pts.json','w'),separators=(',',':'))
# atlas de sangue 4x2 (512): 4 respingos escaneados, 2 poças, 1 arrasto, 1 gota/risco
D='src_assets/dl/gore/'; L=[]
for r in('r1','r2','r3','r4'): m=np.asarray(Image.open(glob.glob(D+r+'/*Opacity.jpg')[0]).convert('L').resize((512,512),3),float)/255; y,x=np.mgrid[-1:1:512j,-1:1:512j]; L.append(np.clip(m*1.35,0,1)*np.clip((1-np.maximum(abs(x),abs(y)))*8,0,1))
def ru(s,k): r=np.random.default_rng(s); return np.asarray(Image.fromarray((r.random((k,k))*255).astype('uint8')).resize((512,512),3),float)/255
y,x=np.mgrid[-1:1:512j,-1:1:512j]
for s in(1,2): d=np.hypot(x*(1+.2*s),y)-(ru(s,5)-.5)*.55-(ru(s+5,13)-.5)*.22-(ru(s+9,40)-.5)*.05; L.append(np.clip((.62-d)*14,0,1)*.98)
d=abs(x)/(.16+.18*ru(20,6))+(ru(21,60)-.3)*.9; L.append(np.clip((1.05-d)*3,0,1)*np.clip((1-abs(y))*3,0,1)*(.6+.4*np.asarray(Image.fromarray((np.random.default_rng(3).random((4,120))*255).astype('uint8')).resize((512,512),3),float)/255))
d=np.hypot(x*2.6,(y+.55))-.3; g=np.clip(1-np.hypot(x*7/(1-np.clip(y,0,.95)),0),0,1)*(y>-.6); L.append(np.clip(np.maximum(np.clip(-d*14,0,1),g*3),0,1)*np.clip((1-abs(y))*8,0,1))
A=np.concatenate([np.concatenate(L[:4],1),np.concatenate(L[4:],1)],0); Image.fromarray(np.stack([np.full_like(A,255)]*3+[A*255],-1).astype('uint8'),'RGBA').save('game/a/tex/gore_sangue.png')
t=D+'carne/Animal_Flesh_rczrpxp0_2K_'; c=np.asarray(Image.open(t+'BaseColor.jpg').convert('RGB').resize((1024,1024),3),float)/255; l=c.mean(2,keepdims=True); cv=np.asarray(Image.open(t+'Cavity.jpg').convert('L').resize((1024,1024),3),float)[...,None]/255; v=np.clip((l-.32)*2.1,0,1); g=np.clip((l-.55)*3.2,0,1)**1.5; c=np.clip(c**1.6*np.array([.40,.085,.065])*(.16+1.15*v**1.4)*(.4+.6*cv)+np.array([.035,.002,.002])+g*np.array([.40,.27,.17])*.5*cv,0,1) # músculo escuro com veios de gordura
Image.fromarray((c*255).astype('uint8')).save('game/a/tex/gore_carne_a.png'); nn=np.asarray(Image.open(t+'Normal.jpg').convert('RGB').resize((1024,1024),3)); Image.fromarray(np.stack([np.full((1024,1024),58,'uint8'),nn[...,1],np.zeros((1024,1024),'uint8'),nn[...,0]],-1),'RGBA').save('game/a/tex/gore_carne_n.png')
# clarão: 12 desenhos em 4x3 (512), brilho no alfa
Q=Image.new('L',(2048,1536))
for i in range(12): m=Image.open(D+f'clarao/muzzle_flash_{i+1:02d}.png'); m=np.asarray(m.resize((512,512),3),float); w=m[...,:3].max(2)*m[...,3]/255; Q.paste(Image.fromarray(w.astype('uint8')),(i%4*512,i//4*512))
q=np.asarray(Q); Image.fromarray(np.stack([q]*3+[q],-1),'RGBA').save('game/a/tex/clarao.png')
