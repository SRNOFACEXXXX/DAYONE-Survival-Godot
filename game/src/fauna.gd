class_name Fauna extends Node3D
# Bichos de mata europeia, poucos e ariscos: corço raro, coelho às vezes, raposa de passagem, corvos e gavião no céu. Modelos 0 A.D. (CC BY-SA 3.0), tools/bl_fauna.py
const B:={"cervo":{"medo":46.,"anda":1.1,"corre":11.5,"espera":[300.,620.],"n":[1,3],"perto":[75.,125.],"calmo":["parado","pasta","olha"],"pe":.0},
"raposa":{"medo":30.,"anda":1.5,"corre":8.,"espera":[200.,480.],"n":[1,1],"perto":[60.,100.],"calmo":["parado","come"],"pe":.0},
"coelho":{"medo":15.,"anda":0.,"corre":6.5,"espera":[70.,190.],"n":[1,2],"perto":[32.,60.],"calmo":["parado","olha","parado"],"pe":.0},
"corvo":{"voa":9.5,"espera":[45.,130.],"n":[2,6],"alt":[22.,48.]},"gaviao":{"voa":8.,"espera":[150.,360.],"n":[1,1],"alt":[60.,95.]}}
var vivos:Array[Dictionary]=[]; var t:={}; var cena:={}; var ritmo:={}; var rng:=RandomNumberGenerator.new(); var ligado:=true; var tv:=0.
func _ready():
	rng.randomize()
	for k in B: cena[k]=load("res://a/fauna/%s.glb"%k); var e:Array=B[k].espera; t[k]=rng.randf_range(e[0]*.15,e[1]*.6)
func _process(dt:float):
	var p:Player=G.player
	if not ligado or not is_instance_valid(p) or not is_instance_valid(G.world): return
	for k:String in t:
		t[k]-=dt
		if t[k]>0.: continue
		var e:Array=B[k].espera; t[k]=rng.randf_range(e[0],e[1]) if chega(k,p) else 4.
	for i in range(vivos.size()-1,-1,-1):
		var b:=vivos[i]
		if b.has("alt"): voa(b,dt,p)
		else: vive(b,dt,p)
		if b.fim: b.o.queue_free(); vivos.remove_at(i)
func chega(k:String,p:Player)->bool:
	for b in vivos: if b.k==k: return true
	var c:Vector3=p.global_position; var n:Array=B[k].n; var q:=rng.randi_range(n[0],n[1])
	if B[k].has("alt"):
		var a:=rng.randf()*TAU; var h_:Array=B[k].alt; var y:=rng.randf_range(h_[0],h_[1]); var d:=Vector3(cos(a),0,sin(a)); var s:=c-d*190.+d.cross(Vector3.UP)*rng.randf_range(-45,45); s.y=maxf(c.y,G.world.h(s.x,s.z))+y
		for i in q: poe(k,s+Vector3(rng.randfn()*7.,rng.randfn()*2.5,rng.randfn()*7.),atan2(-d.x,-d.z)+rng.randfn()*.05)
		return true
	for j in 8: # fora da vista de preferência, em chão de mato, longe de construção
		var a:=rng.randf()*TAU; var r_:Array=B[k].perto; var s:=c+Vector3(cos(a),0,sin(a))*rng.randf_range(r_[0],r_[1]); var y:=chao(s)
		if y<-900. or (p.cam.is_position_in_frustum(Vector3(s.x,y+.6,s.z)) and j<6): continue
		for i in q:
			var u:=s+Vector3(rng.randf_range(-4,4),0,rng.randf_range(-4,4))*signf(float(i)); var v:=chao(u)
			if v>-900.: poe(k,Vector3(u.x,v,u.z),rng.randf()*TAU)
		return true
	return false
func chao(s:Vector3)->float: # só terra firme sem construção, objeto nem barranco
	var w:World=G.world; var y:=w.h(s.x,s.z)
	if absf(s.x)>700. or absf(s.z)>700. or y<4.2 or absf(w.h(s.x+1.,s.z)-w.h(s.x-1.,s.z))>1.1 or absf(w.h(s.x,s.z+1.)-w.h(s.x,s.z-1.))>1.1 or w.mato(Vector3(s.x,y,s.z))<.2: return -999.
	var q:=PhysicsRayQueryParameters3D.create(Vector3(s.x,y+25.,s.z),Vector3(s.x,y-1.,s.z)); var r:=get_world_3d().direct_space_state.intersect_ray(q)
	return y if r and absf(r.position.y-y)<.25 else -999.
func poe(k:String,s:Vector3,yaw:float)->Dictionary:
	var o:Node3D=cena[k].instantiate(); add_child(o); o.global_position=s; var ap:AnimationPlayer=o.find_children("*","AnimationPlayer",true,false)[0]; ap.playback_default_blend_time=.28
	for m:MeshInstance3D in o.find_children("*","MeshInstance3D",true,false): var mp:ShaderMaterial=G.mat("f_fauna_"+k,"pele",k in ["corvo","gaviao","raposa"]); mp.set_shader_parameter("pelo",0. if k in ["corvo","gaviao"] else 1.); m.set_surface_override_material(0,mp); m.cast_shadow=0; m.extra_cull_margin=.6; m.physics_interpolation_mode=Node.PHYSICS_INTERPOLATION_MODE_OFF
	for a in ap.get_animation_list(): ap.get_animation(a).loop_mode=Animation.LOOP_LINEAR
	o.physics_interpolation_mode=Node.PHYSICS_INTERPOLATION_MODE_OFF
	if not ritmo.has(k) and not B[k].has("alt"): ritmo[k]=mede(o,ap)
	var b:={"k":k,"o":o,"ap":ap,"yaw":yaw,"quer":yaw,"v":0.,"est":"calmo","t":rng.randf_range(1,4),"fim":false,"up":Vector3.UP,"tr":0.}
	if B[k].has("alt"): b["alt"]=s.y; b.v=float(B[k].voa)*rng.randf_range(.92,1.1); b["vida"]=0.; b["fase"]=rng.randf()*9.; ap.play("voa"); ap.seek(rng.randf()*ap.current_animation_length,true); ap.speed_scale=rng.randf_range(1.5,1.9) if k=="corvo" else 1.
	else: ap.play("parado"); ap.seek(rng.randf()*ap.current_animation_length,true)
	if not B[k].has("alt"): G.blob(o); var bl:Node3D=o.get_child(o.get_child_count()-1); bl.scale*=Vector3(.45,1,1.) if k=="cervo" else Vector3(.28,1,.6) if k=="raposa" else Vector3(.24,1,.32)
	o.rotation.y=yaw; vivos.append(b); return b
func mede(o:Node3D,ap:AnimationPlayer)->Dictionary: # velocidade natural de cada passada: quanto o pé apoiado recua por segundo
	var s:Skeleton3D=o.find_children("*","Skeleton3D",true,false)[0]; var R:={}; var X:=o.global_transform.affine_inverse()*s.global_transform
	for a:String in ["anda","corre"]:
		if not ap.has_animation(a): continue
		ap.play(a,0.); var L:=ap.get_animation(a).length; var N:=24; var P:Array[PackedVector3Array]=[]; var lo:=1e9
		for i in N:
			ap.seek(L*i/N,true); s.force_update_all_bone_transforms(); var l:=PackedVector3Array()
			for j in s.get_bone_count(): var v:=X*s.get_bone_global_pose(j).origin; l.append(v); lo=minf(lo,v.y)
			P.append(l)
		var am:=0. # amplitude do pé dividida pelo tempo de apoio (andando ~60 % do ciclo, correndo ~35 %)
		for j in s.get_bone_count():
			var z0:=1e9; var z1:=-1e9; var y0:=1e9
			for l:PackedVector3Array in P: z0=minf(z0,l[j].z); z1=maxf(z1,l[j].z); y0=minf(y0,l[j].y)
			if y0<lo+.12: am=maxf(am,z1-z0)
		R[a]=am/(L*(.6 if a=="anda" else .35))
	return R
func toca(b:Dictionary,a:String,v:=1.):
	if not b.ap.has_animation(a): a="corre" if a=="anda" else "parado"
	if b.ap.current_animation!=a: b.ap.play(a)
	b.ap.speed_scale=v
func vive(b:Dictionary,dt:float,p:Player):
	if b.est=="foto": toca(b,b.get("pose","anda")); return
	var k:String=b.k; var c:Dictionary=B[k]; var o:Node3D=b.o; var s:=o.global_position; var d:=s-p.global_position; d.y=0.; var L:=d.length(); var vp:=Vector2(p.velocity.x,p.velocity.z).length(); b.t-=dt; b.tr-=dt
	var medo:float=c.medo*(.42+.16*minf(vp,5.))*(.6 if p.cro>.5 else 1.); if p.t_tiro<.3: medo=maxf(medo,170.)
	if b.est!="foge" and L<medo: # assusta: um avisa os outros
		for q in vivos: if q.k==k: q.est="foge"; q.t=rng.randf_range(5,9); q.quer=atan2(-d.x,-d.z)+rng.randf_range(-.5,.5)
	if b.est=="foge":
		if b.t<=0.:
			if L>medo*1.8+25.: b.est="calmo"; b.t=0.
			else: b.t=2.; b.quer=atan2(-d.x,-d.z)+rng.randf_range(-.6,.6)
		if k=="coelho" and rng.randf()<dt*1.6: b.quer+=rng.randf_range(-1.1,1.1)
	elif b.t<=0.:
		var anda:bool=c.anda>0. and rng.randf()<(.75 if k=="raposa" else .4); b.est="anda" if anda else "calmo"; b.t=rng.randf_range(4,10); b.quer=b.yaw+rng.randf_range(-1.3,1.3)
		if not anda: b["pose"]=c.calmo[rng.randi()%c.calmo.size()]
	var alvo:float=c.corre if b.est=="foge" else c.anda if b.est=="anda" else 0.
	b.v=move_toward(b.v,alvo,dt*(9. if alvo>b.v else 6.))
	if b.v>.1 and b.tr<=0.: # olha adiante e desvia de parede, tronco, água e barranco
		b.tr=.18; var livre:=func(y_:float)->bool:
			var f:=Vector3(-sin(y_),0,-cos(y_)); var u:Vector3=s+f*(2.+b.v*.45); var hu:=G.world.h(u.x,u.z)
			if hu<3.6 or absf(hu-s.y)>(2.+b.v*.45)*.75: return false
			return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(s+Vector3.UP*.45,Vector3(u.x,hu+.45,u.z))).is_empty()
		if not livre.call(b.quer):
			for a in [.5,-.5,1.,-1.,1.6,-1.6,2.4,-2.4,PI]: if livre.call(b.quer+a): b.quer+=a; break
	b.yaw=lerp_angle(b.yaw,b.quer,1.-exp(-dt*(5. if b.est=="foge" else 1.6)*(1. if b.v>.1 else 0.)))
	s+=Vector3(-sin(b.yaw),0,-cos(b.yaw))*b.v*dt; s.y=G.world.h(s.x,s.z); var e:=.4; var up:=Vector3(G.world.h(s.x-e,s.z)-G.world.h(s.x+e,s.z),2.*e,G.world.h(s.x,s.z-e)-G.world.h(s.x,s.z+e)).normalized(); b.up=b.up.lerp(up,1.-exp(-dt*6.)).normalized()
	var fr:=Vector3(-sin(b.yaw),0,-cos(b.yaw)); fr=(fr-b.up*fr.dot(b.up)).normalized(); o.global_transform=Transform3D(Basis(fr.cross(b.up),b.up,-fr),s)
	var rt:Dictionary=ritmo[k]; var corre:bool=b.v>maxf(c.anda*1.6,.3)
	if b.v<.15: toca(b,b.get("pose","parado"))
	elif corre: toca(b,"corre",clampf(b.v/maxf(rt.get("corre",3.),.3),.6,2.6))
	else: toca(b,"anda",clampf(b.v/maxf(rt.get("anda",1.),.2),.5,2.2))
	b.fim=L>(190. if k!="coelho" else 110.)
func voa(b:Dictionary,dt:float,p:Player):
	var o:Node3D=b.o; b.vida+=dt; var s:=o.global_position; var d:=p.global_position-s; d.y=0.; var g:float
	if b.k=="gaviao": # sobe em círculo na térmica, sempre meio longe
		g=.16+.05*sin(b.vida*.21+b.fase); toca(b,"plana" if fmod(b.vida+b.fase,17.)>3.2 else "voa"); if b.vida>95.: g*=.15
	else: g=.10*sin(b.vida*.37+b.fase)+.05*sin(b.vida*.9+b.fase*2.); toca(b,"plana" if fmod(b.vida+b.fase,7.)>5.6 else "voa",b.ap.speed_scale)
	b.yaw+=g*dt; s+=Vector3(-sin(b.yaw),0,-cos(b.yaw))*b.v*dt; var y:float=maxf(b.alt,G.world.h(s.x,s.z)+16.)+sin(b.vida*.5+b.fase)*1.2; s.y=lerpf(s.y,y,1.-exp(-dt*.6)); o.global_position=s; o.rotation=Vector3(0,b.yaw,clampf(g*2.4,-.6,.6)); b.fim=b.vida>30. and d.length()>210.
func info()->String:
	var l:=[]
	for b in vivos: l.append("%s %s v%.1f d%.0f"%[b.k,b.est if not b.has("alt") else "voo",b.v,b.o.global_position.distance_to(G.player.global_position)])
	return "FAUNA "+", ".join(l)+" ritmo "+str(ritmo)
