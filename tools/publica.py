"""Monta a versão completa (versoes/N) e a cópia pública (versoes/github), sem arquivo de licença fechada.
python tools/publica.py 2.5 [-v]   (-v: só mostra o que faria)"""
import os,sys,re,shutil
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); os.chdir(R); V=sys.argv[1]; seco='-v' in sys.argv; ANT='versoes/2.4'; PUB='versoes/github'
FECHADO=r'(^|/)(dt_[a-z]+\.png|mov_\w+_fab\.bin|als_\w+\.bin|pega_quantum\.json|quantum\.glb|pega_sobrevivente\.json|sobrevivente\.glb|sobrevivente_jogo\.scn|su_\w+\.png|ho_\w+\.png|homem\.glb|homem_jogo\.scn|als_homem\.bin|pega_homem\.json|ocl\.bin|ferrao_[an]\.png|gore_\w+\.png|fer_\w+\.wav|i_(cantil|corda|pano)\.glb|f_i_(cantil|corda|pano)_\w+\.png|q_(?!alca|colete|mochila)\w+\.png)(\.import)?$'
def L(r,sem=()): return {os.path.relpath(os.path.join(d,f),r).replace('\\','/') for d,ds,fs in os.walk(r) for f in fs if '.godot' not in d and '.git' not in d.replace('\\','/').split('/') and '__pycache__' not in d}
antes=L(ANT); pub0=L(PUB); fora={f for f in antes if f not in pub0} # o que já ficava de fora continua fora
novo={'game/'+f for f in L('game')}|{'tools/'+f for f in L('tools') if not f.startswith('.')}|{f'docs/{f}' for f in os.listdir('docs') if f.endswith('.md')}|{'JOGAR.cmd'}
src=lambda f:f if os.path.exists(f) else ANT+'/'+f
pubs={f for f in novo if f not in fora and not re.search(FECHADO,f)}; bloq=novo-pubs
print('completa',len(novo),'publica',len(pubs),'fora',len(bloq)); print('saem do público:',sorted(f for f in pub0 if f.split('/')[0]in('game','tools') and f not in pubs)); print('entram no público:',sorted(f for f in pubs-pub0 if not f.endswith('.import')))
if not seco:
    for f in novo:
        d=f'versoes/{V}/'+f; os.makedirs(os.path.dirname(d),exist_ok=True); shutil.copy2(src(f),d)
    for f in pubs:
        d=PUB+'/'+f; os.makedirs(os.path.dirname(d),exist_ok=True)
        if not os.path.exists(d) or open(d,'rb').read()!=open(src(f),'rb').read(): shutil.copy2(src(f),d)
