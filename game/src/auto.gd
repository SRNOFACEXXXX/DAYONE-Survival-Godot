extends Node
# Roteiro de teste com entrada real: auto="novo;espera 2;tp -10 -72 22 -7;foto x;tecla W 2;clique 1;mira 1"
var m
func key(k:Key,d:bool): var e:=InputEventKey.new(); e.physical_keycode=k; e.keycode=k; e.pressed=d; Input.parse_input_event(e)
func mb(b:int,d:bool): var e:=InputEventMouseButton.new(); e.button_index=b; e.pressed=d; e.position=get_viewport().get_mouse_position(); e.global_position=e.position; Input.parse_input_event(e)
func rato(p:Vector2,r:Vector2): var e:=InputEventMouseMotion.new(); e.position=p; e.global_position=p; e.relative=r; Input.parse_input_event(e)
func mbp(p:Vector2,d:bool): var e:=InputEventMouseButton.new(); e.button_index=1; e.pressed=d; e.position=p; e.global_position=p; Input.parse_input_event(e)
func _ready(): process_mode=PROCESS_MODE_ALWAYS; run()
func wait(s:float): await get_tree().create_timer(s,true).timeout
func run():
	for c in G.args.auto.replace("_"," ").split(";"):
		var a:PackedStringArray=c.strip_edges().split(" ",false); var p:Player=G.player
		if a.is_empty(): continue
		match a[0]:
			"novo": m.start(false); await wait(.3)
			"cont": m.start(true); await wait(.3)
			"espera": await wait(float(a[1]))
			"tp": p.global_position=Vector3(float(a[1]),m.w.floor_y(Vector3(float(a[1]),m.w.h(float(a[1]),float(a[2])),float(a[2])))+.05,float(a[2])); p.reset_physics_interpolation(); p.velocity=Vector3.ZERO; p.deitado=0.; p.landv=0.; if a.size()>3: p.yaw=deg_to_rad(float(a[3])); p.byaw=p.yaw; p.pit=deg_to_rad(float(a[4]))
			"olha": p.yaw=deg_to_rad(float(a[1])); p.pit=deg_to_rad(float(a[2]))
			"foto": await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://").path_join("../shots/%s.png"%a[1]))
			"tecla": var k:=OS.find_keycode_from_string(a[1]); key(k,true); await wait(float(a[2]) if a.size()>2 else .1); key(k,false)
			"segura": key(OS.find_keycode_from_string(a[1]),true)
			"solta": key(OS.find_keycode_from_string(a[1]),false)
			"clique": mb(1,true); await wait(float(a[1])); mb(1,false)
			"mira": mb(2,a[1]=="1"); await wait(.35)
			"clica","arrasta": # clica x y | arrasta x y x2 — mouse de verdade, em pixels da tela de 1600x900
				var q0:=Vector2(float(a[1]),float(a[2])); rato(q0,Vector2.ZERO); await wait(.05); mbp(q0,true); await wait(.05)
				if a[0]=="arrasta": var q1:=Vector2(float(a[3]),q0.y); rato(q1,q1-q0); await wait(.05); q0=q1
				mbp(q0,false); await wait(.05)
			"menuinfo" when p==null: print("MENU inicial modo %s luz %s pausa %s"%[m.hud.mode,G.cfg.luz,get_tree().paused])
			"menuinfo": print("MENU modo %s voo %s vida %s arma %s balas %s inv %s luz %s qual %s escala %.2f aa %s arv %.0f pausa %s mouse %d pos %s chao %s"%[m.hud.mode,p.voo,G.adm.vida,p.cur,p.guns,p.inv,G.cfg.luz,G.cfg.qual,G.cfg.escala,G.cfg.aa,G.arv,get_tree().paused,Input.mouse_mode,p.global_position.snapped(Vector3.ONE*.1),p.is_on_floor()])
			"arma": p.guns[a[1]]=p.GUN[a[1]].mag; p.inv[p.GUN[a[1]].ammo]=90; p.equip(a[1]); await wait(1.2)
			"z": for i in int(a[1]): var ang:=p.yaw+PI+(i-int(a[1])*.5+.5)*.35; var q:=p.global_position+Vector3(sin(ang),0,cos(ang))*(float(a[2])+i*.7); q.y=m.w.floor_y(q); var d:=G.horde.mk(q,a[3] if a.size()>3 else "vaga",0.); d.k=i%3; G.horde.all.append(d); var z:=G.horde.pick(d); if z: d.z=z; z.wake(d); z.rotation.y=p.yaw
			"semz": for z in G.horde.pool: z.sleep(); 
			"limpa": G.horde.all.clear(); for z in G.horde.pool: z.sleep()
			"hora": m.hour=float(a[1])
			"portao": G.world.muro.forca=float(a[1]); G.world.muro.aberto=float(a[2]) if a.size()>2 else G.world.muro.aberto # 1 abre, 0 fecha, -1 segue a noite
			"geme": G.world.muro.geme()
			"luz": G.cfg.luz=int(a[1])
			"bicho": var fy:=p.yaw+deg_to_rad(float(a[3]) if a.size()>3 else 0.); var q:=p.global_position+Vector3(-sin(fy),0,-cos(fy))*float(a[2]); q.y=m.w.h(q.x,q.z) if not m.fauna.B[a[1]].has("alt") else p.global_position.y+(float(a[4]) if a.size()>4 else 5.); var bb:Dictionary=m.fauna.poe(a[1],q,p.yaw+PI*.5); if a.size()>5: bb.est=a[5]; bb.t=20.
			"chama": print("CHEGA ",a[1]," ",m.fauna.chega(a[1],p))
			"guarda": p.equip(""); await wait(1.2)
			"maos": await maos(a[1],float(a[2]))
			"semfauna": m.fauna.ligado=false
			"fauna": print(m.fauna.info())
			"ar": # ar = contagens; ar prova 1 = pinta de vermelho; ar 0 / ar 1 = desliga / liga; ar 1.6 = quantidade; ar so po = só essa família
				if a.size()>2 and a[1]=="prova": for q in m.ar.f: m.ar.f[q].material_override.set_shader_parameter("prova",float(a[2]))
				elif a.size()>2: for q in m.ar.f: m.ar.f[q].transparency=0.; m.ar.f[q].layers=1 if q==a[2] else 0
				elif a.size()>1: G.cfg.part=float(a[1])
				await wait(.1); print(m.ar.info())
			"chuva": m.rain=float(a[1]); m.rain_to=float(a[1])
			"deus": p.hp=1e6
			"peca": m.parts=["gasolina","bateria","ferram"]; m.radio_ok=true; m.mission()
			"tela": m.hud.open(a[1])
			"menu": m.on_pick("menu")
			"itens": for k in G.ITEMS: p.inv[k]=3
			"abre": m.hud.act(int(a[1]))
			"info": print("INFO pos %s hp %.0f folego %.0f mag %s inv %s kills %d z %s itens %d alvo %s partes %s bar %.0f modo %s fps %d"%[p.global_position.snapped(Vector3.ONE*.1),p.hp,p.folego,p.guns,p.inv,p.kills,G.horde.pool.filter(func(z): return z.visible).map(func(z): return [z.st,snappedf(z.global_position.distance_to(p.global_position),.1),snappedf(z.hp,1)]),G.items.size(),p.aim_n.label if p.aim_n else "-",m.parts,m.hud.bar,m.hud.mode,Engine.get_frames_per_second()] if p else "INFO modo "+m.hud.mode)
			"bench": await bench(float(a[1]),a[2] if a.size()>2 else "")
			"acessos": acessos()
			"cercas": cercas()
			"casas": await casas(int(a[1]),"f" in a,a[-1] if a[-1].begins_with("c-") else "")
			"gira": gira(float(a[1]),float(a[2]))
			"cerca": await cerca(a[1],int(a[2]),a[3]=="1",a[4] if a.size()>4 else "")
			"joga": await joga(a[1],a.slice(2))
			"pisca": # corre virando e guarda quadros seguidos: pisca nome yaw ; analisar com tools/pisca.py
				p.yaw=deg_to_rad(float(a[2])); key(KEY_W,true); key(KEY_SHIFT,true); await wait(1.6); var im:=[]; var y0:=p.yaw
				for k in 70:
					await RenderingServer.frame_post_draw; var g:=get_viewport().get_texture().get_image(); g.resize(480,270,Image.INTERPOLATE_BILINEAR); im.append(g); p.yaw=y0+sin(k*.09)*.9; await get_tree().process_frame
				key(KEY_W,false); key(KEY_SHIFT,false); DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://").path_join("../shots/pisca"))
				for k in im.size(): im[k].save_png(ProjectSettings.globalize_path("res://").path_join("../shots/pisca/%s_%02d.png"%[a[1],k]))
			"filme": p.filme=Vector3(deg_to_rad(float(a[1])),float(a[2]),float(a[3]) if a.size()>3 else 1.1); p.third=float(a[2])>0.
			"folha": await folha(a[1],int(a[2]),float(a[3]))
			"pe": await pe(a[1],float(a[2]))
			"treme": await treme(a[1],float(a[2]))
			"aa": G.suaviza(a[1])
			"qual": G.qualidade(int(a[1])); G.cfg.fov=80.; if a.size()>2: G.cfg.auto=false; G.escala(1.)
			"gpu": # custo médio da placa em N segundos parado
				var so:=0.; var qn:=0; var t1:=G.tm+float(a[1])
				while G.tm<t1: await get_tree().process_frame; so+=G.gpu(); qn+=1
				print("GPU %.2f ms escala %.2f  cpu %.2f fisica %.2f script %.2f  tri %d desenhos %d fps %d"%[so/maxi(qn,1),G.res,RenderingServer.viewport_get_measured_render_time_cpu(G.vp.get_viewport_rid()),Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)*1000.,Performance.get_monitor(Performance.TIME_PROCESS)*1000.,Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),Engine.get_frames_per_second()])
			"custo": await custo()
			"some": # some mob | some c- (tudo menos: ver nome) — esconde peças pelo começo do nome, para saber quanto custam
				for no in m.w.get_children():
					if no.has_meta("n") and str(no.get_meta("n")).begins_with(a[1].replace("-","_")): no.visible=false
			"onde": print("ONDE ",p.global_position.snapped(Vector3.ONE*.01)," trans %.2f ar %d chao %s"%[p.trans,p.ar,p.is_on_floor()]," ar_p %.2f fz %.2f hs %.2f vsu %.2f vy %.2f ar_t %.2f pw %s"%[p.ar_p,p.corpo.fz,p.hs,p.corpo.vsu,p.velocity.y,p.ar_t,p.corpo.pw])
			"grava": AudioServer.add_bus_effect(0,AudioEffectRecord.new()); (AudioServer.get_bus_effect(0,AudioServer.get_bus_effect_count(0)-1) as AudioEffectRecord).set_recording_active(true) # grava o que o jogador ouve
			"salva": var gr:=AudioServer.get_bus_effect(0,AudioServer.get_bus_effect_count(0)-1) as AudioEffectRecord; gr.get_recording().save_to_wav(ProjectSettings.globalize_path("res://").path_join("../shots/%s.wav"%a[1])); AudioServer.remove_bus_effect(0,AudioServer.get_bus_effect_count(0)-1)
			"fim": break
	get_tree().quit()
func poe_cerca(x:Array,lado:float,dist:float): # fica de frente para o objeto
	var p:Player=G.player; var y:float=float(x[4])+(PI if lado<0. else 0.); var d:=Basis(Vector3.UP,y)*Vector3.BACK; var q:=Vector3(x[1],0,x[3])+d*dist; q.y=m.w.floor_y(Vector3(q.x,m.w.h(q.x,q.z),q.z))+.02
	p.trans=0.; p.ar=0; p.salto=0.; p.folego=100.; p.velocity=Vector3.ZERO; p.hs=0.; p.global_position=q; p.reset_physics_interpolation(); p.yaw=y; p.byaw=y; p.pit=-.12
func casas(q:int,fo:bool,so:=""): # entra de verdade pela porta de cada modelo de casa: anda da calçada até o meio do cômodo
	var J:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://w/interior.json")); var p:Player=G.player
	for n in J:
		if so!="" and not n.trim_prefix("c_") in so.trim_prefix("c-").split("-"): continue
		var L:Array=m.w.W.props.filter(func(x): return x[0]==n); var ok:=0; var falha:=[]
		for i in q:
			var x:Array=L[(i*7+3)%L.size()]; var v:Array=J[n].vaos[0]; var B:=Basis(Vector3.UP,float(x[4])); var o:=Vector3(x[1],x[2],x[3]); var me:float=(v[3]+v[4])*.5; var pf:=func(d:float)->Vector3: return o+B*(Vector3(me,v[5],-(v[1]+d*signf(v[2]-v[1]))) if v[0]=="y" else Vector3(v[1]+d*signf(v[2]-v[1]),v[5],-me))
			var de:Vector3=pf.call(-4.4 if n=="c_tijolo" else -2.6); var pa:Vector3=pf.call(1.5); de.y=m.w.floor_y(Vector3(de.x,m.w.h(de.x,de.z),de.z))+.05; var dr:Vector3=(pa-de); dr.y=0.; dr=dr.normalized()
			p.trans=0.; p.ar=0; p.velocity=Vector3.ZERO; p.global_position=de; p.reset_physics_interpolation(); p.yaw=atan2(-dr.x,-dr.z); p.byaw=p.yaw; p.pit=-.05; await wait(.3)
			if fo and i==0: await foto(n+"_fora")
			key(KEY_W,true); var t0:=G.tm
			while G.tm-t0<(4.6 if n=="c_tijolo" else 3.6) and (pa-p.global_position).dot(dr)>.1: p.yaw=atan2(-(pa-p.global_position).x,-(pa-p.global_position).z); await get_tree().process_frame
			key(KEY_W,false); var e:=(pa-p.global_position); var bom:=Vector2(e.x,e.z).length()<.5 and absf(e.y)<.5
			if bom: ok+=1
			else: falha.append([x[1],x[3],snappedf((pa-p.global_position).dot(dr),.1),snappedf(e.y,.1)])
			if fo and i==0: await wait(.4); await foto(n+"_dentro"); p.yaw+=PI*.75; await wait(.4); await foto(n+"_volta")
		print("CASA %s entrou %d de %d %s"%[n,ok,q,falha])
func foto(n:String): await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://").path_join("../shots/casa_%s.jpg"%n))
func gira(g:float,s:float): # vira o olhar como quem move o mouse
	var p:Player=G.player; var y0:=p.yaw; var t0:=Time.get_ticks_usec()
	while Time.get_ticks_usec()-t0<s*1e6: p.yaw=y0+deg_to_rad(g)*smoothstep(0.,1.,(Time.get_ticks_usec()-t0)/s/1e6); await get_tree().process_frame
func cercas(): # decisão do salto em todas as cercas e obstáculos do mapa
	var R:={}
	for x in m.w.W.props:
		var n:String=x[0]
		if not (n in ["fence_rail","fence_10","fence_wood","barrier_a","barrier_b","crate_a","crate_b","sacos","bench","ammo_box","log","rock_set_0","generator","sedan"]): continue
		if not R.has(n): R[n]={"passa":0,"sobe":0,"nada":0,"h":[]}
		if R[n].passa+R[n].sobe+R[n].nada>120: continue
		poe_cerca(x,1.,{"sedan":1.5,"rock_set_0":2.3,"log":.6}.get(n,1.)); var p:Player=G.player; var ok:=p.tenta_transpor(); R[n]["nada" if not ok else ("sobe" if p.tr_sobe else "passa")]+=1; if ok: R[n].h.append(snappedf(p.tr_h-p.tr_a.y,.01))
		p.trans=0.
	for n in R: var h:Array=R[n].h; h.sort(); print("CERCA %s passa %d sobe %d nada %d altura %s"%[n,R[n].passa,R[n].sobe,R[n].nada,[h[0],h[h.size()/2],h[-1]] if h else []])
func cerca(n:String,i:int,corre:bool,fo:String): # pula de verdade: anda ou corre até a cerca e aperta espaço
	n=n.replace("-","_")
	var L:Array=m.w.W.props.filter(func(x): return x[0]==n); var x:Array=L[(i*37)%L.size()]; var p:Player=G.player; poe_cerca(x,1.,3.6 if corre else 1.6); var de:=Basis(Vector3.UP,p.yaw)*Vector3.FORWARD; await wait(.25)
	if p.filme.y>0.: p.filme.x=p.yaw+PI*.5
	key(KEY_W,true); if corre: key(KEY_SHIFT,true)
	var c:=Vector3(x[1],0,x[3]); var t0:=G.tm; while (c-p.global_position).dot(de)>(1.35 if corre else .75) and G.tm-t0<3.: await get_tree().process_frame
	key(KEY_SPACE,true); await wait(.05); key(KEY_SPACE,false); var pegou:=p.trans>0.
	if fo!="": await folha(fo,8,.17 if p.filme.y>0. else .2)
	else: await wait(1.6)
	key(KEY_W,false); key(KEY_SHIFT,false); t0=G.tm
	while p.trans>0. and G.tm-t0<2.: await get_tree().process_frame
	await wait(.25)
	print("SALTO %s #%d %s começou %s passou %s y %.2f chão %s"%[n,i,"correndo" if corre else "andando",pegou,(p.global_position-c).dot(de)>.25,p.global_position.y-m.w.floor_y(p.global_position),p.is_on_floor()])
func folha(n:String,q:int,ps:float): # quadros seguidos do corpo numa folha só
	var fp:bool=G.player.filme.y<=0.; var lg:=380 if fp else 190; var f:=Image.create(q*190,300 if not fp else 428,false,Image.FORMAT_RGB8); var t0:=Time.get_ticks_usec()
	for k in q:
		while Time.get_ticks_usec()-t0<k*ps*1e6: await get_tree().process_frame
		await RenderingServer.frame_post_draw; var g:=get_viewport().get_texture().get_image(); g.convert(Image.FORMAT_RGB8); var s:=g.get_size(); g=g if fp else g.get_region(Rect2i(s.x/2-int(s.y*.3167),0,int(s.y*.6333),s.y)); g.resize(lg,300 if not fp else 214,Image.INTERPOLATE_BILINEAR); f.blit_rect(g,Rect2i(Vector2i.ZERO,g.get_size()),Vector2i(k*190,0) if not fp else Vector2i(k%4*380,k/4*214))
	f.save_png(ProjectSettings.globalize_path("res://").path_join("../shots/%s.png"%n))
func pe(n:String,sec:float): # quanto o pé de apoio escorrega (m/s) e solavanco do quadril (m/s²)
	var p:Player=G.player; var L:=[]; var t0:=Time.get_ticks_usec()
	while Time.get_ticks_usec()-t0<sec*1e6: await RenderingServer.frame_post_draw; L.append([Time.get_ticks_usec()/1e6,p.corpo.mundo("ball_l").origin,p.corpo.mundo("ball_r").origin,p.corpo.mundo("pelvis").origin,p.hs,wrapf(p.yaw-p.byaw,-PI,PI),p.get_global_transform_interpolated().origin.y])
	var es:=[]; var mi:=[1e9,1e9]; for x in L: mi[0]=minf(mi[0],x[1].y-x[6]); mi[1]=minf(mi[1],x[2].y-x[6])
	for i in range(3,L.size(),3):
		var d:float=L[i][0]-L[i-3][0]; for s in 2: if L[i][1+s].y-L[i][6]<maxf(mi[s],.02)+.025 and L[i-3][1+s].y-L[i-3][6]<maxf(mi[s],.02)+.025: var u:Vector3=(L[i][1+s]-L[i-3][1+s])/d; es.append(Vector2(u.x,u.z).length())
	es.sort(); var hh:=L.map(func(x): return x[3].y-x[6]); var v:=0.; for x in L: v+=x[4]/L.size()
	print("PE %s vel %.2f | escorrega mediana %.2f p80 %.2f (n %d) | pé mais baixo %.3f/%.3f | quadril %.2f..%.2f | torção %.0f°"%[n,v,es[es.size()/2] if es else -1.,es[int(es.size()*.8)] if es else -1.,es.size(),mi[0],mi[1],hh.min(),hh.max(),rad_to_deg(L[-1][5])])
func bench(sec:float,n:String):
	var t:=Time.get_ticks_usec(); var f:=0; var wo:=0; var l:=t
	while Time.get_ticks_usec()-t<sec*1e6: await get_tree().process_frame; f+=1; var q:=Time.get_ticks_usec(); wo=maxi(wo,q-l); l=q
	print("BENCH %s %.1f ms (%.0f fps) pior %.1f ms"%[n,(Time.get_ticks_usec()-t)/1000./f,f*1e6/(Time.get_ticks_usec()-t),wo/1000.])

func joga(n:String,r:PackedStringArray): # joga como pessoa: teclas de verdade, olha o caminho, corre, desvia, fotografa e anota onde travou
	var p:Player=G.player; var pts:=[]; for i in r.size()/2: pts.append(Vector2(float(r[i*2]),float(r[i*2+1])))
	var q:=pts.size(); var f:=0; var t0:=Time.get_ticks_usec(); var ft:=0.; var foto:=0; var pres:=0; var pior:=0.; var lentos:=0; var soma:=0.; var pula:=2; var ds:=[]; key(KEY_W,true)
	for k in q:
		var preso_seg:=0; var parado:=0.; var ult:=p.global_position; var tt:=0.
		while Vector2(p.global_position.x,p.global_position.z).distance_to(pts[k])>2.5:
			await get_tree().process_frame; var dt:=get_process_delta_time(); tt+=dt; ft+=dt
			if pula>0: pula-=1 # quadro em que a foto foi gravada não conta
			else:
				f+=1; soma+=dt; pior=maxf(pior,dt); ds.append(dt)
				if dt>.022: lentos+=1
				if dt>.028: print("LENTO %s %.0f ms em %s t=%.1f degrau %d mudou há %.2f s gpu %.1f cpu %.1f"%[n,dt*1000.,p.global_position.snapped(Vector3.ONE),(Time.get_ticks_usec()-t0)/1e6,G.dyn,G.dt_t,G.gpu(),RenderingServer.viewport_get_measured_render_time_cpu(G.vp.get_viewport_rid())])
			var d:Vector2=pts[k]-Vector2(p.global_position.x,p.global_position.z); p.yaw=lerp_angle(p.yaw,atan2(-d.x,-d.y),1.-exp(-3.*dt)); p.pit=lerpf(p.pit,sin(tt*.6)*.06-.04,1.-exp(-2.*dt))
			key(KEY_SHIFT,fmod(tt,9.)>4.)
			if ft>5.: ft=0.; foto+=1; pula=3; await tira("%s%d"%[n,foto]); print("ANDA %s%d em %s"%[n,foto,p.global_position.snapped(Vector3.ONE)])
			parado+=dt
			if parado>1.5:
				if p.global_position.distance_to(ult)<.5: pres+=1; print("PRESO %s em %s indo a %s"%[n,p.global_position.snapped(Vector3.ONE*.1),pts[k]]); preso_seg+=1; var l:=KEY_A if (preso_seg+1)/2%2 else KEY_D; key(KEY_W,false); key(KEY_S,true); await wait(.35); key(KEY_S,false); key(l,true); await wait(.55+.35*preso_seg); key(KEY_W,true); await wait(1.1); key(l,false); pula=1
				else: preso_seg=0
				parado=0.; ult=p.global_position
			if tt>40.: print("DESISTIU %s de %s"%[n,pts[k]]); break
	key(KEY_W,false); key(KEY_SHIFT,false); var s:=(Time.get_ticks_usec()-t0)/1e6
	ds.sort(); print("JOGOU %s %.0f s, %.1f fps médio, 1%% pior %.1f ms, pior quadro %.0f ms, resolução %.2f, árvores %.0f m, quadros lentos %.1f%%, preso %d vezes"%[n,s,f/maxf(soma,.01),ds[int(ds.size()*.99)]*1000. if ds.size() else 0.,pior*1000.,G.res,G.arv,100.*lentos/maxi(f,1),pres])
func tira(n:String): await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://").path_join("../shots/%s.png"%n))

func acessos(): # anda com o corpo de verdade (cápsula e degrau do jogador) da rua até a frente de cada construção de shots/acessos.json
	var L:Array=JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../shots/acessos.json"))); var ss:PhysicsDirectSpaceState3D=G.player.get_world_3d().direct_space_state; var sh:=CapsuleShape3D.new(); sh.radius=.28; sh.height=1.6; var q:=PhysicsShapeQueryParameters3D.new(); q.shape=sh; q.collision_mask=1; q.exclude=[G.player.get_rid()]; var ruim:=0
	for a in L:
		var ok:=false; var mot:=""
		for k in a.r.size():
			var u:=Vector2(a.r[k][0],a.r[k][1]); var v:=Vector2(a.r[k][2],a.r[k][3]); var n:=maxi(int(u.distance_to(v)/.12),1); var y:float=G.world.floor_y(Vector3(u.x,G.world.h(u.x,u.y)+.3,u.y)); var foi:=true
			for i in n+1:
				var p:=u.lerp(v,float(i)/n); var ray:=PhysicsRayQueryParameters3D.create(Vector3(p.x,y+1.,p.y),Vector3(p.x,y-1.2,p.y),1); var h:=ss.intersect_ray(ray)
				if not h: foi=false; mot="buraco a %.1f m"%p.distance_to(v); break
				if h.position.y-y>.42 or h.normal.y<.64: foi=false; mot="degrau %.2f a %.1f m"%[h.position.y-y,p.distance_to(v)]; break
				y=h.position.y; q.transform=Transform3D(Basis(),Vector3(p.x,y+.43+.8,p.y)); var c:=ss.intersect_shape(q,1)
				if c: foi=false; mot="bate em %s a %.1f m"%[c[0].collider.get_meta("sup","?"),p.distance_to(v)]; break
			if foi: ok=true; break
		if not ok: ruim+=1; print("SEM ACESSO %s (%.0f, %.0f) %s"%[a.n,a.x,a.z,mot])
	print("ACESSOS %d construções, %d sem acesso"%[L.size(),ruim])
func custo(): # quantos triângulos cada família põe na tela agora (esconde uma por vez)
	var g:={}; var pilha:Array=[m.w]
	while pilha.size():
		var no:Node=pilha.pop_back(); pilha.append_array(no.get_children())
		if not (no is GeometryInstance3D) or not no.visible: continue
		var k:="?"; if no.has_meta("n"): k=str(no.get_meta("n"))
		else:
			var mt:Material=no.material_override; var ms:Mesh=no.mesh if no is MeshInstance3D else (no.multimesh.mesh if no is MultiMeshInstance3D else null)
			if not mt and ms and ms.get_surface_count(): mt=ms.surface_get_material(0)
			if mt is ShaderMaterial: k="["+mt.shader.resource_path.get_file().get_basename()+"]"
			if ms and k in ["[leaf]","[imp]"]: k+=ms.resource_path.get_file()
		g.get_or_add(k,[]).append(no)
	var t0:=0; for i in 4: await get_tree().process_frame
	t0=int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)); var o:=[]
	for k in g:
		for no in g[k]: no.visible=false
		for i in 3: await get_tree().process_frame
		o.append([t0-int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)),k])
		for no in g[k]: no.visible=true
	for i in 3: await get_tree().process_frame
	o.sort_custom(func(a,b): return a[0]>b[0]); var tx:=""; for x in o.slice(0,26): tx+="%s %.1fk  "%[x[1],x[0]/1000.]
	print("CUSTO %dk: "%(t0/1000),tx)

func treme(n:String,sec:float): # tremor da câmera e da arma, quadro a quadro, já descontado o movimento suave
	var p:Player=G.player; var L:=[]; var t0:=Time.get_ticks_usec()
	while Time.get_ticks_usec()-t0<sec*1e6:
		await RenderingServer.frame_post_draw; var c:=p.cam.global_transform; var w:=c.affine_inverse()*p.corpo.alvo if p.corpo.arma else Transform3D(); L.append([Time.get_ticks_usec()/1e6,c.origin,c.basis.get_euler(),w.origin,p.get_global_transform_interpolated().origin,p.velocity])
	var A:=[0.,0.,0.,0.]; var M:=[0.,0.,0.,0.]
	for i in range(1,L.size()-1):
		var dt:float=1./60.; var e:=[(L[i+1][1]-2.*L[i][1]+L[i-1][1]).length(),(L[i+1][2]-2.*L[i][2]+L[i-1][2]).length(),(L[i+1][3]-2.*L[i][3]+L[i-1][3]).length(),(L[i+1][4]-2.*L[i][4]+L[i-1][4]).length()]
		for k in 4: A[k]+=e[k]/(L.size()-2.); M[k]=maxf(M[k],e[k])
	print("TREME %s câmera %.2f/%.2f mm giro %.3f/%.3f° arma %.2f/%.2f mm corpo %.2f/%.2f mm (média/pior por quadro) n %d"%[n,A[0]*1000,M[0]*1000,rad_to_deg(A[1]),rad_to_deg(M[1]),A[2]*1000,M[2]*1000,A[3]*1000,M[3]*1000,L.size()])

var mf:=0
func maos(n:String,sec:float): # vigia as mãos quadro a quadro: giro brusco, torção do antebraço, punho dobrado demais, mão colada na câmera; guarda foto do pior quadro
	var p:Player=G.player; var c:Corpo=p.corpo; var t0:=Time.get_ticks_usec(); var ant:={}; var R:={"l":[0.,0.,0.,9.],"r":[0.,0.,0.,9.]}; var pior:=0.; var im:Image; var q:=""
	while Time.get_ticks_usec()-t0<sec*1e6:
		await RenderingServer.frame_post_draw; var v:=p.cam.global_transform.affine_inverse(); var nota:=0.
		for s in ["l","r"]:
			var h:=(v*c.mundo("hand_"+s)).orthonormalized(); var a:=(v*c.mundo("lowerarm_"+s)).orthonormalized(); var g:=0.
			if ant.has(s): g=maxf(rad_to_deg((ant[s][0] as Basis).get_rotation_quaternion().angle_to(h.basis.get_rotation_quaternion())),rad_to_deg((ant[s][1] as Basis).get_rotation_quaternion().angle_to(a.basis.get_rotation_quaternion())))
			ant[s]=[h.basis,a.basis]; var tw:=absf(rad_to_deg(c.torc[s])); var fr:=(c.mundo("middle_01_"+s).origin-c.mundo("hand_"+s).origin).normalized(); var an:=(c.mundo("hand_"+s).origin-c.mundo("lowerarm_"+s).origin).normalized(); var db:=rad_to_deg(fr.angle_to(an)); var pr:=minf(h.origin.length(),(v*c.mundo("middle_01_"+s).origin).length())
			var E:Array=R[s]; E[0]=maxf(E[0],g); E[1]=maxf(E[1],tw); E[2]=maxf(E[2],db); E[3]=minf(E[3],pr); nota=maxf(nota,maxf(g/25.,maxf(tw/110.,maxf(db/75.,.17/pr if p.third==false else 0.))))
		if nota>pior: pior=nota; im=get_viewport().get_texture().get_image(); q="%.2fs"%((Time.get_ticks_usec()-t0)/1e6)
	print("MAOS %-16s nota %.2f em %s | esq giro %.0f torção %.0f punho %.0f câmera %.2f | dir giro %.0f torção %.0f punho %.0f câmera %.2f  [mao%d]"%[n,pior,q,R.l[0],R.l[1],R.l[2],R.l[3],R.r[0],R.r[1],R.r[2],R.r[3],mf])
	if im: im.resize(640,360); im.save_png(ProjectSettings.globalize_path("res://").path_join("../shots/mao%02d.png"%mf)); mf+=1
