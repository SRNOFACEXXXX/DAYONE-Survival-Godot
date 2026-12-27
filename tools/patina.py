"""patina.py ARQ.json... : quanto o pé apoiado escorrega (cm) e quantos passos dá parado"""
import json,sys,math
for f in sys.argv[1:]:
    M=json.load(open(f)); pior=(0,0,''); tot=0; passos=0; no=dict(l=0,r=0)
    for i in range(1,len(M)):
        a,b=M[i-1],M[i]
        if 'w' not in b: continue
        for s in 'lr':
            d=math.dist(a['w'][s],b['w'][s])*100
            if max(a[s][5],b[s][5])<.021 and d>1.2:
                tot+=d
                if d>pior[0]: pior=(round(d,1),i,s)
            alto=b[s][5]>.028 and b['v']<.05
            if alto and not no[s]: passos+=1
            no[s]=alto
    print('%-34s escorrega %5.0fcm  pior quadro %s  passos parado %d'%(f.split('/')[-1][:-5],tot,pior,passos))
