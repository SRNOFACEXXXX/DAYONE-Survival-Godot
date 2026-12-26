"""Altura das dobras a partir da normal do autor (integra o gradiente por Fourier) -> src_assets/pers/alt_<peça>.npy, em metros. Serve para a malha ganhar dobra de verdade e para a sombra funda da textura.
python tools/relevo_tecido.py"""
import numpy as np,os
from PIL import Image,ImageFilter
Image.MAX_IMAGE_PIXELS=None
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); T=R+'/src_assets/dl/danly/x/textures/'
def altura(nor,S,m_uv,corte=.10):
    N=np.asarray(Image.open(T+nor).convert('RGB').resize((S,S),Image.LANCZOS),np.float32)/127.5-1; z=np.maximum(N[...,2],.25); gx=np.clip(-N[...,0]/z,-2,2); gy=np.clip(N[...,1]/z,-2,2)
    fora=(np.abs(N[...,0])+np.abs(N[...,1])<.02); gx[fora]=0; gy[fora]=0
    fx=np.fft.rfftfreq(S)*2*np.pi; fy=np.fft.fftfreq(S)[:,None]*2*np.pi; k2=fx**2+fy**2; k2[0,0]=1; H=(-1j*fx*np.fft.rfft2(gx)-1j*fy*np.fft.rfft2(gy))/k2
    k0=2*np.pi/(corte*S); H*=k2/(k2+k0*k0); H[0,0]=0 # tira a deriva larga: fica só a dobra
    return np.fft.irfft2(H,s=(S,S)).astype(np.float32)*m_uv/S
if __name__=='__main__':
    Z=np.load(R+'/src_assets/pers/vig.npz')
    for n,nor,S,pcs in(('roupa','Mil_Suit_R5_normal.png',2048,('vig_jaqueta','vig_calca','vig_bota','vig_luva')),('colete','Mil_Suit_R5__Plate_normal.png',1024,('vig_colete',)),('bolsa','Mil_Suit_R5_Puches_normal.png',1024,('vig_bolsa',)),('touca','Mil_Suit_R5_Head_normal.png',1024,('vig_touca',))):
        p,u=Z[pcs[0]+'_p'],Z[pcs[0]+'_uv']; a=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1); d,e=u[:,1]-u[:,0],u[:,2]-u[:,0]; b=np.abs(d[:,0]*e[:,1]-d[:,1]*e[:,0]); ok=b>1e-9; m=float(np.median(np.sqrt(a[ok]/b[ok])))
        h=altura(nor,S,m); np.save(R+f'/src_assets/pers/alt_{n}.npy',h); print(n,'m/uv',round(m,2),'mm p2/p50/p98',(np.percentile(h[np.abs(h)>1e-6],[2,50,98])*1000).round(1))
        if n=='roupa': Image.fromarray(np.clip(h/.02*127+128,0,255).astype(np.uint8)).resize((1000,1000)).save(R+'/shots/z.jpg')
