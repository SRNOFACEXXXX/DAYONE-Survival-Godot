"""placas de aviso em tábua: célula de marcas -> placa_q (quarentena), placa_b (biológico), placa_n (não entre)"""
import bpy,sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_props import export,O,R,reset
cel=lambda i:(i%4/4+.006,1-(i//4+1)/4+.006,i%4/4+.244,1-(i//4)/4-.006)
for nome,i in(('placa_q',9),('placa_b',5),('placa_n',1)):
    reset(); V=[];F=[];U=[];M=[]
    def cx(a,b,m=0):
        k=len(V); V.extend([(x,y,z) for z in(a[2],b[2]) for x,y in((a[0],a[1]),(b[0],a[1]),(b[0],b[1]),(a[0],b[1]))])
        for f in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)):
            F.append([k+j for j in f]); M.append(m); U.extend([(V[k+j][2]*.9+a[0],(V[k+j][0]+V[k+j][1])*.9) for j in f])
    for x in(-.55,.55): cx((x-.04,.0,-.3),(x+.04,.08,1.95))
    for j in range(4): cx((-.72+.02*(j%2),-.035,.86+j*.265),(.72-.015*(j%3),0,1.11+j*.265))
    k=len(V); x0,y0,x1,y1=cel(i); V.extend([(-.58,-.042,.83),(.58,-.042,.83),(.58,-.042,1.97),(-.58,-.042,1.97)]); F.append([k,k+1,k+2,k+3]); M.append(1); U.extend([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
    me=bpy.data.meshes.new(nome); me.from_pydata(V,[],F); [me.materials.append(bpy.data.materials.new(m)) for m in('tabua','marcas')]; me.polygons.foreach_set('material_index',M); u=me.uv_layers.new(name='UVMap'); [setattr(u.data[j],'uv',q) for j,q in enumerate(U)]; c=me.color_attributes.new('Color','BYTE_COLOR','CORNER'); [setattr(q,'color',(1,1,1,1)) for q in c.data]
    o=bpy.data.objects.new(nome,me); bpy.context.scene.collection.objects.link(o); export(o,O+nome+'.glb'); json.dump({nome:{'d':[1.44,1.95,.12],'cut':['marcas']}},open(f'{R}/src_assets/meta_m_{nome}.json','w')); print('OK',nome)
