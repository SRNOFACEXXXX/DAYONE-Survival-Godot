"""PORTÃO VISUAL: compara nossas capturas com as referências do dono. uso: compare.py  -> shots/compare.jpg + métricas
Pares em docs/refs/pares.json: {"nome":[ref,captura]}"""
import json,os,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); P=json.load(open(R+'/docs/refs/pares.json')); only=sys.argv[1:]
def met(im):
    a=np.asarray(im.resize((320,180)),float)/255; l=a@[.2126,.7152,.0722]; s=(a.max(2)-a.min(2))/np.maximum(a.max(2),1e-3); d=np.abs(np.diff(l,axis=1)).mean()*100
    return dict(luz=l.mean(),contraste=l.std(),sat=s.mean(),quente=(a[...,0]-a[...,2]).mean(),detalhe=d,p5=np.percentile(l,5),p95=np.percentile(l,95))
rows=[]; tot=[]
for n,(r,s) in P.items():
    if only and n not in only or not os.path.exists(f'{R}/shots/{s}'): continue
    A=Image.open(f'{R}/docs/refs/{r}').convert('RGB'); B=Image.open(f'{R}/shots/{s}').convert('RGB'); a,b=met(A),met(B); print(n,' '.join(f'{k}:{a[k]:.2f}/{b[k]:.2f}' for k in a)); tot.append(np.mean([abs(a[k]-b[k])/(abs(a[k])+.12) for k in a])); w=640; rows.append((A.resize((w,360)),B.resize((w,360))))
if rows:
    c=Image.new('RGB',(1280,360*len(rows))); [(c.paste(a,(0,i*360)),c.paste(b,(640,i*360))) for i,(a,b) in enumerate(rows)]; c.save(R+'/shots/compare.jpg',quality=86); print('distância média das referências: %.2f (0 = igual)'%np.mean(tot))
