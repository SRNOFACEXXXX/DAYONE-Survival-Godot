class_name Player extends CharacterBody3D
# Jogador: corpo inteiro em primeira pessoa, passo com inércia, arma com peso, balística com queda.
const GUN:={
"mosin":{"nome":"Mosin 1891","mag":5,"dmg":118.,"t":.35,"auto":false,"v0":810.,"spr":.03,"rec":Vector3(.0,.062,.085),"ammo":"m762r","snd":"tiro_mosin_%d","peso":1.25,"mira":Vector3(0,.1059,.118),"boca":Vector3(0,.0657,-.752),"janela":Vector3(.012,.07,-.075),"zoom":3.5,"hip":Vector3(.125,-.205,-.235)},
"ak":{"nome":"AK 7,62","mag":30,"dmg":62.,"t":.1,"auto":true,"v0":700.,"spr":.10,"rec":Vector3(.0,.021,.042),"ammo":"m762","snd":"tiro_ak_%d","peso":1.,"mira":Vector3(0,.0985,.17),"boca":Vector3(0,.0462,-.57),"janela":Vector3(.03,.062,-.11),"zoom":1.25,"hip":Vector3(.125,-.20,-.215)},
"revolver":{"nome":"Revólver .357","mag":6,"dmg":70.,"t":.24,"auto":false,"v0":420.,"spr":.16,"rec":Vector3(.0,.052,.045),"ammo":"m357","snd":"tiro_revolver_%d","peso":.55,"mira":Vector3(0,.1005,.40),"boca":Vector3(0,.0798,-.182),"janela":Vector3(.02,.06,0),"zoom":1.15,"hip":Vector3(.10,-.185,-.36)}}
const ORDEM:=["mosin","ak","revolver"]
var hp:=100.; var food:=82.; var agua:=70.; var bleed:=0.
var folego:=100.: # tudo que cansa gasta 1/1,3: o fôlego rende 30% a mais
	set(v): folego=v if v>=folego else folego-(folego-v)/1.3
var mira_t:=false; var mira_q:=Vector2.ZERO # terceira pessoa: cano tapado por algo e onde a bala bateria na tela
var inv:={"m762r":35,"m762":90,"m357":24,"agua":1,"lata":1,"faixa":1}; var bolsa:=Bolsa.new(); var temp:=36.6 # corpo, em graus
const KIT:={"lata":2,"racao":1,"agua":1,"faixa":2,"pano":2,"comprimido":1,"kit":1,"lanterna":1,"faca":1,"machadinha":1,"corda":1,"fita":1,"isqueiro":1,"fosforo":1,"bussola":1} # o que se carrega ao começar
var guns:={"mosin":5,"ak":30,"revolver":6}; var cur:=""; var dead:=false; var busy:=0.; var cool:=0.
var yaw:=0.; var pit:=0.; var third:=false; var ads:=0.; var fl:=false; var cro:=0.; var landv:=0.; var shake:=0.; var flash:=0.; var sup:=0. # sup: abalo de tiro perto
var cam:Camera3D; var corpo:Corpo; var col:CollisionShape3D; var aim_n:Object=null; var hold:=0.; var snd:Array[AudioStreamPlayer]=[]; var frozen:=false; var kills:=0; var tplay:=0.; var auto_in:=Vector2.ZERO
var stepd:=0.; var ult:=0; var rfase:=0.; var rmeio:=0; var fase:=0.; var corre_t:=0.; var hs:=0.; var acel:=Vector3.ZERO; var v_ant:=Vector3.ZERO; var incl:=Vector2.ZERO; var byaw:=0.; var cab:=Vector3.ZERO; var fole:AudioStreamPlayer; var cor:AudioStreamPlayer
# molas da arma: ang = giro (rad), pos = recuo/deslocamento (m)
var ang:=Vector3.ZERO; var angv:=Vector3.ZERO; var pos:=Vector3.ZERO; var posv:=Vector3.ZERO; var rec:=Vector2.ZERO; var baixa:=0.; var cartucho:=false; var acao:=""; var at:=0.; var adur:=0.; var feito:=0; var prende:=0.; var balas:=[]; var deitado:=0.
var mv:Movimento; var empurra:=Vector3.ZERO; var ult_dano:=20.; var esp_ant:=false; var esp_buf:=0.; var acao_k:=0.; var ombro:=.42; var morto_t:=0.
var mancha:MeshInstance3D; var quer_bru:=false; var bt:=0.; var aponta:=0.; var t_tiro:=9.; var pede:=false; var incb:=0. # bt: 0 em pé .. 1 de bruços; aponta: arma no ombro quando visto de fora; incb: ladeira embaixo do corpo
func _ready():
	G.player=self; collision_layer=2; collision_mask=1; floor_snap_length=.35; floor_max_angle=deg_to_rad(50)
	col=CollisionShape3D.new(); var c:=CapsuleShape3D.new(); c.radius=.3; c.height=1.75; col.shape=c; col.position.y=.875; add_child(col)
	cam=Camera3D.new(); cam.near=.03; cam.far=4300; cam.physics_interpolation_mode=PHYSICS_INTERPOLATION_MODE_OFF; add_child(cam); cam.top_level=true
	corpo=Corpo.new(); corpo.physics_interpolation_mode=PHYSICS_INTERPOLATION_MODE_OFF; add_child(corpo); corpo.top_level=true; corpo.montar(); byaw=yaw; mv=Movimento.new(self)
	for i in 28: var a:=AudioStreamPlayer.new(); add_child(a); snd.append(a)
	fole=AudioStreamPlayer.new(); fole.bus=&"Corpo"; add_child(fole); cor=laco("coracao"); mancha=G.blob(self)
func muda_corpo(): # troca o personagem no meio do jogo, mantendo a arma na mão
	corpo.montar(); if cur!="": corpo.pega(cur)
	cab=Vector3.ZERO; reset_physics_interpolation()
func laco(n:String)->AudioStreamPlayer:
	var a:=AudioStreamPlayer.new(); a.stream=G.snd(n); a.bus=G.canal(n); a.volume_db=-70; add_child(a)
	if a.stream is AudioStreamWAV: a.stream.loop_mode=AudioStreamWAV.LOOP_FORWARD; a.stream.loop_end=int(a.stream.get_length()*a.stream.mix_rate)
	a.play(); return a
func respira(fad:float): # um som por meia respiração, no mesmo compasso do balanço do peito; calmo não se ouve
	var m:=floori(rfase/PI+.5); if m==rmeio: return
	rmeio=m; if fad<.22 or hp<=0.: return
	fole.stream=G.snd("resp_%s_%d"%["in" if m%2==0 else "out",1+randi()%3]); fole.volume_db=lerpf(-33.,-15.,smoothstep(.22,.95,fad))+randf_range(-1.5,1.)-(3. if m%2==0 else 0.); fole.pitch_scale=lerpf(.86,1.04,fad)*randf_range(.97,1.03); fole.play()
func say(n:String,v:=0.,p:=1.):
	var s:=G.snd(n); if s==null: return
	var m:AudioStreamPlayer=snd[0]
	for a in snd: # sem vaga, o som mais velho cede: nenhum tiro da rajada fica mudo
		if not a.playing: m=a; break
		if a.get_playback_position()>m.get_playback_position(): m=a
	m.stream=s; m.bus=G.canal(n); m.volume_db=v; m.pitch_scale=p; m.play()
func equip(n:String):
	if not mv.mao_livre() or n==cur or acao!="" or (n!="" and not (guns.has(n) and ResourceLoader.exists("res://a/arma/%s.glb"%n))): return
	acao="troca"; at=0.; sai_t=(.80 if cur=="revolver" else 1.15) if cur!="" else 0.; adur=sai_t+((.72 if n=="revolver" else 1.10) if n!="" else 0.); if not third and filme.y<=0.: sai_t*=.72; adur*=.72
	prox=n; feito=0; busy=adur; say("saca",-10)
var prox:=""; var sai_t:=0.
func saque()->Vector2: # quanto da arma já foi para as costas e quanto a mão direita segura
	if acao!="troca": return Vector2(0,1)
	var olhos:=not third and filme.y<=0. # visto pelos olhos a arma fica mais tempo na tela: sai depois e chega antes
	if feito==0 and cur!="": var t:=clampf(at/maxf(sai_t,.01),0.,1.); return Vector2(ease_(clampf((t-.16)/.62,0.,1.)) if olhos else ease_(t/.66),1.-smoothstep(.66,1.,t))
	var t:=clampf((at-sai_t)/maxf(adur-sai_t,.01),0.,1.); return Vector2(1.-ease_(pow(clampf((t-.10)/.62,0.,1.),.62)) if olhos else 1.-ease_(pow(clampf((t-.28)/.72,0.,1.),.8)),smoothstep(0.,.32,t))
static func ease_(x:float)->float: x=clampf(x,0.,1.); return x*x*(3.-2.*x)
var voo:=false; var quer:=""; var leve:=true # acima de 40 kg não corre
func ganha(n:String): # menu de administrador: arma na mão, cheia
	if dead or not GUN.has(n) or not ResourceLoader.exists("res://a/arma/%s.glb"%n): return
	guns[n]=GUN[n].mag; inv[GUN[n].ammo]=maxi(inv.get(GUN[n].ammo,0),GUN[n].mag*(8 if n!="ak" else 4)); if n==cur: cartucho=false
	quer=n
func poe(q:Vector3): # coloca o personagem de pé em um ponto
	global_position=q; velocity=Vector3.ZERO; trans=0.; ar=0; ar_p=0.; solto=0.; landv=0.; deitado=0.; bt=0.; quer_bru=false; v_ant=velocity; reset_physics_interpolation()
func voa_liga(on:bool): # voo livre: a câmera sai do corpo; ao desligar, o personagem fica no chão embaixo dela
	if on==voo or dead: return
	voo=on; visible=not on; col.disabled=on; balas.clear(); G.fl_off()
	if on: G.hud.luneta=0.; ads=0.; trans=0.; cam.global_transform=Transform3D(Basis.from_euler(Vector3(pit,yaw,0)),cam.global_position+Vector3.UP*.6); cam.fov=G.cfg.fov; return
	var L:=World.HS-6.; var c:=cam.global_position; c.x=clampf(c.x,-L,L); c.z=clampf(c.z,-L,L); var g:float=G.world.h(c.x,c.z); c.y=maxf(c.y,g+.6); var q:=c
	for k in 24: # logo abaixo; se cair dentro de alguma coisa, o ponto livre mais perto
		var o:=c+Vector3(cos(k*2.4),0,sin(k*2.4))*k*.45; var h:=ray(o,Vector3.DOWN,900.,1); q=Vector3(o.x,h.position.y if h else G.world.h(o.x,o.z),o.z)+Vector3.UP*.06
		if not test_move(Transform3D(Basis(),q+Vector3.UP*.1),Vector3(.02,0,0)): break
	q.y=maxf(q.y,-1.); poe(q)
func voa_cam(dt:float):
	var K:=func(k): return float(Input.is_physical_key_pressed(k))
	if not frozen:
		var d:=Vector3(K.call(KEY_D)-K.call(KEY_A),0,K.call(KEY_S)-K.call(KEY_W)); var b:=Basis.from_euler(Vector3(pit,yaw,0)); d=b*d+Vector3.UP*(maxf(K.call(KEY_SPACE),K.call(KEY_E))-maxf(K.call(KEY_CTRL),K.call(KEY_Q)))
		voo_v=voo_v.lerp(d.limit_length()*float(G.adm.vel)*(4. if K.call(KEY_SHIFT)>0. else 1.),1.-exp(-7.*dt))
	else: voo_v=voo_v.lerp(Vector3.ZERO,1.-exp(-7.*dt))
	var p:=cam.global_position+voo_v*dt; p.x=clampf(p.x,-1100.,1100.); p.z=clampf(p.z,-1100.,1100.); p.y=clampf(p.y,maxf(G.world.h(clampf(p.x,-767.,767.),clampf(p.z,-767.,767.)),0.)+.4,600.)
	cam.global_transform=Transform3D(Basis.from_euler(Vector3(pit,yaw,0)),p); cam.fov=G.cfg.fov; global_position=p-Vector3.UP*1.6; G.world.follow(p)
var voo_v:=Vector3.ZERO
var esp_toque:=false # toque rápido no Espaço entre dois passos da física não se perde
func _unhandled_input(e):
	if frozen or dead or deitado>0.: return
	if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode==KEY_SPACE: esp_toque=true
	if voo:
		if e is InputEventMouseMotion and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED: yaw-=e.relative.x*G.cfg.sens*.005; pit=clampf(pit-e.relative.y*G.cfg.sens*.005,-1.5,1.5)
		elif e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]: G.adm.vel=clampf(G.adm.vel*(1.25 if e.button_index==MOUSE_BUTTON_WHEEL_UP else .8),2.,120.)
		return
	if e is InputEventMouseMotion and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED and mv.olhando: # Alt: a câmera dá a volta e o corpo segue como estava
		mv.olha.x-=e.relative.x*G.cfg.sens*.005; mv.olha.y=clampf(mv.olha.y-e.relative.y*G.cfg.sens*.005,-1.3-pit,1.3-pit); if not third: mv.olha.x=clampf(mv.olha.x,-1.95,1.95)
	elif e is InputEventMouseMotion and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED:
		devol=maxf(devol-maxf(e.relative.y,0.)*G.cfg.sens*.003,0.)
		var z:=1.; if cur!="": z=lerpf(1.,.75/GUN[cur].zoom if GUN[cur].zoom>2. else .7,ads)
		var s:float=G.cfg.sens*.0050*z; yaw-=e.relative.x*s; pit=clampf(pit-e.relative.y*s,lerpf(-1.35,-.55,bt),lerpf(1.35,.70,bt)); var p:float=GUN[cur].peso if cur!="" else 0.; angv+=Vector3(e.relative.y,e.relative.x,0)*s*p*lerpf(5.5,2.2,ads)
	elif e is InputEventKey and e.pressed and not e.echo:
		match e.physical_keycode:
			KEY_V: third=not third
			KEY_B: corpo.veste(corpo.traje+1); say("ui_passa",-14,.8)
			KEY_Z: deita(not quer_bru)
			KEY_F: fl=not fl; say("ui_passa",-14,.7)
			KEY_R: reload()
			KEY_1: equip("mosin" if cur!="mosin" else "")
			KEY_2: equip("ak" if cur!="ak" else "")
			KEY_3: equip("revolver" if cur!="revolver" else "")
			KEY_H: equip("")
			KEY_4,KEY_5,KEY_6,KEY_7,KEY_8: var a_:String=bolsa.atalho[e.physical_keycode-KEY_4]; if a_!="": use("racao" if a_=="lata" and not inv.get("lata",0) else a_)
	elif e is InputEventMouseButton and e.pressed and (e.button_index==MOUSE_BUTTON_WHEEL_UP or e.button_index==MOUSE_BUTTON_WHEEL_DOWN):
		var L:=[""]+ORDEM.filter(func(g): return guns.has(g)); equip(L[posmod(L.find(cur)+(1 if e.button_index==MOUSE_BUTTON_WHEEL_DOWN else -1),L.size())])
func deita(on:bool):
	if on==quer_bru or (on and (not is_on_floor() or trans>0. or ar!=0 or position.y<-.3)): return
	if not on and bt>.5 and test_move(global_transform,Vector3.UP*.55): G.hud.toast("Sem espaço para levantar"); return
	quer_bru=on; say("queda" if on else "pulo",-20.)
func reload():
	if cur=="" or acao!="" or not mv.mao_livre(): return
	var g:Dictionary=GUN[cur]
	if guns[cur]>=g.mag or inv.get(g.ammo,0)<=0: return
	acao="recarga"; at=0.; feito=0; adur=(1.1+.62*mini(g.mag-guns[cur],inv.get(g.ammo,0))) if cur=="mosin" else (3.0 if cur=="ak" else 3.6); busy=adur
	if cur!="mosin": say("recarga_"+cur,-5)
	else: say("ferrolho",-6)
func add(i:String,n:int):
	inv[i]=inv.get(i,0)+n
	if inv[i]<=0: inv.erase(i)
	acerta()
func acerta(): # grade e conta sempre iguais; o que não cabe cai no chão
	var s:=bolsa.casa(inv); for k in s: larga(k,s[k])
func larga(k:String,n:int)->Item: # põe no chão, à frente do pé
	var a:=byaw+randf_range(-.9,.9); var q:=global_position-Vector3(sin(a),0,cos(a))*randf_range(.65,1.05); var h:=ray(Vector3(q.x,global_position.y+1.,q.z),Vector3.DOWN,4.,1); q.y=h.position.y if h else global_position.y
	if k.begins_with("arma:"): return G.cria.poe_arma(k.substr(5),q,a+1.2,n)
	get_parent().spawn_item(q,k,n,-1); return G.items[-1]
func solta_arma(n:String)->Item:
	if not guns.has(n) or acao!="": return null
	if cur==n: corpo.pega(""); cur=""; ads=0.
	if quer==n: quer=""
	var b:int=guns[n]; guns.erase(n); say("pega",-8); return larga("arma:"+n,b)
func pega_arma(me:Item): # já tem uma igual: aproveita só as balas
	var n:=me.k.substr(5)
	if not guns.has(n): guns[n]=me.n
	elif me.n>0: add(GUN[n].ammo,me.n)
	if cur=="" and quer=="": quer=n
	say("pickup",-9); G.hud.toast(GUN[n].nome); me.remove()
func use(i:String):
	if inv.get(i,0)<=0 or dead: G.hud.toast("Sem "+G.ITEMS[i][0].to_lower()); say("ui_nao",-12); return
	match i:
		"lata": food=minf(food+38,100)
		"racao": food=minf(food+60,100); agua=maxf(agua-6,0)
		"agua": agua=minf(agua+45,100)
		"faixa":
			if bleed<=0. and hp>=99.: return
			bleed=0.; hp=minf(hp+8,100)
		"kit":
			if hp>=99.: return
			bleed=0.; hp=minf(hp+60,100)
		"pano":
			if bleed<=0.: G.hud.toast("Você não está sangrando"); return
			bleed=0.
		"comprimido":
			if hp>=99.: G.hud.toast("Vida cheia"); return
			hp=minf(hp+20,100)
		"lanterna": fl=not fl; say("ui_passa",-14,.7); return
		_: return
	say("pega",-8); add(i,-1); G.hud.toast(G.ITEMS[i][0]+" usado")
func hurt(d:float,from:Vector3):
	if dead or voo or G.adm.vida: return
	hp-=d; ult_dano=d; corpo.impacto=Vector2(randf_range(-.22,.22),.16+minf(d,60.)*.003); shake=1.; G.hud.hit(from); say("dor_%d"%(1+randi()%2),-3); angv+=Vector3(randf_range(-3,3),randf_range(-3,3),0)
	if randf()<.6: bleed=minf(bleed+.8,2.5)
	if hp<=0.: die()
func die():
	if dead: return
	if mv.modo in ["escada","topo"]: mv.fim(.2)
	dead=true; fl=false; G.fl_off(); G.hud.luneta=0.; morto_t=0.; corpo.mov(mv.morre(),0.,.18); corpo.ik=0.; visto_m=third or filme.y>0.; corpo.visible=visto_m; say("queda",-12.); G.hud.death()
	if corpo.arma: corpo.arma.visible=true; arma_cai=corpo.alvo
var visto_m:=true; var arma_cai:=Transform3D(); var arma_v:=Vector3.ZERO
func morto(dt:float): # o corpo cai com o embalo que tinha e a câmera recua para mostrar
	morto_t+=dt; var c:=corpo; c.mostra(true); c.visible=c.visible and visto_m or morto_t>1. or minf(cam.global_position.distance_to(c.mundo("head").origin),cam.global_position.distance_to(c.mundo("spine_03").origin)*.8)>.55; visto_m=c.visible; c.leva_costas(guns.keys().filter(func(q_): return q_!=cur and GUN.has(q_))); var n:=mv.clipe; if n=="": n="morre_costas"
	c.pende=0.; c.coice=0.; c.olhar=Vector2.ZERO; c.pitch=lerpf(c.pitch,0.,1.-exp(-6.*dt)); c.tronco=lerpf(c.tronco,0.,1.-exp(-6.*dt)); c.degrau=false; c.esc_k=0.; c.porta_k=0.; c.apoio_k=0.; var fp:=get_global_transform_interpolated().origin; var h:=ray(fp+Vector3.UP*.4,Vector3.DOWN,3.,1); if h: fp.y=h.position.y
	var cam_:=c.banco.caminho(n,morto_t) if n!="" else Vector3.ZERO; cam_.y=0.; var nr:Vector3=h.normal if h else Vector3.UP; incn=incn.lerp(nr,1.-exp(-3.*dt)).normalized(); var bb:=Basis(Quaternion(Vector3.UP,incn.slerp(Vector3.UP,1.-smoothstep(.5,1.5,morto_t)).normalized()))*Basis(Vector3.UP,byaw)
	c.global_transform=Transform3D(bb,fp+bb*cam_); c.anda(Vector3.ZERO,0.,0.,dt); c.especial("pulo",0.,0.); c.mov(n,morto_t); c.passo(dt); c.ik=0.; c.solta_e=1.
	if c.arma: # a arma escapa da mão e assenta de lado no chão
		arma_v.y-=9.8*dt; var q:=arma_cai.origin+arma_v*dt; var g:=ray(q+Vector3.UP*.5,Vector3.DOWN,1.2,1); var ch:float=g.position.y+.035 if g else fp.y+.035
		if q.y<ch: q.y=ch; arma_v=Vector3.ZERO; var f:=-arma_cai.basis.z; f.y=0.; f=f.normalized() if f.length()>.05 else Vector3.FORWARD; var no:Vector3=g.normal if g else Vector3.UP; f=(f-no*f.dot(no)).normalized(); arma_cai.basis=Basis(arma_cai.basis.get_rotation_quaternion().slerp(Basis(no,(-f).cross(no),-f).orthonormalized().get_rotation_quaternion(),1.-exp(-12.*dt)))
		arma_cai.origin=q; c.alvo=arma_cai
	c.tronco_(); c.pose(); var alv:=c.mundo("spine_02").origin; var a:=yaw+morto_t*.10+.5; var k:=smoothstep(0.,1.6,morto_t); var o:=alv+Vector3(sin(a)*2.5,lerpf(.9,1.75,k),cos(a)*2.5)*lerpf(.55,1.,k); var hh:=ray(alv+Vector3.UP*.25,(o-alv).normalized(),(o-alv).length()+.2,1); if hh: o=alv+(o-alv).normalized()*maxf(hh.position.distance_to(alv)-.25,.4)
	var alvo_:=Transform3D(Basis(),o).looking_at(alv+Vector3.UP*.15); cam.global_transform=cam.global_transform.interpolate_with(alvo_,1.-exp(-(2.2+k*3.+(0. if visto_m else 5.))*dt)); cam.fov=lerpf(cam.fov,62.,1.-exp(-2.*dt)); G.world.follow(cam.global_position)
var incn:=Vector3.UP
func ray(o:Vector3,d:Vector3,l:float,mask:int)->Dictionary:
	var q:=PhysicsRayQueryParameters3D.create(o,o+d*l,mask); q.exclude=[get_rid()]; return get_world_3d().direct_space_state.intersect_ray(q)
var devol:=0. # quanto da subida do cano a mira ainda vai devolver sozinha
func shoot():
	var g:Dictionary=GUN[cur]; cool=g.t
	if guns[cur]<=0 or (cur=="mosin" and cartucho): say("seco",-8); cool=.4; return
	t_tiro=0.; guns[cur]-=1; var T:=corpo.alvo; var o:=T*(g.boca as Vector3); var d:=-T.basis.z.normalized(); var s:=deg_to_rad(g.spr); d=d.rotated(T.basis.x.normalized(),randfn(0,s)).rotated(T.basis.y.normalized(),randfn(0,s))
	if third: var q3:=mira3(); var d3:=(q3-o).normalized(); if o.distance_to(q3)>1. and d3.dot(d)>.80: d=d3.rotated(T.basis.x.normalized(),randfn(0,s)).rotated(T.basis.y.normalized(),randfn(0,s)) # de fora, a bala vai para onde a mira da tela aponta
	var den:bool=G.world.indoor(global_position); say(g.snd%(1+randi()%3),0,randf_range(.97,1.03)); say("tiro_longe_%d"%(1+randi()%3),-11 if den else -7,randf_range(.92,1.04)); G.noise(global_position,220.)
	var r:Vector3=g.rec; var est:=lerpf(1.,.72,ads)*lerpf(1.,.75,cro)*lerpf(1.,.6,bt); angv+=Vector3(r.y*26.*est,randf_range(-.4,.55)*r.y*14.,randf_range(-.5,.5)*r.y*20.); posv+=Vector3(0,.0,r.z*22.*est); rec+=Vector2(randf_range(-.25,.35)*r.y,r.y*.62)*est; devol=minf(devol+r.y*.62*est*.6,.22); shake=maxf(shake,.10+r.y*2.6); flash=1.; corpo.coice=minf(corpo.coice+r.y*2.1,.30)
	G.fx.muzzle(corpo,o,d,cur); balas.append({"p":o,"v":d*float(g.v0),"dmg":g.dmg,"t":0.,"a":cur}); corpo.gat=1.
	if cur=="mosin": cartucho=true
	elif cur=="ak": G.fx.casing(T*(g.janela as Vector3),T.basis*Vector3(2.9,1.2,-1.8)+velocity)
func ferrolho():
	if acao=="" and cartucho: acao="ferrolho"; at=0.; adur=1.25; busy=adur; feito=0; say("ferrolho",-5)
func mira3()->Vector3: # ponto do mundo no centro da tela, ignorando o que está entre a câmera e o personagem
	var c:=cam.global_position; var d:=-cam.global_basis.z; var a:=c+d*maxf((global_position+Vector3.UP*1.4-c).dot(d)+.35,.2); var h:=ray(a,d,900.,1|4); return h.position if h else a+d*300.
func confere_mira(): # o cano fica ao lado da câmera: avisa quando há parede na frente dele e não na frente da mira
	mira_t=false; if not third or cur=="" or aponta<.5: return
	var o:=corpo.alvo*(GUN[cur].boca as Vector3); var q:=mira3(); var L:=o.distance_to(q); if L<1.: return
	var h:=ray(o,(q-o)/L,L,1|4); if h and h.position.distance_to(q)>.7 and not cam.is_position_behind(h.position): mira_t=true; mira_q=cam.unproject_position(h.position)
func voa(dt:float): # projéteis com queda e tempo de voo
	for b in balas.duplicate():
		var n:Vector3=b.p+b.v*dt; var d:=n-(b.p as Vector3); var h:=ray(b.p,d.normalized(),d.length(),1|4); b.t+=dt; b.v+=Vector3(0,-9.8,0)*dt-b.v*(.55*dt); G.fx.traco(b.p,h.position if h else n,b.a)
		if h:
			balas.erase(b)
			if h.collider.has_method("hit"):
				h.collider.hit(b.dmg*clampf(b.v.length()/600.,.4,1.1),h.position,b.v.normalized())
				if not h.collider is Monstro.Parte: G.fx.gore.sangra(h.position,b.v.normalized(),.8,2)
			else: G.fx.impact(h.position,h.normal,h.collider.get_meta("sup","terra"),b.v.normalized()); if h.collider.get_meta("sup","terra")!="madeira": G.fx.gore.faiscas(h.position+h.normal*.03,(h.normal+(b.v as Vector3).normalized().bounce(h.normal)*.6).normalized(),7,7.) # a carga traçante estoura em brasas
		elif b.t>(4. if b.a=="mosin" else 2.2): balas.erase(b)
		else: b.p=n
func _physics_process(dt:float):
	if dead: # desliza um pouco e para
		if not voo: velocity=Vector3(velocity.x,velocity.y-9.8*dt,velocity.z).lerp(Vector3(0,velocity.y-9.8*dt,0),1.-exp(-4.*dt)); mv.altura(.6); if position.y>-1.1: move_and_slide()
		return
	if G.adm.vida: hp=maxf(hp,100.); food=100.; agua=100.; bleed=0.
	if G.adm.folego: folego=100.
	if G.adm.mun and cur!="": inv[GUN[cur].ammo]=maxi(inv.get(GUN[cur].ammo,0),GUN[cur].mag*3)
	if voo: velocity=Vector3.ZERO; return
	voa(dt); tplay+=dt; var iv:=Vector2.ZERO; deitado=maxf(deitado-dt,0.)
	var K:=func(k): return float(Input.is_physical_key_pressed(k))
	if not frozen and deitado<=0.: iv=Vector2(K.call(KEY_D)-K.call(KEY_A),K.call(KEY_S)-K.call(KEY_W)).limit_length()
	if auto_in!=Vector2.ZERO: iv=auto_in
	iv=mv.quina(dt,iv,Input.is_physical_key_pressed(KEY_Q) and not frozen and mv.modo=="")
	var esp:=(Input.is_physical_key_pressed(KEY_SPACE) or esp_toque) and not frozen; esp_toque=false; esp_buf=.22 if esp and not esp_ant else maxf(esp_buf-dt,0.); esp_ant=esp
	var shift:bool=Input.is_physical_key_pressed(KEY_SHIFT) and not frozen; prende=move_toward(prende,1. if shift and ads>.6 and folego>6. else 0.,dt*3.)
	var run:=shift and iv.length()>.3 and iv.y<.3 and folego>3. and leve and ads<.3 and cro<.4 and acao!="recarga"; var ck:=(Input.is_physical_key_pressed(KEY_CTRL) or Input.is_physical_key_pressed(KEY_C)) and not frozen; iv=iv.limit_length()
	if not ck and cro>.1 and test_move(global_transform,Vector3.UP*.5): ck=true
	if quer_bru and bt>=1. and not frozen and (Input.is_physical_key_pressed(KEY_CTRL) or Input.is_physical_key_pressed(KEY_C) or Input.is_physical_key_pressed(KEY_SPACE) or shift): deita(false); salto=.8
	bt=move_toward(bt,1. if quer_bru else 0.,dt/(1.45 if quer_bru else 1.6)); if bt>0.: ck=ck or quer_bru or bt>.5; run=false
	cro=move_toward(cro,1. if ck else 0.,dt*2.6); var hc:=lerpf(lerpf(1.75,1.15,cro),.62,smoothstep(.3,.9,bt)); (col.shape as CapsuleShape3D).height=hc; col.position.y=hc*.5
	corre_t=clampf(corre_t+(dt if run else -dt*2.5),0.,1.6); var sp:=lerpf(1.75,3.1,smoothstep(0.,.35,corre_t)); if folego>18. and iv.y<-.3 and absf(iv.x)<.8: sp=lerpf(sp,5.4,smoothstep(.8,1.6,corre_t)) # caminhada -> trote -> corrida
	sp=lerpf(sp,.95,cro)*lerpf(1.,.55,ads); if bt>0.: sp=.62 if bt>=1. else 0.
	if iv.y>.1: sp*=.7
	elif absf(iv.x)>.3 and iv.y>-.3: sp*=.82
	if food<10. or agua<10.: sp*=.85
	if hp<35.: sp*=.8
	if cur!="" and GUN[cur].peso>.8: sp*=.95
	var of:=is_on_floor(); if of: var nm:=get_floor_normal(); var wd:=Vector3(iv.x,0,iv.y).rotated(Vector3.UP,yaw); sp*=clampf(1.+wd.dot(nm)*.55,.55,1.05) # subida cansa
	var w:=Vector3(iv.x,0,iv.y).rotated(Vector3.UP,yaw)*sp; if position.y<-.35: w*=.45
	w+=empurra; if trans<=0. and mv.fisica(dt,iv,shift,w): cartucho=cartucho; gasta(dt,false); return
	var hv:=Vector3(velocity.x,0,velocity.z); hv=hv.move_toward(w,dt*((5.2 if w.length()>hv.length() else 7.5) if of else .8)); velocity.x=hv.x; velocity.z=hv.z; velocity.y-=9.8*dt
	var sea:float=G.world.h(position.x,position.z); if position.y<-1.05: velocity.y=lerpf(velocity.y,(-1.05-position.y)*3.,.3)
	if trans>0.: transpoe(dt); return
	if of and esp_buf>0. and ads<.3 and deitado<=0. and salto<=0. and ar!=1:
		var alem:=cerca_adiante(w) if run else 0 # correndo para a cerca: espera chegar nela em vez de rolar
		if alem==1 and not tenta_transpor(w): esp_buf=.22
		elif trans>0. or mv.espaco(w,shift): esp_buf=0.; return
	if of and esp_buf>0. and not (run and cerca_adiante(w)==1) and folego>18. and cro<.3 and ads<.3 and deitado<=0. and salto<=0.: esp_buf=0.; velocity.y=3.35; folego-=12; salto=.9; ar_n="pulo_corre" if hs>2.2 else "pulo"; ar_als=""; ar_t=0.; ar_v=3.35; ar=1; say("pulo",-13)
	if of and ar==1 and velocity.y<=.01 and ar_t>.12: ar=2; ar_t=0.
	elif not of and ar==0: solto+=dt; if solto>.22: ar=1; ar_n="pulo"; ar_als=""; ar_t=.5; ar_v=2.6
	if of: solto=0.
	ar_t+=dt
	salto-=dt
	if (of or solto<.12) and ar==0 and w.length()>.2 and sobe_degrau(w,dt): solto=0.
	var vy:=velocity.y; move_and_slide()
	if position.y<sea-1.5: position.y=sea+.1
	if is_on_floor() and vy<-2.6:
		landv=clampf(-vy*.03,0,.3); say("queda",-14+minf(-vy,8.)); angv.x-=1.2
		if vy<-6.5: hurt((-vy-6.5)*13.,global_position)
	hs=Vector2(velocity.x,velocity.z).length(); acel=acel.lerp((velocity-v_ant)/dt,1.-exp(-9.*dt)); v_ant=velocity
	folego=clampf(folego+(-(5. if hs<3.6 else 9.5) if run and hs>2.2 else (-7. if prende>.5 else (9. if hs<.4 else 5.)))*dt,0,100)
	if is_on_floor() and (hs>.35 or corpo.pl_k>.5):
		if corpo.pisou!=pis:
			pis=corpo.pisou; ult=(ult+randi_range(1,5))%6; var h:=ray(global_position+Vector3.UP*.3,Vector3.DOWN,.8,1); var s:String=h.collider.get_meta("sup","terra") if h else "terra"
			if position.y<.05: s="agua"
			elif s=="terra" and G.world.has_method("mato") and G.world.mato(position)>.35: s="mato"
			s={"concreto":"pedra","asfalto":"pedra","reboco":"pedra"}.get(s,s); var som:="passo_%s_%d"%[s if s in ["terra","mato","pedra","madeira","metal","agua"] else "pedra",ult+1]; say(som,(-25. if cro>.5 or hs<.35 else lerpf(-21.,-11.,clampf(hs/4.7,0,1)))+randf_range(-1.5,1.),randf_range(.95,1.04)*lerpf(.95,1.03,clampf(hs/4.7,0,1))); G.noise(global_position,2. if cro>.5 else 5.+hs*4.)
	gasta(dt,run)
func gasta(dt:float,run:bool): # fome, sede, sangue
	food=maxf(food-dt*.045,0); agua=maxf(agua-dt*(.10 if run else .06),0)
	if food<=0. or agua<=0.: hp-=dt*.5
	var fr_:float=0. if G.world.indoor(global_position+Vector3.UP) else G.night*.8+get_parent().chu*1.1; temp=move_toward(temp,36.6+(.9 if run else 0.)-fr_,dt*.012); leve=bolsa.peso(self)<=Bolsa.KG_MAX
	if bleed>0.: hp-=bleed*dt*.8
	elif food>50. and agua>50.: hp=minf(hp+dt*.12,100)
	if hp<=0.: die()
var tela_f:=0. # ângulo da lente na tela do inventário
var filme_y:=.95; var filme:=Vector3.ZERO # câmera de estúdio (ângulo, distância, altura) para filmar os testes
var salto:=0.; var re:=false; var virando:=false
var ar:=0; var ar_t:=0.; var ar_v:=3.35; var ar_n:="pulo"; var ar_p:=0.; var inc_t:=0.; var solto:=0.; var pis:=0 # no ar: 1 subindo/caindo, 2 aterrissando
var trans:=0.; var tr_t:=0.; var tr_a:=Vector3.ZERO; var tr_b:=Vector3.ZERO; var tr_h:=0.; var tr_sobe:=false; var tr_v:=0.; var tr_c:=Vector3.ZERO; var tr_d:=Vector3.ZERO; var tr_r:=0. # tr_c: face da cerca; tr_d: direção; tr_r: altura
func livre_em(p:Vector3,alt_:float)->bool:
	var c:=CapsuleShape3D.new(); c.radius=.27; c.height=alt_; var q:=PhysicsShapeQueryParameters3D.new(); q.shape=c; q.collision_mask=1; q.exclude=[get_rid()]; q.transform=Transform3D(Basis(),p+Vector3.UP*(alt_*.5+.04)); return get_world_3d().direct_space_state.intersect_shape(q,1).is_empty()
func rumo_de(w:Vector3)->Vector3: # direção do movimento, se for mais ou menos para onde se olha
	var d:=Basis(Vector3.UP,yaw)*Vector3.FORWARD; w.y=0.; return w.normalized() if w.length()>.6 and w.normalized().dot(d)>.62 else d
func sobe_degrau(w:Vector3,dt:float)->bool: # usa a direção pedida, não a velocidade (que já escorregou ao longo da guia)
	var mm:=w.normalized()*maxf(w.length()*dt,.09); var bt_:=KinematicCollision3D.new()
	if test_move(global_transform,mm,bt_) and bt_.get_normal().y<.65 and not test_move(global_transform,Vector3.UP*.42) and not test_move(global_transform.translated(Vector3.UP*.42),mm):
		var nh:=Vector3(bt_.get_normal().x,0,bt_.get_normal().z).normalized(); var cp:=bt_.get_position()-nh*.05; cp.y=global_position.y+.5
		var h:=ray(cp,Vector3.DOWN,.55,1)
		if h.is_empty() or h.normal.y<.7: h=ray(global_position+mm.normalized()*.36+Vector3.UP*.5,Vector3.DOWN,.55,1)
		if h and h.normal.y>.7 and h.position.y>global_position.y-.02: position.y+=maxf(h.position.y-position.y,0.)+.015; velocity.y=maxf(velocity.y,0.); return true
	return false
func cerca_adiante(w:Vector3)->int: # 1: obstáculo que dá para transpor chegando
	var d:=rumo_de(w); var h:=ray(global_position+Vector3.UP*.45,d,4.8,1); if h.is_empty() or h.normal.y>.5: return 0
	var t:=ray(global_position+Vector3.UP*2.1,d,h.position.distance_to(global_position)+.5,1); return 1 if t.is_empty() else 0
func tenta_transpor(w:=Vector3.ZERO)->bool: # cerca, mureta, janela baixa: passa por cima; caixa ou laje larga: sobe
	var d:=rumo_de(w); var hit:={}; var alc:=.85+minf(hs,4.)*.16
	for y in [.45,.75,1.05]:
		var h:=ray(global_position+Vector3.UP*y,d,alc+.3,1); if h and h.normal.y<.5 and (not hit or h.position.distance_to(global_position)<hit.position.distance_to(global_position)): hit=h
	if not hit: return false
	var bat:=Vector3(hit.position.x,global_position.y,hit.position.z); var topo:=-1e9
	for k in [.04,.10,.18]: var h:=ray(bat+d*k+Vector3.UP*2.6,Vector3.DOWN,2.25,1); if h: topo=maxf(topo,h.position.y)
	var rel:=topo-global_position.y; if rel<.40 or rel>2.12 or folego<8.+rel*8. or not livre_em(Vector3(bat.x,topo+.02,bat.z)-d*.1,.95): return false
	for k in [.62,.85,1.1,1.4]: # chão livre do outro lado
		var q:Vector3=bat+d*float(k); var h:=ray(Vector3(q.x,topo+.35,q.z),Vector3.DOWN,3.6,1)
		if h and h.normal.y>.6 and h.position.y<topo-.25 and livre_em(h.position,1.6): return comeca(h.position,topo,false,bat,d)
	var q:=bat+d*.5; var h:=ray(Vector3(q.x,topo+.4,q.z),Vector3.DOWN,.8,1)
	if h and absf(h.position.y-topo)<.2 and h.normal.y>.7 and livre_em(h.position,1.1): return comeca(h.position,topo,true,bat,d)
	return false
func comeca(p:Vector3,topo:float,sobe:bool,bat:Vector3,d:Vector3)->bool:
	tr_a=global_position; tr_b=p; tr_h=topo; tr_sobe=sobe; tr_v=hs; tr_c=bat; tr_d=d; tr_r=topo-tr_a.y; trans=(.92 if hs<2. else .72)+maxf(tr_r-.7,0.)*.78; if hs>2.6 and not sobe and tr_r<1.62: trans=clampf(Vector2(p.x-tr_a.x,p.z-tr_a.z).length()/(hs*.96),.46+maxf(tr_r-1.05,0.)*.45,trans) # correndo, a velocidade não cai
	if sobe and corpo.als: trans=1.12 if tr_r<1.3 else 1.75 # duração do Mantle do ALS
	tr_1=0.; if not sobe and corpo.als and hs<2.6 and tr_r>.62: tr_1=lerpf(.48,.72,smoothstep(.7,1.6,tr_r)); trans=tr_1+.52+sqrt(maxf(topo-p.y,.2)*.11)
	tr_g=0.
	for k in range(1,10):
		var hg:=ray(bat+d*(k*.1)+Vector3.UP*2.6,Vector3.DOWN,2.3,1)
		if hg and hg.position.y>topo-.22: tr_g=k*.1
		else: break
	tr_y0=yaw; tr_t=0.; folego-=7.+tr_r*6.; salto=.5; ar=0; ar_p=0.; velocity=Vector3.ZERO; say("pulo",-13); return true
var ar_als:=""; var ar_c:=0.; var tr_1:=0.; var tr_g:=0. # tr_1: tempo escalando a cerca com o Mantle do ALS antes de passar as pernas; tr_g: espessura
func sobe_n()->String: return ("n_mantle_1m_lh" if cur!="" else "n_mantle_1m_rh") if tr_r<1.3 else "n_mantle_2m"
func sobe_u(u:float)->float: return .44*(1.-pow(1.-clampf(u,0.,1.),1.35)) # sobe com força e chega ao alto quase parando
func transpoe(dt:float): # chega na cerca, apoia a mão, passa a bacia rente ao topo e solta do outro lado
	tr_t+=dt; var u:=clampf(tr_t/trans,0.,1.); var p:=tr_a; var alto:=smoothstep(.7,1.4,tr_r)
	if tr_sobe and corpo.als: var sb_:=corpo.als.subida(sobe_n(),u*.92); var fim_:=corpo.als.subida(sobe_n(),.92); p.y=lerpf(tr_a.y,tr_b.y,clampf(sb_.y/fim_.y,0.,1.)); var ex_:=smoothstep(.0,1.,clampf((sb_.x/fim_.x-.12)/.88,0.,1.)); p.x=lerpf(tr_a.x,tr_b.x,ex_); p.z=lerpf(tr_a.z,tr_b.z,ex_)
	elif tr_1>0.: # mãos no topo, o corpo sobe com o impulso das pernas; depois as pernas passam e ele cai do outro lado
		var pico:=tr_a.y+maxf(tr_r-.72,tr_r*.42); var C:=tr_c-tr_d*.24; var D:=tr_c+tr_d*(.26+tr_g)
		if tr_t<tr_1: var u1:=tr_t/tr_1; var s1:=corpo.als.subida(sobe_n(),sobe_u(u1)); var f1:=corpo.als.subida(sobe_n(),.44); p.y=lerpf(tr_a.y,pico,clampf(s1.y/maxf(f1.y,.01),0.,1.)); var k1:=smoothstep(0.,.7,u1); p.x=lerpf(tr_a.x,C.x,k1); p.z=lerpf(tr_a.z,C.z,k1)
		else:
			var u2:=clampf((tr_t-tr_1)/(trans-tr_1),0.,1.); var kd:=smoothstep(0.,.55,u2); var ke:=smoothstep(.40,1.,u2); p.x=lerpf(lerpf(C.x,D.x,kd),tr_b.x,ke); p.z=lerpf(lerpf(C.z,D.z,kd),tr_b.z,ke)
			p.y=pico+.06*sin(clampf(u2/.48,0.,1.)*PI) if u2<.48 else lerpf(pico,tr_b.y,pow(clampf((u2-.48)/.46,0.,1.),1.8))
	elif tr_sobe: p.y=lerpf(tr_a.y,tr_b.y,smoothstep(.10,.62,u)); var ex:=smoothstep(.30,.95,u); p.x=lerpf(tr_a.x,tr_b.x,ex); p.z=lerpf(tr_a.z,tr_b.z,ex)
	else:
		var pico:=tr_a.y+maxf(tr_r-.72,tr_r*.42); var r1:=lerpf(.42,.52,alto); var q0:=lerpf(.48,.62,alto)
		p.y=lerpf(tr_a.y,pico,smoothstep(lerpf(0.,.10,alto),r1,u)) if u<q0 else lerpf(pico,tr_b.y,pow(clampf((u-q0)/(.96-q0),0.,1.),1.7))
		var A:=Vector2(tr_a.x,tr_a.z); var C:=Vector2(tr_c.x-tr_d.x*.30,tr_c.z-tr_d.z*.30); var D:=Vector2(tr_c.x+tr_d.x*.28,tr_c.z+tr_d.z*.28); var E:=Vector2(tr_b.x,tr_b.z)
		var par:=A.lerp(C,smoothstep(0.,.34,u)).lerp(D,smoothstep(.38,.70,u)).lerp(E,smoothstep(.64,1.,u)); var h2:=A.lerp(E,u).lerp(par,maxf(alto*(1.-.8*smoothstep(2.8,4.6,tr_v)),.35*(1.-smoothstep(2.6,4.,tr_v)))); p.x=h2.x; p.z=h2.y
	var ant:=global_position; global_position=p; hs=Vector2(p.x-ant.x,p.z-ant.z).length()/dt; v_ant=(p-ant)/dt
	if u>=1.: trans=0.; velocity=tr_d*clampf(tr_v,.6,5.4)*((.5 if tr_v>2.5 else 0.) if tr_sobe else (.97 if tr_v>2.6 else .85)); landv=.10 if tr_sobe else .17; say("queda",-14.); ar=0; v_ant=velocity
func mola(x:Vector3,v:Vector3,k:float,c:float,dt:float)->Array: v+=(-x*k-v*c)*dt; return [x+v*dt,v]
func _process(dt:float):
	if dead: morto(minf(dt,.05)); return
	if voo: voa_cam(minf(dt,.05)); return
	if quer!="" and acao=="":
		if quer!=cur: equip(quer)
		quer=""
	dt=minf(dt,.05); busy=maxf(busy-dt,0); cool-=dt; var ok:=not frozen and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED and deitado<=0.; var arm:=cur!=""; var g:Dictionary=GUN[cur] if arm else {}
	var correndo:=smoothstep(.45,.9,corre_t)*float(hs>2.)
	ads=move_toward(ads,1. if ok and arm and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT) and mv.modo=="" and trans<=0. and acao in ["","ferrolho"] and correndo<.4 else 0.,dt*(2.6 if arm and g.peso>.8 else 4.))
	var fora:=third or filme.y>0.; t_tiro+=dt; if ok and arm and Input.is_action_just_pressed("tiro"): pede=true
	if not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and (not fora or aponta<=.05 or cool>0.): pede=false
	var quer_ap:=arm and mv.modo=="" and (ads>.05 or pede or t_tiro<1.3 or (ok and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and correndo<.3)); aponta=move_toward(aponta,1. if quer_ap else 0.,dt*(4.2 if quer_ap else 2.)/(1. if not arm else lerpf(.8,1.15,(g.peso-.5)/.75)))
	if ok and arm and mv.modo=="" and cool<=0. and acao=="" and correndo<.3 and ((g.auto and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)) or pede) and (aponta>.9 or not fora) and (bt<=0. or bt>=1.): pede=false; shoot()
	if cartucho and cool<-.12 and not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT): ferrolho()
	if acao!="": anima(dt); arm=cur!=""; g=GUN[cur] if arm else {}
	corpo.gat=move_toward(corpo.gat,0.,dt*5.); corpo.coice*=exp(-9.*dt); corpo.impacto*=exp(-6.*dt); mv.quadro(dt); acao_k=move_toward(acao_k,1. if mv.modo=="rola" else 0.,dt*(6. if mv.modo=="rola" else 2.3))
	# molas em subpassos (estáveis a 30 fps)
	var pes:float=g.peso if arm else 1.
	for i in 3: var a:=mola(ang,angv,190./pes,17.,dt/3.); ang=a[0]; angv=a[1]; a=mola(pos,posv,260.,21.,dt/3.); pos=a[0]; posv=a[1]
	if devol>0. and t_tiro>.13: var dv_:=devol*(1.-exp(-5.*dt)); pit-=dv_; devol=devol-dv_ if devol>.0005 else 0.
	ang=ang.limit_length(.32); pit=clampf(pit+rec.y*dt*9.,-1.4,1.4); yaw+=rec.x*dt*9.; rec=rec.lerp(Vector2.ZERO,1.-exp(-9.*dt)); shake=maxf(shake-dt*3.2,0); landv=lerpf(landv,0,1.-exp(-6.*dt)); baixa=lerpf(baixa,1. if trans>0. else correndo,1.-exp(-6.*dt))
	# corpo segue o olhar; parado, os pés só viram quando o tronco passa do limite
	var vl:=velocity.rotated(Vector3.UP,-yaw); var quadr:=0.; if hs>.3 and trans<=0.: # quadril aponta para o movimento; o tronco continua no olhar
		var th:=atan2(vl.x,-vl.z); if re and absf(th)<1.35: re=false
		elif not re and absf(th)>1.85: re=true
		quadr=clampf(wrapf(th-PI,-PI,PI) if re else th,-lerpf(.80,1.18,smoothstep(1.9,2.4,hs)),lerpf(.80,1.18,smoothstep(1.9,2.4,hs)))*lerpf(1.,.55,cro)*lerpf(1.,.7,ads)
		if corpo.als: quadr=clampf(th,-.96,.96)*smoothstep(2.0,2.6,hs)*(1.-cro)*(1. if absf(th)<1.05 else 0.) # andando, as pernas já sabem ir em seis direções; correndo na diagonal o quadril vira
	var by0:=byaw; var dif:=wrapf(yaw-quadr-byaw,-PI,PI); if hs>.3 or absf(dif)>lerpf(.42,.25,bt) or ads>.3 or (fora and aponta>.3): virando=true
	if absf(dif)<.06: virando=false
	if virando: byaw+=clampf(dif*(1.-exp(-(9. if hs>.3 else 5.5)*dt)),-7.*dt,7.*dt)
	if absf(wrapf(yaw-byaw,-PI,PI))>.95: byaw=yaw-.95*signf(wrapf(yaw-byaw,-PI,PI))
	var gc:=mv.gira_corpo(); if not is_nan(gc): byaw=lerp_angle(by0,gc,1.-exp(-(13. if mv.modo=="rola" else 7.)*dt)); virando=false
	dif=wrapf(yaw-byaw,-PI,PI); if not is_nan(gc): dif=0.
	tron=lerpf(tron,dif,1.-exp(-16.*dt)) if absf(tron-dif)>.12 else dif; dif=tron; var giro:=0. if not is_nan(gc) else wrapf(byaw-by0,-PI,PI)/maxf(dt,.001)
	var fpos:=get_global_transform_interpolated().origin; if bt>.3:
		var fr:=Basis(Vector3.UP,byaw)*Vector3.FORWARD; var h1:=ray(fpos+fr*.7+Vector3.UP*.6,Vector3.DOWN,1.4,1); var h2:=ray(fpos-fr*.8+Vector3.UP*.6,Vector3.DOWN,1.4,1); incb=lerpf(incb,atan2(h1.position.y-h2.position.y,1.5) if h1 and h2 else 0.,1.-exp(-8.*dt))
	else: incb=lerpf(incb,0.,1.-exp(-8.*dt))
	corpo.bru=smoothstep(.42,.58,bt); var al_:=acel.rotated(Vector3.UP,-byaw); tomba=tomba.lerp((.45 if corpo.als else 1.)*Vector2(clampf(al_.z,-6.,6.)*.018,clampf(-al_.x,-6.,6.)*.022) if is_on_floor() and trans<=0. and bt<=0. and mv.modo=="" else Vector2.ZERO,1.-exp(-6.*dt)) # o corpo se inclina para arrancar, frear e fazer curva
	corpo.global_transform=Transform3D(Basis(Vector3.UP,byaw)*Basis(Vector3.RIGHT,incb+tomba.x)*Basis(Vector3.BACK,tomba.y),fpos); var pa:=(pit*.9 if third else maxf(pit*.9,-.22))*(1. if mv.modo=="" else 0.); corpo.pitch=lerpf(corpo.pitch,pa,1.-exp(-14.*dt)) if absf(corpo.pitch-pa)>.15 else pa; corpo.olhar=Vector2(clampf(wrapf(mv.olha.x+(wrapf(yaw-byaw,-PI,PI) if mv.modo=="escada" else 0.),-PI,PI),-1.15,1.15),clampf(mv.olha.y+(pit*.7 if mv.modo=="escada" else 0.),-.6,.6)) if mv.modo in ["","escada"] else corpo.olhar.lerp(Vector2.ZERO,1.-exp(-9.*dt)); corpo.tronco=dif
	if deitado>0.: corpo.toca("levanta",0.,1.35)
	else:
		corpo.anda(velocity.rotated(Vector3.UP,-byaw),smoothstep(0.,1.,cro),giro,dt); var J_:Dictionary=corpo.J; fase=(corpo.fz-.23)*TAU; if not J_.has(ar_n) and ar_n!="als": ar_n="pulo"
		corpo.passa=trans>0. and not tr_sobe; corpo.topo=tr_h; corpo.face=tr_c; corpo.rumo=tr_d; var ua:=clampf(tr_t/maxf(trans,.01),0.,1.)
		corpo.apoio_k=smoothstep(.04,.20,ua)*(1.-smoothstep(.62,.76,ua)) if trans>0. and tr_r>.55 and not (tr_sobe and corpo.als) else 0.
		corpo.sobe_=trans>0. and tr_sobe and corpo.als!=null; if corpo.sobe_: corpo.apoio_k=smoothstep(.03,.12,ua)*(1.-smoothstep(.42,.60,ua))
		corpo.grossa=tr_g; corpo.deitando=bt>0.; var u2_:=clampf((tr_t-tr_1)/maxf(trans-tr_1,.01),0.,1.)
		if trans>0. and tr_1>0.: corpo.passa=tr_t>=tr_1; corpo.apoio_k=smoothstep(.06,.26,tr_t/tr_1)*(1.-smoothstep(.30,.50,u2_))
		if corpo.als and trans>0. and tr_sobe: ar_p=move_toward(ar_p,1.,dt*8.); corpo.acao_als(sobe_n(),ua*.92,ar_p); ar_n="als"
		elif corpo.als and ar==1 and trans<=0.: # pulo e queda do ALS; caindo de verdade entra o laço de queda
			ar_p=move_toward(ar_p,1.,dt*10.); var cai:=smoothstep(.55,.95,ar_t) if ar_n!="queda" else 1.; if ar_als=="": ar_als="n_%s_%s"%["jumprun" if hs>2.2 else "jumpwalk","lf" if corpo.fz<.5 else "rf"]
			corpo.acao_als(ar_als,clampf((ar_t+.05)/1.667,0.,1.),ar_p,"n_fallloop_fast" if velocity.y<-7. else "n_fallloop",fposmod(ar_t,1.),cai); ar_c=velocity.y
		elif corpo.als and ar==2 and trans<=0.:
			ar_als=""; ar_p=move_toward(ar_p,0.,dt*(4.2 if hs>1. else 2.4)); corpo.acao_als("n_land_heavy" if ar_c<-6. else "n_land_light",clampf(.10+ar_t/1.1667,0.,1.),smoothstep(0.,1.,ar_p)); if ar_p<=0.: ar=0; ar_n="pulo"; corpo.especial("pulo",0.,0.)
		elif corpo.als and corpo.als.ac_n!="" and trans<=0. and bt<=0.:
			ar_p=move_toward(ar_p,0.,dt*4.5); corpo.acao_als(corpo.als.ac_n,1.,smoothstep(0.,1.,ar_p))
			if ar_p<=0.: ar_n="pulo"; corpo.especial("pulo",0.,0.)
		elif trans>0. and tr_1>0.:
			ar_p=move_toward(ar_p,1.,dt*8.)
			if tr_t<tr_1: corpo.acao_als(sobe_n(),sobe_u(tr_t/tr_1),ar_p); ar_n="als"
			else:
				if ar_n!="salta": corpo.so_d=.30; corpo.so_t=-1.
				corpo.especial("salta",lerpf(.60,1.05,u2_),ar_p); corpo.passa_k=smoothstep(0.,.18,u2_); ar_n="salta"
		elif trans>0.: ar_p=move_toward(ar_p,1.,dt*7.); corpo.especial("salta",lerpf(.20,.62,lerpf(ua,smoothstep(.22,1.,ua),smoothstep(.7,1.4,tr_r)))*1.7,ar_p); corpo.passa_k=smoothstep(.04,.20,ua) if tr_v>2.6 else smoothstep(.20,.42,ua); ar_n="salta"
		elif ar==1: ar_p=move_toward(ar_p,1.,dt*10.); var u:=clampf((ar_v-velocity.y)/(2.*ar_v),0.,1.05); corpo.especial(ar_n,lerpf(J_[ar_n].sai-.04,J_[ar_n].cai,u) if ar_n!="salta" else 1.05,ar_p)
		elif ar==2: ar_p=move_toward(ar_p,0.,dt*(4.5 if hs>1. else 2.8)); corpo.especial(ar_n,J_[ar_n].cai+ar_t*1.1,smoothstep(0.,1.,ar_p)); ar=0 if ar_p<=0. else 2
		elif bt>0. and bt<1.: ar_p=0.; ar_n="pulo"; corpo.especial("deita",(1.-smoothstep(0.,1.,bt)*.97)*float(J_.deita.dur),pulso(bt,0.,.16,.80,1.))
		else: ar_p=move_toward(ar_p,0.,dt*4.); corpo.especial(ar_n,1.05+.2*(1.-ar_p) if ar_n=="salta" else float(J_[ar_n].cai),smoothstep(0.,1.,ar_p))
		corpo.chao=fpos.y; corpo.no_chao=move_toward(corpo.no_chao,1. if is_on_floor() and trans<=0. and position.y>-.5 and bt<=0. and mv.modo=="" else 0.,dt*7.)
	var sq:=saque() if arm else Vector2(0,1); corpo.saque=sq.x if arm else 0.; corpo.saque_k=sq.y; corpo.pr_q=1. if arm and (not fora or cro>.4 or t_tiro<6. or aponta>.05) else 0.; corpo.mi_q=0. if not arm else (smoothstep(0.,1.,aponta) if fora else smoothstep(0.,1.,ads)); corpo.corre_a=smoothstep(0.,1.,baixa) if arm else 0.
	corpo.passo(dt); corpo.tronco_(); incl=incl.lerp(Vector2(acel.rotated(Vector3.UP,-yaw).x,acel.rotated(Vector3.UP,-yaw).z),1.-exp(-5.*dt))
	# olho: altura firme + parte do balanço real da cabeça animada
	var hd:=corpo.mundo("head").origin-fpos; if cab==Vector3.ZERO: cab=hd
	cab=cab.lerp(hd,1.-exp(-1.8*dt)); var bal:=(hd-cab)*lerpf(.62,.22,ads); var alt:=lerpf(lerpf(lerpf(1.665,1.12,cro),.40,smoothstep(.12,.92,bt)),1.24,smoothstep(0.,1.,mv.k_agua)); bal*=(1.-.6*bt)*(.12 if fora else 1.) # de fora a câmera não segue a cabeça: seguia, e parecia que o tronco é que andava embaixo dela
	var tr:=G.tm; var fad:=clampf(1.-folego/100.,0.,1.); rfase+=dt*(1.5+fad*2.4)*(1.-prende*.85); respira(fad); var resp:=sin(rfase)*(.0022+.0075*fad)*(1.-prende*.9)
	var b:=Basis.from_euler(Vector3(pit+sin(tr*41.)*.010*shake+sin(fase*2.)*.0022*minf(hs,4.)*(1.-ads*.7)+resp*.35,yaw+cos(tr*33.)*.010*shake+sin(fase)*.0018*minf(hs,4.)*(1.-ads*.7),-incl.x*.0022+sin(fase)*.0035*minf(hs,4.)*(1.-ads)+sin(tr*27.)*.012*shake))
	if trans>0.: var ut:=sin(clampf(tr_t/trans,0.,1.)*PI); inc_t=lerpf(inc_t,ut,1.-exp(-10.*dt)) # inclina a cabeça ao passar
	else: inc_t*=exp(-7.*dt)
	b=b*Basis.from_euler(Vector3(-.13*inc_t,0,.075*inc_t))
	var olho:=fpos+Vector3(0,alt-landv+resp-.10*inc_t,0)+bal*(1.-smoothstep(0.,1.,acao_k))
	if acao_k>0.: var kr:=smoothstep(0.,1.,acao_k); var ur:=clampf(mv.t/1.17,0.,1.); olho.y-=lerpf(1.05,.75,float(third))*sin(ur*PI)*kr*(1. if mv.modo=="rola" else .3); b=b*Basis.from_euler(Vector3(-.42*sin(ur*TAU)*kr*(0. if third else 1.),0,(.10 if not third else .03)*sin(ur*PI)*kr)) # rolando: a câmera mergulha e acompanha, sem dar a cambalhota
	if mv.inc!=0.:
		var rd:=Basis(Vector3.UP,yaw)*Vector3.RIGHT; var q_:=.36*absf(mv.inc); var hl:=ray(olho,rd*signf(mv.inc),q_+.14,1); if hl: q_=maxf(hl.position.distance_to(olho)-.14,0.)
		if not third: olho+=rd*signf(mv.inc)*q_-Vector3.UP*.05*absf(mv.inc); b=b*Basis(Vector3.BACK,-.13*mv.inc)
	var bc:=b if mv.olha==Vector2.ZERO else Basis(Vector3.UP,mv.olha.x)*b*Basis(Vector3.RIGHT,mv.olha.y)
	if deitado>0.: var hh:=corpo.mundo("head"); var kd:=smoothstep(.0,1.2,deitado); olho=olho.lerp(hh.origin+Vector3.UP*.08,kd); b=Basis(b.get_rotation_quaternion().slerp(Quaternion(Vector3.UP,yaw)*Quaternion(Vector3.RIGHT,.35)*Quaternion(Vector3.BACK,.9),kd*.8))
	if third:
		var lv:=clampf(absf(mv.inc),0.,1.); ombro=lerpf(ombro,lerpf(.42,(.95 if mv.capa else .7)*signf(mv.inc),lv) if lv>.02 else .42,1.-exp(-7.*dt)); var sol:=clampf(absf(wrapf(mv.olha.x,-PI,PI))/1.2,0.,1.); var o:=olho+bc*Vector3(lerpf(ombro,signf(ombro)*.46,ads)*(1.-sol),.06,0); var back:=lerpf(lerpf(2.3,1.55,lv),1.05,ads)+.35*mv.k_agua; var t:=o+bc.z*back; var h:=ray(olho,(t-olho).normalized(),(t-olho).length()+.2,1); if h: t=olho+(t-olho).normalized()*maxf(h.position.distance_to(olho)-.2,.15)
		cam.global_transform=Transform3D(bc,t)
	else: cam.global_transform=Transform3D(bc,olho)
	if filme.y>0.: var cp:=fpos+Vector3(sin(filme.x)*filme.y,filme.z,cos(filme.x)*filme.y); cam.global_transform=Transform3D(Basis(),cp).looking_at(fpos+Vector3.UP*filme_y)
	if tela_f>0.: G.hud.tela.camera(cam,fpos)
	corpo.mostra(third or filme.y>0.)
	if not third and filme.y<=0. and deitado<=0. and mv.modo!="nada": # traz o pescoço para logo atrás da câmera
		var nk:=corpo.mundo("neck_01").origin; var des:=olho+Basis(Vector3.UP,yaw)*Vector3(0,-.175,.125+maxf(-pit-.25,0.)*.17); var dl:=des-nk; corpo.global_position+=Vector3(dl.x,clampf(dl.y,-.30,.30),dl.z)
	corpo.pes(dt); mancha.visible=mv.modo!="escada" and (mv.modo!="topo" or mv.t>.95)
	if arm:
		var e:=smoothstep(0.,1.,ads); var m:Vector3=g.mira; var hip:Vector3=g.hip; var q:Vector3=-m; if cur=="revolver": q=Vector3(-m.x,-m.y,-m.z)
		var an:=Vector3(sin(tr*.9)*.0035+sin(tr*2.3)*.0016,cos(tr*.7)*.0035,0)*(1.+fad*3.5)*(1.-prende*.92)*lerpf(1.,.55,cro)*lerpf(1.6,1.,e); var passo_:=minf(hs,4.)*(1.-e*.72)
		var p:=hip.lerp(q,e)+pos*lerpf(1.,.8,e)+Vector3(sin(fase)*.0042*passo_-incl.x*.0012,-absf(cos(fase))*.0050*passo_+resp*(.6-e*.35)-landv*.25,incl.y*.0012); var r:=Vector3(ang.x,ang.y,ang.z)+an+Vector3(cos(fase*2.)*.0035*passo_,sin(fase)*.0045*passo_,sin(fase)*.006*passo_-incl.x*.005)
		r+=Vector3(.015,.045,-.05)*(1.-e); var cu_:=1. if cur=="revolver" else 0.; p+=Vector3(.035,.035,-.095).lerp(Vector3(.045,-.035,.055),cu_)*baixa; r+=(Vector3(-.20,.80,.20) if cur!="mosin" else Vector3(-.24,.40,.12)).lerp(Vector3(-.42,.20,.10),cu_)*baixa; p+=Vector3(.012,-.028,.045)*cu_*(1.-e)*smoothstep(.3,1.6,hs)*(1.-baixa)*(1.-smoothstep(.3,.9,-pit)); var rc_:=pulso(at,0.,.35,adur-.4,adur) if acao=="recarga" else 0.; corpo.junto=cu_*(1.-rc_) # revólver correndo: uma mão só, junto do corpo # arma cruzada no peito ao correr
		var ax:=apoio(); p+=ax[0]; r+=ax[1]
		var pv:Vector3=Vector3(0,.03,.12) # gira em torno do ombro/punho
		var L:=Transform3D(Basis.from_euler(r),p+pv-Basis.from_euler(r)*pv); corpo.alvo=Transform3D(b.orthonormalized(),olho)*L; corpo.ik=1.
		if fora:
			if acao=="recarga" and cur=="ak": ax=[Vector3(0,.02,-.045)*pulso(at,0.,.35,adur-.4,adur),ax[1]*.4]
			if acao=="recarga" and cur=="mosin": ax=[ax[0]*.3+Vector3(0,.02,-.02)*pulso(at,0.,.35,adur-.4,adur),ax[1]*.4]
			corpo.alvo=arma_fora(b,ax,passo_,an)
		if acao_k>0.: var ka:=smoothstep(0.,1.,acao_k); corpo.alvo=corpo.alvo.orthonormalized().interpolate_with(corpo.arma_na_mao(),ka); corpo.ik=1.-ka
		if mv.k_costas>0.: corpo.saque=maxf(corpo.saque,ease_(mv.k_costas)); corpo.saque_k=minf(corpo.saque_k,1.-smoothstep(.72,1.,mv.k_costas))
	else: corpo.ik=0.; corpo.saque=0.
	corpo.leva_costas(guns.keys().filter(func(n): return n!=cur and GUN.has(n))); corpo.pose(); var lun:=arm and cur=="mosin"; G.hud.luneta=smoothstep(.86,1.,ads) if lun and not third else 0.
	if corpo.arma: corpo.arma.visible=G.hud.luneta<.5; corpo.visible=G.hud.luneta<.5 or third
	else: corpo.visible=true
	if not third and filme.y<=0. and mv.modo=="rola": corpo.visible=false
	var fv:float=G.cfg.fov; if arm: fv=lerpf(fv,2.*rad_to_deg(atan(tan(deg_to_rad(fv*.5))/g.zoom)),(G.hud.luneta if g.zoom>2. else smoothstep(0.,1.,ads)))
	cam.fov=lerpf(fv+corre_t*1.5*(1.-ads),fv-1.5,prende*ads); if tela_f>0.: cam.fov=tela_f
	cam.near=.03
	flash=maxf(flash-dt*17.,0); if arm: G.fx.fio(corpo.alvo*(g.boca as Vector3),dt)
	var bo:Vector3=corpo.alvo*(g.boca as Vector3) if arm else cam.global_position; RenderingServer.global_shader_parameter_set("g_mz",Vector4(bo.x,bo.y,bo.z,flash*2.6))
	var fo:=cam.global_position+b*Vector3(.18,-.16,0) if not third else olho+b*Vector3(.2,-.1,-.4)
	RenderingServer.global_shader_parameter_set("g_fl_pos",Vector4(fo.x,fo.y,fo.z,1.5 if fl else 0.)); RenderingServer.global_shader_parameter_set("g_fl_dir",-b.z)
	if tela_f>0. and G.night>.2 and not fl: var ct:=cam.global_position; RenderingServer.global_shader_parameter_set("g_fl_pos",Vector4(ct.x,ct.y,ct.z,.5*G.night)); RenderingServer.global_shader_parameter_set("g_fl_dir",-cam.global_basis.z) # à noite a tela do inventário tem uma luz fraca para se ver
	cor.volume_db=linear_to_db(clampf((45.-hp)/60.+prende*.12,.0001,.6))
	confere_mira(); G.world.follow(cam.global_position); interact(dt,olho,-b.z)
static func pulso(t:float,a:float,b:float,c:float,d:float)->float: return smoothstep(a,b,t)*(1.-smoothstep(c,d,t))
func apoio()->Array: # deslocamento da arma durante as ações
	if acao=="recarga": var v:=pulso(at,0.,.35,adur-.4,adur); return [(Vector3(-.03,-.015,.045) if cur=="revolver" else Vector3(-.05,.055,-.05) if cur=="ak" else Vector3(-.05,-.075,-.035))*v,Vector3(.20,.12,.34 if cur!="revolver" else -.25)*v]
	if acao=="ferrolho": var v:=pulso(at,.05,.3,.85,1.2); return [Vector3(0,-.012,.012)*v*(1.-ads*.5),Vector3(-.018,-.02,.10*(1.-ads*.6))*v]
	return [Vector3.ZERO,Vector3.ZERO]
const POSE:={ # arma vista de fora, a partir da base do pescoço: [posição, giro] — pronta (baixa, coronha perto do ombro) e corrida (cruzada no peito)
"longa":[Vector3(.135,-.345,-.215),Vector3(-.50,.50,.10),Vector3(.115,-.335,-.265),Vector3(.52,1.02,-.10)],
"curta":[Vector3(.085,-.40,-.215),Vector3(-.80,.30,0.),Vector3(.115,-.36,-.175),Vector3(-.55,.55,0.)]}
var fora_y:=0.; var tron:=0.; var tomba:=Vector2.ZERO; var tr_y0:=0.
var mir_z:=float(G.args.get("mirz",".11")); var mir_x:=float(G.args.get("mirx",".03")) # visto de fora a coronha encosta no ombro
func arma_fora(b:Basis,ax:Array,ps:float,an:Vector3)->Transform3D: # em terceira pessoa a arma mora no corpo, não na câmera
	var P:Array=POSE["curta" if cur=="revolver" else "longa"]; var N:=corpo.mundo("neck_01").origin; var B:=Basis(Vector3.UP,byaw+wrapf(yaw-byaw,-PI,PI)*.85*(1.-smoothstep(0.,1.,mv.capa_k))); var k:=smoothstep(0.,1.,baixa)
	var q:=Basis.from_euler(P[1]).get_rotation_quaternion().slerp(Basis.from_euler(P[3]).get_rotation_quaternion(),k); var o:Vector3=(P[0] as Vector3).lerp(P[2],k)
	o+=Vector3(sin(fase)*.006*ps,-absf(cos(fase))*.004*ps,0); q=q*Quaternion(Vector3.UP,sin(fase)*.018*ps)*Quaternion(Vector3.RIGHT,cos(fase*2.)*.010*ps)
	var solta:=Transform3D(B*Basis(q),N+B*o); if corpo.als and corpo.als.ov>.01: solta=corpo.arma_als().interpolate_with(solta,1.-smoothstep(0.,1.,corpo.als.ov))
	if acao=="recarga" and cur=="revolver": solta=solta.orthonormalized().interpolate_with(Transform3D(B*Basis.from_euler(Vector3(.10,.45,.10)),N+B*Vector3(.04,-.30,-.36)),pulso(at,0.,.45,adur-.45,adur)) # recarrega na frente do peito
	var hb:=corpo.mundo("head").origin; var fw:=Basis(Vector3.UP,yaw)*Vector3.FORWARD
	var olho_:=hb+Vector3.UP*.075+fw*(.09+.02*sin(pit))+Basis(Vector3.UP,yaw)*Vector3(.028+(.0 if cur=="revolver" else mir_x),0,0); var m:Vector3=GUN[cur].mira; var mir:=Transform3D(b.orthonormalized()*Basis.from_euler(ang+an),olho_)*Transform3D(Basis(),Vector3(-m.x,-m.y-.025,-m.z-(.16-mir_z if cur=="mosin" else .07-mir_z if cur=="ak" else .02))+pos)
	if bt>.5: var kb:=smoothstep(.5,1.,bt); solta=Transform3D(B*Basis.from_euler(Vector3(incb,.10,.12)),N+B*Vector3(.13,-.205,-.36)); solta=solta if kb>=1. else Transform3D(B*Basis(q),N+B*o).interpolate_with(solta,kb)
	corpo.recar=pulso(at,0.,.40,adur-.45,adur) if acao=="recarga" and cur=="revolver" and corpo.quem=="homem" else 0.; var e:=smoothstep(0.,1.,aponta)*(1.-corpo.recar); return solta.orthonormalized().interpolate_with(mir.orthonormalized(),e)*Transform3D(Basis.from_euler(ax[1]),ax[0])
func ferro(t:float): # t 0..1: ergue, puxa, empurra, baixa
	var r:=pulso(t,.0,.18,.80,1.); var x:=pulso(t,.20,.42,.56,.78)*.092; var M:=Vector3(0,0,x); corpo.peca("ferrolho",M); corpo.peca("manivela",M,Vector3(0,0,r*1.25))
	var R:=Basis(Vector3.BACK,r*1.25); var knob:Vector3=corpo.base["manivela"].origin+M+R*Vector3(.034,-.036,.0); corpo.mao_d=Corpo.palma([knob+Vector3(.022,.012,.012),Vector3(-.50,.12,-.86),Vector3(-.40,.90,.22)])
func anima(dt:float):
	at+=dt; var fim:=at>=adur
	match acao:
		"troca":
			if feito==0 and at>=(sai_t if prox!="" else adur-.001): feito=1; cur=prox; corpo.pega(cur); cartucho=false; if cur!="": say("saca",-8,.9)
		"ferrolho":
			var t:=clampf((at-.14)/.92,0.,1.); corpo.mix_d=pulso(at,.0,.16,1.05,1.24); ferro(t)
			if feito==0 and t>.44: feito=1; cartucho=false; var T:=corpo.alvo; G.fx.casing(T*(GUN.mosin.janela as Vector3),T.basis*Vector3(1.5,1.7,.7)+velocity,1.35)
		"recarga":
			var g:Dictionary=GUN[cur]
			if cur=="mosin": # um cartucho por vez
				var a:=smoothstep(.1,.5,at); var f:=smoothstep(adur-.55,adur-.1,at); ferro(.50*a+.5*f); corpo.mix_d=pulso(at,0.,.15,adur-.15,adur); if at>.6 and at<adur-.6: var c:=fmod(at-.6,.62)/.62; var k:=sin(c*PI); corpo.mao_d=Corpo.palma([Vector3(.078,.100,-.012)+Vector3(.06,-.05,.09)*(1.-k),Vector3(-.80,-.16,-.58),Vector3(-.56,.18,.80)]) # mão vem da direita, palma para baixo: antebraço e punho em linha
				if at>.6 and feito<int((at-.6)/.62+.35) and guns[cur]<g.mag and inv.get(g.ammo,0)>0 and at<adur-.3: feito+=1; guns[cur]+=1; add(g.ammo,-1); say("pega",-10,1.25)
				cartucho=false
			elif cur=="ak":
				var sai:=smoothstep(.45,.85,at); var vol:=smoothstep(1.25,1.75,at); var d:=sai*(1.-vol); corpo.peca("carregador",Vector3(-.10,-.17,.02)*d,Vector3(-.45,0,0)*minf(d*2.5,1.)); corpo.mao_e=Transform3D(Basis.from_euler(Vector3(-.45,0,0)*minf(d*2.5,1.)),corpo.base["carregador"].origin+Vector3(-.10,-.17,.02)*d)*Corpo.palma([Vector3(-.029,-.105,.040),Vector3(.62,.22,-.75),Vector3(-.15,.97,.15)]); # palma na frente do carregador, dedos dando a volta; a mão anda e gira junto com ele
				corpo.mix_e=pulso(at,.05,.4,2.0,2.3)
				var x:=pulso(at,2.35,2.5,2.55,2.62)*.085; corpo.peca("ferrolho",Vector3(0,0,x)); corpo.mao_d=Corpo.palma([corpo.base["ferrolho"].origin+Vector3(.03,.0,.012+x),Vector3(-.4,-.1,-.9),Vector3(-.3,.9,.1)]); corpo.mix_d=pulso(at,2.1,2.33,2.62,2.85)
				if feito==0 and at>1.75: feito=1; var n:=mini(g.mag-guns[cur],inv.get(g.ammo,0)); guns[cur]+=n; add(g.ammo,-n); angv.x+=.8
			else:
				var ab:=pulso(at,.3,.6,2.8,3.1); for q in ["tambor","balas"]: corpo.peca(q,Vector3(-.034,-.012,.0)*ab,Vector3(0,0,.5)*ab)
				if corpo.pecas.has("balas"): corpo.pecas["balas"].visible=not(at>1.05 and at<1.95)
				corpo.mao_e=Corpo.palma([Vector3(-.062,.05,.02+.10*pulso(at,1.2,1.5,1.6,1.9))+Vector3(-.03,-.16,.06)*pulso(at,1.1,1.45,1.5,1.85),Vector3(.55,.15,-.8),Vector3(.0,.98,.1)]); corpo.mix_e=pulso(at,.1,.4,3.0,3.4)
				if feito==0 and at>.95: feito=1; var T:=corpo.alvo; for i in g.mag-guns[cur]: G.fx.casing(T*Vector3(-.03+i*.004,.04,.03),T.basis*Vector3(-.4,-.3,.6+i*.06)+velocity)
				if feito==1 and at>1.95: feito=2; var n:=mini(g.mag-guns[cur],inv.get(g.ammo,0)); guns[cur]+=n; add(g.ammo,-n)
	if fim:
		if acao!="troca" and corpo.arma: for q in corpo.pecas: corpo.peca(q); corpo.pecas[q].visible=true
		acao=""; at=0.; busy=0.; corpo.mix_d=0.; corpo.mix_e=0.
func interact(dt:float,o:Vector3,d:Vector3):
	var best:Object=null; var bs:=.0
	if not frozen:
		for it in G.items+G.world.moveis.perto(o):
			var v:Vector3=it.p-o; var l:=v.length()
			if l<2.3:
				var s:=v.normalized().dot(d)-l*.02
				if s>maxf(bs,.80) or (l<1. and s>maxf(bs,.5)): bs=s; best=it
	if best!=aim_n: hold=0.
	aim_n=best; G.hud.prompt(best,hold)
	if best and Input.is_physical_key_pressed(KEY_E):
		hold+=dt
		if hold>=best.t: hold=-.35; best.act()
	elif hold>0.: hold=0.
