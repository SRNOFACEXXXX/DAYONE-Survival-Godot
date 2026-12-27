class_name Gore extends Node3D
# Sangue e carne: gotas em voo, manchas que ficam no chão e na parede, poças que crescem, nacos e pedaços inteiros do bicho com peso.
const MAX_M:=640; const MAX_G:=460
var mm:MultiMesh; var mi:=0; var cresce:Array=[]; var espera:Array=[]; var secas:=PackedFloat32Array(); var ts:=0.
var gm:MultiMesh; var gp:=PackedVector3Array(); var gv:=PackedVector3Array(); var gl:=PackedFloat32Array(); var gs:=PackedFloat32Array(); var gc:=PackedColorArray(); var gchao:=PackedFloat32Array(); var gi:=0; var vivas:=0
var fm:MultiMesh; var fp:=PackedVector3Array(); var fv:=PackedVector3Array(); var fl:=PackedFloat32Array(); var fi:=0; var fviv:=0
var malhas:={}; var nacos:Array=[]; var ni:=0; var soltos:Array=[]; var carne:ShaderMaterial
func tira(n:int,sh:String,cor:bool,cus:bool)->MultiMesh:
	var e:=MultiMeshInstance3D.new(); var m:=MultiMesh.new(); m.transform_format=MultiMesh.TRANSFORM_3D; m.use_colors=cor; m.use_custom_data=cus; m.mesh=QuadMesh.new(); m.instance_count=n; var t:=ShaderMaterial.new(); t.shader=G.shader(sh); e.multimesh=m; e.material_override=t; e.cast_shadow=0; e.custom_aabb=AABB(Vector3(-1000,-100,-1000),Vector3(2000,700,2000)); e.physics_interpolation_mode=PHYSICS_INTERPOLATION_MODE_OFF; m.physics_interpolation_quality=MultiMesh.INTERP_QUALITY_FAST; add_child(e)
	for i in n: m.set_instance_transform(i,Transform3D(Basis.from_scale(Vector3.ZERO),Vector3.ZERO))
	return m
func atlas_livre()->ImageTexture: # sem as texturas do Fab o sangue continua existindo
	var im:=Image.create(256,128,true,Image.FORMAT_RGBA8); var n:=FastNoiseLite.new(); n.seed=4; n.frequency=.06; n.fractal_octaves=4
	for y in 128:
		for x in 256: var q:=Vector2(x%64-32,y%64-32)/32.; var a:=clampf((.62-q.length()+n.get_noise_2d(x,y)*.8)*6.,0.,1.)*clampf((1.-q.length())*6.,0.,1.); im.set_pixel(x,y,Color(1,1,1,a))
	im.generate_mipmaps(); return ImageTexture.create_from_image(im)
func _ready():
	mm=tira(MAX_M,"sangue",false,true); gm=tira(MAX_G,"gota",true,false); fm=tira(70,"faisca",true,false); secas.resize(MAX_M)
	var sm:ShaderMaterial=(get_child(0) as MultiMeshInstance3D).material_override; var at:=G.tex("gore_sangue"); sm.set_shader_parameter("ta",at if at else atlas_livre()); sm.set_shader_parameter("lt",G.lt); sm.render_priority=4; (get_child(1) as MultiMeshInstance3D).material_override.render_priority=62; (get_child(2) as MultiMeshInstance3D).material_override.render_priority=63
	gp.resize(MAX_G); gv.resize(MAX_G); gl.resize(MAX_G); gs.resize(MAX_G); gc.resize(MAX_G); gchao.resize(MAX_G); fp.resize(70); fv.resize(70); fl.resize(70)
	carne=ShaderMaterial.new(); carne.shader=G.shader("pele"); carne.set_shader_parameter("nz",G.tex("noise_n")); carne.set_shader_parameter("lt",G.lt); carne.set_shader_parameter("sss",.3); var ca:=G.tex("gore_carne_a"); var cn:=G.tex("gore_carne_n")
	if ca==null: var im:=Image.create(8,8,false,Image.FORMAT_RGB8); im.fill(Color(.36,.05,.035)); ca=ImageTexture.create_from_image(im)
	if cn==null: var im:=Image.create(8,8,false,Image.FORMAT_RGBA8); im.fill(Color(.25,.5,0,.5)); cn=ImageTexture.create_from_image(im)
	carne.set_shader_parameter("ta",ca); carne.set_shader_parameter("tn",cn)
	if ResourceLoader.exists("res://a/char/ferrao_partes.glb"):
		var o:Node=load("res://a/char/ferrao_partes.glb").instantiate(); for e:MeshInstance3D in o.find_children("*","MeshInstance3D",true,false): malhas[String(e.name)]=e.mesh
		o.free()
	for i in 44: var e:=MeshInstance3D.new(); e.mesh=malhas.get("naco_%d"%(1+i%5)); e.material_override=carne; e.cast_shadow=0; e.visible=false; e.physics_interpolation_mode=PHYSICS_INTERPOLATION_MODE_OFF; add_child(e); nacos.append({"o":e,"v":Vector3.ZERO,"w":Vector3.ZERO,"t":0.,"q":0})
var aquece:=0
func aquecer(cm:Camera3D): # mostra um de cada, minúsculo, por alguns quadros logo na entrada: o primeiro tiro não engasga
	aquece+=1; var p:=cm.global_position-cm.global_basis.z*2.; var f:=G.fx
	if aquece==1:
		for i in 5: nacos[i].o.visible=true; nacos[i].o.scale=Vector3.ONE*.002; nacos[i].o.position=p
		for e in f.fl: e.global_position=p; e.scale=Vector3.ONE*.002; e.visible=true
		var t:=Basis.from_scale(Vector3.ONE*.002); mm.set_instance_transform(0,Transform3D(t,p)); gm.set_instance_transform(0,Transform3D(t,p)); fm.set_instance_transform(0,Transform3D(t,p))
		for n in ["bala_1","bala_2","bala_3","bala_4","arranca_1","arranca_2","arranca_3","pedaco_1","pedaco_2","pedaco_3","jorro_1","jorro_2","dor_1","dor_2","morte","rugido_1","rugido_2","crava","morde","golpe"]: G.snd("fer_"+n)
	elif aquece==4:
		for i in 5: nacos[i].o.visible=nacos[i].t>0.
		for e in f.fl: e.visible=false
		for m in [mm,gm,fm]: m.set_instance_transform(0,Transform3D(Basis.from_scale(Vector3.ZERO),Vector3.ZERO))
func ray(a:Vector3,b:Vector3)->Dictionary: return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))
func limpa():
	for i in MAX_M: mm.set_instance_transform(i,Transform3D(Basis.from_scale(Vector3.ZERO),Vector3.ZERO))
	cresce.clear(); espera.clear(); for a in nacos: a.o.visible=false; a.t=0.
	for a in soltos: a.o.queue_free()
	soltos.clear()
# ---------- manchas ----------
func mancha(p:Vector3,n:Vector3,tam:float,tile:int,dir:=Vector3.ZERO,dura:=0.,alfa:=1.,fraco:=0.): # dura>0: cresce devagar (poça)
	var i:=mi; mi=(mi+1)%MAX_M; var y:=dir-n*dir.dot(n); y=y.normalized() if y.length()>.05 else (Vector3.UP if absf(n.y)<.7 else Vector3.RIGHT.rotated(Vector3.UP,randf()*TAU)); y=(y-n*y.dot(n)).normalized(); var x:=y.cross(n).normalized(); var T:=Transform3D(Basis(x*tam,y*tam,n),p+n*(.006+.0007*(i%7)))
	secas[i]=0.; mm.set_instance_custom_data(i,Color(tile,alfa,0.,fraco)); cresce=cresce.filter(func(c): return c.i!=i)
	if dura>0.: cresce.append({"i":i,"T":T,"t":0.,"d":dura,"c":Color(tile,alfa,0.,fraco)}); mm.set_instance_transform(i,T.scaled_local(Vector3(.12,.12,1.)))
	else: mm.set_instance_transform(i,T)
func chao(p:Vector3,tam:float,tile:int,dir:=Vector3.ZERO,dura:=0.,alfa:=1.): # acha o piso abaixo e mancha
	var h:=ray(p+Vector3.UP*.4,p+Vector3.DOWN*6.); if h: mancha(h.position,h.normal,tam,tile,dir,dura,alfa)
# ---------- gotas ----------
func gota(p:Vector3,v:Vector3,tam:float,vida:float,cor:=Color(.20,.006,.005,.95),piso:=-99.): var i:=gi; gi=(gi+1)%MAX_G; gp[i]=p; gv[i]=v; gs[i]=tam; gl[i]=vida; gc[i]=cor; gchao[i]=piso; vivas=maxi(vivas,1)
func jato(p:Vector3,d:Vector3,q:int,vel:float,abre:float,tam:=.018): # leque de gotas
	var h:=ray(p,p+Vector3.DOWN*7.); var y:float=h.position.y if h else p.y-7.
	for i in q: gota(p,(d+Vector3(randfn(0,abre),randfn(0,abre)+.18,randfn(0,abre))).normalized()*vel*randf_range(.25,1.),tam*(.5+randf()*randf()*1.8),randf_range(.5,1.4),Color(.20,.006,.005,.95).lerp(Color(.09,.004,.004,.95),randf()),y)
func nevoa(p:Vector3,d:Vector3,f:float): # nuvem vermelha que o impacto levanta
	var fx:FX=G.fx; fx.puff(p,d*2.6,Color(.42,.03,.025,.85),.55*f,.34); fx.puff(p+d*.1,d*4.6+Vector3.UP*.3,Color(.34,.02,.018,.6),.95*f,.55); fx.puff(p,-d*1.4+Vector3.UP*.5,Color(.40,.03,.025,.6),.45*f,.4)
func sangra(p:Vector3,d:Vector3,f:=1.,carne_:=0): # bala entrando em corpo: d é a direção da bala
	nevoa(p,d,.8+.35*f); jato(p,-d,int(9*f),3.4,.5); jato(p+d*.12,d,int(18*f),7.5,.30,.021)
	for i in carne_: naco(p,(d*randf_range(-.5,1.)+Vector3(randfn(0,.5),randf_range(.2,1.1),randfn(0,.5)))*randf_range(1.6,4.6),randf_range(.022,.055)*(.8+.35*f))
	var h:=ray(p+d*.3,p+d*7.5) # o que atravessa suja o que está atrás
	if h: espera.append([.05+p.distance_to(h.position)*.02,h.position,h.normal,randf_range(.7,1.25)*(.7+.35*f),randi()%3,Vector3.UP if absf(h.normal.y)<.6 else d])
	for i in 1+int(f*1.4): var q:=p+Vector3(d.x,0,d.z)*randf_range(.2,2.6)+Vector3(randfn(0,.5),0,randfn(0,.5)); var g:=ray(q,q+Vector3.DOWN*6.); if g: espera.append([randf_range(.22,.5),g.position,g.normal,randf_range(.45,1.05)*(.7+.3*f),[3,0,2,3,1][randi()%5],d])
# ---------- nacos e pedaços ----------
func naco(p:Vector3,v:Vector3,tam:float):
	var a:Dictionary=nacos[ni]; ni=(ni+1)%nacos.size(); if a.o.mesh==null: return
	a.v=v; a.w=Vector3(randfn(0,9),randfn(0,9),randfn(0,9)); a.t=55.; a.q=0; a.o.scale=Vector3.ONE*tam; a.o.position=p; a.o.rotation=Vector3(randf(),randf(),randf())*TAU; a.o.scale=Vector3.ONE*tam; a.o.visible=true
func pedaco(lista:Array,v:Vector3,w:Vector3,toco:float): # lista: [nome da malha, onde está no mundo, material]
	if lista.is_empty(): return
	var o:=Node3D.new(); o.physics_interpolation_mode=PHYSICS_INTERPOLATION_MODE_OFF; add_child(o); var c:=Vector3.ZERO; var n:=0; var P:=[]
	for l in lista: if malhas.has(l[0]): var m:Mesh=malhas[l[0]]; var q:Vector3=(l[1] as Transform3D)*m.get_aabb().get_center(); c+=q; n+=1; P.append(q)
	if n==0: o.queue_free(); return
	c/=n; o.global_position=c; var fim:Vector3=c
	for l in lista:
		if not malhas.has(l[0]): continue
		var e:=MeshInstance3D.new(); e.mesh=malhas[l[0]]; e.material_override=l[2]; e.cast_shadow=0; e.physics_interpolation_mode=PHYSICS_INTERPOLATION_MODE_OFF; o.add_child(e); e.global_transform=l[1]
	var A:Vector3=(lista[0][1] as Transform3D).origin; var t:=MeshInstance3D.new(); t.mesh=malhas.get("toco_%d"%(1+randi()%3)); t.material_override=carne; t.cast_shadow=0; o.add_child(t); var z:=(A-c).normalized() if A.distance_to(c)>.02 else Vector3.UP; t.global_transform=Transform3D(eixo(z)*toco,A)
	# eixo comprido: deitado no chão ele fica paralelo ao piso
	var lon:Vector3=((lista[-1][1] as Transform3D).origin-A); if lon.length()<.05: lon=c-A
	soltos.append({"o":o,"v":v,"w":w,"t":0.,"q":0,"l":o.global_basis.inverse()*(lon.normalized() if lon.length()>.01 else Vector3.RIGHT),"r":clampf(toco*.8,.03,.12),"g":0.,"corte":A,"m":lon.length()*.5})
	if soltos.size()>14: soltos[0].o.queue_free(); soltos.pop_front()
static func eixo(z:Vector3)->Basis: var x:=(Vector3.UP if absf(z.y)<.9 else Vector3.RIGHT).cross(z).normalized(); return Basis(x,z.cross(x),z)
# ---------- pólvora acesa ----------
func faiscas(p:Vector3,d:Vector3,q:int,vel:float):
	for i in q: var k:=fi; fi=(fi+1)%70; fp[k]=p+d*randf()*.12; fv[k]=(d+Vector3(randfn(0,.16),randfn(0,.16),randfn(0,.16))).normalized()*vel*randf_range(.25,1.); fl[k]=randf_range(.07,.34)
	fviv=1
func risca(m:MultiMesh,i:int,p:Vector3,v:Vector3,larg:float,comp:float,cam:Vector3): var y:=v.normalized(); var x:=y.cross(cam-p); x=x.normalized() if x.length()>.001 else Vector3.RIGHT; m.set_instance_transform(i,Transform3D(Basis(x*larg,y*comp,x.cross(y)),p))
func pinga(i:int): if gp[i].y<gchao[i]+.05 and gs[i]>.024 and gc[i].g<.02: mancha(Vector3(gp[i].x,gchao[i],gp[i].z),Vector3.UP,gs[i]*randf_range(5.,9.),3)
func _process(dt:float):
	dt=minf(dt,.06); var cm:=get_viewport().get_camera_3d(); if cm==null: return
	var cam:=cm.global_position
	if aquece<4: aquecer(cm)
	if vivas>0:
		vivas=0
		for i in MAX_G:
			if gl[i]<=0.: continue
			gl[i]-=dt; gv[i]+=Vector3(0,-9.8*dt,0); gv[i]*=exp(-dt*1.1); gp[i]+=gv[i]*dt
			if gl[i]<=0. or gp[i].y<gchao[i]: gl[i]=0.; gm.set_instance_transform(i,Transform3D(Basis.from_scale(Vector3.ZERO),Vector3.ZERO)); pinga(i)
			else: vivas+=1; var pe:=clampf(cam.distance_to(gp[i])*.9-.35,.0,1.); risca(gm,i,gp[i],gv[i],gs[i]*pe,(gs[i]*1.2+gv[i].length()*.022)*pe,cam); gm.set_instance_color(i,gc[i])
	if fviv>0:
		fviv=0
		for i in 70:
			if fl[i]<=0.: continue
			fl[i]-=dt; fv[i]=fv[i]*exp(-dt*5.)+Vector3(randfn(0,14),-9.8+randfn(0,10),randfn(0,14))*dt; fp[i]+=fv[i]*dt
			if fl[i]<=0.: fm.set_instance_transform(i,Transform3D(Basis.from_scale(Vector3.ZERO),Vector3.ZERO))
			else: fviv+=1; risca(fm,i,fp[i],fv[i],.0055+.0012*cam.distance_to(fp[i]),.012+fv[i].length()*.012,cam); fm.set_instance_color(i,Color(1.,.42,.10,clampf(fl[i]*9.,0.,1.)))
	for i in range(espera.size()-1,-1,-1): var e:Array=espera[i]; e[0]-=dt; if e[0]<=0.: espera.remove_at(i); mancha(e[1],e[2],e[3],e[4],e[5])
	for i in range(cresce.size()-1,-1,-1):
		var c:Dictionary=cresce[i]; c.t+=dt; var k:=clampf(float(c.t)/float(c.d),0.,1.); mm.set_instance_transform(c.i,(c.T as Transform3D).scaled_local(Vector3(1,1,0)*pow(k,.55)*.88+Vector3(.12,.12,1.))); if k>=1.: cresce.remove_at(i)
	ts-=dt
	if ts<=0.: # secagem
		ts=1.5
		for i in MAX_M: if secas[i]<1.: secas[i]=minf(secas[i]+1.5/150.,1.); var c:=mm.get_instance_custom_data(i); c.b=secas[i]; mm.set_instance_custom_data(i,c)
	for a in nacos:
		if a.t<=0.: continue
		a.t-=dt; if a.t<=0.: a.o.visible=false; continue
		if a.q>=3: continue
		a.v+=Vector3(0,-9.8*dt,0); var o:Vector3=a.o.position; var n:Vector3=o+a.v*dt; var h:=ray(o,n+(a.v as Vector3).normalized()*.02)
		if h: # naco molhado quase não quica, gruda e escorre
			n=h.position+h.normal*float(a.o.scale.x)*.45; a.v=(a.v as Vector3).bounce(h.normal)*.22; a.w*=.4; a.q+=1
			if a.q==1: mancha(h.position,h.normal,float(a.o.scale.x)*randf_range(4.,8.),[3,2,0][randi()%3]); if randf()<.35: G.fx.som("fer_pedaco_%d"%(1+randi()%3),n,-14.,3.)
			if h.normal.y>.6 and a.v.length()<.7: a.q=3
		a.o.position=n; var s:float=a.o.scale.x; a.o.basis=Basis.from_euler(a.w*dt)*a.o.basis.orthonormalized(); a.o.scale=Vector3.ONE*s
	for i in range(soltos.size()-1,-1,-1):
		var a:Dictionary=soltos[i]; a.t+=dt; if a.t>150.: a.o.queue_free(); soltos.remove_at(i); continue
		if a.t<3. and randf()<dt*14.: gota(a.o.global_position,(a.v as Vector3)*.4+Vector3(randfn(0,.6),randf(),randfn(0,.6)),.022,.8,Color(.17,.006,.005,.95),a.o.global_position.y-1.5)
		if a.q>=5: continue
		a.v+=Vector3(0,-9.8*dt,0); var o:Vector3=a.o.global_position; var n:Vector3=o+a.v*dt; var h:=ray(o,n+(a.v as Vector3).normalized()*float(a.r))
		var B:Basis=a.o.global_basis; if a.w.length()>.01: B=Basis((a.w as Vector3).normalized(),a.w.length()*dt)*B
		if h:
			n=h.position+h.normal*float(a.r); var nv:=(a.v as Vector3).bounce(h.normal)*.28; a.q+=1; if a.q==1: G.fx.som("fer_pedaco_%d"%(1+randi()%3),n,-2.,5.); mancha(h.position,h.normal,.8,2,a.v); chao(n,.9,4,Vector3.ZERO,7.)
			a.v=nv; a.w*=.45; if h.normal.y>.55 and nv.length()<1.: a.q=5; a["n"]=h.normal
		if a.q>0: # deita: o lado comprido procura ficar paralelo ao piso
			var l:Vector3=B*(a.l as Vector3); var alv:=l-Vector3.UP*l.dot(Vector3.UP); if alv.length()>.05: var qa:=Quaternion(l.normalized(),alv.normalized()); B=Basis(Quaternion().slerp(qa,1. if a.q>=5 else 1.-exp(-dt*9.)))*B
		a.o.global_transform=Transform3D(B.orthonormalized(),n)
