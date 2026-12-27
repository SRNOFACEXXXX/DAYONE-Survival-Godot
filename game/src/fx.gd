class_name FX extends Node3D
# Efeitos: clarão irregular de 1-2 quadros, fumaça que fica, cápsulas, poeira, lascas, sangue, furos.
var puffs:Array=[]; var pi_:=0; var holes:Array=[]; var hi:=0; var fl:Array=[]; var ft:=0.; var cas:Array=[]; var ci:=0; var las:Array=[]; var li:=0; var fum:Array=[]; var gore:Gore; var quente:=0.; var tfio:=0.; var jt:=0.; var cl_tot:=.05
func tex_fumo(sd:int)->ImageTexture:
	var s:=96; var i:=Image.create(s,s,true,Image.FORMAT_RGBA8); var n:=FastNoiseLite.new(); n.seed=sd; n.frequency=.028; n.fractal_octaves=4
	for y in s:
		for x in s:
			var v:=Vector2(x-s*.5,y-s*.5)/(s*.5); var r:=v.length()+n.get_noise_2d(x,y)*.75; var a:=1.-smoothstep(.15,.92,r); a*=.55+.9*absf(n.get_noise_2d(x*1.9+50,y*1.9)); a*=1.-smoothstep(.75,1.,v.length()); var l:=.78+.22*clampf(-v.y*.7+n.get_noise_2d(x+7,y)*1.2+.4,0,1); i.set_pixel(x,y,Color(l,l,l,clampf(a,0,1)))
	i.generate_mipmaps(); return ImageTexture.create_from_image(i)
func tex_fogo(sd:int,lado:bool)->ImageTexture:
	var s:=96; var i:=Image.create(s,s,true,Image.FORMAT_RGBA8); var n:=FastNoiseLite.new(); n.seed=sd*13+1; n.frequency=.045; n.fractal_octaves=3; var m:=FastNoiseLite.new(); m.seed=sd*7+5; m.frequency=.9
	for y in s:
		for x in s:
			var v:=Vector2(x-s*.5,y-s*.5)/(s*.5); var q:=0.
			if lado: var t:=(v.x+1.)*.5; var larg:=.10+.34*sin(clampf(t*1.25,0,1)*PI)*(1.-t*.35); q=1.-absf(v.y+n.get_noise_2d(x*1.3,y*2.)*.22*t)/maxf(larg,.01)-smoothstep(.55,1.,t+n.get_noise_2d(x,y)*.5); q*=smoothstep(0.,.05,t)
			else: var g:=atan2(v.y,v.x); q=1.-v.length()/(.42+.42*absf(m.get_noise_2d(cos(g)*1.4+3.,sin(g)*1.4))*1.6+n.get_noise_2d(x,y)*.45)
			q=clampf(q,0,1); q=pow(q,.8)*(1.-smoothstep(.8,1.,maxf(absf(v.x),absf(v.y)))); i.set_pixel(x,y,Color(1.,.42+.55*q,.10+.75*q*q,q))
	i.generate_mipmaps(); return ImageTexture.create_from_image(i)
func quad(t:Texture2D,bb:bool,add:=false)->MeshInstance3D:
	var e:=MeshInstance3D.new(); var q:=QuadMesh.new(); e.mesh=q; var m:=StandardMaterial3D.new(); m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_texture=t; m.disable_fog=true; m.cull_mode=BaseMaterial3D.CULL_DISABLED; m.render_priority=60
	if bb: m.billboard_mode=BaseMaterial3D.BILLBOARD_ENABLED; m.billboard_keep_scale=true
	if add: m.blend_mode=BaseMaterial3D.BLEND_MODE_ADD
	e.material_override=m; e.cast_shadow=0; e.visible=false; e.physics_interpolation_mode=PHYSICS_INTERPOLATION_MODE_OFF; add_child(e); return e
func _ready():
	G.fx=self
	for i in 3: fum.append(tex_fumo(i+2))
	for i in 64: puffs.append([quad(fum[i%3],true),0.,Vector3.ZERO,1.,Color.WHITE,1.,0.,0.]); puffs[-1][0].material_override.billboard_mode=BaseMaterial3D.BILLBOARD_PARTICLES; puffs[-1][0].rotation.z=randf()*TAU
	for i in 48: var e:=quad(fum[1],false); e.material_override.albedo_color=Color(.03,.028,.025,.95); holes.append(e)
	gore=Gore.new(); add_child(gore); tm=gore.tira(NT,"traco",true,false); (gore.get_child(gore.get_child_count()-1) as MultiMeshInstance3D).material_override.render_priority=61; tA.resize(NT); tB.resize(NT); tl.resize(NT); tk.resize(NT)
	var tc:=G.tex("clarao"); var livre:=tc==null; if livre: tc=tex_fogo(1,false)
	for i in 6: # 0 estrela, 1-3 línguas de fogo, 4 miolo, 5 halo
		var e:=MeshInstance3D.new(); e.mesh=QuadMesh.new(); var m:=ShaderMaterial.new(); m.shader=G.shader("fogo"); m.set_shader_parameter("ta",tc); m.set_shader_parameter("grade",Vector2.ONE if livre else Vector2(4,3)); m.set_shader_parameter("bill",1. if i in [0,4,5] else 0.); m.set_shader_parameter("halo",1. if i==5 else 0.); m.render_priority=64; e.material_override=m; e.cast_shadow=0; e.visible=false; e.custom_aabb=AABB(Vector3(-2,-2,-2),Vector3(4,4,4)); e.physics_interpolation_mode=PHYSICS_INTERPOLATION_MODE_OFF; e.set_meta("livre",livre); add_child(e); fl.append(e)
	var cm:=CylinderMesh.new(); cm.top_radius=.0052; cm.bottom_radius=.0058; cm.height=.045; cm.radial_segments=7; cm.rings=1; var mt:=StandardMaterial3D.new(); mt.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED; mt.albedo_color=Color(.46,.33,.13); mt.disable_fog=true
	for i in 16: var e:=MeshInstance3D.new(); e.mesh=cm; e.material_override=mt; e.cast_shadow=0; e.visible=false; e.physics_interpolation_mode=PHYSICS_INTERPOLATION_MODE_OFF; add_child(e); cas.append([e,Vector3.ZERO,Vector3.ZERO,0.,0])
	var bm:=BoxMesh.new(); bm.size=Vector3(.012,.007,.02)
	for i in 28: var e:=MeshInstance3D.new(); e.mesh=bm; var k:=mt.duplicate(); e.material_override=k; e.cast_shadow=0; e.visible=false; e.physics_interpolation_mode=PHYSICS_INTERPOLATION_MODE_OFF; add_child(e); las.append([e,Vector3.ZERO,0.])
const TR:={"mosin":[2.2,.024,Color(1.,.27,.07)],"ak":[.11,.013,Color(1.,.55,.16)],"revolver":[.13,.014,Color(1.,.60,.22)]}; const NT:=300
var tm:MultiMesh; var ti:=0; var tv:=0; var tA:=PackedVector3Array(); var tB:=PackedVector3Array(); var tl:=PackedFloat32Array(); var tk:=[]
func traco(a:Vector3,b:Vector3,arma:String): # um pedaço do caminho da bala; no fuzil ele fica aceso por mais de um segundo e mostra a curva da queda
	var L:=a.distance_to(b); if L<.05: return
	var c:=get_viewport().get_camera_3d().global_position; if L>4. and a.distance_to(c)<25.: var m:=a.lerp(b,.5 if L<12. else .28); traco(a,m,arma); traco(m,b,arma); return # perto da câmera o risco vai em pedaços curtos para afinar com a distância
	tA[ti]=a; tB[ti]=b; tk[ti]=arma; tl[ti]=TR[arma][0]; ti=(ti+1)%NT; tv=1
func tracos(dt:float):
	if tv==0: return
	var cm:=get_viewport().get_camera_3d(); if cm==null: return
	tv=0; var c:=cm.global_position; var px:=2.*tan(deg_to_rad(cm.fov*.5))/maxf(get_viewport().get_visible_rect().size.y,1.)
	for i in NT:
		if tl[i]<=0.: continue
		var k:Array=TR[tk[i]]; var q:=1.-tl[i]/float(k[0]); tl[i]-=dt
		if tl[i]<=0.: tm.set_instance_transform(i,Transform3D(Basis.from_scale(Vector3.ZERO),Vector3.ZERO)); continue
		tv=1; var a:=tA[i]; var b:=tB[i]; var dl:=Geometry3D.get_closest_point_to_segment(c,a,b).distance_to(c); var quente_:=pow(1.-q,1.25)
		var larg:=maxf(float(k[1])*(.55+.45*quente_),dl*px*(2.4+3.2*quente_+(5. if tl[i]>float(k[0])-.05 else 0.))); gore.risca(tm,i,(a+b)*.5,b-a,larg,a.distance_to(b)*1.01,c)
		var co:Color=k[2]; co.a=(quente_ if q<.9 else quente_*(1.-q)*10.); tm.set_instance_color(i,co)
func luz()->Color: # cor ambiente para a fumaça não brilhar no escuro
	if G.env_now.is_empty(): return Color.WHITE
	var a:Vector3=G.env_now[1]*.75+G.env_now[0]*.12; a*=float(G.env_now[5])*1.5; a=a.lerp(Vector3.ONE*(a.x*.3+a.y*.5+a.z*.2),.6); if G.player and G.player.fl: a+=Vector3(.30,.29,.26) # lanterna acesa clareia a fumaça na frente
	return Color(minf(a.x,1.),minf(a.y,1.),minf(a.z,1.))
func puff(p:Vector3,v:Vector3,c:Color,sz:float,l:=.55,sobe:=0.):
	var a:Array=puffs[pi_]; pi_=(pi_+1)%puffs.size(); a[1]=l; a[2]=v; a[3]=sz; var k:=luz(); a[4]=Color(c.r*k.r,c.g*k.g,c.b*k.b,c.a); a[5]=l; a[6]=sobe; a[7]=0.; a[0].position=p; a[0].visible=true; a[0].material_override.albedo_color=Color(0,0,0,0)
func som(n:String,p:Vector3,v:=-4.,u:=7.):
	var s:=G.snd(n); if s==null: return
	var a:=AudioStreamPlayer3D.new(); a.stream=s; a.bus=G.canal(n); a.unit_size=u; a.volume_db=v; a.pitch_scale=randf_range(.92,1.08); a.max_distance=900.; add_child(a); a.global_position=p; a.play(); a.finished.connect(a.queue_free)
func lasca(p:Vector3,n:Vector3,c:Color,q:int):
	var k:=luz()
	for i in q: var a:Array=las[li]; li=(li+1)%las.size(); a[0].position=p; a[1]=(n+Vector3(randf_range(-.8,.8),randf_range(-.3,.9),randf_range(-.8,.8))).normalized()*randf_range(1.8,5.); a[2]=.9; a[0].scale=Vector3.ONE*randf_range(.5,1.6); a[0].rotation=Vector3(randf(),randf(),randf())*TAU; a[0].material_override.albedo_color=Color(c.r*k.r,c.g*k.g,c.b*k.b); a[0].visible=true
func impact(p:Vector3,n:Vector3,s:String,d:=Vector3.DOWN):
	var c:Color={"terra":Color(.30,.25,.18,.75),"madeira":Color(.45,.36,.26,.55),"metal":Color(.5,.48,.45,.3)}.get(s,Color(.62,.60,.56,.75)); var r:=d.bounce(n)
	puff(p+n*.05,n*2.2+r*.6,c,.55,.7); puff(p+n*.08,n*3.6+Vector3.UP*.8,Color(c.r,c.g,c.b,c.a*.6),.95,1.5,.12); if s=="terra": puff(p+n*.1,Vector3.UP*4.2+r,Color(c.r*.7,c.g*.7,c.b*.7,.8),.42,.6)
	lasca(p,(n+r*.5).normalized(),Color(c.r*.7,c.g*.7,c.b*.7) if s!="metal" else Color(1.,.75,.4),4 if s!="metal" else 6)
	if s!="terra":
		var e:MeshInstance3D=holes[hi]; hi=(hi+1)%holes.size(); var z:=n; var x:=(Vector3.UP if absf(n.y)<.9 else Vector3.RIGHT).cross(z).normalized(); e.global_transform=Transform3D(Basis(x,z.cross(x),z)*randf_range(.05,.075),p+n*.006); e.visible=true
	som("impacto_%s_%d"%[s if s in ["terra","madeira","metal"] else "pedra",1+randi()%2],p,-2.)
func blood(p:Vector3,n:Vector3): gore.sangra(p,-n,.8,1)
func lingua(i:int,p:Vector3,d:Vector3,L:float,larg:float,tile:Vector2,fo:float): # língua de fogo deitada na direção d
	var e:MeshInstance3D=fl[i]; var up:=Vector3.UP if absf(d.y)<.95 else Vector3.RIGHT; var z:=d.cross(up).normalized().rotated(d,PI*.5*(i%2)+randf_range(-.5,.5)); e.global_transform=Transform3D(Basis(z.cross(d)*larg*[-1.,1.][randi()%2],d*L,z),p+d*L*.47); poe_fogo(e,tile,fo)
func poe_fogo(e:MeshInstance3D,tile:Vector2,fo:float): var m:ShaderMaterial=e.material_override; m.set_shader_parameter("quadro",Vector2.ZERO if e.get_meta("livre") else tile); m.set_shader_parameter("girado",randf()*TAU); m.set_shader_parameter("forca",fo); e.set_meta("f",fo); e.visible=true
func fumo(p:Vector3,v:Vector3,c:Color,sz:float,l:float,sobe:float,brasa:=0.): var i:=pi_; puff(p,v,c,sz,l,sobe); puffs[i][7]=brasa # fumaça acesa por dentro pelo fogo no primeiro instante
func muzzle(_no,p:Vector3,d:Vector3,arma:="ak"):
	var K:Array={"mosin":[1.45,.062,20,15.,1.],"ak":[.88,.045,9,12.,.62],"revolver":[1.15,.056,16,10.,.85]}.get(arma,[1.,.05,10,12.,.8]); var k:float=K[0]*randf_range(.82,1.18); ft=K[1]; cl_tot=ft; for e in fl: e.visible=false
	var fraco:=1. if arma!="ak" or randf()>.22 else .45 # na rajada nem todo tiro acende igual
	fl[0].global_transform=Transform3D(Basis.from_scale(Vector3.ONE*.44*k*fraco),p+d*.05); poe_fogo(fl[0],[Vector2(3,0),Vector2(0,1),Vector2(1,1),Vector2(3,1),Vector2(1,2),Vector2(2,2)][randi()%6],1.15)
	lingua(1,p,d,.62*k*fraco,.40*k*fraco,Vector2(2,0),1.); lingua(2,p,d,.54*k*fraco,.34*k*fraco,Vector2(0,2),1.)
	fl[4].global_transform=Transform3D(Basis.from_scale(Vector3.ONE*.20*k),p+d*.03); poe_fogo(fl[4],Vector2(2,1),1.6); fl[5].global_transform=Transform3D(Basis.from_scale(Vector3.ONE*1.7*k),p+d*.12); poe_fogo(fl[5],Vector2.ZERO,.55*fraco)
	var up:=Vector3.UP if absf(d.y)<.95 else Vector3.RIGHT; var z:=d.cross(up).normalized(); var vj:Vector3=G.player.velocity*.6 if G.player else Vector3.ZERO; var w:=Vector3(.35,.05,.18)+vj; var F:float=K[4]
	if arma=="mosin" or arma=="revolver": lingua(3,p-d*(.02 if arma=="mosin" else .135),z if randf()<.5 else -z,.20*k,.16*k,Vector2(2,0),.7) # escape de lado (boca ou tambor)
	gore.faiscas(p,d,int(int(K[2])*fraco),K[3])
	var c:=Color(.78,.77,.75)
	fumo(p+d*.10,d*4.2+w,Color(c.r,c.g,c.b,.78*F),.55*k,.6,.0,1.); fumo(p+d*.32,d*6.2+w,Color(c.r,c.g,c.b,.62*F),1.0*k,1.4,.10,.7); fumo(p+d*.6,d*7.5+w,Color(c.r,c.g,c.b,.42*F),1.6*k,2.4,.16,.3)
	for s:float in [-1.,1.]: fumo(p+d*.04,(z*s+up*randf_range(-.2,.5)).normalized()*randf_range(1.8,3.)+d*1.2+w,Color(c.r,c.g,c.b,.30*F),.48*k,.8,.10,.8)
	fumo(p+d*.05,d*.5+w+Vector3.UP*.12,Color(c.r,c.g,c.b,.55*F),.45*k,2.6,.20); if arma=="revolver": fumo(p-d*.13,z*1.1+Vector3.UP*.5+vj,Color(c.r,c.g,c.b,.34),.30,.7,.1,.6)
	quente=minf(quente+{"mosin":.9,"revolver":.6}.get(arma,.16),2.4)
	var h:=G.player.ray(p,Vector3.DOWN,1.5,1) if G.player else {}
	if h and h.collider.get_meta("sup","")=="terra" and randf()<.3+F*.7: for i in 2: puff(h.position+d*(.5+.7*i)+Vector3.UP*.08,d*1.9+Vector3(randfn(0,.7),.35,randfn(0,.7)),Color(.42,.36,.27,.42*F),1.1+.4*i,1.3,.05)
func fio(p:Vector3,dt:float): # depois dos tiros o cano solta um fio de fumaça que sobe torto
	if quente<=.05: return
	quente=maxf(quente-dt*.55,0.); tfio-=dt; jt+=dt
	if tfio<=0. and quente<2.2: tfio=.075; puff(p,Vector3(sin(jt*3.1)*.10,.30,cos(jt*2.3)*.10),Color(.74,.74,.75,.42*clampf(quente,0.,1.)),.10+.10*randf(),1.5,.34)
func casing(p:Vector3,v:Vector3,esc:=1.): var a:Array=cas[ci]; ci=(ci+1)%cas.size(); a[0].position=p; a[1]=v+Vector3(randf_range(-.3,.3),randf_range(-.2,.3),randf_range(-.2,.2)); a[2]=Vector3(randf_range(-25,25),randf_range(-9,9),randf_range(-25,25)); a[3]=7.; a[4]=0; a[0].scale=Vector3.ONE*esc; a[0].visible=true; var lz:=luz(); (a[0].material_override as StandardMaterial3D).albedo_color=Color(.46*lz.r+.10,.33*lz.g+.06,.13*lz.b+.015)
func _process(dt:float):
	tracos(dt)
	if ft>0.:
		ft-=dt
		for e in fl: if e.visible: (e.material_override as ShaderMaterial).set_shader_parameter("forca",float(e.get_meta("f"))*clampf(ft/cl_tot*1.6,0.,1.)); e.visible=ft>0.
	for a in puffs:
		if a[1]>0.:
			a[1]-=dt; var k:float=1.-a[1]/a[5]; a[2]*=exp(-dt*4.5); a[0].position+=a[2]*dt+Vector3(.22,a[6],.12)*dt; a[0].scale=Vector3.ONE*a[3]*lerpf(.22,1.,pow(k,.45)); var br:float=a[7]*clampf(1.-(a[5]-a[1])/.07,0.,1.); a[0].material_override.albedo_color=Color(a[4].r+br*.9,a[4].g+br*.42,a[4].b+br*.13,a[4].a*pow(1.-k,1.35)*smoothstep(0.,.06,k)); if a[1]<=0.: a[0].visible=false
	for a in las:
		if a[2]>0.: a[2]-=dt; a[1]+=Vector3(0,-9.8*dt,0); a[0].position+=a[1]*dt; a[0].rotation+=Vector3(9,5,7)*dt; if a[2]<=0.: a[0].visible=false
	for a in cas:
		if a[3]>0.:
			a[3]-=dt; if a[3]<=0.: a[0].visible=false
			if a[4]<3:
				a[1]+=Vector3(0,-9.8*dt,0); var o:Vector3=a[0].position; var n:Vector3=o+a[1]*dt
				if G.player:
					var h:=G.player.ray(o,(n-o).normalized(),maxf((n-o).length(),.012),1)
					if h: n=h.position+h.normal*.007; a[1]=(a[1] as Vector3).bounce(h.normal)*.34; a[4]+=1; a[2]*=.5; if a[4]==1: som("capsula_%d"%(1+randi()%3),n,-16. if h.collider.get_meta("sup","")=="terra" else -7.,2.)
				a[0].position=n; a[0].rotation+=a[2]*dt
