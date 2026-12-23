"""Vira um .glb 180° em torno do eixo vertical (posição, normal, tangente): gira180.py arquivo..."""
import json,struct,sys,numpy as np
for f in sys.argv[1:]:
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); d=bytearray(b[28+n:]); ja=set()
    for m in j['meshes']:
        for p in m['primitives']:
            for k in('POSITION','NORMAL','TANGENT'):
                i=p['attributes'].get(k)
                if i is None or i in ja: continue
                ja.add(i); a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; c=4 if k=='TANGENT' else 3; assert a['componentType']==5126 and v.get('byteStride',c*4)==c*4
                o=v.get('byteOffset',0)+a.get('byteOffset',0); x=np.frombuffer(bytes(d[o:o+a['count']*c*4]),'<f4').reshape(-1,c).copy(); x[:,0]*=-1; x[:,2]*=-1; d[o:o+x.nbytes]=x.tobytes()
                if k=='POSITION': a['min']=x.min(0).tolist(); a['max']=x.max(0).tolist()
    s=json.dumps(j).encode(); s+=b' '*(-len(s)%4); open(f,'wb').write(struct.pack('<III',0x46546C67,2,28+len(s)+len(d))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(d),0x4E4942)+bytes(d)); print('OK',f,len(ja),j['nodes'])
