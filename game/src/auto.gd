extends Node
# Roteiro de teste com entrada real: auto="novo;espera 2;tp -10 -72 22 -7;foto x;tecla W 2;clique 1;mira 1"
var m
func key(k:Key,d:bool): var e:=InputEventKey.new(); e.physical_keycode=k; e.keycode=k; e.pressed=d; Input.parse_input_event(e)
func mb(b:int,d:bool): var e:=InputEventMouseButton.new(); e.button_index=b; e.pressed=d; e.position=get_viewport().get_mouse_position(); e.global_position=e.position; Input.parse_input_event(e)
func esc_ui()->float: return m.hud.tela.s*get_window().size.x/m.hud.tela.size.x # folha da tela → ponto da janela
func rato(p:Vector2,r:Vector2): var e:=InputEventMouseMotion.new(); e.position=p; e.global_position=p; e.relative=r; Input.parse_input_event(e)
func mbp(p:Vector2,d:bool): var e:=InputEventMouseButton.new(); e.button_index=1; e.pressed=d; e.position=p; e.global_position=p; Input.parse_input_event(e)
func _ready(): # a janela de teste não recebe o mouse nem o teclado de quem está usando o computador
	process_mode=PROCESS_MODE_ALWAYS; DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS,true); DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_MOUSE_PASSTHROUGH,true); run()
func wait(s:float): await get_tree().create_timer(s,true,false,true).timeout
func run():
	for c in G.args.auto.replace("_"," ").split(";"):
		var a:PackedStringArray=c.strip_edges().split(" ",false); var p:Player=G.player
		if a.is_empty(): continue
		match a[0]:
			"novo": # testes sempre de dia e no Ultra (pedido do dono); "qual" e "hora" no roteiro mudam
				m.start(false); G.cfg.luz=0; G.cfg.hora_para=true; m.hour=11.; m.rain=0.; m.rain_to=0.; if not G.args.has("qual"): G.qualidade(3); G.cfg.auto=false; G.dyn=0; G.escala(1.)
				await wait(.3)
			"cont": m.start(true); await wait(.3)
			"espera": await wait(float(a[1]))
			"tp": p.global_position=Vector3(float(a[1]),m.w.floor_y(Vector3(float(a[1]),m.w.h(float(a[1]),float(a[2])),float(a[2])))+.05,float(a[2])); p.reset_physics_interpolation(); p.velocity=Vector3.ZERO; p.deitado=0.; p.landv=0.; if a.size()>3: p.yaw=deg_to_rad(float(a[3])); p.byaw=p.yaw; p.pit=deg_to_rad(float(a[4]))
			"olha": p.yaw=deg_to_rad(float(a[1])); p.pit=deg_to_rad(float(a[2]))
			"criar": G.cria.call(a[1],a[2] if not a[2].is_valid_int() else int(a[2])) if a[1]!="item" else G.cria.item(a[2],1)
			"horda": G.bando.horda(int(a[1]))
			"tira": p.third=a[1]=="1"
			"foto": await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://").path_join("../shots/%s.png"%a[1]))
			"semhud": G.hud.get_parent().visible=false
			"cam": await camera_(a)
			"gesto": G.bando.todos[0].faz(a[1])
			"prende": prende(float(a[1])) # segura o bicho 0 a tantos metros do jogador, para a foto
			"tiro":
				mb(1,true)
				for i_ in (int(a[2]) if a.size()>2 else 1): await get_tree().process_frame
				await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://").path_join("../shots/%s.png"%a[1])); mb(1,false)
			"tecla": var k:=OS.find_keycode_from_string(a[1]); key(k,true); await wait(float(a[2]) if a.size()>2 else .1); key(k,false)
			"segura": key(OS.find_keycode_from_string(a[1]),true)
			"solta": key(OS.find_keycode_from_string(a[1]),false)
			"uim": rato(Vector2(float(a[1]),float(a[2]))*esc_ui(),Vector2.ONE); await wait(.15); # mouse na folha da tela do inventário
			"uic": var q_:Vector2=Vector2(float(a[1]),float(a[2]))*esc_ui(); rato(q_,Vector2.ONE); await wait(.05); for d_ in [true,false]: var e_:=InputEventMouseButton.new(); e_.button_index=int(a[3]) if a.size()>3 else 1; e_.pressed=d_; e_.position=q_; e_.global_position=q_; Input.parse_input_event(e_); await wait(.05)
			"uid": # arrasta; quinto valor: 1 gira no caminho, 2 para no meio e fotografa
				var k_:float=esc_ui(); var a_:=Vector2(float(a[1]),float(a[2]))*k_; var b_:=Vector2(float(a[3]),float(a[4]))*k_; var md:=int(a[5]) if a.size()>5 else 0; rato(a_,Vector2.ONE); await wait(.05); mbp(a_,true); await wait(.05)
				for i_ in 6: var e_:=InputEventMouseMotion.new(); e_.position=a_.lerp(b_,(i_+1)/6.); e_.global_position=e_.position; e_.relative=Vector2.ONE; e_.button_mask=1; Input.parse_input_event(e_); await wait(.03)
				if md&1: key(KEY_SPACE,true); await wait(.05); key(KEY_SPACE,false); await wait(.05)
				if md&2: await wait(.2); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://").path_join("../shots/arrasta.png"))
				mbp(b_,false); await wait(.1)
			"bolsa": var bz:=Bolsa.new(); bz.le(JSON.parse_string(JSON.stringify(p.bolsa.L))); print("SALVA E LÊ IGUAL ",str(bz.L)==str(p.bolsa.L)); print("BOLSA ",p.bolsa.L.map(func(q): return "%s×%d@%d:%d,%d%s"%[q.k,q.n,q.c,q.x,q.y,"r" if q.r else ""])," CHAO ",G.items.filter(func(i): return i.k!="").map(func(i): return [i.k,i.n])," INV ",p.inv," ARMAS ",p.guns)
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
			"dia": m.dia=int(a[1])
			"portao": G.world.muro.forca=float(a[1]); G.world.muro.aberto=absf(float(a[2])-.002) if a.size()>2 else G.world.muro.aberto # 1 abre, 0 fecha, -1 segue a noite
			"geme": G.world.muro.geme()
			"luz": G.cfg.luz=int(a[1])
			"bicho": var fy:=p.yaw+deg_to_rad(float(a[3]) if a.size()>3 else 0.); var q:=p.global_position+Vector3(-sin(fy),0,-cos(fy))*float(a[2]); q.y=m.w.h(q.x,q.z) if not m.fauna.B[a[1]].has("alt") else p.global_position.y+(float(a[4]) if a.size()>4 else 5.); var bb:Dictionary=m.fauna.poe(a[1],q,p.yaw+PI*.5); if a.size()>5: bb.est=a[5]; bb.t=20.
			"chama": print("CHEGA ",a[1]," ",m.fauna.chega(a[1],p))
			"guarda": p.equip(""); await wait(1.2)
			"larga": p.equip("") # guarda sem esperar, para fotografar no meio
			"maos": await maos(a[1],float(a[2]))
			"monstro": var fm:=p.yaw+deg_to_rad(float(a[2]) if a.size()>2 else 0.); var qm:=p.global_position+Vector3(-sin(fm),0,-cos(fm))*float(a[1]); qm.y=m.w.floor_y(Vector3(qm.x,m.w.h(qm.x,qm.z),qm.z)); G.bando.solta(qm,p.global_position-qm,int(a[3]) if a.size()>3 else 0) # monstro distância giro tipo: solta um bicho perto
			"bando": print(G.bando.info())
			"arena": await preload("res://src/arena.gd").luta(self,float(a[1])) # arena segundos: o piloto luta sozinho e o combate é medido
			"sobe": await preload("res://src/arena.gd").sobe(int(a[1]),Array(a.slice(2)).map(func(x): return int(x))) # sobe tipo [construções]
			"altura": for mo in G.bando.todos: print("ALTURA %.2f"%mo.altura()," cabeca %.2f"%(mo.cabeca().y-mo.p.y))
			"semonstro": G.bando.limpa(); G.bando.fila=0; G.bando.prox=1e9
			"mente": for mk in range(1,a.size()-1,2): for mo in G.bando.todos: mo.set(a[mk],float(a[mk+1])) # mente fome 1 certeza 1
			"nasce": G.bando.nasce(int(a[1]))
			"flagra": # flagra campo valor nome tempo: espera o bicho 0 entrar no modo/gesto/estado e fotografa
				var tf:=0.; while tf<float(a[4]) and (G.bando.todos.is_empty() or str(G.bando.todos[0].get(a[1]))!=a[2]): await get_tree().process_frame; tf+=get_process_delta_time()
				print("FLAGRA %s=%s em %.1f s "%[a[1],a[2],tf],"NAO" if tf>=float(a[4]) else "sim"," ",G.bando.todos[0].resumo() if G.bando.todos else ""); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://").path_join("../shots/%s.png"%a[3]))
			"telhado": # sobe o jogador no telhado do prédio n mais próximo
				var Bz:Array=m.w.W.buildings.duplicate(); Bz.sort_custom(func(u,v): return Vector2(u.x-p.global_position.x,u.z-p.global_position.z).length()<Vector2(v.x-p.global_position.x,v.z-p.global_position.z).length()); var bz:Dictionary=Bz[int(a[1])]; var hz:=p.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(bz.x+.7,200,bz.z+.7),Vector3(bz.x+.7,-5,bz.z+.7),1)); p.global_position=hz.position+Vector3.UP*.05; p.reset_physics_interpolation(); print("TELHADO ",hz.position," solo ",m.w.h(bz.x,bz.z)," ",hz.normal)
			"mirabicho": var vm:Vector3=G.bando.todos[0].centro()-(p.global_position+Vector3.UP*1.6); p.yaw=atan2(-vm.x,-vm.z); p.pit=atan2(vm.y,Vector2(vm.x,vm.z).length())
			"osso": var om:Monstro=G.bando.todos[0]; var oq:Vector3=(om.sk.global_transform*om.sk.get_bone_global_pose(om.osso[a[1].replace("-","_")])).origin-p.cam.global_position; p.yaw=atan2(-oq.x,-oq.z); p.pit=atan2(oq.y,Vector2(oq.x,oq.z).length()) # aponta para um osso do bicho 0
			"bala": # bala osso dano: tiro certeiro sem depender da mira
				var om:Monstro=G.bando.todos[0]; var oq:Vector3=om.sk.global_transform*om.sk.get_bone_global_pose(om.osso[a[1].replace("-","_")]).origin; var od:Vector3=(oq-p.cam.global_position).normalized(); om.ferido(float(a[2]),oq-od*.4,od)
			"ritmo": # ritmo nome segundos: média e pior quadro, sem fotografar
				var rt:=[]; var r0:=Time.get_ticks_usec(); var ra:=r0
				while ra-r0<float(a[2])*1e6:
					await get_tree().process_frame; var rb:=Time.get_ticks_usec(); rt.append((rb-ra)/1000.)
					if rb-ra>70000: print("TRANCO %.0f ms em %s"%[(rb-ra)/1000.,p.global_position])
					ra=rb
				rt.sort(); print("RITMO %s media %.1f ms pior %.0f %.0f %.0f proc %.1f fis %.1f"%[a[1],float(ra-r0)/1000./rt.size(),rt[-1],rt[-2],rt[-3],Performance.get_monitor(Performance.TIME_PROCESS)*1000.,Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)*1000.]);  print("  acima de 1,5x a mediana: ",rt.filter(func(q): return q>rt[rt.size()/2]*1.5).size()," de ",rt.size()," mediana %.1f p95 %.1f p99 %.1f"%[rt[rt.size()/2],rt[int(rt.size()*.95)],rt[int(rt.size()*.99)]])
			"luta": # luta segundos osso [recua]: mira andando atrás do osso e atira em rajadas curtas, com o mouse de verdade
				var lt:=0.; var lb:=0.; var ap_:=false; var ns:=a[2].replace("-","_"); var rec_:=a.size()>3; var recua:=false
				while lt<float(a[1]) and G.bando.todos and not p.dead:
					await get_tree().process_frame; var dt:=get_process_delta_time(); lt+=dt; lb-=dt; var om:Monstro=G.bando.todos[0]; var nn:=ns
					if om.morto and om.morto_t>1.2: break
					if om.fora.has(int(om.osso[nn])): nn="torax"
					var oq:Vector3=(om.sk.global_transform*om.sk.get_bone_global_pose(om.osso[nn])).origin-p.cam.global_position; var y1:=atan2(-oq.x,-oq.z); var p1:=atan2(oq.y,Vector2(oq.x,oq.z).length()); var k:=1.-exp(-dt*7.)
					var ey:=wrapf(y1-p.yaw,-PI,PI); p.yaw+=ey*k+sin(lt*3.1)*.0016; p.pit+=(p1-p.pit)*k+sin(lt*4.3)*.0012
					var bom:=absf(ey)<.07 and absf(p1-p.pit)<.07
					if ap_ and (lb<=0. or not p.GUN[p.cur].auto): ap_=false; mb(1,false); lb=randf_range(.25,.5)
					elif not ap_ and bom and lb<=0. and p.guns[p.cur]>0: ap_=true; mb(1,true); lb=randf_range(.35,.75)
					elif p.guns[p.cur]==0 and p.acao=="": key(KEY_R,true); await wait(.05); key(KEY_R,false)
					if rec_: var perto_:=oq.length()<7.; if perto_!=recua: recua=perto_; key(KEY_S,recua)
				if ap_: mb(1,false)
				if recua: key(KEY_S,false)
			"bandos": var tb:=Timer.new(); tb.wait_time=float(a[1]); tb.autostart=true; tb.timeout.connect(func(): print(G.bando.info())); add_child(tb)
			"acelera": Engine.time_scale=float(a[1])
			"relogio": G.cfg.hora_para=a[1]!="1"
			"grava": # grava nome segundos: um quadro por imagem (usar com FX=30)
				for gi in int(float(a[2])*30.): await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://").path_join("../shots/film/%s_%04d.jpg"%[a[1],gi]),.93); await get_tree().process_frame
			"cheira": for mo in G.bando.todos: mo.alvo=p.global_position; mo.certeza=1.; mo.alvo_t=0.; mo.fome=1.; mo.raiva=.6 # já sabe onde o jogador está
			"segue": G.bando.segue(int(a[1]),float(a[2]),float(a[3]),float(a[4])) # câmera de teste: qual giro altura distância
			"vigia": # vigia N segundos de M em M: diário do bicho
				var tv:=0.; while tv<float(a[1]): print("%.0f "%tv,G.bando.info()); await wait(float(a[2])); tv+=float(a[2])
			"semfauna": m.fauna.ligado=false
			"fauna": print(m.fauna.info())
			"ar": # ar = contagens; ar prova 1 = pinta de vermelho; ar 0 / ar 1 = desliga / liga; ar 1.6 = quantidade; ar so po = só essa família
				if a.size()>2 and a[1]=="prova": for q in m.ar.f: m.ar.f[q].material_override.set_shader_parameter("prova",float(a[2]))
				elif a.size()>2: for q in m.ar.f: m.ar.f[q].transparency=0.; m.ar.f[q].layers=1 if q==a[2] else 0
				elif a.size()>1: G.cfg.part=float(a[1])
				await wait(.1); print(m.ar.info())
			"chuva": m.rain=float(a[1]); m.rain_to=float(a[1])
			"deus": p.hp=1e6; G.adm.vida=true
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
			"filme": p.filme=Vector3(deg_to_rad(float(a[1])),float(a[2]),float(a[3]) if a.size()>3 else 1.1); p.third=float(a[2])>0.; p.filme_y=float(a[4]) if a.size()>4 else .95
			"girad": gira(float(a[1]),float(a[2])) # gira sem esperar, para gravar junto
			"cercad": cerca_d=a[4]; await cerca(a[1],int(a[2]),a[3]=="1",""); cerca_d=""
			"ladeira": # sobe uma ladeira do mapa: ladeira graus
				var ha:=func(x:float,z:float)->float: return m.w.h(x,z)
				var al:=tan(deg_to_rad(float(a[1]))); var ach:=false
				for gx in range(-380,381,12):
					if ach: break
					for gz in range(-380,381,12):
						var g0:=Vector2(ha.call(gx+3,gz)-ha.call(gx-3,gz),ha.call(gx,gz+3)-ha.call(gx,gz-3))/6.; if absf(g0.length()-al)>.05 or ha.call(gx,gz)<1.5: continue
						var gd:=g0.normalized(); var bom:=true; for k in [-5.,5.,10.]: var u:Vector2=Vector2(gx,gz)+gd*float(k); bom=bom and absf((ha.call(u.x+gd.x*2.,u.y+gd.y*2.)-ha.call(u.x-gd.x*2.,u.y-gd.y*2.))/4.-al)<.12
						if bom and absf(m.w.floor_y(Vector3(gx,ha.call(gx,gz),gz))-ha.call(gx,gz))<.05: ach=true; p.poe(Vector3(gx,ha.call(gx,gz)+.05,gz)); p.yaw=atan2(-gd.x,-gd.y); p.byaw=p.yaw; p.pit=0.; p.filme.x=p.yaw+PI*.5; print("LADEIRA ",gx," ",gz); break
			"denso": await denso(a[1],float(a[2])) # todos os quadros do trecho, com medida das pernas (tools/denso.sh)
			"folha": await folha(a[1],int(a[2]),float(a[3]))
			"balas": p.guns[p.cur]=int(a[1])
			"punho": print("PUNHO %s %s d %.0f e %.0f"%[p.corpo.quem,p.cur,p.corpo.punho_ang("r"),p.corpo.punho_ang("l")]," cotovelo d %.0f"%rad_to_deg((p.corpo.gb("lowerarm_r").origin-p.corpo.gb("upperarm_r").origin).angle_to(p.corpo.gb("hand_r").origin-p.corpo.gb("lowerarm_r").origin))," torção ombro d %.0f e %.0f, antebraço d %.0f e %.0f, giro %.2f"%[rad_to_deg(p.corpo.tor_o.get("r",0.)),rad_to_deg(p.corpo.tor_o.get("l",0.)),rad_to_deg(p.corpo.torc.r),rad_to_deg(p.corpo.torc.l),p.corpo.giro_c.r]," antebraço na arma d ",p.corpo.ante("r")," e ",p.corpo.ante("l"))
			"pe": await pe(a[1],float(a[2]))
			"ocl": await ocl(int(a[1]))
			"pernas": await pernas(a[1],float(a[2]))
			"junto": gira(float(a[1]),float(a[2])); await pernas("%s %s em %s"%[a[3],a[1],a[2]],float(a[2])+.6) # gira e mede ao mesmo tempo
			"treme": await treme(a[1],float(a[2]))
			"vibra": await vibra(a[1],float(a[2]))
			"coldre": # medida do coldre esculpido e do cano do revólver, em metros
				var qc:Corpo=p.corpo; var cm_:MeshInstance3D=qc.pc.su_coldre; var V:PackedVector3Array=cm_.mesh.surface_get_arrays(0)[0]; var ys:=[]
				for f in 12: ys.append([1e9,-1e9,1e9,-1e9])
				var bb:=cm_.mesh.get_aabb(); print("COLDRE ",bb," osso ",qc.mundo("thigh_r").affine_inverse()*cm_.global_transform)
				for v in V: var f:=clampi(int((v.y-bb.position.y)/bb.size.y*12.),0,11); var y:Array=ys[f]; y[0]=minf(y[0],v.x); y[1]=maxf(y[1],v.x); y[2]=minf(y[2],v.z); y[3]=maxf(y[3],v.z)
				for f in 12: print("  faixa %d y %.3f x %.3f..%.3f z %.3f..%.3f"%[f,bb.position.y+bb.size.y*(f+.5)/12.,ys[f][0],ys[f][1],ys[f][2],ys[f][3]])
			"semcoldre": G.args.semcol="1"
			"par": await par(a[1])
			"cfg": G.cfg[a[1]]=float(a[2]); G.aplica(a[1])
			"aa": G.suaviza(a[1])
			"qual": G.qualidade(int(a[1])); G.cfg.fov=80.; if a.size()>2: G.cfg.auto=false; G.escala(1.)
			"gpu": # custo médio da placa em N segundos parado
				var so:=0.; var qn:=0; var t1:=G.tm+float(a[1])
				while G.tm<t1: await get_tree().process_frame; so+=G.gpu(); qn+=1
				print("GPU %.2f ms escala %.2f  cpu %.2f fisica %.2f script %.2f  tri %d desenhos %d fps %d"%[so/maxi(qn,1),G.res,RenderingServer.viewport_get_measured_render_time_cpu(G.vp.get_viewport_rid()),Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)*1000.,Performance.get_monitor(Performance.TIME_PROCESS)*1000.,Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),Engine.get_frames_per_second()])
			"custo": await custo()
			"peso": await peso(a[1])
			"pesog": G.escala(.3); await peso(a[1]+"_GEOMETRIA"); G.escala(1.)
			"pecas": await pecas()
			"chapa": await chapa(a[1])
			"ab": await ab(a[1])
			"cheia": await tela(a[1])
			"fluidez": await fluidez(a[1],float(a[2]))
			"achaescada": await achaescada()
			"escada": var es:Dictionary=G.world.moveis.E[int(a[1])]; var cima:bool=a.size()>2 and a[2]=="cima"; var qe:Vector3=es.p+es.n*(.9 if not cima else -.9)+Vector3.UP*(es.h+.05 if cima else .05); p.poe(qe); p.yaw=atan2(es.n.x,es.n.z)+(PI if cima else 0.); p.byaw=p.yaw; p.pit=0.; pass
			"folego": p.folego=100.; p.hp=100.
			"porta": var pt:Dictionary=G.world.moveis.P[int(a[1])]; pt.ang=0.; pt.alvo=0.; pt.v=0.; pt.g.rotation.y=0.; pt.cs.disabled=false; var no_:Node3D=pt.no; var pz:=no_.transform*Vector3(pt.lar*.55,.05,-float(a[2])); p.poe(pz); var dz:Vector3=pt.c-pz; p.yaw=atan2(-dz.x,-dz.z); p.byaw=p.yaw; p.pit=-.05; if p.filme.y>0.: p.filme.x=p.yaw+.6
			"quina": # encosta num contêiner a a[1] m da ponta (a[2]: 1 direita, -1 esquerda)
				var L:Array=m.w.W.props.filter(func(x): return x[0]=="cont_a"); var x:Array=L[int(a[3]) if a.size()>3 else 0]; var dd:Array=m.w.meta["cont_a"].d; var Bq:=Basis(Vector3.UP,float(x[4])); var lx:=float(dd[0])>float(dd[2]); var nq:Vector3=Bq*(Vector3(0,0,1) if lx else Vector3(1,0,0)); var tq:=Vector3.UP.cross(nq); var q0:Vector3=Vector3(x[1],x[2],x[3])+nq*(float(dd[2] if lx else dd[0])*.5+.5)+tq*float(a[2])*(float(dd[0] if lx else dd[2])*.5-float(a[1])); p.poe(Vector3(q0.x,m.w.floor_y(q0+Vector3.UP*.5)+.05,q0.z)); p.yaw=atan2(nq.x,nq.z); p.byaw=p.yaw; p.pit=0.; if p.filme.y>0.: p.filme.x=p.yaw+PI*.12
			"dano": p.hurt(float(a[1]),p.global_position+Vector3.FORWARD)
			"mata": p.ult_dano=float(a[1]); p.hp=0.; p.die()
			"olho": print("MODO %s clipe %s hs %.2f pos %s chao %s ar %d trans %.2f inc %.2f capa %s olha %s folego %.0f"%[p.mv.modo,p.corpo.mov_n,p.hs,p.global_position.snapped(Vector3.ONE*.01),p.is_on_floor(),p.ar,p.trans,p.mv.inc,p.mv.capa,p.mv.olha.snapped(Vector2.ONE*.01),p.folego])
			"rato": var r0:=Vector2(float(a[1]),float(a[2])); var tr0:=float(a[3]); var dn:=0.; while dn<1.: var pa:=minf(get_process_delta_time()/tr0,1.-dn); dn+=pa; rato(get_viewport().get_mouse_position(),r0*pa); await get_tree().process_frame
			"somec": var kk:="_".join(a.slice(1)); if p.corpo.pc.has(kk): (p.corpo.pc[kk] as MeshInstance3D).mesh=ArrayMesh.new() # some só uma peça do personagem: somec ho_camisa
			"some": # some mob | some c- (tudo menos: ver nome) — esconde peças pelo começo do nome, para saber quanto custam
				for no in m.w.get_children():
					if no.has_meta("n") and str(no.get_meta("n")).begins_with(a[1].replace("-","_")): no.visible=false
			"onde": print("ONDE ",p.global_position.snapped(Vector3.ONE*.01)," trans %.2f ar %d chao %s"%[p.trans,p.ar,p.is_on_floor()]," ar_p %.2f fz %.2f hs %.2f vsu %.2f vy %.2f ar_t %.2f pw %s"%[p.ar_p,p.corpo.fz,p.hs,p.corpo.vsu,p.velocity.y,p.ar_t,p.corpo.pw])
			"grava": AudioServer.add_bus_effect(0,AudioEffectRecord.new()); (AudioServer.get_bus_effect(0,AudioServer.get_bus_effect_count(0)-1) as AudioEffectRecord).set_recording_active(true) # grava o que o jogador ouve
			"salva": var gr:=AudioServer.get_bus_effect(0,AudioServer.get_bus_effect_count(0)-1) as AudioEffectRecord; gr.get_recording().save_to_wav(ProjectSettings.globalize_path("res://").path_join("../shots/%s.wav"%a[1])); AudioServer.remove_bus_effect(0,AudioServer.get_bus_effect_count(0)-1)
			"filma": var T:=GDScript.new(); T.source_code=FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../gameplay/filma.gd")); T.reload(); var no:Node=T.new(); no.set("m",m); add_child(no); await no.call("roda",a.slice(1)) # grava cenas de vídeo: gameplay/filma.gd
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
	var p:Player=G.player; var y0:=p.yaw; var t:=0. # tempo do jogo, não do relógio: vale também na gravação quadro a quadro
	while t<s: t+=get_process_delta_time(); p.yaw=y0+deg_to_rad(g)*smoothstep(0.,1.,t/s); await get_tree().process_frame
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
var cerca_d:=""
func cerca(n:String,i:int,corre:bool,fo:String): # pula de verdade: anda ou corre até a cerca e aperta espaço
	n=n.replace("-","_")
	var L:Array=m.w.W.props.filter(func(x): return x[0]==n); var x:Array=L[(i*37)%L.size()]; var p:Player=G.player; poe_cerca(x,1.,3.6 if corre else 1.6); var de:=Basis(Vector3.UP,p.yaw)*Vector3.FORWARD; p.folego=100.; await wait(.25)
	if p.filme.y>0.: p.filme.x=p.yaw+PI*.5
	key(KEY_W,true); if corre: key(KEY_SHIFT,true)
	var c:=Vector3(x[1],0,x[3]); var t0:=G.tm; while (c-p.global_position).dot(de)>(1.35 if corre else .75) and G.tm-t0<3.: await get_tree().process_frame
	key(KEY_SPACE,true); await wait(.05); key(KEY_SPACE,false); var pegou:=p.trans>0.
	if cerca_d!="": await denso(cerca_d,2.4)
	elif fo!="": await folha(fo,8,.17 if p.filme.y>0. else .2)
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
func perna_mede(c:Corpo,s:String)->Array: # dobra do joelho (negativa = para trás), quebra lateral do joelho, torção do tornozelo, dobra do tornozelo, giro da coxa no quadril
	var R:=func(b:String)->Basis: return c.gb(b).basis.orthonormalized()*(c.rest[b] as Transform3D).basis.orthonormalized().inverse()
	var o:=func(b:String)->Vector3: return (c.rest[b] as Transform3D).origin
	var dt:Vector3=(o.call("calf_"+s)-o.call("thigh_"+s)).normalized(); var dc:Vector3=(o.call("foot_"+s)-o.call("calf_"+s)).normalized(); var fw:Vector3=o.call("ball_"+s)-o.call("foot_"+s); fw.y=0.; var h:=fw.normalized().cross(dt).normalized()
	var T:Basis=R.call("thigh_"+s); var C:Basis=R.call("calf_"+s); var F:Basis=R.call("foot_"+s); var Pv:Basis=R.call("pelvis"); var a:=T*dt; var b:=C*dc
	var tw:=func(q:Quaternion,x:Vector3)->float: return rad_to_deg(wrapf(2.*atan2(Vector3(q.x,q.y,q.z).dot(x),q.w),-PI,PI))
	return [rad_to_deg(atan2(a.cross(b).dot(T*h),a.dot(b))),rad_to_deg((T*h).angle_to(C*h)),tw.call((C.inverse()*F).get_rotation_quaternion(),dc),rad_to_deg((C.inverse()*F).get_rotation_quaternion().get_angle()),tw.call((Pv.inverse()*T).get_rotation_quaternion(),dt)]
func denso(n:String,sec:float): # grava TODOS os quadros: pernas de perto (320x320) e corpo inteiro (um a cada dois); rode com FX=30 para o jogo esperar a gravação
	var p:Player=G.player; var c:Corpo=p.corpo; var t:=0.; var I:=[]; var K:=[]; var M:=[]; var q:=0
	while t<sec:
		await RenderingServer.frame_post_draw; t+=get_process_delta_time(); var g:=get_viewport().get_texture().get_image(); g.convert(Image.FORMAT_RGB8)
		var o:=p.get_global_transform_interpolated().origin; var ce:=o+Vector3.UP*.52; var z:=p.cam.global_position.distance_to(ce); var esc:=g.get_height()*.5/tan(deg_to_rad(p.cam.fov*.5))/z*(float(g.get_height())/get_viewport().get_visible_rect().size.y)
		var tira:=func(w:Vector3,lx:float,ly:float,tx:int,ty:int)->Image: var u:Vector2=p.cam.unproject_position(w)*(float(g.get_height())/get_viewport().get_visible_rect().size.y); var r:=Image.create(int(lx*esc),int(ly*esc),false,Image.FORMAT_RGB8); r.blit_rect(g,Rect2i(int(u.x-lx*esc*.5),int(u.y-ly*esc*.5),int(lx*esc),int(ly*esc)),Vector2i.ZERO); r.resize(tx,ty,Image.INTERPOLATE_BILINEAR); return r
		I.append(tira.call(ce,1.7,1.55,350,320)); if q%2==0: K.append(tira.call(o+Vector3.UP*.95,1.5,2.25,240,360))
		var L:={"t":t,"v":p.hs,"m":c.mov_n+"|"+(c.als.ac_n if c.als else "")}
		for s in ["l","r"]: L[s]=perna_mede(c,s).map(func(x): return snappedf(x,.1))+[snappedf(c.mundo("ball_"+s).origin.y-m.w.floor_y(c.mundo("ball_"+s).origin+Vector3.UP*.3),.001)]
		var e:Vector3=c.mundo("ball_l").origin-c.mundo("ball_r").origin; L["d"]=snappedf(Vector2(e.x,e.z).length(),.01); L["pl"]=snappedf(c.pl_k,.01); var bw:={}; for s in ["l","r"]: var b_:=c.mundo("ball_"+s).origin; bw[s]=[snappedf(b_.x,.001),snappedf(b_.z,.001)]
		L["w"]=bw; L["x"]=[snappedf(p.cro,.01),snappedf(c.pw.agl,.01),snappedf(c.mundo("pelvis").origin.y-c.chao,.001),snappedf(c.chao-p.global_position.y,.001),snappedf(c.no_chao,.01),snappedf(c.quad,.001),snappedf(c.pw.esp,.01),snappedf(c.mundo("foot_r").origin.y-c.chao,.001),snappedf(c.global_position.y-c.chao,.001)]; M.append(L); q+=1
	var d:=ProjectSettings.globalize_path("res://").path_join("../shots/dn/")
	for x in [["p",I,350,320,5,5],["c",K,240,360,8,4]]:
		var A:Array=x[1]; var por:int=x[4]*x[5]
		for f in ceili(A.size()/float(por)):
			var S:=Image.create(x[2]*x[4],x[3]*x[5],false,Image.FORMAT_RGB8); for i in mini(por,A.size()-f*por): S.blit_rect(A[f*por+i],Rect2i(0,0,x[2],x[3]),Vector2i(i%int(x[4])*x[2],i/int(x[4])*x[3]))
			S.save_png(d+"%s_%s%d.png"%[n,x[0],f])
	var fo:=FileAccess.open(d+n+".json",FileAccess.WRITE); fo.store_string(JSON.stringify(M)); fo.close()
func pernas(n:String,sec:float): # joelho (dobra e lado), distância entre as pernas, torção do pé e altura da sola
	var c:Corpo=G.player.corpo; var t0:=Time.get_ticks_usec(); var dob:=[]; var tras:=0; var dm:=9.; var tor:=0.; var so:=[]; var q:=0; var gj:=0.; var ga:={}
	while Time.get_ticks_usec()-t0<sec*1e6:
		await RenderingServer.frame_post_draw; q+=1; var J:={}
		for s in ["l","r"]:
			var h:=c.mundo("thigh_"+s).origin; var k:=c.mundo("calf_"+s).origin; var f:=c.mundo("foot_"+s).origin; var b:=c.mundo("ball_"+s).origin; J[s]=[h,k,f,b]; dob.append(rad_to_deg((k-h).angle_to(f-k))); var d:=(f-h).normalized(); var pr:=k-h; pr-=d*pr.dot(d); var tf:=b-f; tf-=d*tf.dot(d)
			if pr.dot(tf.normalized())<0.: tras+=1
			var by:=-c.global_basis.z; tor=maxf(tor,rad_to_deg(Vector2(by.x,by.z).angle_to(Vector2(b.x-f.x,b.z-f.z)))); so.append(b.y-c.chao); var bk:Quaternion=c.sk.get_bone_pose_rotation(c.ix["calf_"+s]); if ga.has(s): gj=maxf(gj,rad_to_deg(ga[s].angle_to(bk)))
			ga[s]=bk
		for u in 5: for v in 5: dm=minf(dm,(J.l[1] as Vector3).lerp(J.l[2],u/4.).distance_to((J.r[1] as Vector3).lerp(J.r[2],v/4.)))
	dob.sort(); so.sort(); print("PERNAS %s q %d | joelho dobra min %.0f med %.0f max %.0f | para trás %d | pernas a %.2f m | pé torcido %.0f° | ponta %.3f..%.3f | maior giro do joelho num quadro %.0f°"%[n,q,dob[0],dob[dob.size()/2],dob[-1],tras,dm,tor,so[0],so[-1],gj])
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
func tela(n:String): # quanto custa a tela cheia: alisamento, resolução, tudo escondido
	var b:Vector2=await mede(24); G.suave.visible=false; var c:Vector2=await mede(24); G.suave.visible=true; m.w.visible=false; var d:Vector2=await mede(24); G.suave.visible=false; var e:Vector2=await mede(24); G.suave.visible=true; m.w.visible=true; G.escala(.5); var f:Vector2=await mede(24); G.escala(1.)
	var vv:=G.vp.get_viewport_rid(); var rr:=get_tree().root.get_viewport_rid(); await mede(10); print("TELA %s tudo %.1f sem_alisar %.1f sem_mundo %.1f sem_nada %.1f meia_res %.1f | mundo %.1f raiz %.1f"%[n,b.x,c.x,d.x,e.x,f.x,RenderingServer.viewport_get_measured_render_time_gpu(vv),RenderingServer.viewport_get_measured_render_time_gpu(rr)])
func pecas(): # triângulos de cada peça do corpo que estão mesmo indo para a placa agora
	var tx:=""; var c:Corpo=G.player.corpo; var L:=[]
	for n in c.pc: L.append(c.pc[n]); var b=c.pc[n].get_node_or_null(n+"__b"); if b: L.append(b)
	for x in c.som_l: L.append(x[1])
	for o in L:
		for i in 3: await get_tree().process_frame
		var a:=Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME); o.layers=0
		for i in 3: await get_tree().process_frame
		var d:=a-Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME); o.layers=1
		if d>900: tx+="%s %.0fk  "%[o.name,d/1000.]
	print("PECAS ",tx)
func usados()->Dictionary: # programas em uso -> recurso Shader
	var g:={}; var pilha:Array=[m]
	while pilha.size():
		var no:Node=pilha.pop_back(); pilha.append_array(no.get_children())
		if not (no is GeometryInstance3D): continue
		var ms:Mesh=no.mesh if no is MeshInstance3D else (no.multimesh.mesh if no is MultiMeshInstance3D and no.multimesh else null); var L:=[no.material_override]
		if ms: for i in ms.get_surface_count(): L.append(no.get_active_material(i) if no is MeshInstance3D else ms.surface_get_material(i))
		for mt in L: if mt is ShaderMaterial and mt.shader and mt.shader.resource_path!="": g[mt.shader.resource_path.get_file().get_basename()]=mt.shader
	g["suave"]=(G.suave.material as ShaderMaterial).shader; return g
func inteiro(sh:Shader)->String: # código com os includes já dentro
	var c:=sh.code; var r:=RegEx.create_from_string('#include "(res://[^"]+)"')
	var q:=r.search(c)
	while q: c=c.replace(q.get_string(),FileAccess.get_file_as_string(q.get_string(1))); q=r.search(c)
	return c
func chapa(n:String): # quanto custa pintar o ponto em cada programa: troca a cor final por cinza (os recortes continuam)
	var g:=usados(); var tx:=""; var b:Vector2=await mede(24)
	for k in g:
		var sh:Shader=g[k]; var c0:=sh.code
		if k=="suave" or not "ALBEDO=" in inteiro(sh): continue
		var c:=inteiro(sh); var i:=c.rfind("ALBEDO="); var j:=c.find(";",i); sh.code=c.substr(0,i)+"ALBEDO=vec3(0.3)"+c.substr(j); var v:Vector2=await mede(9); sh.code=c0; tx+="%s %.1f  "%[k,b.x-v.x]
	print("CHAPA %s base %.1f | "%[n,b.x],tx)
func ab(dir:String): # compara os programas de shots/<dir>/*.gdshader com os atuais, no mesmo quadro
	var g:=usados(); var tx:=""; var p0:=ProjectSettings.globalize_path("res://").path_join("../shots/"+dir)
	for f in DirAccess.get_files_at(p0):
		var k:=f.get_basename(); if not g.has(k): continue
		var sh:Shader=g[k]; var c0:=sh.code; var a:Vector2=await mede(24); sh.code=FileAccess.get_file_as_string(p0+"/"+f); var v:Vector2=await mede(24); sh.code=c0; var a2:Vector2=await mede(24); tx+="%s %.2f -> %.2f (%.2f)  "%[k,(a.x+a2.x)*.5,v.x,v.x-(a.x+a2.x)*.5]
	print("AB ",tx)
func mede(q:=14)->Vector2: # placa e quadro, em ms
	for i in 4: await get_tree().process_frame
	var s:=0.; var c:=0.; for i in q: await get_tree().process_frame; s+=G.gpu(); c+=RenderingServer.viewport_get_measured_render_time_cpu(G.vp.get_viewport_rid())
	return Vector2(s,c)/q
func peso(n:String): # quanto custa em ms de placa cada família: esconde uma por vez
	var g:={}; var pilha:Array=[m]
	while pilha.size():
		var no:Node=pilha.pop_back(); pilha.append_array(no.get_children())
		if not (no is GeometryInstance3D) or not no.is_visible_in_tree(): continue
		var k:="?"; var mt:Material=no.material_override; var ms:Mesh=no.mesh if no is MeshInstance3D else (no.multimesh.mesh if no is MultiMeshInstance3D and no.multimesh else null)
		if not mt and no is MeshInstance3D and ms and ms.get_surface_count(): mt=no.get_active_material(0)
		if not mt and ms and ms.get_surface_count(): mt=ms.surface_get_material(0)
		if mt is ShaderMaterial and mt.shader: k=mt.shader.resource_path.get_file().get_basename()
		if G.player.corpo.is_ancestor_of(no): k="CORPO_"+k
		g.get_or_add(k,[]).append(no)
	var b:Vector2=await mede(24); var o:=[]
	for k in g:
		for no in g[k]: no.layers=0
		var v:Vector2=await mede(10); o.append([b.x-v.x,b.y-v.y,k,g[k].size()])
		for no in g[k]: no.layers=1
	var b2:Vector2=await mede(24); o.sort_custom(func(x,y): return x[0]>y[0]); var tx:=""; for x in o.slice(0,14): tx+="%s(%d) %.1f/%.1f  "%[x[2],x[3],x[0],x[1]]
	print("PESO %s placa %.1f..%.1f cpu %.1f script %.1f fisica %.1f | "%[n,b.x,b2.x,b.y,Performance.get_monitor(Performance.TIME_PROCESS)*1000.,Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)*1000.],tx)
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

func vibra(n:String,sec:float): # tremida que foto não mostra: vaivém de um quadro para o outro (o ponto volta em vez de seguir). mm de vaivém médio/pior e % de quadros que voltam
	var p:Player=G.player; var c:Corpo=p.corpo; var t0:=Time.get_ticks_usec(); var L:={}; var q:=0; var ks:={}
	while Time.get_ticks_usec()-t0<sec*1e6:
		await RenderingServer.frame_post_draw; q+=1; var ref:=(p.cam.global_transform if not p.third else Transform3D(Basis(Vector3.UP,p.byaw),p.corpo.global_position)).affine_inverse(); var A:=c.arma.global_transform.orthonormalized().affine_inverse() if c.arma else ref
		var V:={"arma":ref*(c.arma.global_transform*Vector3(0,0,-.3)) if c.arma else Vector3.ZERO,"cabeca":ref*c.mundo("head").origin,"ombro_l":ref*c.mundo("upperarm_l").origin,"ombro_r":ref*c.mundo("upperarm_r").origin,"_om":Vector3((c.tronco_b().affine_inverse()*c.mundo("upperarm_r").origin).y,(c.tronco_b().affine_inverse()*c.mundo("upperarm_l").origin).y,rad_to_deg((c.mundo("spine_03").basis.orthonormalized().inverse()*c.mundo("head").basis.orthonormalized()).get_rotation_quaternion().angle_to((c.rest.spine_03.basis.orthonormalized().inverse()*c.rest.head.basis.orthonormalized()).get_rotation_quaternion()))),"p.desliza":Vector3(c.desliza,0,0),"p.empurra":Vector3(c.empurra,0,0),"p.puxa":Vector3(c.puxa,0,0)}
		for s in ["l","r"]: V["mao_"+s]=A*c.mundo("hand_"+s).origin; V["punho_"+s]=A*(c.mundo("hand_"+s)*Vector3(0,.08,0)); V["dedo_"+s]=A*c.mundo("middle_03_"+s).origin; V["polegar_"+s]=A*c.mundo("thumb_03_"+s).origin; V["cotov_"+s]=ref*c.mundo("lowerarm_"+s).origin; V["giro_"+s]=Vector3(c.giro_c[s]*.1,0,0)
		for k in V: if not L.has(k): L[k]=[]
		for k in V: L[k].append(V[k])
	var R:=[]; var ov_:Array=L["_om"]; L.erase("_om"); var mn:Vector3=ov_[0]; var mx_:Vector3=ov_[0]
	for v in ov_: mn=mn.min(v); mx_=mx_.max(v)
	print("VIBRA    ombro no tronco: direito %.1f..%.1f cm, esquerdo %.1f..%.1f cm | cabeça contra o peito %.0f..%.0f°"%[mn.x*100.,mx_.x*100.,mn.y*100.,mx_.y*100.,mn.z,mx_.z])
	for k in L:
		var so:=0.; var mx:=0.; var vo:=0
		for i in range(2,L[k].size()): var a:Vector3=L[k][i-1]-L[k][i-2]; var b:Vector3=L[k][i]-L[k][i-1]; if a.dot(b)<0.: var e:=minf(a.length(),b.length()); so+=e; mx=maxf(mx,e); vo+=int(e>.0004)
		so/=maxf(L[k].size()-2,1); if mx>.0004: R.append("%s %.2f/%.1f %d%%"%[k,so*1000.,mx*1000.,int(100.*vo/maxf(L[k].size()-2,1))])
	print("VIBRA %s (%d q) "%[n,q],"liso" if R.is_empty() else " | ".join(R))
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

func fluidez(n:String,sec:float): # vigia cada osso quadro a quadro: tranco = mudança brusca da velocidade de giro (corte de animação) e salto do quadril no mundo
	var p:Player=G.player; var c:Corpo=p.corpo; var B:=c.banco.ossos; var t0:=Time.get_ticks_usec(); var qa:={}; var wa:={}; var ha:=Vector3.ZERO; var va:=Vector3.ZERO; var tq:=0.; var P:=[]; var H:=[0.,0.,""]; var hs0:=[]; var k:=0; var tru:=0.
	while Time.get_ticks_usec()-t0<sec*1e6:
		await get_tree().process_frame; var tn:=(Time.get_ticks_usec()-t0)/1e6; var dt:=get_process_delta_time(); if dt<.004: continue
		k+=1; hs0.append(p.hs); var pior:=0.; var pb:=""
		for b in B:
			var q:=c.sk.get_bone_pose_rotation(c.ix[b]); if b=="pelvis": q=Quaternion(Vector3.UP,p.byaw)*q
			if qa.has(b):
				var d:=(q*(qa[b] as Quaternion).inverse()).normalized(); if d.w<0.: d=-d
				var w:=d.get_axis()*d.get_angle()/dt if d.w<.999999 else Vector3.ZERO
				if wa.has(b) and k>4: var tr:=rad_to_deg((w-(wa[b] as Vector3)).length()*minf(dt,.034)); if tr>pior: pior=tr; pb=b
				wa[b]=w
			qa[b]=q
		if k>4: P.append([pior,tn,pb,p.mv.modo+"/"+c.mov_n])
		var h:=c.mundo("pelvis").origin; var v:=(h-ha)/dt; if k>4 and (v-va).length()*minf(dt,.034)>H[0]: H=[(v-va).length()*minf(dt,.034),tn,p.mv.modo+"/"+c.mov_n]
		ha=h; va=v
	var ord:=P.map(func(x): return x[0]); ord.sort(); P.sort_custom(func(a,b): return a[0]>b[0]); var tx:=""; for x in P.slice(0,4): tx+=" %.0f°@%.2fs %s[%s]"%[x[0],x[1],x[2],x[3]]
	print("FLUIDEZ %s: tranco mediano %.1f° p95 %.1f° piores%s | quadril %.0f mm@%.2fs %s | vel %.1f..%.1f | %d quadros"%[n,ord[ord.size()/2],ord[int(ord.size()*.95)],tx,H[0]*1000.,H[1],H[2],hs0.min(),hs0.max(),k])
func achaescada(): # procura parede lisa com laje em cima e chão livre embaixo; grava w/escadas.json
	var p:Player=G.player; var R:=[]; await get_tree().physics_frame; await get_tree().physics_frame; var conta:={}
	for x in m.w.W.props:
		var n:String=x[0]; if not (n in ["cont_a","cont_b","cont_c","c_alojamento","c_esquina","c_armazem","c_garagem","c_fabrica","c_serraria","c_galpao","c_posto","c_tijolo","caminhao","onibus","c_hangar"]): continue
		if conta.get(n,0)>=(10 if n.begins_with("cont") else 6): continue
		var d:Array=m.w.meta[n].d; var o:=Vector3(x[1],x[2],x[3]); var B:=Basis(Vector3.UP,float(x[4])); var ach:=[]
		for s in 4:
			var nd:Vector3=B*[Vector3(0,0,1),Vector3(0,0,-1),Vector3(1,0,0),Vector3(-1,0,0)][s]; var tg:Vector3=nd.cross(Vector3.UP); var comp:float=d[0] if s<2 else d[2]; var fora:float=(d[2] if s<2 else d[0])*.5+1.2
			for k in [-.36,-.2,0.,.2,.36]:
				var q:Vector3=o+nd*fora+tg*(comp*k); var g:=p.ray(q+Vector3.UP*2.,Vector3.DOWN,4.,1); if g.is_empty() or g.normal.y<.94: continue
				var y0:float=g.position.y; var h1:=p.ray(Vector3(q.x,y0+1.,q.z),-nd,fora+.5,1); if h1.is_empty() or h1.normal.dot(nd)<.97: continue
				var face:Vector3=h1.position; var topo_:=p.ray(Vector3(face.x,y0+14.,face.z)-nd*.55,Vector3.DOWN,13.,1); if topo_.is_empty() or topo_.normal.y<.96: continue
				var H:float=topo_.position.y-y0; if H<2.2 or H>9.: continue
				var bom:=true; for dy in range(1,int(H/.4)): # parede sem buraco nem beiral
					for l in [-.2,.2]:
						var hh:=p.ray(Vector3(face.x,y0+dy*.4,face.z)+nd*.9+tg*l,-nd,1.05,1); if hh.is_empty() or absf((hh.position-face).dot(nd))>.10: bom=false
				if not bom: continue
				var tp1:=p.ray(Vector3(face.x,y0+14.,face.z)-nd*1.1,Vector3.DOWN,13.,1); if tp1.is_empty() or absf(tp1.position.y-topo_.position.y)>.12: continue
				if not p.livre_em(topo_.position-nd*.1+Vector3.UP*.05,1.7): continue
				var pe_:Vector3=face+nd*.17; var gp:=p.ray(Vector3(pe_.x,y0+1.,pe_.z)+nd*.3,Vector3.DOWN,1.6,1); if gp.is_empty() or not p.livre_em(gp.position+nd*.55+Vector3.UP*.05,1.7): continue
				ach.append([pe_.x,gp.position.y,pe_.z,atan2(nd.x,nd.z),topo_.position.y-gp.position.y,n])
		if ach: conta[n]=conta.get(n,0)+1; var e:Array=ach[(int(absf(o.x))+int(absf(o.z)))%ach.size()]; R.append(e); print("ESCADA %s %s h %.2f"%[n,Vector3(e[0],e[1],e[2]).snapped(Vector3.ONE*.1),e[4]])
	var f:=FileAccess.open("res://w/escadas.json",FileAccess.WRITE); f.store_string(JSON.stringify(R)); f.close(); print("ESCADAS ",R.size()," ",conta)
func acha(no:Node,nomes:PackedStringArray,o:Array):
	if no is GeometryInstance3D and no.visible:
		var mt:Material=no.material_override
		if mt==null and no is MultiMeshInstance3D and no.multimesh and no.multimesh.mesh and no.multimesh.mesh.get_surface_count(): mt=no.multimesh.mesh.surface_get_material(0)
		if mt==null and no is MeshInstance3D and no.mesh and no.mesh.get_surface_count(): mt=no.mesh.surface_get_material(0)
		if mt is ShaderMaterial and mt.shader and mt.shader.resource_path.get_file().get_basename() in nomes: o.append(no)
	for c in no.get_children(): acha(c,nomes,o)
func par(lista:String): # liga e desliga famílias alternando 6 vezes: diferença confiável abaixo de 0,1 ms
	var o:=[]; if lista=="mundo": acha_t(m.w,o)
	if lista=="corpo": acha_t(G.player.corpo,o)
	acha(get_tree().root,lista.replace("-","_").split("+"),o); var a:=0.; var b:=0.
	for i in 5:
		for e in o: e.visible=false
		b+=(await mede(9)).x/5.
		for e in o: e.visible=true
		a+=(await mede(9)).x/5.
	print("PAR %s (%d) custa %.2f ms de %.1f"%[lista,o.size(),a-b,a])
func acha_t(no:Node,o:Array):
	if no is GeometryInstance3D and no.visible: o.append(no)
	for c in no.get_children(): acha_t(c,o)
func ocl(q:int): # de dentro e de perto das casas: a imagem com e sem o descarte do que está escondido tem de ser igual
	var vt:float=G.cfg.vento; G.cfg.vento=0.; G.cfg.grao=0.; m.fauna.ligado=false; G.player.set_physics_process(false); G.player.corpo.visible=false; for e in get_tree().root.find_children("*","MultiMeshInstance3D",true,false): if e.material_override is ShaderMaterial and e.material_override.shader.resource_path.contains("/ar_"): e.visible=false
	var cam:=Camera3D.new(); add_child(cam); cam.fov=80.; cam.near=.05; cam.far=4300.; var L:=[]; for p in G.world.W.props: if String(p[0]).begins_with("c_"): L.append(p)
	var r:=RandomNumberGenerator.new(); r.seed=77; var ruins:=0; var val:=0
	for i in q:
		var p:Array=L[r.randi()%L.size()]; var pos:=Vector3(p[1]+r.randf_range(-7,7),0,p[3]+r.randf_range(-7,7)); pos.y=G.world.floor_y(Vector3(pos.x,p[2]+1.,pos.z))+1.6
		if not cabe(pos): continue
		val+=1; cam.global_position=pos; cam.rotation=Vector3(r.randf_range(-.15,.25),r.randf()*TAU,0); cam.make_current(); G.world.set_lod(G.arv)
		G.vp.use_occlusion_culling=true; for f in 14: await get_tree().process_frame
		var I:=[]
		for k in 3:
			G.vp.use_occlusion_culling=k==1
			for f in 4: await get_tree().process_frame
			await RenderingServer.frame_post_draw; var im:Image=G.vp.get_texture().get_image(); im.convert(Image.FORMAT_RGB8); I.append(im)
		var a:=diz(I[0],I[1]); var b:=diz(I[0],I[2])
		if a>b+6.: ruins+=1; print("OCL %d %s em %s dif %.1f (ruído %.1f)"%[i,p[0],pos,a,b]); I[0].save_png("../shots/ocl_%d_a.png"%i); I[1].save_png("../shots/ocl_%d_b.png"%i)
	print("OCL ",val," lugares, ",ruins," com diferença")
func diz(a:Image,b:Image)->float: # maior diferença em quadradinhos de 16 pontos
	var x:=a.duplicate() as Image; var y:=b.duplicate() as Image; x.resize(100,56,Image.INTERPOLATE_TRILINEAR); y.resize(100,56,Image.INTERPOLATE_TRILINEAR); var d:=0.
	var u:=x.get_data(); var v:=y.get_data()
	for i in u.size(): d=maxf(d,absf(u[i]-v[i]))
	return d
func cabe(p:Vector3)->bool: # só onde o jogador cabe de verdade: longe de parede e nunca do lado de dentro de um bloco
	var e:PhysicsDirectSpaceState3D=m.w.get_world_3d().direct_space_state; var q:=PhysicsShapeQueryParameters3D.new(); var c:=CapsuleShape3D.new(); c.radius=.3; c.height=1.6; q.shape=c; q.transform.origin=p-Vector3(0,.55,0); q.collision_mask=1
	if e.intersect_shape(q,1).size(): return false
	for i in 14:
		var d:=Vector3.UP if i==0 else Vector3(cos(i*TAU/13.),.05,sin(i*TAU/13.)); var r:=PhysicsRayQueryParameters3D.create(p,p+d*60.,1); r.hit_back_faces=true; var a:=e.intersect_ray(r); r.hit_back_faces=false; var b:=e.intersect_ray(r)
		if a and (b.is_empty() or (b.position as Vector3).distance_to(a.position)>.01): return false
	return true

var cam_f:Camera3D
func camera_(a): # cam direita altura frente alvo_dir alvo_alt alvo_frente fov: câmera de foto presa ao chão do jogador
	var p:Player=G.player; var B:=Basis(Vector3.UP,p.yaw); var o:=p.global_position
	if cam_f==null: cam_f=Camera3D.new(); cam_f.far=4300.; cam_f.near=.05; cam_f.physics_interpolation_mode=Node.PHYSICS_INTERPOLATION_MODE_OFF; p.cam.get_parent().add_child(cam_f)
	cam_f.top_level=true; cam_f.cull_mask=p.cam.cull_mask; cam_f.environment=p.cam.environment; cam_f.attributes=p.cam.attributes; cam_f.fov=float(a[7])
	cam_f.global_position=o+B*Vector3(float(a[1]),float(a[2]),-float(a[3])); cam_f.look_at(o+B*Vector3(float(a[4]),float(a[5]),-float(a[6]))); cam_f.make_current()
	for c_ in p.cam.get_children():
		if c_ is MeshInstance3D: c_.reparent(cam_f,false)

func prende(d:float):
	var p:Player=G.player; var mo:Monstro=G.bando.todos[0]; var q:=p.global_position+Vector3(-sin(p.yaw),0,-cos(p.yaw))*d; q.y=G.world.floor_y(Vector3(q.x,G.world.h(q.x,q.z),q.z))
	get_tree().process_frame.connect(func(): if is_instance_valid(mo): mo.p=q)
