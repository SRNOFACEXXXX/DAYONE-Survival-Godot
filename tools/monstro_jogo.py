"""Junta malhas leves (tools/bl_monstro.py) + esqueleto e movimentos do estúdio num só arquivo do jogo, e empacota as texturas no padrão pele (rgb; a=nx g=ny r=aspereza b=metal).
python tools/monstro_jogo.py  -> game/a/char/ferrao.glb, game/w/ferrao.json, game/a/tex/ferrao_a.png, ferrao_n.png"""
import json,struct,shutil,numpy as np
from PIL import Image
b=open('estudio/m/ferrao.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]
osso=[J['nodes'][i]['name'] for i in J['skins'][0]['joints']]; bin_=bytearray(); BV=[]; AC=[]
def poe(v,ct,tipo,alvo=None,mm=False):
    while len(bin_)%4: bin_.append(0)
    BV.append({'buffer':0,'byteOffset':len(bin_),'byteLength':v.nbytes,**({'target':alvo} if alvo else {})}); bin_.extend(v.tobytes()); a={'bufferView':len(BV)-1,'componentType':ct,'count':len(v),'type':tipo}
    if mm: a['min']=np.atleast_1d(v.min(0)).tolist(); a['max']=np.atleast_1d(v.max(0)).tolist()
    AC.append(a); return len(AC)-1
def copia(i,mm=False):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; r=np.frombuffer(B,'<f4',a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k); return poe(r[:,0] if k==1 else r,5126,a['type'],None,mm)
ms=[]
for k in (0,1):
    z=np.load(f'shots/monstro/malha_{k}.npz'); de=np.array([osso.index(x) for x in z['nomes']]); W=z['W'].copy(); JJ=np.where(W>0,de[z['J']],0)
    T=np.c_[np.round(z['P'],5),np.round(np.nan_to_num(z["N"]),2),np.round(z['UV'],5)]; _,i,inv=np.unique(T,axis=0,return_index=True,return_inverse=True); N=z["N"][i]; ln=np.linalg.norm(N,axis=1,keepdims=True); N=np.where(ln>1e-6,N/np.maximum(ln,1e-6),[0,1.,0])
    at={'POSITION':poe(z['P'][i].astype('<f4'),5126,'VEC3',34962,True),'NORMAL':poe(N.astype('<f4'),5126,'VEC3',34962),'TEXCOORD_0':poe(z['UV'][i].astype('<f4'),5126,'VEC2',34962),'JOINTS_0':poe(JJ[i].astype('<u2'),5123,'VEC4',34962),'WEIGHTS_0':poe(W[i].astype('<f4'),5126,'VEC4',34962)}
    ms.append({'name':f'perto' if k==0 else 'longe','primitives':[{'attributes':at,'indices':poe(inv.ravel().astype('<u4'),5125,'SCALAR',34963),'material':0}]}); print(ms[-1]['name'],len(i),'pontos',len(inv.ravel())//3,'faces')
S=J['skins'][0]; S['inverseBindMatrices']=copia(S['inverseBindMatrices'])
for a in J['animations']:
    for s in a['samplers']: s['input']=copia(s['input'],True); s['output']=copia(s['output'])
im=[i for i,x in enumerate(J['nodes']) if 'mesh' in x][0]; J['nodes'][im].update(mesh=0,name='perto'); q=dict(J['nodes'][im]); q.update(mesh=1,name='longe'); J['nodes'].append(q); j=len(J['nodes'])-1; pai=[x for x in J['nodes'] if im in x.get('children',[])]; (pai[0]['children'] if pai else J['scenes'][0]['nodes']).append(j)
J.update(meshes=ms,accessors=AC,bufferViews=BV,buffers=[{'byteLength':len(bin_)}],materials=[{'name':'ferrao'}]); [J.pop(k,None) for k in('textures','images','samplers')]
while len(bin_)%4: bin_.append(0)
J['buffers'][0]['byteLength']=len(bin_); js=json.dumps(J,separators=(',',':')).encode(); js+=b' '*(-len(js)%4)
open('game/a/char/ferrao.glb','wb').write(struct.pack('<III',0x46546c67,2,28+len(js)+len(bin_))+struct.pack('<II',len(js),0x4e4f534a)+js+struct.pack('<II',len(bin_),0x4e4942)+bytes(bin_)); shutil.copy('estudio/m/ferrao.json','game/w/ferrao.json')
Image.open('estudio/m/ferrao_0.png').save('game/a/tex/ferrao_a.png'); nn=np.array(Image.open('estudio/m/ferrao_1.png').convert('RGB')); mr=np.array(Image.open('estudio/m/ferrao_2.png').convert('RGB').resize((2048,2048),3)); print('media normal',nn.reshape(-1,3).mean(0),'mr',mr.reshape(-1,3).mean(0))
Image.fromarray(np.stack([mr[...,1],nn[...,1],mr[...,2],nn[...,0]],-1),'RGBA').save('game/a/tex/ferrao_n.png')
import os; print(os.path.getsize('game/a/char/ferrao.glb')//1024,'KB')
