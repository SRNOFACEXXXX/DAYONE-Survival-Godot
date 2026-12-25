class_name Moveis extends Node3D
# Portas que abrem e escadas que se sobe. Posições: portas saem de w/interior.json; escadas de w/escadas.json (comando de teste "achaescada").
var P:=[]; var E:=[]; var w:World
const SEM:=["c_armazem","c_fabrica","c_galpao","c_tijolo"]
func monta(mundo:World):
	w=mundo; var J:Dictionary=w.js("res://w/interior.json"); var tem:=ResourceLoader.exists("res://a/props/folha.glb"); var r:=RandomNumberGenerator.new(); r.seed=77
	if tem:
		var m:=G.prop_mesh("folha",w.meta["folha"])
		for x in w.W.props:
			var n:String=x[0]; if not J.has(n) or n in SEM: continue
			var B:=Basis(Vector3.UP,float(x[4])); var o:=Vector3(x[1],x[2],x[3])
			for v in J[n].vaos:
				var lar:float=v[4]-v[3]; var alt:float=v[6]-v[5]; var q:=r.randf(); var esp:=r.randf()<.5
				if q<.22 or lar>1.3 or v[7]>0: continue # onde a casa já tem folha aberta no modelo, não põe outra; e umas já foram arrancadas
				var me:float=(v[1]+v[2])*.5; var a:float=v[3] if esp else v[4]; var eixo:=Vector3(0,0,0); var l:Vector3; var bx:Basis
				if v[0]=="y": l=Vector3(a,v[5],-me); bx=Basis(Vector3.UP,0. if esp else PI)
				else: l=Vector3(me,v[5],-a); bx=Basis(Vector3.UP,PI*.5 if esp else -PI*.5)
				var no:=Node3D.new(); no.transform=Transform3D(B*bx,o+B*l); add_child(no); var g:=Node3D.new(); no.add_child(g); var mi:=MeshInstance3D.new(); mi.mesh=m; mi.scale=Vector3(lar-.03,alt-.03,.6); mi.position=Vector3(.015,.012,0); mi.cast_shadow=0; mi.visibility_range_end=70.; g.add_child(mi)
				var sb:=AnimatableBody3D.new(); sb.sync_to_physics=false; sb.set_meta("sup","madeira"); var cs:=CollisionShape3D.new(); var bs:=BoxShape3D.new(); bs.size=Vector3(lar-.04,alt-.05,.07); cs.shape=bs; cs.position=Vector3(lar*.5,alt*.5,0); sb.add_child(cs); g.add_child(sb)
				var dentro:float=signf(v[2]-v[1]); var ab:=0. if q<.72 else r.randf_range(1.2,1.75)*(1. if r.randf()<.7 else -1.); g.rotation.y=ab
				P.append({"no":no,"g":g,"cs":cs,"lar":lar,"alt":alt,"ang":ab,"alvo":ab,"v":0.,"mexe":0.,"c":no.global_transform*Vector3(lar*.5,1.05,0) if no.is_inside_tree() else no.transform*Vector3(lar*.5,1.05,0),"it":null,"d":dentro})
	if FileAccess.file_exists("res://w/escadas.json"):
		for e in JSON.parse_string(FileAccess.get_file_as_string("res://w/escadas.json")): poe_escada(Vector3(e[0],e[1],e[2]),float(e[3]),float(e[4]))
func poe_escada(q:Vector3,ang:float,h:float): # q: pé da escada, já afastado da parede; ang: para onde a parede olha
	var n:=Vector3(sin(ang),0,cos(ang)); var e:={"p":q,"n":n,"h":h}; E.append(e); if not ResourceLoader.exists("res://a/props/escada_p.glb"): return
	var m:=G.prop_mesh("escada_p",w.meta["escada_p"]); var alt:=h+.75; var y:=0.; var L:=2.574
	while y<alt-.3: # emenda de degrau inteiro: o espaçamento nunca quebra
		var mi:=MeshInstance3D.new(); mi.mesh=m; mi.position=q+Vector3.UP*y; mi.rotation.y=ang; mi.scale=Vector3(1.18,1.,1.); mi.cast_shadow=0; mi.visibility_range_end=130.
		if y+L>alt+.2: var pt:=ceilf((alt-y)/Movimento.PASSO)*Movimento.PASSO; mi.position.y=q.y+alt-L-fposmod(alt-L-y,Movimento.PASSO)
		add_child(mi); y+=L
func _physics_process(dt:float):
	for d in P:
		if d.mexe<=0.: continue
		d.mexe-=dt; d.v+=((d.alvo-d.ang)*26.-d.v*7.5)*dt; d.ang+=d.v*dt; d.g.rotation.y=d.ang # mola: a folha ganha impulso, passa um pouco e volta
		var pl:Player=G.player; var perto:bool=pl!=null and pl.global_position.distance_to(d.c)<d.lar+.55
		d.cs.disabled=perto and d.mexe>0.
		if d.mexe<=0. and perto: d.mexe=.2
var it_p:=Item.new(Vector3.ZERO,"",func(me:Item): me.get_meta("f").call(),0.); var it_e:=Item.new(Vector3.ZERO,"",func(me:Item): me.get_meta("f").call(),0.)
func perto(o:Vector3)->Array: # a porta e a escada ao alcance
	var R:=[]; var bd:=2.1; var b:Dictionary={}
	for d in P:
		var l:=(d.c as Vector3).distance_to(o); if l<bd+.6: var pu:Vector3=puxador(d); l=pu.distance_to(o); if l<bd: bd=l; b=d
	if b: it_p.p=puxador(b); it_p.label="Fechar a porta" if absf(b.alvo)>.3 else "Abrir a porta"; it_p.set_meta("f",usa.bind(b)); R.append(it_p)
	var pl:Player=G.player
	if pl.mv.modo=="": for e in E:
		var pe:=pl.global_position; var h2:=Vector2(pe.x-e.p.x,pe.z-e.p.z).length()
		if h2<1.35 and absf(pe.y-e.p.y)<.7: it_e.p=e.p+Vector3.UP*1.35; it_e.label="Subir a escada"; it_e.set_meta("f",pl.mv.sobe.bind(e,false)); R.append(it_e); break
		if h2<1.5 and absf(pe.y-e.p.y-e.h)<.6: it_e.p=e.p+Vector3.UP*(e.h+1.2); it_e.label="Descer a escada"; it_e.set_meta("f",pl.mv.sobe.bind(e,true)); R.append(it_e); break
	return R
func puxador(d:Dictionary)->Vector3: return d.no.transform*(Basis(Vector3.UP,d.ang)*Vector3(d.lar*.86,1.03,0))
func usa(d:Dictionary): # abre para o lado oposto de quem empurra
	var pl:Player=G.player; var l:Vector3=d.no.transform.affine_inverse()*pl.global_position
	d.alvo=(1.72 if l.z>0. else -1.72) if absf(d.alvo)<.3 else 0.; pl.mv.empurra_porta(puxador(d)); pl.say("door_open",-7.,randf_range(.9,1.06)); G.noise(pl.global_position,9.)
	get_tree().create_timer(.2).timeout.connect(func(): d.mexe=1.6)
