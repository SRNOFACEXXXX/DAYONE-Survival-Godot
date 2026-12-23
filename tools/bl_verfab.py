"""Conta e fotografa as variações de uma planta do Megascans: -- pasta"""
import bpy,sys,glob,os,math
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); p=sys.argv[-1]; bpy.ops.wm.read_factory_settings(use_empty=True)
for f in sorted(glob.glob(f'{W}/src_assets/dl/fab/{p}/x/*.fbx')):
    a=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f); o=[q for q in bpy.data.objects if q not in a and q.type=='MESH'][0]; o.data.calc_loop_triangles(); m=o.matrix_world; c=[m@v.co for v in o.data.vertices]
    print('OK',os.path.basename(f)[-13:-4],len(o.data.loop_triangles),'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%sum([(min(v[i] for v in c),max(v[i] for v in c)) for i in range(3)],()),len(o.data.uv_layers))
