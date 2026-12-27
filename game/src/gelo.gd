class_name Gelo extends Node
# F4: o universo congela (bichos, sangue, balas, folhas, chuva, sons) e só a câmera continua livre para passear por dentro da cena.
var on:=false; var h:HUD; var cam:Camera3D; var yaw:=0.; var pit:=0.; var vel:=6.; var olha:=false; var some:=false; var ritmo:=1.; var era3:=false; var ult:=0; var passo:=false
const R:=[1.,.5,.25,.1]
func _init(o:HUD): h=o; process_mode=PROCESS_MODE_ALWAYS; name="gelo"
func itens()->Array: return [["solta","Descongelar"],["passo","Avançar um instante"],["ritmo","Descongelar em: "+["velocidade normal","câmera lenta, metade","câmera lenta, um quarto","câmera lenta, um décimo"][R.find(ritmo)]],["cria","Criar itens e monstros"],["some","Esconder este menu"]]
func para(v:bool): get_tree().paused=v; Engine.time_scale=0. if v else ritmo; for a in h.m.amb.values(): a.stream_paused=v
func liga():
	if on or G.player==null: return
	var p:=G.player; var c:=get_viewport().get_camera_3d(); on=true; some=false; ritmo=1.; ult=Time.get_ticks_usec()
	if cam==null: cam=Camera3D.new(); cam.far=4300.; cam.near=.05; cam.physics_interpolation_mode=Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(cam)
	cam.global_transform=c.global_transform; cam.fov=maxf(c.fov,50.); var e:=c.global_basis.get_euler(); yaw=e.y; pit=e.x; era3=p.third
	if not p.voo: p.third=true; h.luneta=0.; p.corpo.mostra(true); p.corpo.visible=true; if p.corpo.arma: p.corpo.arma.visible=true
	cam.make_current(); para(true)
func desliga():
	if not on: return
	on=false; mouse(false); para(false)
	if is_instance_valid(G.player): G.player.third=era3; G.player.cam.make_current()
func zera(): on=false; olha=false; ritmo=1.; Engine.time_scale=1.; for a in h.m.amb.values(): a.stream_paused=false
func anda(): # deixa o tempo correr um décimo de segundo e congela de novo
	if passo: return
	passo=true; ritmo=1.; para(false); await get_tree().create_timer(.1,true,false,true).timeout; passo=false
	if on: para(true); cam.make_current()
func mouse(v:bool): olha=v; Input.mouse_mode=Input.MOUSE_MODE_CAPTURED if v else Input.MOUSE_MODE_VISIBLE
func faz(k:String):
	match k:
		"solta": h.open("jogo")
		"passo": anda()
		"ritmo": ritmo=R[(R.find(ritmo)+1)%R.size()]; h.ents=itens()
		"cria": h.back="gelo"; h.open("cria")
		"some": some=true
func entrada(e:InputEvent)->bool: # devolve verdadeiro quando já resolveu a tecla
	if e is InputEventMouseButton and e.button_index==MOUSE_BUTTON_RIGHT: mouse(e.pressed); return true
	if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]: vel=clampf(vel*(1.25 if e.button_index==MOUSE_BUTTON_WHEEL_UP else .8),.5,80.); return true
	if e is InputEventMouseMotion and olha: yaw-=e.relative.x*G.cfg.sens*.005; pit=clampf(pit-e.relative.y*G.cfg.sens*.005,-1.5,1.5); return true
	if e is InputEventKey:
		if e.pressed and not e.echo and e.physical_keycode==KEY_H: some=not some; return true
		if e.pressed and not e.echo and e.physical_keycode==KEY_ESCAPE: h.open("jogo"); return true
		return not e.physical_keycode in [KEY_UP,KEY_DOWN,KEY_ENTER,KEY_KP_ENTER]
	return some and not e is InputEventMouseMotion
func _process(_d:float): # o relógio do jogo está parado: usa o do computador
	var a:=Time.get_ticks_usec(); var dt:=minf((a-ult)*1e-6,.1); ult=a
	if not on or h.mode!="gelo": return
	var k:=func(c:Key)->float: return 1. if Input.is_physical_key_pressed(c) else 0.
	var d:=Vector3(k.call(KEY_D)-k.call(KEY_A),0,k.call(KEY_S)-k.call(KEY_W)); var y:float=k.call(KEY_SPACE)-k.call(KEY_CTRL); var b:=Basis.from_euler(Vector3(pit,yaw,0)); var q:=cam.global_position+(b*d+Vector3.UP*y)*vel*(4. if Input.is_physical_key_pressed(KEY_SHIFT) else 1.)*dt
	q.x=clampf(q.x,-760.,760.); q.z=clampf(q.z,-760.,760.); q.y=clampf(q.y,maxf(G.world.h(q.x,q.z),0.)+.15,900.); cam.global_transform=Transform3D(b,q); G.world.follow(q)
