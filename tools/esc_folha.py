"""Folha desenho|modelo na mesma escala: esc_folha.py PEÇA [saida] (barro|cor)"""
import sys,json
from PIL import Image
p='escultor/%s/'%sys.argv[1];s=sys.argv[2] if len(sys.argv)>2 else 'folha';d=json.load(open(p+'fotos/fotos.json'));W=[];import os;M=float(open(p+'escala.txt').read()) if os.path.exists(p+'escala.txt') else 300
for v in ('frente','lado','costas'):
    a=Image.open(p+f'desenho/{v}_2x.png').convert('RGB');b=Image.open(p+f'fotos/{v}.png').convert('RGB')
    k=d['cm']/(100/M);AW,AH=a.size;b=b.resize((int(b.width*k),int(b.height*k)),3);cx=b.width//2;b=b.crop((cx-AW//2,b.height//2-AH//2,cx+AW//2,b.height//2+AH//2))
    W+=[a.resize((AW//2,AH//2)),b.resize((AW//2,AH//2),3)]
w=max(W[0].width+W[1].width+W[2].width,1);o=Image.new('RGB',(sum(i.width for i in W[:6]),W[0].height));x=0
for i in W: o.paste(i,(x,0));x+=i.width
o.save(f'shots/esc/{s}.jpg',quality=90);print(o.size)
