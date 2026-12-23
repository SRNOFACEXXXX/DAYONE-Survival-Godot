"""Tira o capim de baixo das calçadas (e 25 cm em volta): zera grass.r nos triângulos 'walk'. Pode rodar de novo à vontade; último passo depois do pack_w"""
import json,struct,glob,os,numpy as np
from PIL import Image,ImageDraw,ImageFilter
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../game/'); im=Image.open(W+'w/grass.pngb').convert('RGB'); L=im.size[0]; M=Image.new('L',(L*2,L*2),0); d=ImageDraw.Draw(M); nt=0; CT={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}
for f in glob.glob(W+'a/build/*.glb'):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
    def ac(i,k):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; return np.frombuffer(B,CT[a['componentType']],a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    for m in j['meshes']:
        for p in m['primitives']:
            if j['materials'][p['material']]['name']!='walk': continue
            P=ac(p['attributes']['POSITION'],3)[:,[0,2]]; q=((P/1536+.5)*L*2)
            for t in ac(p['indices'],1).reshape(-1,3): d.polygon([tuple(x) for x in q[t]],fill=255,outline=255); nt+=1
import math
MT=json.load(open(W+'a/props.json'))
for p in json.load(open(W+'w/world.json',encoding='utf8'))['props']: # chão coberto pela casa também não tem capim
    if p[0][:2]!='c_': continue
    w,l=MT[p[0]]['d'][0]*p[5]*.47,MT[p[0]]['d'][2]*p[5]*.47; c,s=math.cos(p[4]),math.sin(p[4]); d.polygon([((p[1]+u*c+v*s)/1536*L*2+L,(p[3]-u*s+v*c)/1536*L*2+L) for u,v in((-w,-l),(w,-l),(w,l),(-w,l))],fill=255)
M=M.filter(ImageFilter.MaxFilter(3)).resize((L,L),Image.BOX); k=np.asarray(M)>60; a=np.array(im); print('OK calçada tri',nt,'pixels',k.sum(),'com capim',(a[k][:,0]>8).sum()); a[k,0]=0; Image.fromarray(a).save(W+'w/grass.pngb',format='PNG')
