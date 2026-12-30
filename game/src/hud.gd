class_name HUD extends Control
# Interface toda desenhada à mão: ícones redondos no canto, menus só em tipografia.
var f1:Font=load("res://a/font/BarlowSemiCondensed-Medium.ttf"); var f2:Font=load("res://a/font/BarlowSemiCondensed-SemiBold.ttf"); var f3:Font=load("res://a/font/BarlowCondensed-Bold.ttf")
const INK:=Color(.90,.91,.88); const DIM:=Color(.90,.91,.88,.55); const GRN:=Color(.52,.76,.36); const AMB:=Color(.90,.66,.24); const RED:=Color(.86,.25,.17)
var mode:="carga"; var sel:=0; var ents:Array=[]; var rects:Array=[]; var back:="menu"; var fade:=1.; var load_p:=0.; var load_s:=""
var aim:Object=null; var hold:=0.; var msg:="" ; var msgt:=0.; var hits:Array=[]; var mk:=0.; var obj:=""; var objt:=0.; var thumbs:={}; var mapt:Texture2D; var bar:=0.; var barmax:=0.; var hurtv:=0.; var stats:=""; var sub_:="" ; var subt:=0.; var hovx:={}
signal pick(id:String)
var m:Node; var gelo:=Gelo.new(self); var pn:=Painel.new(self) # painel: opções e administrador
var luneta:=0.; var mun:=""; var munt:=0.; var lun_t:ImageTexture
func lun_tex()->ImageTexture: # máscara da luneta: borda macia e sombra de paralaxe
	var s:=384; var i:=Image.create(s,s,false,Image.FORMAT_LA8)
	for y in s: for x in s: var r:=Vector2(x-s*.5,y-s*.5).length()/(s*.5); i.set_pixel(x,y,Color(0,0,0,clampf(smoothstep(.90,.975,r)+smoothstep(.45,1.,r)*.45,0,1)))
	return ImageTexture.create_from_image(i)
func desenha_luneta(W:float,H:float):
	if lun_t==null: lun_t=lun_tex()
	var R:=H*.485; var p:=G.player; var d:=Vector2(p.ang.y,-p.ang.x)*H*.55 if p else Vector2.ZERO; var c:=Vector2(W,H)*.5+d; var B:=Color(0,0,0); var K:=Color(.02,.02,.02,.96)
	draw_texture_rect(lun_t,Rect2(c-Vector2(R,R),Vector2(R,R)*2),false); draw_rect(Rect2(0,0,maxf(c.x-R+1,0),H),B); draw_rect(Rect2(c.x+R-1,0,W,H),B); draw_rect(Rect2(0,0,W,maxf(c.y-R+1,0)),B); draw_rect(Rect2(0,c.y+R-1,W,H),B)
	draw_colored_polygon([c+Vector2(-4,R*.97),c+Vector2(4,R*.97),c+Vector2(4,7),c+Vector2(0,0),c+Vector2(-4,7)],K); draw_rect(Rect2(c.x-R*.97,c.y-3,R*.80,6),K); draw_rect(Rect2(c.x+R*.17,c.y-3,R*.80,6),K)
func _ready(): set_anchors_preset(PRESET_FULL_RECT); mouse_filter=MOUSE_FILTER_IGNORE; G.hud=self; add_child(gelo); process_mode=PROCESS_MODE_ALWAYS; mapt=G.raw("res://w/mapa.pngb") if FileAccess.file_exists("res://w/mapa.pngb") else null
func toast(s:String): msg=s; msgt=2.6
func goal(s:String): obj=s; objt=9.
var plc:=""; var plct:=0.
func lugar(s:String): plc=s; plct=6.
func radio(s:String): sub_=s; subt=3.+s.length()*.065
func prompt(o,h:float): aim=o; hold=maxf(h,0.)
func mark(): mk=.12
func hit(p:Vector3): hits.append([p,1.]); hurtv=1.
func death(): await get_tree().create_timer(3.6).timeout; open("morte")
func open(m:String):
	if m in ["gelo","cria"] and mode=="jogo": luneta=0.
	if m=="gelo": gelo.liga()
	elif m!="cria": gelo.desliga()
	mode=m; sel=0; rects=[]; hovx={}; get_tree().paused=m in ["pausa","cria"] or gelo.on
	match m:
		"menu": ents=([["cont","Continuar"]] if FileAccess.file_exists("user://save.json") else [])+[["novo","Nova partida"],["opc","Opções"],["sair","Sair"]]
		"pausa": ents=[["volta","Voltar ao jogo"],["opc","Opções"],["menu","Salvar e ir ao menu"],["sair","Salvar e sair"]]
		"gelo": ents=gelo.itens()
		"opc","adm","cria": ents=[]; pn.monta(m)
		"morte": ents=[["cont" if FileAccess.file_exists("user://save.json") else "novo","Tentar de novo"],["menu","Menu"]]
		"fim": ents=[["menu","Menu"]]
		_: ents=[]
	var ui:=m!="jogo"; Input.mouse_mode=Input.MOUSE_MODE_VISIBLE if ui else Input.MOUSE_MODE_CAPTURED
	if G.player: G.player.frozen=ui
func act(i:int):
	if i<0 or i>=ents.size(): return
	var e:Array=ents[i]; blip("ui_click")
	match e[0]:
		"opc": back=mode; open("opc")
		_ when mode=="gelo": gelo.faz(e[0])
		_: pick.emit(e[0])
func blip(n:String): var a:=AudioStreamPlayer.new(); a.stream=G.snd(n); a.volume_db=-14; add_child(a); a.play(); a.finished.connect(a.queue_free)
func fecha(): # sai do painel e volta de onde veio
	G.save_cfg(); blip("ui_click"); open(back if mode=="opc" else "gelo" if gelo.on else "jogo")
func _input(e):
	if mode=="carga": return
	if e is InputEventKey and e.pressed and not e.echo and m and m.playing and G.player and not G.player.dead and e.physical_keycode in [KEY_F1,KEY_F2,KEY_F3] and mode in ["jogo","opc","adm"]:
		var q:="adm" if e.physical_keycode==KEY_F1 else "opc"; get_viewport().set_input_as_handled()
		if e.physical_keycode==KEY_F3: G.player.voa_liga(not G.player.voo); toast("Voo livre ligado" if G.player.voo else "Voo livre desligado")
		elif mode==q: fecha()
		else: back="jogo"; open(q); blip("ui_click")
		return
	if e is InputEventKey and e.pressed and not e.echo and m and m.playing and G.player and not G.player.dead and e.physical_keycode in [KEY_F4,KEY_F5] and mode in ["jogo","gelo","cria","opc","adm"]:
		var q:="gelo" if e.physical_keycode==KEY_F4 else "cria"; get_viewport().set_input_as_handled(); blip("ui_click")
		if mode==q: open("gelo" if q=="cria" and gelo.on else "jogo")
		else: open(q)
		return
	if mode=="gelo" and gelo.entrada(e): get_viewport().set_input_as_handled(); return
	if mode in ["opc","adm","cria"]: pn.entrada(e); return
	if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode in [KEY_TAB,KEY_M,KEY_ESCAPE]:
		var k:int=e.physical_keycode; get_viewport().set_input_as_handled()
		if mode=="jogo":
			if k==KEY_ESCAPE: get_tree().paused=true
			open({KEY_TAB:"inv",KEY_M:"mapa",KEY_ESCAPE:"pausa"}[k])
		elif mode in ["inv","mapa"]: open("jogo")
		elif mode=="pausa" and k==KEY_ESCAPE: pick.emit("volta")
		return
	if ents.is_empty(): return
	if e is InputEventMouseMotion:
		for i in rects.size(): if rects[i].has_point(e.position) and sel!=i: sel=i; blip("ui_hover")
	elif e is InputEventMouseButton and e.pressed and e.button_index==1:
		for i in rects.size(): if rects[i].has_point(e.position): sel=i
		if sel<rects.size() and rects[sel].has_point(e.position): act(sel)
	elif e is InputEventKey and e.pressed:
		match e.physical_keycode:
			KEY_UP,KEY_W: sel=posmod(sel-1,ents.size())
			KEY_DOWN,KEY_S: sel=posmod(sel+1,ents.size())
			KEY_ENTER,KEY_KP_ENTER,KEY_SPACE: if not e.echo: act(sel)
func _process(dt:float):
	if Engine.time_scale<1.: dt=minf(get_process_delta_time()/maxf(Engine.time_scale,.001),.05) if Engine.time_scale>0. else .03
	msgt-=dt; plct-=dt; objt-=dt; mk-=dt; subt-=dt; hurtv=maxf(hurtv-dt*1.3,0); fade=move_toward(fade,0. if mode!="carga" else 1.,dt*.9)
	for h in hits: h[1]-=dt*.9
	hits=hits.filter(func(h): return h[1]>0.)
	for i in ents.size(): hovx[i]=lerpf(hovx.get(i,0.),1. if i==sel else 0.,1.-exp(-16.*dt))
	queue_redraw()
func tx(f:Font,p:Vector2,s:String,z:int,c:Color,al:=HORIZONTAL_ALIGNMENT_LEFT,w:=-1.,sh:=.5): draw_string(f,p+Vector2(0,1.5),s,al,w,z,Color(0,0,0,sh*c.a)); draw_string(f,p,s,al,w,z,c)
func shade(x0:float,x1:float,a0:float,a1:float): var H:=size.y; draw_polygon(PackedVector2Array([Vector2(x0,0),Vector2(x1,0),Vector2(x1,H),Vector2(x0,H)]),PackedColorArray([Color(.015,.018,.02,a0),Color(.015,.018,.02,a1),Color(.015,.018,.02,a1),Color(.015,.018,.02,a0)]))
func spaced(f:Font,p:Vector2,s:String,z:int,c:Color,g:float)->float:
	for ch in s: tx(f,p,ch,z,c); p.x+=f.get_string_size(ch,0,-1,z).x+g
	return p.x
func _draw():
	var W:=size.x; var H:=size.y
	match mode:
		"carga":
			draw_rect(Rect2(0,0,W,H),Color(.02,.022,.024)); spaced(f3,Vector2(96,H-150),"DAYONE",96,INK,10); tx(f1,Vector2(100,H-104),load_s,20,DIM); draw_rect(Rect2(100,H-80,W-200,1),Color(1,1,1,.14)); draw_rect(Rect2(100,H-80,(W-200)*load_p,1),INK); return
		"jogo": play_(W,H)
		"cine": if luneta>.5: desenha_luneta(W,H)
		"inv": play_(W,H); inv_(W,H)
		"mapa": map_(W,H)
		"menu","pausa","morte","fim": menu_(W,H)
		"gelo": if not gelo.some: gelo_(W,H)
		"opc","adm","cria": if mode=="adm" and G.player: play_(W,H)
	if mode=="cria": alvo_(Vector2(W,H)*.5)
	if mode in ["opc","adm","cria"]: pn.desenha(W,H)
	if G.cfg.mfps and not mode in ["opc","adm","cria"] and not (mode=="gelo" and gelo.some): pn.medidor(Vector2(W-40,34))
	if fade>0.: draw_rect(Rect2(0,0,W,H),Color(.02,.022,.024,fade))
func alvo_(c:Vector2): # onde a peça vai cair
	draw_arc(c,9,0,TAU,28,Color(0,0,0,.5),3.4,true); draw_arc(c,9,0,TAU,28,INK,1.6,true); draw_circle(c,2,INK); if msgt>0.: tx(f2,c+Vector2(22,7),msg,20,Color(INK,clampf(msgt*2,0,1)))
func gelo_(W:float,H:float):
	shade(0,W*.42,.78,0.); tx(f3,Vector2(72,H*.30),"Universo congelado",58,INK); tx(f1,Vector2(74,H*.30+34),"Nada se mexe, só a sua câmera",21,DIM); var y:=H*.30+100; rects=[]
	for i in ents.size(): var k:float=hovx.get(i,0.); draw_rect(Rect2(74,y-20,2,26),Color(INK,k)); tx(f2,Vector2(74+k*16,y),ents[i][1],25,DIM.lerp(INK,k)); rects.append(Rect2(60,y-28,430,40)); y+=42
	tx(f1,Vector2(74,H-62),"Segure o botão direito para olhar    W A S D voar    Espaço sobe    Ctrl desce    Shift rápido",18,DIM); tx(f1,Vector2(74,H-36),"Roda do mouse: %s m/s    H esconde o menu    F4 descongela"%("%.1f"%gelo.vel).replace(".",","),18,DIM)
func mira_(p:Player,c:Vector2): # mira de terceira pessoa: abre com movimento e coice, fecha mirando
	if p.acao in ["troca","recarga"] or p.mv.modo!="" or p.trans>0. or p.dead: return
	var ab:=clampf(p.hs*2.4+p.corpo.coice*70.+p.angv.length()*5.,0.,26.); mirv=lerpf(mirv,6.+(1.-p.ads)*6.+ab,.35); var al:=lerpf(.50,.95,p.aponta); var g:=mirv; var L:=lerpf(13.,10.,p.ads)
	for d in [Vector2(1,0),Vector2(-1,0),Vector2(0,1),Vector2(0,-1)]: draw_line(c+d*(g-1.),c+d*(g+L+1.),Color(0,0,0,.55*al),4.); draw_line(c+d*g,c+d*(g+L),Color(1,1,1,al),2.)
	draw_circle(c,2.4,Color(0,0,0,.55*al)); draw_circle(c,1.4,Color(1,1,1,al))
	if p.mira_t: var q:=p.mira_q; for d in [Vector2(1,1),Vector2(1,-1)]: draw_line(q-d*6.,q+d*6.,Color(0,0,0,.6),4.,true); draw_line(q-d*5.,q+d*5.,RED,2.,true)
var mirv:=10.
func menu_(W:float,H:float):
	shade(0,W*.62,.86 if mode!="menu" else .72,0.)
	var y:=H*.36
	if mode=="menu": spaced(f3,Vector2(92,y),"DAYONE",168,INK,14); tx(f1,Vector2(102,y+44),"Porto Tauá, quarenta e sete dias depois",24,DIM)
	else: tx(f3,Vector2(96,y),{"pausa":"Pausa","morte":"Você morreu","fim":"Você saiu de Porto Tauá"}[mode],84,INK); if mode in ["morte","fim"]: tx(f1,Vector2(100,y+42),stats,22,DIM)
	y+=118; rects=[]
	for i in ents.size():
		var e:Array=ents[i]; var k:float=hovx.get(i,0.); var c:=DIM.lerp(INK,k); draw_rect(Rect2(100,y-22,2,28),Color(INK.r,INK.g,INK.b,k)); tx(f2,Vector2(100+k*18,y),e[1],30,c); rects.append(Rect2(80,y-32,420,46))
		y+=50
	if mode=="menu": tx(f1,Vector2(102,H-48),"2.8 beta",17,Color(1,1,1,.35))
func icon(c:Vector2,k:String,v:float):
	var col:=RED if v<.16 else AMB if v<.36 else GRN; var pul:=1. if v>.16 else .6+.4*sin(G.tm*7.); col.a=pul; draw_circle(c,21,Color(.02,.025,.02,.62)); draw_arc(c,20,-PI/2,-PI/2+TAU,40,Color(1,1,1,.10),2,true); draw_arc(c,20,-PI/2,-PI/2+TAU*clampf(v,0.001,1),40,col,2.2,true)
	match k:
		"vida": pl(c,[-11,0,-6,0,-3.5,-7,0,8,3.5,-4,5.5,0,11,0],col)
		"folego": pl(c,[-7,6,-1,0,-7,-6],col); pl(c,[1,6,7,0,1,-6],col)
		"comida": pl(c,[-6,-7,6,-7,6,8,-6,8,-6,-7],col); pl(c,[-6,-3,6,-3],col); pl(c,[-6,4,6,4],col)
		"agua":
			var p:=PackedVector2Array()
			for i in 25: var a:=i/24.*TAU; p.append(c+Vector2(sin(a)*7.*sin(a*.5)*.95,-cos(a)*8.+1.))
			draw_polyline(p,col,1.8,true)
		"sangue": pl(c,[0,-9,0,-9.01],col); draw_circle(c+Vector2(0,3),5,col); pl(c,[-4.4,1,0,-8,4.4,1],col)
func pl(c:Vector2,a:Array,col:Color):
	var p:=PackedVector2Array(); for i in range(0,a.size(),2): p.append(c+Vector2(a[i],a[i+1]))
	draw_polyline(p,col,1.8,true)
func play_(W:float,H:float):
	var p:Player=G.player
	if p==null: return
	if p.voo:
		if mode!="jogo": return
		if msgt<=0.: tx(f1,Vector2(0,H-34),"W A S D voar    Espaço sobe    Ctrl desce    Shift rápido    roda do mouse: %d m/s    F1 menu    F3 pousar"%G.adm.vel,19,DIM,HORIZONTAL_ALIGNMENT_CENTER,W)
		else: tx(f1,Vector2(0,H-34),msg,22,INK,HORIZONTAL_ALIGNMENT_CENTER,W)
		return
	var c:=Vector2(W,H)*.5; var x:=46.
	if luneta>.5: desenha_luneta(W,H)
	for i in [["vida",p.hp/100.],["comida",p.food/100.],["agua",p.agua/100.],["folego",p.folego/100.]]:
		if i[0]=="folego" and p.folego>97.: continue
		icon(Vector2(x,H-44),i[0],i[1]); x+=52
	if p.bleed>0.: icon(Vector2(x,H-44),"sangue",.1)
	if p.cur!="":
		var g:Dictionary=p.GUN[p.cur]; var n:int=p.guns[p.cur]; var chv:=p.cur+str(n)
		if chv!=mun or p.acao!="": mun=chv; munt=2.6
		munt-=get_process_delta_time(); var al:=clampf(munt*2.,0,1)
		if al>0.: tx(f3,Vector2(W-250,H-34),str(n),46,Color(INK,al) if n>g.mag*.25 else Color(AMB,al),HORIZONTAL_ALIGNMENT_RIGHT,150); tx(f1,Vector2(W-90,H-34),str(p.inv.get(g.ammo,0)),24,Color(DIM,al)); tx(f1,Vector2(W-250,H-84),g.nome,18,Color(DIM,al),HORIZONTAL_ALIGNMENT_RIGHT,204)
	if p.third and p.cur!="" and mode=="jogo": mira_(p,c)
	if mk>0.: for d in [Vector2(1,1),Vector2(-1,1),Vector2(1,-1),Vector2(-1,-1)]: draw_line(c+d*5,c+d*10,Color(1,1,1,.85),1.6)
	if aim and mode=="jogo":
		var s:String=aim.label; var w:=f2.get_string_size(s,0,-1,22).x; var q:=Vector2(c.x-w*.5-18,c.y+92); draw_arc(q-Vector2(6,7),15,0,TAU,32,Color(1,1,1,.35),1.5,true); if hold>0.: draw_arc(q-Vector2(6,7),15,-PI/2,-PI/2+TAU*hold/aim.t,32,INK,2.4,true)
		tx(f2,q-Vector2(11.5,0),"E",20,INK); tx(f2,q+Vector2(18,0),s,22,INK)
	if msgt>0.: tx(f1,Vector2(0,H-120),msg,22,Color(INK.r,INK.g,INK.b,clampf(msgt*2,0,1)),HORIZONTAL_ALIGNMENT_CENTER,W)
	if plct>0.: var a:=clampf(minf(plct,6.-plct)*.9,0,1); tx(f3,Vector2(46,96),plc,58,Color(INK.r,INK.g,INK.b,a))
	if obj!="" and (objt>0. or mode=="inv"): var a:=1. if mode=="inv" else clampf(minf(objt,9.-objt)*1.5,0,1); tx(f1,Vector2(46,58),"Objetivo",17,Color(DIM.r,DIM.g,DIM.b,.6*a)); tx(f2,Vector2(46,86),obj,25,Color(INK.r,INK.g,INK.b,a))
	if subt>0.: tx(f1,Vector2(W*.2,H-190),sub_,25,Color(.93,.92,.84,clampf(subt,0,1)),HORIZONTAL_ALIGNMENT_CENTER,W*.6,.9)
	if barmax>0.: tx(f1,Vector2(0,52),"O motor está aquecendo",19,INK,HORIZONTAL_ALIGNMENT_CENTER,W); draw_rect(Rect2(c.x-170,66,340,2),Color(1,1,1,.2)); draw_rect(Rect2(c.x-170,66,340*(1.-bar/barmax),2),INK)
	for h in hits:
		var v:Vector3=h[0]-p.global_position; var a:=atan2(v.x,v.z)-p.yaw+PI; draw_arc(c,150,-PI/2-a-.32,-PI/2-a+.32,20,Color(RED.r,RED.g,RED.b,h[1]*.8),7,true)
	var lo:=maxf(hurtv*.5,clampf(.35-p.hp/100.,0,.35)*1.3)
	if lo>0.: var r:=Color(.28,.02,.01,lo); var z:=Color(.28,.02,.01,0); var e:=W*.26; draw_polygon([Vector2(0,0),Vector2(e,0),Vector2(e,H),Vector2(0,H)],[r,z,z,r]); draw_polygon([Vector2(W,0),Vector2(W-e,0),Vector2(W-e,H),Vector2(W,H)],[r,z,z,r])
func inv_(W:float,H:float):
	shade(W*.42,W,0.,.88); var p:Player=G.player; var x:=W-610.; var y:=96.; tx(f3,Vector2(x,y),"Mochila",54,INK); y+=46
	for g in p.guns: tx(f2,Vector2(x,y),p.GUN[g].nome,25,INK if g==p.cur else DIM); tx(f1,Vector2(x+300,y),"%d no carregador"%p.guns[g],20,DIM); tx(f1,Vector2(x+500,y),"tecla %d"%(p.ORDEM.find(g)+1),18,DIM); y+=34
	y+=18; var i:=0
	for k in p.inv:
		var cx:=x+(i%2)*285.; var cy:=y+(i/2)*104.; var t:Texture2D=thumbs.get(k)
		if t: draw_texture_rect(t,Rect2(cx-10,cy,96,96),false)
		tx(f2,Vector2(cx+94,cy+44),G.ITEMS[k][0],20,INK,0,186); tx(f1,Vector2(cx+94,cy+70),"%d   %s"%[p.inv[k],G.ITEMS[k][3]],17,DIM,0,190); i+=1
	if p.kills>0: tx(f1,Vector2(46,120),"%d infectados abatidos"%p.kills,19,DIM)
func map_(W:float,H:float):
	draw_rect(Rect2(0,0,W,H),Color(.02,.022,.024,.72)); if not mapt: return
	var s:=H-70.; var o:=Vector2((W-s)*.5,35); draw_texture_rect(mapt,Rect2(o,Vector2(s,s)),false); var P:=func(v:Vector3)->Vector2: return o+(Vector2(v.x,v.z)/1720.+Vector2(.5,.5))*s
	for m in G.marks: var q:Vector2=P.call(m[0]); draw_arc(q,11,0,TAU,24,Color(.62,.12,.08),2.6,true); draw_string(f2,q+Vector2(17,6),m[1],0,-1,19,Color(.42,.08,.05))
	var a:Vector2=P.call(G.player.global_position); var d:=Vector2(-sin(G.player.yaw),-cos(G.player.yaw)); var n:=Vector2(-d.y,d.x); draw_colored_polygon([a+d*13,a-d*7+n*7,a-d*3,a-d*7-n*7],Color(.1,.1,.1))
