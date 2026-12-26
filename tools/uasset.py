"""Lê animações (AnimSequence) e o esqueleto de pacotes .uasset da UE 4.2x sem Unreal.
python -I tools/uasset.py PASTA saida.npz-dir   -> um npz por clipe: nomes, pos(q,t,3) cm, rot(q,t,4 xyzw), dur, curvas"""
import struct,sys,os,numpy as np
class P:
    def __init__(s,f):
        s.d=open(f,'rb').read(); s.o=0; r=s
        tag,leg,_,s.v,_=r.u('<IiiiI'); assert tag==0x9E2A83C1
        n,=r.u('<i'); s.cv={}
        for _ in range(n): g=r.b(16).hex(); s.cv[g],=r.u('<i')
        r.u('<i'); r.fs(); s.fl,nc,no=r.u('<Iii')
        if s.v>=516 and not s.fl&0x80000000: r.fs()
        r.u('<ii'); ec,eo,ic,io=r.u('<iiii')
        s.o=no; s.N=[]
        for _ in range(nc): s.N.append(r.fs()); r.o+=4
        s.o=io; s.I=[]
        for _ in range(ic):
            a=[r.nm(),r.nm(),r.u('<i')[0],r.nm()]
            if s.v>=520 and not s.fl&0x80000000: r.nm()
            s.I.append(a)
        s.o=eo; s.E=[]
        for _ in range(ec):
            c,_,_,ou=r.u('<iiii'); n=r.nm(); _,sz,of=r.u('<Iqq'); r.o+=12+16+4+8+20; s.E.append((c,n,sz,of,ou))
    def b(s,n): s.o+=n; return s.d[s.o-n:s.o]
    def u(s,f): n=struct.calcsize(f); s.o+=n; return struct.unpack(f,s.d[s.o-n:s.o])
    def fs(s):
        n,=s.u('<i')
        if n<0: return s.b(-2*n)[:-2].decode('utf-16le')
        return s.b(n)[:-1].decode('latin1') if n else ''
    def nm(s):
        i,k=s.u('<ii'); assert 0<=i<len(s.N),(i,s.o); return s.N[i]+(f'_{k-1}' if k else '')
    def cls(s,c): return s.I[-c-1][3] if c<0 else s.E[c-1][1] if c else ''
    def props(s):
        R={}
        while 1:
            n=s.nm()
            if n=='None': return R
            t=s.nm(); sz,_=s.u('<ii'); ex=None; inn=None
            if t=='StructProperty': ex=s.nm(); s.b(16)
            elif t=='BoolProperty': ex=s.u('<B')[0]
            elif t in('ByteProperty','EnumProperty'): ex=s.nm()
            elif t in('ArrayProperty','SetProperty'): inn=s.nm()
            elif t=='MapProperty': inn=s.nm(); s.nm()
            if s.u('<B')[0]: s.b(16)
            e=s.o+sz
            try: R[n]=s.val(t,ex,inn,sz)
            except Exception as x: R[n]=('?',t,ex,inn,str(x)[:50])
            s.o=e
    def val(s,t,ex,inn,sz):
        if t=='BoolProperty': return ex
        if t in('IntProperty',): return s.u('<i')[0]
        if t=='FloatProperty': return s.u('<f')[0]
        if t=='NameProperty': return s.nm()
        if t=='StrProperty': return s.fs()
        if t=='ObjectProperty': return s.cls(s.u('<i')[0])
        if t in('EnumProperty',): return s.nm()
        if t=='StructProperty':
            if ex in('Vector','Rotator'): return s.u('<3f')
            if ex=='Quat': return s.u('<4f')
            if ex=='RichCurveKey': s.o+=3; return s.u('<ff')+s.u('<4f')
            if ex in('Guid','LinearColor'): return None
            return s.props()
        if t=='ArrayProperty':
            n,=s.u('<i')
            if inn=='StructProperty':
                s.nm(); s.nm(); s.u('<ii'); st=s.nm(); s.b(16); s.b(1)
                return [s.val('StructProperty',st,None,0) for _ in range(n)]
            return [s.val(inn,None,None,0) for _ in range(n)]
        return None
    def bulk(s,k):
        es,n=s.u('<ii'); assert es==k*4 or n==0,(es,n); return np.frombuffer(s.b(es*n),'<f4').reshape(-1,k)
    def anim(s):
        for c,n,sz,of,ou in s.E:
            if s.cls(c)!='AnimSequence': continue
            s.o=of; pr=s.props(); s.pr=pr
            if s.u('<i')[0]: s.b(16)
            s.b(16); s.b(2); m,=s.u('<i'); T=[(s.bulk(3),s.bulk(4),s.bulk(3)) for _ in range(m)]
            return n,pr,T
def curvas(pr):
    R={}
    for c in (pr.get('RawCurveData') or {}).get('FloatCurves') or []:
        try: k=c['FloatCurve']['Keys']; R[c['Name']['DisplayName']]=[(a[0],a[1]) for a in k]
        except Exception: pass
    return R
if __name__=='__main__':
    src,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True); ok=0
    for r,_,fs in os.walk(src):
        for f in sorted(fs):
            if not f.endswith('.uasset'): continue
            try: p=P(os.path.join(r,f)); a=p.anim()
            except Exception as x: print('ERRO',f,type(x).__name__,str(x)[:120]); continue
            if not a: continue
            n,pr,T=a; q=pr['NumFrames']; nm=pr['AnimationTrackNames']; ex=lambda k:np.repeat(k,q,0) if len(k)==1 else k
            pos=np.stack([ex(t[0]) for t in T],1); rot=np.stack([ex(t[1]) for t in T],1); C=curvas(pr)
            np.savez_compressed(os.path.join(out,f[:-7]+'.npz'),nomes=np.array(nm),pos=pos,rot=rot,dur=pr['SequenceLength'],curvas=np.array(repr(C))); ok+=1
            print(f[:-7],q,round(pr['SequenceLength'],2),len(nm),list(C)[:12] if len(sys.argv)>3 else '')
    print('clipes',ok)
