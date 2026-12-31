class_name Cria extends Node3D
# F5: põe no mundo qualquer peça do jogo — armas, itens, objetos, bichos e monstros — no ponto para onde a câmera olha.
const O:={"Militar e barricada":[["barrier_a","Barreira"],["barrier_b","Barreira alta"],["barricada","Barricada"],["sacos","Sacos de areia"],["tapume","Tapume"],["mil_bau","Baú militar"],["milcrate","Caixote militar"],["mil_obus","Obus"],["mil_airdrop","Carga aérea"],["tanque","Tanque"],["m725","Ambulância mil."],["heli","Helicóptero"]],
"Veículos":[["sedan","Sedã"],["pickup","Picape"],["hilux","Caminhonete"],["policia","Viatura"],["van","Furgão"],["ambulancia","Ambulância"],["caminhao","Caminhão"],["onibus","Ônibus"]],
"Acampamento e casa":[["fogueira","Fogueira"],["c_tenda","Barraca"],["leito","Colchão"],["bed","Cama"],["sofa_a","Sofá"],["table","Mesa"],["chair","Cadeira"],["stove","Fogão"],["radio","Rádio"],["generator","Gerador"],["lpg","Botijão"],["barrel_a","Tambor"],["barrel_stove","Tambor aceso"],["crate_a","Caixa"],["tyre","Pneu"],["cont_a","Contêiner"]],
"Construção e natureza":[["c_cabana","Cabana"],["c_casebre","Casebre"],["c_torre","Torre de vigia"],["fence_wood","Cerca"],["log","Tronco"],["boulder","Pedra"],["rock_big","Rocha"],["morto_a","Corpo"]]}
const MOLE:=["leito","fogueira","morto_a","radio","log"]
var feitos:Array=[]; var tri:={}
func _ready(): process_mode=PROCESS_MODE_PAUSABLE; G.cria=self
func limpa(): for f in feitos: solta(f)
func solta(f:Array):
	if f[0] is Item: f[0].remove()
	elif is_instance_valid(f[0]): f[0].queue_free()
func apaga():
	while feitos: var f:Array=feitos.pop_back(); if f[0] is Item and not f[0] in G.items: continue
	else: solta(f); return
func zera(): limpa(); feitos.clear()
func raio(a:Vector3,b:Vector3)->Dictionary: return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))
func ponto(r:float,longe:=45.)->Vector3: # onde a câmera olha; ocupado, procura em volta
	var c:=get_viewport().get_camera_3d(); var p:Player=G.player; var o:=c.global_position; var d:=-c.global_basis.z; var q:=Vector3.ZERO
	if p.third and c==p.cam: o+=d*maxf((p.global_position+Vector3.UP-o).dot(d)+.3,0.)
	var h:=raio(o,o+d*longe)
	if h: # 'else' de baixo tem de casar com este if
		q=h.position; if h.normal.y<.5: q+=Vector3(h.normal.x,0,h.normal.z).normalized()*(r+.2)
	else:
		q=o+Vector3(d.x,0,d.z).normalized()*maxf(8.,r+4.)
	if not p.voo and not p.dead: var v:=Vector3(q.x-p.global_position.x,0,q.z-p.global_position.z); var L:=v.length(); if L<r+1.1: v=v/L if L>.2 else Vector3(d.x,0,d.z).normalized(); q=p.global_position+v*(r+1.1)
	var base:=q
	for i in 60:
		var a:=i*2.4; var s:=base+Vector3(cos(a),0,sin(a))*sqrt(float(i))*maxf(r*1.1,.35); var livre:=true
		for f in feitos: if (not f[0] is Item or f[0] in G.items) and Vector2(f[1].x-s.x,f[1].z-s.z).length()<(float(f[2])+r)*.95: livre=false; break
		if not p.voo and Vector2(s.x-p.global_position.x,s.z-p.global_position.z).length()<r+.6: livre=false
		if livre: q=s; break
	q.x=clampf(q.x,-742.,742.); q.z=clampf(q.z,-742.,742.); var k:=raio(Vector3(q.x,base.y+1.4,q.z),Vector3(q.x,base.y-60.,q.z)); q.y=k.position.y if k else G.world.h(q.x,q.z); return q
func frente()->float: var f:=-get_viewport().get_camera_3d().global_basis.z; return atan2(-f.x,-f.z)
func item(k:String,n:int):
	if G.adm.mochila: G.player.add(k,n); G.hud.toast("%s ×%d na mochila"%[G.ITEMS[k][0],n]); return
	var q:=ponto(.22,12.); get_parent().spawn_item(q,k,n,-1); feitos.append([G.items[-1],q,.22]); G.hud.toast("%s ×%d no chão"%[G.ITEMS[k][0],n])
func arma(n:String):
	if G.adm.mochila: G.player.ganha(n); G.hud.toast(Player.GUN[n].nome+" na mão"); return
	var q:=ponto(.5,12.); var it:=poe_arma(n,q,frente()+1.2,Player.GUN[n].mag); feitos.append([it,q,.5]); G.hud.toast(Player.GUN[n].nome+" no chão")
func malha_arma(n:String)->Node3D:
	var f:="res://a/arma/%s.glb"%n
	if not ResourceLoader.exists(f): return Node3D.new() # repositório público: a arma não vem
	var o:Node3D=load(f).instantiate()
	for m:MeshInstance3D in o.find_children("*","MeshInstance3D",true,false):
		m.cast_shadow=0; for i in m.mesh.get_surface_count(): m.set_surface_override_material(i,G.mat(m.mesh.surface_get_material(i).resource_name,"pele"))
	return o
func poe_arma(n:String,q:Vector3,ang:float,balas:int)->Item: # arma deitada no chão, com as balas que estavam nela
	var o:=malha_arma(n); add_child(o); o.global_transform=Transform3D(Basis(Vector3.UP,ang)*Basis(Vector3.BACK,PI*.5),q+Vector3.UP*.035)
	var it:=Item.new(q+Vector3.UP*.1,"Pegar "+String(Player.GUN[n].nome),func(me:Item): G.player.pega_arma(me)); it.node=o; it.k="arma:"+n; it.n=balas; G.items.append(it); return it
func objeto(n:String,nome:=""):
	var w:World=G.world; var d:Array=w.meta[n].d; var r:=Vector2(d[0],d[2]).length()*.5; var q:=ponto(r); var no:=StaticBody3D.new(); add_child(no); no.global_transform=Transform3D(Basis(Vector3.UP,frente()+(PI*.5 if d[2]>d[0]*1.6 else 0.)),q); no.set_meta("sup","madeira" if n in ["fence_wood","tapume","log","crate_a","table","chair","bed","c_cabana","c_casebre"] else "pedra" if n in ["barrier_a","barrier_b","boulder","rock_big","sacos"] else "metal")
	var ms:=G.prop_mesh(n,w.meta[n]); var co:Color=World.PAINT[randi()%World.PAINT.size()]; co.a=0.; w.mm(ms,[Transform3D()],[co.srgb_to_linear()],no) # a pintura do carro vem pela cor da instância, como no resto do mapa
	if not n in MOLE:
		var c:=CollisionShape3D.new()
		if n.begins_with("c_") or maxf(d[0],d[2])>2.6: if not tri.has(n): tri[n]=ms.create_trimesh_shape()
		if tri.has(n): c.shape=tri[n]
		else: var b:=BoxShape3D.new(); b.size=Vector3(maxf(d[0]*.94,.08),d[1],maxf(d[2]*.94,.08)); c.shape=b; c.position.y=d[1]*.5
		no.add_child(c)
	if not n.begins_with("c_"): var s:=G.blob(no); s.scale=Vector3(d[0]*.95,1.,d[2]*1.05); s.position.y=.03
	feitos.append([no,q,r]); if nome!="": G.hud.toast(nome)
func bicho(k:String): # fauna
	var f:Fauna=get_parent().fauna; var q:=ponto(1.); if Fauna.B[k].has("alt"): q.y+=25.
	f.poe(k,q,frente()); G.hud.toast({"cervo":"Corço","raposa":"Raposa","coelho":"Coelho","corvo":"Corvo","gaviao":"Gavião"}[k])
func monstro(n:int,tp:=-1): # tp -1 mistura os tamanhos
	var b:Bando=G.bando; if not b.tem: G.hud.toast("O modelo do monstro não está nesta cópia"); return
	for i in n: var k:=tp if tp>=0 else randi()%3; var r:=2.6*sqrt(float(Monstro.TIPOS[k].alt)/4.); var q:=ponto(r,70.); var m:=b.solta(q,G.player.global_position-q,k); m.atica(); feitos.append([Node.new(),q,2.6]); feitos[-1][0].queue_free()
	feitos=feitos.filter(func(f): return f[0] is Item or (is_instance_valid(f[0]) and not f[0].is_queued_for_deletion())); G.hud.toast("Monstro solto" if n==1 else "%d monstros soltos"%n)
