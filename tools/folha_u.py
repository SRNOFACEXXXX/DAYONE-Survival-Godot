import sys
from PIL import Image # folha_u.py n colunas x0 y0 x1 y1 saida: junta shots/u0..un
n,c=int(sys.argv[1]),int(sys.argv[2]); b=tuple(map(int,sys.argv[3:7])); w=2000//c; h=w*(b[3]-b[1])//(b[2]-b[0]); F=Image.new('RGB',(2000,-(-n//c)*h))
for i in range(n): F.paste(Image.open(f'shots/u{i}.png').convert('RGB').crop(b).resize((w,h)),(i%c*w,i//c*h))
F.save('shots/'+sys.argv[7],quality=88)
