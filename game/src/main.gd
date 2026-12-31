extends Node3D
# Fluxo: carga -> menu -> partida. Relógio, clima, missão, salvamento.
var w:World; var hud:HUD; var mcam:Camera3D; var mt:=0.; var hour:=9.2; var rain:=0.; var rain_to:=0.; var rain_t:=200.; var rainm:MultiMeshInstance3D
var parts:=[]; var radio_ok:=false; var fixed:=false; var ran:=false; var taken:={}; var playing:=false; var boat:Node3D; var amb:={}; var asave:=0.; var lseed:=1
const PN:={"gasolina":"gasolina","bateria":"bateria","ferram":"vela de ignição"}
const START:=Vector2(-250,560)
var fauna:Fauna; var ar:Ar
const FOCO:=true # fase atual: só mundo, personagem e movimento (sem saque, infectados e missão)
var place:=""; var seen:={}; var place_t:=2.
func _ready():
	InputMap.add_action("tiro"); var ev:=InputEventMouseButton.new(); ev.button_index=MOUSE_BUTTON_LEFT; InputMap.action_add_event("tiro",ev)
	var cl:=CanvasLayer.new(); add_child(cl); hud=HUD.new(); cl.add_child(hud); hud.pick.connect(on_pick); hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var e:=WorldEnvironment.new(); e.environment=Environment.new(); e.environment.background_mode=Environment.BG_COLOR; e.environment.background_color=Color(.02,.022,.024); add_child(e)
	G.adianta(); mcam=Camera3D.new(); mcam.fov=55; mcam.far=4300; add_child(mcam); G.set_env(G.P.dia); hud.m=self
	w=World.new(); w.process_mode=PROCESS_MODE_PAUSABLE; add_child(w); w.progress.connect(func(f,s): hud.load_p=f; hud.load_s=s); hud.load_s="LENDO O MAPA"; await get_tree().process_frame; await get_tree().process_frame
	await w.build(); if not FOCO: w.nav_load()
	hud.load_p=.92; hud.load_s="INFECTADOS"; await get_tree().process_frame
	add_child(FX.new()); add_child(Horde.new()); G.horde.process_mode=PROCESS_MODE_PAUSABLE; G.fx.process_mode=PROCESS_MODE_PAUSABLE; mk_boat(); mk_rain(); fauna=Fauna.new(); fauna.process_mode=PROCESS_MODE_PAUSABLE; add_child(fauna); add_child(Cria.new()); var bd_:=Bando.new(); bd_.process_mode=PROCESS_MODE_PAUSABLE; add_child(bd_); ar=Ar.new(); ar.process_mode=PROCESS_MODE_PAUSABLE; add_child(ar)
	for n in ["vento_loop","noite_loop","chuva_loop","passaros_loop"]:
		var a:=AudioStreamPlayer.new(); a.stream=G.snd(n); a.bus=&"Ambiente"
		if a.stream is AudioStreamWAV: a.stream.loop_mode=AudioStreamWAV.LOOP_FORWARD; a.stream.loop_end=int(a.stream.get_length()*a.stream.mix_rate)
		a.volume_db=-60; add_child(a); a.play(); amb[n]=a
	G.adianta_som(); await thumbs(); G.adiantado(); hud.load_p=1.; print("ABERTURA %.1f s"%(Time.get_ticks_msec()/1000.))
	if G.args.has("auto"): start(false) # teste entra direto na partida
	else: to_menu()
	if G.args.has("auto"): var T:GDScript=load("res://src/auto.gd"); var n:Node=T.new(); n.set("m",self); add_child(n)
func to_menu(): playing=false; get_tree().paused=false; mcam.make_current(); hud.open("menu"); hud.fade=1.
func thumbs():
	G.vp.render_target_update_mode=SubViewport.UPDATE_DISABLED # o mundo não aparece na tela de abertura: não precisa ser desenhado enquanto os ícones saem
	var v:=SubViewport.new(); v.size=Vector2i(192,192); v.transparent_bg=true; v.own_world_3d=true; v.render_target_update_mode=SubViewport.UPDATE_ALWAYS; add_child(v); var c:=Camera3D.new(); c.fov=26; v.add_child(c)
	c.projection=Camera3D.PROJECTION_ORTHOGONAL; c.near=.01; c.far=60.
	for k in Bolsa.D:
		if k.begins_with("arma:") and not ResourceLoader.exists("res://a/arma/%s.glb"%k.substr(5)): continue
		var o:Node3D
		if k.begins_with("arma:"): o=G.cria.malha_arma(k.substr(5))
		else: o=MeshInstance3D.new(); o.mesh=G.modelo(k)[0]
		await foto_peca(v,c,o,Vector2(Bolsa.D[k][0],Bolsa.D[k][1]),Bolsa.D[k][6]); hud.thumbs[k]=ImageTexture.create_from_image(v.get_texture().get_image()); v.remove_child(o); o.queue_free()
	v.queue_free(); G.vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS
func foto_peca(v:SubViewport,c:Camera3D,o:Node3D,t:Vector2,g:Vector3): # enquadra a peça inteira na proporção dos quadradinhos dela
	v.physics_interpolation_mode=Node.PHYSICS_INTERPOLATION_MODE_OFF; v.size=Vector2i(t*96.); v.add_child(o); var B:=Basis.from_euler(g*PI/180.); var a:=Vector3.INF; var b:=-Vector3.INF
	for m in ([o] if o is MeshInstance3D else [])+o.find_children("*","MeshInstance3D",true,false):
		if not m.visible: continue
		var X:Transform3D=Transform3D(); var n:Node=m; while n!=o: X=(n as Node3D).transform*X; n=n.get_parent()
		var ab:AABB=m.mesh.get_aabb(); for i in 8: var q:Vector3=B.inverse()*(X*ab.get_endpoint(i)); a=a.min(q); b=b.max(q)
	var d:=b-a; var asp:=t.x/t.y; c.size=maxf(d.y,d.x/asp)*1.12; c.global_transform=Transform3D(B,B*Vector3((a.x+b.x)*.5,(a.y+b.y)*.5,b.z+1.))
	await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw
func on_pick(id:String):
	match id:
		"novo": start(false)
		"cont": start(true)
		"volta": get_tree().paused=false; hud.open("jogo")
		"menu","sair":
			if playing and G.player.voo: G.player.voa_liga(false)
			if playing and not G.player.dead: save()
	if id=="menu": clear(); to_menu()
	if id=="sair": get_tree().quit()
func clear():
	hud.gelo.zera(); if G.cria: G.cria.zera()
	if G.bando: G.bando.limpa()
	if G.fx: G.fx.gore.limpa()
	for i in G.items.duplicate(): i.remove()
	G.items.clear(); G.marks=[]; if G.player: G.player.queue_free(); G.player=null
	for z in G.horde.pool: z.sleep()
	G.horde.all.clear(); G.horde.wave=0.; hud.barmax=0.; G.fl_off()
func start(cont:bool):
	clear(); get_tree().paused=false; hud.fade=1.; var s:Dictionary={}
	if cont and FileAccess.file_exists("user://save.json"): var q=JSON.parse_string(FileAccess.get_file_as_string("user://save.json")); if q is Dictionary and int(q.get("mapa",1))==MAPA: s=q
	parts=s.get("parts",[]); radio_ok=s.get("radio",false); fixed=false; ran=false; taken={}; for k in s.get("taken",[]): taken[int(k)]=1
	dia=clampi(int(s.get("dia",1)),1,CICLO); ciclo=int(s.get("ciclo",1)); G.bando.sorteada=-1; if s.has("bando"): G.bando.repoe.call_deferred(s.bando)
	hour=s.get("hour",9.2); lseed=int(s.get("seed",randi()%99999)); rain=0.; rain_to=0.; rain_t=randf_range(240,420)
	var p:=Player.new(); p.process_mode=PROCESS_MODE_PAUSABLE; add_child(p); p.cam.make_current(); var st:=praia(); var y:=w.h(st.x,st.y)
	seen={}; place=""; place_t=3.
	if s: p.global_position=Vector3(s.pos[0],s.pos[1]+.1,s.pos[2]); p.yaw=s.yaw; p.inv={}; for k in s.inv: p.inv[k]=int(s.inv[k])
	else: p.global_position=Vector3(st.x,y+.3,st.y); p.yaw=randf_range(-.6,.6); p.byaw=p.yaw
	if s: p.guns={}; for k in s.guns: p.guns[k]=int(s.guns[k])
	if s and s.has("bolsa"): p.bolsa.le(s.bolsa); p.bolsa.atalho=s.get("atalho",p.bolsa.atalho); p.temp=float(s.get("temp",36.6))
	else: for k in p.KIT: p.inv[k]=maxi(int(p.inv.get(k,0)),p.KIT[k])
	p.acerta()
	if s: p.hp=maxf(s.hp,25.); p.food=s.food; p.agua=s.agua; p.kills=int(s.kills); p.tplay=s.tplay; p.equip(s.get("cur",""))
	p.reset_physics_interpolation(); playing=true; hud.open("jogo"); asave=60.
	if not FOCO: loot(); G.horde.populate(); mission()
	
const MAPA:=3; const CICLO:=30
var dia:=1; var ciclo:=1 # o servidor vive em ciclos de 30 dias; a noite N é a que vem depois do dia N
func virou(): # nasce o sol, às 5 h
	G.bando.amanhece(); dia+=1; if dia>CICLO: dia=1; ciclo+=1
	hud.lugar("Dia %d de %d"%[dia,CICLO])
func praia()->Vector2: # acorda em algum ponto da areia da costa sul
	for i in 60:
		var x:=randf_range(-420.,330.); var z:=740.
		while z>300. and w.h(x,z)<.9: z-=3.
		if z>300. and w.h(x,z)<2.6 and w.h(x,z-8.)<6. and not w.indoor(Vector3(x,w.h(x,z)+1.,z)): return Vector2(x,z)
	return START
func lugar(dt:float): # nome do lugar ao chegar
	place_t-=dt
	if place_t>0.: return
	place_t=1.; var p:=G.player.global_position; var b:=""; var bd:=130.
	for a in w.W.places: var d:=Vector2(p.x-a[1],p.z-a[2]).length(); if d<bd: bd=d; b=a[0]
	if b!=place:
		place=b
		if b!="" and not seen.has(b): seen[b]=1; hud.lugar(b)
func save():
	var p:=G.player; if p==null or p.dead or p.voo or G.args.has("auto"): return
	var f:=FileAccess.open("user://save.json",FileAccess.WRITE); f.store_string(JSON.stringify({"mapa":MAPA,"pos":[p.global_position.x,p.global_position.y,p.global_position.z],"yaw":p.yaw,"inv":p.inv,"bolsa":p.bolsa.L,"atalho":p.bolsa.atalho,"temp":p.temp,"guns":p.guns,"cur":p.cur,"hp":p.hp,"food":p.food,"agua":p.agua,"kills":p.kills,"tplay":p.tplay,"parts":parts,"radio":radio_ok,"hour":hour,"dia":dia,"ciclo":ciclo,"bando":G.bando.guarda_(),"seed":lseed,"taken":taken.keys()}))
func vai(i:int): # menu de administrador: leva até um lugar do mapa
	var a:Array=w.W.places[i]; var p:Player=G.player; if p==null or p.dead: return
	if p.voo: p.cam.global_position=Vector3(a[1],w.h(a[1],a[2])+28.,a[2]); p.pit=-.35; return
	for k in 60: # ponto livre mais perto do centro, ao ar livre
		var r:=k*.9; var q:=Vector3(a[1]+cos(k*2.4)*r,0,a[2]+sin(k*2.4)*r); q.y=w.h(q.x,q.z); q.y=w.floor_y(q)+.06
		if absf(q.y-w.h(q.x,q.z))<.5 and not w.indoor(q) and not p.test_move(Transform3D(Basis(),q+Vector3.UP*.1),Vector3(.02,0,0)): p.poe(q); return
const TAB:={"casa":[["lata",.14],["agua",.12],["faixa",.10],["m357",.09]],"cozinha":[["lata",.42],["agua",.32]],"loja":[["lata",.09],["agua",.08],["racao",.03],["faixa",.03]],"militar":[["m762",.5],["racao",.2],["kit",.15],["m357",.15]],"ferramenta":[["m357",.35],["m762",.25],["faixa",.2]],"medico":[["kit",.5],["faixa",.5]]}
func spawn_item(p:Vector3,k:String,n:int,id:int):
	var it:Array=G.ITEMS[k]; var o:=MeshInstance3D.new(); var md:=G.modelo(k); o.mesh=md[0]; o.scale=Vector3.ONE*float(md[1]); o.position=p; o.rotation.y=randf()*TAU; if k=="machadinha": o.rotation.x=PI*.5; o.position.y+=.03
	o.visibility_range_end=28.; o.cast_shadow=0; add_child(o)
	var i:=Item.new(p+Vector3.UP*.1,it[0]+("" if n==1 else "  ×%d"%n),func(me:Item): pega_item(me)); i.node=o; i.k=k; i.n=n; i.id=id; G.items.append(i)
func pega_item(me:Item): # E: vai para o primeiro lugar livre; o que não cabe fica no chão
	var k:=me.k; var p:=G.player; var r:int=p.bolsa.poe(k,me.n); var q:=me.n-r; p.inv=p.bolsa.soma()
	if q<=0: hud.toast("Sem espaço para "+String(G.ITEMS[k][0]).to_lower()); p.say("ui_nao",-12); return
	p.say("pickup",-9); hud.toast(G.ITEMS[k][0]+("" if q==1 else " ×%d"%q))
	if r>0: me.n=r; me.label=G.ITEMS[k][0]+("" if r==1 else "  ×%d"%r); return
	taken[me.id]=1; me.remove(); if PN.has(k) and not FOCO: parts.append(k); mission()
func at(c:Vector2)->Vector3:
	var b:=Vector3.INF; var bd:=1e9
	for a in w.T.loot:
		var d:=Vector2(a[0],a[2]).distance_to(c)
		if d<bd: bd=d; b=Vector3(a[0],a[1],a[2])
	return b if bd<18. else w.free_near(c)
func loot():
	var r:=RandomNumberGenerator.new(); r.seed=lseed; var L:Array=w.T.loot; var mil:=[]
	for i in L.size():
		var a:Array=L[i]; var q:=r.randf(); var n:=r.randi_range(1,2); var kk:=""
		for c in TAB[a[3]]:
			q-=c[1]
			if q<0.: kk=c[0]; break
		if a[3]=="militar": mil.append(i)
		if kk!="" and not taken.has(i): spawn_item(Vector3(a[0],a[1],a[2]),kk,{"m357":r.randi_range(9,20),"m762":r.randi_range(18,36)}.get(kk,1),i)
	# peças do barco e fuzil: lugares fixos
	var k:=9000
	for a in [["gasolina",Vector2(54,-6)],["bateria",Vector2(18,-138)],["ferram",Vector2(150,46)]]:
		if not a[0] in parts: var p:Vector3=at(a[1]); p=p+Vector3(.35,0,.2); spawn_item(p,a[0],1,k)
		k+=1
	if not radio_ok:
		var p:=w.free_near(Vector2(-22,40)); p.y=w.floor_y(p); var t:=MeshInstance3D.new(); t.mesh=G.prop_mesh("table",w.meta["table"]); t.position=p; add_child(t); var o:=MeshInstance3D.new(); o.mesh=G.prop_mesh("radio",w.meta["radio"]); o.position=Vector3(0,w.meta["table"].d[1],0); t.add_child(o)
		var i:=Item.new(p+Vector3.UP*.9,"Ouvir o rádio",func(me:Item): radio_ok=true; G.items.erase(me); G.player.say("ui_click",-4,.5); hud.radio("“…o barco do píer flutua, mas está sem gasolina, sem bateria e sem vela. O posto, o acampamento do exército, o galpão da estrada. Quem ouvir isto: vá para o mar.”"); mission(); save(),1.2); i.node=t; G.items.append(i)
func mk_boat():
	var pi_:Dictionary=w.W.pier; boat=Node3D.new(); boat.position=Vector3(pi_.x+3.1,-.12,pi_.z+(pi_.n-1.2)*pi_.step); add_child(boat); var m:=MeshInstance3D.new(); m.mesh=G.prop_mesh("boat",w.meta["boat"]); m.rotation.y=PI*.5; boat.add_child(m)
func boat_item():
	var i:=Item.new(boat.position+Vector3(-1.4,1.6,0),"",Callable(),.2); i.id=777; G.items.append(i); return i
func mission():
	if not playing: return
	var b:Item=null; for i in G.items: if i.id==777: b=i
	if b==null: b=boat_item()
	G.marks=[]
	if not radio_ok: G.marks.append([Vector3(-22,0,44),"rádio"]); hud.goal("Desça a serra e encontre o rádio na igreja")
	var fal:=PN.keys().filter(func(k): return not k in parts)
	if radio_ok: 
		G.marks.append([boat.position,"barco"])
		for a in [["gasolina",Vector3(54,0,-6),"posto"],["bateria",Vector3(18,0,-138),"exército"],["ferram",Vector3(150,0,46),"galpão"]]: if a[0] in fal: G.marks.append([a[1],a[2]])
		hud.goal("Leve tudo para o barco no píer" if fal.is_empty() else "Falta para o barco: "+", ".join(fal.map(func(k): return PN[k])))
	if ran: b.label="Zarpar"; b.t=1.2; b.fn=func(_i): finish()
	elif fixed: b.label="Motor aquecendo"; b.fn=func(_i): pass
	elif fal.is_empty(): b.label="Montar e ligar o motor"; b.t=4.; b.fn=func(_i): engine()
	else: b.label="Falta: "+", ".join(fal.map(func(k): return PN[k])); b.t=.2; b.fn=func(_i): G.player.say("ui_deny",-10)
func engine():
	fixed=true; for k in PN: G.player.inv.erase(k)
	hud.radio("O motor pegou. Toda a cidade ouviu."); hud.goal("Aguente no píer até o motor aquecer"); hud.barmax=90.; hud.bar=90.; G.horde.start_wave(90.); var a:=AudioStreamPlayer3D.new(); a.stream=G.snd("engine_idle"); a.stream.loop_mode=AudioStreamWAV.LOOP_FORWARD; a.stream.loop_end=int(a.stream.get_length()*a.stream.mix_rate); a.unit_size=9.; a.name="motor"; boat.add_child(a); a.play(); G.noise(boat.position,140.); mission(); hud.goal("Aguente no píer até o motor aquecer")
func finish():
	var p:=G.player; hud.stats="%d infectados abatidos em %d minutos."%[p.kills,maxi(1,int(p.tplay/60.))]; if FileAccess.file_exists("user://save.json"): DirAccess.remove_absolute(ProjectSettings.globalize_path("user://save.json"))
	playing=false; mcam.global_transform=p.cam.global_transform; clear(); mcam.make_current(); outro=1.; hud.open("fim"); hud.fade=1.
var outro:=0.
func mk_rain():
	var q:=QuadMesh.new(); q.size=Vector2(.012,.62); var x:=[]; var r:=RandomNumberGenerator.new(); for i in 900: x.append(Transform3D(Basis(),Vector3(r.randf(),r.randf(),r.randf())))
	var m:=ShaderMaterial.new(); m.shader=G.shader("rain"); m.render_priority=110; q.material=m; rainm=w.mm(q,x,[],self); rainm.custom_aabb=AABB(Vector3(-900,-900,-900),Vector3(1800,1800,1800)); rainm.visible=false
func env_at(hr:float)->Array:
	var K:=[[0.,"noite"],[4.,"noite"],[5.,"manha"],[8.,"dia"],[15.5,"dia"],[17.6,"tarde"],[19.8,"noite"],[24.,"noite"]]
	for i in K.size()-1: if hr<K[i+1][0]: return G.mix_env(G.P[K[i][1]],G.P[K[i+1][1]],smoothstep(0.,1.,(hr-K[i][0])/(K[i+1][0]-K[i][0])))
	return G.P.noite
func _process(dt:float):
	if hud.mode=="carga": return
	G.tm+=dt; var pau:=get_tree().paused
	if playing and not pau:
		if not G.cfg.hora_para: var h0:=hour; hour=fmod(hour+dt/75.,24.); if h0<5. and hour>=5.: virou()
		rain_t-=dt
		if rain_t<0.: rain_to=0. if rain_to>0. else 1.; rain_t=randf_range(100,190) if rain_to>0. else randf_range(300,560)
		rain=move_toward(rain,rain_to,dt*.04); asave-=dt
		if asave<0.: asave=60.; if not fixed: save()
		lugar(dt)
		if hud.barmax>0.:
			hud.bar=maxf(hud.bar-dt,0.)
			if hud.bar<=0. and not ran: ran=true; hud.barmax=0.; mission(); hud.goal("Zarpe"); hud.radio("Agora. Antes que venham mais.")
		G.eye(G.player.global_position,dt)
		if G.player.dead: hud.stats="%d infectados abatidos em %d minutos."%[G.player.kills,maxi(1,int(G.player.tplay/60.))]
	elif not playing: vitrine(dt)
	var e:=env_at(hour) if playing else (G.P[VIT[vi][3]] as Array); if playing and rain>0.: e=G.mix_env(e,G.mix_env(G.P.chuva,G.P.noite,e[7]),rain)
	G.clima(e,dt); chu=move_toward(chu,rain if G.cfg.luz==0 else G.chuva_luz(),dt*(2. if G.cfg.luz>0 or rain==0. else .5))
	var c:=get_viewport().get_camera_3d(); rainm.visible=chu>.05 and playing
	if rainm.visible: rainm.material_override=null; (rainm.multimesh.mesh.surface_get_material(0) as ShaderMaterial).set_shader_parameter("k",chu*(.25 if w.indoor(c.global_position) else 1.))
	dentro=move_toward(dentro,1. if c and w.indoor(c.global_position) else 0.,dt*2.5); var raj:=.5+.5*sin(G.tm*.13)*sin(G.tm*.071+1.3); var fora:=1.-dentro*.7; var mv:=smoothstep(0.,1.,G.night) # vento em rajadas lentas, pássaros só de dia sem chuva, grilos à noite; tudo abafado dentro de casa
	for q in [["vento_loop",lerpf(.10,.30,raj)*lerpf(1.,1.9,chu)*fora],["passaros_loop",.20*(1.-mv)*(1.-chu)*fora*lerpf(1.,.6,raj)],["noite_loop",.13*mv*(1.-chu)*fora],["chuva_loop",chu*lerpf(.55,.22,dentro)]]: amb[q[0]].volume_db=linear_to_db(maxf(q[1],.0001))
	boat.position.y=-.12+sin(G.tm*.9)*.05; boat.rotation=Vector3(sin(G.tm*.7)*.02,0,sin(G.tm*1.1)*.03)
const VIT:=[[Vector3(-262,1.9,541),Vector3(11,238,0),Vector3(.25,0,.10),"muralha"],[Vector3(-296,2.1,550),Vector3(-3,66,0),Vector3(.35,0,-.1),"tarde"],[Vector3(-250,1.6,-500),Vector3(1,82,0),Vector3(0,.05,-.5),"dia"],[Vector3(-400,2.2,204),Vector3(-7,-150,0),Vector3(.4,0,0),"dia"],[Vector3(500,1.8,510),Vector3(6,-118,0),Vector3(.2,0,-.2),"chuva"]]
var dentro:=0.; var vi:=-1; var chu:=0. # chuva que se vê e se ouve: a do relógio ou a da luz escolhida no menu
func vitrine(dt:float):
	mt-=dt
	if mt<=0.: vi=0; mt=1e9; mcam.position=Vector3(VIT[vi][0].x,w.h(VIT[vi][0].x,VIT[vi][0].z)+VIT[vi][0].y,VIT[vi][0].z); mcam.rotation_degrees=VIT[vi][1]
	if mt<1.3: hud.fade=maxf(hud.fade,1.-mt/1.3)
	w.follow(mcam.position)
