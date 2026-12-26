"""tiles_troca.py fab|livre [nomes]: põe no jogo a textura escaneada do Fab ou devolve a livre (a do GitHub público)"""
import os,sys,shutil
m=sys.argv[1]; N='src_assets/tiles_novo/'; V='src_assets/tiles_livre/'; J='game/a/tex/'; os.makedirs(V,exist_ok=True)
for f in sorted(os.listdir(N)):
    if len(sys.argv)>2 and f.rsplit('_',1)[0] not in sys.argv[2:]: continue
    if not os.path.exists(V+f): shutil.copy(J+f,V+f) # guarda a livre na primeira vez
    shutil.copy((N if m=='fab' else V)+f,J+f)
print(m,'ok')
