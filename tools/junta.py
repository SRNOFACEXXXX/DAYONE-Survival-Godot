"""junta folhas de quadros (shots/<nome>.png) numa imagem: junta.py saida.jpg nome nome..."""
import sys,os
from PIL import Image,ImageDraw
I=[(n,Image.open(f'shots/{n}.png')) for n in sys.argv[2:] if os.path.exists(f'shots/{n}.png')]; F=Image.new('RGB',(max(i.width for _,i in I),sum(i.height for _,i in I))); y=0
for n,i in I: F.paste(i,(0,y)); ImageDraw.Draw(F).text((4,y+4),n,fill=(255,255,0)); y+=i.height
F.save(sys.argv[1],quality=88)
