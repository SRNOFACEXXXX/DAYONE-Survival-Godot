import re,glob; from PIL import Image,ImageDraw
V={}
for f in glob.glob('shots/pl_*.log'):
    for l in open(f,errors='replace'):
        if l.startswith('VISTA'): _,n,k,s,*m=l.split(); V.setdefault(n,{})[k]=(float(s),[float(x) for x in m])
for n,vs in V.items():
    F=Image.new('RGB',(1800,1200))
    for i,k in enumerate(('frente','direita','cima','fundo')):
        s,m=vs[k]; im=Image.open(f'shots/pl_{n}_{k}.png').convert('RGB'); d=ImageDraw.Draw(im); q=900/s
        hx,sg=(m[0],1) if k in('frente','cima') else ((m[1],1) if k=='direita' else (m[0],-1)); vy=m[1] if k=='cima' else m[2]
        for t in range(-40,41):
            x=450+(t-hx)*q*sg; y=300-(t-vy)*q
            if 0<=x<900: d.line((x,0,x,600),fill=(255,0,0) if t==0 else (90,160,255)); d.text((x+2,2),str(t),fill=(255,255,0))
            if 0<=y<600: d.line((0,y,900,y),fill=(255,0,0) if t==0 else (90,160,255)); d.text((2,y+1),str(t),fill=(255,255,0))
        d.text((400,585),n+' '+k,fill=(0,255,0)); F.paste(im,(i%2*900,i//2*600))
    F.save(f'shots/planta_{n}.png')
