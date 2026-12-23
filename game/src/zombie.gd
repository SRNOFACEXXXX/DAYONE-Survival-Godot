class_name Zombie extends CharacterBody3D
# Infectado: vagueia, ouve, vê, persegue por A* em grade, ataca. Corpo só existe perto do jogador (ver horde.gd).
var hp:=100.; var kind:=0; var st:="vaga"; var tgt:=Vector3.ZERO; var path:PackedVector2Array=[]; var pi_:=0; var tp:=0.; var ta:=0.; var tl:=0.; var ts:=0.; var sp:=1.; var ap:AnimationPlayer; var sk:Skeleton3D; var hb:=-1; var root:Node3D; var a3:AudioStreamPlayer3D; var alert:=0.; var rec:Dictionary; var stuck:=0.; var lastp:=Vector3.ZERO; var runner:=false; var acc:=0.; var skip:=0; var cs:CollisionShape3D
static var scn:=[]
func _init(k:int): kind=k
func _ready():
	collision_layer=4; collision_mask=1; floor_snap_length=.4; floor_max_angle=deg_to_rad(52)
	cs=CollisionShape3D.new(); var c:=CapsuleShape3D.new(); c.radius=.28; c.height=1.75; cs.shape=c; cs.position.y=.88; add_child(cs)
	root=load("res://a/char/%s.glb"%("soldado" if kind==0 else "civil")).instantiate(); add_child(root); G.skin(root,"civil2" if kind==2 else "")
	ap=root.find_child("AnimationPlayer"); sk=root.find_children("*","Skeleton3D",true,false)[0]
	for i in sk.get_bone_count(): if sk.get_bone_name(i) in ["mixamorig_Head","mixamorig:Head","CC_Base_Head"]: hb=i
	for n in ["idle","walk","run","crawl"]: ap.get_animation(n).loop_mode=Animation.LOOP_LINEAR
	ap.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; for m in root.find_children("*","MeshInstance3D",true,false): m.custom_aabb=AABB(Vector3(-1.5,-.5,-1.5),Vector3(3,3,3)); m.cast_shadow=0
	G.blob(self); a3=AudioStreamPlayer3D.new(); a3.unit_size=5.; a3.max_distance=60.; a3.position.y=1.5; add_child(a3)
func wake(r:Dictionary):
	rec=r; hp=r.hp; runner=r.run; st=r.st; tgt=r.p; visible=true; process_mode=PROCESS_MODE_INHERIT; global_position=Vector3(r.p.x,r.p.y+.1,r.p.z); reset_physics_interpolation(); velocity=Vector3.ZERO; cs.disabled=false; collision_layer=4; path=[]; alert=0.; sp=randf_range(.9,1.12); root.scale=Vector3.ONE*r.esc; rotation.y=randf()*TAU; play("idle"); ap.seek(randf()*2.)
func sleep(): visible=false; process_mode=PROCESS_MODE_DISABLED; collision_layer=0; cs.disabled=true; rec={}
func play(n:String,s:=1.,b:=.25):
	if ap.current_animation!=n: ap.play(n,b)
	ap.speed_scale=s
func say(n:String,k:int,v:=0.): a3.stream=G.snd("zombie_%s_%d"%[n,1+randi()%k]); a3.volume_db=v; a3.pitch_scale=randf_range(.86,1.06)*(.92 if kind==0 else 1.); a3.play()
func hit(d:float,at:Vector3,dir:Vector3):
	if st=="morto": return
	var hd:=sk.global_transform*sk.get_bone_global_pose(hb).origin; var head:=at.distance_to(hd+Vector3.UP*.08)<.27 or at.y>hd.y-.03; hp-=d*(3.6 if head else (.8 if kind==0 else 1.)); rec.hp=hp; velocity+=dir*1.4; alert=1.; st="caca"; ts=0.
	if hp<=0.: die(head)
	else: say("hurt",5,2.); ta=maxf(ta,.25)
func die(_h:=false):
	st="morto"; say("die",5,3.); play("death" if randf()<.6 else "dying",1.25,.1); collision_layer=0; cs.disabled=true; rec.dead=true; ts=0.; G.player.kills+=1
func hear(p:Vector3,r:float):
	if st=="morto" or st=="caca": return
	if p.distance_to(global_position)<r: st="busca"; tgt=p+Vector3(randf_range(-3,3),0,randf_range(-3,3)); path=[]; tp=0.; ts=0.
func sees()->bool:
	var pl:Player=G.player; if pl.dead: return false
	var v:=pl.global_position-global_position; var l:=v.length(); var r:=lerpf(34.,15.,pl.cro)*(1. if pl.fl else lerpf(1.,.5,G.night))
	if st=="caca": r=60.
	if l>r: return false
	if st!="caca" and l>3.5 and v.normalized().dot(global_basis.z)<.15: return false
	var q:=PhysicsRayQueryParameters3D.create(global_position+Vector3.UP*1.55,pl.global_position+Vector3.UP*lerpf(1.5,.8,pl.cro),1); return get_world_3d().direct_space_state.intersect_ray(q).is_empty()
func _physics_process(dt:float):
	var pl:Player=G.player; var dp:=pl.global_position.distance_to(global_position); ts+=dt
	# animação em taxa reduzida longe
	acc+=dt; skip+=1
	if skip%(1 if dp<14. else 2 if dp<30. else 4)==0: ap.advance(acc); acc=0.
	if st=="morto":
		if ts>.2 and ts<4. and not is_on_floor(): position.y=maxf(position.y-dt*3.,G.world.floor_y(position))
		if ts>45. and dp>25.: rec.gone=true
		return
	tl-=dt; ta-=dt
	if tl<=0.:
		tl=.22+randf()*.1; var s:=sees()
		if s:
			alert=minf(alert+(.22 if dp>14. else .5),1.)
			if alert>=1. and st!="caca": st="caca"; ts=0.; path=[]; say("alert",3,4.); G.noise(global_position,22.,self); if randf()<.35 and dp>9.: play("scream",1.3); ta=1.5
			if st=="caca": tgt=pl.global_position; ts=0.
		else:
			alert=maxf(alert-.08,0.)
			if st=="caca" and ts>9.: st="busca"; ts=0.
	if randf()<dt*.09 and not a3.playing: say("groan",6,-2.)
	var want:=0.; var goal:=tgt
	match st:
		"vaga":
			if ts>rec.get("w",5.): ts=0.; rec.w=randf_range(4,14); if randf()<.6: tgt=global_position+Vector3(randf_range(-9,9),0,randf_range(-9,9)); path=[]
			want=.75 if Vector2(tgt.x-position.x,tgt.z-position.z).length()>1. else 0.
		"busca":
			want=1.15; if Vector2(tgt.x-position.x,tgt.z-position.z).length()<1.6 or ts>28.: st="vaga"; ts=0.
		"caca": want=4.5 if runner else (1.9 if kind==0 else 2.35)
	if st=="caca" and dp<1.55 and absf(pl.position.y-position.y)<1.6:
		want=0.; face(pl.global_position,dt,9.)
		if ta<=0. and not pl.dead:
			ta=1.55; play("attack",1.6,.12); ap.seek(0.); say("attack",5,2.); strike()
	elif ta>0.: want*=.1
	if want>0.:
		tp-=dt
		if tp<=0.: tp=.7+randf()*.3+dp*.01; repath()
		var g2:=Vector2(goal.x,goal.z)
		if path.size()>pi_:
			while pi_<path.size()-1 and Vector2(position.x,position.z).distance_to(path[pi_])<.75: pi_+=1
			g2=path[pi_]
		face(Vector3(g2.x,position.y,g2.y),dt,6.)
		var f:=global_basis.z*want*sp; velocity.x=lerpf(velocity.x,f.x,1.-exp(-6.*dt)); velocity.z=lerpf(velocity.z,f.z,1.-exp(-6.*dt))
		if position.distance_to(lastp)<want*dt*.25: stuck+=dt
		else: stuck=maxf(stuck-dt*2.,0.)
		if stuck>.5: velocity.y=2.6 if is_on_floor() else velocity.y; stuck=0.; rotate_y(randf_range(-1.2,1.2)); tp=0.
	else: velocity.x*=.86; velocity.z*=.86
	lastp=position; velocity.y-=13.*dt; sep(); step(dt); move_and_slide(); rec.p=global_position; rec.st=st
	if ta<=0.35 or want>0.5:
		var hs:=Vector2(velocity.x,velocity.z).length()
		if hs<.25: play("idle")
		elif hs<2.9: play("walk",clampf(hs/.95,.7,2.4))
		else: play("run",hs/3.9)
func step(dt:float):
	if not is_on_floor(): return
	var m:=Vector3(velocity.x,0,velocity.z)*dt
	if m.length()<.004: return
	m=m.normalized()*.09
	if test_move(global_transform,m) and not test_move(global_transform.translated(Vector3.UP*.4),m): position.y+=.2
func sep():
	for z in G.horde.pool:
		if z!=self and z.visible and z.st!="morto":
			var v:Vector3=global_position-z.global_position; v.y=0.; var l:=v.length()
			if l<.75 and l>.01: velocity+=v/l*(.75-l)*2.
func strike():
	await get_tree().create_timer(.55,false).timeout
	if st=="morto" or not is_inside_tree(): return
	var pl:Player=G.player; var v:=pl.global_position-global_position
	if v.length()<1.95 and v.normalized().dot(global_basis.z)>.2: pl.hurt(randf_range(9,15)*(1.35 if kind==0 else 1.),global_position)
func face(p:Vector3,dt:float,r:float):
	var a:=atan2(p.x-position.x,p.z-position.z); rotation.y=lerp_angle(rotation.y,a,1.-exp(-r*dt))
func repath(): path=G.world.find_path(position,tgt); pi_=mini(1,path.size()-1) if path.size()>0 else 0
