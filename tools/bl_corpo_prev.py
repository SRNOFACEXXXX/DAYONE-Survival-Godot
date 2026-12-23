"""prévia texturizada. -- i  (0 frente, 1 costas, 2 rosto, 3 pés, 4 braço dir.)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl_corpo import *
i=int(sys.argv[-1]); bpy.ops.wm.open_mainfile(filepath=R+'/src_assets/corpo_2.blend')
for m in D.materials:
    if not m.name.startswith('sv_') or not os.path.exists(X+m.name+'_a.png'): continue
    m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; o=N('ShaderNodeOutputMaterial'); b=N('ShaderNodeBsdfPrincipled'); L=t.links.new; L(b.outputs[0],o.inputs[0]); a=N('ShaderNodeTexImage'); a.image=D.images.load(X+m.name+'_a.png'); a.image.alpha_mode='CHANNEL_PACKED'; L(a.outputs[0],b.inputs['Base Color'])
    if m.name!='sv_olho': g=N('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.42; L(a.outputs[1],g.inputs[0]); L(g.outputs[0],b.inputs['Alpha'])
    q=N('ShaderNodeTexImage'); q.image=D.images.load(X+m.name+'_n.png'); q.image.colorspace_settings.name='Non-Color'; q.image.alpha_mode='CHANNEL_PACKED'; s=N('ShaderNodeSeparateColor'); L(q.outputs[0],s.inputs[0]); L(s.outputs[0],b.inputs['Roughness']); c=N('ShaderNodeCombineColor'); c.inputs[2].default_value=.95; L(q.outputs[1],c.inputs[0]); L(s.outputs[1],c.inputs[1]); k=N('ShaderNodeNormalMap'); L(c.outputs[0],k.inputs[1]); L(k.outputs[0],b.inputs['Normal'])
CM=[((.9,-3.3,1.2),(0,0,.92),50,560,840),((-1.2,2.9,1.3),(0,0,.95),50,560,840),((.20,-.80,1.70),(0,0,1.65),62,700,840),((.75,-.85,.55),(.05,-.05,.10),45,700,560),((-1.05,-.95,1.35),(-.45,-.05,1.12),50,700,560)]
C.scene.cycles.samples=10; prev(None,f'cs{i}_',[CM[i]])
