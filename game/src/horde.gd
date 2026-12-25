class_name Horde extends Node3D
# População do mapa em dados; até POOL corpos reais perto do jogador.
const POOL:=13; const NEAR:=62.; const FAR:=78.
var all:Array[Dictionary]=[]; var pool:Array[Zombie]=[]; var t:=0.; var wave:=0.; var wave_n:=0; var rng:=RandomNumberGenerator.new(); var tr:=0.
func _ready():
	G.horde=self
	if not ResourceLoader.exists("res://a/char/civil.glb") or not ResourceLoader.exists("res://a/char/soldado.glb"): return
	for i in POOL: var z:=Zombie.new([0,1,2,1,0,2,1,2,0,1,2,1,2][i]); add_child(z); z.sleep(); pool.append(z)
func mk(p:Vector3,st:="vaga",run:=-1.)->Dictionary:
	return {"p":p,"hp":randf_range(85,125),"st":st,"run":randf()<(.14 if run<0. else run),"esc":randf_range(.94,1.06),"k":randi()%3,"dead":false}
func populate(n:int=78):
	rng.randomize(); all.clear(); var B:Array=G.world.W.buildings
	for i in n:
		var c:Vector2
		var r:=rng.randf()
		if r<.62: var b:Dictionary=B[rng.randi_range(7,65)]; c=Vector2(b.x,b.z)+Vector2(rng.randf_range(-13,13),rng.randf_range(-16,16))
		elif r<.78: c=Vector2(10,-150)+Vector2(rng.randfn(0,26),rng.randfn(0,16))
		elif r<.86: c=Vector2(54,-6)+Vector2(rng.randfn(0,10),rng.randfn(0,10))
		elif r<.93: c=Vector2(165,80)+Vector2(rng.randfn(0,24),rng.randfn(0,30))
		else: c=Vector2(rng.randf_range(-180,180),rng.randf_range(-190,20))
		var p:=G.world.free_near(c)
		if p==Vector3.INF or (G.player and p.distance_to(G.player.global_position)<45.): continue
		all.append(mk(p))
func noise(p:Vector3,r:float,src=null):
	for z in pool: if z.visible and z!=src: z.hear(p,r)
	for d in all: # quem está fora da área anda na direção do som
		if not d.has("z") and not d.dead and d.p.distance_to(p)<r: d.st="busca"; d.go=p
func start_wave(sec:float): wave=sec; wave_n=0; tr=0.
func alive_near()->int: return pool.filter(func(z): return z.visible and z.st!="morto").size()
func _process(dt:float):
	if G.player==null: return
	var pp:=G.player.global_position
	if wave>0.:
		wave-=dt; tr-=dt
		if tr<=0. and alive_near()<11:
			tr=randf_range(1.2,3.2); var a:=randf()*TAU; var p:=G.world.free_near(Vector2(pp.x,pp.z)+Vector2(cos(a),sin(a))*randf_range(26,44)); if p!=Vector3.INF and p.y>.3: var d:=mk(p,"caca",.4); d.go=pp; all.append(d)
	t-=dt
	if t>0.: return
	t=.3
	for i in range(all.size()-1,-1,-1):
		var d:Dictionary=all[i]
		if d.get("gone",false): if d.has("z"): d.z.sleep(); d.erase("z"); all.remove_at(i); continue
		var l:float=d.p.distance_to(pp)
		if d.has("z"):
			if l>FAR and not d.dead: d.z.sleep(); d.erase("z")
			elif l>FAR: d.gone=true
		elif not d.dead:
			if d.has("go"): d.p=d.p.move_toward(Vector3(d.go.x,d.p.y,d.go.z),.4); d.p.y=G.world.h(d.p.x,d.p.z)
			if l<NEAR and l>12.:
				var z:=pick(d)
				if z: d.z=z; var hp:Vector3=G.world.free_near(Vector2(d.p.x,d.p.z)); if hp!=Vector3.INF: d.p=hp
				if z: z.wake(d); if d.st=="caca": z.tgt=pp; z.alert=1.
	# reposição lenta, longe do jogador
	if all.size()<62 and randf()<.012+.02*G.night: var b:Dictionary=G.world.W.buildings[randi_range(7,65)]; var p:=G.world.free_near(Vector2(b.x,b.z)+Vector2(randf_range(-12,12),randf_range(-14,14))); if p!=Vector3.INF and p.distance_to(pp)>90.: all.append(mk(p))
func pick(d:Dictionary)->Zombie:
	for z in pool: if not z.visible and z.kind==d.k: return z
	for z in pool: if not z.visible: return z
	return null
