extends RefCounted
# Arena de teste: o personagem com o AK enfrenta 1 ou mais monstros sozinho, com teclado e mouse de verdade, e o combate é medido quadro a quadro.
static func luta(au:Node,seg:float,filma:=""):
	var p:Player=G.player; var B:Bando=G.bando; var t:=0.; var lb:=0.; var ap:=false; var lado:=KEY_D; var tl:=0.; var teclas:={}
	var ant:={}; var salto_max:=0.; var salto_n:=0; var min_d:=1e9; var perto_t:=0.; var ar_max:=0; var atac_max:=0; var atac2_t:=0.; var trocas:=0; var ult:Array=[]; var tontos:=0; var ant_t:={}; var dist_s:=0.; var dist_n:=0; var ang_s:=0.; var ang_n:=0; var estados:={}; var dano0:=0.; var hp0:=p.hp; var quadros:=0; var hp_t:=0.; var travado:={}; var emc:=0.; var golpes0:=B.golpes
	var solta_:=func(k): if teclas.get(k,false): teclas[k]=false; au.key(k,false)
	var aperta:=func(k): if not teclas.get(k,false): teclas[k]=true; au.key(k,true)
	while t<seg and not p.dead:
		await au.get_tree().process_frame; var dt:=au.get_process_delta_time(); t+=dt; lb-=dt; tl-=dt; quadros+=1
		if p.hp<hp0: dano0+=hp0-p.hp
		if p.hp<40. and G.args.has("imortal"): p.hp=100.
		hp0=p.hp; var V:=B.todos.filter(func(q): return not q.morto); if V.is_empty(): break
		# ---- medidas
		var ar:=0; var atac:=0
		for m:Monstro in V:
			var c:Vector3=(m.sk.global_transform*m.sk.get_bone_global_pose(m.osso.quadril)).origin
			if ant.has(m) and m.pula==0: # quanto o corpo desenhado andou além do que a velocidade permite
				var d:=c.distance_to(ant[m][0]); var lim:=(18. if m.modo in ["voo","arco"] or ant[m][1] in ["voo","arco"] else 9.)*maxf(dt,.017)+.55*m.K; if d>lim: salto_n+=1; if G.args.has("auto"): print("PULOU %.2f m em %.3f s modo %s antes %s gesto %s clipe %s"%[d,dt,m.modo,ant[m][1],m.gesto,m.clipe])
				salto_max=maxf(salto_max,d-lim)
			ant[m]=[c,m.modo]; ar+=int(m.modo=="voo" and m.d_pl<25.); atac+=int(m.gesto in ["bote","ferroada"]); estados[m.estado]=float(estados.get(m.estado,0.))+dt
			if m.tonto>0. and not ant_t.get(m,false): tontos+=1
			ant_t[m]=m.tonto>0.
			if m.preso>2.5: travado[m]=float(travado.get(m,0.))+dt
			for o:Monstro in V:
				if o==m: continue
				var dd:=Vector2(o.p.x-m.p.x,o.p.z-m.p.z).length()/((o.K+m.K)*.5); min_d=minf(min_d,dd); dist_s+=dd; dist_n+=1; if dd<2.2 and absf(o.p.y-m.p.y)<3.: perto_t+=dt*.5
		ar_max=maxi(ar_max,ar); atac_max=maxi(atac_max,atac); if atac>1: atac2_t+=dt
		if B.donos and B.donos!=ult: trocas+=1; ult=B.donos.duplicate()
		if B.donos.size()==1 and V.size()>1 and B.donos[0].d_pl<14.:
			emc+=dt; var o:=p.global_position; var a:Vector3=B.donos[0].p-o
			for m:Monstro in V: if m!=B.donos[0] and m.d_pl<30.: ang_s+=absf(wrapf(atan2(m.p.x-o.x,m.p.z-o.z)-atan2(a.x,a.z),-PI,PI)); ang_n+=1
		# ---- piloto
		var alv:Monstro=null; var mel:=1e9
		for m:Monstro in V: var s:=m.d_pl-(6. if m in B.donos else 0.); if s<mel: mel=s; alv=m
		var q:Vector3=alv.centro()-p.cam.global_position; var y1:=atan2(-q.x,-q.z); var p1:=atan2(q.y,Vector2(q.x,q.z).length()); var ey:=wrapf(y1-p.yaw,-PI,PI); var k:=1.-exp(-dt*8.); p.yaw+=ey*k; p.pit+=(p1-p.pit)*k
		var bom:=absf(ey)<.08 and absf(p1-p.pit)<.08 and q.length()<60.
		if ap and lb<=0.: ap=false; au.mb(1,false); lb=randf_range(.2,.4)
		elif not ap and bom and lb<=0. and p.guns[p.cur]>0: ap=true; au.mb(1,true); lb=randf_range(.35,.7)
		elif p.guns[p.cur]==0 and p.acao=="": if ap: ap=false; au.mb(1,false)
		if p.guns[p.cur]==0 and p.acao=="": aperta.call(KEY_R)
		else: solta_.call(KEY_R)
		if alv.d_pl<9.*alv.KR: aperta.call(KEY_S)
		else: solta_.call(KEY_S)
		if tl<=0.: tl=randf_range(1.2,2.6); solta_.call(lado); lado=KEY_A if lado==KEY_D else KEY_D; if randf()<.7: aperta.call(lado)
	if ap: au.mb(1,false)
	for k in teclas: if teclas[k]: au.key(k,false)
	print("ARENA %.0f s, %.0f FPS, vivos %d, dano no jogador %.0f, golpes %d, tontos %d"%[t,quadros/maxf(t,.01),B.todos.filter(func(q): return not q.morto).size(),dano0,B.golpes-golpes0,tontos])
	print("ARENA salto anormal %d (pior %.2f m) | no ar juntos %d | golpes juntos %d (%.1f s) | trocas de vez %d"%[salto_n,salto_max,ar_max,atac_max,atac2_t,trocas])
	print("ARENA distancia entre eles min %.1f media %.1f (em corpos de 4 m), colados %.1f s | angulo medio de quem cerca %.0f graus em %.0f s | presos %s s"%[min_d if min_d<1e8 else 0.,dist_s/maxi(dist_n,1),perto_t,rad_to_deg(ang_s/maxi(ang_n,1)),emc,travado.values().map(func(x): return snappedf(x,.1))])
	print("ARENA estados ",estados.keys().map(func(k): return "%s %.0f"%[k,estados[k]]))
static func sobe(tp:int,quais:=[]): # todas as construções: o bicho encosta em cada lado e tem 14 s simulados para chegar ao telhado
	var w:World=G.world; var B:Bando=G.bando; var tot:={}; var i:=-1; var pl:Player=G.player; pl.voo=true
	for e in w.W.buildings:
		i+=1; if quais and not i in quais: continue
		var c:=Vector3(e.x,0,e.z); var g:=w.h(c.x,c.z); var esp:=w.get_world_3d().direct_space_state; var r:=esp.intersect_ray(PhysicsRayQueryParameters3D.create(c+Vector3.UP*(g+60.),c+Vector3.UP*(g-3.),1)); if r.is_empty() or r.position.y<g+2.2: continue
		var n:String=str(e.get("style","?")); if not tot.has(n): tot[n]=[0,0,[]]
		for l in 4:
			var d:=Vector3.BACK.rotated(Vector3.UP,l*PI*.5+float(e.get("rot",0.))); var o:=c+d*40.; var h:=esp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(o.x,g+1.9,o.z),Vector3(c.x,g+1.9,c.z),1)); if h.is_empty(): continue
			var q:Vector3=h.position+d*4.5; q.y=w.h(q.x,q.z); if q.y<.1 or absf(q.x)>735. or absf(q.z)>735.: continue
			var m:=B.solta(q+Vector3.UP*.02,-d,tp,1.); m.set_process(false); m.escalador=.95; m.estado="caca"; m.certeza=1.; var ok:=false; var t:=0.; var maxy:=0.
			while t<14.:
				m.alvo=r.position; m.d_pl=30.; m.estado="caca"; m.t+=.05; m.quer_v=0.
				if m.modo in ["chao","parede"]: m.vai(r.position,4.,.05)
				if m.preso>3.5 and m.modo=="chao" and m.livre_salto<=0.: m.salta_livre()
				m.corpo(.05,pl); t+=.05; maxy=maxf(maxy,m.p.y-g)
				if m.modo=="chao" and m.p.y>g+2.2 and Vector2(m.p.x-c.x,m.p.z-c.z).length()<Vector2(h.position.x-c.x,h.position.z-c.z).length()+.5: ok=true; break
			tot[n][0]+=1; tot[n][1]+=int(ok)
			if not ok: tot[n][2].append("%d/%d alt %.1f chegou %.1f fim %s %s"%[i,l,r.position.y-g,maxy,m.modo,(m.p-Vector3(0,g,0)).snapped(Vector3.ONE*.1)])
			B.todos.erase(m); m.queue_free()
		await w.get_tree().process_frame
	var a:=0; var b:=0
	for n in tot: a+=tot[n][1]; b+=tot[n][0]; print("SOBE ",n," ",tot[n][1],"/",tot[n][0]," ",tot[n][2].slice(0,4))
	print("SOBE total ",a,"/",b); pl.voo=false
