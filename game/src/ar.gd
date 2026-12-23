class_name Ar extends Node3D
# O ar do mundo: poeira, folhas, papel, moscas, fumaça, cinza e bruma. Só visual e só deste jogador. Um desenho por família, movimento no vértice (s/ar*.gdshader).
# Quantidade: G.cfg.part ("Partículas" no menu gráfico; 0 desliga tudo). Texturas: tools/ar_tex.py
const N:={"po":2400,"cinza":800,"folha":5200,"lixo":26,"inseto":120,"fumo":64,"coluna":3,"bruma":80}
const Q:=64; const CEL:=.75 # mapa do que está por cima (48 m, anda com o jogador): é ele que impede folha dentro de casa e pólen atravessando o telhado
var f:={}; var ligado:=true; var topo:PackedFloat32Array; var dono:PackedInt32Array; var timg:Image; var ttex:ImageTexture; var ordem:PackedInt32Array; var oi:=0; var suja:=false; var falta:=Q*Q; var rq:PhysicsRayQueryParameters3D
var vd:=Vector4.ZERO; var forca:=0.; var ti:=0.; var corpos:=PackedVector3Array(); var lamp:=PackedVector3Array(); var foco:Array=[]; var col:Array=[]; var zum:AudioStreamPlayer3D; var zq:=0.; var esc_ins:=[]; var esc_fum:=[]; var ms:=0.
func _ready():
	var t0:=Time.get_ticks_usec(); physics_interpolation_mode=Node.PHYSICS_INTERPOLATION_MODE_OFF
	topo.resize(Q*Q*2); topo.fill(9999.); dono.resize(Q*Q*2); dono.fill(1<<30); timg=Image.create_from_data(Q,Q,false,Image.FORMAT_RGF,topo.to_byte_array()); ttex=ImageTexture.create_from_image(timg); rq=PhysicsRayQueryParameters3D.create(Vector3.ZERO,Vector3.ZERO,1)
	var L:=range(Q*Q); L.sort_custom(func(a:int,b:int): return Vector2(a%Q-Q/2,a/Q-Q/2).length_squared()<Vector2(b%Q-Q/2,b/Q-Q/2).length_squared()); ordem=PackedInt32Array(L) # de perto para longe
	acha(); var de:=densidade(); var qd:=QuadMesh.new()
	for k:String in N:
		var malha:Mesh=qd
		match k:
			"folha": malha=chapa(2,1,true)
			"lixo": malha=chapa(5,5,true)
			"coluna": malha=chapa(1,18,false)
			"bruma": malha=chapa(8,2,false)
		var m:=ShaderMaterial.new(); m.shader=G.shader("ar_"+{"cinza":"po","lixo":"folha"}.get(k,k)); m.render_priority={"coluna":101,"bruma":102,"fumo":103,"inseto":104,"po":105,"cinza":105}.get(k,0)
		for u in [["hm",G.hm],["lt",G.lts],["topo",ttex],["de",de],["nz",G.tex("noise_n")],["ta",G.tex("ar_fumo_a" if k=="fumo" else "ar_folha_a")]]: m.set_shader_parameter(u[0],u[1])
		if k=="cinza": m.set_shader_parameter("cinza",1.); m.set_shader_parameter("cx",Vector3(18,9,18))
		if k=="lixo": m.set_shader_parameter("lixo",1.); m.set_shader_parameter("cx",64.)
		f[k]=faz(malha,k,m)
	for i in col.size(): f.coluna.multimesh.set_instance_transform(i,Transform3D(Basis(),col[i][0])); f.coluna.multimesh.set_instance_custom_data(i,Color(fmod(col[i][0].x*.137,1.),col[i][1],col[i][2],0))
	f.coluna.multimesh.visible_instance_count=col.size()
	zum=AudioStreamPlayer3D.new(); zum.stream=G.snd("moscas_loop"); zum.bus=&"Ambiente"; zum.unit_size=.9; zum.max_distance=9.; zum.volume_db=-60.; zum.attenuation_filter_cutoff_hz=6000.; add_child(zum); ms=(Time.get_ticks_usec()-t0)/1000.
func faz(malha:Mesh,k:String,m:ShaderMaterial)->MultiMeshInstance3D:
	var r:=RandomNumberGenerator.new(); r.seed=k.hash(); var n:int=N[k]; var mm:=MultiMesh.new(); mm.transform_format=MultiMesh.TRANSFORM_3D; mm.use_custom_data=true; mm.mesh=malha; mm.instance_count=n
	for i in n: # semente w em ordem: diminuir a quantidade tira sempre as últimas
		var z:=0.
		if k=="po": z=float(i%2)
		elif k=="folha": z=1. if i%4==0 else 0.
		mm.set_instance_transform(i,Transform3D(Basis(),Vector3(r.randf(),r.randf(),r.randf()))); mm.set_instance_custom_data(i,Color(r.randf(),r.randf(),z,r.randf()))
	RenderingServer.multimesh_set_physics_interpolated(mm.get_rid(),false)
	var o:=MultiMeshInstance3D.new(); o.multimesh=mm; o.material_override=m; o.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; o.custom_aabb=AABB(Vector3(-900,-100,-900),Vector3(1800,500,1800)); o.physics_interpolation_mode=Node.PHYSICS_INTERPOLATION_MODE_OFF; o.visible=false; add_child(o); return o
func chapa(nx:int,ny:int,deitada:bool)->ArrayMesh: # retângulo repartido, de -.5 a .5
	var v:=PackedVector3Array(); var uv:=PackedVector2Array(); var ix:=PackedInt32Array()
	for j in ny+1:
		for i in nx+1: var u:=Vector2(float(i)/nx,float(j)/ny); uv.append(u); v.append(Vector3(u.x-.5,0,u.y-.5) if deitada else Vector3(u.x-.5,u.y,0))
	for j in ny:
		for i in nx: var a:=j*(nx+1)+i; ix.append_array([a,a+nx+1,a+1,a+1,a+nx+1,a+nx+2])
	var A:=[]; A.resize(Mesh.ARRAY_MAX); A[0]=v; A[Mesh.ARRAY_TEX_UV]=uv; A[Mesh.ARRAY_INDEX]=ix; var m:=ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,A); return m
func acha(): # lê do mapa onde há corpo, tambor aceso, destroço e poste: se world.json mudar, isto acompanha
	var w:World=G.world; var ruina:Array[Vector3]=[]
	for p:Array in w.W.props:
		var n:String=p[0]; var v:=Vector3(p[1],p[2],p[3])
		if n.begins_with("morto") or n.begins_with("corpo_"): corpos.append(v)
		elif n=="barrel_stove": foco.append([v+Vector3(0,.84,0),1.,1.])
		elif n=="heli": foco.append([v+Vector3(0,1.1,0),.8,.25]); col.append([v+Vector3(0,1,0),130.,1.])
		elif n=="sucata2": foco.append([v+Vector3(0,.75,0),.55,0.])
		elif n=="c_escombro": ruina.append(v)
	for a in [Vector2(500,120),Vector2(-60,310)]: # uma casa caída perto de cada um destes pontos ainda fumega
		var b:=Vector3.INF; var bd:=140.
		for v in ruina: var d:=Vector2(v.x,v.z).distance_to(a); if d<bd: bd=d; b=v
		if b!=Vector3.INF and col.size()<int(N.coluna): col.append([b,105.,.9]); foco.append([b+Vector3(0,.9,0),.7,0.])
	var luz:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://w/luz.json"))
	for a:Array in luz.halo: if a[3]>.9: lamp.append(Vector3(a[0],a[1],a[2]))
func densidade()->ImageTexture: # r: copa de árvore de folha · g: folha espalhada em volta · b: cidade (papel) · a: bruma
	const D:=512; const S:=World.S; var w:World=G.world; var R:=PackedByteArray(); R.resize(D*D); var B:=PackedByteArray(); B.resize(128*128)
	for t:Array in w.W.trees:
		var n:String=t[0]; if n!="isl1" and n!="isl2" and n!="small": continue
		var fo:=(.55+.45*float(t[6]))*(1. if n!="small" else .85); var u:=(float(t[1])/S+.5)*D; var v:=(float(t[3])/S+.5)*D
		for j in range(-1,3):
			for i in range(-1,3):
				var x:=int(u)+i; var y:=int(v)+j; if x<0 or y<0 or x>=D or y>=D: continue
				var a:=clampf(1.35-Vector2(x+.5-u,y+.5-v).length()/(1.15*float(t[5])),0.,1.)*fo; var q:=y*D+x; R[q]=maxi(R[q],int(a*255.))
	for p:Array in w.W.props:
		var n:String=p[0]; if not n.begins_with("c_") and n!="trashbag" and n!="trashcan": continue
		var u:=(float(p[1])/S+.5)*128.; var v:=(float(p[3])/S+.5)*128.; var fo:=.42 if n.begins_with("c_") else .22
		for j in range(-1,3):
			for i in range(-1,3):
				var x:=int(u)+i; var y:=int(v)+j; if x<0 or y<0 or x>127 or y>127: continue
				var q:=y*128+x; B[q]=mini(255,B[q]+int(255.*fo*clampf(1.-Vector2(x+.5-u,y+.5-v).length()/1.9,0.,1.)))
	var ir:=Image.create_from_data(D,D,false,Image.FORMAT_R8,R); var ig:=ir.duplicate() as Image; ig.resize(110,110,Image.INTERPOLATE_TRILINEAR); ig.resize(D,D,Image.INTERPOLATE_CUBIC); var ib:=Image.create_from_data(128,128,false,Image.FORMAT_R8,B); ib.resize(D,D,Image.INTERPOLATE_CUBIC)
	var A:=PackedByteArray(); A.resize(128*128) # baixada: mais baixo que a média de 60 m em volta; mata fechada e margem somam
	for j in 128:
		for i in 128:
			var x:=(i+.5)/128.*S-S*.5; var z:=(j+.5)/128.*S-S*.5; var h0:=w.h(x,z); var me:=0.
			for q in 6: me+=w.h(x+cos(q*1.047)*60.,z+sin(q*1.047)*60.)/6.
			var g:=G.gimg.get_pixel(int((i+.5)/128.*G.gimg.get_width()),int((j+.5)/128.*G.gimg.get_height())); A[j*128+i]=int(255.*clampf(clampf((me-h0)*.14,-.35,.6)+g.b*.45+.16+(.35 if h0<3. and h0>-1. else 0.),0.,1.))
	var ia:=Image.create_from_data(128,128,false,Image.FORMAT_R8,A); ia.resize(D,D,Image.INTERPOLATE_CUBIC); var pr:=ir.get_data(); var pg:=ig.get_data(); var pb:=ib.get_data(); var pa:=ia.get_data(); var o:=PackedByteArray(); o.resize(D*D*4)
	for i in D*D: o[i*4]=pr[i]; o[i*4+1]=mini(255,int(pg[i]*3.)+pb[i]/3+85); o[i*4+2]=pb[i]; o[i*4+3]=pa[i]
	return ImageTexture.create_from_image(Image.create_from_data(D,D,false,Image.FORMAT_RGBA8,o))
func mede(c:Vector3): # raios de cima para baixo, com tempo contado por quadro, de perto para longe
	var ss:=get_world_3d().direct_space_state; var w:World=G.world; var cx:=floori(c.x/CEL); var cz:=floori(c.z/CEL); var fez:=0; var viu:=0; var t0:=Time.get_ticks_usec(); var teto_us:=2500 if falta>15 else 700; var sd:=Vector3(-.78,.455,.43).normalized()
	while viu<(1400 if falta>0 else 500) and Time.get_ticks_usec()-t0<teto_us:
		var q:=ordem[oi]; oi+=1; viu+=1
		if oi>=Q*Q: oi=0
		var ix:=cx+q%Q-Q/2; var iz:=cz+q/Q-Q/2; var s:=posmod(iz,Q)*Q+posmod(ix,Q)
		if dono[s*2]==ix and dono[s*2+1]==iz: continue
		dono[s*2]=ix; dono[s*2+1]=iz; suja=true; fez+=1; var x:=(ix+.5)*CEL; var z:=(iz+.5)*CEL; var g:=w.h(x,z); rq.from=Vector3(x,g+32.,z); rq.to=Vector3(x,g-.3,z); var r:=ss.intersect_ray(rq); var y:float=r.position.y if r else g; topo[s*2]=y; var so:=0.
		if y-g>1.8: # coberto: quanto sol entra de lado aqui?
			for a in [.5,1.1,1.8]: rq.from=Vector3(x,g+a+.4,z); rq.to=rq.from+sd*26.; fez+=1; if ss.intersect_ray(rq).is_empty(): so+=.34
		topo[s*2+1]=so
	falta=fez
	if suja: suja=false; timg.set_data(Q,Q,false,Image.FORMAT_RGF,topo.to_byte_array()); ttex.update(timg)
func perto(L:PackedVector3Array,c:Vector3,r:float,n:int)->Array:
	var o:=[]
	for v in L: var d:=v.distance_squared_to(c); if d<r*r: o.append([d,v])
	o.sort_custom(func(a,b): return a[0]<b[0]); return o.slice(0,n).map(func(a): return a[1])
func vagas(antes:Array,agora:Array,n:int)->Array: # quem já tinha vaga continua nela: nada pula de lugar
	var o:=[]; for i in n: o.append(antes[i] if i<antes.size() and antes[i] in agora else null)
	for v in agora: if not v in o: var j:=o.find(null); if j>=0: o[j]=v
	return o
func manha()->float: # quanto de bruma o clima pede
	var lz:=int(G.cfg.luz); if lz>0: return {2:1.,3:.25,5:.35,6:.8,10:.85,11:.75}.get(lz,0.)
	var h:float=get_parent().hour; return maxf(maxf(1.-smoothstep(6.5,9.2,h),smoothstep(18.,20.5,h)*.8)*(1.-.6*get_parent().rain),0.)
func _process(dt:float):
	var cam:=get_viewport().get_camera_3d(); var on:bool=ligado and float(G.cfg.part)>.01 and is_instance_valid(G.player) and cam!=null and get_parent().playing
	if not on:
		for k in f: f[k].visible=false
		zum.volume_db=-60.; zum.stream_paused=true; return
	var c:=cam.global_position; var ve:float=G.env_now[8] if G.env_now.size() else .8; var raj:=pow(.5+.5*sin(G.tm*.31)*sin(G.tm*.173+1.3),2.)*1.5; var fo:=ve*(.35+raj) # rajadas: o vento não é constante
	vd.x+=-.95*fo*.75*dt; vd.y+=-.31*fo*.75*dt; vd.z+=dt*(.015+.34*maxf(fo-.45,0.)); vd.w=fo; forca=move_toward(forca,manha(),dt*.25); var no:=G.night; var mo:float=G.env_now[6] if G.env_now.size() else 0.
	mede(c)
	var q:float=clampf(G.cfg.part,0.,1.6)/1.6; var base:=Vector2(c.x,c.z).distance_to(Vector2(-300,-440))
	mostra("po",q if mo<.95 else 0.); mostra("cinza",q if base<165. else 0.); mostra("folha",q); mostra("lixo",minf(q*1.6,1.)); mostra("bruma",minf(q*1.5,1.) if forca>.01 and q>.12 else 0.); f.coluna.visible=c.y<900.; f.bruma.material_override.set_shader_parameter("forca",forca*.46)
	for k in f: f[k].material_override.set_shader_parameter("vd",vd); f[k].material_override.set_shader_parameter("alt",float(G.vp.size.y))
	ti-=dt
	if ti<=0.:
		ti=.35; var ag:=perto(corpos,c,13.,6)+(perto(lamp,c,38.,6) if no>.35 else []); esc_ins=vagas(esc_ins,ag,12); var mm:MultiMesh=f.inseto.multimesh; var nv:=0
		for i in 12:
			var v:Variant=esc_ins[i]
			for j in 10:
				var id:=i*10+j; var a:=0.
				if v!=null: nv+=1; a=1.; mm.set_instance_transform(id,Transform3D(Basis(),v))
				mm.set_instance_custom_data(id,Color(fmod(id*.618,1.),1. if v!=null and lamp.has(v) else 0.,a,fmod(id*.317+j*.1,1.)))
		f.inseto.visible=nv>0; f.inseto.material_override.set_shader_parameter("k",clampf(q*1.6,.35,1.))
		var F:=foco.filter(func(a): return a[0].distance_to(c)<62.); F.sort_custom(func(a,b): return a[0].distance_squared_to(c)<b[0].distance_squared_to(c)); esc_fum=vagas(esc_fum,F.slice(0,4),4); mm=f.fumo.multimesh
		for i in 4:
			var v:Variant=esc_fum[i]
			for j in 16:
				var tp:=0. if j<9 else (1. if j<15 else 2.); var a:=0.; var br:=0.
				if v!=null: br=v[2]; a=float(v[1]) if j<9 else br; mm.set_instance_transform(i*16+j,Transform3D(Basis(),v[0]))
				mm.set_instance_custom_data(i*16+j,Color(float(j)/9. if j<9 else fmod(j*.618,1.),tp,a,br))
		f.fumo.visible=F.size()>0
		var m:=perto(corpos,c,9.,1); zq=0. if m.is_empty() or no>.6 or mo>.6 else .5
		if m: zum.position=m[0]+Vector3.UP*.4
	var al:=db_to_linear(zum.volume_db); al=move_toward(al,zq,dt*.5); zum.volume_db=linear_to_db(maxf(al,.001)); zum.stream_paused=al<=.002
	if not zum.playing and al>.002: zum.play()
func mostra(k:String,q:float): var n:=int(ceilf(float(N[k])*q)); f[k].visible=n>0; f[k].multimesh.visible_instance_count=n
func info()->String:
	var l:=[]; var d:=0; var tr:=0
	for k in f:
		var mm:MultiMesh=f[k].multimesh; var n:=mm.visible_instance_count if mm.visible_instance_count>=0 else mm.instance_count
		if f[k].visible: d+=1; tr+=n*mm.mesh.surface_get_array_index_len(0)/3 if mm.mesh is ArrayMesh else n*2
		l.append("%s %d%s"%[k,n,"" if f[k].visible else " (off)"])
	return "AR part %.2f | %s | desenhos %d tri %d | corpos %d lampadas %d focos %d colunas %d | bruma %.2f vento %.2f teto refeito %d | criado em %.0f ms"%[G.cfg.part,", ".join(l),d,tr,corpos.size(),lamp.size(),foco.size(),col.size(),forca,vd.w,falta,ms]
