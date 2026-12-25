# junta fotos em tira: tiras.py saida.jpg largura_util(0-1) nome1 nome2 ... ('+' quebra a linha)
import sys; from PIL import Image
o,f,*N=sys.argv[1:]; f=float(f); L=[[]]
for n in N:
    if n=='+': L.append([])
    else: L[-1].append(n)
W=1920//max(map(len,L)); T=[]
for l in L:
    r=[]
    for n in l: m=Image.open(f'shots/{n}.png').convert('RGB'); w,h=m.size; m=m.crop((int(w*(1-f)/2),0,int(w*(1+f)/2),h)); r.append(m.resize((W,int(m.height*W/m.width))).point(lambda v:min(255,int((v/255)**.8*255))))
    T.append(r)
F=Image.new('RGB',(1920,sum(r[0].height for r in T))); y=0
for r in T:
    for i,m in enumerate(r): F.paste(m,(i*W,y))
    y+=r[0].height
F.save('shots/'+o,quality=90)
