import sys,json,struct
b=open(sys.argv[1],'rb');h=b.read(20);n=struct.unpack('<I',h[12:16])[0];j=json.loads(b.read(n))
print({k:(len(v) if isinstance(v,(list,dict)) else v) for k,v in j.items()}); print(j['nodes'][-1] if len(j['nodes'][-1].get('children',[]))<9 else {k:v for k,v in j['nodes'][-1].items() if k!='children'})
import collections;C=collections.OrderedDict()
for no in j['nodes']:
    if 'mesh' not in no: continue
    m=j['meshes'][no['mesh']]
    for p in m['primitives']:
        a=j['accessors'];mt=j['materials'][p['material']] if 'material' in p else {}
        k=(no.get('name','?') if len(sys.argv)>2 else m.get('name','?').split('.')[0],mt.get('name'),tuple(p['attributes']),mt.get('alphaMode'),mt.get('doubleSided'),mt.get('pbrMetallicRoughness',{}).get('baseColorTexture',{}).get('index')); t=C.setdefault(k,[0,0,0]); t[0]+=1;t[1]+=a[p['attributes']['POSITION']]['count'];t[2]+=(a[p['indices']]['count'] if 'indices' in p else 0)//3
for k,v in C.items(): print(k,v)
for i,m in enumerate(j.get('materials',[])): print(i,json.dumps(m)[:330])
print([ (i,x.get('mimeType'),x.get('name')) for i,x in enumerate(j.get('images',[]))])
print(j.get('extensionsUsed'))
