# refaz as poças (peças 4 e 5) do atlas de sangue: contorno arredondado com lóbulos e gotas soltas em volta. Uso: python tools/pocas.py
from PIL import Image; import numpy as np
P='game/a/tex/gore_sangue.png'; im=Image.open(P).convert('RGBA'); A=np.asarray(im).copy(); h,w=A.shape[:2]; s=w//4; r=np.random.default_rng(11)
Y,X=np.mgrid[0:s,0:s]; x=(X-s/2)/(s/2); y=(Y-s/2)/(s/2)
def bola(cx,cy,ra,am,k):
    dx,dy=x-cx,y-cy; g=np.arctan2(dy,dx); R=np.ones_like(x)
    for n in range(2,k): R+=am/n**.9*np.sin(n*g+r.uniform(0,6.28))*r.uniform(.4,1.)
    return ra*R-np.hypot(dx,dy)
for t in (4,5):
    d=bola(0,0,.50 if t==4 else .40,.16,13)
    for _ in range(5): g=r.uniform(0,6.28); q=r.uniform(.28,.42); d=np.logaddexp(d*26,bola(np.cos(g)*q,np.sin(g)*q,r.uniform(.10,.2),.1,8)*26)/26 # lóbulos fundidos
    for _ in range(26): g=r.uniform(0,6.28); q=r.uniform(.6,.9); d=np.maximum(d,bola(np.cos(g)*q,np.sin(g)*q,r.uniform(.008,.032),.08,6))
    a=np.clip(d/.05+.25,0,1)*np.clip((.97-np.maximum(abs(x),abs(y)))*20,0,1); A[s:2*s,(t-4)*s:(t-3)*s,3]=(a*250).astype(np.uint8)
Image.fromarray(A).save(P); a=Image.fromarray(A[...,3]); a.resize((1200,600)).save('shots/mo.jpg')
