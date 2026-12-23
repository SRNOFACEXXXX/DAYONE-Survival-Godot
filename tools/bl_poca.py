"""poça de sangue: um quadrado no chão com a célula 11 de marcas -> game/a/props/poca.glb"""
import bpy,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_props import export,O,reset
reset(); me=bpy.data.meshes.new('poca'); me.from_pydata([(-.8,-.8,0),(.8,-.8,0),(.8,.8,0),(-.8,.8,0)],[],[(0,1,2,3)]); m=bpy.data.materials.new('marcas'); me.materials.append(m); u=me.uv_layers.new(name='UVMap'); x0,y0,x1,y1=.756,.256,.994,.494
for i,q in enumerate(((x0,y0),(x1,y0),(x1,y1),(x0,y1))): u.data[i].uv=q
c=me.color_attributes.new('Color','BYTE_COLOR','CORNER'); [setattr(k,'color',(1,1,1,1)) for k in c.data]; o=bpy.data.objects.new('poca',me); bpy.context.scene.collection.objects.link(o); export(o,O+'poca.glb')
