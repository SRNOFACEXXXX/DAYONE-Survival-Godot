import sys; sys.path.insert(0,'tools'); from pega import Mao
import numpy as np
M=Mao('sobrevivente',('su_medida_m',))
for L in 'rl':
    V,T,W,nm=M.lado(L); d=W.argmax(1); print(L,len(V),{b:int((d==i).sum()) for i,b in enumerate(nm)})
    for f in('index','middle','ring','pinky','thumb'):
        for i in(1,2,3):
            b=f'{f}_0{i}_{L}'; print(b,'dist min do ponto da junta à pele %.4f'%np.linalg.norm(M.V-M.H[b],axis=1).min(),end='; ')
    print()
