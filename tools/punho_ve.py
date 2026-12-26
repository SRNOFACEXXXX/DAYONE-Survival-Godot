"""python tools/punho_ve.py: punhos do vigia em repouso e com a mão dobrada -> shots/punho.jpg"""
import sys; sys.path.insert(0,'tools'); import numpy as np, pega
from PIL import Image
O=[(pega.Mao('vigia',(n,)),c) for n,c in(('vig_luva',(200,140,90)),('vig_jaqueta',(120,150,110)))]
def gira(M,s,ax,a):
    x,y,z=ax/np.linalg.norm(ax); K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); R=np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K; h=M.H['hand_'+s]; w=M.W[:,[i for i,n in enumerate(M.nm) if n.endswith('_'+s) and n.split('_')[0] in('hand','thumb','index','middle','ring','pinky')]].sum(1)[:,None]; return M.V*(1-w)+((M.V-h)@R.T+h)*w
L=[]
for s in 'lr':
    M=O[0][0]; c=M.H['hand_'+s]; q=pega.quadro(M.H,s)
    for ax,a in((q[:,1],0),(q[:,1],.9),(q[:,1],-.9),(q[:,2],.5)): L.append(pega.desenha([(gira(m,s,ax,a),m.T,k) for m,k in O],(0,.1,-1) if s=='l' else (0,.1,1),c,1700))
S=Image.new('RGB',(1840,800)); [S.paste(p,(460*(i%4),400*(i//4))) for i,p in enumerate(L)]; S.save('shots/punho.jpg')
