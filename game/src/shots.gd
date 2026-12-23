extends Node3D
# Capturas casadas com docs/refs e benchmark. args: shots=nome,nome | bench=1 ; env=dia
const CAMS:={ # pos x,z, altura, yaw, pitch(graus)
"vale":[-400,204,1.7,-150,-9],"campina":[-260,328,1.7,22,-7],"cidade":[-328,466,1.75,-62,-3],"posto":[-220,420,1.7,-38,2],"base":[-246,278,3.2,-38,-7],"estrada":[-253,372,1.7,14,-4],"praca":[-252,464,1.7,38,3],"orla":[-290,550,1.8,70,-3],"mata":[-310,290,1.7,-30,0],"casa":[-378,424.6,1.6,95,-4],
"pista":[-250,-500,1.8,82,1],"hangar":[-430,-440,1.7,-60,3],"quartel":[-300,-418,1.7,30,2],"santo":[-120,-16,1.7,-78,2],"santo2":[-40,-6,1.7,40,8],"porto":[519,150,1.7,4,2],"farol":[500,510,1.8,-118,8],"cruz":[-10,-212,1.7,-70,2],"serraria":[322,-405,1.7,20,0],"bunker":[-73.5,-382,1.8,28,-12],"boavista":[-330,-46,1.7,95,2],"costa_e":[596,-160,1.8,150,0],"alto":[-440,205,14,-165,-10]}
func _ready():
	var w:=World.new(); add_child(w); await w.build();
	if G.args.has("nav"): await get_tree().physics_frame; await get_tree().physics_frame; w.nav_bake(); get_tree().quit(); return
	G.set_env(G.P[G.args.get("env","dia")]); var c:=Camera3D.new(); add_child(c); c.fov=62; c.far=4200; c.near=.08; c.make_current()
	var e:=WorldEnvironment.new(); e.environment=Environment.new(); e.environment.background_mode=Environment.BG_COLOR; add_child(e)
	var L:Array=CAMS.keys() if G.args.get("shots","todas")=="todas" else Array(G.args.shots.split(",")); var bench:=G.args.has("bench")
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(),bench)
	if bench: DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var K:=CAMS.duplicate()
	if G.args.has("pontos"): # pontos=nome:x:z:altura:yaw:pitch[:fov],...
		L=[]
		for q in G.args.pontos.split(","): var r:PackedStringArray=q.split(":"); K[r[0]]=Array(r).slice(1).map(func(v): return float(v)); L.append(r[0])
	for n in L:
		var a:Array=K[n]; c.fov=a[5] if a.size()>5 else 62.; c.position=Vector3(a[0],w.h(a[0],a[1])+a[2],a[1]); c.rotation_degrees=Vector3(a[4],a[3],0); w.follow(c.position)
		for i in 14: await get_tree().process_frame; w.follow(c.position)
		if bench:
			var t:=Time.get_ticks_usec(); var f:=0
			while Time.get_ticks_usec()-t<1500000: await get_tree().process_frame; f+=1
			var vp:=get_viewport().get_viewport_rid(); print("   cpu %.1f gpu %.1f script %.1f"%[RenderingServer.viewport_get_measured_render_time_cpu(vp),RenderingServer.viewport_get_measured_render_time_gpu(vp),Performance.get_monitor(Performance.TIME_PROCESS)*1000.])
			print("BENCH %-8s %.1f ms  %.0f fps  draw %d  tri %dk"%[n,(Time.get_ticks_usec()-t)/1000./f,f*1e6/(Time.get_ticks_usec()-t),RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)/1000])
			if G.args.has("conta"): # quem gasta desenho: superfícies e triângulos por objeto, dentro da câmera e da distância
				var ct:={}; var pl:=c.get_frustum()
				for o in w.groups.props:
					if not o is MultiMeshInstance3D: continue
					var bb:AABB=o.get_aabb(); var d:=c.position.distance_to(bb.get_center()+o.position); var fora:=false
					if d<o.visibility_range_begin or (o.visibility_range_end>0. and d>o.visibility_range_end): continue
					for q in pl:
						if q.is_point_over(bb.get_support(-q.normal)): fora=true; break
					if fora: continue
					var nm:String=o.multimesh.mesh.resource_path.get_file().get_slice("::",0); var e2:Array=ct.get_or_add(nm,[0,0,0,0]); var ms:Mesh=o.multimesh.mesh; e2[0]+=1; e2[1]+=ms.get_surface_count(); e2[2]+=o.multimesh.instance_count
					for i in ms.get_surface_count(): e2[3]+=o.multimesh.instance_count*(ms.surface_get_array_index_len(i) if ms is ArrayMesh else 0)/3
				var ks:=ct.keys(); ks.sort_custom(func(a1,b1): return ct[a1][1]>ct[b1][1])
				for k1 in ks.slice(0,28): print("   conta %-22s células %d superf %d inst %d tri %d"%[k1,ct[k1][0],ct[k1][1],ct[k1][2],ct[k1][3]])
			for g9 in w.groups: print("   NOS %s %d"%[g9,w.groups[g9].filter(func(o9): return o9 is GeometryInstance3D or o9.get_child_count()>0).size()])
			print("   objetos cena %d corpos %d"%[Performance.get_monitor(Performance.OBJECT_NODE_COUNT),w.find_children("*","StaticBody3D",true,false).size()])
			print("   VRAM tex %.0f MB buf %.0f MB total %.0f"%[RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED)/1048576.,RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED)/1048576.,RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)/1048576.])
			if G.args.has("tipos"): # custo de cada tipo de objeto, um por vez
				for o in w.get_children(): if o is Node3D and not o is PhysicsBody3D: o.visible=false
				var tp:={}
				for o in w.groups.props:
					if o is MultiMeshInstance3D: tp.get_or_add(o.multimesh.mesh.resource_path.get_file().get_slice("::",0),[]).append(o)
				var rs:=[]; for i in 6: await get_tree().process_frame
				for k2 in tp:
					for o in tp[k2]: o.visible=true
					for i in 3: await get_tree().process_frame
					t=Time.get_ticks_usec(); for i in 24: await get_tree().process_frame
					rs.append([(Time.get_ticks_usec()-t)/24000.,k2,RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)]); for o in tp[k2]: o.visible=false
				rs.sort_custom(func(a2,b2): return a2[0]>b2[0]); for q in rs.slice(0,22): print("   tipo %.2f ms %s tri %d"%q)
				print("   tipo mínimo %.2f"%rs[-1][0])
				for o in w.get_children(): if o is Node3D: o.visible=true
			if G.args.has("perfil"):
				for o in w.get_children(): if o is Node3D and not o is PhysicsBody3D: o.visible=false
				for i in 6: await get_tree().process_frame
				t=Time.get_ticks_usec(); for i in 40: await get_tree().process_frame
				print("   VAZIO %.1f"%[(Time.get_ticks_usec()-t)/40000.])
				for g in w.groups:
					for o in w.groups[g]: o.visible=true
					for i in 6: await get_tree().process_frame
					t=Time.get_ticks_usec(); for i in 40: await get_tree().process_frame
					print("   só %-9s %.1f draw %d tri %dk"%[g,(Time.get_ticks_usec()-t)/40000.,RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)/1000])
					for o in w.groups[g]: o.visible=false
				for o in w.get_children(): if o is Node3D: o.visible=true
				for g in w.groups:
					for o in w.groups[g]: o.visible=false
					for i in 6: await get_tree().process_frame
					t=Time.get_ticks_usec(); for i in 40: await get_tree().process_frame
					print("   sem %-9s %.1f"%[g,(Time.get_ticks_usec()-t)/40000.])
					for o in w.groups[g]: o.visible=true
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://").path_join("../shots/c_%s.png"%n))
	get_tree().quit()
