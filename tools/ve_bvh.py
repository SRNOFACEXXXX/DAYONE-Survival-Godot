"""Resumo de capturas: por meio segundo, velocidade local (frente/lado), altura do quadril e do pé mais baixo. uso: ve_bvh.py nome..."""
import sys,numpy as np; sys.path.insert(0,'tools'); from bvh import ler
for f in sys.argv[1:]:
    b=ler(f'src_assets/dl/bvh/{f}.bvh'); n=b['n']; P=b['P']; dt=b['dt']; h=P[:,n['Hips']]; T=len(P)*dt; x=P[:,n['LeftUpLeg']]-P[:,n['RightUpLeg']]; fr=np.cross(x,[0,1,0]); fr/=np.linalg.norm(fr,axis=1)[:,None]; la=x/np.linalg.norm(x,axis=1)[:,None]; k=max(int(.5/dt),1); y0=np.percentile(P[:,[n['LeftToeBase'],n['RightToeBase']],1],5); o=[]
    for i in range(0,len(P)-k,k): v=(h[i+k]-h[i])/(k*dt); o.append('%.1f/%.1f h%.2f p%.2f'%(v@fr[i+k//2],v@la[i+k//2],h[i:i+k,1].max()-y0,P[i:i+k][:,[n['LeftToeBase'],n['RightToeBase']],1].min(1).max()-y0))
    print(f,'%.1fs'%T,' | '.join(o[:34]))
