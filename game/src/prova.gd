extends Node3D
# Estúdio de prova do personagem sem carregar o mapa: modo=clipes | armas ; grava shots/pv_*.png
func _ready():
	var i:=Image.create(2,2,false,Image.FORMAT_RGB8); i.fill(Color(.59,.83,.08)); G.lt=ImageTexture.create_from_image(i); G.lm=G.lt; G.set_env(G.P[G.args.get("env","dia")]); G.night=0.
	var e:=WorldEnvironment.new(); e.environment=Environment.new(); e.environment.background_mode=Environment.BG_COLOR; e.environment.background_color=Color(.50,.56,.62); add_child(e)
	var cam:=Camera3D.new(); add_child(cam); cam.make_current(); cam.fov=30; var modo:String=G.args.get("prova","clipes")
	if modo=="clipes":
		var L:=["parado","devagar","andar","trote","correr","agachado","agacha_anda","levanta"]; var x:=-4.2
		for n in L: var c:=Corpo.new(); add_child(c); c.montar(); c.position.x=x; c.rotation.y=PI-.5; x+=1.2; c.toca(n,0.); c.ap.seek(.35 if n!="levanta" else 3.2,true); c.passo(.01); c.tronco_(); c.pose()
		cam.position=Vector3(0,1.1,14); cam.look_at(Vector3(0,.85,0)); cam.fov=22; await foto("pv_clipes")
		cam.position=Vector3(-3.7,1.65,1.3); cam.look_at(Vector3(-4.2,1.62,0)); cam.fov=24; await foto("pv_rosto"); print("ESQ ",get_child(2).sk.get_bone_count()," ",get_child(2).pc.keys())
	elif modo=="elenco": # todos os personagens de frente, de costas e o rosto
		var x:=-.55*(Corpo.ORDEM.size()-1); var C_:=[]
		for n in Corpo.ORDEM: var c:=Corpo.new(); add_child(c); c.montar(n); c.position.x=x; c.rotation.y=PI-.35; c.toca("parado",0.); c.passo(.1); c.tronco_(); c.pose(); C_.append(c); x+=1.1
		cam.position=Vector3(0,1.15,6.4); cam.look_at(Vector3(0,.92,0)); cam.fov=22.; await foto("el_frente")
		for c in C_: c.rotation.y=-.3
		await foto("el_costas"); cam.fov=20.
		for q in C_.size(): C_[q].rotation.y=PI-.35; var p:Vector3=C_[q].mundo("head").origin; cam.position=p+Vector3(0,.10,1.35); cam.look_at(p+Vector3(0,.02,0)); await foto("el_r%d"%q)
	elif modo=="um": # um personagem só, de perto: um_0..um_7
		var c:=Corpo.new(); add_child(c); c.montar(); c.toca("parado",0.); c.passo(.1); c.tronco_(); c.pose(); var q:=0
		for v in [[25.,.95,3.6,30.],[205.,.95,3.6,30.],[20.,1.66,.95,30.],[80.,1.62,.95,30.],[15.,1.25,1.25,30.],[-35.,.85,1.,30.],[30.,.28,1.,30.],[200.,1.25,1.25,30.]]:
			var a:=deg_to_rad(v[0]); var t:=Vector3(0,v[1],0); cam.fov=v[3]; cam.position=t+Vector3(sin(a),.08,-cos(a))*v[2]; cam.look_at(t); await foto("um_%d"%q); q+=1
	elif modo=="tempo": # tira de quadros de um clipe: clipe=levanta de=0 ate=6.9
		var x:=-6.; var n:String=G.args.get("clipe","levanta"); var a:=float(G.args.get("de","0")); var b:=float(G.args.get("ate","6.9"))
		for jj in 12: var c:=Corpo.new(); add_child(c); c.montar(); c.position.x=x; c.rotation.y=PI-.9; x+=1.1; c.toca(n,0.); c.ap.seek(lerpf(a,b,jj/11.),true); c.passo(.001); c.tronco_(); c.pose()
		cam.position=Vector3(0,1.1,14); cam.look_at(Vector3(0,.7,0)); cam.fov=25; await foto("pv_tempo")
	else:
		var x:=-1.6
		for n in ["mosin","ak","revolver"]:
			var c:=Corpo.new(); add_child(c); c.montar(); c.position.x=x; x+=1.6; c.toca("parado",0.); c.passo(.1); c.tronco_(); c.pega(n); c.ik=1.; var g:Dictionary=Player.GUN[n]; var O:=Transform3D(Basis(),c.position+Vector3(0,1.665,0)); var p:Vector3=-(g.mira as Vector3) if G.args.has("ads") else g.hip; c.alvo=O*Transform3D(Basis(),p); var nk:=c.mundo("neck_01").origin; var d:=O.origin+Vector3(0,-.175,.115)-nk; c.position+=Vector3(d.x,0,d.z); c.pose()
			var u:=G.args.has("ads"); cam.fov=70.; for q in c.P_.some: c.pc[q].visible=false
			cam.global_transform=O; await foto("pv_fp_"+n)
			for q in c.P_.some: c.pc[q].visible=true
			cam.fov=32; cam.position=O.origin+Vector3(1.3,-.05,-1.5); cam.look_at(O.origin+Vector3(0,-.25,-.25)); await foto("pv_3p_"+n); cam.position=O.origin+Vector3(-1.4,.1,-1.3); cam.look_at(O.origin+Vector3(0,-.25,-.25)); await foto("pv_3e_"+n)
	get_tree().quit()
func foto(n:String):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://").path_join("../shots/%s.png"%n))
