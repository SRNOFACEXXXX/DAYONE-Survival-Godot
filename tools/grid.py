import sys;from PIL import Image
n=sys.argv[1:];c=2;W=Image.new('RGB',(1600,450*((len(n)+1)//2)))
for i,f in enumerate(n): W.paste(Image.open(f'shots/{f}.png').convert('RGB').resize((800,450)),(i%2*800,i//2*450))
W.save('shots/crop.jpg',quality=87)
