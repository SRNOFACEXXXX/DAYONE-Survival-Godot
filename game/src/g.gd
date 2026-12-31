extends Node
# Estado global: argumentos, materiais, luz/clima.
var args:={}
var tx:={}; var mats:={}; var sh:={}; var meshes:={}
var lt:Texture2D; var lm:Texture2D; var hm:Texture2D; var ct:Texture2D; var gm:Texture2D; var nm:Texture2D
var world:World; var player:Player; var hud:HUD
const CFG0:={"pers":"sobrevivente","pdet":0,"elenco":1,"sens":0.22,"vol":0.8,"vamb":0.8,"vpas":0.8,"varm":0.8,"escala":1.0,"fov":80.0,"tela":true,"vsync":true,"fps":0,"mfps":false,"qual":2,"auto":true,"aa":1,"nit":0.0,"arvores":40.0,"capim":45.0,"capd":1.0,"dist":1.0,"det":1.0,"part":1.0,
"luz":0,"hora_para":false,"nevoa":1.0,"vento":1.0,"bri":1.0,"cont":1.0,"sat":1.0,"temp":0.0,"vin":0.0,"grao":0.0}
var cfg:=CFG0.duplicate()
var bando:Bando; var cria:Cria; var adm:={"mochila":false,"monstros":true,"vida":false,"mun":false,"folego":false,"vel":20.}
const AA:=["off","fxaa","msaa2","msaa2+fxaa","msaa4+fxaa"]; const LIM:=[0,30,60,75,120,144]
const QUAL:=[{"escala":.7,"aa":1,"arvores":20.,"capim":25.,"capd":.8,"dist":.7,"det":.7,"part":.35,"auto":true},{"escala":.85,"aa":1,"arvores":30.,"capim":35.,"capd":1.,"dist":.85,"det":.85,"part":.7,"auto":true},{"escala":1.,"aa":1,"arvores":40.,"capim":45.,"capd":1.,"dist":1.,"det":1.,"part":1.,"auto":true},{"escala":1.,"aa":4,"arvores":60.,"capim":45.,"capd":1.35,"dist":1.4,"det":1.8,"part":1.6,"auto":false}]
func qualidade(i:int):
	for k in QUAL[i]: cfg[k]=QUAL[i][k]
	cfg.qual=i; dyn=mini(dyn,2); dt_t=0.
	for k in QUAL[i]: aplica(k)
# presets: sol, céu, chão, névoa(rgb,dens), névoa no sol, exposição, molhado, noite, vento
const P:={
"muralha":[Vector3(.30,.40,.58),Vector3(.10,.15,.235),Vector3(.036,.05,.07),Color(.060,.085,.125,.0062),Vector3(.13,.17,.25),2.2,.35,1.,.7,Vector4(.0060,.16,7,0)],
"dia":[Vector3(3.55,3.02,2.40),Vector3(.66,.78,.97),Vector3(.33,.31,.25),Color(.61,.685,.79,.0054),Vector3(1.42,1.33,1.18),.54,.0,.0,.8,Vector4(.0014,.10,7,0)],
"manha":[Vector3(2.7,2.25,1.75),Vector3(.60,.72,.92),Vector3(.27,.27,.26),Color(.66,.70,.78,.0070),Vector3(1.50,1.28,1.02),.74,.08,.03,.4,Vector4(.0065,.22,6,0)],
"tarde":[Vector3(3.8,2.5,1.4),Vector3(.50,.57,.74),Vector3(.33,.26,.19),Color(.63,.60,.62,.0042),Vector3(1.55,1.05,.62),.62,.0,.05,.7,Vector4(.0020,.10,7,0)],
"chuva":[Vector3(.35,.42,.5),Vector3(.44,.56,.72),Vector3(.18,.21,.23),Color(.34,.45,.58,.0085),Vector3(.40,.50,.62),.98,1.,.35,1.6,Vector4(.0030,1.,10,0)],
"noite":[Vector3(.10,.15,.24),Vector3(.055,.085,.14),Vector3(.02,.028,.04),Color(.028,.045,.075,.006),Vector3(.05,.075,.12),2.0,.15,1.,.7,Vector4(.0040,.18,6,0)]}
var env_now:=[]
var marks:Array=[]; var items:Array=[]; var horde:Horde; var fx:FX; var tm:=0.; var night:=0.
const ITEMS:={ # nome, modelo, escala, descrição
"m762r":["Cartuchos 7,62×54","ammo_box",.6,"para o Mosin"],"m762":["Munição 7,62×39","ammo_box",1.,"para a AK"],"m357":["Cartuchos .357","ammo_box",.5,"para o revólver"],
"lata":["Comida enlatada","cans",1.,"tecla 4"],"racao":["Ração militar","food_a",1.,"tecla 4"],"agua":["Cantil de água","i_cantil",.1,"tecla 5","water",1.],"faixa":["Atadura","i_atadura",.1,"tecla 6, estanca sangue","tape",1.4],"kit":["Kit médico","i_ifak",.1,"tecla 7","medbox",1.],
"pano":["Pano limpo","i_pano",.1,"estanca sangue","tape",1.],"comprimido":["Analgésico","i_comprimido",.1,"recupera vida","tape",1.],"lanterna":["Lanterna","i_lanterna",.1,"tecla F","tape",1.],"faca":["Faca","i_faca",.1,"","crowbar",.5],"machadinha":["Machadinha","i_machadinha",.06,"","crowbar",.7],"corda":["Corda","i_corda",.1,"","tape",1.],"fita":["Fita adesiva","tape",1.,""],"isqueiro":["Isqueiro","i_isqueiro",.1,"","tape",1.],"fosforo":["Fósforos","i_fosforo",.1,"","tape",1.],"bussola":["Bússola","i_bussola",.1,"","tape",1.],
"gasolina":["Galão de gasolina","jerrycan",1.,"para o barco"],"bateria":["Bateria marítima","utility_box",.45,"para o barco"],"ferram":["Vela de ignição e chaves","crate_b",.35,"para o barco"]}
func modelo(k:String)->Array: # malha e escala do item; sem o modelo na cópia, usa o substituto livre
	var it:Array=ITEMS[k]; var a:=it.size()<6 or ResourceLoader.exists("res://a/props/%s.glb"%it[1]); var n:String=it[1] if a else it[4]; return [prop_mesh(n,world.meta.get(n,{})),float(it[2] if a else it[5])]
var sn:={}
func snd(n:String)->AudioStream:
	if not sn.has(n):
		var c:="res://a/som/%s.wav"%n; if not ResourceLoader.exists(c): c="res://a/audio/%s.wav"%n
		if not ResourceLoader.exists(c): sn[n]=null; push_warning("som "+n); return null
		sn[n]=load(c)
		if n.ends_with("_loop"): var s:AudioStreamWAV=sn[n]; s.loop_mode=AudioStreamWAV.LOOP_FORWARD; s.loop_end=int(s.get_length()*s.mix_rate)
	return sn[n]
func fl_off(): RenderingServer.global_shader_parameter_set("g_fl_pos",Vector4.ZERO); RenderingServer.global_shader_parameter_set("g_mz",Vector4.ZERO)
func noise(p:Vector3,r:float,src=null):
	if horde: horde.noise(p,r,src)
	if bando and src==null: bando.som(p,r)
func skin(root:Node3D,alt:=""):
	for m in root.find_children("*","MeshInstance3D",true,false):
		for i in m.mesh.get_surface_count():
			var q:String=m.mesh.surface_get_material(i).resource_name if m.mesh.surface_get_material(i) else "civil_0"
			if alt!="": q=alt+q.substr(q.rfind("_"))
			m.set_surface_override_material(i,mat(q,"prop"))
var bmat:ShaderMaterial
func blob(o:Node3D)->MeshInstance3D:
	if not bmat: bmat=ShaderMaterial.new(); bmat.shader=shader("blob"); bmat.render_priority=5
	var e:=MeshInstance3D.new(); var p:=PlaneMesh.new(); p.size=Vector2(1.5,1.5); e.mesh=p; e.material_override=bmat; e.position.y=.05; e.cast_shadow=0; o.add_child(e); return e
func _ready():
	process_mode=PROCESS_MODE_ALWAYS
	for a in OS.get_cmdline_user_args(): var k:=a.split("=",true,1); args[k[0]]=k[1] if k.size()>1 else "1"
	var f:=ConfigFile.new()
	if f.load("user://cfg.ini")==OK:
		for k in cfg: cfg[k]=f.get_value("c",k,cfg[k])
		if int(f.get_value("c","pv",0))<28: cfg.pers=CFG0.pers # 2.8: a Sobrevivente entra uma vez como principal para quem já tinha configuração; depois vale a escolha do menu
		if int(f.get_value("c","pv",0))<29 and ResourceLoader.exists("res://a/char/homem.glb"): cfg.pers="homem" # o homem entra selecionado uma vez, para testar; o menu troca
	if args.has("pers"): cfg.pers=String(args.pers)
	if args.has("neutro"): for k in ["nevoa","vento","bri","cont","sat","temp","vin","grao","nit"]: cfg[k]=CFG0[k] # testes de luz com os ajustes de fábrica
	canais(); monta_tela(); dyn=2 if cfg.auto else 0; rgpu=0.; apply_cfg()
const CANAL:={"vamb":"Ambiente","vpas":"Corpo","varm":"Armas"}
func canais(): # um canal por tipo de som, com limitador no fim para o tiro não estourar
	for k in CANAL: var i:=AudioServer.bus_count; AudioServer.add_bus(i); AudioServer.set_bus_name(i,CANAL[k]); AudioServer.set_bus_send(i,"Master")
	var l:=AudioEffectHardLimiter.new(); l.ceiling_db=-1.; AudioServer.add_bus_effect(0,l)
func canal(n:String)->StringName: return &"Corpo" if n.begins_with("passo") or n.begins_with("resp") or n in ["queda","pulo","coracao"] else (&"Armas" if n.begins_with("tiro") or n.begins_with("impacto") or n.begins_with("capsula") or n.begins_with("recarga") or n in ["ferrolho","seco","saca"] else (&"Ambiente" if n.ends_with("_loop") or n.begins_with("corvo") or n.begins_with("bicho") or n=="revoada" else &"Master"))
func save_cfg():
	var f:=ConfigFile.new()
	for k in cfg: f.set_value("c",k,cfg[k])
	f.set_value("c","pv",29)
	f.save("user://cfg_teste.ini" if args.has("auto") else "user://cfg.ini") # os testes não mexem na configuração do jogador
func apply_cfg():
	for k in ["vol","vamb","vpas","varm","vsync","tela","fps","aa","escala","nit"]: aplica(k)
func aplica(k:String): # muda só o que a opção pede, na hora
	match k:
		"pdet": if player and player.corpo: player.muda_corpo()
		"pers": if player and player.corpo and player.corpo.quem!=cfg.pers: player.muda_corpo()
		"vol": AudioServer.set_bus_volume_db(0,linear_to_db(maxf(cfg.vol,.0001)))
		"vamb","vpas","varm": AudioServer.set_bus_volume_db(AudioServer.get_bus_index(CANAL[k]),linear_to_db(maxf(cfg[k]/.8,.0001)))
		"vsync": if not args.has("bench") and not args.has("semvsync"): DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ADAPTIVE if cfg.vsync else DisplayServer.VSYNC_DISABLED)
		"tela": if not args.has("janela"): DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if cfg.tela else DisplayServer.WINDOW_MODE_WINDOWED)
		"fps": Engine.max_fps=LIM[clampi(int(cfg.fps),0,LIM.size()-1)]
		"aa": suaviza(str(args.get("aa",AA[clampi(int(cfg.aa),0,AA.size()-1)])))
		"escala": escala(float(args.get("escala",cfg.escala))*DYN[dyn])
		"auto":
			if not cfg.auto: dyn=0; arv=cfg.arvores
			escala(cfg.escala*DYN[dyn])
		"nit": (suave.material as ShaderMaterial).set_shader_parameter("nit",float(cfg.nit)*1.6)
		"arvores": arv=cfg.arvores
		"dist","det": if world: world.alcance()
	if world and world.lod_mats.size() and k in ["auto","arvores","capim","capd"]: world.set_lod(arv)
var vps:Array[SubViewport]=[]; var suave:TextureRect; var vp:SubViewport; var vcam:Camera3D; var res:=1. # o mundo 3D é desenhado em vp (menor que a tela) por uma câmera-espelho; a janela só amplia, alisa e põe a interface
func monta_tela():
	if vp: return
	for k in DYN.size(): # um quadro pronto por degrau de resolução: trocar de degrau não aloca nada, não dá tranco
		var v:=SubViewport.new(); v.own_world_3d=false; v.use_occlusion_culling=not args.has("semocl"); v.render_target_update_mode=SubViewport.UPDATE_DISABLED; v.render_target_clear_mode=SubViewport.CLEAR_MODE_NEVER; v.positional_shadow_atlas_size=0; add_child(v)
		var c:=Camera3D.new(); c.physics_interpolation_mode=Node.PHYSICS_INTERPOLATION_MODE_OFF; v.add_child(c); c.make_current(); RenderingServer.viewport_set_measure_render_time(v.get_viewport_rid(),true); vps.append(v)
	vp=vps[2]; vcam=vp.get_child(0)
	var cl:=CanvasLayer.new(); cl.layer=-10; suave=TextureRect.new(); suave.texture=vp.get_texture(); suave.set_anchors_preset(Control.PRESET_FULL_RECT); suave.expand_mode=TextureRect.EXPAND_IGNORE_SIZE; suave.mouse_filter=Control.MOUSE_FILTER_IGNORE; suave.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR
	var m:=ShaderMaterial.new(); m.shader=load("res://s/suave.gdshader"); suave.material=m; cl.add_child(suave); add_child(cl); get_tree().root.disable_3d=true
	RenderingServer.viewport_set_measure_render_time(get_tree().root.get_viewport_rid(),true); RenderingServer.frame_pre_draw.connect(espelha); get_window().size_changed.connect(func(): dims(); escala(res))
func espelha(): # copia a câmera do jogo no último instante antes do desenho
	var c:=get_viewport().get_camera_3d()
	if not c: return
	vcam.global_transform=c.get_camera_transform(); vcam.fov=c.fov; vcam.near=c.near; vcam.far=c.far; vcam.keep_aspect=c.keep_aspect; vcam.cull_mask=c.cull_mask; vcam.force_update_transform(); RenderingServer.camera_set_transform(vcam.get_camera_rid(),vcam.global_transform) # sem isto a imagem saía com a câmera do quadro anterior: o corpo pulava para a frente dela
func dims():
	for i in vps.size():
		var t:=Vector2(get_window().size)*clampf(base*DYN[i],.3,1.); var n:=Vector2i(maxi(int(t.x),64),maxi(int(t.y),36))
		if vps[i].size!=n: vps[i].size=n
var base:=1.; var dim_ok:=false
func escala(k:float):
	var b0:float=k/DYN[dyn]
	if absf(b0-base)>.001 or not dim_ok: base=b0; dim_ok=true; dims()
	res=clampf(k,.3,1.); var v:=vps[dyn]
	if v!=vp or v.render_target_update_mode!=SubViewport.UPDATE_ALWAYS: vp.render_target_update_mode=SubViewport.UPDATE_DISABLED; vp=v; vcam=v.get_child(0); v.render_target_update_mode=SubViewport.UPDATE_ALWAYS; suave.texture=v.get_texture(); espelha()
func gpu()->float: return RenderingServer.viewport_get_measured_render_time_gpu(vp.get_viewport_rid())+RenderingServer.viewport_get_measured_render_time_gpu(get_tree().root.get_viewport_rid())
func suaviza(t:String): # serrilhado: fxaa = no passe que amplia; msaa2 = amostras por triângulo; off
	for v in vps: v.msaa_3d=Viewport.MSAA_4X if "msaa4" in t else (Viewport.MSAA_2X if "msaa2" in t else Viewport.MSAA_DISABLED)
	(suave.material as ShaderMaterial).set_shader_parameter("liga",1. if "fxaa" in t else 0.)
const DYN:=[1.,.93,.86,.79,.72,.65,.58] # degraus de resolução interna: baixa quando a placa não fecha 60 FPS, volta quando sobra
var dyn:=0; var rgpu:=0.; var dt_t:=0.; var arv:=40.
func _process(dt:float):
	if args.has("escala"): return
	rgpu=lerpf(rgpu,gpu(),.12); dt_t+=dt
	if not cfg.auto: return
	if world and world.lod_mats.size(): # mata fechada: árvore inteira só mais perto quando a placa não dá conta
		var lp:=arv
		if rgpu>14.3: arv=maxf(arv-9.*dt,minf(20.,cfg.arvores))
		elif rgpu<12.6 and dyn<=1: arv=minf(arv+1.5*dt,cfg.arvores)
		if arv!=lp: world.set_lod(arv)
	var n:=dyn
	if rgpu>15.2 and dt_t>.35 and (arv<25. or rgpu>18.) and cfg.escala*DYN[dyn]>.6: n=mini(dyn+(2 if rgpu>17. else 1),DYN.size()-1) # cada troca custa um tranco: desce de uma vez
	elif rgpu<11.3 and dt_t>9.: n=maxi(dyn-1,0)
	if n!=dyn: dyn=n; dt_t=0.; escala(cfg.escala*DYN[dyn])
var env_s:=[]; var gr_s:=Vector4(1,1,0,0); var ceu_s:=Vector3.ONE
var qua:=0.; var mata:=0.; var nivel:=0.; var niv_i:=0; var niv_a:=PackedFloat32Array(); var bv:Array[SubViewport]=[]; var bm:Array[ShaderMaterial]=[]
func local_ar(dt:float): # o ar do lugar: quarentena da Base Aérea 14 (oval, uns 80 m para entrar), mata fechada e nível da baixada em volta
	if not world or not is_instance_valid(player): qua=0.; mata=0.; nivel=3. if niv_a.is_empty() else nivel; return
	var p:=player.global_position; var d:=Vector2((p.x+340.)/215.,(p.z+470.)/115.).length(); qua=lerpf(qua,smoothstep(1.55,.85,d),1.-exp(-dt*.8)); mata=lerpf(mata,smoothstep(1.25,2.3,adapt),1.-exp(-dt*.7))
	if niv_a.is_empty():
		for i in 12: niv_a.append(world.h(p.x+cos(i*TAU/12.)*(25.+i%3*22.),p.z+sin(i*TAU/12.)*(25.+i%3*22.)))
		nivel=niv()
	niv_i=(niv_i+1)%12; var r:=25.+niv_i%3*22.; niv_a[niv_i]=world.h(p.x+cos(niv_i*TAU/12.)*r,p.z+sin(niv_i*TAU/12.)*r); nivel=lerpf(nivel,niv(),1. if absf(nivel-p.y)>60. else 1.-exp(-dt*.6))
func niv()->float: var a:=niv_a.duplicate(); a.sort(); return maxf(a[2],0.) # terceiro ponto mais baixo: um buraco sozinho não puxa a bruma
func monta_brilho(): # brilho em volta de fonte forte: duas telinhas de 200x112, custo quase nulo
	for i in 2:
		var v:=SubViewport.new(); v.size=Vector2i(200,112); v.disable_3d=true; v.render_target_update_mode=SubViewport.UPDATE_ALWAYS; add_child(v)
		var r:=ColorRect.new(); r.size=Vector2(200,112); var m:=ShaderMaterial.new(); m.shader=load("res://s/brilho.gdshader"); m.set_shader_parameter("passo",i); r.material=m; v.add_child(r); bv.append(v); bm.append(m)
	bm[1].set_shader_parameter("src",bv[0].get_texture()); var s:ShaderMaterial=suave.material; s.set_shader_parameter("b1",bv[0].get_texture()); s.set_shader_parameter("b2",bv[1].get_texture())
func brilho(): # Baixa desliga; Média só o brilho; Alta e Ultra com fachos de sol
	if bv.is_empty(): monta_brilho()
	var on:bool=cfg.det>.75; var m:ShaderMaterial=suave.material
	for v in bv: v.render_target_update_mode=SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED
	if not on: m.set_shader_parameter("br",Vector2.ZERO); return
	bm[0].set_shader_parameter("src",vp.get_texture()); var n:=smoothstep(.3,.9,night); bm[0].set_shader_parameter("corte",lerpf(.80,.52,n)); m.set_shader_parameter("br",Vector2(lerpf(.10,.42,n),lerpf(.22,.40,n)))
	var fo:=0.; var uv:=Vector2(.5,.5); var asp:=float(vp.size.x)/vp.size.y
	if cfg.det>=1. and env_now.size()>9:
		var dl:Vector3=vcam.global_basis.inverse()*Vector3(-.78,.455,.43).normalized()
		if dl.z<-.05: var t:=tan(deg_to_rad(vcam.fov)*.5); uv=Vector2(.5+.5*dl.x/(-dl.z*t*asp),.5-.5*dl.y/(-dl.z*t)); fo=smoothstep(1.5,.6,(uv-Vector2(.5,.5)).length())*(1.-float(env_now[9].y))*(1.-n)*1.6
	bm[1].set_shader_parameter("sol",Vector3(uv.x,uv.y,fo)); bm[1].set_shader_parameter("asp",asp)
func clima(base:Array,dt:float): # luz escolhida no menu + ajustes do jogador, com passagem suave
	var l:Dictionary=Luz.L[clampi(int(cfg.luz),0,Luz.L.size()-1)]; var a:Array=l.get("e",base); var k:=1.-exp(-5.*dt)
	env_s=mix_env(env_s,a,k) if env_s.size() else a.duplicate()
	gr_s=gr_s.lerp(l.g,k); ceu_s=ceu_s.lerp(l.ceu,k); var e:=env_s.duplicate(); var n:Color=e[3]; n.a*=float(cfg.nevoa); e[3]=n; e[8]*=float(cfg.vento)
	local_ar(dt); var es:=pow(maxf(adapt,1.),-.62) # na mata o olho abre, mas a névoa de lá também é escura: não vira leite
	var dia:=1.-float(e[7]); var q:=qua; var fc:=Vector3(n.r,n.g,n.b)*lerpf(1.,es,mata); var lz:=(fc.x*.3+fc.y*.6+fc.z*.1); fc=fc.lerp(Vector3(lz*1.03,lz*1.02,lz*.86),.55*q).lerp(Vector3(fc.x*.90,fc.y,fc.z*.96),mata*.6) # ar da quarentena: amarelo-acinzentado, parado
	e[3]=Color(fc.x,fc.y,fc.z,n.a*(1.+.30*q+.35*mata)); e[4]=(e[4] as Vector3)*lerpf(1.,es,mata)*Vector3(1.,1.-.02*q,1.-.12*q); e[0]=(e[0] as Vector3)*Vector3(1.-.10*q,1.-.09*q,1.-.13*q); e[8]=float(e[8])*(1.-.35*q)
	var ar:Vector4=e[9]; ar.x=(ar.x*(1.+.8*mata)+.0022*q*(.5+.5*dia))*float(cfg.nevoa); ar.y=clampf(ar.y+.10*q,0.,1.); ar.w=nivel; e[9]=ar; set_env(e); night=e[7]
	RenderingServer.global_shader_parameter_set("g_ceu",ceu_s); var m:ShaderMaterial=suave.material; m.set_shader_parameter("gr",Vector4(gr_s.x*float(cfg.cont),gr_s.y*float(cfg.sat)*(1.-.14*qua),gr_s.z+float(cfg.temp),gr_s.w+float(cfg.vin))); m.set_shader_parameter("bri",cfg.bri); m.set_shader_parameter("grao",cfg.grao); m.set_shader_parameter("som",1.-.6*night); brilho()
func chuva_luz()->float: return float(Luz.L[clampi(int(cfg.luz),0,Luz.L.size()-1)].chuva)
func set_env(a:Array):
	env_now=a; var R:=RenderingServer; R.global_shader_parameter_set("g_sun",a[0]); R.global_shader_parameter_set("g_sky",a[1]); R.global_shader_parameter_set("g_gnd",a[2]); R.global_shader_parameter_set("g_fog",Vector4(a[3].r,a[3].g,a[3].b,a[3].a)); R.global_shader_parameter_set("g_fog_sun",a[4]); R.global_shader_parameter_set("g_misc",Vector4(a[5]*lerpf(adapt,1.,a[7]*.6),a[6],a[7],a[8])); R.global_shader_parameter_set("g_sun_dir",Vector3(-.78,.455,.43).normalized()); R.global_shader_parameter_set("g_ar",a[9])
func mix_env(a:Array,b:Array,t:float)->Array:
	var o:=[]
	for i in a.size(): o.append(lerp(a[i],b[i],t))
	return o
var lts:ImageTexture; # cópia 1024 da luz para os vértices: a de 4096 estourava o cache da placa
var ltimg:Image; var gimg:Image; var adapt:=1.
func eye(p:Vector3,dt:float): # adaptação do olho: lê a luz assada onde a câmera está
	if not ltimg: return
	var g:=0.; var cam:=get_viewport().get_camera_3d(); var f:=-cam.global_basis.z if cam else Vector3.ZERO; f.y=0.
	for q in [[0.,.5],[6.,.3],[16.,.2]]: # mede onde pisa e o que está olhando: rua ao sol vista da sombra não estoura
		var o:Vector3=p+f*q[0]; var c:=ltimg.get_pixel(clampi(int((o.x/World.S+.5)*ltimg.get_width()),0,ltimg.get_width()-1),clampi(int((o.z/World.S+.5)*ltimg.get_height()),0,ltimg.get_height()-1)); g+=log(maxf(c.g*c.g*1.3+c.r*c.r*2.,.02))*q[1]
	g=exp(g); var t:=clampf(pow(.5/maxf(g,.02),.5),1.,2.5); adapt=lerpf(adapt,t,1.-exp(-dt*(1.4 if t>adapt else 5.)))
func raw(p:String)->Texture2D:
	var i:=Image.new(); i.load_png_from_buffer(FileAccess.get_file_as_bytes(p));
	if p.ends_with("lm_ter.pngb"): ltimg=i
	if p.ends_with("grass.pngb"): gimg=i
	return ImageTexture.create_from_image(i)
func tex(n:String)->Texture2D:
	if not tx.has(n): var p:String="res://a/tex/%s.png"%n; tx[n]=load(p) if ResourceLoader.exists(p) else null
	return tx[n]
func shader(n:String)->Shader:
	if not sh.has(n): sh[n]=load("res://s/%s.gdshader"%n)
	return sh[n]
const SOLID:={"rubber":[Color(.13,.13,.13),.9],"trim":[Color(.15,.15,.155),.7],"lens":[Color(.86,.86,.82),.15],"tail":[Color(.5,.06,.05),.2],"plate":[Color(.8,.8,.78),.5],"tw_r":[Color(.62,.17,.12),.7],"tw_w":[Color(.8,.79,.76),.7],"dish":[Color(.78,.78,.76),.6]}
const PANO:={"vig_jaqueta":["vig_roupa","algodao",8.8,.8],"vig_calca":["vig_roupa","sarja",3.3,.9],"vig_bota":["vig_roupa","couro",3.7,.9],"vig_luva":["vig_roupa","couro",2.4,.9],"vig_colete":["vig_colete","algodao",4.,.9],"vig_bolsa":["vig_bolsa","lona",5.2,.6],"vig_cinto":["vig_bolsa","couro",2.2,.8],"vig_pochete":["vig_bolsa","lona",5.2,.6],"vig_bone":["vig_bone","sarja",1.2,.9],"vig_touca":["vig_touca","la",2.6,.9],"q_camisa":["q_camisa","algodao",5.1,.55],"q_calca":["q_calca","sarja",2.2,.6],"q_placa":["q_placa","lona",4.6,.8],"q_equip":["q_equip","lona",5.6,.4],"q_bone_":["q_bone_","sarja",.7,.6]} # peça -> atlas, tecido, repetições, relevo
const VELHO:={"f_portao_q":.3,"f_c_postoq":.25,"f_hilux":1.,"f_ambulancia":.9,"f_policia":.85,"f_m725":.55,"f_carro_scan":.45,"f_sucata2":.35,"f_onibus":.45,"f_heli":.4} # carros parados há anos
const TOM:=["f_pescador","f_casebre_0","f_c_tenda","f_verde_3","f_fazenda_0","f_fazenda_1","f_vila_0","f_van","f_esquina_0","f_sorvete_1","f_fabrica_0"] # fachadas que variam de tom por casa
const CLARO:={"f_cont_a":1.7,"f_cont_b":1.35,"f_tanque":1.45,"f_heli":1.35,"f_mil_bombas":1.6,"f_mil_obus":1.2,"f_caminhao":1.8,"f_sacos":1.5,"f_lapide":1.6,"f_c_tenda":.55,"f_cabana_2":.95,"f_sedan":2.2,"f_van":1.9,"f_hatch":1.8,"f_pickup":1.9,"f_onibus":1.7,"f_pescador":.84,"f_vila_0":.86,"f_hera":2.6,"f_hangar_0":.62,"f_hangar_1":.62,"f_tijolo_1":1.25,"f_tijolo_2":1.25,"f_verde_3":1.2,"f_fazenda_1":.82,"f_vila_3":.8,"f_esquina_0":1.35} # iguala o brilho dos modelos ao resto do mundo
func mat(n:String,kind:String,cut:=false)->ShaderMaterial:
	var k:=kind+n
	if mats.has(k): return mats[k]
	var m:=ShaderMaterial.new(); m.shader=shader("fiodenso" if n in ["su_cabelo","ho_cabelo"] else "propmix" if n in ["marcas","avisos"] else kind+"cut" if cut else kind); m.set_shader_parameter("nz",tex("noise_n")); m.set_shader_parameter("lt",lts if lts and not kind.begins_with("pele") else lt); m.set_shader_parameter("lm",lm)
	if n=="avisos": m.render_priority=1 # papel sempre por cima da mancha: na mesma parede os dois trocavam de ordem sozinhos
	if n.begins_with("int_"): # interior das casas: luz assada por vértice (tools/bl_porta.py)
		m.set_shader_parameter("interno",1.); n=n.trim_prefix("int_"); m.set_shader_parameter("tinta",1. if n in ["plaster_in","plaster_old"] else 0.)
		if n=="vidro": m.set_shader_parameter("interno",2.); m.set_shader_parameter("solid",1.); m.set_shader_parameter("col",Color(.8,.85,.88)); mats[k]=m; return m
	if n=="glass": m.set_shader_parameter("glass",1.)
	elif SOLID.has(n): m.set_shader_parameter("solid",1.); m.set_shader_parameter("col",SOLID[n][0]); m.set_shader_parameter("gloss",SOLID[n][1])
	elif PANO.has(n): # roupa: atlas da peça + tecido escaneado repetido por cima
		var pn:Array=PANO[n]; m.set_shader_parameter("ta",tex(pn[0]+"_a")); m.set_shader_parameter("tn",tex(pn[0]+"_n")); var dt:=tex("dt_"+pn[1])
		if dt: m.set_shader_parameter("td",dt); m.set_shader_parameter("det",pn[2]); m.set_shader_parameter("det_n",pn[3])
	else: m.set_shader_parameter("ta",tex(n+"_a")); m.set_shader_parameter("tn",tex(n+"_n"))
	if (cut or n=="hera_p") and tex(n+"_a")==null and not PANO.has(n) and not SOLID.has(n): # recorte sem o arquivo (cópia pública): some, em vez de virar placa branca
		var vz:=Image.create(1,1,false,Image.FORMAT_RGBA8); m.set_shader_parameter("ta",ImageTexture.create_from_image(vz))
	if n in ["sv_pele","q_corpo","q_cabeca","jaq_cabeca","moca_pele","moca_cabeca","faz_pele","eli_mao","eli_cabeca","eli_peito","vig_rosto","su_cabeca","su_bracoD","su_bracoE","ho_cabeca","ho_bracoD","ho_bracoE"]: m.set_shader_parameter("sss",.4 if n.begins_with("ho_") else 1.)
	if n in ["su_cabelo","su_pano","su_metal","ho_cabelo","ho_fita","ho_liso","ho_metal"]: m.set_shader_parameter("vc",1.)
	if n.begins_with("plaster") and kind=="tile": m.set_shader_parameter("reboco",1.)
	if n in ["lamp_1","lamp_2"]: m.set_shader_parameter("lume",6. if n=="lamp_1" else .35)
	if VELHO.has(n): m.set_shader_parameter("velho",VELHO[n])
	if n=="hera_p": m.set_shader_parameter("boost",.62)
	if n=="marcas": m.set_shader_parameter("boost",.5)
	if n=="avisos": m.set_shader_parameter("boost",.62)
	if n=="tabua": m.set_shader_parameter("ta",tex("wood_a")); m.set_shader_parameter("tn",tex("wood_n")); m.set_shader_parameter("boost",1.5)
	if n=="carpaint": m.set_shader_parameter("paint",1.)
	elif n=="f_pickup": m.set_shader_parameter("paint",2.)
	if CLARO.has(n): m.set_shader_parameter("boost",CLARO[n])
	if n.begins_with("f_") and n.count("_")==2 or n in ["f_garagem","f_pescador"]: m.set_shader_parameter("casa",1.)
	if n in ["marcas","hera_p","avisos"]: m.set_shader_parameter("casa",2.)
	if kind=="prop" and n in TOM: m.set_shader_parameter("paint",3.)
	if n.ends_with("_lod"): m.set_shader_parameter("paint",4.) # atlas de longe (tools/bl_junta.py): alfa = onde a fachada varia de tom
	mats[k]=m; return m
var pedidos:=PackedStringArray()
func adianta(): # abre modelos e texturas do mapa em vários núcleos ao mesmo tempo, enquanto o mundo é montado
	if args.has("semcarga") or not FileAccess.file_exists("res://w/carga.json"): return
	for p:String in JSON.parse_string(FileAccess.get_file_as_string("res://w/carga.json")):
		if ResourceLoader.exists(p) and ResourceLoader.load_threaded_request(p)==OK: pedidos.append(p)
var guarda_s:=[]; var pedidos_s:=PackedStringArray()
func adianta_som(): # passo, respiração e tiro prontos na memória: antes cada som novo lia o disco no meio do jogo e travava um quadro
	for f in ResourceLoader.list_directory("res://a/som"):
		if f.ends_with(".wav") and ResourceLoader.load_threaded_request("res://a/som/"+f)==OK: pedidos_s.append(f.get_basename())
func adiantado(): # devolve os pedidos; quem ficou em uso continua guardado em meshes e tx
	for p in pedidos: ResourceLoader.load_threaded_get(p)
	pedidos.clear()
	for n in pedidos_s:
		var r:=ResourceLoader.load_threaded_get("res://a/som/%s.wav"%n); guarda_s.append(r)
		if r and not sn.has(n): snd(n)
	pedidos_s.clear()
	if args.has("grava_carga"): # refazer a lista depois de mudar peças do mapa
		var l:=[]; for k in meshes: if ResourceLoader.exists(k): l.append(k)
		for k in tx: if tx[k]: l.append("res://a/tex/%s.png"%k)
		FileAccess.open("res://w/carga.json",FileAccess.WRITE).store_string(JSON.stringify(l)); print("CARGA ",l.size())
func mesh(p:String)->Mesh:
	if meshes.has(p): return meshes[p]
	if not ResourceLoader.exists(p): # cópia pública sem este modelo: um triângulo enterrado no lugar, e o resto do mundo monta
		var v:=ArrayMesh.new(); var A:=[]; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX]=PackedVector3Array([Vector3(0,-4,0),Vector3(.2,-4,0),Vector3(0,-4,.2)]); A[Mesh.ARRAY_NORMAL]=PackedVector3Array([Vector3.UP,Vector3.UP,Vector3.UP]); A[Mesh.ARRAY_TEX_UV]=PackedVector2Array([Vector2.ZERO,Vector2.ZERO,Vector2.ZERO])
		v.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,A); var sm:=ShaderMaterial.new(); sm.resource_name="falta"; v.surface_set_material(0,sm); v.set_meta("ok",1); meshes[p]=v; print("FALTA ",p); return v
	var s:Node=load(p).instantiate(); var r:Mesh=null
	for c in s.find_children("*","MeshInstance3D",true,false): r=c.mesh; break
	s.free()
	if "/veg/" in p: # sem LOD automático: ele funde os cartões de folha
		var q:=ArrayMesh.new()
		for i in r.get_surface_count(): q.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,r.surface_get_arrays(i)); q.surface_set_material(i,r.surface_get_material(i))
		r=q
	meshes[p]=r; return r
const PISO:={"c_vila":.4,"c_verde":.56,"c_fazenda":1.05,"c_pescador":1.27,"c_alojamento":.37,"c_tijolo":.37,"c_esquina":.1,"c_fabrica":.12,"c_armazem":.05} # altura do piso, para o barrado pintado
func prop_mesh(n:String,meta:={})->Mesh:
	var m:=mesh("res://a/props/%s.glb"%n)
	if not m.has_meta("ok"):
		for i in m.get_surface_count():
			var q:String=m.surface_get_material(i).resource_name; var mt:=mat(q,"prop",q in meta.get("cut",[])); if q.begins_with("int_plaster"): mt=mt.duplicate(); mt.set_shader_parameter("piso",PISO.get(n.trim_suffix("_l").trim_suffix("_l"),.4))
			m.surface_set_material(i,mt)
		m.set_meta("ok",1)
	return m
