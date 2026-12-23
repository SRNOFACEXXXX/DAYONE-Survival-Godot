"""folha.py saida.jpg cols larg a.png b.png ... -> contato"""
import sys; from PIL import Image
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[Image.open(f).convert('RGB') for f in sys.argv[4:]]; I=[i.resize((w,int(i.height*w/i.width))) for i in I]; h=max(i.height for i in I); r=-(-len(I)//c); W=Image.new('RGB',(c*w,r*h))
for k,i in enumerate(I): W.paste(i,(k%c*w,k//c*h))
W.save(o,quality=88)
