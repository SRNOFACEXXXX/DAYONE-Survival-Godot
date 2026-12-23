"""Baixa assets CC0 do Poly Haven. uso: fetch.py m:barrel_03 t:brown_mud h:x_puresky ...  (idempotente)"""
import sys,json,os,urllib.request as U
from concurrent.futures import ThreadPoolExecutor as T
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src_assets')
def get(u):
    return U.urlopen(U.Request(u,headers={'User-Agent':'game-asset-fetcher/1.0'}),timeout=60).read()
def save(u,p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True); b=get(u); open(p+'.part','wb').write(b); os.replace(p+'.part',p)
def job(a):
    k,n=a.split(':')
    try:
        f=json.loads(get('https://api.polyhaven.com/files/'+n)); L=[]
        if k=='m':
            g=f['gltf']['1k']['gltf']; d=f'{R}/models/{n}/'
            L=[(v['url'],d+p) for p,v in g['include'].items()]+[(g['url'],d+n+'.gltf')]
        elif k=='t':
            for m in ('Diffuse','nor_gl','arm','Displacement'):
                if m in f and '1k' in f[m]: L.append((f[m]['1k']['jpg' if 'jpg' in f[m]['1k'] else 'png']['url'],f'{R}/tex/{n}_{m}.jpg'))
        else:
            L=[(f['hdri']['2k']['hdr']['url'],f'{R}/hdri/{n}.hdr'),(f['tonemapped']['url'],f'{R}/hdri/{n}.jpg')]
        for u,p in L: save(u,p)
        return None
    except Exception as e: return f'{a}: {e!r}'[:120]
if __name__=='__main__':
    with T(8) as x: bad=[r for r in x.map(job,sys.argv[1:]) if r]
    print('ok',len(sys.argv)-1-len(bad),'falhas',bad)
