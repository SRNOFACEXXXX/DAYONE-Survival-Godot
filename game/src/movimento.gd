class_name Movimento extends RefCounted
# Seletor de movimento: lê tecla + estado do corpo e escolhe a ação. As ações que tomam conta do corpo inteiro moram aqui (rolar, escada, nado, porta, quina, morte).
# Tabela que decide o clipe (documentada em docs/ANIMACOES.md)
const SETOR:=["f","fe","e","te","t","td","d","fd"] # de 45 em 45 graus, para a esquerda
var p:Player; var modo:="" # "" livre | rola | escada | topo | nada
var t:=0.; var clipe:=""; var dirw:=Vector3.ZERO; var v0:=0.; var rumo:=0.; var fixa:=false; var k_rola:=0.
var esc:Dictionary={}; var ey:=0.; var ev:=0.; var ent:=0.; var de:=Vector3.ZERO; var para:=Vector3.ZERO; var desce:=false; var fase:=0.
var quieto:=0.; var k_agua:=0.; var k_costas:=0.; var q_nado:=""
var inc:=0.; var lado:=1.; var alvo_l:=0.; var capa:=false; var capa_n:=Vector3.ZERO; var capa_k:=0.; var sai:=0.; var anc:=0.; var passo_f:=.42 # quina
var olha:=Vector2.ZERO; var olhando:=false
var porta_t:=-1.; var porta_p:=Vector3.ZERO; var livre_t:=0.
func _init(pl:Player): p=pl
func cl()->Clipes: return p.corpo.banco
func ocupado()->bool: return modo!=""
func mao_livre()->bool: return modo in ["","rola"]
# ---------- decisão da barra de espaço ----------
func espaco(w:Vector3,shift:bool)->bool: # cerca na frente: transpõe | Shift + direção: rola | senão: pulo normal (devolve false)
	if p.folego>10. and p.tenta_transpor(w): return true
	if shift and w.length()>.2 and p.folego>14. and p.bt<=0. and p.position.y>-.4: return rola(w)
	return false
func rola(w:Vector3)->bool:
	var d:=w.normalized(); var ang:=wrapf(atan2(-d.x,-d.z)-p.yaw,-PI,PI); var s:=posmod(roundi(ang/(PI*.25)),8); var n:=cl().nome("rola_"+SETOR[s]); if p.corpo.als and cl().C.has("als_rola"): n="als_rola"
	if n=="": return false
	var gir:=0. if n in ["rola_l","als_rola"] else s*PI*.25; if gir>PI: gir-=TAU
	modo="rola"; clipe=n; dirw=d; v0=maxf(p.hs,1.6); t=.10 if v0>2.4 else 0.; rumo=atan2(-d.x,-d.z)-gir; if n=="rola_l": t=.30
	if n=="als_rola": t=.16
	p.folego-=13.; p.salto=.35; p.say("pulo",-15.); p.corpo.mov(n,t,.16); p.ads=0.; return true
func fis_rola(dt:float,w:Vector3)->void:
	var C:=cl(); var D:float=C.dur(clipe); var rit:=lerpf(1.02,1.18,smoothstep(2.,4.5,v0)); t+=dt*rit; var u:=clampf(t/D,0.,1.); var quer_v:=minf(w.length(),4.6)
	var vc:=Vector2(C.veloc(clipe,t).x,C.veloc(clipe,t).z).length()*rit; var v:=lerpf(lerpf(v0,vc,.55),maxf(quer_v,1.2 if w.length()>.2 else .25),smoothstep(.55,1.,u)) # entra com a velocidade que tinha e sai com a que o jogador pede
	if w.length()>.3: dirw=dirw.slerp(w.normalized(),1.-exp(-1.6*dt)) if dirw.dot(w.normalized())>-.6 else dirw
	p.velocity.x=dirw.x*v; p.velocity.z=dirw.z*v; p.velocity.y-=9.8*dt; altura(.95)
	p.sobe_degrau(dirw*v,dt); p.move_and_slide(); p.hs=Vector2(p.velocity.x,p.velocity.z).length(); p.corpo.mov(clipe,t)
	if p.is_on_wall() and p.folego>10. and p.tenta_transpor(dirw*3.): fim(.2); k_rola=0.; return # encostou numa cerca: aproveita o embalo e passa
	if t>D*.42 and k_rola<.5: k_rola=1.; p.say("queda",-19.)
	var solta:=t>D*(.86 if w.length()>.2 else .96); var caiu:=not p.is_on_floor() and p.velocity.y<-3.4
	if solta or caiu: fim(.26); p.corre_t=1.35 if Input.is_physical_key_pressed(KEY_SHIFT) and w.length()>.3 else .2; p.velocity.x=dirw.x*v; p.velocity.z=dirw.z*v; k_rola=0.
func altura(h:float): (p.col.shape as CapsuleShape3D).height=h; p.col.position.y=h*.5
func fim(mist:=.25): var modo_ant:=modo; modo=""; clipe=""; t=0.; p.corpo.mov("",0.,mist); p.salto=.18 if modo_ant!="rola" else .04; p.solto=0.; p.ar=0; p.ar_p=0.
# ---------- escada de parede ----------
const PASSO:=.286
func sobe(e:Dictionary,cima:bool): # e: {p: pé da escada, n: para fora da parede, h: altura do teto}
	if modo!="" or p.trans>0. or p.bt>0.: return
	esc=e; modo="escada"; desce=cima; ent=0.; de=p.global_position; p.velocity=Vector3.ZERO; ev=0.; rumo=atan2(e.n.x,e.n.z); ey=clampf(e.h-1.80,0.,99.) if cima else 0.
	para=lugar_esc(); p.corpo.mov("escada",0.,.35); p.say("pega",-14.,.8); var d:=wrapf(p.yaw-rumo,-PI,PI); if absf(d)>1.9: p.yaw=rumo+d
func lugar_esc()->Vector3: return (esc.p as Vector3)+(esc.n as Vector3)*.42+Vector3.UP*ey
func fis_escada(dt:float,iv:Vector2,shift:bool):
	var a:=p.global_position; altura(1.7); var pede:=-iv.y
	if ent<1.:
		ent=minf(ent+dt/(.55 if not desce else .85),1.); var k:=smoothstep(0.,1.,ent); var q:=de.lerp(para,k); if desce: q.y=lerpf(de.y,para.y,smoothstep(.35,1.,ent)); var h2:=de.lerp(para,smoothstep(0.,.55,ent)); q.x=h2.x; q.z=h2.z
		p.global_position=q
	else:
		ev=move_toward(ev,pede*(1.55 if shift and p.folego>4. else .95),dt*(4. if absf(pede)>.1 else 5.5)); var ant:=floori(ey/PASSO); ey+=ev*dt; if floori(ey/PASSO)!=ant: p.say("passo_metal_%d"%(1+randi()%6),-19.,randf_range(.95,1.08))
		if absf(pede)<.1 and absf(ev)<.02: var al:=roundf(ey/PASSO)*PASSO; ey=lerpf(ey,al,1.-exp(-3.*dt)) # descansa com as mãos num degrau
		if shift: p.folego=maxf(p.folego-5.*dt,0.)
		if ey<=0. and ev<=0.: ey=0.; if pede<-.1: solta_esc(false); return
		if ey>=esc.h-1.80 and pede>.1: ey=esc.h-1.80; p.global_position=lugar_esc(); topo(); return
		p.global_position=lugar_esc()
		if Input.is_physical_key_pressed(KEY_SPACE) and not p.frozen: solta_esc(true); return
	fase=ey/(2.*PASSO); p.velocity=Vector3.ZERO; p.v_ant=(p.global_position-a)/dt; p.hs=0.; p.corpo.mov("escada",fase*cl().dur("escada"))
func solta_esc(pula:bool): var n:Vector3=esc.n; fim(.3); p.velocity=n*(1.6 if pula else .5)+Vector3.UP*(.6 if pula else 0.); p.salto=.5; p.reset_physics_interpolation() if false else null
func topo(): # do último degrau para cima da laje, com o clipe de quem se puxa
	if p.corpo.als: # mãos na beira da laje e o corpo sobe por cima dela: Mantle do ALS
		var n:Vector3=esc.n; var q:Vector3=(esc.p as Vector3)-n*.62; q.y=esc.p.y+esc.h+.02; fim(.22); p.comeca(q,esc.p.y+esc.h,true,Vector3(esc.p.x,p.global_position.y,esc.p.z)-n*.1,-n); return
	modo="topo"; t=0.; clipe=cl().nome("sobe_beira"); de=p.global_position; para=(esc.p as Vector3)-(esc.n as Vector3)*.62; para.y=esc.p.y+esc.h+.02; p.corpo.mov(clipe,0.,.3)
func fis_topo(dt:float):
	var a:=p.global_position; var D:float=cl().dur(clipe); var DT:=1.35; t+=dt; var u:=clampf(t/DT,0.,1.); var tc:=u*D*(.80 if clipe=="sobe_beira" else 1.)
	var q:=de; q.y=lerpf(de.y,para.y,smoothstep(0.,.66,u)); var k:=smoothstep(.30,.92,u); q.x=lerpf(de.x,para.x,k); q.z=lerpf(de.z,para.z,k); p.global_position=q; p.velocity=Vector3.ZERO; p.v_ant=(q-a)/dt; p.corpo.mov(clipe,tc)
	if u>=1.: p.v_ant=Vector3.ZERO; fim(.35)
# ---------- nado ----------
func fundo()->bool: return p.position.y<-.98 and G.world.h(p.position.x,p.position.z)<-1.25
func fis_nada(dt:float,iv:Vector2,shift:bool):
	altura(1.2); var forte:=shift and p.folego>5. and iv.length()>.2; var w:=Vector3(iv.x,0,iv.y).rotated(Vector3.UP,p.yaw)*(1.95 if forte else 1.05); var hv:=Vector3(p.velocity.x,0,p.velocity.z)
	var pu:=1.+.22*sin(t*TAU/maxf(cl().dur(q_nado),.5)*(2. if q_nado=="nada_f" else 1.)) if q_nado!="boia" and q_nado!="" else 1.; hv=hv.lerp(w*pu,1.-exp(-1.9*dt)) # cada braçada empurra
	p.velocity=Vector3(hv.x,lerpf(p.velocity.y,(-1.05+(.09 if q_nado=="nada_f" else 0.)+.025*sin(G.tm*1.7)-p.position.y)*3.,1.-exp(-9.*dt)),hv.z); p.move_and_slide(); p.hs=hv.length(); p.folego=clampf(p.folego+(-6. if forte else (3. if iv.length()<.1 else .5))*dt,0.,100.)
	var n:="boia" if p.hs<.38 else ("nada_f" if forte and p.hs>1.15 or q_nado=="nada_f" and p.hs>1.25 else "nada_peito"); var br0:=floori(t/maxf(cl().dur(q_nado),.5)*2.)
	if n!=q_nado: q_nado=n; t=0.; p.corpo.mov(n,0.,.5)
	t+=dt*(1. if n=="boia" else (clampf(p.hs/.95,.6,1.3) if n=="nada_peito" else clampf(p.hs/1.7,.7,1.4))); p.corpo.mov(n,t)
	if n!="boia" and floori(t/cl().dur(n)*2.)!=br0: p.say("passo_agua_%d"%(1+randi()%6),-15.,randf_range(.75,.95)); G.noise(p.global_position,5.)
	fixa=p.hs>.38; if fixa: rumo=atan2(-hv.x,-hv.z)
	if not fundo(): fim(.45); q_nado=""; fixa=false
# ---------- quina: Q espia para o lado livre; de costas na parede quando está encostado; botão direito sai e mira ----------
func quina(dt:float,iv:Vector2,quer:bool)->Vector2: # devolve a direção que sobra para andar
	var pode:=quer and p.is_on_floor() and p.trans<=0. and p.ar==0 and p.bt<.3 and p.hs<2.6
	if pode and alvo_l==0.: acha_lado(iv)
	if not pode: alvo_l=0.; capa=false
	inc=lerpf(inc,alvo_l,1.-exp(-7.5*dt)); if absf(inc)<.002: inc=0.
	var mira:=p.ads>.02 or p.aponta>.3; capa_k=move_toward(capa_k,1. if capa and not mira and p.hs<.5 else 0.,dt*2.6)
	if capa: # sai um passo da parede para atirar e volta quando solta
		var r:=Basis(Vector3.UP,p.yaw)*Vector3.RIGHT; var alvo_s:=(passo_f if mira else 0.)*lado; var dv:=clampf((alvo_s-sai)*7.,-2.1,2.1); sai+=(p.velocity.dot(r) if p.is_on_floor() else dv)*dt; p.empurra=r*dv
		if iv.length()>.3: capa=false; alvo_l=0.; anc=.5
		return Vector2.ZERO if capa else iv
	p.empurra=Vector3.ZERO; sai=0.; return iv
func acha_lado(iv:Vector2):
	var f:=Basis(Vector3.UP,p.yaw)*Vector3.FORWARD; var r:=Basis(Vector3.UP,p.yaw)*Vector3.RIGHT; var o:=p.global_position+Vector3.UP*lerpf(1.35,.85,p.cro); var ha:=p.ray(o,f,1.15,1); var melhor:=0.
	if iv.x!=0.: lado=signf(iv.x)
	if ha and ha.normal.y<.4:
		var liv:={}
		for s in [-1.,1.]: # desloca de lado até a vista ficar livre
			liv[s]=9.
			for d in [.35,.6,.85,1.1]:
				if p.ray(o,r*s,d+.1,1): break
				if p.ray(o+r*s*d,f,ha.position.distance_to(o)+1.4,1).is_empty(): liv[s]=d; break
		if liv[-1.]!=liv[1.]: lado=-1. if liv[-1.]<liv[1.] else 1.
		melhor=minf(liv[-1.],liv[1.]); capa=melhor<2. and ha.position.distance_to(o)<.95; capa_n=ha.normal; sai=0.; passo_f=clampf(melhor+.12,.35,1.25)
	else: # parede ao lado: espia para o lado de lá dela
		var e:=not p.ray(o,-r,.75,1).is_empty(); var d:=not p.ray(o,r,.75,1).is_empty(); if e!=d and iv.x==0.: lado=1. if e else -1.
	alvo_l=lado
# ---------- porta ----------
func empurra_porta(q:Vector3): porta_t=0.; porta_p=q
# ---------- a cada tique de física: devolve true quando a ação tomou conta ----------
func fisica(dt:float,iv:Vector2,shift:bool,w:Vector3)->bool:
	if porta_t>=0.: porta_t+=dt; if porta_t>1.1: porta_t=-1.
	if modo=="" and p.trans<=0. and fundo(): modo="nada"; q_nado=""; t=0.; p.deita(false); p.quer_bru=false; p.bt=0.; p.ar=0; p.say("passo_agua_1",-6.,.8)
	match modo:
		"rola": fis_rola(dt,w)
		"escada": fis_escada(dt,iv,shift)
		"topo": fis_topo(dt)
		"nada": fis_nada(dt,iv,shift)
		_: return false
	return true
# ---------- a cada quadro: o que o corpo e a câmera precisam saber ----------
func quadro(dt:float):
	k_agua=move_toward(k_agua,1. if modo=="nada" else 0.,dt*1.8); k_costas=move_toward(k_costas,1. if modo in ["nada","escada","topo"] else 0.,dt*1.9)
	var K:=Input.is_physical_key_pressed(KEY_ALT) and not p.frozen; olhando=K
	if not K: olha=olha.lerp(Vector2.ZERO,1.-exp(-9.*dt)); if olha.length()<.002: olha=Vector2.ZERO
	quieto=quieto+dt if modo=="" and p.cur=="" and p.acao=="" and p.hs<.05 and p.cro<.05 and p.bt<=0. and p.trans<=0. and p.is_on_floor() and porta_t<0. and inc==0. else 0.
	var c:=p.corpo
	c.pende=inc*(1.-capa_k*.6); c.degrau=modo=="escada"; c.beira=modo=="topo"
	if c.degrau: c.esc_p=esc.p; c.esc_n=esc.n; c.esc_f=fase; c.esc_y=ey; c.esc_k=smoothstep(0.,1.,ent) if not desce else smoothstep(.4,1.,ent)
	c.esc_k=c.esc_k if c.degrau else move_toward(c.esc_k,0.,dt*5.)
	var cp:="parede_e" if lado>0. else "parede" # de costas na parede, olhando para a ponta livre
	if modo=="" and capa_k>.05 and capa and not(p.ads>.02 or p.aponta>.3) and cl().nome(cp)!="": c.mov(cp,G.tm,.4)
	elif modo=="" and false and quieto>7. and cl().nome("espera")!="": c.mov("espera",quieto-7.,.9) # parado e de mãos livres: relaxa, troca o peso de perna
	elif modo=="" and c.mov_n=="espera": c.mov("",0.,.35)
	elif modo=="" and c.mov_n.begins_with("parede"): c.mov("",0.,.3)
	c.porta_k=0. if porta_t<0. else Player.pulso(porta_t,.0,.26,.62,1.05); c.porta_p=porta_p
func gira_corpo()->float: # para onde o corpo tem de olhar quando a ação manda; NAN = segue o olhar
	if modo=="rola" or modo=="escada" or modo=="topo": return rumo
	if modo=="nada" and fixa: return rumo
	if modo=="" and capa and capa_k>.0 and not(p.ads>.02 or p.aponta>.3): return atan2(-capa_n.x,-capa_n.z)
	return NAN
# ---------- morte ----------
func morre()->String:
	var n:="morre_costas"
	if p.bt>.5: n="morre_chao"
	elif p.cro>.5 or p.ult_dano<8.: n="morre_joelho"
	# morre_tiro saiu: acabava ajoelhado, com o quadril para cima
	modo="morto"; clipe=cl().nome(n); t=0.; return clipe
