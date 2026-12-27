class_name Bando extends Node3D
# Quem vive do lado de fora: entra pelos portões quando eles abrem à noite. Guarda o vento, o rastro de cheiro do jogador e leva os sons até os bichos.
const QTD:=3
var todos:Array[Monstro]=[]; var rastro:Array=[]; var vento:=Vector3(1,0,0); var t:=0.; var fila:=0; var prox:=0.; var aberto_ant:=0.; var dentro:=false; var td:=0.; var golpes:=0; var rng:=RandomNumberGenerator.new(); var tem:=false; var cam:Camera3D; var cam_o:=[]
func _ready(): G.bando=self; rng.randomize(); tem=ResourceLoader.exists("res://a/char/ferrao.glb")
func limpa():
	for m in todos: m.queue_free()
	todos.clear(); rastro.clear(); fila=0; aberto_ant=0.; golpes=0
func _process(dt:float):
	var pl:Player=G.player
	if not is_instance_valid(pl) or G.world==null or G.world.muro==null: return
	t+=dt; var a:=sin(t*.0041)*2.1+sin(t*.0113+1.7)*.7; vento=Vector3(cos(a),0,sin(a)); td-=dt
	if td<=0.:
		td=.5; dentro=G.world.indoor(pl.global_position)
		if not pl.voo and not pl.dead and (rastro.is_empty() or (rastro[-1][0] as Vector3).distance_to(pl.global_position)>2.5 or t-float(rastro[-1][1])>8.): rastro.append([pl.global_position,t])
		while rastro and t-float(rastro[0][1])>420.: rastro.pop_front()
		assusta()
	if tem and G.adm.monstros: entra(dt)
	elif todos: limpa()
	for i in range(todos.size()-1,-1,-1): if todos[i].fim: todos[i].queue_free(); todos.remove_at(i)
	if cam: filma(dt)
func entra(dt:float): # portão abrindo de noite: alguns esperam atrás dele; se morrem, mais tarde vem outro
	var m:Muro=G.world.muro; var ab:=m.aberto
	if ab>.45 and aberto_ant<=.45: fila=QTD; prox=1.5
	if ab<.2: fila=0
	aberto_ant=ab; prox-=dt
	var hr:float=get_parent().hour
	if ab>.45 and prox<=0. and (hr>12. or hr<3.2):
		if fila>0: fila-=1; prox=rng.randf_range(5.,22.); nasce()
		elif todos.filter(func(q): return not q.morto).size()<QTD: prox=rng.randf_range(150.,260.); nasce()
		else: prox=20.
func nasce(k:=-1)->Monstro:
	var m:Muro=G.world.muro; var i:int=k if k>=0 else rng.randi()%m.J.port.size(); var a:Array=m.J.port[i]; var X:=m.lugar(int(a[0]),float(a[1])); var q:=X*Vector3(rng.randf_range(-6,6),float(a[3])+.1,rng.randf_range(-44,-30))
	var b:=solta(q,X.basis.z); b.destino=X*Vector3(rng.randf_range(-20,20),float(a[3]),rng.randf_range(45,80)); b.destino.y=G.world.h(b.destino.x,b.destino.z); return b
func solta(q:Vector3,dir:Vector3)->Monstro: var b:=Monstro.new(); add_child(b); b.poe(q,dir); todos.append(b); return b
func som(p:Vector3,r:float): for m in todos: m.ouve(p,r)
func chama(quem:Monstro,p:Vector3): for m in todos: if m!=quem: m.ouve(p,280.,"bicho")
func cheiro(q:Vector3)->float: # quanto cheiro de gente chega de um lugar: rastro recente em volta dele
	var s:=0.; for i in range(0,rastro.size(),6): if (rastro[i][0] as Vector3).distance_to(q)<130.: s=maxf(s,1.-(t-float(rastro[i][1]))/420.)
	return s
func assusta(): # os bichos da mata também fogem dele
	var f=get_parent().get("fauna"); if f==null: return
	for b in f.vivos:
		if b.has("alt") or b.est=="foge": continue
		for m in todos: var d:Vector3=b.o.global_position-m.p; if not m.morto and d.length()<42.: b.est="foge"; b.t=rng.randf_range(5,9); b.quer=atan2(-d.x,-d.z); break
func segue(i:int,g:float,alt:float,dist:float): # câmera de teste em volta de um bicho
	if cam==null: cam=Camera3D.new(); cam.far=4300.; cam.near=.05; cam.physics_interpolation_mode=PHYSICS_INTERPOLATION_MODE_OFF; add_child(cam)
	cam_o=[i,deg_to_rad(g),alt,dist]; cam.fov=55.; cam.make_current(); filma(9.)
func filma(dt:float):
	if int(cam_o[0])>=todos.size(): return
	var m:=todos[int(cam_o[0])]; var c:=m.xp+Vector3.UP*1.7; var o:=c+Vector3(sin(cam_o[1]),0,cos(cam_o[1]))*float(cam_o[3])+Vector3.UP*float(cam_o[2]); o.y=maxf(o.y,G.world.h(clampf(o.x,-766,766),clampf(o.z,-766,766))+.6); var hc:=m.ray(c,o); if hc: o=c.lerp(hc.position,.92)
	cam.global_position=cam.global_position.lerp(o,1.-exp(-dt*5.)); cam.look_at(c); G.world.follow(cam.global_position)
func info()->String: return "HORA %.1f noite %.2f portao %.2f "%[get_parent().hour,G.world.muro.noite(),G.world.muro.aberto]+"BANDO %d vento %s rastro %d golpes %d\n"%[todos.size(),vento.snapped(Vector3.ONE*.1),rastro.size(),golpes]+"\n".join(todos.map(func(m): return "  "+m.resumo()))
