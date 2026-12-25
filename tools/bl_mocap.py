"""FBX/GLB com animação -> npz por clipe (posição e rotação global de cada osso a 30 q/s, z para cima, metros) para tools/bl_mov.py.
blender -b --factory-startup -P bl_mocap.py -- SAIDA arquivo[:nome] arquivo..."""
import bpy,sys,os,numpy as np
a=sys.argv[sys.argv.index('--')+1:]; O=a[0]; os.makedirs(O,exist_ok=True); FPS=30
for arq in a[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
    nome=os.path.splitext(os.path.basename(arq))[0].lower().replace(' ','_')
    try:
        if arq.lower().endswith('.fbx'): bpy.ops.import_scene.fbx(filepath=arq,automatic_bone_orientation=False,ignore_leaf_bones=True)
        else: bpy.ops.import_scene.gltf(filepath=arq)
    except Exception as e: print('ERRO',nome,str(e)[:150]); continue
    rg=[o for o in bpy.data.objects if o.type=='ARMATURE']
    if not rg: print('SEM ESQUELETO',nome); continue
    rg=max(rg,key=lambda o:len(o.data.bones)); f=S.render.fps/S.render.fps_base; AC=list(bpy.data.actions); rg.animation_data_create()
    for t in list(rg.animation_data.nla_tracks): t.mute=True
    B=[b.name for b in rg.data.bones]; par=[B.index(b.parent.name) if b.parent else -1 for b in rg.data.bones]
    for act in (AC if not arq.lower().endswith('.fbx') or len(AC)>1 else AC[:1]):
        if not any('pose.bones' in c.data_path for c in act.fcurves): continue
        rg.animation_data.action=act
        try: rg.animation_data.action_slot=act.slots[0]
        except Exception: pass
        f0,f1=act.frame_range; n=max(2,int(round((f1-f0)/f*FPS))+1); P=np.zeros((n,len(B),3),np.float32); R=np.zeros((n,len(B),3,3),np.float32)
        for i in range(n):
            x=f0+i*f/FPS; S.frame_set(int(x),subframe=x-int(x)); W=rg.matrix_world
            for k,b in enumerate(rg.pose.bones): m=W@b.matrix; P[i,k]=m.translation; q=m.to_quaternion().to_matrix(); R[i,k]=q
        W=rg.matrix_world; RP=np.array([(W@b.matrix_local).translation for b in rg.data.bones],np.float32); RR=np.array([(W@b.matrix_local).to_quaternion().to_matrix() for b in rg.data.bones],np.float32)
        if any(b=='LeftLeg' for b in B) and 'Hips' not in B: # Motifect: o quadril é o próprio objeto
            HP=[]; HR=[]
            for i in range(n): x=f0+i*f/FPS; S.frame_set(int(x),subframe=x-int(x)); HP.append(rg.matrix_world.translation[:]); HR.append(rg.matrix_world.to_quaternion().to_matrix())
            e_=rg.matrix_world.to_scale().x; RP=np.array([b.head_local*e_ for b in rg.data.bones],np.float32); RR=np.array([b.matrix_local.to_quaternion().to_matrix() for b in rg.data.bones],np.float32)
            P=np.concatenate([np.array(HP,np.float32)[:,None],P],1); R=np.concatenate([np.array(HR,np.float32)[:,None],R],1); RP=np.concatenate([np.zeros((1,3)),RP]); RR=np.concatenate([np.eye(3)[None],RR]); B_=['Hips']+B; par_=[-1]+[p+1 if p>=0 else 0 for p in par]
        else: B_,par_=B,par
        nm=nome if len(AC)==1 else nome+'__'+act.name.split('|')[-1].lower().replace(' ','_').replace('/','_').replace(':','_'); np.savez_compressed(f'{O}/{nm}.npz',P=P,R=R,RP=RP,RR=RR,B=B_,par=par_); print('OK',nm,n,'quadros',len(B),'ossos alt',round(float(P[0,:,2].max()-P[0,:,2].min()),2))
