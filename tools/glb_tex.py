import sys,struct,json,io
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
b=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); bn=b[28+n:]
print([(m.get('name'),m.get('pbrMetallicRoughness',{}).get('baseColorTexture'),m.get('normalTexture')) for m in j['materials']]); print([(a['count'],a.get('min'),a.get('max')) for a in j['accessors']][:12])
for i,t in enumerate(j['images']):
    v=j['bufferViews'][t['bufferView']]; o=v.get('byteOffset',0); im=Image.open(io.BytesIO(bn[o:o+v['byteLength']])).convert('RGB'); print(i,t.get('name'),im.size); im.save(sys.argv[2]+f'_{i}.png',compress_level=1); im.resize((1000,1000)).save(f'{sys.argv[3]}_{i}.jpg')
