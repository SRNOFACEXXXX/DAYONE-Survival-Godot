"""esc_grito.py ENTRADA.glb SAIDA.glb [ABERTO 0..1] : põe a animação "grito" (a cabeça abre em flor, treme e fecha).
Com o terceiro número, em vez de animar deixa parado nessa abertura (para foto)."""
import sys,json,struct,math
b=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
nos={x.get('name'):i for i,x in enumerate(j['nodes'])}; import os
CFG=json.load(open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])),'..','grito.json')))['ossos']   # [osso, eixo, graus, atraso]
def quat(e,g): h=math.radians(g)/2; l=math.sqrt(sum(v*v for v in e)); s=math.sin(h)/l; return [e[0]*s,e[1]*s,e[2]*s,math.cos(h)]
def suave(t): t=min(1,max(0,t)); return t*t*(3-2*t)
def abre(t,i):
    at=CFG[i][3]*3; 
    if t<.45: return -.035*math.sin(t/.45*math.pi)
    k=suave((t-.45-at*.35)/.28); k+=.10*math.sin(min(1,max(0,(t-.70)/.25))*math.pi)
    trem=(.028*math.sin(t*61+i)+.018*math.sin(t*97+i*2))*suave((t-.7)/.1)*suave((2.35-t)/.2)
    return (k+trem)*(1-suave((t-2.35-at*.5)/.55)) if t>2.35 else k+trem
if len(sys.argv)>3:
    k=float(sys.argv[3])
    for o,e,g,_ in CFG: j['nodes'][nos[o]]['rotation']=quat(e,g*k)
else:
    T=[f/30 for f in range(0,100)]; extra=b''; an={'name':'grito','channels':[],'samplers':[]}
    def poe(v,tipo):
        global extra
        d=struct.pack('<%df'%len(v),*v); o=len(B)+(-len(B)%4)+len(extra); extra+=d; j['bufferViews'].append({'buffer':0,'byteOffset':o,'byteLength':len(d)}); a={'bufferView':len(j['bufferViews'])-1,'componentType':5126,'count':len(v)//(4 if tipo=='VEC4' else 1),'type':tipo}
        if tipo=='SCALAR': a['min']=[min(v)]; a['max']=[max(v)]
        j['accessors'].append(a); return len(j['accessors'])-1
    ti=poe(T,'SCALAR')
    for i,(nome,e,g,_) in enumerate(CFG):
        if 1:
            an['samplers'].append({'input':ti,'output':poe([v for t in T for v in quat(e,g*abre(t,i))],'VEC4'),'interpolation':'LINEAR'}); an['channels'].append({'sampler':len(an['samplers'])-1,'target':{'node':nos[nome],'path':'rotation'}})
    j['animations']=[an]; B=B+b'\0'*(-len(B)%4)+extra; j['buffers'][0]['byteLength']=len(B); print('grito: %.1f s, %d ossos'%(T[-1],len(an['channels'])))
js=json.dumps(j,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); B+=b'\0'*(-len(B)%4)
open(sys.argv[2],'wb').write(struct.pack('<III',0x46546c67,2,28+len(js)+len(B))+struct.pack('<II',len(js),0x4e4f534a)+js+struct.pack('<II',len(B),0x4e4942)+B)
