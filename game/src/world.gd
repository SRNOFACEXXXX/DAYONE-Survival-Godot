class_name World extends Node3D
# Carrega e instancia o mapa assado. Tudo em MultiMesh por célula com alcance por tamanho.
const S:=1536.; const N:=1025; const HS:=768.; const C:=64.
var H:PackedFloat32Array; var W:Dictionary; var T:Dictionary; var meta:Dictionary
var gA:Node3D; var gB:Node3D; var gC:Node3D; var gmat:Array[ShaderMaterial]=[]; var sky:MeshInstance3D; var water:MeshInstance3D
var step_ms:={}; var serra:Array=[]; var muro:Muro
const NX:=211; const NZ:=216; var nav:AStarGrid2D; var solid:PackedByteArray; var ter:StaticBody3D
func nav_load():
	solid=FileAccess.get_file_as_bytes("res://w/nav.bin"); nav=AStarGrid2D.new(); nav.region=Rect2i(-NX,-NZ,NX*2,NZ*2); nav.diagonal_mode=AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; nav.default_compute_heuristic=AStarGrid2D.HEURISTIC_OCTILE; nav.default_estimate_heuristic=AStarGrid2D.HEURISTIC_OCTILE; nav.update()
	for i in solid.size(): if solid[i]==1: nav.set_point_solid(Vector2i(i%(NX*2)-NX,i/(NX*2)-NZ))
func blocked(x:int,z:int)->bool: return absi(x)>=NX or absi(z)>=NZ or solid[(z+NZ)*NX*2+x+NX]==1
func near_free(p:Vector2i)->Vector2i:
	if not blocked(p.x,p.y): return p
	for r in range(1,5):
		for j in range(-r,r+1):
			for i in range(-r,r+1): if maxi(absi(i),absi(j))==r and not blocked(p.x+i,p.y+j): return p+Vector2i(i,j)
	return p
func find_path(a:Vector3,b:Vector3)->PackedVector2Array:
	var o:=PackedVector2Array(); if maxf(absf(a.x),absf(b.x))>NX-2 or maxf(absf(a.z),absf(b.z))>NZ-2 or a.distance_to(b)>95.: return o
	for q in nav.get_id_path(near_free(Vector2i(roundi(a.x),roundi(a.z))),near_free(Vector2i(roundi(b.x),roundi(b.z))),true): o.append(Vector2(q))
	return o
func free_near(c:Vector2)->Vector3:
	for k in 14:
		var x:=roundi(c.x+randf_range(-1,1)*k*.6); var z:=roundi(c.y+randf_range(-1,1)*k*.6)
		if absi(x)>=NX or absi(z)>=NZ:
			if absf(x)<750. and absf(z)<750. and h(x,z)>.4: return Vector3(x,h(x,z),z)
		elif not blocked(x,z): return Vector3(x,floor_y(Vector3(x,h(x,z),z)),z)
	return Vector3.INF
func floor_y(p:Vector3)->float:
	var g:=h(p.x,p.z); var q:=PhysicsRayQueryParameters3D.create(Vector3(p.x,maxf(g,p.y-.5)+2.,p.z),Vector3(p.x,g-.5,p.z),1); var r:=get_world_3d().direct_space_state.intersect_ray(q); return r.position.y if r else g
func indoor(p:Vector3)->bool: return not get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*1.8,p+Vector3.UP*9.,1)).is_empty()
func nav_bake():
	var ss:=get_world_3d().direct_space_state; var o:=PackedByteArray(); o.resize(NX*NZ*4); var q:=PhysicsShapeQueryParameters3D.new(); var s:=SphereShape3D.new(); s.radius=.3; q.shape=s; q.collision_mask=1; q.exclude=[ter.get_rid()]; var n:=0
	for j in NZ*2:
		for i in NX*2:
			var x:=float(i-NX); var z:=float(j-NZ); var g:=h(x,z); var sl:=maxf(absf(h(x+.7,z)-h(x-.7,z)),absf(h(x,z+.7)-h(x,z-.7)))/1.4; var b:=g<-.35 or sl>1.1
			if not b: q.transform=Transform3D(Basis(),Vector3(x,floor_y(Vector3(x,g,z))+.95,z)); b=ss.intersect_shape(q,1).size()>0
			o[j*NX*2+i]=1 if b else 0; n+=int(b)
	var f:=FileAccess.open("res://w/nav.bin",FileAccess.WRITE); f.store_buffer(o); f.close(); print("OK nav bloqueadas ",n," de ",o.size())
var groups:={}
func mark(n:String,from:int): groups[n]=get_children().slice(from).filter(func(o): return o is Node3D and not o is PhysicsBody3D)
func h(x:float,z:float)->float:
	var u:=clampf((x/S+.5)*1024.,0.,1023.99); var v:=clampf((z/S+.5)*1024.,0.,1023.99); var i:=int(u); var j:=int(v); u-=i; v-=j
	var a:=H[j*N+i]; var b:=H[j*N+i+1]; var c:=H[j*N+N+i]; var d:=H[j*N+N+i+1]
	return a+(b-a)*u+(c-a)*v if u+v<1. else d+(c-d)*(1.-u)+(b-d)*(1.-v)
func mato(p:Vector3)->float: # densidade do capim sob o pé
	if G.gimg==null: return 0.
	return G.gimg.get_pixel(clampi(int((p.x/S+.5)*G.gimg.get_width()),0,G.gimg.get_width()-1),clampi(int((p.z/S+.5)*G.gimg.get_height()),0,G.gimg.get_height()-1)).r
func js(p:String)->Dictionary: return JSON.parse_string(FileAccess.get_file_as_string(p))
func tick(n:String,t:int)->int: step_ms[n]=(Time.get_ticks_usec()-t)/1000; return Time.get_ticks_usec()
signal progress(f:float,s:String)
func build():
	var t:=Time.get_ticks_usec(); G.world=self
	physics_interpolation_mode=Node.PHYSICS_INTERPOLATION_MODE_OFF # nada do cenário anda: interpolado, a árvore que trocava de vaga na lista atravessava a tela
	H=FileAccess.get_file_as_bytes("res://w/height.bin").to_float32_array(); W=js("res://w/world.json"); T=js("res://w/town.json"); meta=js("res://a/props.json")
	G.hm=ImageTexture.create_from_image(Image.create_from_data(N,N,false,Image.FORMAT_RF,H.to_byte_array())); G.lt=G.raw("res://w/lm_ter.pngb"); var i2:Image=G.ltimg.duplicate(); i2.resize(1024,1024,Image.INTERPOLATE_TRILINEAR); i2.clear_mipmaps(); G.lts=ImageTexture.create_from_image(i2); G.lm=G.raw("res://w/lm_town.pngb"); G.ct=G.raw("res://w/ctrl.pngb"); G.gm=G.raw("res://w/grass.pngb"); G.nm=G.raw("res://w/nrm.pngb"); t=tick("dados",t)
	progress.emit(.2,"TERRENO"); await get_tree().process_frame; terrain(); mark("terreno",0); t=tick("terreno",t)
	ocl_g=G.args.has("grava_ocl"); progress.emit(.35,"PORTO TAUÁ"); await get_tree().process_frame; var k:=get_child_count(); town(); mark("cidade",k); t=tick("cidade",t)
	progress.emit(.6,"DESTROÇOS"); await get_tree().process_frame; k=get_child_count(); props(); mark("props",k); moveis=Moveis.new(); add_child(moveis); moveis.monta(self); t=tick("props",t)
	progress.emit(.8,"MATA"); await get_tree().process_frame; k=get_child_count(); trees(); mark("arvores",k); k=get_child_count(); grass(); mark("capim",k); k=get_child_count(); wires(); backdrop(); mark("fundo",k); k=get_child_count(); muro=Muro.new(); add_child(muro); mark("muralha",k); guarda(); if not G.args.has("semocl"): oclusao()
	t=tick("mata",t); print("MUNDO ms ",step_ms)
func mm(mesh:Mesh,xf:Array,cust:Array=[],par:Node=self)->MultiMeshInstance3D:
	var m:=MultiMesh.new(); m.transform_format=MultiMesh.TRANSFORM_3D; m.use_custom_data=true; m.use_colors=true; m.mesh=mesh; m.instance_count=xf.size()
	for i in xf.size(): m.set_instance_transform(i,xf[i]); m.set_instance_color(i,Color.WHITE); m.set_instance_custom_data(i,cust[i] if cust else Color(1,1,1))
	RenderingServer.multimesh_set_physics_interpolated(m.get_rid(),false); var o:=MultiMeshInstance3D.new(); o.multimesh=m; o.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; par.add_child(o); return o
func grid(q:int,L:=48.)->ArrayMesh:
	var v:=PackedVector3Array(); var ix:=PackedInt32Array(); var n:=q+1; var s:=L/q
	for j in n:
		for i in n: v.append(Vector3(i*s,0,j*s))
	for j in q:
		for i in q: var a:=j*n+i; ix.append_array([a,a+1,a+n,a+1,a+n+1,a+n])
	var ed:=[]; for i in n: ed.append(i)
	for sd in 4: # saia
		var b:=v.size()
		for i in n: var k:int=[i,i*n+q,q*n+(q-i),(q-i)*n][sd]; v.append(v[k]); v.append(v[k]+Vector3(0,-1,0))
		for i in q: var a:=b+i*2; ix.append_array([a,a+1,a+2,a+2,a+1,a+3])
	var A:=[]; A.resize(Mesh.ARRAY_MAX); A[0]=v; A[Mesh.ARRAY_INDEX]=ix; var m:=ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,A); return m
func terrain():
	var m:=ShaderMaterial.new(); m.shader=G.shader("terrain"); m.render_priority=20
	var D:={"hm":G.hm,"nm":G.nm,"lt":G.lt,"ct":G.ct,"gm":G.gm,"nz":G.tex("noise_n"),"a0":G.tex("g_grass_a"),"a1":G.tex("g_forest_a"),"a2":G.tex("g_dirt_a"),"a3":G.tex("g_sand_a"),"a4":G.tex("g_asphalt_a"),"n1":G.tex("g_dirt_n"),"n3":G.tex("g_rock_a"),"n4":G.tex("g_asphalt_n")}
	for k in D: m.set_shader_parameter(k,D[k])
	var lod:=[grid(32),grid(16),grid(8)]; var rg:=[[0,60],[60,132],[132,0]]; var big:=grid(16,192.); var par:={}
	for j in 8: # longe: ladrilho de 192 m substitui 16 de 48 m
		for i in 8:
			var lo:=1e9; var hi:=-1e9
			for b in range(0,129,4):
				for a in range(0,129,4): var y:=H[(j*128+b)*N+i*128+a]; lo=minf(lo,y); hi=maxf(hi,y)
			if hi<-6.: continue
			var e:=MeshInstance3D.new(); e.mesh=big; e.material_override=m; e.position=Vector3(i*192-HS,0,j*192-HS); e.custom_aabb=AABB(Vector3(0,lo-2,0),Vector3(192,hi-lo+4,192)); e.visibility_range_begin=430.; e.cast_shadow=0; add_child(e); par[Vector2i(i,j)]=e
	for j in 32:
		for i in 32:
			var o:=Vector3(i*48-HS,0,j*48-HS); var lo:=1e9; var hi:=-1e9
			for b in range(0,33,2):
				for a in range(0,33,2): var y:=H[(j*32+b)*N+i*32+a]; lo=minf(lo,y); hi=maxf(hi,y)
			if hi<-6.: continue
			for l in 3:
				var e:=MeshInstance3D.new(); e.mesh=lod[l]; e.material_override=m; e.position=o; e.custom_aabb=AABB(Vector3(0,lo-2,0),Vector3(48,hi-lo+4,48)); e.visibility_range_begin=rg[l][0]; e.visibility_range_end=rg[l][1]; e.cast_shadow=0; add_child(e); e.visibility_parent=e.get_path_to(par[Vector2i(i/4,j/4)])
	var s:=HeightMapShape3D.new(); s.map_width=N; s.map_depth=N; var q:=H.duplicate(); 
	for i in q.size(): q[i]/=1.5
	s.map_data=q; var b:=StaticBody3D.new(); ter=b; b.set_meta("sup","terra"); var c:=CollisionShape3D.new(); c.shape=s; c.scale=Vector3.ONE*1.5; b.add_child(c); add_child(b)
var ocl_v:=PackedVector3Array(); var ocl_i:=PackedInt32Array(); var ocl_c:={}
func grande(f:PackedVector3Array)->PackedVector3Array: # só pano grande de parede com as duas faces: de um lado sem desenho a vista atravessa, então ele não pode esconder nada
	var T:=[]; var o:=PackedVector3Array(); var g:={}
	for t in range(0,f.size(),3):
		var x:=(f[t+1]-f[t]).cross(f[t+2]-f[t])
		if x.length()<.12: continue
		var n:=x.normalized(); T.append([f[t],f[t+1],f[t+2],n,x.length()>=.3]); g.get_or_add(Vector3i((n*3.).round()),[]).append(T.size()-1)
	for a in T:
		if not a[4]: continue
		var n:Vector3=a[3]; var L:=[]; var c0:=Vector3i((-n*3.).round())
		for dx in range(-1,2):
			for dy in range(-1,2):
				for dz in range(-1,2): L.append_array(g.get(c0+Vector3i(dx,dy,dz),[]))
		var m:Vector3=(a[0]+a[1]+a[2])/3.; var ok:=true
		for p:Vector3 in [m,m.lerp(a[0],.75),m.lerp(a[1],.75),m.lerp(a[2],.75)]:
			var achou:=false
			for q in L:
				var u:Array=T[q]; if (u[3] as Vector3).dot(n)>-.9: continue
				var d:=(u[3] as Vector3).dot(p-(u[0] as Vector3)); if absf(d)<.004 or absf(d)>.9: continue
				var r:Vector3=p-(u[3] as Vector3)*d
				if ((u[1]-u[0]) as Vector3).cross(r-u[0]).dot(u[3])*sg>=-.02 and ((u[2]-u[1]) as Vector3).cross(r-u[1]).dot(u[3])*sg>=-.02 and ((u[0]-u[2]) as Vector3).cross(r-u[2]).dot(u[3])*sg>=-.02: achou=true; break
			if not achou: ok=false; break
		if ok: o.append(a[0]); o.append(a[1]); o.append(a[2])
	return o
const sg:=1.
var ocl_g:=false
func tapa_junta(f:PackedVector3Array,x:Transform3D):
	for t in range(0,f.size(),3):
		var k:=ocl_v.size(); ocl_v.append(x*f[t]); ocl_v.append(x*f[t+1]); ocl_v.append(x*f[t+2]); ocl_i.append(k); ocl_i.append(k+1); ocl_i.append(k+2)
var fora:=[]; var fora_o:={}; var fora_i:=0
func tapa_fora(n:String,ms:Mesh,x:Transform3D): # visto de fora, a casa inteira esconde o que está atrás, mesmo com parede de uma face só
	if not fora_o.has(n):
		var v:=PackedVector3Array(); var ix:=PackedInt32Array(); var F:=opaco(ms)
		for t in range(0,F.size(),3):
			if (F[t+1]-F[t]).cross(F[t+2]-F[t]).length()<.3: continue
			for k in 3: ix.append(v.size()); v.append(F[t+k])
		var o:=ArrayOccluder3D.new(); o.set_arrays(v,ix); fora_o[n]=[o,ms.get_aabb()]
	var e:=OccluderInstance3D.new(); e.occluder=fora_o[n][0]; e.transform=x; add_child(e); fora.append([e,(x*(fora_o[n][1] as AABB)).grow(3.5)])
func _process(_dt:float): # dentro ou encostado nela, valem só as paredes de duas faces
	var c:=get_viewport().get_camera_3d(); if c==null or fora.is_empty(): return
	var p:=c.global_position
	for a in fora:
		var v:=not (a[1] as AABB).has_point(p)
		if a[0].visible!=v: a[0].visible=v
func opaco(ms:Mesh)->PackedVector3Array:
		var F:=PackedVector3Array()
		for i in ms.get_surface_count():
			var mt:=ms.surface_get_material(i) as ShaderMaterial
			if mt==null or mt.shader!=G.shader("prop") or float(mt.get_shader_parameter("glass") if mt.get_shader_parameter("glass")!=null else 0.)>0.: continue
			var A:=ms.surface_get_arrays(i); var v:PackedVector3Array=A[0]
			for k:int in A[Mesh.ARRAY_INDEX]: F.append(v[k])
		return F
func tapa_casa(n:String,ms:Mesh,x:Transform3D):
	if not ocl_c.has(n):
		var F:=opaco(ms); ocl_c[n]=grande(F); print("TAPA %s %d de %d"%[n,ocl_c[n].size()/3,F.size()/3])
	tapa_junta(ocl_c[n],x)
func oclusao(): # o que está todo atrás de casa, morro ou muralha nem vai para a placa. As paredes saem prontas de w/ocl.bin (refazer com grava_ocl=1 depois de mexer no mapa)
	if ocl_g:
		var fo:=FileAccess.open("res://w/ocl.bin",FileAccess.WRITE); fo.store_buffer(ocl_v.to_byte_array()); fo.close()
	elif FileAccess.file_exists("res://w/ocl.bin"):
		ocl_v=FileAccess.get_file_as_bytes("res://w/ocl.bin").to_vector3_array(); ocl_i.resize(ocl_v.size())
		for i in ocl_i.size(): ocl_i[i]=i
	const P:=6; var q:=(N-1)/P+1; var base:=ocl_v.size()
	for j in q:
		for i in q:
			var lo:=1e9; var ci:=mini(i*P,N-1); var cj:=mini(j*P,N-1)
			for b in range(maxi(cj-P,0),mini(cj+P,N-1)+1,2):
				for a in range(maxi(ci-P,0),mini(ci+P,N-1)+1,2): lo=minf(lo,H[b*N+a])
			ocl_v.append(Vector3(ci*1.5-HS,lo-.25,cj*1.5-HS))
	for j in q-1:
		for i in q-1: var k:=base+j*q+i; ocl_i.append_array([k,k+1,k+q,k+1,k+q+1,k+q])
	var esp:=float(muro.J.esp)
	for l in muro.J.lajes:
		var x:=muro.lugar(int(l[0])); var y0:=float(l[5]); var y1:=float(l[3])-2.5; var z:=float(l[4])+esp*-.5
		if y1<y0+2.: continue
		var k:=ocl_v.size()
		for p in [Vector3(l[1]+.05,y0,z),Vector3(l[2]-.05,y0,z),Vector3(l[2]-.05,y1,z),Vector3(l[1]+.05,y1,z)]: ocl_v.append(x*p)
		ocl_i.append_array([k,k+1,k+2,k,k+2,k+3])
	var o:=ArrayOccluder3D.new(); o.set_arrays(ocl_v,ocl_i); var e:=OccluderInstance3D.new(); e.occluder=o; add_child(e); print("OCLUSAO triângulos ",ocl_i.size()/3); ocl_v=PackedVector3Array(); ocl_i=PackedInt32Array(); ocl_c.clear()
func town():
	for f in ResourceLoader.list_directory("res://a/build"):
		if not f.ends_with(".glb"): continue
		var m:=G.mesh("res://a/build/"+f); var fc:=PackedVector3Array()
		for i in m.get_surface_count():
			var q:String=m.surface_get_material(i).resource_name; m.surface_set_material(i,G.mat(q,"tile"))
			var A:=m.surface_get_arrays(i); var v:PackedVector3Array=A[0]; var ix:PackedInt32Array=A[Mesh.ARRAY_INDEX]
			for k in ix: fc.append(v[k])
		var e:=MeshInstance3D.new(); e.mesh=m; e.cast_shadow=0; e.lod_bias=float(G.args.get("tl",".7")); add_child(e)
		if f[0]=="d": e.visibility_range_end=62.
		elif f[0]=="i": e.visibility_range_end=75.
		else: e.visibility_range_end=VIS
		if ocl_g and f[0]!="d" and f[0]!="i": tapa_junta(grande(fc),Transform3D.IDENTITY)
		var s:=ConcavePolygonShape3D.new(); s.set_faces(fc); var c:=CollisionShape3D.new(); c.shape=s; var col:=StaticBody3D.new(); col.set_meta("sup","reboco"); add_child(col); col.add_child(c)
const PAINT:=[Color(.72,.70,.66),Color(.60,.13,.09),Color(.20,.30,.42),Color(.78,.55,.18),Color(.16,.17,.18),Color(.36,.44,.34),Color(.74,.72,.62),Color(.45,.20,.12),Color(.52,.58,.60)]
const NOCOL:=["poca","corpo_coberto","corpo_saco","morto_a","morto_b","morto_c","morto_d","morto_senta","morto_senta_b","morto_senta_c","cans","crowbar","cardboard","trashbag","fern","medbox","water","aircon","food_a","lona_a","lona_b","varal_a","varal_b","cova_a","cova_b","cova_c","fogueira","letra_s","letra_o","cartaz_a","cartaz_b","soro","freada","rastro","cinza","papeis","mala_a","mala_b","mala_c","roupas","leito"]
func alicerces(): # sapata de concreto debaixo das construções onde o terreno cai (tools/patamar.py)
	for a in W.get("alicerce",[]):
		var st:=SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var x:float=a[2]*.5; var z:float=a[3]*.5; var y:float=-a[6]; st.set_color(Color(.8,.8,.8)); var c:=[Vector3(-x,0,z),Vector3(x,0,z),Vector3(x,0,-z),Vector3(-x,0,-z)]
		for i in 4:
			var u:Vector3=c[i]; var v:Vector3=c[(i+1)%4]; var l:=u.distance_to(v)/2.4; var k:=-y/2.4; var n:=(v-u).cross(Vector3.UP).normalized()*1.; if n.dot(u+v)<0.: n=-n
			for q in [[u,0.,0.],[v,l,0.],[v+Vector3(0,y,0),l,k],[u,0.,0.],[v+Vector3(0,y,0),l,k],[u+Vector3(0,y,0),0.,k]]: st.set_normal(n); st.set_uv(Vector2(q[1],q[2])); st.add_vertex(q[0])
		for q in [c[0],c[3],c[2],c[0],c[2],c[1]]: st.set_normal(Vector3.UP); st.set_uv(Vector2(q.x,q.z)/2.4); st.add_vertex(q)
		st.generate_tangents(); var e:=MeshInstance3D.new(); e.mesh=st.commit(); e.material_override=G.mat("conc","prop"); e.cast_shadow=0; e.visibility_range_end=110.; e.position=Vector3(a[0],a[5],a[1]); e.rotation.y=a[4]; add_child(e)
		var b:=StaticBody3D.new(); b.set_meta("sup","reboco"); var cs:=CollisionShape3D.new(); var s:=BoxShape3D.new(); s.size=Vector3(a[2],a[6],a[3]); cs.shape=s; cs.position.y=-a[6]*.5; b.add_child(cs); b.transform=e.transform; add_child(b)
func noite(luz:Dictionary): # janelas acesas e claridade das lâmpadas; o mapa de luz (luz.pngb) é lido por todos os shaders
	RenderingServer.global_shader_parameter_set("g_lz",G.raw("res://w/luz.pngb"))
	var q:=QuadMesh.new(); var cel:={}
	for a in luz.janelas: var k:=Vector2i(floori(a[0]/90.),floori(a[2]/90.)); if not cel.has(k): cel[k]=[]
	for a in luz.janelas: cel[Vector2i(floori(a[0]/90.),floori(a[2]/90.))].append(Transform3D(Basis(Vector3.UP,a[3]).scaled_local(Vector3(a[4],a[5],1)),Vector3(a[0],a[1],a[2])))
	var mj:=ShaderMaterial.new(); mj.shader=G.shader("janela"); mj.set_shader_parameter("nz",G.tex("noise_n")); var mh:=ShaderMaterial.new(); mh.shader=G.shader("halo")
	for k in cel: var o:=mm(q,cel[k]); o.material_override=mj; o.visibility_range_end=420.
	var X:=[]; var C_:=[]
	for a in luz.halo: X.append(Transform3D(Basis(),Vector3(a[0],a[1],a[2]))); C_.append(Color(a[3],0,0))
	var h_:=mm(q,X,C_); h_.material_override=mh; h_.extra_cull_margin=4.
func props():
	alicerces()
	var G2:={}; var rng:=RandomNumberGenerator.new(); rng.seed=9; var L:Array=[]; for p in W.props: L.append([p,0])
	for p in T.props: L.append([p,1])
	var pi:Dictionary=W.pier
	for k in int(pi.n): L.append([["pier_2",pi.x,pi.y-3.9,pi.z+4+k*pi.step,0.,1.,0.],2])
	var bodies:={}; var tri:={}; var luz:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://w/luz.json")); var ace:={}; for q in luz.acesas: ace[int(q)]=1
	noite(luz); var li:=-1
	for a in L:
		li+=1; var p:Array=a[0]; var n:String=p[0]
		if not meta.has(n): continue
		var b:=Basis(Vector3.UP,p[4])
		if p.size()>6 and p[6]!=0.: b=b*Basis(Vector3.RIGHT,p[6])
		var py:float=p[2]
		if n.begins_with("rock"): # pedra na ladeira: assenta pelo canto mais baixo do pé
			var rr:float=minf(meta[n].d[0],meta[n].d[2])*.33*p[5]; var lo:=h(p[1],p[3])
			for q in [Vector2(1,0),Vector2(-1,0),Vector2(0,1),Vector2(0,-1)]: lo=minf(lo,h(clampf(p[1]+q.x*rr,-HS+2.,HS-2.),clampf(p[3]+q.y*rr,-HS+2.,HS-2.)))
			py=minf(py,lo-.06*float(meta[n].d[1])*p[5])
		var x:=Transform3D(b.scaled(Vector3.ONE*float(p[5])),Vector3(p[1],py,p[3])); var cc:=11. if a[1]==1 else (20. if ResourceLoader.exists("res://a/props/%s_l.glb"%n) else C); var k:=[n,floori(p[1]/cc),floori(p[3]/cc),a[1]]
		if not G2.has(k): G2[k]=[[],[]]
		G2[k][0].append(x); var c:Color=PAINT[rng.randi()%PAINT.size()]; c.a=1. if ace.has(li) and a[1]==0 else 0.; G2[k][1].append(c.srgb_to_linear())
		if n in NOCOL or n.begins_with("v_"): continue
		var d:Array=meta[n].d; var bk:=Vector2i(k[1],k[2])
		if not bodies.has(bk): var sb:=StaticBody3D.new(); sb.set_meta("sup","metal"); bodies[bk]=sb
		var s:=BoxShape3D.new(); s.size=Vector3(maxf(d[0]*.94,.08),d[1],maxf(d[2]*.94,.08))*float(p[5]); var cs:=CollisionShape3D.new(); 
		if n.begins_with("c_"): # construções do Fab: colisão na própria malha
			var ms:=G.prop_mesh(n,meta[n]); if not tri.has(n): tri[n]=ms.create_trimesh_shape()
			if ocl_g: tapa_casa(n,ms,x)
			elif not G.args.has("semocl"): tapa_fora(n,ms,x)
			cs.shape=tri[n]; cs.transform=x; bodies[bk].add_child(cs); continue
		if n in ["pole","lamp"]: s.size=Vector3(.28,d[1]*p[5],.28)
		if n=="tower" or n=="watertower": s.size=Vector3(2.6,d[1],2.6) if n=="tower" else Vector3(.5,d[1],.5)
		if n.begins_with("pier"): s.size=Vector3(2.5,.25,3.4); cs.position=Vector3(p[1],pi.y,p[3])
		else: cs.position=x.origin+x.basis.orthonormalized()*Vector3(0,d[1]*p[5]*.5,0)
		if n in ["caminhao","sedan","pickup","hilux","carro_scan","policia","sucata2"]: # carroceria + cabine
			s.size.y*=.62; cs.position=x.origin+Vector3(0,s.size.y*.5+.12,0); var s2:=BoxShape3D.new(); s2.size=Vector3(1.9,.4,1.3); var c2:=CollisionShape3D.new(); c2.shape=s2; c2.transform=Transform3D(x.basis,x.origin+x.basis*Vector3(.25 if n!="pickup" else -.3,.9,0)); bodies[bk].add_child(c2)
		cs.shape=s; cs.basis=x.basis.orthonormalized(); bodies[bk].add_child(cs)
	for b in bodies.values(): add_child(b)
	for k in G2:
		var d:Array=meta[k[0]].d; var big:=maxf(maxf(d[0],d[1]),d[2]); var o:=mm(G.prop_mesh(k[0],meta[k[0]]),G2[k][0],G2[k][1]); o.set_meta("n",("mob_" if k[3]==1 else "")+k[0]); var r:=clampf(big*50.,26.,170.)+(0. if k[3]!=1 else -8.)
		if k[3]==1: r=minf(r,17.)-C*.35
		if big>5.: r=VIS if d[1]<9.5 else 620.
		if k[0].begins_with("v_"): r=95.
		o.visibility_range_end=r+C*.35; o.visibility_range_end_margin=0.; o.lod_bias=.5
		if k[3]!=1 and ResourceLoader.exists("res://a/props/%s_l.glb"%k[0]): # malha leve de longe, mesma célula e mesma caixa = troca no mesmo metro
			var cb:=o.get_aabb(); var f:=mm(G.prop_mesh(k[0]+"_l",meta[k[0]]),G2[k][0],G2[k][1]); o.custom_aabb=cb; f.custom_aabb=cb; f.set_meta("n",k[0]+"_l"); var m:=17.+big*.8 if k[0].begins_with("c_") else 24. if k[0]=="pole" else (20. if d[1]>4. and big<9. else clampf(big*9.,9.,26.))
			f.visibility_range_begin=m; f.visibility_range_end=o.visibility_range_end; f.lod_bias=.5; o.visibility_range_end=m
			if k[0].begins_with("c_") and ResourceLoader.exists("res://a/props/%s_l_l.glb"%k[0]): # terceira malha: casa no fundo da rua
				var g:=mm(G.prop_mesh(k[0]+"_l_l",meta[k[0]]),G2[k][0],G2[k][1]); g.custom_aabb=cb; g.set_meta("n",k[0]+"_ll"); g.visibility_range_begin=84.+big; g.visibility_range_end=f.visibility_range_end; f.visibility_range_end=84.+big
const TREE:=["fir","isl1","isl2","small"]
const VT:={"fir":Vector3(.40,.46,.42),"isl1":Vector3(.55,.61,.48),"isl2":Vector3(.55,.61,.48),"small":Vector3(.72,.72,.62),"bush_a":Vector3(.62,.72,.55),"bush_b":Vector3(.65,.72,.52),"plant_a":Vector3(.95,1.,.85),"shrub":Vector3(.6,.68,.55),"grass":Vector3.ONE,"fern1":Vector3(.52,.56,.70),"fern2":Vector3(.48,.53,.66),"fern3":Vector3(.58,.62,.80)}
const IMPW:={"fir":15.55,"isl1":8.21,"isl2":9.76,"small":8.64}
var MEIA:=12.; var moveis:Moveis
var tree_pos:=[]
var tf:={}; var tc:=Vector3(1e6,0,0)
func near_trees(c:Vector3):
	var mv:=c.distance_squared_to(tc)>4.
	if mv: tc=c
	var cam:=get_viewport().get_camera_3d(); var pl:=cam.get_frustum() if cam else []
	for n in tf:
		var t:Array=tf[n]
		if mv:
			t[3]=[]; var X:Array=t[1]; var ci:=floori(c.x/64.); var cj:=floori(c.z/64.)
			var ra:=ceili((lod_tree+8.)/64.)
			for dj in range(-ra,ra+1):
				for di in range(-ra,ra+1):
					for i in t[5].get(Vector2i(ci+di,cj+dj),[]):
						if X[i].origin.distance_squared_to(c)<(lod_tree+8.)*(lod_tree+8.): t[3].append(i)
			var X2:Array=t[1]; t[3].sort_custom(func(a,b): return X2[a].origin.distance_squared_to(c)<X2[b].origin.distance_squared_to(c))
		var vis:=[]; var vm:=[]; var hs:=0
		for i in t[3]:
			var o:Vector3=t[1][i].origin; var s:float=t[1][i].basis.x.length(); var ok:=true; var p:=o+Vector3(0,(7. if n=="fir" else 3.6)*s,0)
			for q in pl:
				if q.distance_to(p)>(8.5 if n=="fir" else 6.)*s: ok=false; break
			if ok:
				if o.distance_squared_to(c)<MEIA*MEIA: vis.append(i); hs=hs*31+i+1
				else: vm.append(i); hs=hs*37+i+1
		if hs!=t[4]: # até MEIA metros a árvore inteira; dali até o cartão, a de metade dos galhos
			t[4]=hs
			for par in [[t[0],vis],[t[6],vm]]:
				var m:MultiMesh=par[0].multimesh; var l:Array=par[1]; var k:=mini(l.size(),m.instance_count); m.visible_instance_count=k; par[0].visible=k>0
				for i in k: m.set_instance_transform(i,t[1][l[i]]); m.set_instance_custom_data(i,t[2][l[i]])
func leafmat(n:String,sfc:String,far:float,bush:bool)->ShaderMaterial:
	var m:=ShaderMaterial.new(); m.shader=G.shader("leaf"); m.set_shader_parameter("ta",G.tex(sfc+"_a")); m.set_shader_parameter("lt",G.lts); m.set_shader_parameter("far",far); m.set_shader_parameter("bark",1. if sfc.ends_with("bark") else 0.); m.set_shader_parameter("tone_c",VT.get(n,Vector3.ONE) if not sfc.ends_with("bark") else (Vector3(.85,.82,.78) if n=="fir" else Vector3(.92,.86,.79))); m.set_shader_parameter("bush",1. if bush else 0.); m.set_shader_parameter("fino",float(G.args.get("fino","1")) *(1. if n=="fir" else (.55 if n in TREE else 0.)) if not sfc.ends_with("bark") else 0.); return m
const VIS:=400. # a névoa já cobriu mais de 90% nessa distância
var lod_tree:=40.; var lod_mats:=[]
func set_lod(v:float):
	lod_tree=v
	for q in lod_mats: q[0].set_shader_parameter(q[1],v)
	if gB==null: return
	var cp:float=G.cfg.capim; var r:=minf(lerpf(31.,45.,clampf((v-20.)/12.,0.,1.)),cp); for g in gmat: g.set_shader_parameter("dens",G.cfg.capd)
	gA.visible=cp>1.; gB.visible=cp>17.; gmat[0].set_shader_parameter("r1",minf(17.,cp)); gmat[1].set_shader_parameter("r1",r) # mata fechada: capim do fundo encolhe junto (os tufos estão em ordem de distância)
	gC.visible=cp>46. and v>=32.; gmat[2].set_shader_parameter("r1",cp)
	if gC.visible:
		for o in gC.get_children(): var L3:Array=o.get_meta("raio"); o.multimesh.visible_instance_count=L3.bsearch(cp+2.6)
	for o in gB.get_children():
		var L:Array=o.get_meta("raio"); o.multimesh.visible_instance_count=L.bsearch(r+1.4)
var alc:=[] # peça, começo, fim, se é a última malha, alcance total
func guarda(): # anota o alcance original das peças para o menu gráfico poder esticar ou encurtar
	for o in get_children():
		if o is GeometryInstance3D and o.has_meta("n"): alc.append([o,o.visibility_range_begin,o.visibility_range_end,0.,o.lod_bias])
	var F:={}
	for a in alc: var k:String=str(a[0].get_meta("n")).trim_suffix("_ll").trim_suffix("_l")+str(a[0].custom_aabb.position if a[0].custom_aabb.size!=Vector3.ZERO else a[0].get_instance_id()); a.append(k); F[k]=maxf(F.get(k,0.),a[2])
	for a in alc: a[3]=F[a[5]]
	if G.cfg.dist!=1. or G.cfg.det!=1.: alcance()
	set_lod(G.arv)
func alcance():
	var di:float=G.cfg.dist; var de:float=G.cfg.det
	for a in alc: var f:float=a[3]*di; a[0].visibility_range_begin=minf(a[1]*de,f*.95); a[0].visibility_range_end=f if a[2]>=a[3] else minf(a[2]*de,f*.95); a[0].lod_bias=a[4]*de
func trees():
	var cells:={}; var imp:={}; var CT:=48.; var bods:={}
	var LT:Array=W.trees.duplicate(); var rf:=RandomNumberGenerator.new(); rf.seed=77
	for t in W.trees: # sub-bosque: touceiras de samambaia ao pé das árvores, em manchas, só onde nasce capim
		if t[0]=="fir" or t[0]=="isl1" or t[0]=="isl2":
			var mz:=sin(t[1]*.043)*cos(t[3]*.051)+sin(t[1]*.017+t[3]*.023)
			var ca:=rf.randf()*TAU; var cr:=rf.randf_range(2.6,6.5)
			for k in (5 if mz>.45 else (2 if mz>-.4 else 0)): # touceiras juntas, fora da saia de galhos do pinheiro
				var a:=ca+rf.randf_range(-.35,.35); var r:=cr+rf.randf_range(-1.1,1.1); var x:float=t[1]+cos(a)*r; var z:float=t[3]+sin(a)*r
				if absf(x)>HS-4. or absf(z)>HS-4.: continue
				if G.gimg.get_pixel(int((x/S+.5)*G.gimg.get_width()),int((z/S+.5)*G.gimg.get_height())).r<.07: continue
				LT.append(["fern%d"%([1,2,1,2,3][rf.randi()%5]),x,h(x,z)-.03,z,rf.randf()*TAU,rf.randf_range(.75,1.3),rf.randf()*.14])
	for t in LT:
		var n:String=t[0]; if n=="fern" or (n=="shrub" and int(absf(t[1])*10.)%3==0 and G.gimg.get_pixel(int((t[1]/S+.5)*G.gimg.get_width()),int((t[3]/S+.5)*G.gimg.get_height())).r>.12): n="fern%d"%(1+int(absf(t[3])*10.)%2)
		var x:=Transform3D(Basis(Vector3.UP,t[4]).scaled(Vector3.ONE*float(t[5])),Vector3(t[1],t[2]-(.42*t[5] if n.begins_with("isl") else 0.),t[3])); var k:=[n,floori(t[1]/CT),floori(t[3]/CT)]; var cu:=Color(t[6],0,0)
		if not cells.has(k): cells[k]=[[],[]]
		cells[k][0].append(x); cells[k][1].append(cu)
		if n in TREE:
			if not imp.has(n): imp[n]=[[],[]]
			imp[n][0].append(x); imp[n][1].append(cu); tree_pos.append(x.origin)
			var s:=CylinderShape3D.new(); s.radius=.24*t[5]; s.height=5.; var c:=CollisionShape3D.new(); c.shape=s; c.position=x.origin+Vector3(0,2.3,0); var bk:=Vector2i(floori(t[1]/96.),floori(t[3]/96.))
			if not bods.has(bk): var sb:=StaticBody3D.new(); sb.set_meta("sup","madeira"); bods[bk]=sb
			bods[bk].add_child(c)
	for b in bods.values(): add_child(b) # corpo pronto entra de uma vez: somar forma por forma no mundo refazia tudo a cada tronco
	for k in cells:
		var n:String=k[0]
		if n in TREE: continue
		var m:=G.mesh("res://a/veg/%s.glb"%n); var far:=34. if n.begins_with("fern") else 70.
		if not m.has_meta("ok"):
			for i in m.get_surface_count(): m.surface_set_material(i,leafmat(n,m.surface_get_material(i).resource_name,far,true))
			m.set_meta("ok",1)
		var o:=mm(m,cells[k][0],cells[k][1]); o.visibility_range_end=far+40.; o.lod_bias=4.
	for n in imp:
		var m0:=G.mesh("res://a/veg/%s.glb"%n)
		for i in m0.get_surface_count(): var lm_:=leafmat(n,m0.surface_get_material(i).resource_name,lod_tree,false); m0.surface_set_material(i,lm_); lod_mats.append([lm_,"far"])
		var o0:=mm(m0,imp[n][0].slice(0,mini(imp[n][0].size(),int(G.args.get("maxarv","320")))),[]); o0.custom_aabb=AABB(Vector3(-800,-20,-800),Vector3(1600,250,1600)); var ce:={}
		var m1:=G.mesh("res://a/veg/%s_m.glb"%n)
		for i in m1.get_surface_count(): var lm2:=leafmat(n,m1.surface_get_material(i).resource_name,lod_tree,false); m1.surface_set_material(i,lm2); lod_mats.append([lm2,"far"])
		var o1:=mm(m1,imp[n][0].slice(0,mini(imp[n][0].size(),int(G.args.get("maxarv","320")))),[]); o1.custom_aabb=o0.custom_aabb
		for i in imp[n][0].size(): var p:Vector3=imp[n][0][i].origin; var ck:=Vector2i(floori(p.x/64.),floori(p.z/64.)); ce.get_or_add(ck,[]).append(i)
		tf[n]=[o0,imp[n][0],imp[n][1],[],-1,ce,o1]
		var q:=ArrayMesh.new(); var A:=[]; A.resize(Mesh.ARRAY_MAX); var bx:float={"fir":.265,"isl1":.46,"isl2":.46,"small":.44}[n]; var by:float={"fir":1.,"isl1":.87,"isl2":.53,"small":.67}[n]; A[0]=PackedVector3Array([Vector3(-bx,0,0),Vector3(bx,0,0),Vector3(bx,by,0),Vector3(-bx,by,0)]); A[Mesh.ARRAY_INDEX]=PackedInt32Array([0,2,1,0,3,2]); q.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,A)
		var m:=ShaderMaterial.new(); m.shader=G.shader("imp"); m.render_priority=15; m.set_shader_parameter("ta",G.tex(n+"_imp_a")); m.set_shader_parameter("tn",G.tex(n+"_imp_n")); m.set_shader_parameter("near",lod_tree); lod_mats.append([m,"near"]); m.set_shader_parameter("w",IMPW[n]); m.set_shader_parameter("tone_c",VT[n]); q.surface_set_material(0,m)
		var gc:={}
		for i in imp[n][0].size():
			var o:Vector3=imp[n][0][i].origin; var k:=Vector2i(floori(o.x/192.),floori(o.z/192.))
			if not gc.has(k): gc[k]=[[],[],AABB(o,Vector3.ZERO)]
			gc[k][0].append(imp[n][0][i]); gc[k][1].append(imp[n][1][i]); gc[k][2]=gc[k][2].expand(o).expand(o+Vector3(0,20,0))
		for k in gc: var o:=mm(q,gc[k][0],gc[k][1]); o.custom_aabb=gc[k][2].grow(6.); o.visibility_range_end=VIS+170.
func tuft(nq:=5,inteiro:=false)->ArrayMesh:
	var v:=PackedVector3Array(); var uv:=PackedVector2Array(); var ix:=PackedInt32Array(); var r:=RandomNumberGenerator.new(); r.seed=4
	for k in nq:
		var a:=k*2.51+.3; var o:=Vector3(cos(a*1.7),0,sin(a*1.7))*(.12+.07*k); var d:=Vector3(cos(a),0,sin(a))*r.randf_range(.40,.50); var up:=Vector3(o.x*.5,r.randf_range(.46,.58),o.z*.5); var b:=v.size()
		var hc:=1. if k==0 else .56; up*=hc; var topo:=.004 if inteiro else 1.-hc+.004; v.append_array([o-d,o+d,o+d+up,o-d+up]); uv.append_array([Vector2(.0025,.996),Vector2(.2475,.996),Vector2(.2475,topo),Vector2(.0025,topo)]); ix.append_array([b,b+2,b+1,b,b+3,b+2])
	var A:=[]; A.resize(Mesh.ARRAY_MAX); A[0]=v; A[Mesh.ARRAY_TEX_UV]=uv; A[Mesh.ARRAY_INDEX]=ix; var m:=ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,A); return m
func gring(n:int,cell:float,r0:float,r1:float,sc:float)->Node3D:
	var root:=Node3D.new(); add_child(root); var sec:=[]; const NS:=12
	for i in NS: sec.append([])
	for j in range(-n,n+1):
		for i in range(-n,n+1):
			var d:=Vector2(i,j).length()*cell
			if d<r1+cell and d>r0-cell*3.: sec[int(fposmod(atan2(j,i),TAU)/TAU*NS)%NS].append(Transform3D(Basis(),Vector3(i*cell,0,j*cell)))
	var m:=ShaderMaterial.new(); m.shader=G.shader("grass"); m.render_priority=10 if r0>0. else 5; var D:={"ta":G.tex("grass_a"),"hm":G.hm,"gm":G.gm,"lt":G.lts,"nz":G.tex("noise_n"),"cell":cell,"r0":r0,"r1":r1,"sc":sc}
	for k in D: m.set_shader_parameter(k,D[k])
	gmat.append(m); var me:=tuft(3 if r0==17. else 5,r0>40.)
	for q in sec:
		q.sort_custom(func(a,b): return a.origin.length_squared()<b.origin.length_squared())
		var o:=mm(me,q,[],root); o.material_override=m; var b:=AABB(q[0].origin,Vector3.ZERO)
		for x in q: b=b.expand(x.origin)
		b.position.y=-60.; b.size.y=160.; o.custom_aabb=b.grow(1.5); o.set_meta("raio",q.map(func(x): return x.origin.length()))
	return root
func grass():
	gA=gring(36,.5,0.,17.,1.05); gB=gring(34,1.35,17.,45.,1.9); gC=gring(48,2.7,44.,126.,2.3) # o terceiro anel só aparece com "Capim até" acima de 45 m
func wires(): # em blocos de 128 m, só os que dá para ver
	var bl:={}
	for w in W.wires: bl.get_or_add(Vector2i(floori((w[0]+w[2])/256.),floori((w[1]+w[3])/256.)),[]).append(w)
	var m:=ShaderMaterial.new(); m.shader=G.shader("fio"); m.render_priority=110
	for k in bl:
		var st:=SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for w in bl[k]:
			var a:=Vector3(w[0],h(w[0],w[1])+5.65,w[1]); var b:=Vector3(w[2],h(w[2],w[3])+5.65,w[3]); var sd:=(b-a).cross(Vector3.UP).normalized()
			for o in [-.75,-.3,.75]:
				var sag:float=.55+absf(o)*.35; var p:Vector3=a+sd*o
				for i in range(1,9):
					var t:=i/8.; var q:Vector3=a.lerp(b,t)+sd*o-Vector3.UP*sag*4.*t*(1.-t)
					var tg:=(q-p).normalized()
					for v in [[p,-1.],[p,1.],[q,1.],[p,-1.],[q,1.],[q,-1.]]: st.set_normal(tg); st.set_uv(Vector2(v[1],0)); st.add_vertex(v[0])
					p=q
		st.index(); var e:=MeshInstance3D.new(); e.mesh=st.commit(); e.material_override=m; e.cast_shadow=0; e.visibility_range_end=260.; e.extra_cull_margin=1.; add_child(e)
func dome()->ArrayMesh:
	var v:=PackedVector3Array(); var uv:=PackedVector2Array(); var ix:=PackedInt32Array()
	for j in 25:
		var th:=(j/24.)*PI*.56
		for i in 65: var a:=(i/64.-.5)*TAU; v.append(Vector3(sin(a)*sin(th),cos(th),-cos(a)*sin(th))*3600.); uv.append(Vector2(a/TAU,th/PI))
	for j in 24:
		for i in 64: var q:=j*65+i; ix.append_array([q,q+1,q+65,q+1,q+66,q+65])
	var A:=[]; A.resize(Mesh.ARRAY_MAX); A[0]=v; A[Mesh.ARRAY_TEX_UV]=uv; A[Mesh.ARRAY_INDEX]=ix; var m:=ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,A); return m
func backdrop():
	var b:=FileAccess.get_file_as_bytes("res://w/mount.bin").to_float32_array(); var nr:=int(b[0]); var na:=int(b[1]); var st:=SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_smooth_group(0)
	for i in nr*na: st.add_vertex(Vector3(b[2+i*3],b[3+i*3],b[4+i*3]))
	for j in nr-1:
		for i in na-1: var a:=j*na+i; for k in [a,a+na,a+1,a+1,a+na,a+na+1]: st.add_index(k)
	st.generate_normals(true); var A0:=st.commit_to_arrays(); var VA:PackedVector3Array=A0[0]; var NA:PackedVector3Array=A0[1]; var m:=ShaderMaterial.new(); m.shader=G.shader("mount"); m.render_priority=40; m.set_shader_parameter("nz",G.tex("noise_n"))
	const NF:=16 # serra em fatias: só desenha as que a câmera vê
	for f in NF:
		var i0:=f*(na-1)/NF; var i1:=(f+1)*(na-1)/NF; var w:=i1-i0+1; var v:=PackedVector3Array(); var nn:=PackedVector3Array(); var ix:=PackedInt32Array()
		for j in nr: v.append_array(VA.slice(j*na+i0,j*na+i1+1)); nn.append_array(NA.slice(j*na+i0,j*na+i1+1))
		for j in nr-1:
			for i in w-1: var q:=j*w+i; ix.append_array([q,q+w,q+1,q+1,q+w,q+w+1])
		var A:=[]; A.resize(Mesh.ARRAY_MAX); A[0]=v; A[1]=nn; A[Mesh.ARRAY_INDEX]=ix; var im:=ImporterMesh.new(); im.add_surface(Mesh.PRIMITIVE_TRIANGLES,A); im.generate_lods(30.,60.,[]); var nl:=im.get_surface_lod_count(0)
		for l in nl:
			var li:=im.get_surface_lod_indices(0,l); if li.size()<ix.size()*.42: A[Mesh.ARRAY_INDEX]=li; break
		var ms:=ArrayMesh.new(); ms.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,A); var e:=MeshInstance3D.new(); e.mesh=ms; e.material_override=m; e.cast_shadow=0; e.visible=false; serra.append(e); add_child(e)
	sky=MeshInstance3D.new(); sky.mesh=dome(); m=ShaderMaterial.new(); m.shader=G.shader("sky"); m.render_priority=100; m.set_shader_parameter("ta",load("res://a/sky/sky.png")); m.set_shader_parameter("rot",.928); sky.material_override=m; sky.cast_shadow=0; sky.extra_cull_margin=9000.; add_child(sky)
	water=MeshInstance3D.new(); var pm:=PlaneMesh.new(); pm.size=Vector2(7600,7600); water.mesh=pm; water.position=Vector3(0,0,0); m=ShaderMaterial.new(); m.shader=G.shader("water"); m.render_priority=30; m.set_shader_parameter("nz",G.tex("noise_n")); m.set_shader_parameter("hm",G.hm); water.material_override=m; water.cast_shadow=0; add_child(water)
func follow(c:Vector3):
	if serra and serra[0].visible!=(c.y>190.): serra.map(func(e): e.visible=c.y>190.) # a muralha tapa a serra: só aparece no voo alto
	if gA: gA.position=Vector3(roundf(c.x/.5)*.5,0,roundf(c.z/.5)*.5); gB.position=Vector3(roundf(c.x/1.35)*1.35,0,roundf(c.z/1.35)*1.35); gC.position=Vector3(roundf(c.x/2.7)*2.7,0,roundf(c.z/2.7)*2.7); near_trees(c); sky.position=c
	for m in gmat: m.set_shader_parameter("push",Vector4(c.x,c.z,0,0))
