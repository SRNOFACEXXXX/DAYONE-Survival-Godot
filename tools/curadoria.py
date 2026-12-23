"""Monta pontos de foto (um por tipo de asset + prédios autorais que sobraram), na altura do olho. uso: curadoria.py -> shots/pontos_*.txt"""
import json,math
from collections import Counter,defaultdict
W=json.load(open('game/w/world.json',encoding='utf8')); M=json.load(open('game/a/props.json')); T=json.load(open('src_assets/troca.json')); print('troca.json',type(T).__name__,str(T)[:160])
fora=T[0]; morto={q[6] for q in fora if len(q)>6}; viv=[b for b in W['buildings'] if b['id'] not in morto and b['style']!='bunker']; print('autorais que sobraram',Counter(b['style'] for b in viv))
C=[(p[0],p[1],p[3],p[4],M[p[0]]['d'][0]*p[5],M[p[0]]['d'][2]*p[5]) for p in W['props'] if p[0][:2]=='c_' and p[0]!='c_galpao']+[('b_'+b['style'],b['x'],b['z'],b['rot'],b['w'],b['d']) for b in viv]
def livre(x,z,sx,sz,eu): # câmera fora de prédio, e linha até o alvo sem outro prédio
    for t in(0,.35,.7,.85):
        a,b=x+(sx-x)*t,z+(sz-z)*t
        for q in C:
            if q is eu: continue
            dx,dz=a-q[1],b-q[2]
            if abs(dx)+abs(dz)>45: continue
            c,s=math.cos(q[3]),math.sin(q[3]); u,v=dx*c-dz*s,dx*s+dz*c
            if abs(u)<q[4]/2+.6 and abs(v)<q[5]/2+.6: return False
    return min(((t[1]-x)**2+(t[2]-z)**2 for t in W['trees']),default=99)>9
def foto(n,x,z,rot,w,d,h,eu):
    for ang in(.55,-.55,.2,-.2,.9,-.9):
        for k in(.8,1.):
            D=max(w,h*1.5,d*.8)*k+d/2*.8+(.6 if w<6 else 1.5); a=rot+ang; cx,cz=x+math.sin(a)*D,z+math.cos(a)*D
            if livre(cx,cz,x+math.sin(a)*d/2,z+math.cos(a)*d/2,eu): return f'{n}:{cx:.1f}:{cz:.1f}:1.65:{math.degrees(a):.0f}:{min(12,max(-14,math.degrees(math.atan2(h*.5-1.65,D)))):.0f}:62'
P=[]; vis=Counter()
for q in C:
    n=q[0]; lim=2 if n[:2]=='b_' else 1
    if vis[n]>=lim: continue
    f=foto(n+(str(vis[n]) if n[:2]=='b_' else ''),*q[1:],M[n]['d'][1] if n in M else 6,q)
    if f: P.append(f); vis[n]+=1
for n in('sedan','pickup','caminhao','van','van_hera','onibus','boat_wreck','generator','watertower','tower','crate_a','barrier_a','utility_box','lpg','bench','barrel_b','trashcan','milcrate','fence_wood','fence_10','log','rock_big','boulder','stump','cardboard','trashbag','catavento','cruz','sacos','tyre','plastic_chair','lamp'):
    for p in W['props']:
        if p[0]==n:
            d=M[n]['d']; f=foto(n,p[1],p[3],p[4],d[0]*p[5],d[2]*p[5],d[1]*p[5],None)
            if f: P.append(f); vis[n]+=1; break
print(len(P),'sem foto',[n for n in M if n not in vis and any(p[0]==n for p in W['props'])])
open('shots/pontos.txt','w').write(','.join(P))
