class_name Muro extends Node3D
# Muralha: quadrado de 1520 m por dentro, uns 150 m de altura (tools/muro.py), portões, holofotes, sirene e os gemidos do metal
var J:Dictionary; var ms:={}; var m:ShaderMaterial; var mh:ShaderMaterial; var mp:ShaderMaterial; var fx:Array=[]; var portas:={}; var pressa:=1.; var aberto:=0.; var alvo:=0.; var forca:=-1.; var prox:=25.; var ult:=-1; var feixes:Array=[]; var t:=0.
const DEN:=[Vector3(0,0,1),Vector3(-1,0,0),Vector3(0,0,-1),Vector3(1,0,0)] # para dentro: N, L, S, O
func malha(vb:PackedFloat32Array,ib:PackedInt32Array,r:Array)->ArrayMesh:
	var v:=PackedVector3Array(); var n:=PackedVector3Array(); var u:=PackedVector2Array(); var w:=PackedVector2Array(); var a:=int(r[0]); var q:=int(r[1]); v.resize(q); n.resize(q); u.resize(q); w.resize(q)
	for i in q: var k:=(a+i)*10; v[i]=Vector3(vb[k],vb[k+1],vb[k+2]); n[i]=Vector3(vb[k+3],vb[k+4],vb[k+5]); u[i]=Vector2(vb[k+6],vb[k+7]); w[i]=Vector2(vb[k+8],vb[k+9])
	var A:=[]; A.resize(Mesh.ARRAY_MAX); A[0]=v; A[1]=n; A[Mesh.ARRAY_TEX_UV]=u; A[Mesh.ARRAY_TEX_UV2]=w; A[Mesh.ARRAY_INDEX]=ib.slice(int(r[2]),int(r[2])+int(r[3])); var o:=ArrayMesh.new(); o.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,A); return o
func lugar(l:int,s:=0.)->Transform3D: # lado e posição ao longo dele; x corre pela parede, z aponta para dentro
	var d:Vector3=DEN[l]; var x:=Vector3.UP.cross(d); return Transform3D(Basis(x,Vector3.UP,d),-d*float(J.f)+x*s)
func peca(n:String,x:Transform3D,mat:Material=null,a:=0.,b:=0.)->MeshInstance3D:
	var e:=MeshInstance3D.new(); e.mesh=ms[n]; e.material_override=mat if mat else m; e.cast_shadow=0; e.transform=x; e.visibility_range_begin=a; e.visibility_range_end=b; add_child(e); return e
func caixa(x:Transform3D,c:Vector3,s:Vector3,sup:="concreto")->StaticBody3D:
	var b:=StaticBody3D.new(); b.set_meta("sup",sup); var q:=CollisionShape3D.new(); var f:=BoxShape3D.new(); f.size=s; q.shape=f; q.position=c; b.add_child(q); b.transform=x; add_child(b); return b
func _ready():
	J=JSON.parse_string(FileAccess.get_file_as_string("res://w/muro.json")); var by:=FileAccess.get_file_as_bytes("res://w/muro.bin"); var nb:=int(J.nv)*40; var vb:=by.slice(0,nb).to_float32_array(); var ib:=by.slice(nb).to_int32_array()
	set_meta("n","muralha"); m=ShaderMaterial.new(); m.shader=G.shader("muro"); m.render_priority=41; var TX:={"tc":"muro_c","tm":"muro_m","td":"muro_d","dn":"muro_dn","nz":"noise_n","tnum":"muro_num"}
	for k in TX: m.set_shader_parameter(k,G.tex(TX[k]))
	m.set_shader_parameter("pg",Vector2(J.port[0][3],J.port[1][3])); var th:=G.tex("hera_p_a")
	if th: mh=ShaderMaterial.new(); mh.shader=G.shader("muro_h"); mh.render_priority=37; mh.set_shader_parameter("ta",th); mh.set_shader_parameter("nz",G.tex("noise_n"))
	for n in J.malha: if int(J.malha[n][1])>0: ms[n]=malha(vb,ib,J.malha[n])
	for q in J.ped:
		var x:=lugar(int(q[0])); peca(q[1],x,null,0.,300.); peca(q[1]+"_l",x,null,300.,0.)
		if mh and ms.has(q[1]+"_h"): peca(q[1]+"_h",x,mh)
	var esp:=float(J.esp)
	for q in J.lajes: # colisão de cada placa
		var y0:=float(q[5])-8.; var y1:=float(q[3]); var z1:=float(q[4]); caixa(lugar(int(q[0])),Vector3((q[1]+q[2])*.5,(y0+y1)*.5,(z1-esp)*.5),Vector3(q[2]-q[1],y1-y0,z1+esp))
	for p in J.port:
		var x:=lugar(int(p[0]),float(p[1])); var y:=float(p[3]); var vx:=float(J.vx); var h:=float(J.alt); peca("p"+p[2],x)
		caixa(x,Vector3(0,y-4.96,-26),Vector3(2*vx+2,10,72)); caixa(x,Vector3(0,y+h*.5,-55),Vector3(2*vx,h,6),"metal"); var L:=[]
		for s in [["e",-1.],["d",1.]]:
			var b:=caixa(x,Vector3(s[1]*(vx+1)*.5,y+h*.5,-2),Vector3(vx+.9,h,3.4),"metal"); var e:=peca("f"+p[2]+s[0],Transform3D.IDENTITY); remove_child(e); b.add_child(e); L.append([b,s[1],x])
		portas[p[2]]=L
	for q in J.vig: peca("vigia",lugar(int(q[0]),float(q[1]))*Transform3D(Basis.IDENTITY,Vector3(0,q[2],0)))
	if G.tex("muro_p") and FileAccess.file_exists("res://w/muro_p.bin"): escombros()
	luzes()
func escombros(): # peças escaneadas do Fab ao pé da muralha
	mp=ShaderMaterial.new(); mp.shader=G.shader("muro_p"); mp.render_priority=36; mp.set_shader_parameter("tp",G.tex("muro_p")); mp.set_shader_parameter("nz",G.tex("noise_n")); var D:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://w/muro_p.json")); var f:=FileAccess.get_file_as_bytes("res://w/muro_p.bin").to_float32_array(); var xs:={}
	for q in J.pecas:
		var s:=Vector3(q[7],q[8],q[9]); var y:float=q[2]; if y<-900.: y=G.world.h(q[1],q[3])-s.y*.12
		var b:=Basis.from_euler(Vector3(q[5],q[4],q[6]))*Basis.from_scale(s); var x:=Transform3D(b,Vector3(q[1],y,q[3])); if not xs.has(q[0]): xs[q[0]]=[]
		xs[q[0]].append(x)
	for n in xs:
		var r:Array=D[n]; var v:=PackedVector3Array(); var nn:=PackedVector3Array(); var u:=PackedVector2Array(); var a:=int(r[0]); var c:=int(r[1]); v.resize(c); nn.resize(c); u.resize(c)
		for i in c: var k:=(a+i)*8; v[i]=Vector3(f[k],f[k+1],f[k+2]); nn[i]=Vector3(f[k+3],f[k+4],f[k+5]); u[i]=Vector2(f[k+6],f[k+7])
		var st:=SurfaceTool.new(); var A:=[]; A.resize(Mesh.ARRAY_MAX); A[0]=v; A[1]=nn; A[Mesh.ARRAY_TEX_UV]=u; var t0:=ArrayMesh.new(); t0.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,A); st.create_from(t0,0); st.index(); var im:=ImporterMesh.new(); im.add_surface(Mesh.PRIMITIVE_TRIANGLES,st.commit().surface_get_arrays(0)); im.generate_lods(60.,60.,[]); var me:=im.get_mesh(); var cel:={}
		for x in xs[n]: var z:=Vector2i(floori(x.origin.x/250.),floori(x.origin.z/250.)); cel.get_or_add(z,[]).append(x)
		var sh:=me.create_convex_shape(true,true)
		for z in cel: var o:=(G.world as World).mm(me,cel[z],[],self); o.material_override=mp; o.lod_bias=.6; o.visibility_range_end=420.
		for x in xs[n]:
			colide(sh,x)
func colide(sh:ConvexPolygonShape3D,x:Transform3D):
	var b:=StaticBody3D.new(); b.set_meta("sup","concreto"); var q:=CollisionShape3D.new(); var c:=ConvexPolygonShape3D.new(); var p:=sh.points
	for i in p.size(): p[i]=x.basis*p[i]
	c.points=p; q.shape=c; b.add_child(q); b.position=x.origin; add_child(b)
func cone()->ArrayMesh: # feixe: tronco aberto de 1 m de comprimento em -z
	var v:=PackedVector3Array(); var n:=PackedVector3Array(); var u:=PackedVector2Array(); var ix:=PackedInt32Array()
	for j in 2:
		for i in 25: var a:=i/24.*TAU; var r:=.005 if j==0 else .062; v.append(Vector3(cos(a)*r,sin(a)*r,-float(j))); n.append(Vector3(cos(a),sin(a),0)); u.append(Vector2(i/24.,j))
	for i in 24: ix.append_array([i,i+1,i+25,i+1,i+26,i+25])
	var A:=[]; A.resize(Mesh.ARRAY_MAX); A[0]=v; A[1]=n; A[Mesh.ARRAY_TEX_UV]=u; A[Mesh.ARRAY_INDEX]=ix; var o:=ArrayMesh.new(); o.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,A); return o
func luzes(): # holofotes nas vigias da crista e sobre os portões, varrendo o vale
	var c:=cone(); var mt:=ShaderMaterial.new(); mt.shader=G.shader("feixe"); mt.render_priority=110; mt.set_shader_parameter("nz",G.tex("noise_n")); var i:=0; var F:=[]
	for q in J.vig: F.append([lugar(int(q[0]),float(q[1])),float(q[2])+7.5,-6.])
	for p in J.port: F.append([lugar(int(p[0]),float(p[1])),float(p[3])+float(J.alt)+6.,3.])
	var ponto:=[]
	for f in F:
		var x:Transform3D=f[0]; ponto.append(x*Transform3D(Basis.IDENTITY,Vector3(0,f[1],f[2]+.6)))
		if i%2==0 or i>=F.size()-2: var e:=MeshInstance3D.new(); e.mesh=c; e.material_override=mt; e.cast_shadow=0; e.position=x*Vector3(0,f[1],f[2]); add_child(e); feixes.append([e,x.basis.z,float(i)*1.7]); e.extra_cull_margin=300.
		i+=1
	var q:=QuadMesh.new(); q.size=Vector2(4,4); var mb:=ShaderMaterial.new(); mb.shader=G.shader("lampada"); mb.render_priority=111; var xs:=ponto
	for p in J.port:
		for s in [-1.,1.]: xs.append(lugar(int(p[0]),float(p[1]))*Transform3D(Basis.IDENTITY,Vector3(s*(float(J.vx)+4.),float(p[3])+9.4,8.4)))
	for v in J.vig: xs.append(lugar(int(v[0]),float(v[1]))*Transform3D(Basis.IDENTITY,Vector3(3.55,float(v[2])+17.2,-12.6)))
	var o:=(G.world as World).mm(q,xs,[],self); o.material_override=mb; o.extra_cull_margin=60.
func noite()->float: return float(G.env_now[7]) if G.env_now.size()>7 else 0.
func pela_hora()->bool: var m_=G.hud.m; return m_!=null and m_.playing and (m_.hour>=21. or m_.hour<4.) # abre às 21 h, começa a fechar às 4 h
func abre(v:float): forca=v # -1 volta a seguir a noite
func _process(dt:float):
	t+=dt; var n:=noite(); var c:=get_viewport().get_camera_3d(); if c==null: return
	var na:=(1. if pela_hora() else 0.) if forca<0. else forca; var rit:=pressa*(.4 if na<.5 and forca<0. else 1.) # de manhã fecha devagar: das 4 às 5
	if na!=alvo:
		alvo=na
		for p in J.port: var x:=lugar(int(p[0]),float(p[1])); som("muro_sirene" if alvo>.5 else "muro_bate",x*Vector3(0,float(p[3])+90,12),6.,130.); som("muro_portao",x*Vector3(0,float(p[3])+16,4),8.,60.)
	if absf(aberto-alvo)>.0005:
		aberto=move_toward(aberto,alvo,dt*rit/30.); var s:=smoothstep(0.,1.,clampf((aberto-.12)/.88,0.,1.))*float(J.vx)*.97
		for k in portas:
			for q in portas[k]: (q[0] as Node3D).transform=(q[2] as Transform3D)*Transform3D(Basis.IDENTITY,Vector3(q[1]*s,0,0))
	var melhor:=1e9; var fe:=Vector4.ZERO
	for q in feixes:
		var e:MeshInstance3D=q[0]; e.visible=n>.08; if not e.visible: continue
		var f:float=q[2]; var d:=(q[1] as Vector3).rotated(Vector3.UP,sin(t*.11+f)*.75+sin(t*.047+f*2.)*.25); d=(d+Vector3.DOWN*(.40+.16*sin(t*.083+f*1.3))).normalized(); var o:=e.position; var L:=640.; var p:=o
		for i in 60: # onde o facho toca o chão
			p=o+d*(40.+i*10.); if p.y<maxf(G.world.h(p.x,p.z),0.): L=40.+i*10.; break
		e.basis=Basis.looking_at(d,Vector3.UP)*Basis.from_scale(Vector3(L,L,L)); var dc:=p.distance_to(c.global_position); if dc<melhor: melhor=dc; fe=Vector4(p.x,p.y,p.z,L*.062)
	RenderingServer.global_shader_parameter_set("g_hol",fe if n>.08 else Vector4(0,0,0,0))
	prox-=dt; if prox<0.: prox=randf_range(55.,150.); geme()
func geme(): # um gemido de metal vem de algum ponto da muralha, abafado pela distância; às vezes outro responde
	var i:=randi()%5; if i==ult: i=(i+1)%5
	ult=i; var a:=randi()%4; som("muro_%d"%i,lugar(a,randf_range(-600,600))*Vector3(0,randf_range(40,120),4),randf_range(-1.,4.),170.)
	if randf()<.35: get_tree().create_timer(randf_range(5.,11.)).timeout.connect(func(): som("muro_%d"%((ult+2)%5),lugar((a+randi_range(1,3))%4,randf_range(-600,600))*Vector3(0,90,4),-3.,170.))
func som(n:String,p:Vector3,v:float,u:float):
	var s:=G.snd(n); if s==null: return
	var a:=AudioStreamPlayer3D.new(); a.stream=s; a.bus=&"Ambiente"; a.unit_size=u; a.volume_db=v; a.max_db=6.; a.pitch_scale=randf_range(.93,1.05); a.max_distance=0.; a.attenuation_filter_cutoff_hz=9000.; add_child(a); a.global_position=p; a.play(); a.finished.connect(a.queue_free)
