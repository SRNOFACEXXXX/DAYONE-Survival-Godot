class_name Bando extends Node3D
# Quem vive do lado de fora: entra pelos portões quando eles abrem à noite. Guarda o vento, o rastro de cheiro do jogador e leva os sons até os bichos.
const TETO:=6 # vivos ao mesmo tempo no vale, contando os que ficaram presos
var sorteada:=-1; var tipo_n:=0; var grade:={}
var todos:Array[Monstro]=[]; var rastro:Array=[]; var vento:=Vector3(1,0,0); var t:=0.; var fila:=0; var prox:=0.; var dentro:=false; var td:=0.; var golpes:=0; var rng:=RandomNumberGenerator.new(); var tem:=false; var cam:Camera3D; var cam_o:=[]
func _ready(): G.bando=self; rng.randomize(); tem=ResourceLoader.exists("res://a/char/ferrao.glb")
var h_n:=0; var h_t:=0.; var h_k:=0; var h_on:=false; var h_fecha:=0.; var h_forca:=-1.
func horda(n:=15): # o portão mais perto do jogador abre às pressas e despeja o bando inteiro
	if not tem: G.hud.toast("O modelo do monstro não está nesta cópia"); return
	var m:Muro=G.world.muro; var pl:Player=G.player; var mel:=1e9
	for i in m.J.port.size(): var d:=m.lugar(int(m.J.port[i][0]),float(m.J.port[i][1])).origin.distance_to(pl.global_position); if d<mel: mel=d; h_k=i
	if not h_on: h_forca=m.forca
	h_on=true; h_n+=n; h_t=0.; h_fecha=0.; m.forca=1.; m.pressa=4.; G.hud.toast("HORDA: %d monstros saindo do portão %s, a %d metros"%[n,m.J.port[h_k][2],roundi(mel/10.)*10])
func toca_horda(dt:float):
	var m:Muro=G.world.muro; h_t-=dt
	if h_n>0:
		if m.aberto>.42 and h_t<=0.: h_t=.55; h_n-=1; var b:=nasce(h_k,[0,0,1,0,0,1,0,2][h_n%8]); b.atica()
		return
	h_fecha+=dt # todos saíram: o portão volta a obedecer ao relógio
	if h_fecha>10. and (h_fecha>70. or not todos.any(func(q): return q.horda and not q.morto and q.em_portao(q.p))): h_on=false; m.forca=h_forca; m.pressa=1.
func postos(): # quem está mais perto da câmera anima em todo quadro; os outros em quadros alternados
	var c:=get_viewport().get_camera_3d().global_position; var L:=todos.duplicate(); L.sort_custom(func(a,b): return a.p.distance_squared_to(c)<b.p.distance_squared_to(c)); var viv:=0
	for q in L:
		var d:float=q.p.distance_to(c)
		if q.morto and q.morto_t>5.: q.pula=6; continue
		q.pula=0 if viv<3 else (1 if viv<6 and d<45. else 2 if d<60. else 4); q.fino=viv<3 or d<5.; viv+=1
func limpa():
	if h_on and G.world: G.world.muro.forca=h_forca; G.world.muro.pressa=1.
	h_on=false; h_n=0
	for m in todos: m.queue_free()
	todos.clear(); grupo.clear(); donos.clear(); rastro.clear(); fila=0; golpes=0
func _process(dt:float):
	var pl:Player=G.player
	if not is_instance_valid(pl) or G.world==null or G.world.muro==null: return
	t+=dt; var a:=sin(t*.0041)*2.1+sin(t*.0113+1.7)*.7; vento=Vector3(cos(a),0,sin(a)); td-=dt
	if td<=0.:
		td=.5; dentro=G.world.indoor(pl.global_position)
		if not pl.voo and not pl.dead and (rastro.is_empty() or (rastro[-1][0] as Vector3).distance_to(pl.global_position)>2.5 or t-float(rastro[-1][1])>8.): rastro.append([pl.global_position,t])
		while rastro and t-float(rastro[0][1])>420.: rastro.pop_front()
		assusta(); postos()
	agrupa(dt)
	if h_on: toca_horda(dt)
	if tem and G.adm.monstros: entra(dt)
	else: for q in todos: if not q.horda: q.fim=true
	for i in range(todos.size()-1,-1,-1): if todos[i].fim: todos[i].queue_free(); todos.remove_at(i)
	if cam: filma(dt)
func forca_noite()->float: return 1.+.03*float(get_parent().dia) # 30% a cada dez noites
func sorteia(): # cada noite sai um tamanho só: até três de 3 m, até dois de 5 m ou até dois de 7,5 m
	var d:int=get_parent().dia; sorteada=d; tipo_n=rng.randi()%3; var viv:=todos.filter(func(q): return not q.morto and not q.horda).size()
	fila=clampi(rng.randi_range(1,int(Monstro.TIPOS[tipo_n].max)),0,maxi(TETO-viv,0)); prox=1.5; G.hud.lugar("Noite %d de 30"%d)
	if G.args.has("auto"): print("NOITE ",d," tipo ",Monstro.TIPOS[tipo_n].nome," sai ",fila," presos ",viv," força %.2f"%forca_noite())
func entra(dt:float):
	var m:Muro=G.world.muro; prox-=dt
	if h_on: return
	if m.alvo>.5 and m.pela_hora() and sorteada!=int(get_parent().dia): sorteia()
	if m.alvo<.5: fila=0
	if fila>0 and m.aberto>.45 and prox<=0.: fila-=1; prox=rng.randf_range(5.,22.); nasce(-1,tipo_n)
func amanhece(): # chamado às 5 h
	var n:=todos.filter(func(q): return not q.morto and not q.fim and not q.atras_da_porta()).size(); if G.args.has("auto"): print("AMANHECE presos ",n)
	if n>0 and G.hud: G.hud.toast("Os portões fecharam. %s na clareira."%("Um monstro ficou preso" if n==1 else "%d monstros ficaram presos"%n))
func guarda_()->Dictionary: return {"sorteada":sorteada,"tipo":tipo_n,"fila":fila,"bichos":todos.filter(func(q): return not q.morto and not q.fim and not q.horda and not q.atras_da_porta()).map(func(q): return [q.tipo,q.p.x,q.p.y,q.p.z,q.hp,q.forte])}
func repoe(d:Dictionary):
	if not tem: return
	sorteada=int(d.get("sorteada",-1)); tipo_n=int(d.get("tipo",0)); fila=int(d.get("fila",0)); prox=4.
	for a in d.get("bichos",[]): var b:=solta(Vector3(a[1],maxf(a[2],G.world.h(a[1],a[3])),a[3]),Vector3(1,0,0).rotated(Vector3.UP,rng.randf()*TAU),int(a[0]),float(a[5])); b.hp=minf(float(a[4]),b.VIDA)
# ---------- bando ----------
# Um ataca por vez; os outros cercam, rosnam, saltam de lado e procuram as costas. A vez passa quando ele gasta os golpes, fica muito ferido, tonto ou longe.
var grupo:Array=[]; var donos:Array=[]; var tg:=0.; var ult_pulo:=-9.
func agrupa(dt:float):
	tg-=dt
	if tg>0.: return
	tg=.25; var pl:Player=G.player; var o:=pl.global_position
	grupo=todos.filter(func(q): return not q.morto and not q.fim and not pl.dead and q.d_pl<75. and (q.certeza>.4 or q.estado in ["cerca","caca"]) and not q.estado in ["volta","toca","foge","esconde"] and q.tonto<=0.)
	if grupo.size()<2: donos.clear(); return
	var vagas:=1 if grupo.size()<7 else 2
	for d in donos.duplicate():
		if not d in grupo or d.hp<d.VIDA*.3 or d.golpes_dados>=d.quota or t-d.vez_t>16. or d.d_pl>45.:
			if is_instance_valid(d): d.vez_fim=t
			donos.erase(d)
	while donos.size()<vagas:
		var mel:=1e9; var m:Monstro=null
		for q in grupo:
			if q in donos: continue
			var s:float=q.d_pl+(40. if q.hp<q.VIDA*.3 else 0.)+maxf(14.-(t-q.vez_fim),0.)*3.; if s<mel: mel=s; m=q
		if m==null: break
		donos.append(m); m.vez_t=t; m.golpes_dados=0; m.quota=rng.randi_range(2,4); if G.args.has("auto"): print("VEZ de ",todos.find(m)," d %.0f hp %.0f"%[m.d_pl,m.hp])
	var a0:float=atan2(donos[0].p.x-o.x,donos[0].p.z-o.z) if donos else 0.; var L:=grupo.filter(func(q): return not q in donos) # cada um guarda um ângulo só seu, do lado oposto ao de quem ataca
	L.sort_custom(func(a,b): return fposmod(atan2(a.p.x-o.x,a.p.z-o.z)-a0,TAU)<fposmod(atan2(b.p.x-o.x,b.p.z-o.z)-a0,TAU))
	for i in L.size(): L[i].posto_a=a0+lerpf(1.6,TAU-1.6,(i+.5)/L.size()) if L.size()>1 else a0+PI; L[i].anel=i%2 if L.size()>4 else 0
func papel(m:Monstro)->int: return 0 if grupo.size()<2 or not m in grupo else (2 if m in donos else 1) # 0 sozinho, 1 cerca, 2 ataca
func pode_pular(m:Monstro)->bool:
	if t-ult_pulo<2.2: return false
	for q in todos: if q!=m and not q.morto and q.modo=="voo" and q.p.distance_to(m.p)<45.: return false
	return true
# ---------- mata ----------
func celula(x:float,z:float)->Vector2i: return Vector2i(floori(x/12.),floori(z/12.))
func arvores():
	if grade.is_empty(): for q:Vector3 in G.world.tree_pos: grade.get_or_add(celula(q.x,q.z),[]).append(q)
func perto(o:Vector3,r:float)->Array:
	arvores(); var L:=[]; var a:=celula(o.x-r,o.z-r); var b:=celula(o.x+r,o.z+r)
	for x in range(a.x,b.x+1): for z in range(a.y,b.y+1): for q:Vector3 in grade.get(Vector2i(x,z),[]): if Vector2(q.x-o.x,q.z-o.z).length()<r: L.append(q)
	return L
func densa(q:Vector3)->int:
	var c:=celula(q.x,q.z); var n:=0
	for x in 3: for z in 3: n+=(grade.get(c+Vector2i(x-1,z-1),[]) as Array).size()
	return n
func cobre(o:Vector3,r0:float,r1:float,de:Vector3,giro:float,kr:float)->Vector3: # ponto atrás de um tronco, visto de o
	var mel:=-1e9; var r:=Vector3.INF; var a0:=atan2(de.x-o.x,de.z-o.z)
	for q:Vector3 in perto(o,r1):
		var d:=Vector3(q.x-o.x,0,q.z-o.z); var L:=d.length(); if L<r0: continue
		var g:=wrapf(atan2(d.x,d.z)-a0,-PI,PI)*giro; if absf(g)>2.: continue
		var s:=minf(densa(q),14)*.06-Vector2(q.x-de.x,q.z-de.z).length()*.03+(.5 if g>.25 and g<1.4 else 0.)+rng.randf()*.35
		if s<=mel: continue
		var c:=q+d/L*1.7*kr; c.y=G.world.h(clampf(c.x,-745,745),clampf(c.z,-745,745)); if c.y<.2 or absf(c.x)>738. or absf(c.z)>738. or G.world.indoor(c+Vector3.UP): continue
		mel=s; r=c
	return r
func toca(de:Vector3,gente:Vector3)->Vector3: # o canto mais fechado da mata por perto, longe das pessoas
	arvores(); var mel:=-1e9; var r:=Vector3.INF
	for i in 90:
		var a:=rng.randf()*TAU; var q:=de+Vector3(cos(a),0,sin(a))*rng.randf_range(4.,190.); if absf(q.x)>725. or absf(q.z)>725.: continue
		q.y=G.world.h(q.x,q.z); if q.y<.4 or G.world.indoor(q+Vector3.UP): continue
		var s:=minf(densa(q),20)*.1-de.distance_to(q)*.004+minf(gente.distance_to(q),110.)*.008; if s>mel: mel=s; r=q
	return r
func nasce(k:=-1,tp:=0)->Monstro:
	var m:Muro=G.world.muro; var i:int=k if k>=0 else rng.randi()%m.J.port.size(); var a:Array=m.J.port[i]; var X:=m.lugar(int(a[0]),float(a[1])); var q:=X*Vector3(rng.randf_range(-6,6),float(a[3])+.1,rng.randf_range(-44,-30))
	var b:=solta(q,X.basis.z,tp); b.destino=X*Vector3(rng.randf_range(-20,20),float(a[3]),rng.randf_range(45,80)); b.destino.y=G.world.h(b.destino.x,b.destino.z); return b
func solta(q:Vector3,dir:Vector3,tp:=0,f:=0.)->Monstro: var b:=Monstro.new(); b.define(tp,f if f>0. else forca_noite()); add_child(b); b.poe(q,dir); todos.append(b); return b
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
	var m:=todos[int(cam_o[0])]; var c:=m.xp+Vector3.UP*1.7*m.K; var o:=c+Vector3(sin(cam_o[1]),0,cos(cam_o[1]))*float(cam_o[3])+Vector3.UP*float(cam_o[2]); o.y=maxf(o.y,G.world.h(clampf(o.x,-766,766),clampf(o.z,-766,766))+.6); var hc:=m.ray(c,o); if hc: o=c.lerp(hc.position,.92)
	cam.global_position=cam.global_position.lerp(o,1.-exp(-dt*5.)); cam.look_at(c); G.world.follow(cam.global_position)
func info()->String: return "DIA %d "%get_parent().dia+"HORA %.1f noite %.2f portao %.2f "%[get_parent().hour,G.world.muro.noite(),G.world.muro.aberto]+"BANDO %d vento %s rastro %d golpes %d\n"%[todos.size(),vento.snapped(Vector3.ONE*.1),rastro.size(),golpes]+"\n".join(todos.map(func(m): return "  "+m.resumo()))
