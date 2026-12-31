class_name Tela extends Control
# Tela do Tab: personagem ao vivo no meio, chão e recipientes em quadradinhos, armas, acesso rápido e estado.
# Tudo é desenhado numa folha virtual de 756 de altura (ou 1344 de largura) e ampliado por s.
const AB:=["PERSONAGEM","INVENTÁRIO","CRIAÇÃO","BAÚ","MAPA","TAREFAS"]; const CE:=46.; const CHAO:=[6,14]
const INK:=Color(.93,.94,.92); const DIM:=Color(.78,.80,.79,.80); const AMB:=Color(.96,.66,.22); const TIT:=Color(.95,.86,.62); const LIN:=Color(1,1,1,.17); const FUN:=Color(.045,.052,.056,.80); const VERM:=Color(.88,.20,.15); const AZUL:=Color(.45,.74,.93)
# lugar do corpo: nome, lado, altura na tela, osso da linha, câmera (altura do olhar, distância)
const LUG:=[["cabeca","Cabeça",0,0,"head",1.62,1.25],["costas","Costas",0,1,"spine_03",1.30,1.9],["maos","Mãos",0,2,"hand_r",1.05,1.7],["cintura","Cintura",0,3,"pelvis",.98,1.6],["rosto","Pescoço",1,0,"neck_01",1.50,1.25],["tronco","Tronco",1,1,"spine_02",1.28,1.8],["pernas","Pernas",1,2,"calf_l",.62,2.2],["pes","Pés",1,3,"foot_l",.22,1.6]]
const ROUPA:={"homem":{"cabeca":["Boné",["ho_bone"],"Boné de lona. Protege do sol e da chuva fina."],"costas":["Mochila de trilha",["ho_mochila"],"Mochila grande de trilha, com garrafa do lado."],"maos":["Luvas",["ho_luvaD"],"Luvas de couro, firmes na arma."],"cintura":["Bolsas do cinto",["ho_bolsasD","ho_bolsasE"],"Bolsas de lona presas no cinto."],"tronco":["Camiseta e cinto",["ho_camisa","ho_mangaD","ho_mangaE"],"Camiseta de algodão. Os espaços são os das bolsas do cinto."],"pernas":["Calça cargo",["ho_calcaD","ho_calcaE"],"Calça de sarja com bolsos nas coxas e coldre na perna."],"pes":["Botas",["ho_botaD","ho_botaE"],"Botas de cano alto, de couro."]},
"sobrevivente":{"costas":["Mochila",["su_mochila"],"Mochila de lona com corda e cantil presos."],"maos":["Luvas",["su_luvaD"],"Luvas sem dedo, de couro."],"cintura":["Coldre",["su_coldre"],"Coldre de couro, sempre à mão."],"rosto":["Lenço",["su_lenco"],"Lenço de pano no pescoço."],"tronco":["Jaqueta",["su_troncoE","su_troncoD","su_jaquetaE","su_jaquetaD"],"Jaqueta remendada, com bolsos por dentro e por fora."],"pernas":["Calça",["su_calcaD","su_calcaE"],"Calça grossa de sarja, com bolsos."],"pes":["Botas",["su_botaD","su_botaE"],"Botas de couro com cadarço."]}}
const PADRAO:={"tronco":["Roupa de cima",[],"Bolsos da roupa."],"pernas":["Calça",[],"Bolsos da calça."],"costas":["Mochila",[],"Mochila."]}
static var mi:=11 # menor letra: 10 pontos reais, mesmo com a janela pequena
var h:HUD; var s:=1.; var VW:=1344.; var VH:=756.; var aba:=1; var ab2:=0; var on:=false; var ent:=0. # ent: entrada suave
var ms:=Vector2.ZERO; var rol:Array[float]=[0.,0.]; var pg:={}; var sob:={}; var clk:=0.; var clp=null; var lug:=""; var ang:=0.; var gira:=false; var chao:={}; var fot:={}; var tirando:=false; var guard:=[]; var pinta:=0.; var mudou:=[]
var cg:=Vector3(1.20,2.6,0.); var cv:CanvasItem; var of:=Vector2.ZERO; var esq:=Control.new(); var dir_:=Control.new(); var cima:=Control.new(); var sbs:={}
func _init(o:HUD): h=o
func _ready():
	set_anchors_preset(PRESET_FULL_RECT); mouse_filter=MOUSE_FILTER_IGNORE; visible=false
	for c in [esq,dir_,cima]: c.mouse_filter=MOUSE_FILTER_IGNORE; c.clip_contents=c!=cima; add_child(c)
	esq.draw.connect(func(): cv=esq; of=E_().position; d_chao(); cv=self; of=Vector2.ZERO)
	dir_.draw.connect(func(): cv=dir_; of=D_().position; (d_rec if ab2==0 else d_equip).call(); cv=self; of=Vector2.ZERO)
	cima.draw.connect(func(): cv=cima; d_cima(); cv=self)
	cv=self
# ---- abrir e fechar
func abre(a:int):
	aba=a; if on: return
	var p:=G.player; on=true; visible=true; ent=0.; pg={}; ang=0.; lug=""; chao.clear(); rol[0]=0.; rol[1]=0.; guard=[p.filme,p.filme_y]; p.acerta(); p.tela_f=34.; p.filme=Vector3(p.yaw+PI,2.7,1.45); cg=Vector3(1.20,2.8,0.)
	h.blip("ui_click")
func fecha():
	if not on: return
	on=false; visible=false; pg={}; var p:=G.player; if p: p.filme=guard[0]; p.filme_y=guard[1]; p.tela_f=0.
func camera(c:Camera3D,q:Vector3): # chamada pelo jogador no fim da câmera dele
	var p:=G.player; var al:=Vector3(1.20,2.6,0.)
	if aba==0:
		al=Vector3(.93,3.75,0.)
		for l in LUG: if l[0]==lug: al=Vector3(l[5],l[6],PI if lug=="costas" else 0.)
	cg=cg.lerp(al,1.-exp(-7.*get_process_delta_time())); var a:=p.byaw+PI+.10+ang+cg.z; var o:=q+Vector3.UP*cg.x; var d:=Vector3(sin(a),.03,cos(a)).normalized(); var r:=p.ray(o,d,cg.y+.2,1); var L:=cg.y if not r else maxf(r.position.distance_to(o)-.2,.7)
	c.global_transform=Transform3D(Basis(),o+d*L).looking_at(o)
# ---- medidas
func E_()->Rect2: return Rect2(75,156,288,VH-292)
func D_()->Rect2: return Rect2(VW-363,152,288,VH-284)
func arma_r(i:int)->Rect2: var x:=VW*.5-214.; var y:=VH-278.; return Rect2(x+(i%2)*216.,y+(i/2)*76.,212,73)
func rap(i:int)->Rect2: return Rect2(VW*.5-229.+i*58.,VH-78.,50,50)
func aba_r(i:int)->Rect2:
	var x:=14.; for k in i: x+=larg(AB[k],17)+36.
	return Rect2(x,0,larg(AB[i],17)+36.,42)
func larg(t:String,z:int)->float: return h.f2.get_string_size(t,0,-1,z*2).x*.5
func roupa(l:String)->Array: return ROUPA.get(G.player.corpo.quem,PADRAO).get(l,[])
func grades()->Array: # [recipiente, retângulo na folha, colunas, linhas]; -1 é o chão
	var R:=[[-1,Rect2(E_().position+Vector2(3,2-rol[0]),Vector2(CHAO[0],CHAO[1])*CE)]]; if ab2!=0: return R
	var y:float=D_().position.y-rol[1]
	for i in Bolsa.GR.size(): R.append([i,Rect2(D_().position.x+3,y+32,Bolsa.GR[i][1]*CE,Bolsa.GR[i][2]*CE)]); y+=Bolsa.GR[i][2]*CE+44.
	return R
func alt_dir()->float:
	var y:=0.
	for g in Bolsa.GR: y+=g[2]*CE+44.
	return y
# ---- chão em volta
func perto():
	var p:=G.player; var V:=G.items.filter(func(i): return i.k!="" and absf(i.p.y-p.global_position.y)<1.7 and Vector2(i.p.x-p.global_position.x,i.p.z-p.global_position.z).length()<2.8)
	for i in chao.keys(): if not i in V: chao.erase(i)
	for i in V:
		if chao.has(i): continue
		for r in [false,true]:
			for y in CHAO[1]:
				for x in CHAO[0]: if not chao.has(i) and chao_livre(x,y,Bolsa.tam(i.k,r)): chao[i]=[x,y,r]
func chao_livre(x:int,y:int,t:Vector2i,menos=null)->bool:
	if x<0 or y<0 or x+t.x>CHAO[0] or y+t.y>CHAO[1]: return false
	for i in chao:
		if is_same(i,menos): continue
		var c:Array=chao[i]; var q:=Bolsa.tam(i.k,c[2]); if x<c[0]+q.x and c[0]<x+t.x and y<c[1]+q.y and c[1]<y+t.y: return false
	return true
# ---- o que está embaixo do mouse
func acha(m:Vector2)->Dictionary:
	if aba!=1: return {}
	for g in grades():
		if not g[1].has_point(m) or not (E_() if g[0]<0 else D_()).has_point(m): continue
		var x:=int((m.x-g[1].position.x)/CE); var y:=int((m.y-g[1].position.y)/CE)
		if g[0]<0:
			for i in chao: var c:Array=chao[i]; var t:=Bolsa.tam(i.k,c[2]); if x>=c[0] and y>=c[1] and x<c[0]+t.x and y<c[1]+t.y: return {"o":"chao","p":i,"k":i.k,"n":i.n,"r":c[2],"q":g[1].position+Vector2(c[0],c[1])*CE}
		else:
			var p=G.player.bolsa.em(g[0],x,y); if p!=null: return {"o":"bolsa","p":p,"k":p.k,"n":p.n,"r":p.r,"q":g[1].position+Vector2(p.x,p.y)*CE}
	for i in 3: var n:String=Player.ORDEM[i]; if arma_r(i).has_point(m) and G.player.guns.has(n): return {"o":"arma","p":n,"k":"arma:"+n,"n":G.player.guns[n],"r":false,"q":arma_r(i).position}
	for i in 5: var k:String=G.player.bolsa.atalho[i]; if rap(i+3).has_point(m) and k!="": return {"o":"rap","p":i,"k":k,"n":G.player.inv.get(k,0),"r":false,"q":rap(i+3).position}
	return {}
# ---- mover
func pega_do_chao(i:Item): # botão direito: guarda no primeiro lugar que couber
	i.act()
func larga_peca(a:Dictionary): # tira do personagem
	var p:=G.player
	if a.o=="bolsa": p.bolsa.L.erase(a.p); p.inv=p.bolsa.soma(); p.larga(a.k,a.n); p.say("pega",-10,.85)
	elif a.o=="arma": if p.solta_arma(a.p)==null: h.toast("Espere terminar o movimento")
func alvo()->Dictionary: # onde a peça arrastada cairia
	var t:=Bolsa.tam(pg.k,pg.r); var c:=ms-Vector2(t)*CE*.5
	for g in grades():
		var ar:Rect2=E_() if g[0]<0 else D_(); if not ar.has_point(ms) or not g[1].grow(CE*.4).has_point(ms): continue
		var x:=clampi(roundi((c.x-g[1].position.x)/CE),0,maxi(int(g[1].size.x/CE)-t.x,0)); var y:=clampi(roundi((c.y-g[1].position.y)/CE),0,maxi(int(g[1].size.y/CE)-t.y,0)); var ok:=false; var junta=null
		if g[0]<0: ok=chao_livre(x,y,t,pg.p if pg.o=="chao" else null)
		elif not pg.k.begins_with("arma:"):
			ok=G.player.bolsa.livre(g[0],x,y,t,pg.p if pg.o=="bolsa" else null)
			var q=G.player.bolsa.em(g[0],int((ms.x-g[1].position.x)/CE),int((ms.y-g[1].position.y)/CE)); if q!=null and q.k==pg.k and not is_same(q,pg.p) and q.n<Bolsa.D[pg.k][3]: ok=true; junta=q
		return {"c":g[0],"x":x,"y":y,"ok":ok,"j":junta,"r":Rect2(g[1].position+Vector2(x,y)*CE,Vector2(t)*CE)}
	return {}
func solta():
	var a:=pg; pg={}; var p:=G.player; pg=a; var d:=alvo(); pg={}; var B:=p.bolsa
	for i in 5:
		if not rap(i+3).has_point(ms): continue
		if Bolsa.D[a.k][4]: B.atalho[i]=a.k; h.blip("ui_click")
		else: h.toast("Só vai no acesso rápido o que se usa")
		return
	if a.o=="rap": B.atalho[a.p]=""; return
	if a.k.begins_with("arma:"):
		for i in 3:
			if arma_r(i).has_point(ms):
				if a.o=="chao": a.p.act()
				return
		if a.o=="chao" and d and d.c<0 and d.ok: chao[a.p]=[d.x,d.y,a.r]
		elif a.o=="arma" and not Rect2(VW*.5-224,VH-308,448,184).has_point(ms): larga_peca(a)
		return
	if d.is_empty():
		if a.o=="bolsa" and not D_().grow(12).has_point(ms) and ms.y>44. and ms.y<VH-120.: larga_peca(a) # solto fora dos painéis: vai para o chão
		return
	if not d.ok: h.blip("ui_nao"); return
	if d.c<0:
		if a.o=="chao": chao[a.p]=[d.x,d.y,a.r]
		else: B.L.erase(a.p); p.inv=B.soma(); chao[p.larga(a.k,a.n)]=[d.x,d.y,a.r]
	else:
		var m:int=Bolsa.D[a.k][3]; var n:int
		if d.j!=null:
			n=mini(m-d.j.n,a.n); d.j.n+=n
			if a.o=="bolsa": a.p.n-=n
		elif a.o=="bolsa": a.p.c=d.c; a.p.x=d.x; a.p.y=d.y; a.p.r=a.r
		else: n=mini(m,a.n); B.L.append({"k":a.k,"n":n,"c":d.c,"x":d.x,"y":d.y,"r":a.r})
		B.L=B.L.filter(func(q): return q.n>0); p.inv=B.soma()
		if a.o=="chao":
			a.p.n-=n; a.p.label=G.ITEMS[a.k][0]+("" if a.p.n==1 else "  ×%d"%a.p.n); if a.p.n<=0: a.p.remove()
	p.say("pega",-12,1.1)
func usa(a:Dictionary):
	var p:=G.player
	if a.o=="chao": a.p.act()
	elif a.o=="arma": p.equip(a.p if p.cur!=a.p else "")
	elif Bolsa.D[a.k][4]: p.use(a.k)
# ---- entrada: devolve true quando a tecla era daqui
func troca(a:int): aba=posmod(a,AB.size()); pg={}; lug=""; ang=0.; h.blip("ui_hover")
func entrada(e:InputEvent)->bool:
	if e is InputEventMouse: ms=e.position/s
	if e is InputEventMouseMotion:
		if gira: ang-=e.relative.x*.008
		if not pg and clp and e.button_mask&1 and ms.distance_to(clp.m)>5.: pg=clp; h.blip("ui_hover")
		return true
	if e is InputEventMouseButton:
		var b:int=e.button_index
		if b in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			if e.pressed and aba==1: var i:=0 if ms.x<VW*.5 else 1; rol[i]=clampf(rol[i]+(-46. if b==MOUSE_BUTTON_WHEEL_UP else 46.),0.,maxf((CHAO[1]*CE+6. if i==0 else alt_dir())-(E_() if i==0 else D_()).size.y,0.))
			return true
		if b==MOUSE_BUTTON_LEFT and not e.pressed:
			if pg: solta()
			clp=null; gira=false; return true
		if not e.pressed: return true
		if b==MOUSE_BUTTON_RIGHT:
			if pg: pg={}; clp=null; return true
			var a:=acha(ms); if a.is_empty(): return true
			if a.o=="chao": pega_do_chao(a.p)
			elif a.o=="rap": G.player.bolsa.atalho[a.p]=""
			else: larga_peca(a)
			return true
		if b!=MOUSE_BUTTON_LEFT: return true
		for i in AB.size(): if aba_r(i).has_point(ms): troca(i); h.blip("ui_click"); return true
		if aba==1:
			for i in 2: if sub_r(i).has_point(ms): ab2=i; rol[1]=0.; h.blip("ui_click"); return true
			var a:=acha(ms)
			if a:
				var t:=Time.get_ticks_msec()/1000.; if t-clk<.32 and not pg: usa(a); clk=0.; clp=null; return true
				clk=t; a.m=ms; clp=a; return true
		elif aba==0:
			for l in LUG: if lug_r(l).has_point(ms): lug="" if lug==l[0] else l[0]; ang=0.; h.blip("ui_click"); return true
		if aba<2 and ms.x>380 and ms.x<VW-380: gira=true
		return true
	if e is InputEventKey and e.pressed and not e.echo:
		var k:int=e.physical_keycode
		if k==KEY_SPACE: 
			if pg and Bolsa.D[pg.k][0]!=Bolsa.D[pg.k][1]: pg.r=not pg.r; h.blip("ui_hover")
			return true
		if k==KEY_Q or k==KEY_E: if not pg: troca(aba+(1 if k==KEY_E else -1))
		if k==KEY_M:
			if aba==4: h.open("jogo")
			else: troca(4)
		if k>=KEY_4 and k<=KEY_8: var a:=pg if pg else acha(ms); if a and Bolsa.D[a.k][4]: G.player.bolsa.atalho[k-KEY_4]=a.k; h.blip("ui_click")
		return k!=KEY_TAB and k!=KEY_ESCAPE
	return false
func _process(dt:float):
	mi=ceili(10.*size.x/get_window().size.x)
	if not on or not G.player: return
	s=minf(size.x/1344.,size.y/756.); VW=size.x/s; VH=size.y/s; ent=minf(ent+dt*5.,1.); modulate.a=ent
	if tirando: G.set_env(h.m.env_at(11.)) # retratos sempre com luz de dia; o mundo fica parado nesse meio segundo
	if aba==1: perto()
	if pg and pg.o=="chao" and not pg.p in G.items: pg={}
	sob={} if pg else acha(ms); esq.visible=aba==1; dir_.visible=aba==1
	for q in [[esq,E_()],[dir_,D_()]]: q[0].position=q[1].position*s; q[0].size=q[1].size*s
	cima.size=size
	if aba==0 and not fot.has(G.player.corpo.quem) and not tirando: fotos()
	cima.queue_redraw(); pinta-=dt; var mu:=[sob.get("p"),pg.is_empty(),aba,ab2,lug,rol[0],rol[1],G.items.size(),G.player.cur]
	if pinta<=0. or mu!=mudou or ent<1. or pg or aba==0: # os painéis só são redesenhados quando algo muda, ou 5 vezes por segundo
		pinta=.2; mudou=mu; queue_redraw(); esq.queue_redraw(); dir_.queue_redraw()
func fotos(): # retrato de cada peça de roupa, tirado do próprio corpo na primeira vez
	tirando=true; G.vp.render_target_update_mode=SubViewport.UPDATE_DISABLED; var q:String=G.player.corpo.quem; var pc:Dictionary=G.player.corpo.pc; var v:=SubViewport.new(); v.transparent_bg=true; v.own_world_3d=true; v.render_target_update_mode=SubViewport.UPDATE_ALWAYS; add_child(v); var c:=Camera3D.new(); c.projection=Camera3D.PROJECTION_ORTHOGONAL; c.near=.01; c.far=60.; v.add_child(c); var F:={}
	for l in ROUPA.get(q,{}):
		var o:=Node3D.new()
		for n in ROUPA[q][l][1]:
			if not pc.has(n) or not is_instance_valid(pc[n]) or pc[n].mesh==null: continue
			var m:=MeshInstance3D.new(); m.mesh=pc[n].mesh; m.extra_cull_margin=4.; m.material_override=pc[n].material_override; for i in m.mesh.get_surface_count(): m.set_surface_override_material(i,pc[n].get_surface_override_material(i))
			o.add_child(m)
		if o.get_child_count()==0: o.free(); continue
		await h.m.foto_peca(v,c,o,Vector2(1.5,1.5),Vector3(-8,200 if l=="costas" else 20,0)); F[l]=ImageTexture.create_from_image(v.get_texture().get_image()); v.remove_child(o); o.queue_free()
	fot[q]=F; v.queue_free(); tirando=false; G.vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS
# ---- pincéis
func R(r:Rect2)->Rect2: return Rect2((r.position-of)*s,r.size*s)
func cx(r:Rect2,f:Color,b:=Color(0,0,0,0),q:=3):
	var k:="%s%s%d"%[f.to_html(),b.to_html(),q]
	if not sbs.has(k): var x:=StyleBoxFlat.new(); x.bg_color=f; x.border_color=b; x.set_border_width_all(1 if b.a>0. else 0); x.set_corner_radius_all(q); sbs[k]=x
	cv.draw_style_box(sbs[k],R(r))
func t(p:Vector2,x:String,z:int,c:=INK,f:=2,al:=0,w:=-1.):
	var F:Font=[h.f1,h.f1,h.f2,h.f3][f]; var q:=maxi(int(z*s+.5),mi); var o:=(p-of)*s; cv.draw_string(F,o+Vector2(0,1),x,al,w*s if w>0. else -1.,q,Color(0,0,0,.55*c.a)); cv.draw_string(F,o,x,al,w*s if w>0. else -1.,q,c)
func foto(k:String,r:Rect2,gir:=false,a:=1.):
	var T:Texture2D=h.thumbs.get(k); if T==null: return
	var ta:=T.get_size(); if gir: ta=Vector2(ta.y,ta.x)
	var e:=minf(r.size.x/ta.x,r.size.y/ta.y)*.94*s; var c:=(r.get_center()-of)*s
	cv.draw_set_transform(c,PI*.5 if gir else 0.,Vector2.ONE*e); cv.draw_texture(T,-T.get_size()*.5,Color(1.5,1.5,1.5,a)); cv.draw_set_transform(Vector2.ZERO)
func peca(r:Rect2,k:String,n:int,gir:bool,viva:bool,a:=1.):
	cx(r.grow(-1.5),Color(.20,.23,.24,.80*a) if not viva else Color(.34,.29,.18,.92),Color(1,1,1,.26*a) if not viva else AMB); foto(k,r.grow(-2),gir,a)
	if Bolsa.CAL.has(k): t(r.position+Vector2(5,13),Bolsa.CAL[k],10,TIT)
	if n>1 and not k.begins_with("arma:"): t(r.end-Vector2(34,5),str(n),13,INK,2,HORIZONTAL_ALIGNMENT_RIGHT,30)
func sub_r(i:int)->Rect2: return Rect2(VW-372+i*134.,120,130,24)
func lug_r(l:Array)->Rect2: return Rect2(VW*.5-300. if l[2]==0 else VW*.5+130.,132.+l[3]*(VH-300.)/4.,170,58)
func _draw():
	if not on: return
	cv=self; of=Vector2.ZERO; var fx:=Color(.02,.025,.028,.0); var es:=Color(.02,.025,.028,.62); var W:=size.x; var H:=size.y
	for q in [[0.,W*.36,es,fx],[W*.64,W,fx,es]]: draw_polygon([Vector2(q[0],0),Vector2(q[1],0),Vector2(q[1],H),Vector2(q[0],H)],[q[2],q[3],q[3],q[2]])
	draw_polygon([Vector2(0,H*.72),Vector2(W,H*.72),Vector2(W,H),Vector2(0,H)],[fx,fx,es,es])
	draw_rect(Rect2(0,0,W,42*s),Color(.10,.115,.125,.93)); draw_rect(Rect2(0,42*s,W,1),Color(1,1,1,.12))
	for i in AB.size():
		var r:=aba_r(i); var a:=i==aba
		if a: var q:=R(r); draw_polygon([q.position,Vector2(q.end.x,q.position.y),q.end,Vector2(q.position.x,q.end.y)],[Color(.45,.27,.06,.25),Color(.45,.27,.06,.25),Color(.80,.48,.10,.80),Color(.80,.48,.10,.80)]); draw_rect(Rect2(q.position.x,q.end.y-2*s,q.size.x,2*s),AMB)
		t(Vector2(r.position.x,27),AB[i],17,INK if a or r.has_point(ms) else DIM,2,HORIZONTAL_ALIGNMENT_CENTER,r.size.x)
	var p:=G.player; var kg:=p.bolsa.peso(p); t(Vector2(VW-420,26),"PESO: %s / 40 kg   •   %d FPS   •   DIA %d"%[("%.1f"%kg).replace(".",","),Engine.get_frames_per_second(),h.m.dia],13,VERM if kg>Bolsa.KG_MAX else DIM,2,HORIZONTAL_ALIGNMENT_RIGHT,400)
	match aba:
		0: d_pers(p)
		1: d_inv(p)
		2: d_breve("Criação","As receitas entram aqui. Faca, corda, pano e ferramentas já estão prontos para isso.")
		3: d_breve("Baú","O que você guardar em casa vai aparecer aqui.")
		5: d_breve("Tarefas","Os objetivos do sobrevivente vão aparecer aqui.")
	if aba!=4: estado(self,p,Vector2(66.,VH-100.),s)
	if h.msgt>0.: t(Vector2(0,VH-318 if aba==1 else VH-120),h.msg,16,Color(INK,clampf(h.msgt*2,0,1)),2,HORIZONTAL_ALIGNMENT_CENTER,VW)
func d_breve(a:String,b:String): var r:=Rect2(VW*.5-230,VH*.5-70,460,120); cx(r,FUN,LIN,5); t(r.position+Vector2(0,48),a+": em breve",24,TIT,3,HORIZONTAL_ALIGNMENT_CENTER,460); par_(r.position+Vector2(20,78),b,14,DIM,420,HORIZONTAL_ALIGNMENT_CENTER)
func rolagem(i:int,r:Rect2,tot:float): # barrinha ao lado da lista
	if tot<=r.size.y+1.: return
	var q:=Rect2(r.end.x+2,r.position.y,3,r.size.y); cx(q,Color(1,1,1,.08)); var a:float=r.size.y*r.size.y/tot; cx(Rect2(q.position.x,q.position.y+(r.size.y-a)*rol[i]/(tot-r.size.y),3,a),Color(1,1,1,.45))
func d_inv(p:Player):
	t(Vector2(66,108),"PROXIMIDADE / CHÃO",18,TIT); t(Vector2(VW-372,108),"RECIPIENTES",18,TIT)
	cx(Rect2(66,120,306,VH-248),FUN,LIN,5); t(Vector2(78,143),"NO CHÃO, PERTO DE VOCÊ",14,INK); t(Vector2(200,143),"%d %s"%[chao.size(),"item" if chao.size()==1 else "itens"],13,DIM,1,HORIZONTAL_ALIGNMENT_RIGHT,160); rolagem(0,E_(),CHAO[1]*CE+6.)
	for i in 2: cx(sub_r(i),Color(.16,.18,.19,.92) if i==ab2 else Color(.07,.08,.085,.80),LIN,3); t(sub_r(i).position+Vector2(0,17),["RECIPIENTES","EQUIPAMENTO"][i],12,INK if i==ab2 else DIM,2,HORIZONTAL_ALIGNMENT_CENTER,130)
	cx(Rect2(VW-372,143,306,VH-271),FUN,LIN,5); if ab2==0: rolagem(1,D_(),alt_dir())
	# armas
	var c:=Rect2(VW*.5-224,VH-308,448,184); cx(c,FUN,LIN,5); t(c.position+Vector2(12,22),"ARMAS",15,INK); t(c.position+Vector2(0,22),"dois cliques: pôr na mão ou guardar",12,DIM,1,HORIZONTAL_ALIGNMENT_RIGHT,436); var ve:=p.cur
	for i in 3:
		var n:String=Player.ORDEM[i]; var r:=arma_r(i); var tem:=p.guns.has(n); var so:bool=sob.get("o","")=="arma" and sob.p==n; if so: ve=n
		cx(r,Color(.26,.21,.12,.85) if p.cur==n else Color(.12,.14,.145,.80),AMB if p.cur==n or so else LIN); t(r.position+Vector2(8,15),"%d  %s"%[i+1,(["PRINCIPAL","SECUNDÁRIA","COLDRE"][i]+": "+String(Player.GUN[n].nome).to_upper()) if tem else ["PRINCIPAL","SECUNDÁRIA","COLDRE"][i]+": VAZIO"],12,INK if tem else DIM)
		if tem and not (pg and pg.o=="arma" and pg.p==n): foto("arma:"+n,Rect2(r.position+Vector2(14,15),Vector2(184,42)))
		if tem: t(r.position+Vector2(8,67),"NA MÃO" if p.cur==n else "",11,AMB); t(r.position+Vector2(0,67),"MUNIÇÃO: %d / %d"%[p.guns[n],p.inv.get(Player.GUN[n].ammo,0)],12,INK,2,HORIZONTAL_ALIGNMENT_RIGHT,204)
	var r3:=arma_r(3); cx(r3,Color(.09,.10,.105,.70),LIN)
	if ve!="":
		var g:Dictionary=Player.GUN[ve]; t(r3.position+Vector2(8,15),String(g.nome).to_upper(),12,TIT); var y:=30.
		for l in [["Dano",str(int(g.dmg))],["Tiro","automático" if g.auto else "um por vez"],["Carregador","%d tiros"%g.mag],["Velocidade da bala","%d m/s"%int(g.v0)]]: t(r3.position+Vector2(8,y),l[0],12,DIM,1); t(r3.position+Vector2(0,y),l[1],12,INK,2,HORIZONTAL_ALIGNMENT_RIGHT,204); y+=12.8
	else: t(r3.position+Vector2(0,44),"Passe o mouse em uma arma",12,DIM,1,HORIZONTAL_ALIGNMENT_CENTER,212)
	# acesso rápido
	t(Vector2(0,VH-90),"ACESSO RÁPIDO",15,TIT,2,HORIZONTAL_ALIGNMENT_CENTER,VW)
	for i in 8:
		var r:=rap(i); var n:String=Player.ORDEM[i] if i<3 else ""; var k:String=("arma:"+n if p.guns.has(n) else "") if i<3 else p.bolsa.atalho[i-3]; var q:=1 if i<3 else int(p.inv.get(k,0)); var at:=n!="" and p.cur==n
		cx(r,Color(.45,.29,.08,.90) if at else Color(.12,.14,.145,.85),AMB if at or (pg and r.has_point(ms) and i>2) else LIN); if k!="": foto(k,r.grow(-4),false,1. if q>0 else .28)
		t(r.position+Vector2(5,13),str(i+1),11,DIM); if q>1: t(r.end-Vector2(34,5),str(q),12,INK,2,HORIZONTAL_ALIGNMENT_RIGHT,30)
	bussola(p)
func bussola(p:Player): # só com a bússola na mochila
	if p.inv.get("bussola",0)<=0: return
	var g:=fposmod(rad_to_deg(-p.yaw),360.); var x0:=VW*.5
	for i in range(-90,91):
		var a:=roundf(g)+i; if int(a)%15!=0: continue
		var x:=x0+(a-g)*2.6; var al:=1.-absf(i)/95.; var n:String={0:"N",45:"NE",90:"L",135:"SE",180:"S",225:"SO",270:"O",315:"NO"}.get(int(fposmod(a,360.)),"")
		if n!="": t(Vector2(x-15,VH-6),n,12,Color(INK,al),2,HORIZONTAL_ALIGNMENT_CENTER,30)
		else: draw_rect(R(Rect2(x,VH-13,1,6)),Color(INK,al*.6))
	draw_colored_polygon(PackedVector2Array([Vector2(x0-4,VH-24)*s,Vector2(x0+4,VH-24)*s,Vector2(x0,VH-18)*s]),AMB)
func quadro(r:Rect2):
	for y in int(r.size.y/CE):
		for x in int(r.size.x/CE): cx(Rect2(r.position+Vector2(x,y)*CE,Vector2(CE,CE)).grow(-1.5),Color(.09,.105,.11,.62),Color(1,1,1,.085))
func d_alvo(c0:int): # sombra verde ou vermelha de onde a peça cai
	if not pg or pg.o=="rap": return
	var d:=alvo(); if d and (d.c<0)==(c0<0): var c:=Color(.45,.80,.35) if d.ok else VERM; cx(d.r.grow(-1.5),Color(c,.28),c)
func d_chao():
	if not on: return
	var g:Array=grades()[0]; quadro(g[1])
	for i in chao: if not (pg and is_same(pg.p,i)): var c:Array=chao[i]; peca(Rect2(g[1].position+Vector2(c[0],c[1])*CE,Vector2(Bolsa.tam(i.k,c[2]))*CE),i.k,i.n,c[2],sob.get("o","")=="chao" and is_same(sob.p,i))
	d_alvo(-1)
func d_rec():
	if not on: return
	var B:=G.player.bolsa
	for g in grades():
		if g[0]<0: continue
		var ro:=roupa(Bolsa.GR[g[0]][0]); var o:Vector2=g[1].position-Vector2(3,32); cx(Rect2(o,Vector2(284,27)),Color(.17,.19,.20,.85),LIN); t(o+Vector2(10,19),String(ro[0] if ro else "Bolsos").to_upper(),14,INK); t(o+Vector2(0,19),"%d / %d ESPAÇOS"%[B.cheio(g[0]),Bolsa.GR[g[0]][1]*Bolsa.GR[g[0]][2]],12,DIM,2,HORIZONTAL_ALIGNMENT_RIGHT,276); quadro(g[1])
		for q in B.L: if q.c==g[0] and not (pg and is_same(pg.p,q)): peca(Rect2(g[1].position+Vector2(q.x,q.y)*CE,Vector2(Bolsa.tam(q.k,q.r))*CE),q.k,q.n,q.r,sob.get("o","")=="bolsa" and is_same(sob.p,q))
	d_alvo(0)
func d_equip():
	if not on: return
	var y:=D_().position.y+2.; if not fot.has(G.player.corpo.quem) and not tirando: fotos()
	for l in LUG:
		var ro:=roupa(l[0]); if not ro: continue
		var r:=Rect2(D_().position.x+2,y,282,52); cx(r,Color(.12,.14,.145,.80),LIN); var T:Texture2D=fot.get(G.player.corpo.quem,{}).get(l[0]); if T: cv.draw_texture_rect(T,R(Rect2(r.position+Vector2(4,3),Vector2(46,46))),false)
		t(r.position+Vector2(60,22),ro[0],15,INK); t(r.position+Vector2(60,41),l[1],12,DIM,1); y+=56.
func d_pers(p:Player):
	t(Vector2(66,108),"ESTADO",18,TIT); cx(Rect2(66,120,270,412),FUN,LIN,5); var y:=146.
	for l in [["Vida",p.hp,VERM,"Sangrando" if p.bleed>0. else "Sem ferimento"],["Água",p.agua,AZUL,"Com sede" if p.agua<36. else "Hidratado"],["Comida",p.food,Color(.86,.62,.30),"Com fome" if p.food<36. else "Alimentado"],["Energia",p.folego,Color(.95,.83,.35),"Cansado" if p.folego<36. else "Descansado"]]:
		t(Vector2(80,y),l[0],16); t(Vector2(80,y),"%d%%"%int(l[1]),16,INK,2,HORIZONTAL_ALIGNMENT_RIGHT,242); barra(self,Rect2(80,y+8,242,5),l[1]/100.,l[2],s); t(Vector2(80,y+29),l[3],12,DIM,1); y+=58.
	var kg:=p.bolsa.peso(p)
	for l in [["Temperatura do corpo",("%.1f °C"%p.temp).replace(".",","),frio(p.temp)],["Peso carregado",("%.1f / 40 kg"%kg).replace(".",","),"Pesado demais para correr" if kg>Bolsa.KG_MAX else "Consegue correr"],["Infectados abatidos",str(p.kills),""]]: t(Vector2(80,y),l[0],14,DIM); t(Vector2(80,y),l[1],14,INK,2,HORIZONTAL_ALIGNMENT_RIGHT,242); t(Vector2(80,y+17),l[2],12,DIM,1); y+=40.
	if lug=="": t(Vector2(0,96),String(Corpo.PERS[p.corpo.quem].nome).to_upper(),18,TIT,2,HORIZONTAL_ALIGNMENT_CENTER,VW)
	var F:Dictionary=fot.get(p.corpo.quem,{})
	for l in LUG:
		var r:=lug_r(l); var ro:=roupa(l[0]); var a:bool=lug==l[0]; var so:=r.has_point(ms); var viz:=lug=="" or a
		if viz and ang==0. and not (l[0]=="costas" and not a): # linha até a parte do corpo
			var b:Vector3=p.corpo.mundo(l[4]).origin; if not p.cam.is_position_behind(b): var q:=p.cam.unproject_position(b); var o:=Vector2(r.end.x if l[2]==0 else r.position.x,r.get_center().y)*s; draw_line(o,q,Color(AMB,.9 if so or a else .35),1.5,true); draw_circle(q,3.5*s,AMB)
		cx(r,Color(.30,.21,.08,.90) if a else FUN,AMB if a or so else LIN,4); var ic:=Rect2(r.position+Vector2(5,5),Vector2(48,48)); cx(ic,Color(.14,.16,.165,.85),LIN); if F.has(l[0]): draw_texture_rect(F[l[0]],R(ic.grow(-2)),false)
		t(r.position+Vector2(61,23),l[1],14,AMB); t(r.position+Vector2(61,42),ro[0] if ro else "Vazio",13,INK if ro else DIM,1,0,104)
	if lug!="":
		var ro:=roupa(lug); var r:=Rect2(VW-350,120,284,170); cx(r,FUN,LIN,5); var nm:=""; for l in LUG: if l[0]==lug: nm=l[1]
		t(r.position+Vector2(14,26),ro[0] if ro else nm+": vazio",18,TIT); par_(r.position+Vector2(14,50),ro[2] if ro else "Nada vestido aqui. Roupas para achar e trocar entram depois.",14,DIM,256)
		for i in Bolsa.GR.size(): if Bolsa.GR[i][0]==lug: t(r.position+Vector2(14,122),"Espaços",14,DIM,1); t(r.position+Vector2(14,122),"%d / %d"%[p.bolsa.cheio(i),Bolsa.GR[i][1]*Bolsa.GR[i][2]],14,INK,2,HORIZONTAL_ALIGNMENT_RIGHT,256); barra(self,Rect2(r.position+Vector2(14,130),Vector2(256,5)),p.bolsa.cheio(i)/float(Bolsa.GR[i][1]*Bolsa.GR[i][2]),AMB,s)
	t(Vector2(0,VH-26),"Clique em uma parte do corpo para ver de perto. Segure e arraste no meio para girar.",13,DIM,1,HORIZONTAL_ALIGNMENT_CENTER,VW)
func frio(g:float)->String: return "Com frio" if g<35.8 else "Com calor" if g>37.2 else "Normal"
func par_(p:Vector2,x:String,z:int,c:Color,w:float,al:=0): var q:=maxi(int(z*s+.5),mi); cv.draw_multiline_string(h.f1,(p-of)*s,x,al,w*s,q,-1,c)
func d_cima(): # peça na mão e explicação
	if not on: return
	if pg:
		var m:=Vector2(Bolsa.tam(pg.k,pg.r))*CE; var r:=Rect2(ms-m*.5,m)
		peca(r,pg.k,pg.n,pg.r,true,.9); t(Vector2(ms.x-150,r.end.y+16),"Espaço gira" if Bolsa.D[pg.k][0]!=Bolsa.D[pg.k][1] else "",12,INK,2,HORIZONTAL_ALIGNMENT_CENTER,300); return
	if not sob: return
	var d:Array=Bolsa.D[sob.k]; var F:Font=h.f1; var W:=250.; var ar:bool=sob.k.begins_with("arma:"); var usa_:="Dois cliques: "+("guardar" if sob.o=="chao" else "pôr na mão" if ar else "usar") if sob.o=="chao" or ar or d[4] else ""
	var dt_:String="Botão direito: "+{"chao":"pegar","bolsa":"jogar no chão","arma":"jogar no chão","rap":"tirar do atalho"}[sob.o]; var z:=maxi(int(14*s+.5),mi); var al:=F.get_multiline_string_size(d[5],0,(W-24)*s,z).y/s; var H:=al+(94. if usa_!="" else 78.)
	var q:=ms+Vector2(18,14); if q.x+W>VW-8: q.x=ms.x-W-14.
	q.y=minf(q.y,VH-H-8.); cx(Rect2(q,Vector2(W,H)),Color(.05,.058,.062,.96),Color(AMB,.55),4); t(q+Vector2(12,22),Bolsa.nome(sob.k)+("" if sob.n<2 or ar else "  ×%d"%sob.n),16,TIT)
	t(q+Vector2(12,40),"%d×%d quadradinhos   •   %s kg"%[d[0],d[1],("%.2f"%Bolsa.kg(sob.k,maxi(sob.n,1))).replace(".",",")],12,DIM,1); par_(q+Vector2(12,59),d[5],14,INK,W-24.); var y:=59.+al+4.
	for l in [usa_,dt_]: if l!="": t(q+Vector2(12,y),l,12,AMB,1); y+=16.
# ---- estado no canto: também aparece durante o jogo
static func barra(c:CanvasItem,r:Rect2,v:float,cor:Color,e:float): c.draw_rect(Rect2(r.position*e,r.size*e),Color(1,1,1,.20)); c.draw_rect(Rect2(r.position*e,Vector2(r.size.x*clampf(v,0.,1.),r.size.y)*e),cor)
static func estado(c:CanvasItem,p:Player,o:Vector2,e:float): # o: canto de cima, à esquerda
	c.draw_rect(Rect2((o-Vector2(8,8))*e,Vector2(238,104)*e),Color(.03,.035,.04,.34))
	var H:HUD=G.hud; var tx_:=func(q:Vector2,x:String,z:int,co:Color,al:=0,w:=-1.): var k:=maxi(int(z*e+.5),mi); c.draw_string(H.f2,q*e+Vector2(0,1),x,al,w*e if w>0. else -1.,k,Color(0,0,0,.6)); c.draw_string(H.f2,q*e,x,al,w*e if w>0. else -1.,k,co)
	var i:=0
	for l in [["vida","Vida",p.hp],["agua","Água",p.agua],["comida","Comida",p.food],["temp","",0.],["energia","Energia",p.folego]]:
		var q:=o+Vector2(0. if i<3 else 126.,(i if i<3 else i-3)*32.); var pis:=1. if l[0]=="temp" or l[2]>16. else .55+.45*sin(G.tm*7.); simb(c,(q+Vector2(8,10))*e,l[0],e,pis); i+=1
		if l[0]=="temp": tx_.call(q+Vector2(20,16),("%.1f °C"%p.temp).replace(".",","),14,INK if p.temp>=35.8 else AZUL); continue
		var w:=94. if i<4 else 76.; tx_.call(q+Vector2(20,10),l[1],12,INK); tx_.call(q+Vector2(20,10),"%d%%"%int(l[2]),13,INK if l[2]>30. else VERM,HORIZONTAL_ALIGNMENT_RIGHT,w); barra(c,Rect2(q+Vector2(20,15),Vector2(w,3)),l[2]/100.,(AZUL if l[0]=="agua" else INK) if l[2]>30. else VERM,e)
static func simb(c:CanvasItem,o:Vector2,k:String,e:float,a:float):
	match k:
		"vida": var v:=Color(VERM,a); c.draw_rect(Rect2(o+Vector2(-2.6,-8)*e,Vector2(5.2,16)*e),v); c.draw_rect(Rect2(o+Vector2(-8,-2.6)*e,Vector2(16,5.2)*e),v)
		"agua":
			var P:=PackedVector2Array()
			for i in 24: var b:=i/24.*TAU; P.append(o+Vector2(sin(b)*6.2*pow(sin(b*.5),1.3),-cos(b)*8.5)*e)
			c.draw_colored_polygon(P,Color(AZUL,a))
		"energia": c.draw_colored_polygon(PackedVector2Array([o+Vector2(2.5,-9)*e,o+Vector2(-5.5,1.5)*e,o+Vector2(-.8,1.5)*e]),Color(.96,.80,.25,a)); c.draw_colored_polygon(PackedVector2Array([o+Vector2(-2.5,9)*e,o+Vector2(5.5,-1.5)*e,o+Vector2(.8,-1.5)*e]),Color(.96,.80,.25,a)); c.draw_line(o+Vector2(-2,1.2)*e,o+Vector2(2,-1.2)*e,Color(.96,.80,.25,a),3.4*e)
		"comida": var v:=Color(.88,.64,.32,a); c.draw_rect(Rect2(o+Vector2(-5.5,-7)*e,Vector2(11,14)*e),v); c.draw_rect(Rect2(o+Vector2(-5.5,-3)*e,Vector2(11,6)*e),Color(.45,.22,.10,a)); c.draw_rect(Rect2(o+Vector2(-6.3,-8)*e,Vector2(12.6,1.8)*e),Color(.85,.85,.82,a)); c.draw_rect(Rect2(o+Vector2(-6.3,6.4)*e,Vector2(12.6,1.8)*e),Color(.85,.85,.82,a))
		"temp": c.draw_line(o+Vector2(0,-7)*e,o+Vector2(0,4)*e,INK,5.4*e); c.draw_circle(o+Vector2(0,-7)*e,2.7*e,INK); c.draw_circle(o+Vector2(0,5)*e,4.8*e,INK); c.draw_line(o+Vector2(0,-3)*e,o+Vector2(0,4)*e,VERM,2.2*e); c.draw_circle(o+Vector2(0,5)*e,3.*e,VERM)
