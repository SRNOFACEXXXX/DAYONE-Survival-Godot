# grossura do braço ao longo do comprimento (cm), homem x sobrevivente, na pose de descanso
import json,struct,numpy as np
T={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}
def L(q):
    b=open(f'game/a/char/{q}.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); bi=memoryview(b)[28+n:]; pre={'homem':'ho_','sobrevivente':'su_'}[q]
    def ac(i,k): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; return np.frombuffer(bi,T[a['componentType']],a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    N=j['nodes']; pai={c:i for i,x in enumerate(N) for c in x.get('children',[])}
    def M(i):
        x=N[i]; m=np.eye(4)
        if 'matrix' in x: m=np.array(x['matrix']).reshape(4,4).T
        else:
            X,Y,Z,W=x.get('rotation',[0,0,0,1]); R=np.array([[1-2*(Y*Y+Z*Z),2*(X*Y-Z*W),2*(X*Z+Y*W)],[2*(X*Y+Z*W),1-2*(X*X+Z*Z),2*(Y*Z-X*W)],[2*(X*Z-Y*W),2*(Y*Z+X*W),1-2*(X*X+Y*Y)]]); m[:3,:3]=R*np.array(x.get('scale',[1,1,1])); m[:3,3]=x.get('translation',[0,0,0])
        return M(pai[i])@m if i in pai else m
    J={x['name']:M(i)[:3,3] for i,x in enumerate(N) if x.get('name','') in('upperarm_r','lowerarm_r','hand_r')}
    a,b_,c=J['upperarm_r'],J['lowerarm_r'],J['hand_r']; print(q,'braço %.1f antebraço %.1f cm'%(100*np.linalg.norm(b_-a),100*np.linalg.norm(c-b_)))
    for x in N:
        nm=x.get('name','')
        if 'mesh' not in x or not nm.startswith(pre) or 'raco' not in nm and 'anga' not in nm and 'camisa' not in nm and 'jaq' not in nm: continue
        P=ac(j['meshes'][x['mesh']]['primitives'][0]['attributes']['POSITION'],3); s=''
        for A,B,t0 in((a,b_,0),(b_,c,1)):
            d=B-A; l=np.linalg.norm(d); d=d/l; u=(P-A)@d/l; r=np.linalg.norm(P-A-np.outer(u*l,d),axis=1)
            for t in np.arange(.05,1,.1):
                m=(abs(u-t)<.03)&(r<.13); s+=' %4.1f'%(100*np.median(r[m])) if m.sum()>20 else '    -'
            s+=' |'
        print('  %-12s'%nm,s)
L('homem'); L('sobrevivente')
