"""Põe número, medida e moldura nos quadros gravados por tools/denso.sh e lista os quadros quebrados.
python tools/denso.py PREFIXO  -> shots/dn/PREFIXO*_p0.jpg ... (vermelho = perna quebrada) e tabela"""
import sys,glob,json,os
from PIL import Image,ImageDraw
D='shots/dn/'; LIM=dict(tras=-3,lado=14,torc=32,salto=38,torn=62)
def ruim(M,i):
    r=[]
    for s in 'lr':
        f,h,tw,an,q,y=M[i][s]
        if f<LIM['tras']: r.append(f'{s} joelho para trás {f:.0f}')
        if h>LIM['lado']: r.append(f'{s} joelho de lado {h:.0f}')
        if abs(tw)>LIM['torc']: r.append(f'{s} tornozelo torcido {tw:.0f}')
        if an>LIM['torn']: r.append(f'{s} tornozelo dobrado {an:.0f}')
        if i and abs(f-M[i-1][s][0])>LIM['salto']: r.append(f'{s} salto do joelho {f-M[i-1][s][0]:.0f}')
        if i and abs(q-M[i-1][s][4])%360>25 and 360-abs(q-M[i-1][s][4])%360>25: r.append(f'{s} coxa girou {q-M[i-1][s][4]:.0f}')
        if y<-.03: r.append(f'{s} pé no chão {y*100:.0f}cm')
    return r
if __name__=='__main__':
    tot=0
    for j in sorted(glob.glob(D+sys.argv[1]+'*.json')):
        n=os.path.basename(j)[:-5]; M=json.load(open(j)); R=[ruim(M,i) for i in range(len(M))]; tot+=len(M); b=sum(1 for x in R if x); mx=lambda k,g=max:g(m[s][k] for m in M for s in 'lr')
        print(f"{n:<16} {len(M):>3}q ruins {b:>3} | joelho {mx(0,min):>4.0f}..{mx(0):<4.0f} lado {mx(1):>3.0f} | tornozelo torce {mx(2,min):>4.0f}..{mx(2):<4.0f} dobra {mx(3):>3.0f} | coxa {mx(4,min):>4.0f}..{mx(4):<4.0f} | pés {min(m['d'] for m in M):.2f}m")
        if '-l' in sys.argv:
            ult=''
            for i,x in enumerate(R):
                k=' '.join(sorted({' '.join(y.split()[:-1]) for y in x}))
                if x and k!=ult: print('     q',i,M[i]['m'],'; '.join(x))
                ult=k
        for t,w,h,cx,por,pas in(('p',350,320,5,25,1),('c',240,360,8,32,2)):
            for f in sorted(glob.glob(f'{D}{n}_{t}[0-9]*.png')):
                k=int(f[:-4].rsplit('_'+t,1)[1]); im=Image.open(f); d=ImageDraw.Draw(im)
                for i in range(por):
                    q=(k*por+i)*pas
                    if q>=len(M): break
                    x,y=i%cx*w,i//cx*h; m=M[q]; d.rectangle((x,y,x+w-1,y+h-1),outline=(255,0,0) if R[q] else (60,60,60),width=4 if R[q] else 1)
                    d.text((x+6,y+5),f"{q}",fill=(255,255,0),font_size=20)
                    if t=='p': d.text((x+44,y+8),f"E {m['l'][0]:.0f}/{m['l'][1]:.0f}/{m['l'][2]:.0f}  D {m['r'][0]:.0f}/{m['r'][1]:.0f}/{m['r'][2]:.0f}",fill=(255,120,120) if R[q] else (255,255,255),font_size=13)
                im.save(f[:-4]+'.jpg',quality=88)
    print('quadros',tot)
