"""tiles_fab.py [nomes]: escaneados do Fab (src_assets/dl/tiles/<nome>) -> formato do jogo em src_assets/tiles_novo (não mexe no jogo; quem aplica é tiles_troca.py)
_a: cor + altura (chão) ou 1 | _n: rugosidade, normal y (GL), metal ou oclusão (chão), normal x"""
import os,sys,glob,json,re
import numpy as np
from PIL import Image,ImageFilter
from concurrent.futures import ThreadPoolExecutor
S='src_assets/dl/tiles/'; O='src_assets/tiles_novo/'; os.makedirs(O,exist_ok=True)
NEU={'plaster','plaster_old','plaster_crk','plaster_in','pwood'}; VIRA={'pwood'} # tábua do jogo corre em pé
FONTE={'g_forest':'src_assets/dl/tiles_alt/forest_floor_vl1lfirfw','g_asphalt':'src_assets/dl/tiles_alt/cracked_asphalt_ucumea3kw'}; REP={'brick':2,'conc':2} # repetições dentro da imagem, para o tijolo sair no tamanho real
def pasta(n): return FONTE.get(n,S+n)
def f(n,k):
    g=[p for p in glob.glob(f'{pasta(n)}/**/*.jpg',recursive=True) if re.search('_'+k+r'\.jpg$',p,re.I)]; return g[0] if g else None
def ab(p,m): return np.asarray(Image.open(p).convert(m),dtype='float32')/255
def um(n):
    C=ab(f(n,'BaseColor'),'RGB'); N=ab(f(n,'Normal'),'RGB'); R=ab(f(n,'Roughness'),'L'); H=ab(f(n,'Displacement'),'L') if f(n,'Displacement') else None
    ao=ab(f(n,'AO'),'L') if f(n,'AO') else np.ones_like(R); me=ab(f(n,'Metalness'),'L') if f(n,'Metalness') else np.zeros_like(R)
    s=''
    if H is not None: # sentido do verde: compara com a inclinação do relevo
        gy=np.roll(H,1,0)-np.roll(H,-1,0); gx=np.roll(H,1,1)-np.roll(H,-1,1); cy=np.corrcoef(gy.ravel()[::7],N[...,1].ravel()[::7])[0,1]; cx=np.corrcoef(gx.ravel()[::7],N[...,0].ravel()[::7])[0,1]; s='x %.2f y %.2f'%(cx,cy)
        if cy>0.05: N[...,1]=1-N[...,1]
    v=np.asarray(Image.open(f'src_assets/tiles_livre/{n}_a.png' if os.path.exists(f'src_assets/tiles_livre/{n}_a.png') else f'game/a/tex/{n}_a.png').convert('RGB').resize((64,64),Image.BOX),dtype='float32').reshape(-1,3).mean(0)/255; m=C.reshape(-1,3).mean(0)
    C=C*(1-.35*(1-ao[...,None]))
    if n in NEU: l=C@np.array([.3,.59,.11],'float32'); C=np.clip((C*.25+l[...,None]*.75)/l.mean()*.80,0,1)
    else: C=np.clip(C*(v/np.maximum(m,.02))**(1. if n=='fir_bark' else .7),0,1) # mantém a paleta do mapa
    if n=='g_asphalt': # as rachaduras compridas da textura livre continuam por cima do grão novo
        o=Image.open('game/a/tex/g_asphalt_a.png' if not os.path.exists('src_assets/tiles_livre/g_asphalt_a.png') else 'src_assets/tiles_livre/g_asphalt_a.png').convert('L').resize((2048,2048),Image.BICUBIC); b=np.asarray(o.filter(ImageFilter.GaussianBlur(40)),dtype='float32'); k=np.clip((np.asarray(o,dtype='float32')/b-.45)/.35,.25,1); C*=k[...,None]; R=1-(1-R)*k; H=H*k if H is not None else H
    A=np.dstack([C,H if n.startswith('g_') and H is not None else np.ones_like(R)]); Q=np.dstack([R,N[...,1],ao if n.startswith('g_') else me,N[...,0]])
    if n in VIRA: A=np.rot90(A).copy(); Q=np.rot90(Q).copy(); nx,ny=Q[...,3].copy(),Q[...,1].copy(); Q[...,3]=1-ny; Q[...,1]=nx
    if n in REP: q=REP[n]; A,Q=[np.tile(np.dstack([np.asarray(Image.fromarray(X[...,c]).resize((2048//q,2048//q),Image.BOX)) for c in range(4)]),(q,q,1)) for X in (A,Q)]
    for X,k in((A,'a'),(Q,'n')): Image.fromarray((X*255+.5).clip(0,255).astype('uint8'),'RGBA').save(f'{O}{n}_{k}.png',compress_level=3)
    j=glob.glob(f'{pasta(n)}/**/*.json',recursive=True); t=re.search(r'"physicalSize":\s*"([^"]+)"',open(j[0],encoding='utf8',errors='ignore').read()) if j else None
    return f'{n:12s} normal {s} | lado {t.group(1) if t else "?"} m | cor antiga {np.round(v,2)} nova {np.round(m,2)}'
L=sys.argv[1:] or sorted(os.listdir(S))
with ThreadPoolExecutor(2) as e:
    for r in e.map(um,L): print(r,flush=True)
