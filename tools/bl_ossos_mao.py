import bpy,json,os; R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..').replace('\\','/')
bpy.ops.wm.open_mainfile(filepath=R+'/src_assets/q_3.blend'); b=bpy.data.objects['Rig'].data.bones
json.dump({x.name:[list(x.head_local),list(x.tail_local)] for x in b if x.name[-2:] in('_l','_r') and x.name.split('_')[0] in('hand','lowerarm','index','middle','ring','pinky','thumb')},open(R+'/src_assets/ossos_mao.json','w')); print('OK',[o.name for o in bpy.data.objects])
