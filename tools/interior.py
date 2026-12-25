"""junta as medidas das casas em game/w/interior.json; o 8º valor de cada vão diz se a casa já tem folha de porta no modelo"""
import json,glob,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_porta_dados import CASA
D={}
for p in sorted(glob.glob('src_assets/interior_c_*.json')):
    n=os.path.basename(p)[9:-5]; d=json.load(open(p)); C=CASA[n]['vaos']; assert len(C)==len(d['vaos']),n
    d['vaos']=[list(v[:7])+[c[7]] for v,c in zip(d['vaos'],C)]; assert all(v[0]==c[0] for v,c in zip(d['vaos'],C)),n
    D[n]=d
json.dump(D,open('game/w/interior.json','w')); print(len(D),'casas',sum(v[7]!=0 for d in D.values() for v in d['vaos']),'vãos com folha')
