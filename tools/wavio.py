import numpy as np,struct
def rd(p):
    b=open(p,'rb').read(); i=12; sr=ch=bt=0; d=b''; fmt=1
    while i+8<=len(b):
        k=b[i:i+4]; n=struct.unpack('<I',b[i+4:i+8])[0]
        if k==b'fmt ': fmt,ch,sr,_,_,bt=struct.unpack('<HHIIHH',b[i+8:i+24]); fmt=struct.unpack('<H',b[i+32:i+34])[0] if fmt==0xFFFE else fmt
        if k==b'data': d=b[i+8:i+8+n]
        i+=8+n+(n&1)
    if fmt==3: a=np.frombuffer(d[:len(d)//4*4],'<f4').astype(float)
    elif bt==24: u=np.frombuffer(d[:len(d)//3*3],np.uint8).reshape(-1,3).astype(np.int32); a=((u[:,0]<<8|u[:,1]<<16|u[:,2]<<24)>>8)/8388608.
    else: a=np.frombuffer(d[:len(d)//2*2],'<i2')/32768.
    a=a[:len(a)//ch*ch].reshape(-1,ch); return a,sr
def wr(p,a,sr):
    a=np.asarray(a); a=a if a.ndim==2 else a[:,None]; d=(np.clip(a,-1,1)*32767).astype('<i2').tobytes(); open(p,'wb').write(b'RIFF'+struct.pack('<I',36+len(d))+b'WAVEfmt '+struct.pack('<IHHIIHH',16,1,a.shape[1],sr,sr*a.shape[1]*2,a.shape[1]*2,16)+b'data'+struct.pack('<I',len(d))+d)
