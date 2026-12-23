class_name FX extends Node3D
# Efeitos: clarão irregular de 1-2 quadros, fumaça que fica, cápsulas, poeira, lascas, sangue, furos.
var puffs:Array=[]; var pi_:=0; var holes:Array=[]; var hi:=0; var fl:Array=[]; var ft:=0.; var cas:Array=[]; var ci:=0; var las:Array=[]; var li:=0; var fum:Array=[]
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
	for i in 34: puffs.append([quad(fum[i%3],true),0.,Vector3.ZERO,1.,Color.WHITE,1.,0.])
	for i in 48: var e:=quad(fum[1],false); e.material_override.albedo_color=Color(.03,.028,.025,.95); holes.append(e)
	for i in 3: fl.append([quad(tex_fogo(i,false),true,true),quad(tex_fogo(i+9,true),false,true),quad(tex_fogo(i+4,true),false,true)])
	var cm:=CylinderMesh.new(); cm.top_radius=.0052; cm.bottom_radius=.0058; cm.height=.045; cm.radial_segments=7; cm.rings=1; var mt:=StandardMaterial3D.new(); mt.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED; mt.albedo_color=Color(.46,.33,.13); mt.disable_fog=true
	for i in 16: var e:=MeshInstance3D.new(); e.mesh=cm; e.material_override=mt; e.cast_shadow=0; e.visible=false; e.physics_interpolation_mode=PHYSICS_INTERPOLATION_MODE_OFF; add_child(e); cas.append([e,Vector3.ZERO,Vector3.ZERO,0.,0])
	var bm:=BoxMesh.new(); bm.size=Vector3(.012,.007,.02)
	for i in 28: var e:=MeshInstance3D.new(); e.mesh=bm; var k:=mt.duplicate(); e.material_override=k; e.cast_shadow=0; e.visible=false; e.physics_interpolation_mode=PHYSICS_INTERPOLATION_MODE_OFF; add_child(e); las.append([e,Vector3.ZERO,0.])
func luz()->Color: # cor ambiente para a fumaça não brilhar no escuro
	if G.env_now.is_empty(): return Color.WHITE
	var a:Vector3=G.env_now[1]*.75+G.env_now[0]*.12; a*=float(G.env_now[5])*1.5; return Color(minf(a.x,1.),minf(a.y,1.),minf(a.z,1.))
func puff(p:Vector3,v:Vector3,c:Color,sz:float,l:=.55,sobe:=0.):
	var a:Array=puffs[pi_]; pi_=(pi_+1)%puffs.size(); a[1]=l; a[2]=v; a[3]=sz; var k:=luz(); a[4]=Color(c.r*k.r,c.g*k.g,c.b*k.b,c.a); a[5]=l; a[6]=sobe; a[0].position=p; a[0].visible=true; a[0].material_override.albedo_color=Color(0,0,0,0)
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
func blood(p:Vector3,n:Vector3): puff(p,n*.8,Color(.30,.025,.02,.9),.35,.4); puff(p,-n*2.4+Vector3.UP*.3,Color(.22,.015,.012,.7),.5,.45)
func muzzle(_no,p:Vector3,d:Vector3,arma:="ak"):
	ft=.034; var S:Array=fl[randi()%fl.size()]; var k:float={"mosin":1.25,"ak":.85,"revolver":1.05}.get(arma,1.)*randf_range(.85,1.15); for a in fl: for q in a: q.visible=false
	S[0].position=p+d*.03; S[0].scale=Vector3.ONE*.20*k; S[0].visible=true; var up:=Vector3.UP if absf(d.y)<.95 else Vector3.RIGHT; var z:=d.cross(up).normalized(); var L:=.46*k
	for i in 2: var zz:=z.rotated(d,PI*.5*i+randf()*.6); var q:MeshInstance3D=S[1+i]; q.global_transform=Transform3D(Basis(d*L,zz.cross(d)*L*.42,zz),p+d*L*.5); q.visible=true
	var w:=Vector3(.35,.05,.18); var g:=Color(.80,.80,.80)
	puff(p+d*.12,d*3.2+w,Color(g.r,g.g,g.b,.42*k),.55*k,.55); puff(p+d*.3,d*4.6+w,Color(g.r,g.g,g.b,.26*k),.95*k,1.3,.10); puff(p+d*.05,d*.5+w*.7+Vector3.UP*.12,Color(g.r,g.g,g.b,.30*k),.32*k,1.9,.14); if arma=="revolver": puff(p-d*.13,z*.8+Vector3.UP*.4,Color(g.r,g.g,g.b,.3),.25,.5)
	var h:=G.player.ray(p,Vector3.DOWN,1.1,1) if G.player else {}
	if h and h.collider.get_meta("sup","")=="terra": puff(h.position+d*.6+Vector3.UP*.1,d*1.6+Vector3.UP*.2,Color(.42,.36,.27,.5),1.1,1.1)
func casing(p:Vector3,v:Vector3,esc:=1.): var a:Array=cas[ci]; ci=(ci+1)%cas.size(); a[0].position=p; a[1]=v+Vector3(randf_range(-.3,.3),randf_range(-.2,.3),randf_range(-.2,.2)); a[2]=Vector3(randf_range(-25,25),randf_range(-9,9),randf_range(-25,25)); a[3]=7.; a[4]=0; a[0].scale=Vector3.ONE*esc; a[0].visible=true
func _process(dt:float):
	if ft>0.:
		ft-=dt; if ft<=0.: for a in fl: for q in a: q.visible=false
	for a in puffs:
		if a[1]>0.:
			a[1]-=dt; var k:float=1.-a[1]/a[5]; a[2]*=exp(-dt*4.5); a[0].position+=a[2]*dt+Vector3(.22,a[6],.12)*dt; a[0].scale=Vector3.ONE*a[3]*lerpf(.22,1.,pow(k,.45)); a[0].material_override.albedo_color=Color(a[4].r,a[4].g,a[4].b,a[4].a*pow(1.-k,1.6)*smoothstep(0.,.06,k)); if a[1]<=0.: a[0].visible=false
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
