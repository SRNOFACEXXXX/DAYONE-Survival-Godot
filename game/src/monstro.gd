class_name Monstro extends Node3D
# O bicho do ferrão. Não tem olhos: sente vibração (som), cheiro (vento e rastro) e estala para se achar de perto.
# Nada aqui segue roteiro: a cada meio segundo as vontades (fome, medo, raiva, cansaço, curiosidade, incômodo com a luz) disputam e a mais forte vence.
# Corpo: anda colado na superfície, sobe parede, salta. As seis patas são resolvidas aqui, com o pé preso onde pisou.
const PE0:={"p1_l":Vector3(.867,.012,.86),"p2_l":Vector3(1.055,.012,-.368),"p3_l":Vector3(.767,.012,-1.362),"p1_r":Vector3(-.867,.012,.86),"p2_r":Vector3(-1.055,.012,-.368),"p3_r":Vector3(-.767,.012,-1.362)}
const TURMA:={"p1_l":0.,"p2_r":.03,"p3_l":.06,"p1_r":.5,"p2_l":.53,"p3_r":.56} # três patas no ar, três no chão
const GRAV:=14.; const ALT0:=3.78 # altura do modelo sem escala
const TIPOS:=[{"nome":"3 metros","alt":3.,"vida":1200.,"dano":.92,"vel":1.05,"tiros":8.,"max":3},{"nome":"5 metros","alt":5.,"vida":2300.,"dano":1.,"vel":1.,"tiros":13.,"max":2},{"nome":"7,5 metros","alt":7.5,"vida":4300.,"dano":1.12,"vel":1.06,"tiros":21.,"max":2}] # tiros: quantos de fuzil até atordoar; max: quantos por noite
var tipo:=0; var K:=1.; var KR:=1.; var VIDA:=1725.; var PA:=1.9; var forte:=1. # K escala do corpo, KR a raiz dela, PA degrau que vence
var folga_t:=0.; var fraco_n:=0; var fraco_t:=-9.; var vezes_tonto:=0; var sobe_c:=Vector3.INF; var golpes_dados:=0; var quota:=3; var vez_t:=0.; var vez_fim:=-99.; var posto_a:=0.; var anel:=0; var lat_t:=0.; var abalo:=0.; var tonto:=0.; var esc_p:=Vector3.INF; var esc_t:=0.; var juizo:=0.
func define(tp:int,f:=1.): tipo=tp; forte=f; var T:Dictionary=TIPOS[tp]; K=float(T.alt)/ALT0; KR=sqrt(K); PA=clampf(1.9*K,1.5,2.6); VIDA=float(T.vida)*f; hp=VIDA
func bk()->Basis: return Basis(xq).scaled(Vector3.ONE*K)
static var info:={}
class Parte extends AnimatableBody3D: # onde a bala acerta
	var dono:Monstro; var k:=1.; var osso:=-1; var des:=Vector3.ZERO
	func hit(d:float,at:Vector3,dir:Vector3): dono.ferido(d,at,dir)
var ap:AnimationPlayer; var sk:Skeleton3D; var perto:MeshInstance3D; var longe:MeshInstance3D; var osso:={}; var R0:={}; var partes:Array[Parte]=[]; var boca:AudioStreamPlayer3D; var mancha:MeshInstance3D
# corpo
var p:=Vector3.ZERO; var up:=Vector3.UP; var fr:=Vector3.BACK; var xp:=Vector3.ZERO; var xq:=Quaternion(); var v:=0.; var quer_v:=0.; var rumo:=Vector3.BACK; var modo:="chao" # chao | parede | arco | voo
var arco:={}; var vel:=Vector3.ZERO; var agacha:=0.; var voo_t:=0.; var base_y:=0.; var pes:={}; var fz:=0.; var clipe:=""; var gesto:=""; var gt:=0.; var bateu:=false; var amassa:=0.; var tr:=0.; var lado:=0.; var preso:=0.; var ult_p:=Vector3.ZERO; var presa_t:=0.; var livre_salto:=0.; var desvio:=Vector3.ZERO; var desvio_t:=-9.; var olha:=Vector2.ZERO; var fareja:=0.; var pausa_b:=0.
# mente
var hp:=1725.; var morto:=false; var morto_t:=0.; var fome:=.7; var medo:=0.; var raiva:=0.; var cansaco:=0.; var tedio:=0.; var coragem:=.6; var paciencia:=.5; var escalador:=.5
var alvo:=Vector3.ZERO; var certeza:=0.; var alvo_t:=99.; var pista:=Vector3.INF; var pista_f:=0.; var estado:="ronda"; var est_t:=0.; var destino:=Vector3.INF; var frust:=0.; var ts:=0.; var td:=0.; var t:=0.; var visto_lugar:={}; var giro:=1.; var tc:=1.; var toca:=Vector3.INF; var sai_t:=0.; var fim:=false; var d_pl:=999.; var notas:={}
# carne
static var PT:={}; static var mfer:={}
var jorros:=[]; var fet:=PackedFloat32Array(); var tpg:=0.; var tpo:=0.; var horda:=false; var posto:=0; var ac:=0.; var pula:=0; var conta:=0; var fino:=true
func atica(): horda=true; coragem=rng.randf_range(.8,1.); fome=1.; raiva=.6; certeza=1.; alvo=G.player.global_position; alvo_t=0. # solto pela horda ou pelo menu: sabe onde o jogador está e vem, seja noite ou dia
var mat:ShaderMaterial; var fer:=PackedVector4Array(); var nf:=0; var fora:={}; var pdano:={}; var cortes:={}; var sang:=0.; var perdidas:=0; var petalas:=3; var tem_ferrao:=true; var trf:=Vector2.ZERO; var trfv:=Vector2.ZERO; var trt:=Vector2.ZERO; var trtv:=Vector2.ZERO; var ult_m:=Vector3.ZERO; var poca:=0
# baba
var babas:Array=[]; var fios:Array=[]; var bm:ImmediateMesh; var bn:MeshInstance3D; var ar_t:=0.; var babasang:=0.; var pa:Array[AudioStreamPlayer3D]=[]; var pai:=0; var tj:=0.
var rng:=RandomNumberGenerator.new(); var ult_som:=0; var ouvidos:=0
func _init(): rng.randomize(); juizo=rng.randf_range(0.,1.3); coragem=rng.randf_range(.35,.95); paciencia=rng.randf_range(.25,.9); escalador=rng.randf_range(.3,.95); fome=rng.randf_range(.55,.9); lado=[-1.,1.][rng.randi()%2]; giro=lado
func _ready():
	physics_interpolation_mode=PHYSICS_INTERPOLATION_MODE_OFF
	if info.is_empty(): info=JSON.parse_string(FileAccess.get_file_as_string("res://w/ferrao.json"))
	var o:Node3D=load("res://a/char/ferrao.glb").instantiate(); add_child(o); ap=o.find_children("*","AnimationPlayer",true,false)[0]; sk=o.find_children("*","Skeleton3D",true,false)[0]; ap.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for a in ap.get_animation_list(): ap.get_animation(a).loop_mode=Animation.LOOP_LINEAR if info.get(a,{}).get("laco",false) else Animation.LOOP_NONE
	for a in ["saltar","pular"]:
		var an:=ap.get_animation(a)
		for k in an.get_track_count():
			if an.track_get_type(k)==Animation.TYPE_POSITION_3D and String(an.track_get_path(k)).ends_with(":quadril"):
				var q0:=sk.get_bone_rest(osso_de("quadril")).origin
				for i in an.track_get_key_count(k): var kv:Vector3=an.track_get_key_value(k,i); an.track_set_key_value(k,i,Vector3(q0.x,kv.y if a=="pular" else q0.y,q0.z))
	mat=G.mat("ferrao","pele").duplicate(); mat.shader=G.shader("peleferida"); mat.set_shader_parameter("tc",G.fx.gore.carne.get_shader_parameter("ta")); mat.set_shader_parameter("baba",1.); fer.resize(24); mat.set_shader_parameter("fer",fer)
	for m:MeshInstance3D in o.find_children("*","MeshInstance3D",true,false):
		m.mesh=com_repouso(m.mesh); m.set_surface_override_material(0,mat); m.cast_shadow=0; m.custom_aabb=AABB(Vector3(-4,-3,-5),Vector3(8,10,11))
		if "longe" in m.name: longe=m
		else: perto=m
	for i in sk.get_bone_count(): osso[sk.get_bone_name(i)]=i; R0[sk.get_bone_name(i)]=sk.get_bone_global_rest(i).origin
	var AL:=[["torax",Vector3(0,-.05,.05),.52],["cabeca",Vector3(0,0,.25),.46],["abdome_2",Vector3(0,0,-.1),.46],["ferrao",Vector3(0,0,.25),.26]]
	for i in range(1,16,2): AL.append(["cauda_%02d"%i,Vector3.ZERO,.24])
	for q in PE0: for j in [2,3,4]: var nb:="%s_%d_%s"%[q.left(2),j,q.right(1)]; AL.append([nb,((R0["%s_%d_%s"%[q.left(2),j+1,q.right(1)]] if j<4 else PE0[q]) as Vector3-(R0[nb] as Vector3))*.5,.25 if j<4 else .30])
	for d in AL:
		var q:=Parte.new(); q.dono=self; q.osso=osso[d[0]]; q.des=d[1]; q.collision_layer=4; q.collision_mask=0; q.sync_to_physics=false; q.physics_interpolation_mode=PHYSICS_INTERPOLATION_MODE_OFF; var c:=CollisionShape3D.new(); var s:=SphereShape3D.new(); s.radius=d[2]*K; c.shape=s; q.add_child(c); add_child(q); q.top_level=true; partes.append(q)
	boca=AudioStreamPlayer3D.new(); boca.unit_size=14.; boca.max_distance=420.; boca.attenuation_filter_cutoff_hz=5000.; boca.bus=&"Ambiente"; add_child(boca);
	for i in 5: var a:=AudioStreamPlayer3D.new(); a.unit_size=9.; a.max_distance=150.; a.bus=&"Ambiente"; add_child(a); pa.append(a)
	carrega_pontos(); faz_babas()
	mancha=G.blob(self); mancha.scale=Vector3(1.9,1.,2.5); mancha.position=Vector3(0,.06,-.2)
	for q in PE0: pes[q]={"p":Vector3.ZERO,"n":Vector3.UP,"de":Vector3.ZERO,"s":-1.,"ts":.3,"alto":.25}
func osso_de(n:String)->int: return sk.find_bone(n)
func poe(q:Vector3,dir:Vector3):
	p=q; up=Vector3.UP; fr=dir.normalized(); rumo=fr; xp=p; xq=quer_q(); modo="chao"; ult_p=p; toca=q; global_transform=Transform3D(bk(),xp)
	for k in pes: pes[k].p=global_transform*(PE0[k] as Vector3); pes[k].s=-1.
	toca_clipe("parado"); ap.seek(rng.randf()*5.); pose(0.)
func quer_q()->Quaternion: var f:=(fr-up*fr.dot(up)); f=f.normalized() if f.length()>.01 else Vector3.BACK; return Basis(up.cross(f).normalized(),up,f).orthonormalized().get_rotation_quaternion()
func ray(a:Vector3,b:Vector3)->Dictionary: return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))
func centro()->Vector3: return xp+Basis(xq)*Vector3(0,1.6*K,0)
func cabeca()->Vector3: return sk.global_transform*sk.get_bone_global_pose(osso.cabeca)*Vector3(0,0,.35)
func ponta()->Vector3: return sk.global_transform*(sk.get_bone_global_pose(osso.ferrao)*(Vector3(-.396,2.59,1.253)-R0.ferrao))
func peito(pl:Player)->Vector3: return pl.global_position+Vector3.UP*lerpf(lerpf(1.3,.85,pl.cro),.3,pl.bt)
func som(n:String,k:=1,vol:=0.,tom:=1.):
	var s:=G.snd("fer_%s_%d"%[n,1+rng.randi()%k] if k>1 else "fer_"+n)
	if s: boca.stream=s; boca.volume_db=vol; boca.pitch_scale=tom*rng.randf_range(.94,1.06)*pow(K,-.4); boca.play()
# ---------- quadro a quadro ----------
func _process(dt:float):
	if pula>0: # longe ou no fundo do bando: pensa e anima em quadros alternados e desliza no meio
		ac+=dt; conta+=1
		if conta<=pula:
			if modo=="chao" and not morto and visible: global_position+=Basis(xq).z*v*dt
			return
		dt=ac
	conta=0; ac=0.; var dtt:=minf(dt,.6); var np:=ceili(dtt/(.05 if pula==0 else .11)); dt=minf(dt,.05 if pula==0 else .2); t+=dtt; var pl:Player=G.player
	if pl==null: return
	d_pl=pl.global_position.distance_to(p)
	if morto: morre_(dt); return
	for i in np: mente(dtt/np,pl); corpo(dtt/np,pl) # quadro longo vira vários passos curtos
	var ve:=d_pl<300. and get_viewport().get_camera_3d().global_position.distance_to(p)<320.; visible=ve; global_transform=Transform3D(bk(),xp)
	patas(dt)
	if ve: anima(dt); pose(dt); empurra(pl,dt)
	elif gesto!="": gt+=dt; if gt>float(info[gesto].dur): gesto=""
# ---------- corpo: superfície, parede, salto ----------
func corpo(dt:float,pl:Player):
	livre_salto-=dt; amassa=move_toward(amassa,0.,dt*1.6)
	match modo:
		"chao","parede":
			var max_v:=quer_v*float(TIPOS[tipo].vel)*manca()*(1. if gesto=="" else .45) if gesto in ["","dano"] and pausa_b<=0. else 0.; pausa_b-=dt # leva tiro e continua vindo
			if gesto=="ferroada" or gesto=="bote": max_v=mira(dt,pl)
			v=move_toward(v,max_v,dt*(6.5 if absf(max_v)>absf(v) else 9.)); vira(dt); afasta(dt); folga(dt); (anda_chao if modo=="chao" else anda_parede).call(dt)
		"arco":
			arco.t+=dt/float(arco.d); var u:=smoothstep(0.,1.,minf(arco.t,1.)); var a:Vector3=arco.a; var b:Vector3=arco.b; var c:Vector3=arco.c
			xp=a.lerp(b,u).lerp(b.lerp(c,u),u); xq=(arco.q0 as Quaternion).slerp(arco.q1,smoothstep(.25,1.,minf(arco.t,1.))); p=xp
			if arco.t>=1.: p=c; up=arco.n; fr=arco.f; modo="chao"; v=minf(v,1.2); base_y=G.world.h(p.x,p.z)
			return
		"voo": voa(dt,pl); return
	xp=xp.lerp(p,1.-exp(-dt*(7. if modo=="chao" else 5.))); xq=xq.slerp(quer_q(),1.-exp(-dt*(6.5 if modo=="chao" else 4.5))).normalized()
func vira(dt:float):
	if modo=="parede": return
	var d:=rumo-up*rumo.dot(up)
	if d.length()<.05 or gesto=="grito": return
	var a:=fr.signed_angle_to(d.normalized(),up); var lim:=(2.4 if v>2.5 else 1.9)*dt/KR; if gesto!="": lim*=.9 if gt<.75 else .15
	fr=fr.rotated(up,clampf(a*(1.-exp(-7.*dt)),-lim,lim)).normalized()
	if absf(a)>1.1 and gesto=="": v=move_toward(v,minf(v,.9),dt*14.) # freia para virar
func mira(_dt:float,pl:Player)->float: # durante a armada ajeita a distância; depois do golpe solto não corrige mais: dá para escapar
	if gt>(.72 if gesto=="ferroada" else .46): return 0.
	rumo=pl.global_position-p; var L:=Vector2(rumo.x,rumo.z).length(); return clampf((L-(3.05 if gesto=="ferroada" else 1.95)*K)*2.4,-1.,3.2)
func anda_chao(dt:float):
	var w:World=G.world; var q:=p+fr*v*dt; var o:=q+Vector3.UP*PA; var h:=ray(o,o+Vector3.DOWN*(PA+3.2)); up=nivel(dt)
	if v>.25 and tr2(dt): return
	if h.is_empty() or p.y-h.position.y>1.7*KR: # acabou o piso: beira de telhado ou barranco
		if v<=.01: return
		if h.is_empty() and p.y-w.h(q.x,q.z)<.5: p=Vector3(q.x,w.h(q.x,q.z),q.z); return
		if livre_salto<=0.: desce()
		v=0.; return
	p=h.position; var lim:=748.
	if absf(p.x)>lim and not em_portao(p): p.x=clampf(p.x,-lim,lim)
	if absf(p.z)>lim and not em_portao(p): p.z=clampf(p.z,-lim,lim)
	if v>.4 and q.distance_to(ult_p)>.6: ult_p=q; preso=maxf(preso-1.1,0.)
	elif quer_v>.4 and gesto=="": preso+=dt
func em_portao(q:Vector3)->bool:
	for a in G.world.muro.J.port: var l:Vector3=G.world.muro.lugar(int(a[0]),float(a[1])).affine_inverse()*q; if absf(l.x)<11. and l.z<14. and l.z>-56.: return true
	return false
func afasta(dt:float): # dois bichos não ocupam o mesmo lugar: abrem espaço e cercam
	if modo!="chao": return
	for o:Monstro in G.bando.todos:
		if o==self or o.modo!="chao": continue
		var d:=p-o.p; if absf(d.y)>2.5: continue
		d.y=0.; var L:=d.length(); var R:=(1.7 if o.morto else 3.0)*(K+o.K)*.5; if L>=R: continue
		d=d/L if L>.05 else fr.rotated(Vector3.UP,1.57*lado); var q:=p+d*(R-L)*minf(2.2*dt,.5)
		if ray(p+Vector3.UP*1.9,q+Vector3.UP*1.9+d*1.1).is_empty(): p=q
func folga(dt:float): # ombros e garras não entram na parede
	if modo!="chao" or d_pl>90.: return
	var o:=p+Vector3.UP*minf(1.75*K,2.4); var f:=Vector3(fr.x,0,fr.z).normalized()
	for k:Array in [[1.57,1.15],[-1.57,1.15],[.62,1.6],[-.62,1.6],[2.6,1.3],[-2.6,1.3]]:
		var d:=f.rotated(Vector3.UP,k[0]); var al:=float(k[1])*KR; var h:=ray(o,o+d*al); if h and h.normal.y<.5: p-=d*(al-o.distance_to(h.position))*minf(5.*dt,.5)
func nivel(dt:float)->Vector3: # inclinação do piso debaixo das patas, por três apoios
	var r:=up.cross(fr).normalized(); var P:=[]
	for d:Vector3 in [fr*1.1*K,(-fr*1.3+r*.9)*K,(-fr*1.3-r*.9)*K]:
		var o:Vector3=p+d+Vector3.UP*1.9; var h:=ray(o,o+Vector3.DOWN*3.6); P.append(h.position if h else p+d)
	var n:Vector3=(P[1]-P[0]).cross(P[2]-P[0]).normalized(); if n.y<0.: n=-n
	if n.y<.45: n=(n+Vector3.UP).normalized()
	return up.lerp(n,1.-exp(-dt*7.)).normalized()
func tr2(dt:float)->bool: # parede pela frente: larga vira caminho, estreita (tronco, poste) barra
	var f:=Vector3(fr.x,0,fr.z).normalized(); var s:=f.cross(Vector3.UP); var o:=p+Vector3.UP*(PA+.15); var L:=1.75*KR+v*.10; var h:=ray(o,o+f*L)
	if h.is_empty() or h.normal.y>.5: return false
	var n:Vector3=h.normal; n.y=0.; n=n.normalized(); if absf(p.x)>738. or absf(p.z)>738. or em_portao(p): v=move_toward(v,0.,dt*20.); return true
	var larg:=0
	for k:float in [-.6,.6]: var a:=o+s*k; var g:=ray(a,a+f*(L+.7)); if g and (g.normal as Vector3).dot(h.normal)>.7: larg+=1
	if larg>=1 and vontade()>.35 and -f.dot(n)>.40 and gesto=="":
		var c:=beira(h.position,n)
		if c==Vector3.INF: v=move_toward(v,0.,dt*22.); preso+=dt*2.; return h.position.distance_to(o)<1.65*KR # sem telhado em cima: procura outro lado
		if c.y-p.y<3.3*KR: passa(c,n,.8); return true
		sobe_c=c; modo="parede"; base_y=p.y; up=n; fr=Vector3.UP; p=h.position; v=minf(v,1.6); preso=0.; return true
	v=move_toward(v,0.,dt*22.); preso+=dt; return h.position.distance_to(o)<1.65*KR
func beira(q:Vector3,n:Vector3)->Vector3: # onde pisar no telhado logo acima deste ponto da parede, visto do céu
	for i:float in [.8,1.3,1.9,2.6,3.4]:
		var a:=q-n*i*KR; var h:=ray(a+Vector3.UP*26.,a+Vector3.UP*.4)
		if h and h.normal.y>.42 and h.position.y>q.y-.6: return h.position
	return Vector3.INF
func anda_parede(dt:float): # sobe reto até a altura do telhado escolhido; vão de janela não derruba, beiral se vence por fora
	quer_v=maxf(quer_v,1.8); var q:=p+Vector3.UP*v*dt; var a:=q+up*1.6; var h:=ray(a,a-up*2.6)
	if h and (h.normal as Vector3).dot(up)>.5 and absf((h.position-q).dot(up))<1.: q+=up*(h.position-q).dot(up)*minf(dt*8.,1.)
	p=q; var teto:=ray(p+up*.45,p+up*.45+Vector3.UP*1.9*KR); var fa:=sobe_c.y-p.y
	if fa<1.3*K or teto: passa(sobe_c,up,clampf(.85+maxf(fa,0.)*.11,.85,2.)); return
	if p.y-base_y>26. or medo>1.2: solta()
func passa(c:Vector3,n:Vector3,d:float): # vence a beirada: o corpo abre para fora, sobe e pousa em cima
	var f:=-n; var b:=xp.lerp(c,.5)+n*(.75*K+clampf((c.y-xp.y)*.18,0.,1.6)); b.y=c.y+.55*K; var nn:=ray(c+Vector3.UP,c+Vector3.DOWN*.5); var un:Vector3=nn.normal if nn else Vector3.UP; fr=(f-un*f.dot(un)).normalized(); up=un; arco={"a":xp,"b":b,"c":c,"t":0.,"d":d,"q0":xq,"q1":quer_q(),"n":un,"f":fr}; modo="arco"
func solta(): # larga a parede e cai de pé
	var n:=Vector3(up.x,0,up.z).normalized(); arco={}; fr=n; up=Vector3.UP; lanca(p+n*3.5,.05)
func desce(): # da beira do telhado: escolhe onde cair
	var f:=Vector3(fr.x,0,fr.z).normalized(); if G.world.h(p.x+f.x*5.,p.z+f.z*5.)<-.6: rumo=-f; preso=0.; livre_salto=1.; return
	for d:float in [4.,5.5,3.,7.]:
		var q:=p+f*float(d); var h:=ray(q+Vector3.UP*1.5,q+Vector3.DOWN*40.)
		if h and h.normal.y>.6 and ray(q+Vector3.UP*1.2,p+Vector3.UP*1.2).is_empty(): lanca(h.position,.28); return
	livre_salto=.8; destino=Vector3.INF
func lanca(q:Vector3,prep:float): # salto balístico até q
	var d:=q-p; var L:=Vector2(d.x,d.z).length(); var T:=clampf(L/10.5,.45,1.75); if d.y<-2.: T=maxf(T,sqrt(2.*-d.y/GRAV)*1.02)
	vel=Vector3(d.x/T,d.y/T+.5*GRAV*T,d.z/T); voo_t=-prep; modo="voo"; bateu=false; livre_salto=rng.randf_range(4.,8.); gesto=""; p=xp
	if Vector2(d.x,d.z).length()>.5: fr=Vector3(d.x,0,d.z).normalized()
	toca_clipe("saltar",.12)
func voa(dt:float,pl:Player):
	voo_t+=dt; up=up.lerp(Vector3.UP,1.-exp(-5.*dt)).normalized(); xq=xq.slerp(quer_q(),1.-exp(-7.*dt)).normalized()
	if voo_t<0.: agacha=move_toward(agacha,1.,dt*4.); return
	agacha=move_toward(agacha,0.,dt*7.); var n:=p+vel*dt; vel.y-=GRAV*dt
	var fren:=ray(p+Vector3.UP*1.3,n+Vector3.UP*1.3+Vector3(vel.x,0,vel.z).normalized()*.9)
	if fren and fren.normal.y<.5: vel.x*=.1; vel.z*=.1; n=Vector3(p.x,n.y,p.z)
	if vel.y<0.:
		var h:=ray(p+Vector3.UP*1.2,n+Vector3.DOWN*.05); var g:=G.world.h(n.x,n.z)
		if h or n.y<g:
			p=h.position if h else Vector3(n.x,g,n.z); xp=p; modo="chao"; v=minf(Vector2(vel.x,vel.z).length()*.35,2.5); amassa=clampf(-vel.y*.09,.25,1.); pausa_b=.22; base_y=p.y
			metal("queda",2.); for k in 5: G.fx.puff(p+Vector3(rng.randf_range(-1.2,1.2),.1,rng.randf_range(-1.2,1.2)),Vector3(rng.randf_range(-1.5,1.5),.7,rng.randf_range(-1.5,1.5)),Color(.42,.38,.32,.5),1.1,1.1,.1)
			var L:=pl.global_position.distance_to(p); if L<18.: pl.shake=maxf(pl.shake,.5*(1.-L/18.))
			if L<1.35*K+.3 and pl.global_position.y<p.y+1.6*K and not (pl.mv.modo=="rola" and pl.mv.t<.62) and not pl.dead: pl.hurt(30.*float(TIPOS[tipo].dano),p); joga(pl,5.)
			for k in pes: pes[k].s=-1.; pes[k].p=apoio(Transform3D(Basis(quer_q()).scaled(Vector3.ONE*K),p)*(PE0[k] as Vector3))[0]
			return
	p=n; xp=n
func joga(pl:Player,f:float): var d:=pl.global_position-p; d.y=0.; pl.velocity+=d.normalized()*f+Vector3.UP*f*.35
func empurra(pl:Player,dt:float): # o corpo dele ocupa lugar
	if pl.dead or pl.voo or K>1.5: return # do maior dá para passar por baixo
	var d:=pl.global_position-xp; var y:=d.y; d.y=0.; var L:=d.length()
	if L<1.05*K and y>-1.2 and y<2.2*K and L>.01: pl.move_and_collide(d/L*minf((1.05*K-L)*8.*dt,.12))
# ---------- escolha do caminho ----------
func vontade()->float: # disposição para subir em vez de contornar
	if perdidas>2: return -1.
	var a:=escalador*.45+clampf(preso*.35,0.,.8); if estado in ["caca","espreita"]: a+=.35+clampf((alvo.y-p.y)*.1,0.,.4)
	return a
func caminho(g:Vector3,dt:float): # olha adiante em leque e escolhe o rumo mais livre
	tr-=dt
	if modo!="chao" or tr>0.: return
	tr=.16; var d:=Vector3(g.x-p.x,0,g.z-p.z); if d.length()<.3: return
	d=d.normalized()
	if preso>1.6 and t>desvio_t+5.5: desvio_t=t; lado=-lado; desvio=d.rotated(Vector3.UP,lado*rng.randf_range(1.5,2.6)); preso=0. # emperrou: dá meia volta e tenta por outro lado
	if t<desvio_t+1.3: d=desvio
	var w:World=G.world; var L:=3.2+v*.9; var alto:=p.y-w.h(p.x,p.z)>1.8; var melhor:=1e9; var esc:=d; var ss:=[0.,.35,-.35,.75,-.75,1.2,-1.2,1.75,-1.75,2.5,-2.5]
	for a:float in ss:
		var f:=d.rotated(Vector3.UP,a); var c:=absf(a)*.75-signf(a)*lado*.12*float(a!=0.)+absf(fr.signed_angle_to(f,Vector3.UP))*.12; var u:=p+f*L; var hu:=w.h(clampf(u.x,-766.,766.),clampf(u.z,-766.,766.)); var s:=f.cross(Vector3.UP)*.75*KR
		for o:Monstro in G.bando.todos: if o!=self and not o.morto: c+=.9*clampf(1.6-u.distance_to(o.p)/(2.4*(K+o.K)),0.,1.)
		if c>=melhor: continue
		if em_portao(u): hu=p.y
		if hu<-.9: c+=4.
		elif hu<-.2: c+=.8
		if absf(u.x)>744. or absf(u.z)>744.: c+=0. if em_portao(u) else 5.
		var y1:=p.y if alto else maxf(hu,p.y-L); var o:=p+Vector3.UP*(PA+.15); var fr_:=1.; var larga:=0
		for k:Vector3 in [Vector3.ZERO,s,-s]:
			var h:=ray(o+k,Vector3(u.x,y1+PA+.15,u.z)+k)
			if h and h.normal.y<.5: larga+=1; fr_=minf(fr_,(h.position-o-k).length()/L)
		if larga>0: c+=(2.6-fr_*1.4)*(1. if larga<3 else lerpf(1.,.12,clampf(vontade(),0.,1.)))
		if c<melhor: melhor=c; esc=f; if a!=0.: tr=.24
	var ag:=d.signed_angle_to(esc,Vector3.UP); if absf(ag)>.3: lado=signf(ag)
	rumo=esc
func vai(g:Vector3,vv:float,dt:float)->float: # devolve a distância que falta no plano
	quer_v=vv; caminho(g,dt); return Vector2(g.x-p.x,g.z-p.z).length()
# ---------- sentidos ----------
func ouve(q:Vector3,r:float,quem:=""): # vibração: perto é certeira, longe é só uma direção
	if morto: return
	var tiro:=r>=100. and quem==""; var R:=r*(3.4 if tiro else 2.1 if quem=="" else 1.); var ven:Vector3=G.bando.vento; var d:=q-p; var L:=d.length(); R*=1.+.25*(-d.normalized()).dot(ven)
	if L>R: return
	var i:=1.-L/R; var er:=L*.16*(1.2-i); var a:=q+Vector3(rng.randf_range(-er,er),0,rng.randf_range(-er,er))
	if quem=="": # gente
		if i*.95>=certeza*.6: alvo=a if L>12. else q; certeza=maxf(certeza,clampf(.22+i*.75,0.,.95)); alvo_t=0.
		tedio=0.; ouvidos+=1
		if tiro and L<60.: medo+=(1.-coragem)*.35*i; raiva+=.12*i
	elif certeza<.4: alvo=a; certeza=maxf(certeza,.36*i+.1); alvo_t=0. # outro bicho chamou
func sente(pl:Player):
	var c:=cabeca(); var q:=peito(pl); var L:=c.distance_to(q); var vp:=Vector2(pl.velocity.x,pl.velocity.z).length(); pista=Vector3.INF; pista_f=0.
	if pl.voo: return
	if horda and d_pl>14.: alvo=pl.global_position; certeza=maxf(certeza,.9); alvo_t=0.; cansaco=minf(cansaco,.35)
	var parado_:=clampf(vp/1.5,0.,1.); var R:=lerpf(lerpf(17.,9.5,pl.cro),5.,pl.bt)+13.*parado_ # estalo: quem fica quieto e baixo some
	if L<R and (L<4. or fr.dot((q-c).normalized())>-.25) and ray(c,q).is_empty(): alvo=pl.global_position; certeza=minf(certeza+.45+.4*float(L<9.),1.); alvo_t=0.; if certeza>.9: notas["achou"]=t
	elif L<3.6*K: alvo=pl.global_position; certeza=maxf(certeza,.8); alvo_t=0.
	var b:Bando=G.bando; var ar:=(p-pl.global_position).normalized().dot(b.vento); var al:=lerpf(20.,170.,smoothstep(.35,.9,ar))*(.5 if b.dentro else 1.) # cheiro no ar, a favor do vento
	if d_pl<al:
		var f:=1.-d_pl/al; var dir:=(pl.global_position-p).rotated(Vector3.UP,rng.randf_range(-.6,.6)*(1.-f)); pista=p+dir.normalized()*minf(24.,d_pl); pista_f=.25+f*.45
	var mel:=-1.; for k in range(b.rastro.size()-1,-1,-1): # rastro no chão: acha o ponto mais fresco ao alcance do focinho
		var r:Array=b.rastro[k]; var dd:=(r[0] as Vector3).distance_to(p)
		if dd<9. and r[1]>mel: mel=r[1]; var fo:=clampf(1.-(b.t-float(r[1]))/320.,0.,1.); if fo*.8>pista_f: pista_f=fo*.8; var nx:Array=b.rastro[mini(k+2,b.rastro.size()-1)]; pista=nx[0] if dd<4. else r[0]
		if mel>=0. and b.rastro.size()-k>400: break
# ---------- vontades ----------
func mente(dt:float,pl:Player):
	abalo=maxf(abalo-dt*.45,0.)
	if tonto>0.: atordoado(dt,pl); return
	est_t+=dt; alvo_t+=dt; ts-=dt; td-=dt; tc-=dt; sai_t-=dt; var noite:float=G.world.muro.noite()
	certeza*=exp(-dt/(18. if estado=="caca" else 26.)); medo=maxf(medo-dt*.055*(.5+coragem),0.); raiva=maxf(raiva-dt*.02,0.); tedio=minf(tedio+dt*.02,1.); fome=minf(fome+dt*.0009,1.); sangrando(dt)
	cansaco=clampf(cansaco+dt*(.028 if v>4.5 else -.03 if v<2. else .0),0.,1.); medo=minf(medo,1.5); raiva=minf(raiva,1.2)
	if ts<=0.: ts=.25 if d_pl<120. else .8; sente(pl)
	if modo=="chao" and G.world.indoor(p) and ray(p+Vector3.UP*2.2,p+Vector3.UP*9.): presa_t+=dt
	else: presa_t=0.
	if presa_t>12. and d_pl>22.: solta_se() # entalou dentro de uma casa e ninguém por perto: sai para o quintal
	if td<=0.: td=rng.randf_range(.35,.6); decide(pl,noite)
	age(dt,pl)
	if tc<=0. and not boca.playing and gesto=="": # voz: quanto mais perto da presa, mais estala; calmo, só respira
		tc=rng.randf_range(1.2,2.6) if certeza>.3 and estado!="espreita" else rng.randf_range(4.,11.)
		if estado=="fareja" or estado=="rastro": som("fareja",2,-7.)
		elif estado=="espreita": som("rosna",3,-9. if rng.randf()<.35 else -26.)
		elif certeza>.25 or rng.randf()<.45: som("clique",3,-4.)
		else: som("rosna",3,-5.)
func decide(pl:Player,noite:float):
	var mu:Muro=G.world.muro; var fechado:=mu.aberto<.12
	if mu.alvo<.5 and mu.aberto<.3 and not horda and atras_da_porta(): fim=true; return # o portão fechou com ele do lado de fora
	if estado=="esconde" and est_t<esc_t and d_pl>6.*KR: return
	var pap:int=G.bando.papel(self)
	if pap>0:
		var qe:="cerca" if pap==1 else "caca"
		if estado!=qe: muda(qe,pl)
		return
	if estado in ["caca","foge"] and est_t<2.6 and certeza>.4 and not pl.dead: return # decidiu atacar ou fugir: vai até o fim do impulso, não fica no meio-termo levando tiro
	var L:=p.distance_to(alvo); var N:={}; var j:Callable=func(a:float)->float: return a+rng.randf_range(-.05,.05)
	N["ronda"]=j.call(.24+tedio*.2+.5*float(noite>.3 and em_portao(p))); N["fareja"]=j.call(.40-tedio*.5+.12*float(est_t<2.5 and estado=="fareja"))
	N["foge"]=j.call(medo*(1.35-coragem*.7)+(1.-hp/VIDA)*(.75-coragem*.4)-raiva*.25)
	var hr:float=G.bando.get_parent().hour; var bote_:=certeza>.55 and L<27.
	if not fechado and hr<12.: N["volta"]=j.call(smoothstep(2.5+juizo,3.5+juizo,hr)*.95) # pressente o amanhecer; os teimosos deixam para a última hora
	if fechado and noite<.6: N["toca"]=j.call(.45 if bote_ else (1.-noite)*1.2) # ficou preso: passa o dia no escuro da mata
	if not pl.dead:
		N["caca"]=j.call(certeza*(.32+.6*fome+.4*raiva)*lerpf(1.,.55,cansaco)-frust*.5-medo*.25-(0. if bote_ else (1.-noite)*.5)+.12*float(L<9.)*certeza)
		N["espreita"]=j.call(certeza*(.35+.45*paciencia)*(.55+.45*smoothstep(6.,16.,L))-raiva*.4+frust*.25-.015*(est_t if estado=="espreita" else 0.)*(1.2-paciencia))
		N["investiga"]=j.call(.34+certeza*.35 if certeza>.12 and certeza<.62 else 0.)
		N["rastro"]=j.call(pista_f*(.5+.35*fome)+.06 if pista!=Vector3.INF and certeza<.75 else 0.)
	elif alvo_t<240. and d_pl<60.: N["come"]=j.call(fome*1.1)
	if horda: N.erase("toca"); N.erase("volta"); if N.has("caca"): N.caca+=(1.-noite)*.5+.3
	if N.has(estado): N[estado]+=.11
	var m:=estado; var mv:=-9.
	for k in N: if N[k]>mv: mv=N[k]; m=k
	notas["n"]=N; if G.args.has("auto") and m!=estado: print("DEC ",estado,">",m," medo %.2f raiva %.2f cert %.2f"%[medo,raiva,certeza])
	if m!=estado: muda(m,pl)
func muda(m:String,_pl:Player):
	var de:=estado; estado=m; est_t=0.; preso=0.; destino=Vector3.INF; sai_t=0.; esc_p=Vector3.INF
	if m=="caca" and de!="espreita" and modo=="chao" and p.distance_to(alvo)>9. and certeza>.7 and rng.randf()<.3+raiva*.5: grita()
	elif m=="caca": som("rugido",2,-2.,1.12)
	if m=="espreita": giro=[-1.,1.][rng.randi()%2]
func grita():
	if gesto!="" or t-float(notas.get("grito",-99.))<22.: return
	notas["grito"]=t; faz("grito"); G.bando.chama(self,p)
func faz(g:String): ant_g=Vector3.INF; golpes_dados+=int(g in ["bote","ferroada"]); gesto=g; gt=0.; bateu=false; toca_clipe(g,.16)
func age(dt:float,pl:Player):
	var L:=p.distance_to(alvo); fareja=move_toward(fareja,1. if estado in ["fareja","rastro"] or (estado=="come" and d_pl<4.) else 0.,dt*1.5); quer_v=0.
	if gesto not in ["","dano"]: golpe(pl); return
	match estado:
		"ronda":
			if destino==Vector3.INF: destino=novo_lugar()
			var fl:=vai(destino,(3.6 if cansaco<.7 else 1.5) if destino.distance_to(p)>38. else rng.randf_range(1.1,1.3),dt)
			if fl<4. or preso>7. or est_t>240.: visto_lugar[Vector2i(roundi(destino.x/24.),roundi(destino.z/24.))]=t; destino=Vector3.INF; tedio=0.; estado="fareja"; est_t=0.; preso=0.; if rng.randf()<.16 and (p.y>G.world.h(p.x,p.z)+3. or rng.randf()<.3): grita()
		"fareja": # para, baixa a cabeça, dá uns passos curtos
			if sai_t<=0.: sai_t=rng.randf_range(1.5,4.); destino=p+Vector3(rng.randf_range(-5,5),0,rng.randf_range(-5,5)) if rng.randf()<.55 else Vector3.INF
			if destino!=Vector3.INF: vai(destino,.8,dt)
		"rastro":
			if pista!=Vector3.INF: vai(pista,lerpf(1.5,3.6,clampf(pista_f*1.3,0.,1.)),dt)
		"investiga":
			if vai(alvo,3.4 if L>30. else 1.5,dt)<3.5: certeza*=.5; estado="fareja"; est_t=0.; destino=Vector3.INF
		"espreita": # vai de tronco em tronco em volta da presa, sempre com a árvore no meio; sem mata por perto, ronda
			var raio:=lerpf(12.,21.,paciencia)*KR
			if sai_t<=0.: sai_t=rng.randf_range(4.,8.); esc_p=G.bando.cobre(alvo,raio*.75,raio*1.7,p,giro,KR); if rng.randf()<.2: giro=-giro
			if esc_p!=Vector3.INF:
				if vai(esc_p,3.6,dt)<1.6*KR: quer_v=0.; rumo=alvo-p
			else:
				var d:=p-alvo; d.y=0.; if d.length()<.5: d=fr
				var a:=d.normalized().rotated(Vector3.UP,giro*.5)*raio; vai(alvo+a,2.2 if absf(d.length()-raio)<6. else 3.4,dt)
			if est_t>6.: raiva+=dt*.02*(1.3-paciencia)
		"cerca": cerca(dt,pl)
		"esconde": # saltou para longe depois de atordoado: some atrás de um tronco, muda de lado e volta por outro ângulo
			if sai_t<=0.: sai_t=esc_t*.5; esc_p=G.bando.cobre(pl.global_position,20.,46.,p,giro,KR)
			if esc_p!=Vector3.INF:
				if vai(esc_p,6.4,dt)<1.6*KR: quer_v=0.; rumo=pl.global_position-p
			else: var d:=p-pl.global_position; d.y=0.; if d.length()<34.: vai(p+d.normalized()*12.,6.,dt)
			if est_t>=esc_t: alvo=pl.global_position if d_pl<70. else alvo; certeza=maxf(certeza,.7); alvo_t=0.; muda("espreita" if rng.randf()<.35+paciencia*.4 else "caca",pl)
		"toca": # de dia, preso na clareira: quieto onde a mata é mais fechada
			if esc_p==Vector3.INF or sai_t<=0.: sai_t=rng.randf_range(60.,140.); esc_p=G.bando.toca(p,pl.global_position)
			if esc_p!=Vector3.INF and vai(esc_p,(5. if d_pl<90. else 2.6),dt)<3.*KR: quer_v=0.; cansaco=maxf(cansaco-dt*.02,0.)
		"caca": persegue(dt,pl,L)
		"foge":
			var d:=p-alvo; d.y=0.; if d.length()<1.: d=-fr
			if vai(p+d.normalized()*30.,6.2,dt)<1. or est_t>14.: medo*=.4
			if d_pl>90.: medo=maxf(medo-dt*.2,0.)
		"volta": volta(dt,pl)
		"come":
			alvo=pl.global_position
			if d_pl>2.3: vai(alvo,1.4,dt)
			else: rumo=alvo-p; fome=maxf(fome-dt*.04,0.); if sai_t<=0.: sai_t=rng.randf_range(2.,4.); faz("bote")
	if preso>3.5 and modo=="chao" and livre_salto<=0. and quer_v>1. and rng.randf()<dt: salta_livre()
func cerca(dt:float,pl:Player): # outro está atacando: contorna pelo próprio arco até as costas da presa, rosna, salta de lado
	var o:=pl.global_position; alvo=o; certeza=maxf(certeza,.6); alvo_t=0.; lat_t-=dt; var d:=p-o; d.y=0.; var L:=d.length(); if L<.5: d=fr; L=1.
	var R:=(11.+3.*coragem+anel*7.)*KR+(8. if hp<VIDA*.3 else 0.); var a:=atan2(d.x,d.z); var fal:=wrapf(posto_a-a,-PI,PI); var fre:=fr.dot(-d.normalized())
	if modo=="chao" and absf(o.y-p.y)<1.9 and L<3.6*K and fre>.6 and gesto=="": faz("bote" if L<2.35*K or not tem_ferrao else "ferroada"); return # a presa encostou: se defende
	var na:=a+clampf(fal,-.55,.55)*(1. if L<R*2.2 else .35); var g:=o+Vector3(sin(na),0,cos(na))*R; var falta:=vai(g,5.2 if L>R*1.7 or L<R*.6 else 3.2 if absf(fal)>.35 else 1.6,dt)
	if falta<2.*KR and absf(fal)<.3: quer_v=0.; rumo=-d
	if lat_t<=0. and modo=="chao" and gesto=="" and L<R*1.8:
		lat_t=rng.randf_range(3.,7.); som("rosna",3,1.)
		if livre_salto<=0. and G.bando.pode_pular(self): # salto para o lado, sempre pelo arco e nunca por cima da presa
			var s:float=signf(fal) if absf(fal)>.2 else [-1.,1.][rng.randi()%2]; var aa:float=a+s*clampf(6.*KR/maxf(L,4.),.2,.7); var c:=o+Vector3(sin(aa),0,cos(aa))*maxf(L,R*.85); c.y=G.world.floor_y(Vector3(c.x,G.world.h(clampf(c.x,-745,745),clampf(c.z,-745,745)),c.z))
			if absf(c.x)<738. and absf(c.z)<738. and absf(c.y-p.y)<2.5 and livre_ate(c): G.bando.ult_pulo=G.bando.t; lanca(c,.2)
func livre_ate(c:Vector3)->bool: # nada no caminho e nenhum outro bicho onde vai cair
	var u:=Vector3.UP*1.9*KR
	if ray(p+u,c+u): return false
	for q:Monstro in G.bando.todos: if q!=self and Vector2(q.p.x-c.x,q.p.z-c.z).length()<1.7*(K+q.K): return false
	return true
func persegue(dt:float,pl:Player,L:float):
	var q:=peito(pl); var c:=centro(); var plano:=Vector2(pl.global_position.x-p.x,pl.global_position.z-p.z).length(); var dy:=pl.global_position.y-p.y; var sabe:=certeza>.55 and alvo_t<1.6; var via:=sabe and ray(c,q).is_empty(); var fre:=fr.dot(Vector3(pl.global_position.x-p.x,0,pl.global_position.z-p.z).normalized())
	if folga_t>0.: # acabou de atacar: recua encarando, é a hora de atirar nele
		folga_t-=dt; rumo=pl.global_position-p; quer_v=0.; if modo=="chao" and plano<4.2*K: v=move_toward(v,-1.5*KR,dt*9.)
		return
	if modo=="chao" and via and not pl.dead and absf(dy)<1.9:
		if plano<2.35*K and fre>.55: faz("bote"); return
		if tem_ferrao and plano<4.1*K and plano>2.*K and fre>.72: faz("ferroada"); return
		if plano>6.*KR and plano<13.*KR and fre>.93 and livre_salto<=0. and v>2.5 and perdidas<3 and G.bando.pode_pular(self) and rng.randf()<dt*(1.2+raiva*2.): var s:=pl.global_position+Vector3(pl.velocity.x,0,pl.velocity.z)*.55; s-=(s-p).normalized()*1.7*K; G.bando.ult_pulo=G.bando.t; golpes_dados+=1; lanca(Vector3(s.x,G.world.floor_y(s),s.z),.30); som("rugido",2,0.,1.15); return
	if modo=="chao" and via and dy<-2. and plano<12. and livre_salto<=0. and rng.randf()<dt*(.5+raiva): var s:=pl.global_position-(pl.global_position-p).normalized()*1.4; lanca(Vector3(s.x,G.world.floor_y(s),s.z),.34); som("rugido",2,1.); return
	var fl:=vai(alvo,lerpf(6.9,4.6,cansaco) if L>4. else 2.6,dt)
	if fl<2.6 and not via: # está aí dentro e não alcança: insiste, arranha, perde a paciência
		quer_v=0.; frust=minf(frust+dt*.09,1.2)
		if sai_t<=0.: sai_t=rng.randf_range(2.5,5.); rumo=alvo-p+Vector3(rng.randf_range(-2,2),0,rng.randf_range(-2,2)); if rng.randf()<.4: faz("bote")
		if alvo_t>4.: certeza*=.6
	else: frust=maxf(frust-dt*.03,0.)
func corpo_pl(pl:Player)->Array: # o alvo é o corpo de verdade: do pé à cabeça, na postura em que está; rolando vira uma bola baixa
	var o:=pl.global_position; var h:=lerpf(lerpf(1.72,1.15,pl.cro),.45,pl.bt); if pl.mv.modo=="rola": h=.75
	return [o+Vector3.UP*.25,o+Vector3.UP*maxf(h-.2,.3)]
func toca_pl(pl:Player,a:Vector3,b:Vector3,r:float)->bool: # varre o caminho do dente (ou do ferrão) entre dois quadros contra o corpo
	if pl.mv.modo=="rola" and pl.mv.t<.62: return false # no miolo do rolamento o golpe passa por cima
	var c:=corpo_pl(pl); var q:=Geometry3D.get_closest_points_between_segments(a,b,c[0],c[1]); return q[0].distance_to(q[1])<r+.26 and ray(centro(),q[1]).is_empty()
func dentes()->Vector3: return sk.global_transform*(sk.get_bone_global_pose(osso.cabeca)*Vector3(0,-.06,.48))
var ant_g:=Vector3.INF
func golpe(pl:Player): # só acerta se o dente ou a ponta do ferrão passar no corpo; a janela é curta e a mira já travou antes dela
	if bateu or pl.dead: if gesto!="grito": return
	if gesto=="ferroada":
		var a:=ponta()
		if gt>1.02 and gt<1.32 and ant_g!=Vector3.INF and toca_pl(pl,ant_g,a,.24*KR): acerta(pl,40.,6.); var q:=peito(pl); G.fx.blood(q,(p-q).normalized())
		ant_g=a
	elif gesto=="bote":
		var a:=dentes()
		if gt>.76 and gt<.98 and ant_g!=Vector3.INF and toca_pl(pl,ant_g,a,.36*KR): acerta(pl,36. if petalas>1 else 18.,4.); var q:=peito(pl); G.fx.blood(q,(p-q).normalized()); babasang=40.
		ant_g=a
	elif gesto=="grito" and not bateu and gt>.85: bateu=true; som("rugido",2,6.,.88); cospe(24); if d_pl<30.: pl.shake=maxf(pl.shake,.45*(1.-d_pl/30.))
	if gesto=="ferroada" and gt>.9 and not notas.get("zuniu",false): notas["zuniu"]=true; som("golpe",1,2.)
	if gesto!="ferroada": notas["zuniu"]=false
func acerta(pl:Player,d:float,f:float): bateu=true; pl.hurt(d*float(TIPOS[tipo].dano),p); joga(pl,f*KR); pl.bleed=minf(pl.bleed+1.,2.5); som("crava" if gesto=="ferroada" else "morde",1,3.); fome=maxf(fome-.05,0.); raiva=maxf(raiva-.15,0.); G.bando.golpes+=1
func ferido(d:float,at:Vector3,dir:Vector3):
	var A:=acha(at,dir)
	if A.is_empty(): return
	var n:String=A[0]; var w:Vector3=A[2]; if G.args.has("auto"): print("TIRO ",n," %.0f hp %.0f"%[d,hp])
	var cab:=n.begins_with("cab") or n.begins_with("pet") or n.begins_with("presa") or n.begins_with("palpo"); var tronco:=n in ["torax","pescoco","quadril"] or n.begins_with("abdome"); var fo:=d/100.
	abre(A[1],lerpf(.075,.135,clampf(d/120.,0.,1.))/KR*(1. if tronco or cab else .72)); fura(n,A[1],dir,fo)
	G.fx.gore.sangra(w,dir,fo*1.35,3+int(d/22.)); G.fx.som("fer_bala_%d"%(1+rng.randi()%4),w,3.,9.)
	var l:=Basis(xq).inverse()*dir; var im:=Vector2(l.z,-l.x)*(2.2+3.4*fo); if n.begins_with("cauda") or n=="ferrao" or n.begins_with("abdome"): trtv+=im*1.5
	else: trfv+=im*(1.5 if cab else 1.)
	if morto: morto_t=minf(morto_t,4.2)
	var c:=corte_de(n)
	if c: # parte que aguenta tanto e se solta
		pdano[c[0]]=float(pdano.get(c[0],0.))+d
		if float(pdano[c[0]])>=float(c[2])*VIDA/1500.*(.55 if morto else 1.): pdano[c[0]]=0.; corta(c[1],dir)
	if morto: return
	if tonto>0.: d*=1.25
	var fr_:=fraco(n,A[1]); if fr_!="": d*=1.35; G.hud.mark(); G.fx.gore.nevoa(w,dir,1.3)
	if tonto<=0. and t-float(notas.get("tonto",-99.))>11.: # cada atordoada deixa o bicho mais calejado para a próxima
		abalo+=d/62.*(1.4 if cab else 1. if tronco else .6)*(2.6 if fr_!="" else 1.)
		if fr_=="garganta": fraco_n=(fraco_n if t-fraco_t<1.6 else 0)+maxi(1,roundi(d/75.)); fraco_t=t # boca aberta no bote: tiro certeiro corta o golpe
		if abalo>=float(TIPOS[tipo].tiros)*(1.+.3*vezes_tonto) or (fr_=="garganta" and fraco_n>=[2,3,4][tipo]): atordoa()
	hp-=d*(1.8 if cab else 1. if tronco else .4); sang=minf(sang+fo*1.2,14.); var i:=d/130.; medo+=i*.15*(1.25-coragem); raiva+=i*.22*(.5+coragem); certeza=maxf(certeza,.7); alvo=at-dir*minf(d_pl,40.); alvo.y=G.world.h(clampf(alvo.x,-766,766),clampf(alvo.z,-766,766)); alvo_t=0.; frust=0.; td=minf(td,.15)
	if t-float(notas.get("gemeu",-9.))>.45: notas["gemeu"]=t; som("dor",2,2.)
	if hp<=0.:
		if cab and d>=60.: estoura(dir)
		morre(); return
	if modo=="parede" and rng.randf()<i*.7: solta()
	elif tonto<=0. and modo=="chao" and gesto not in ["ferroada","bote"] and t-float(notas.get("dano",-9.))>4.5 and rng.randf()<(.35+i*.3)*(1.-raiva*.6): notas["dano"]=t; faz("dano")
# ---------- carne ----------
static func com_repouso(m:Mesh)->Mesh: # guarda em cada vértice onde ele fica no corpo parado: é o endereço das feridas
	if mfer.has(m): return mfer[m]
	var a:=m.surface_get_arrays(0); var P:PackedVector3Array=a[Mesh.ARRAY_VERTEX]; var c:=PackedFloat32Array(); c.resize(P.size()*3)
	for i in P.size(): var q:=P[i]; c[i*3]=q.x; c[i*3+1]=q.y; c[i*3+2]=q.z
	a[Mesh.ARRAY_CUSTOM0]=c; var r:=ArrayMesh.new(); r.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],{},Mesh.ARRAY_CUSTOM_RGB_FLOAT<<Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); mfer[m]=r; return r
func carrega_pontos():
	if PT: return
	var j:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://w/ferrao_pts.json")); var P:=PackedVector3Array(); var O:=PackedInt32Array(); var q:Array=j.p; var M:=[]
	for n in j.osso: M.append(osso[n])
	for i in j.o.size(): P.append(Vector3(q[i*3],q[i*3+1],q[i*3+2])); O.append(M[int(j.o[i])])
	PT={"p":P,"o":O,"raio":j.raio}
func acha(at:Vector3,dir:Vector3)->Array: # onde a bala entrou: [osso, ponto no corpo parado, ponto no mundo]
	var P:PackedVector3Array=PT.p; var O:PackedInt32Array=PT.o; var X:Array[Transform3D]=[]; var S:=sk.global_transform; var ok:=PackedByteArray(); var a:=at-dir*.8*K
	for i in sk.get_bone_count(): X.append(S*sk.get_bone_global_pose(i)*Transform3D(Basis(),-sk.get_bone_global_rest(i).origin)); ok.append(0 if fora.has(i) else 1)
	var mel:=1e9; var k:=-1; var mp:=1e9; var kp:=-1; var wk:=Vector3.ZERO; var wp_:=Vector3.ZERO
	for i in P.size():
		var b:=O[i]; if ok[b]==0: continue
		var w:=X[b]*P[i]; var e:=w-a; var u:=e.dot(dir); if u<0.: continue
		var pd:=e.length_squared()-u*u
		if pd<.0081*K*K and u<mel: mel=u; k=i; wk=w
		if pd<mp: mp=pd; kp=i; wp_=w
	if k<0: k=kp; wk=wp_; if mp>.05*K*K: return []
	return [String(sk.get_bone_name(O[k])),P[k],wk]
func abre(q:Vector3,r:float): # cratera: tiro repetido no mesmo lugar cava mais fundo
	for i in mini(nf,24): if Vector3(fer[i].x,fer[i].y,fer[i].z).distance_to(q)<fer[i].w*.6: fer[i].w=minf(fer[i].w*1.22,.26); mat.set_shader_parameter("fer",fer); return
	fer[nf%24]=Vector4(q.x,q.y,q.z,r); nf+=1; mat.set_shader_parameter("fer",fer); mat.set_shader_parameter("nfer",mini(nf,24))
	if fet.is_empty(): fet.resize(24)
	fet[(nf-1)%24]=t; mat.set_shader_parameter("fet",fet)
func fura(n:String,q:Vector3,dir:Vector3,fo:float): # o buraco da bala vira torneira: esguicha no ritmo do coração, depois escorre e pinga
	var b:int=osso[n]; var B:=(sk.global_transform.basis*sk.get_bone_global_pose(b).basis).orthonormalized()
	jorros.append({"b":b,"q":q-(R0[n] as Vector3),"d":(B.transposed()*(-dir+Vector3.UP*.25)).normalized(),"t":0.,"dura":rng.randf_range(7.,12.)*(.7+.3*fo),"f":clampf(fo,.6,1.6),"g":rng.randf()*.1,"w":rng.randf()*TAU})
	if jorros.size()>9: jorros.pop_front()
func jorra(dt:float):
	if d_pl>60. or jorros.is_empty(): return
	var S:=sk.global_transform; var piso:=p.y-.04; var frio:=clampf(1.-maxf(morto_t-1.5,0.)/6.,0.,1.) # morto, a pressão acaba
	for j:Dictionary in jorros:
		if fora.has(j.b): continue
		j.t+=dt; j.g-=dt; if j.g>0. or j.t>45.: continue
		var X:=S*sk.get_bone_global_pose(j.b); var o:Vector3=X*(j.q as Vector3); var d:Vector3=X.basis.orthonormalized()*(j.d as Vector3); var pu:=pow(maxf(sin(t*6.8+float(j.w)),0.),.7)*clampf(1.-float(j.t)/float(j.dura),0.,1.)*float(j.f)*frio
		if pu>.12: j.g=.030; for i in 8: G.fx.gore.gota(o+d*(1.2+4.6*pu)*rng.randf()*maxf(dt,.03),d*(1.2+4.6*pu)*rng.randf_range(.82,1.08)+Vector3(randfn(0,.26),.35+randfn(0,.2),randfn(0,.26)),.009+.026*rng.randf()*rng.randf(),1.6,Color(.23,.007,.005,.97),piso)
		else: j.g=rng.randf_range(.10,.32)+float(j.t)*.02; G.fx.gore.gota(o,Vector3(randfn(0,.08),-.3,randfn(0,.08)),rng.randf_range(.031,.044),1.6,Color(.18,.006,.004,.97),piso)
	tpg-=dt # o que escorreu junta na barriga e pinga
	if sang>.8 and tpg<=0. and not morto: tpg=.55/clampf(sang,1.,9.); var j:Dictionary=jorros[rng.randi()%jorros.size()]; if not fora.has(j.b): var o:Vector3=S*sk.get_bone_global_pose(j.b)*(j.q as Vector3); o.y=minf(o.y,p.y+rng.randf_range(.85,1.25)*K); G.fx.gore.gota(o+Vector3(randfn(0,.12),0,randfn(0,.12)),Vector3(0,-.4,0),rng.randf_range(.031,.046),1.4,Color(.18,.006,.004,.97),piso)
func corte_de(n:String)->Array: # [quem soma o dano, onde parte, quanto aguenta]
	var s:=n.split("_")
	if n.length()>1 and n[0]=="p" and n[1] in ["1","2","3"]: return ["%s_%s"%[s[0],s[2]],"%s_%d_%s"%[s[0],clampi(int(s[1]),2,3),s[2]],125.]
	match s[0]:
		"cauda": return ["cauda",n if int(s[1])>2 else "cauda_03",200.]
		"ferrao": return ["ferrao","ferrao",125.]
		"petala": return ["petala_"+s[1],"petala_"+s[1],125. if s[1]=="1" else 64.]
		"presa": return [n,"presa_"+s[-1],60.]
		"palpo": return ["palpo_"+s[2],"palpo_%d_%s"%[maxi(int(s[1]),2),s[2]],60.]
		"braco": return ["braco_"+s[2],"braco_%d_%s"%[maxi(int(s[1]),2),s[2]],60.]
	if s[0] in ["cabeca","pescoco"]: # tiro no meio da cabeça estoura uma pétala; no peito, leva um braço
		for i in [2,3,1]:
			if osso.has("petala_%d"%i) and not fora.has(int(osso["petala_%d"%i])): return ["cabeca","petala_%d"%i,190.]
	elif s[0] in ["torax","quadril"]:
		for l in ["l","r"]:
			if osso.has("braco_2_"+l) and not fora.has(int(osso["braco_2_"+l])): return ["torax","braco_2_"+l,200.]
	return []
func filhos(b:int)->Array:
	var r:=[b]; for c in sk.get_bone_children(b): r.append_array(filhos(c))
	return r
func corta(n:String,dir:Vector3):
	var b:int=osso.get(n,-1); if G.args.has("auto"): print("CORTA ",n," ",b," ",fora.has(b))
	if b<0 or fora.has(b): return
	var L:=[]; var S:=sk.global_transform; var at:=S*sk.get_bone_global_pose(b).origin
	for i in filhos(b):
		if fora.has(i): continue
		var nn:=String(sk.get_bone_name(i)); L.append([nn,S*sk.get_bone_global_pose(i),mat]); fora[i]=true
		if cortes.has(nn): cortes[nn].o.queue_free(); cortes.erase(nn)
	for q in partes: if fora.has(q.osso): q.collision_layer=0
	var r:float=float(PT.raio.get(n,.06))*1.05; G.fx.gore.pedaco(L,dir*randf_range(2.,4.2)+Vector3(randfn(0,.8),randf_range(1.6,3.4),randfn(0,.8)),Vector3(randfn(0,6),randfn(0,6),randfn(0,6)),r*K)
	sk.set_bone_pose_scale(b,Vector3.ONE*.001); var pi_:=sk.get_bone_parent(b); var z:Vector3=((R0[n] as Vector3)-(R0[String(sk.get_bone_name(pi_))] as Vector3)).normalized()
	var o:=MeshInstance3D.new(); o.mesh=G.fx.gore.malhas.get("toco_%d"%(1+rng.randi()%3)); o.material_override=G.fx.gore.carne; o.cast_shadow=0; o.physics_interpolation_mode=PHYSICS_INTERPOLATION_MODE_OFF; sk.add_child(o); cortes[n]={"o":o,"p":pi_,"T":Transform3D(Gore.eixo(z)*r,(R0[n] as Vector3)-sk.get_bone_global_rest(pi_).origin),"t":0.,"z":z,"g":0.}
	abre(R0[n],maxf(r*1.6,.10)); G.fx.gore.nevoa(at,dir,1.5); G.fx.gore.jato(at,(dir+Vector3.UP*.6).normalized(),34,6.,.55,.026); for i in 7: G.fx.gore.naco(at,(dir+Vector3(randfn(0,.7),randf(),randfn(0,.7)))*randf_range(1.5,4.),randf_range(.03,.075))
	G.fx.gore.chao(at+dir*.6,1.5,randi()%3,dir); G.fx.som("fer_arranca_%d"%(1+rng.randi()%3),at,7.,12.); sang=minf(sang+5.,16.)
	if n[0]=="p" and n[1] in ["1","2","3"]:
		var k:=n.left(2)+"_"+n.right(1)
		if not fora.has(k): fora[k]=true; perdidas+=1
		if modo=="parede" or modo=="arco": modo="parede"; solta()
		if gesto=="" and not morto and modo=="chao": amassa=.8; pausa_b=.5
	elif n=="ferrao" or n.begins_with("cauda"): tem_ferrao=false; if gesto=="ferroada": gesto=""
	elif n.begins_with("petala"): petalas-=1
	if not morto: medo+=.35*(1.2-coragem); raiva+=.30; if gesto not in ["ferroada","bote"] and modo=="chao" and t-float(notas.get("dano",-9.))>1.6: notas["dano"]=t; faz("dano")
func estoura(dir:Vector3): # tiro fatal na cabeça
	for n in ["petala_1","petala_2","petala_3","presa_l","presa_r","palpo_2_l","palpo_2_r"]: if rng.randf()<.8: corta(n,(dir+Vector3(randfn(0,.8),randf()*.9,randfn(0,.8))).normalized())
	var c:=cabeca(); for i in 14: G.fx.gore.naco(c,(dir+Vector3(randfn(0,.9),randf()*1.4,randfn(0,.9)))*randf_range(2.,5.5),randf_range(.03,.085))
	abre(R0.cabeca+Vector3(0,.02,.12),.26); G.fx.gore.nevoa(c,dir,2.2); G.fx.gore.jato(c,dir,40,8.,.7,.03)
func manca()->float: return [1.,.80,.58,.38,.24,.15,.09][perdidas]*(.7 if hp<VIDA*.22 else 1.)
func sangrando(dt:float): # sangue perdido enfraquece e deixa trilha
	if sang>.05: hp-=sang*dt; sang*=exp(-dt*.075)
	else: hp=minf(hp+dt*1.5,VIDA)
	if (sang>.4 or hp<VIDA*.45) and p.distance_to(ult_m)>(.60 if sang>5. else 1.15) and d_pl<150. and modo in ["chao","parede"]:
		ult_m=p; if modo=="parede": G.fx.gore.mancha(p,up,rng.randf_range(.5,.9),[0,2,6][rng.randi()%3],Vector3.UP)
		else: G.fx.gore.chao(p-fr*.5+Basis(xq).x*rng.randf_range(-.45,.45),rng.randf_range(.55,1.05),6 if perdidas>2 else [3,3,2,3][rng.randi()%4],fr,0.,.95); G.fx.gore.chao(p-fr*rng.randf_range(0.,.8)+Basis(xq).x*randfn(0,.22),rng.randf_range(.12,.42),4+rng.randi()%2,fr,0.,.95)
	if sang>2. and absf(v)<.35 and modo=="chao" and d_pl<70.: # parado sangrando: a poça cresce embaixo dele
		tpo-=dt; if tpo<=0.: tpo=2.6; G.fx.gore.chao(p+Basis(xq).z*rng.randf_range(-.3,.9)+Basis(xq).x*randfn(0,.3)+Vector3.UP*.2,rng.randf_range(1.,1.7),4+rng.randi()%2,fr,6.)
	if hp<=0. and not morto: morre()
func tocos(dt:float):
	for n in cortes:
		var c:Dictionary=cortes[n]; c.t+=dt; (c.o as MeshInstance3D).transform=sk.get_bone_global_pose(c.p)*(c.T as Transform3D); c.g-=dt
		if c.g>0. or d_pl>45.: continue
		var G_:Transform3D=(c.o as MeshInstance3D).global_transform; var pu:=maxf(sin(t*7.5),0.)*clampf(1.-float(c.t)/7.,0.,1.); c.g=.045 if pu>.05 else .30; if c.t>40.: c.g=9.
		if pu>.05: for i in 2: G.fx.gore.gota(G_.origin,G_.basis.z.normalized()*(1.2+3.2*pu)+Vector3(randfn(0,.35),.3,randfn(0,.35)),.024,1.2,Color(.20,.006,.005,.95),p.y-.05)
		else: G.fx.gore.gota(G_.origin,Vector3(randfn(0,.1),-.2,randfn(0,.1)),.034,1.2,Color(.16,.005,.004,.95),p.y-.02)
		if c.t<1.2 and not c.has("som"): c["som"]=1; G.fx.som("fer_jorro_%d"%(1+rng.randi()%2),G_.origin,-6.,5.)
func treme(dt:float): # solavanco da bala no corpo, com mola
	for i in 2: var h:=dt*.5; trfv+=(-trf*150.-trfv*11.)*h; trf+=trfv*h; trtv+=(-trt*85.-trtv*7.)*h; trt+=trtv*h
	trf=trf.limit_length(.55); trt=trt.limit_length(.6)
	gira_osso("torax",Vector3(trf.x*.35,0,trf.y*.35)); gira_osso("cabeca",Vector3(trf.x*.8,0,trf.y*.8)); gira_osso("abdome_3",Vector3(trt.x*.4,0,trt.y*.4)); gira_osso("cauda_05",Vector3(trt.x*.6,0,trt.y*.6))
func metal(n:String,vol:float):
	var a:=pa[pai]; pai=(pai+1)%pa.size(); a.stream=G.snd("fer_"+n); if a.stream==null: return
	a.volume_db=vol+(K-1.)*5.; a.pitch_scale=rng.randf_range(.92,1.08)*pow(K,-.4); a.play()
# ---------- baba ----------
func faz_babas():
	bm=ImmediateMesh.new(); bn=MeshInstance3D.new(); bn.mesh=bm; bn.top_level=true; bn.cast_shadow=0; bn.custom_aabb=AABB(Vector3(-900,-50,-900),Vector3(1800,400,1800)); bn.physics_interpolation_mode=PHYSICS_INTERPOLATION_MODE_OFF; var m:=ShaderMaterial.new(); m.shader=G.shader("baba"); m.render_priority=61; bn.material_override=m; add_child(bn); bn.global_transform=Transform3D()
	var P:PackedVector3Array=PT.p; var O:PackedInt32Array=PT.o; var pt:={}
	for n in ["petala_1_ponta","petala_2_ponta","petala_3_ponta","petala_2","petala_3","presa_ponta_l","presa_ponta_r","palpo_3_l","palpo_3_r"]:
		var b:int=osso[n]; var L:=[]; for i in P.size(): if O[i]==b: L.append(P[i])
		L.sort_custom(func(a,c): return a.y-a.z*.5<c.y-c.z*.5); if L.is_empty(): continue
		pt[n]=L; for k in (2 if n.begins_with("petala_2") or n.begins_with("petala_3") else 1): babas.append({"b":b,"q":(L[mini(k*3,L.size()-1)] as Vector3)-(R0[n] as Vector3),"L":rng.randf()*.4,"lim":rng.randf_range(.22,.85),"p":Vector3.INF,"v":Vector3.ZERO,"r":rng.randf_range(.04,.16),"w":rng.randf_range(.006,.012)})
	for c in [["petala_1_ponta","petala_2_ponta"],["petala_1_ponta","petala_3_ponta"],["petala_2_ponta","petala_3_ponta"],["presa_ponta_l","petala_2_ponta"],["presa_ponta_r","petala_3_ponta"]]: # teias entre as pétalas quando abre
		if not (pt.has(c[0]) and pt.has(c[1])): continue
		for k in 2: var A:Array=pt[c[0]]; var B:Array=pt[c[1]]; fios.append([osso[c[0]],(A[rng.randi()%A.size()] as Vector3)-(R0[c[0]] as Vector3),osso[c[1]],(B[rng.randi()%B.size()] as Vector3)-(R0[c[1]] as Vector3),rng.randf_range(.004,.009)])
func cospe(q:int): var c:=cabeca(); for i in q: G.fx.gore.gota(c,(fr+Vector3(randfn(0,.35),randf_range(-.1,.5),randfn(0,.35)))*randf_range(2.,6.5),randf_range(.008,.022),1.1,Color(.62,.66,.52,.75),p.y)
func fita(a:Vector3,m:Vector3,b:Vector3,w:float,cam:Vector3,cor:Color,gota_:bool):
	bm.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP); var ant:=a
	for i in 9:
		var u:=i/8.; var q:=a.lerp(m,u).lerp(m.lerp(b,u),u); var d:=(q-ant) if i>0 else (m-a); var s:=d.cross(cam-q); s=s.normalized() if s.length()>1e-6 else Vector3.RIGHT; var l:=w*(1.5*pow(1.-u,3.)+.35+(1.5*exp(-pow((u-.90)/.10,2.)) if gota_ else 1.3*pow(u,4.)))
		if gota_ and i==8: l=.0004
		bm.surface_set_color(cor); bm.surface_set_uv(Vector2(0,u)); bm.surface_add_vertex(q-s*l); bm.surface_set_color(cor); bm.surface_set_uv(Vector2(1,u)); bm.surface_add_vertex(q+s*l); ant=q
	bm.surface_end()
func baba_(dt:float):
	bm.clear_surfaces(); var cam:=get_viewport().get_camera_3d().global_position; bn.visible=cam.distance_to(xp)<30.; babasang=maxf(babasang-dt,0.)
	if not bn.visible: return
	bn.global_transform=Transform3D(); var S:=sk.global_transform; var cor:=Color(.66,.70,.56,.85).lerp(Color(.30,.03,.02,.95),clampf(babasang/14.,0.,.8)); var solta_:=1.+absf(v)*.5+3.*float(gesto=="grito")
	for b:Dictionary in babas:
		if fora.has(b.b): continue
		var a:=S*(sk.get_bone_global_pose(b.b)*(b.q as Vector3)); if b.p==Vector3.INF or (b.p as Vector3).distance_to(a)>2.: b.p=a
		b.L+=dt*float(b.r)*solta_; var alv:=a+Vector3.DOWN*float(b.L); var vv:Vector3=b.v; vv+=((alv-(b.p as Vector3))*70.+Vector3(randfn(0,.6),0,randfn(0,.6)))*dt; vv*=exp(-dt*4.5); b.v=vv; b.p=(b.p as Vector3)+vv*dt
		var d:Vector3=b.p-a; if d.length()>float(b.L)*1.35+.03: b.p=a+d.normalized()*(float(b.L)*1.35+.03)
		if b.L>b.lim: G.fx.gore.gota(b.p,b.v,float(b.w)*1.5,1.3,Color(cor.r,cor.g,cor.b,.8),p.y); b.L=.03; b.lim=rng.randf_range(.22,.95); b.r=rng.randf_range(.04,.18); b.p=a; continue
		fita(a,a.lerp(b.p,.5)+Vector3.DOWN*.12*float(b.L),b.p,float(b.w)*clampf(1.25-float(b.L)*.6,.5,1.2),cam,cor,true)
	for f in fios:
		if fora.has(f[0]) or fora.has(f[2]): continue
		var a:=S*(sk.get_bone_global_pose(f[0])*(f[1] as Vector3)); var b:=S*(sk.get_bone_global_pose(f[2])*(f[3] as Vector3)); var L:=a.distance_to(b); if L<.06 or L>1.15*K: continue
		fita(a,a.lerp(b,.5)+Vector3.DOWN*.28*L,b,float(f[4])*clampf(1.3-L,.15,1.),cam,cor,false)
	ar_t-=dt
	if ar_t<=0. and not morto: # hálito quente no ar frio da noite
		ar_t=rng.randf_range(1.5,2.6)/(1.+absf(v)*.35+raiva); var c:=cabeca(); for i in 2: G.fx.puff(c+fr*.2,fr*(1.1+.8*i)+Vector3(0,-.15,0),Color(.72,.75,.78,.17),.55+.35*i,1.5,.18)
func morre():
	morto=true; morto_t=0.; gesto=""; quer_v=0.; v=0.; som("morte",1,3.); if G.player: G.player.kills+=1
	if modo!="chao": modo="voo"; vel=Vector3(up.x,0,up.z)*2.; voo_t=.1; toca_clipe("saltar",.2)
	else: toca_clipe("morte",.15)
func morre_(dt:float):
	if modo=="voo":
		voa(dt,G.player)
		if modo=="chao": toca_clipe("morte",.2); pausa_b=0.; v=0.
	else: morto_t+=dt; up=nivel(dt); xq=xq.slerp(quer_q(),1.-exp(-4.*dt)); xp=xp.lerp(p,1.-exp(-6.*dt)); amassa=move_toward(amassa,0.,dt)
	visible=d_pl<300.; global_transform=Transform3D(bk(),xp)
	if morto_t<5.: patas(dt); if visible: ap.advance(dt); pose(dt)
	if poca==0 and morto_t>.9: poca=1; G.fx.gore.chao(p+up*.3,3.4*KR,4,fr,26.); G.fx.gore.chao(cabeca(),2.2,5,-fr,18.)
	if morto_t>240. and d_pl>60.: fim=true
func volta(dt:float,pl:Player): # a claridade incomoda: procura o portão; se já fechou, a sombra da mata
	var m:Muro=G.world.muro
	if m.aberto>.25:
		var mel:=1e9; var q:=Vector3.ZERO
		for a in m.J.port: var X:=m.lugar(int(a[0]),float(a[1])); var c:=X*Vector3(0,float(a[3]),-44. if em_portao(p) or Vector2((X.origin-p).x,(X.origin-p).z).length()<22. else 8.); var d:=c.distance_to(p); if d<mel: mel=d; q=c
		if vai(q,5.6,dt)<12. and em_portao(p) and em_portao(q): fim=true # sumiu lá para dentro
	else: quer_v=0.; td=0. # fechou na cara dele: decide de novo
func atras_da_porta()->bool:
	for a in G.world.muro.J.port: var l:Vector3=G.world.muro.lugar(int(a[0]),float(a[1])).affine_inverse()*p; if absf(l.x)<13. and l.z<-4. and l.z>-60.: return true
	return false
func fraco(n:String,q:Vector3)->String: # pontos fracos: a garganta quando as pétalas abrem, a raiz da cauda e a bolsa da barriga
	if (gesto=="bote" and gt<.95 or gesto=="grito" and gt>.5 and gt<3.) and (n in ["cabeca","pescoco"] or n.begins_with("petala")): return "garganta"
	if n in ["cauda_01","cauda_02"]: return "cauda"
	if n.begins_with("abdome") and q.y<float(R0.abdome_2.y)-.12: return "barriga"
	return ""
func atordoa(): # tiro demais em pouco tempo: perde o rumo por um instante
	abalo=0.; fraco_n=0; vezes_tonto+=1; tonto=rng.randf_range(2.2,3.); notas["tonto"]=t; gesto=""; quer_v=0.; som("dor",2,5.,.85); if G.args.has("auto"): print("TONTO tipo ",tipo," hp %.0f"%hp)
	if modo=="parede": solta()
	elif modo=="chao": faz("dano")
func atordoado(dt:float,pl:Player): # cambaleia, cabeça solta e corpo baixo; depois salta para longe
	tonto-=dt; quer_v=0.; rumo=fr; est_t+=dt; alvo_t+=dt; sangrando(dt)
	if modo!="chao" or morto: tonto=maxf(tonto,.05); return
	v=move_toward(v,0.,dt*12.); agacha=move_toward(agacha,.75,dt*3.); trfv+=Vector2(sin(t*7.3)*7.,cos(t*5.1)*9.)*dt*6.; trtv+=Vector2(cos(t*4.1),sin(t*6.2))*30.*dt
	if tonto<=0.: tonto=0.; agacha=0.; salta_longe(pl)
func salta_longe(pl:Player): # escolhe onde cair: longe de quem atira, de preferência do outro lado de uma árvore
	var o:=pl.global_position; var f:=p-o; f.y=0.; f=f.normalized() if f.length()>.5 else -fr; var mel:=-1e9; var q:=Vector3.INF; var cam_:=.0; var C:Array=G.bando.perto(p,24.); var L:=[]
	for a:Vector3 in C: L.append([a+(a-o).normalized()*2.1*KR,1.])
	for i in 12: L.append([p+f.rotated(Vector3.UP,rng.randf_range(-1.2,1.2))*rng.randf_range(11.,17.),0.])
	L.shuffle(); var n:=0
	for a:Array in L:
		var c:Vector3=a[0]; var d:=Vector2(c.x-p.x,c.z-p.z).length(); if d<9. or d>19. or absf(c.x)>736. or absf(c.z)>736.: continue
		var ga:=Vector2(c.x-o.x,c.z-o.z).length()-Vector2(p.x-o.x,p.z-o.z).length(); if ga<4.: continue
		c.y=G.world.h(c.x,c.z); if c.y<.2 or absf(c.y-p.y)>6. or G.world.indoor(c+Vector3.UP): continue
		cam_=ga*.06+float(a[1])*1.2+rng.randf()*.3; if cam_<=mel: continue
		n+=1; if n>14: break
		var lv:=ray(p+Vector3.UP*2.4*KR,c+Vector3.UP*2.4*KR); if lv: continue
		mel=cam_; q=c
	estado="esconde"; est_t=0.; sai_t=0.; esc_p=Vector3.INF; esc_t=rng.randf_range(6.,11.); medo=minf(medo,.5); giro=-giro; certeza=maxf(certeza,.6)
	if q!=Vector3.INF: lanca(q,.22); som("rugido",2,2.,1.1)
	if G.args.has("auto"): print("SALTA_LONGE ",q!=Vector3.INF," dist jogador %.0f"%d_pl)
func solta_se():
	presa_t=0.
	for i in 24:
		var a:=rng.randf()*TAU; var q:=p+Vector3(cos(a),0,sin(a))*rng.randf_range(9.,20.); q.y=G.world.h(clampf(q.x,-745,745),clampf(q.z,-745,745))
		if q.y>.2 and not G.world.indoor(q+Vector3.UP) and ray(q+Vector3.UP*12.,q+Vector3.UP*.6).is_empty(): poe(q+Vector3.UP*.02,q-p); return
func salta_livre(): var f:=rumo.normalized(); var q:=p+f*7.; var h:=ray(q+Vector3.UP*9.,q+Vector3.DOWN*12.); if h and h.normal.y>.6 and h.position.y-p.y<3.5: preso=0.; lanca(h.position,.3)
func novo_lugar()->Vector3: # cidade puxa pelo cheiro de gente: perto, com luz acesa e com rastro recente vale mais; onde já passou vale menos
	var w:World=G.world; var b:Bando=G.bando; var mel:=-1e9; var r:=p; var L:Array=[]
	for a in w.W.places: L.append([Vector3(a[1],0,a[2]),1.])
	for i in 26: var e:Dictionary=w.W.buildings[rng.randi()%w.W.buildings.size()]; L.append([Vector3(e.x,0,e.z)+Vector3(rng.randf_range(-9,9),0,rng.randf_range(-9,9)),1.15])
	for a in L:
		var q:Vector3=a[0]; var d:=Vector2(q.x-p.x,q.z-p.z).length(); if d<14.: continue
		var s:float=float(a[1])-d/900.+rng.randf_range(0.,.35); s+=b.cheiro(q)*1.3*clampf(1.15-d/650.+.25*(p-q).normalized().dot(b.vento),0.,1.); var k:=Vector2i(roundi(q.x/24.),roundi(q.z/24.)); if visto_lugar.has(k): s-=clampf(1.-(t-float(visto_lugar[k]))/240.,0.,1.)*1.2
		if s>mel: mel=s; r=q
	r.y=w.h(r.x,r.z); return r
# ---------- patas ----------
func apoio(q:Vector3)->Array: # onde o pé encontra chão ou parede
	var u:=Basis(xq).y; var h:=ray(q+u*1.5*K,q-u*1.7*K)
	if h: return [h.position,h.normal]
	h=ray(centro(),q-u*.4*K); if h: return [h.position,h.normal]
	return [q-u*.25*K,u]
func patas(dt:float):
	var X:=Transform3D(bk(),xp); var U:=X.basis.y.normalized(); var vv:=X.basis.z.normalized()*v; var no_ar:=modo=="voo" and voo_t>=0.; var ts_:=clampf(.10+.42/maxf(absf(v)/K,.75),.14,.46); var anda:=absf(v)>.3 and not no_ar
	if modo=="arco": anda=true; ts_=.24; vv=(arco.c-arco.a)/float(arco.d)
	if anda: fz=fposmod(fz+dt/(2.*ts_),1.)
	var ergue:=0.; if gesto=="grito": ergue=smoothstep(.5,1.0,gt)*(1.-smoothstep(2.85,3.35,gt))
	var pisou:=false
	for k:String in pes:
		var f:Dictionary=pes[k]; var r0:Vector3=PE0[k]; if morto and modo=="chao": r0.x*=1.+.28*smoothstep(.5,1.2,morto_t)
		if fora.has(k): var ba:=sin(t*(9. if morto_t<=0. else 0.)+r0.z*4.)*.10; f.p=(f.p as Vector3).lerp(X*(Vector3(r0.x*.9,r0.y+.62+ba,r0.z*.9)),1.-exp(-dt*12.)); f.n=U; f.s=-1.; f["x"]=f.p; continue # o toco fica no ar, se debatendo
		if no_ar: # recolhe no voo e estende para pousar
			var s:=signf(r0.x); var rec:=smoothstep(0.,.18,voo_t)*(1.-smoothstep(1.5,-5.5,vel.y)*.75); f.p=(f.p as Vector3).lerp(X*(r0+Vector3(-s*.12,.36,-.30 if k[1]=="3" else -.10)*rec),1.-exp(-dt*22.)); f.n=U; f.s=-1.; continue
		var casa:=X*r0+vv*ts_*.5
		if f.s<0.:
			var er:=((f.p as Vector3)-X*r0).length()/K; var vez:=fposmod(fz-float(TURMA[k]),1.)<.40 if anda else false
			if (anda and vez and er>.10) or er>1.25 or (not anda and er>.30 and outra_quieta(k)):
				if d_pl<32. and t>tj and not morto: tj=t+.09; metal("junta_%d"%(1+rng.randi()%4),-15. if absf(v)<3. else -12.)
				f.s=0.; f.de=f.p; f.ts=ts_*.9 if anda else .30; f.alto=lerpf(.24,.36,clampf(absf(v)/5.,0.,1.)); f["ap"]=apoio(casa); f["t2"]=0.
		else:
			f.s+=dt/float(f.ts); f.t2+=dt
			if f.t2>.07 and d_pl<90.: f.t2=0.; f.ap=apoio(X*r0+vv*(ts_*.5+maxf(1.-float(f.s),0.)*float(f.ts)))
			var s:=clampf(f.s,0.,1.); var e:=s*s*(3.-2.*s)*.55+s*.45; var un:Vector3=U; f.p=(f.de as Vector3).lerp(f.ap[0],e)+un*float(f.alto)*K*pow(sin(PI*s),.8); f.n=(f.n as Vector3).lerp(f.ap[1],e).normalized() if (f.n as Vector3).dot(f.ap[1])>-.9 else f.ap[1]
			if f.s>=1.: f.s=-1.; f.p=f.ap[0]; f.n=f.ap[1]; pisou=true; if sang>1.5 and d_pl<80. and rng.randf()<.55: G.fx.gore.mancha(f.p,f.n,rng.randf_range(.13,.26)*K,7 if rng.randf()<.5 else 3,fr) # pata suja carimba o chão
			if f.s==-1. and v>4. and modo=="chao" and d_pl<45.: G.fx.puff(f.p,Vector3(0,.5,0),Color(.40,.36,.30,.35),.45,.7,.05)
		f["x"]=f.p
		if ergue>0. and k[1]=="1": f.x=(f.p as Vector3).lerp(X*(r0+Vector3(signf(r0.x)*.16,.95+.05*sin(t*7.),.42)),ergue)
	if pisou and d_pl<130. and not morto:
		metal("passo_%d"%(1+rng.randi()%8),lerpf(-7.,2.,clampf(absf(v)/6.,0.,1.)))
		if v>4. and d_pl<14.: G.player.shake=maxf(G.player.shake,.10*(1.-d_pl/14.))
func outra_quieta(k:String)->bool: # parado, nunca levanta as duas turmas ao mesmo tempo
	var g:=float(TURMA[k])>=.5; var n:=0
	for q in pes: if pes[q].s>=0.: n+=1; if (float(TURMA[q])>=.5)!=g: return false
	return n<2
func toca_clipe(n:String,b:=.25):
	if clipe==n and n not in ["bote","ferroada","dano","grito"]: return
	clipe=n; ap.play(n,b); if not info[n].laco: ap.seek(0.)
func anima(dt:float):
	if gesto!="":
		gt+=dt; ap.speed_scale=1.
		if gt>=float(info[gesto].dur)-.04:
			if gesto in ["bote","ferroada"]: folga_t=rng.randf_range(.9,1.6)*(1. if bateu else 1.35)*(1.25-raiva*.35)
			gesto=""
	elif modo=="voo": ap.speed_scale=1.15
	else:
		var a:=absf(v)/K if modo!="arco" else 1.3
		if a<.2: toca_clipe("parado",.35); ap.speed_scale=1.+raiva*.5+.5*float(certeza>.7)
		elif a<2.1: toca_clipe("andar",.28); ap.speed_scale=clampf(a/1.12,.6,1.9)
		else: toca_clipe("correr",.25); ap.speed_scale=clampf(a/4.9,.6,1.5)
	ap.advance(dt)
func gira_osso(n:String,e:Vector3): var i:int=osso[n]; sk.set_bone_pose_rotation(i,sk.get_bone_pose_rotation(i)*Quaternion.from_euler(e))
func pose(dt:float):
	var iq:int=osso.quadril; var q0:=sk.get_bone_rest(iq).origin; var qp:=sk.get_bone_pose_position(iq); if clipe=="saltar": qp=q0
	var pend:=Vector2.ZERO; for q in PE0: if fora.has(q): pend+=Vector2(signf(PE0[q].z)*.055,-signf(PE0[q].x)*.075)
	qp.y-=minf(.07*perdidas,.62)+(.05*absf(sin(fz*TAU))*float(perdidas>0)*clampf(absf(v),0.,1.)); gira_osso("quadril",Vector3(pend.x,0,pend.y))
	qp.y-=agacha*.48+sin(minf(amassa,1.)*PI*.5)*.42; sk.set_bone_pose_position(iq,qp)
	if not morto: # a cabeça vai para onde está o interesse
		var g:=Vector2.ZERO; var fo:=alvo+Vector3.UP if certeza>.2 else (pista if pista!=Vector3.INF else Vector3.INF)
		if fo!=Vector3.INF: var l:=global_transform.affine_inverse()*fo-Vector3(0,1.8,.9); g=Vector2(clampf(atan2(l.x,l.z),-.95,.95),clampf(-atan2(l.y,Vector2(l.x,l.z).length()),-.7,.6))
		else: g=Vector2(sin(t*.55+coragem*9.)*.5,sin(t*.83)*.12)
		if fareja>0.: g=g.lerp(Vector2(sin(t*1.7)*.55,.62+.10*sin(t*5.1)),fareja*.85)
		if gesto in ["ferroada","bote"]: g*=.25
		if modo=="parede": g=Vector2(sin(t*.9)*.3,-.35)
		olha=olha.lerp(g,1.-exp(-dt*4.)); gira_osso("torax",Vector3(olha.y*.15,olha.x*.18,0)); gira_osso("pescoco",Vector3(olha.y*.40,olha.x*.38,0)); gira_osso("cabeca",Vector3(olha.y*.45,olha.x*.44,sin(t*.7)*.06))
		if gesto=="ferroada" and G.player: # a cauda acompanha a presa até a hora de soltar
			var l:=global_transform.affine_inverse()*peito(G.player); var a:=clampf(atan2(l.x,l.z),-.45,.45)*smoothstep(.3,.9,gt)*(1.-smoothstep(1.4,2.,gt)) if gt<.95 else float(notas.get("cy",0.))*(1.-smoothstep(1.4,2.,gt)); if gt<.95: notas["cy"]=a
			gira_osso("abdome_1",Vector3(0,a*.5,0)); gira_osso("abdome_3",Vector3(0,a*.5,0))
	treme(dt)
	if perto: var c:=get_viewport().get_camera_3d().global_position.distance_to(xp); var pt:=c<38.*K and fino; perto.visible=pt; longe.visible=not pt
	var inv:=sk.global_transform.affine_inverse()
	for k in pes: perna(k,inv*(pes[k].get("x",pes[k].p) as Vector3),(inv.basis*(pes[k].n as Vector3)).normalized())
	tocos(dt); jorra(dt); bn.visible=fino
	if fino: baba_(dt)
	if nf>0: mat.set_shader_parameter("tempo",t)
	if d_pl<160.: for q in partes: var g:=sk.global_transform*sk.get_bone_global_pose(q.osso); q.global_position=g*q.des
func quadro(e:Vector3,k:Vector3)->Basis: return Basis(e,k,e.cross(k))
func perna(k:String,F:Vector3,n:Vector3): # coxa vira para o pé, fêmur e tíbia dobram para fora, ponta fica de pé no piso
	var s:=k.split("_"); var o:=[]; for i in 4: o.append("%s_%d_%s"%[s[0],i+1,s[1]])
	var ip:=sk.get_bone_parent(osso[o[0]]); var Gp:=sk.get_bone_global_pose(ip); var Rp:=Gp.basis.orthonormalized(); var r1:Vector3=R0[o[0]]; var r2:Vector3=R0[o[1]]; var r3:Vector3=R0[o[2]]; var r4:Vector3=R0[o[3]]
	var A:=Gp.origin+Rp*(r1-sk.get_bone_global_rest(ip).origin); var loc:=Rp.transposed()*(F-A); var d0:Vector3=PE0[k]-r1; var y:=clampf(wrapf(atan2(loc.x,loc.z)-atan2(d0.x,d0.z),-PI,PI),-.95,.95); var Ry:=Basis(Vector3.UP,y); var R1:=Rp*Ry
	var su:=Basis(Quaternion(Vector3.UP,n.lerp(Vector3.UP,.35).normalized())) if n.y>-.6 else Basis(); var R4:=su*Ry; var K:=F-R4*((PE0[k] as Vector3)-r4); var P2:=A+R1*(r2-r1); var a:=r2.distance_to(r3); var c:=r3.distance_to(r4); var d:=K-P2; var L:=maxf(d.length(),.05); d/=L; var Lc:=clampf(L,absf(a-c)+.03,(a+c)*.99)
	if L>Lc+.001: R4=quadro_para(R4,(PE0[k] as Vector3)-r4,F-(P2+d*Lc)) # não alcança: a ponta aponta para o apoio
	var dr:=(r4-r2).normalized(); var pr:=(r3-r2)-(r3-r2).dot(dr)*dr; var po:=R1*pr; po=(po-po.dot(d)*d).normalized(); var x:=(a*a-c*c+Lc*Lc)/(2.*Lc); var h:=sqrt(maxf(a*a-x*x,0.)); var P3:=P2+d*x+po*h; var P4:=P2+d*Lc
	var nr:=dr.cross(pr).normalized(); var nn:=d.cross(po).normalized(); var R2:=quadro((P3-P2).normalized(),nn)*quadro((r3-r2).normalized(),nr).transposed(); var R3:=quadro((P4-P3).normalized(),nn)*quadro((r4-r3).normalized(),nr).transposed()
	var an:=Rp; for i in 4: var R:Basis=[R1,R2,R3,R4][i]; sk.set_bone_pose_rotation(osso[o[i]],(an.transposed()*R).orthonormalized().get_rotation_quaternion()); an=R
func quadro_para(R:Basis,v0:Vector3,v1:Vector3)->Basis: var a:=(R*v0).normalized(); var b:=v1.normalized(); return Basis(Quaternion(a,b))*R if a.dot(b)>-.95 and v1.length()>.05 else R
func altura()->float: # da pata ao ponto mais alto do corpo
	var y:=ponta().y-p.y
	for q in sk.get_bone_count(): y=maxf(y,(sk.global_transform*sk.get_bone_global_pose(q).origin).y-p.y)
	return y
func resumo()->String: return TIPOS[tipo].nome+(" TONTO" if tonto>0. else "")+" abalo %.1f vida %.0f "%[abalo,VIDA]+"%s/%s pos %s v%.1f d%.0f cert %.2f fome %.2f medo %.2f raiva %.2f cans %.2f frust %.2f hp %.0f %s preso %.1f sang %.1f pernas-%d petalas %d ferrao %s | rumo %.0f fr %.0f lado %.0f quer %.1f pausa %.1f"%[estado,modo,p.snapped(Vector3.ONE*.1),v,d_pl,certeza,fome,medo,raiva,cansaco,frust,hp,gesto,preso,sang,perdidas,petalas,tem_ferrao,rad_to_deg(atan2(rumo.x,rumo.z)),rad_to_deg(atan2(fr.x,fr.z)),lado,quer_v,pausa_b]
