"""Raios horizontais por dentro das casas: posições das paredes. -- nome..."""
import bpy,sys,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=bpy.data
for n in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{R}/game/a/props/{n}.glb'); V=[];F=[]
    for o in D.objects:
        if o.type!='MESH': continue
        k=len(V); V+=[o.matrix_world@v.co for v in o.data.vertices]; F+=[[k+i for i in p.vertices] for p in o.data.polygons]
    B=BVHTree.FromPolygons(V,F); lo=[min(v[k] for v in V) for k in range(3)]; hi=[max(v[k] for v in V) for k in range(3)]
    def r(o,d):
        o=Vector(o); d=Vector(d); L=[]
        for _ in range(24):
            h=B.ray_cast(o,d)
            if h[0] is None: break
            c=h[0][0] if d.x else (h[0][1] if d.y else h[0][2]); L.append(round(c,2)); o=h[0]+d*.004
        return L
    print('##',n,'faces',len(F))
    for z in(1.3,1.9):
        for x in(-.6,0,.6): print(' z%.1f x %.1f -> y'%(z,x*hi[0]),r((x*hi[0],-30,z),(0,1,0)))
        for y in(-.6,0,.6): print(' z%.1f y %.1f -> x'%(z,y*hi[1]),r((-30,y*hi[1],z),(1,0,0)))
    print(' vertical centro z',r((.3,.3,-5),(0,0,1)),r((-1.5,1.5,-5),(0,0,1)))
