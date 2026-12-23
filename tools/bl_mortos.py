"""Cadáveres parados a partir dos zumbis animados (CC BY, Tony Flanagan): quedas prontas + sentado na parede + caído de bruços na janela. -- [ver]"""
import bpy,sys,math,os
from mathutils import Vector,Matrix
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/'); F=R+'/src_assets/dl/fab/'
Z={7:'zombie_number_7_animated',8:'zombie_number_8_animated',10:'zombie_number_10_animated'}
S={ # nome: zumbi, clipe, fração, giros extras (osso: eixo do mundo, graus)
'morto_a':(10,'Death',1.,{}),'morto_b':(8,'Dying',1.,{}),'morto_c':(7,'Death',1.,{}),'morto_d':(8,'Death',1.,{}),
'morto_senta':(10,'Idle',0.,1),'morto_senta_b':(8,'Idle',0.,2),'morto_senta_c':(7,'Idle',0.,3)}
def gira(A,no,eixo,g):
    p=next(b for b in A.pose.bones if b.name.split(':')[-1].rsplit('_',1)[0]==no); M=A.matrix_world@p.matrix; o=M.to_translation(); N=Matrix.Translation(o)@Matrix.Rotation(math.radians(g),4,eixo)@Matrix.Translation(-o)@M; p.matrix=A.matrix_world.inverted()@N; bpy.context.view_layer.update()
def aponta(A,no,filho,alvo): # vira o osso para que o filho fique na direção alvo
    q=lambda n:next(b for b in A.pose.bones if b.name.split(':')[-1].rsplit('_',1)[0]==n); p=q(no); a=A.matrix_world@p.head; b=A.matrix_world@q(filho).head; r=(b-a).normalized().rotation_difference(Vector(alvo).normalized()).to_matrix().to_4x4(); M=A.matrix_world@p.matrix; p.matrix=A.matrix_world.inverted()@(Matrix.Translation(a)@r@Matrix.Translation(-a)@M); bpy.context.view_layer.update()
for nome,(z,cl,t,ex) in S.items():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{F}zumbi{z}/{Z[z]}.glb'); s=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(s.objects) if o.name.startswith('Icosphere')]; A=next(o for o in s.objects if o.type=='ARMATURE')
    a=next(x for x in bpy.data.actions if x.name.startswith(cl)); A.animation_data.action=a; a.slots and setattr(A.animation_data,'action_slot',a.slots[0]); s.frame_set(round(a.frame_range[0]+(a.frame_range[1]-a.frame_range[0])*t)); bpy.context.view_layer.update()
    if ex:
        A.animation_data.action=None; f=-1 # de frente para -y
        k={1:(.12,.45,-8,38),2:(-.2,.25,14,48),3:(.3,.1,22,30)}[ex]; sp=.35
        aponta(A,'Spine','Neck',(k[0]*.6,.16*-f*-1,1)); gira(A,'Neck','X',k[3]*.6); gira(A,'Head','X',k[3]*.6); gira(A,'Head','Y',k[2])
        for sd,m in(('Left',1),('Right',-1)):
            up=k[1] if (sd=='Left')==(ex!=2) else 0. # um joelho mais alto
            aponta(A,sd+'UpLeg',sd+'Leg',(m*(.22+.1*ex%.3),-1,up)); aponta(A,sd+'Leg',sd+'Foot',(m*.1,-1,-up*1.25-.04)); aponta(A,sd+'Foot',sd+'ToeBase',(m*.5,-.45,.6))
            aponta(A,sd+'Arm',sd+'ForeArm',(m*.55,-.05,-1)); aponta(A,sd+'ForeArm',sd+'Hand',(m*.35,-.75,-.55 if ex!=3 else -.35))
    d=bpy.context.evaluated_depsgraph_get(); L=[]
    for o in [o for o in s.objects if o.type=='MESH']:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(d)); me.transform(o.matrix_world); q=bpy.data.objects.new(nome+'_'+o.name,me); L.append(q)
    [bpy.data.objects.remove(o) for o in list(s.objects)]; [s.collection.objects.link(q) for q in L]
    for q in L: q.data.materials[0].use_backface_culling=False
    [o.select_set(True) for o in L]; bpy.ops.export_scene.gltf(filepath=f'{F}mortos/{nome}.glb',use_selection=True,export_animations=False); print('OK',nome)
    if 'ver' in sys.argv:
        s.render.engine='BLENDER_WORKBENCH'; s.display.shading.light='STUDIO'; s.display.shading.color_type='TEXTURE'; s.render.resolution_x=400; s.render.resolution_y=300; w=bpy.data.worlds.new('w'); s.world=w; w.color=(.4,.4,.4); s.display.shading.background_type='WORLD'; c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; c.type='ORTHO'; c.ortho_scale=2.4; P=[v.co for q in L for v in q.data.vertices]; ce=(Vector(map(min,zip(*P)))+Vector(map(max,zip(*P))))/2
        v=Vector((.8,-1,.5)).normalized(); co.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler(); co.location=ce+v*8; s.render.filepath=f'{R}/shots/_m_{nome}.png'; bpy.ops.render.render(write_still=True)
