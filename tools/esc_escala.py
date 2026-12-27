"""esc_escala.py ENTRADA.glb SAIDA.glb ALTURA_EM_METROS : muda o tamanho de verdade (pontos, ossos e pose de descanso), sem escala escondida no nó."""
import sys,json,struct
import numpy as np
b=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=bytearray(b[28+n:]); A=j['accessors']
def vista(i,k):
    a=A[i]; v=j['bufferViews'][a['bufferView']]; assert a['componentType']==5126,'esperava float'; s=v.get('byteStride',4*k); o=v.get('byteOffset',0)+a.get('byteOffset',0)
    return np.ndarray((a['count'],k),'<f4',B,o,(s,4))
P={p['attributes']['POSITION'] for m in j['meshes'] for p in m['primitives']}; lo=min(A[i]['min'][1] for i in P); hi=max(A[i]['max'][1] for i in P); e=float(sys.argv[3])/(hi-lo)
for i in P: v=vista(i,3); v*=e; A[i]['min']=[float(x) for x in v.min(0)]; A[i]['max']=[float(x) for x in v.max(0)]
for i in {s['inverseBindMatrices'] for s in j.get('skins',[]) if 'inverseBindMatrices' in s}: vista(i,16)[:,12:15]*=e
for x in j['nodes']:
    assert 'matrix' not in x and x.get('scale',[1,1,1])==[1,1,1]
    if 'translation' in x: x['translation']=[t*e for t in x['translation']]
js=json.dumps(j,separators=(',',':')).encode(); js+=b' '*(-len(js)%4)
open(sys.argv[2],'wb').write(struct.pack('<III',0x46546c67,2,28+len(js)+len(B))+struct.pack('<II',len(js),0x4e4f534a)+js+struct.pack('<II',len(B),0x4e4942)+bytes(B))
v=np.concatenate([vista(i,3) for i in P]); d=v.max(0)-v.min(0); print('escala %.3f -> altura %.2f m, largura %.2f m, comprimento %.2f m, chao em %.3f'%(e,d[1],d[0],d[2],v[:,1].min()))
