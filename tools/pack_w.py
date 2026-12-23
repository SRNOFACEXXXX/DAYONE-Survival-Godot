"""Fecha os dados do mundo: normais e PNGs crus (.pngb, não importados)"""
import numpy as np,json,glob,os; from PIL import Image
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); O=R+'/game/w/'; H=np.fromfile(O+'height.bin','<f4').reshape(1025,1025); gz,gx=np.gradient(H,1.5); l=np.sqrt(gx**2+gz**2+1); Image.fromarray((np.stack([-gx/l*.5+.5,-gz/l*.5+.5,1/l],2)*255+.5).astype('u1')).save(O+'nrm.png')
for f in glob.glob(O+'*.png'): os.replace(f,f+'b')
m={}
for f in glob.glob(R+'/src_assets/meta_*.json'): m.update(json.load(open(f)))
for k in('fence_0','fence_4','fence_5','fence_7','fence_8','fence_10'): m[k]['cut']=['fence_1'] # tela de arame é vazada
json.dump(m,open(R+'/game/a/props.json','w')); print('OK pack',len(m))

# banco igual na porta de toda casa: fica 1 a cada 60 m, e nunca o mesmo caixote/pneu colado no vizinho
W=json.load(open(O+'world.json',encoding='utf8')); ok=[]; k=[]
for p in W['props']:
    d={'bench':60,'tyre':26,'crate_a':18,'lpg':30}.get(p[0])
    if d:
        if any(q[0]==p[0] and (q[1]-p[1])**2+(q[3]-p[3])**2<d*d for q in ok): continue
        ok.append(p)
    k.append(p)
print('OK repetidos tirados',len(W['props'])-len(k)); W['props']=k
import math # nada de mato nascendo dentro de casa
C=[(p,m[p[0]]['d']) for p in k if p[0][:2]=='c_']; G={}
for p,d in C:
    for i in range(-1,2):
        for j in range(-1,2): G.setdefault((int(p[1]//24)+i,int(p[3]//24)+j),[]).append((p[1],p[3],math.cos(p[4]),math.sin(p[4]),d[0]*p[5]/2+.25,d[2]*p[5]/2+.25))
def den(x,z,f=0.): return any(abs((x-a)*c-(z-b)*s)<w+f and abs((x-a)*s+(z-b)*c)<l+f for a,b,c,s,w,l in G.get((int(x//24),int(z//24)),[]))
t=[q for q in W['trees'] if not den(q[1],q[3],2.8 if q[0] in('fir','isl1','isl2','small') else .55)]; print('OK mato dentro de casa',len(W['trees'])-len(t)); W['trees']=t
json.dump(W,open(O+'world.json','w',encoding='utf8'))
