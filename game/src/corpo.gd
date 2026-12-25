class_name Corpo extends Node3D
# Corpo do sobrevivente: animação capturada + coluna que acompanha o olhar + braços por IK na arma. Serve ao jogador.
# Cada personagem: malha + capturas próprias (tools/bl_pers.py, bl_q_anim.py), peças->textura, o que some em primeira pessoa e o que é recortado perto da câmera
const PERS:={
"elias":{"nome":"Elias","desc":"Vigia da serra: casaco de lã grossa, polainas de lona, gorro e barba por fazer","partes":{"eli_casaco":"eli_casaco","eli_cinto":"eli_cinto","eli_calca":"eli_calca","eli_bota":"eli_bota","eli_mao":"eli_mao","eli_cabeca":"eli_cabeca","eli_peito":"eli_peito","eli_cilio":"eli_cilio","eli_olho":"eli_olho","eli_gorro":"eli_gorro"},"some":["eli_cabeca","eli_peito","eli_cilio","eli_olho","eli_gorro"],"corta":["eli_casaco"],"folha":["eli_cilio"]},
"quantum":{"nome":"Davi, só de camisa","desc":"A mesma pessoa sem a jaqueta: camisa jeans, boné e mochila de lona","partes":{"corpo":"q_corpo","cabeca":"q_cabeca","camisa":"q_camisa","calca":"q_calca","olho":"q_olho","cilio":"q_cilio","bone_":"q_bone_","mochila":"q_mochila","alca":"q_alca","colete":"q_colete"},"some":["cabeca","olho","cilio","bone_","mochila","colete","alca"],"corta":["camisa","calca"],"folha":["cilio"]},
"davi":{"glb":"jaqueta","nome":"Davi","desc":"Mecânico de Porto Tauá: jaqueta de couro gasta, jeans e coturno","partes":{"dv_cabeca":"q_cabeca","dv_olho":"q_olho","dv_cilio":"q_cilio","dv_bone_":"q_bone_","jaq_jaqueta":"jaq_jaqueta","jaq_camisa":"jaq_camisa","jaq_calca":"jaq_calca","jaq_cinto":"jaq_cinto","jaq_bota":"jaq_bota","jaq_luva":"q_luva"},"some":["dv_cabeca","dv_olho","dv_cilio","dv_bone_"],"corta":["jaq_jaqueta","jaq_camisa"],"folha":["dv_cilio"]},
"jaqueta":{"nome":"Tomé","desc":"Caminhoneiro parado na estrada: jaqueta de couro gasta, jeans e coturno","partes":{"jaq_cabeca":"jaq_cabeca","jaq_jaqueta":"jaq_jaqueta","jaq_camisa":"jaq_camisa","jaq_calca":"jaq_calca","jaq_cinto":"jaq_cinto","jaq_bota":"jaq_bota","jaq_luva":"q_luva"},"some":["jaq_cabeca"],"corta":["jaq_jaqueta","jaq_camisa"],"folha":[]},
"moca":{"nome":"Lia","desc":"Socorrista: regata, jeans escuro e botas","partes":{"moca_roupa":"moca_roupa","moca_pele":"moca_pele","moca_cabeca":"moca_cabeca","moca_cabelo":"moca_cabelo","moca_cilio":"moca_cilio"},"some":["moca_cabeca","moca_cabelo","moca_cilio"],"corta":["moca_roupa","moca_pele"],"folha":["moca_cabelo","moca_cilio"]},
"fazendeiro":{"nome":"Seu Abel","desc":"Fazendeiro do vale: chapéu de palha, camisa azul e calça remendada","partes":{"faz_pele":"faz_pele","faz_cabeca":"faz_pele","faz_olho":"faz_olho","faz_bigode":"faz_bigode","faz_chapeu":"faz_chapeu","faz_sapato":"faz_sapato","faz_camisa":"faz_camisa","faz_calca":"faz_calca"},"some":["faz_cabeca","faz_olho","faz_bigode","faz_chapeu"],"corta":["faz_camisa","faz_pele"],"folha":["faz_bigode"]}}
const ORDEM:=["elias","quantum","moca","fazendeiro"] # os dois de jaqueta saíram a pedido (25/12/2026)
const EXTRA:=["mochila","alca","colete"]
var quem:="quantum"; var P_:Dictionary; var raiz:Node3D
var J:Dictionary # duração/velocidade de cada captura (tools/bl_q_anim.py)
var tr:AnimationTree; var viva:=false; var fz:=0.; var pisou:=0; var pw:={"w":0.,"m1":0.,"lr":0.,"m2":0.,"c1":0.,"clr":0.,"c2":0.,"agi":0.,"agl":0.,"pi":0.,"pr":0.,"esp":0.}; var vsu:=0.; var chao:=0.; var no_chao:=1.; var pe_o:={"l":0.,"r":0.}; var quad:=0.; var esp_n:=""; var bru:=0. # bru: 1 deitado de bruços
var sk:Skeleton3D; var ap:AnimationPlayer; var pc:={}; var ix:={}; var rest:={}; var len_:={}; var quadro:={}; var curl:={}; var clipe:=""
var arma:Node3D; var pecas:={}; var base:={}; var arma_n:=""
var pitch:=0.; var tronco:=0. # tronco: giro lateral da coluna
var ik:=0.; var alvo:=Transform3D() # arma em espaço global
var mao_d=null; var mao_e=null # ponto alternativo (na arma) para a mão: Transform3D de palma, misturado por mix_*
var mix_d:=0.; var mix_e:=0.; var solta_e:=0.; var dedos_d:=1.; var dedos_e:=1.; var gat:=0.; var olhar:=Vector2.ZERO
# pegada: ponto da palma, direção dos dedos, lado do polegar (espaço da arma: -Z frente, Y cima)
const PEG:={
"mosin":{"d":[Vector3(.016,.008,.088),Vector3(-.12,-.42,-.90),Vector3(-.30,.86,-.36)],"e":[Vector3(-.004,.008,-.270),Vector3(.72,.18,-.66),Vector3(-.62,.10,-.78)]},
"ak":{"d":[Vector3(.018,-.052,.058),Vector3(-.10,-.22,-.97),Vector3(-.25,.94,-.18)],"e":[Vector3(-.004,-.002,-.292),Vector3(.72,.20,-.66),Vector3(-.62,.10,-.78)]},
"revolver":{"d":[Vector3(.014,-.030,.056),Vector3(-.10,-.16,-.98),Vector3(-.20,.96,-.14)],"e":[Vector3(-.026,-.040,.030),Vector3(.52,-.34,-.78),Vector3(.10,.93,-.34)]}}
var banco:Clipes; var OMB:=float(G.args.get('omb','0')); var OMB2:=float(G.args.get('omb2','0'))
func _init(): name="Corpo"
static func tem_pers(n:String)->bool: return PERS.has(n) and ResourceLoader.exists("res://a/char/%s.glb"%PERS[n].get("glb",n))
func montar(n_:=""):
	if n_=="": n_=String(G.args.get("pers",G.cfg.get("pers","quantum")))
	quem=n_
	if not tem_pers(n_): # cópia pública vem sem parte dos modelos: usa o primeiro que existir
		quem="quantum"
		for o in ORDEM: if tem_pers(o): quem=o; break
	P_=PERS[quem]
	if raiz: remove_child(raiz); raiz.queue_free(); pc={}; ix={}; rest={}; len_={}; quadro={}; curl={}; clipe=""; viva=false; esp_n=""; visto=true
	var r:Node3D=load("res://a/char/%s.glb"%P_.get("glb",quem)).instantiate(); add_child(r); raiz=r; r.rotation.y=PI # o modelo olha para +Z
	sk=r.find_children("*","Skeleton3D",true,false)[0]; ap=r.find_children("*","AnimationPlayer",true,false)[0]
	for m:MeshInstance3D in r.find_children("*","MeshInstance3D",true,false):
		var n:=String(m.name); if not P_.partes.has(n): m.queue_free(); continue
		pc[n]=m; m.set_surface_override_material(0,G.mat(P_.partes[n],"pele",n in P_.folha)); m.cast_shadow=0; m.extra_cull_margin=4.
		if n in P_.corta: marca_manga(m)
	for n in ap.get_animation_list(): if n!="levanta": ap.get_animation(n).loop_mode=Animation.LOOP_LINEAR
	for n in ["levanta","deita","pulo","pulo_corre","salta"]: if ap.has_animation(n): ap.get_animation(n).loop_mode=Animation.LOOP_NONE
	if quem=="quantum": pecas_extra(); veste(int(G.args.get("traje",str(traje))))
	ap.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; J=JSON.parse_string(FileAccess.get_file_as_string("res://w/anim_%s.json"%P_.get("glb",quem))); arvore(); banco=Clipes.de(P_.get("glb",quem)); mov_n=""; so_ant=[]; so_t=9.
	for i in sk.get_bone_count(): ix[sk.get_bone_name(i)]=i; rest[sk.get_bone_name(i)]=sk.get_bone_global_rest(i)
	for s in ["l","r"]:
		len_[s]=Vector2(rest["upperarm_"+s].origin.distance_to(rest["lowerarm_"+s].origin),rest["lowerarm_"+s].origin.distance_to(rest["hand_"+s].origin))
		var h:Vector3=rest["hand_"+s].origin; var f:Vector3=(rest["middle_01_"+s].origin-h).normalized(); var a:Vector3=rest["index_01_"+s].origin-rest["pinky_01_"+s].origin; a=(a-f*a.dot(f)).normalized(); var n:Vector3=a.cross(f) if s=="r" else f.cross(a); quadro[s]=Basis(f,a,n); curl[s]=f.cross(n)
	mede_costas(); toca("parado",0.)
static var MANGA:={} # malha original -> malha com o peso do braço em UV2
func marca_manga(m:MeshInstance3D): # o corte de roupa perto da câmera vale para gola e peito; manga cortada mostrava o braço oco
	if not MANGA.has(m.mesh):
		var A:=m.mesh.surface_get_arrays(0); var B:PackedInt32Array=A[Mesh.ARRAY_BONES]; var W:PackedFloat32Array=A[Mesh.ARRAY_WEIGHTS]; var nv:int=(A[Mesh.ARRAY_VERTEX] as PackedVector3Array).size(); var nb:int=B.size()/maxi(nv,1); var br:={}
		for i in m.skin.get_bind_count():
			var nm:=String(m.skin.get_bind_name(i)); if nm=="": nm=sk.get_bone_name(m.skin.get_bind_bone(i))
			if nm.begins_with("lowerarm") or nm.begins_with("hand") or nm.begins_with("upperarm"): br[i]=1.
		var U:=PackedVector2Array(); U.resize(nv)
		for v in nv:
			var w:=0.
			for k in nb: if br.has(B[v*nb+k]): w+=W[v*nb+k]
			U[v]=Vector2(w,0.)
		for c in [Mesh.ARRAY_CUSTOM0,Mesh.ARRAY_CUSTOM1,Mesh.ARRAY_CUSTOM2,Mesh.ARRAY_CUSTOM3]: A[c]=null # canais extras do arquivo (a Lia ficava sem corpo)
		A[Mesh.ARRAY_TEX_UV2]=U; var am:=ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,A,[],{},Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS if nb==8 else 0); MANGA[m.mesh]=am
	var mt:=m.get_surface_override_material(0); m.mesh=MANGA[m.mesh]; m.set_surface_override_material(0,mt)
const TRAJES:=[[],["luva"],["luva","mochila","alca"],["luva","mochila","alca","colete"]]
var traje:=0; var usa:Array=[]
func pecas_extra(): # mochila, alça e colete em arquivo próprio: entram no mesmo esqueleto
	if not ResourceLoader.exists("res://a/char/pecas.glb"): return
	var r:Node3D=load("res://a/char/pecas.glb").instantiate()
	for m:MeshInstance3D in r.find_children("*","MeshInstance3D",true,false):
		var n:=String(m.name); if not P_.partes.has(n): continue
		m.get_parent().remove_child(m); m.owner=null; sk.add_child(m); m.transform=Transform3D(); m.skeleton=NodePath(".."); pc[n]=m; m.set_surface_override_material(0,G.mat(P_.partes[n],"pele",false)); m.cast_shadow=0; m.extra_cull_margin=4.
	r.free()
func veste(i:int): # só o Davi tem peças avulsas; troca o conjunto de peças; "luva" é outro material na mesma mão
	if quem!="quantum": return
	traje=posmod(i,TRAJES.size()); usa=TRAJES[traje]; pc["corpo"].set_surface_override_material(0,G.mat("q_luva" if "luva" in usa else "q_corpo","pele",false))
var visto:=true
func mostra(sim:bool): # sim = visto de fora
	for n in P_.some: if pc.has(n): pc[n].visible=sim and (n in usa or not n in EXTRA)
	if visto!=sim: visto=sim; for n in P_.corta: if pc.has(n): pc[n].get_surface_override_material(0).set_shader_parameter("corta",0. if sim else (2. if n=="jaq_jaqueta" else 1.)) # gola não pisca na frente da câmera
func toca(n:String,mist:=.25,vel:=1.):
	if viva: viva=false; tr.active=false
	if clipe!=n: clipe=n; ap.play(n,mist)
	ap.speed_scale=vel
func arvore(): # mistura contínua: frente/trás/lados em pé e agachado, todos com o mesmo pé na mesma fase; camada especial para pulo e transposição
	var t:=AnimationNodeBlendTree.new(); var A:=func(n:String)->AnimationNodeAnimation: var q:=AnimationNodeAnimation.new(); q.animation=n; return q
	var M:=func(nome:String,x:String,y:String,sin:=true): var q:=AnimationNodeBlend2.new(); q.sync=sin; t.add_node(nome,q); t.connect_node(nome,0,x); t.connect_node(nome,1,y)
	for n in ["parado","agachado","tras","lado_e","lado_d","ag_frente","ag_tras","ag_lado_e","ag_lado_d"]: t.add_node("a_"+n,A.call(n))
	var f:=AnimationNodeBlendSpace1D.new(); f.min_space=0.; f.max_space=6.; f.sync=true
	for n in ["devagar","andar","trote","correr"]: f.add_blend_point(A.call(n),J[n].vel,-1,n)
	t.add_node("fr",f); M.call("m1","fr","a_tras"); M.call("lr","a_lado_e","a_lado_d"); M.call("m2","m1","lr"); M.call("c1","a_ag_frente","a_ag_tras"); M.call("clr","a_ag_lado_e","a_ag_lado_d"); M.call("c2","c1","clr"); M.call("agl","m2","c2")
	t.add_node("ts",AnimationNodeTimeScale.new()); t.connect_node("ts",0,"agl"); M.call("agi","a_parado","a_agachado"); M.call("w","agi","ts"); t.add_node("a_prono",A.call("prono")); t.add_node("a_rasteja",A.call("rasteja")); t.add_node("tr_",AnimationNodeTimeScale.new()); t.connect_node("tr_",0,"a_rasteja"); M.call("pi","a_prono","tr_",false); M.call("pr","w","pi",false)
	t.add_node("a_esp",A.call("pulo")); t.add_node("seek",AnimationNodeTimeSeek.new()); t.connect_node("seek",0,"a_esp"); M.call("esp","pr","seek",false); t.connect_node("output",0,"esp")
	tr=AnimationTree.new(); ap.get_parent().add_child(tr); tr.tree_root=t; tr.anim_player=tr.get_path_to(ap); tr.root_node=NodePath(".."); tr.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; tr.active=false
func passada(v:float)->float: # metros por ciclo da captura que corresponde à velocidade
	var a:=["devagar","andar","trote","correr"]; var x0:float=J[a[0]].vel; if v<=x0: return x0*J[a[0]].dur*lerpf(.72,1.,clampf(v/x0,0.,1.))
	for i in 3:
		var u:float=J[a[i]].vel; var w:float=J[a[i+1]].vel
		if v<=w: return lerpf(u*J[a[i]].dur,w*J[a[i+1]].dur,(v-u)/(w-u))
	return lerpf(J.correr.vel*J.correr.dur,3.55,clampf((v-J.correr.vel)/2.,0.,1.2)) # daqui para cima entra o clipe de disparada
func anda(vb:Vector3,agac:float,giro:float,dt:float): # vb: velocidade no espaço do corpo (-Z frente); giro: rad/s girando parado
	if not viva: viva=true; tr.active=true; clipe=""
	var v:=Vector2(vb.x,vb.z).length(); vsu=lerpf(vsu,v,1.-exp(-14.*dt)); var k:=1.-exp(-9.*dt); var ax:=absf(vb.x); var az:=absf(vb.z); var tot:=maxf(ax+az,.001); var par:=smoothstep(.12,.65,v); var vira:=clampf(absf(giro)/2.4,0.,1.)*(1.-par)
	var pf:float=lerpf(lerpf(passada(vsu),J.tras.vel*J.tras.dur,pw.m1),lerpf(J.ag_frente.vel*J.ag_frente.dur,J.ag_tras.vel*J.ag_tras.dur,pw.m1),agac); var pl:float=lerpf(J.lado_d.vel*J.lado_d.dur,J.ag_lado_d.vel*J.ag_lado_d.dur,agac)
	var lado:float=smoothstep(.03,.97,ax/pl/maxf(ax/pl+az/pf,.001)); lado=lerpf(lado,ax/pl/maxf(ax/pl+az/pf,.001),.8); lado=lerpf(lado,smoothstep(.12,.88,ax/tot),smoothstep(1.7,2.4,vsu)); if v>.15: # mistura na proporção do passo de cada captura: o pé anda na direção em que o corpo vai
		pw.m1=lerpf(pw.m1,float(vb.z>.05),k); pw.c1=pw.m1; pw.lr=lerpf(pw.lr,float(vb.x>0.),k); pw.clr=pw.lr; pw.m2=lerpf(pw.m2,lado,k); pw.c2=pw.m2
	pw.w=lerpf(pw.w,maxf(par,vira*.55),1.-exp(-11.*dt)); pw.agi=agac; pw.agl=agac
	var st:=lerpf(lerpf(passada(vsu),J.tras.vel*J.tras.dur,pw.m1),J.lado_d.vel*J.lado_d.dur,pw.m2); var sc:=lerpf(lerpf(J.ag_frente.vel*J.ag_frente.dur,J.ag_tras.vel*J.ag_tras.dur,pw.m1),J.ag_lado_d.vel*J.ag_lado_d.dur,pw.m2)
	var junta:=sqrt(pw.m2*pw.m2+(1.-pw.m2)*(1.-pw.m2)); var cad:=clampf(vsu/maxf(lerpf(st,sc,agac)*junta,.3),0.,2.3); # frente e lado são perpendiculares: o passo misturado é mais curto
	cad=maxf(cad,vira*.95); var f0:=fz; fz=fposmod(fz+cad*dt,1.)
	if cad>.05 and (floorf(f0*2.-.46)!=floorf(fz*2.-.46)): pisou+=1
	pw.pr=bru; pw.pi=lerpf(pw.pi,clampf(v/.3,0.,1.),1.-exp(-7.*dt)); tr.set("parameters/tr_/scale",vsu/J.rasteja.vel*(-1. if vb.z>.1 else 1.)*bru)
	tr.set("parameters/fr/blend_position",clampf(vsu,J.devagar.vel,J.correr.vel)); tr.set("parameters/ts/scale",cad)
	for n in pw: tr.set("parameters/%s/blend_amount"%n,pw[n])
func especial(n:String,t:float,peso:float): # quadro exato de uma captura por cima do andar
	pw.esp=peso; if peso<=0.: return
	if esp_n!=n: esp_n=n; (tr.tree_root.get_node("a_esp") as AnimationNodeAnimation).animation=n
	tr.set("parameters/seek/seek_request",t)
func pega(n:String):
	if arma: arma.queue_free(); arma=null
	arma_n=n; pecas={}; base={}
	if n=="": return
	arma=load("res://a/arma/%s.glb"%n).instantiate(); add_child(arma); arma.top_level=true
	for m:MeshInstance3D in arma.find_children("*","MeshInstance3D",true,false):
		pecas[String(m.name)]=m; base[String(m.name)]=m.transform; m.cast_shadow=0; m.extra_cull_margin=2.
		for i in m.mesh.get_surface_count(): m.set_surface_override_material(i,G.mat(m.mesh.surface_get_material(i).resource_name,"pele"))
func gb(n:String)->Transform3D: return sk.get_bone_global_pose(ix[n])
func sb(n:String,t:Transform3D): sk.set_bone_global_pose(ix[n],t)
func gira(n:String,q:Quaternion): var t:=gb(n); sb(n,Transform3D(Basis(q)*t.basis,t.origin))
func mundo(n:String)->Transform3D: return sk.global_transform*gb(n)
# ---- camada de ação: clipe do banco no corpo inteiro; toda troca passa por amortecimento (a diferença entre a pose antiga e a nova some aos poucos, sem corte)
var ferido:=false; var mov_n:=""; var mov_t:=0.; var ii:=PackedInt32Array(); var so_ant:=[]; var so_q:=[]; var so_p:=Vector3.ZERO; var so_pa:=Vector3.ZERO; var so_t:=9.; var so_d:=.25; var so_v:=[]; var so_ve:=[]; var so_vp:=Vector3.ZERO; var so_pv:=Vector3.ZERO
func mov(n:String,t:float,mist:=.25):
	n=banco.nome(n) if n!="" else ""; mov_t=t
	if n==mov_n: return
	mov_n=n; so_d=maxf(mist,.05); so_t=-1.
func passo(dt:float):
	if viva: sk.reset_bone_poses(); tr.advance(dt)
	else: ap.advance(dt)
	if banco.ossos.is_empty(): return
	if ii.size()!=banco.ossos.size() or so_ant.is_empty(): ii.resize(0); for o in banco.ossos: ii.append(sk.find_bone(o))
	var no:=ii.size(); var ws:float=smoothstep(3.9,5.1,vsu)*(1.-pw.agl)*(1.-pw.m2)*(1.-pw.m1)*(1.-pw.esp)*(1.-bru) if viva and mov_n=="" else 0.; var ns:=banco.nome("sprint")
	if ws>.004 and ns!="": veste_clipe(banco.C[ns],fposmod(fz+float(banco.C[ns].fase),1.)*float(banco.C[ns].dur),ws)
	if mov_n!="": veste_clipe(banco.C[mov_n],mov_t,1.)
	var q:=[]; q.resize(no); for i in no: q[i]=sk.get_bone_pose_rotation(ii[i])
	var pp:=sk.get_bone_pose_position(ii[0]); var tem:=so_ant.size()==no
	if so_t<0. and tem: # começo de troca: guarda a diferença e a velocidade que cada osso tinha
		so_t=0.; so_q=[]; so_v=so_ve.duplicate(); for i in no: so_q.append(((so_ant[i] as Quaternion)*(q[i] as Quaternion).inverse()).normalized())
		so_p=so_pa-pp; so_vp=so_pv
	if so_t>=0. and so_t<so_d and so_q.size()==no:
		so_t+=dt; var x:=clampf(so_t/so_d,0.,1.); var k:=1.-x*x*x*(x*(x*6.-15.)+10.); var iv:=so_t*(1.-x)*(1.-x) # o embalo antigo continua um instante
		for i in no:
			var e:Vector3=so_v[i]*iv if so_v.size()==no else Vector3.ZERO; var l:=minf(e.length(),.35); var d:=Quaternion.IDENTITY.slerp(so_q[i],k); if l>.0005: d=Quaternion(e.normalized(),l)*d
			q[i]=(d*(q[i] as Quaternion)).normalized(); sk.set_bone_pose_rotation(ii[i],q[i])
		pp+=so_p*k+so_vp.limit_length(2.5)*iv*.6; sk.set_bone_pose_position(ii[0],pp)
	if tem and dt>.0005:
		so_ve.resize(no)
		for i in no:
			var r:=((q[i] as Quaternion)*(so_ant[i] as Quaternion).inverse()).normalized(); if r.w<0.: r=-r
			so_ve[i]=r.get_axis()*minf(r.get_angle()/dt,9.) if r.w<.99999 else Vector3.ZERO
		so_pv=(pp-so_pa)/dt
	so_ant=q; so_pa=pp
func veste_clipe(d:Dictionary,t:float,w:float):
	var o:=banco.onde(d,t); var a:=int(o.x); var b:=int(o.y); var Q:PackedFloat32Array=d.q; var no:=ii.size()
	for i in no:
		var u:=(a*no+i)*4; var v:=(b*no+i)*4; var q:=Quaternion(Q[u],Q[u+1],Q[u+2],Q[u+3]).slerp(Quaternion(Q[v],Q[v+1],Q[v+2],Q[v+3]),o.z).normalized()
		sk.set_bone_pose_rotation(ii[i],q if w>=.999 else sk.get_bone_pose_rotation(ii[i]).slerp(q,w))
	var p:=Clipes.v3(d.p,a).lerp(Clipes.v3(d.p,b),o.z); sk.set_bone_pose_position(ii[0],p if w>=.999 else sk.get_bone_pose_position(ii[0]).lerp(p,w))
func leva(s:String,p:Vector3,k:float,fr_:Vector3,nz_:Vector3,pl:=Vector3.ZERO): # mão até um ponto do mundo, dedos em fr_ e palma virada para nz_
	if k<=.001: return
	var inv:=sk.global_transform.affine_inverse(); var a:=gb("upperarm_"+s); var c:=gb("lowerarm_"+s); var f:=gb("hand_"+s); var L1:=a.origin.distance_to(c.origin); var L2:=c.origin.distance_to(f.origin); var q:Basis=quadro[s]; var fr:=(inv.basis*fr_).normalized(); var nz:=(inv.basis*nz_).normalized(); nz=(nz-fr*nz.dot(fr)).normalized()
	var R:=Basis(fr,nz.cross(fr) if s=="l" else fr.cross(nz),nz)*q.inverse(); var t:=inv*p-R*(q.x*.075+q.z*.02); t=f.origin.lerp(t,k); var d:=t-a.origin; var l:=clampf(d.length(),.12,(L1+L2)*.995); var dn:=d.normalized(); var x:=(L1*L1-L2*L2+l*l)/(2.*l); var hh:=sqrt(maxf(L1*L1-x*x,.00001)); var lado:=1. if s=="r" else -1.
	var pole:=(inv.basis*(global_basis.orthonormalized()*Vector3(.55*lado,-1.,.35) if pl==Vector3.ZERO else pl)).normalized(); pole=(pole-dn*pole.dot(dn)).normalized(); var ant:=c.origin-a.origin; ant-=dn*ant.dot(dn); pole=(ant.normalized()*(1.-k)+pole*(k+.001)).normalized(); pole=(pole-dn*pole.dot(dn)).normalized(); var j:=a.origin+dn*x+pole*hh
	gira("upperarm_"+s,Quaternion((c.origin-a.origin).normalized(),(j-a.origin).normalized())); c=gb("lowerarm_"+s); f=gb("hand_"+s); gira("lowerarm_"+s,Quaternion((f.origin-c.origin).normalized(),(a.origin+dn*l-c.origin).normalized())); f=gb("hand_"+s)
	var hb:=R*(rest["hand_"+s] as Transform3D).basis; if hb.determinant()>0.: sb("hand_"+s,Transform3D(Basis(f.basis.orthonormalized().get_rotation_quaternion().slerp(hb.orthonormalized().get_rotation_quaternion(),k)),f.origin))
var degrau:=false; var esc_p:=Vector3.ZERO; var esc_n:=Vector3.BACK; var esc_f:=0.; var esc_y:=0.; var esc_k:=0.; var porta_k:=0.; var porta_p:=Vector3.ZERO; var pende:=0.; var coice:=0.; var impacto:=Vector2.ZERO
func na_escada(): # cada mão e cada pé troca de degrau na sua vez: braço de um lado com a perna do outro
	var S:=Movimento.PASSO; var ld:=esc_n.cross(Vector3.UP).normalized(); var up:=Vector3.UP; var inv:=sk.global_transform.affine_inverse() # ld: direita de quem sobe... sinal conferido em jogo
	if ld.dot(global_basis.x)<0.: ld=-ld
	for z in [["r",0.,.13],["l",.5,-.13]]:
		var s:String=z[0]; var o:float=z[1]
		for m in 2: # 0 mão, 1 pé (lado oposto)
			var x:=esc_f+(o if m==0 else o+.5); var fl:=floorf(x); var fr:=x-fl; var sw:=smoothstep(.36,1.,fr); var y:=2.*S*(fl+sw-(o if m==0 else o+.5))+(1.846 if m==0 else .416); var ar_:=sin(clampf((fr-.36)/.64,0.,1.)*PI)
			if m==0: leva(s,esc_p+ld*float(z[2])*1.15+up*(y+.03+ar_*.04)+esc_n*(.045+.07*ar_),esc_k,up*.85-esc_n*.5,-esc_n,ld*signf(float(z[2]))-up*.25+esc_n*.6)
			else:
				var f:=gb("foot_"+s); var al:=inv*(esc_p+ld*float(z[2])*.95+up*(y+.10+ar_*.03)+esc_n*(.115+.09*ar_)); var kn:=(gb("calf_"+s).origin-gb("thigh_"+s).origin).normalized(); perna(s,f.origin.lerp(al,esc_k),Quaternion.IDENTITY,kn.lerp((inv.basis*(ld*signf(float(z[2]))*.75-esc_n*.6+up*.2)).normalized(),esc_k))
func arma_na_mao()->Transform3D: # onde a arma está se quem manda é a mão direita do clipe
	var s:="r"; var h:=gb("hand_r"); var hr:Transform3D=rest["hand_r"]; var qs:Basis=quadro[s]; var R:=h.basis.orthonormalized()*hr.basis.orthonormalized().inverse(); var T:=R*qs; var g:=Transform3D(Basis(T.x,T.y,-T.z),h.origin+R*(qs.x*.078+qs.z*.022)); return (sk.global_transform.orthonormalized()*g*palma(PEG[arma_n].d).affine_inverse()).orthonormalized()
# ---- arma guardada: longa cruzada nas costas (coronha acima do ombro direito), revólver no quadril. A mão leva por cima do ombro, por fora do corpo
var saque:=0.; var saque_k:=1.; var costas:={}; var sac_n:=0
var rel_t:=Transform3D(); var rel_q:=Transform3D(); var aj:={}; var camada:={} # tronco e quadril presos ao osso (o braço que mira não leva a arma guardada junto); aj: folga medida na roupa de cada personagem
static var AJ:={}
func tronco_b()->Transform3D: return mundo("spine_03").orthonormalized()*rel_t # x direita, y cima, z costas; origem no ombro direito
static func mira_b(f:Vector3,u:Vector3)->Basis: f=f.normalized(); u=(u-f*u.dot(f)).normalized(); return Basis(f.cross(u),u,-f)
const LUGAR:={"ak":[Vector3(-.085,.02,.05),.42,1.15,-.30,.46],"mosin":[Vector3(-.105,.05,.045),.62,1.15,-.32,.74]} # posição do punho (z = folga até a roupa), inclinação para a esquerda, giro, começo e fim da arma
func mede_costas(): # encosta cada arma na roupa deste personagem e costura a bandoleira no contorno do tronco
	var X:=Transform3D(); var no:Node3D=sk
	while no!=self: X=no.transform*X; no=no.get_parent()
	var R:=func(n:String)->Vector3: return X*(rest[n] as Transform3D).origin
	var up:Vector3=(R.call("neck_01")-R.call("spine_01")).normalized(); var dr:Vector3=R.call("upperarm_r")-R.call("upperarm_l"); dr=(dr-up*dr.dot(up)).normalized(); var T:=Transform3D(Basis(dr,up,dr.cross(up)),R.call("upperarm_r"))
	rel_t=(X*(rest.spine_03 as Transform3D)).orthonormalized().affine_inverse()*T; rel_q=(X*(rest.pelvis as Transform3D)).orthonormalized().affine_inverse()*Transform3D(T.basis,R.call("thigh_r")); var larg:float=R.call("upperarm_r").distance_to(R.call("upperarm_l"))
	if not AJ.has(quem):
		var inv:=T.affine_inverse(); var qd:Vector3=inv*(R.call("thigh_r") as Vector3); var F:={}; var A:={"cint":.05}
		for n in LUGAR: F[n]=[-9.,-9.,-9.,-9.,-9.,-9.,-9.,-9.]
		for n in pc:
			if n in P_.some and not n in usa: continue
			var m:MeshInstance3D=pc[n]; var V:PackedVector3Array=m.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]; var b0:=m.skin.get_bind_bone(0); if b0<0: b0=sk.find_bone(m.skin.get_bind_name(0))
			var M:=inv*X*sk.get_bone_global_rest(b0)*m.skin.get_bind_pose(0)
			for v in V:
				var p:=M*v; if p.y>.14 or p.y<-.95: continue
				if p.z>0. and p.x<.03 and p.x>-larg-.03:
					for g in LUGAR: var L:Array=LUGAR[g]; var f:=Vector2(-sin(float(L[1])),-cos(float(L[1]))); var d:=Vector2(p.x-L[0].x,p.y-L[0].y); var t:=(d.dot(f)-float(L[3]))/(float(L[4])-float(L[3])); if t>=0. and t<1. and absf(d.cross(f))<.05: F[g][int(t*8.)]=maxf(F[g][int(t*8.)],p.z)
				var h:=p-qd; if absf(h.y-.06)<.10 and absf(h.z-.08)<.07 and h.x<.17: A.cint=maxf(A.cint,h.x)
		for g in LUGAR: # reta que encosta sem furar: a de menor vão total
			var L:Array=LUGAR[g]; var bom:=1e9
			for k in 25:
				var inc:=(k-12)*.02; var z0:=-9.; var soma:=0.
				for i in 8: if F[g][i]>-1.: z0=maxf(z0,F[g][i]-inc*lerpf(L[3],L[4],(i+.5)/8.))
				for i in 8: if F[g][i]>-1.: soma+=z0+inc*lerpf(L[3],L[4],(i+.5)/8.)-F[g][i]
				if soma<bom: bom=soma; A[g]=[z0,inc]
		A["fita"]=fita(inv*X,larg,qd.y+.13); AJ[quem]=A; if G.args.has("auto"): print("COSTAS %s mosin %s ak %s cintura %.3f"%[quem,A.mosin,A.ak,A.cint])
	aj=AJ[quem]; bando=MeshInstance3D.new(); var dono:MeshInstance3D=pc[P_.corta[0]]; bando.mesh=aj.fita; bando.skin=dono.skin; dono.get_parent().add_child(bando); bando.transform=dono.transform; bando.skeleton=dono.skeleton; bando.set_surface_override_material(0,G.mat("bandoleira","pele",false)); bando.cast_shadow=0; bando.extra_cull_margin=4.; bando.visible=false
var bando:MeshInstance3D
func fita(I:Transform3D,larg:float,baixo:float)->ArrayMesh: # tira de couro esticada do ombro direito ao quadril esquerdo, com os pesos do tecido que está embaixo
	var a:=Vector2(-larg*.17,.06); var b:=Vector2(-larg+.02,baixo); var e:=Vector3((b-a).normalized().x,(b-a).normalized().y,0); var nrm:=Vector3(-e.y,e.x,0); var cen:=Vector3((a.x+b.x)*.5,(a.y+b.y)*.5,0.); const N:=56
	var P:=[]; var viz:=[]; var zs:=0.; var M:=Transform3D(); var Bo:PackedInt32Array; var We:PackedFloat32Array; var nb:=4
	for c in P_.corta: # todas as peças do tronco dão o contorno; a primeira empresta os pesos
		var m:MeshInstance3D=pc[c]; var A:=m.mesh.surface_get_arrays(0); var V:PackedVector3Array=A[Mesh.ARRAY_VERTEX]; var U:PackedVector2Array=A[Mesh.ARRAY_TEX_UV2]; var b0:=m.skin.get_bind_bone(0); if b0<0: b0=sk.find_bone(m.skin.get_bind_name(0))
		var Mc:=I*sk.get_bone_global_rest(b0)*m.skin.get_bind_pose(0); var prim:bool=c==P_.corta[0]
		if prim: M=Mc; Bo=A[Mesh.ARRAY_BONES]; We=A[Mesh.ARRAY_WEIGHTS]; nb=Bo.size()/V.size()
		for i in V.size():
			if U[i].x>.35: continue
			var p:=Mc*V[i]; if p.y>.13: continue
			p-=cen; var d:=absf(p.dot(nrm)); if d>.07 or absf(p.dot(e))>.5 or absf(p.z)>.4: continue
			if prim: viz.append([p+cen,i])
			if d<.030: P.append(p); zs+=p.z
	cen.z=zs/maxi(P.size(),1); var rr:=[]; rr.resize(N); rr.fill(0.)
	for q:Vector3 in P: var z:=q.z-cen.z; var k:=posmod(int(floorf(atan2(z,q.dot(e))/TAU*N)),N); rr[k]=maxf(rr[k],Vector2(q.dot(e),z).length())
	for v in 3: # couro esticado: nunca afunda entre dois pontos altos, e cobre os vãos onde não há tecido
		var c:=rr.duplicate()
		for k in N:
			for j in range(1,15):
				var r1:float=c[posmod(k-j,N)]; var r2_:float=c[(k+j)%N]; if r1>0. and r2_>0.: rr[k]=maxf(rr[k],2.*r1*r2_*cos(j*TAU/N)/(r1+r2_))
	var r2:=rr.duplicate(); var vi:=[]
	for v in 2: var c:=r2.duplicate(); for k in N: r2[k]=maxf((c[k-1]+c[k]*2.+c[(k+1)%N])*.25,rr[k])
	for k in N:
		var an:=(k+.5)/N*TAU; var pt:=cen+(e*cos(an)+Vector3(0,0,1)*sin(an))*float(r2[k]); var md:=1e9; var mi:=0
		for q in viz: var d:=pt.distance_squared_to(q[0]); if d<md: md=d; mi=q[1]
		vi.append(mi)
	var W:=[]; W.resize(Mesh.ARRAY_MAX); var vs:=PackedVector3Array(); var ns:=PackedVector3Array(); var uv:=PackedVector2Array(); var ta:=PackedFloat32Array(); var bo:=PackedInt32Array(); var we:=PackedFloat32Array(); var ix_:=PackedInt32Array(); var Mi:=M.affine_inverse()
	for k in N+1:
		var kk:=k%N; var an:=(kk+.5)/N*TAU; var dv:=e*cos(an)+Vector3(0,0,1)*sin(an); var tg:=(-e*sin(an)+Vector3(0,0,1)*cos(an))
		for z in [[-.019,.003],[-.016,.012],[.016,.012],[.019,.003]]:
			vs.append(Mi*(cen+dv*(float(r2[kk])+float(z[1]))+nrm*float(z[0]))); ns.append((Mi.basis*(dv+nrm*float(z[0])*22.)).normalized()); uv.append(Vector2(float(z[0])*25.+.5,k*.4)); var tl:=(Mi.basis*tg).normalized(); ta.append_array([tl.x,tl.y,tl.z,1.])
			for j in nb: bo.append(Bo[maxi(vi[kk],0)*nb+j]); we.append(We[maxi(vi[kk],0)*nb+j])
		if k<N: for q in 3: var o:=k*4+q; ix_.append_array([o,o+4,o+1,o+1,o+4,o+5])
	W[Mesh.ARRAY_VERTEX]=vs; W[Mesh.ARRAY_NORMAL]=ns; W[Mesh.ARRAY_TANGENT]=ta; W[Mesh.ARRAY_TEX_UV]=uv; W[Mesh.ARRAY_BONES]=bo; W[Mesh.ARRAY_WEIGHTS]=we; W[Mesh.ARRAY_INDEX]=ix_
	var am:=ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,W,[],{},Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS if nb==8 else 0); return am
func guardada(n:String)->Transform3D:
	if n=="revolver": var Q:=mundo("pelvis").orthonormalized()*rel_q; return Transform3D(Q.basis*mira_b(Vector3(.06,-1.,-.10),Vector3(0,.1,-1.)),Q*Vector3(float(aj.cint)+.014,.075,.085)) # coronha para trás, como num coldre
	var T:=tronco_b(); var L:Array=LUGAR.get(n,LUGAR.ak); var A:Array=aj.get(n,aj.ak); var a:=float(L[1])*(1.-.25*bru); var f:=Vector3(-sin(a),-cos(a),float(A[1])+.13*bru).normalized(); var u:=Vector3(0,0,-1).rotated(f,L[2]); var pp:Vector3=L[0]; pp.z+=float(A[0])+float(camada.get(n,0.))*.052
	return Transform3D(T.basis*mira_b(f,u),T*pp)
func trajeto(ini:Transform3D,n:String,s:float)->Transform3D: # s 0: na mão; 1: guardada
	var T:=tronco_b(); var Ti:=T.affine_inverse(); var a:=Ti*ini.orthonormalized(); var z:=Ti*guardada(n); var K:=[a]
	if n=="revolver": K.append(Transform3D(mira_b(Vector3(.10,-.45,-.90),Vector3(0,1,-.4)),z.origin+Vector3(.055,.08,-.17))); K.append(Transform3D(z.basis,z.origin+Vector3(.040,.075,-.03)))
	else: K.append(Transform3D(mira_b(Vector3(.06,.90,-.50),Vector3(0,.5,.9)),Vector3(.0,-.09,-.35))); K.append(Transform3D(mira_b(Vector3(.10,.62,.78),Vector3(-.2,-.78,.62)),Vector3(.135,.17,-.06))); K.append(Transform3D(mira_b(Vector3(.02,-.42,.90),Vector3(-.45,-.8,-.4)),Vector3(.06,.20,z.origin.z+.02)))
	K.append(z); var m:=K.size()-1; var x:=clampf(s,0.,1.)*m; var i:=mini(int(x),m-1); var u:=x-i; var A:Transform3D=K[maxi(i-1,0)]; var B:Transform3D=K[i]; var C:Transform3D=K[i+1]; var D:Transform3D=K[mini(i+2,m)]
	var q:=B.basis.get_rotation_quaternion().spherical_cubic_interpolate(C.basis.get_rotation_quaternion(),A.basis.get_rotation_quaternion(),D.basis.get_rotation_quaternion(),u); return T*Transform3D(Basis(q.normalized()),B.origin.cubic_interpolate(C.origin,A.origin,D.origin,u))
var fora_n:="" # qual arma longa está por fora
func leva_costas(L:Array): # quais armas o corpo carrega guardadas agora
	var dt:=get_process_delta_time(); var lg:=L.filter(func(n): return n!="revolver"); var mexe:=arma_n if saque>.02 and arma and arma_n!="revolver" else ""
	if mexe!="" and not lg.is_empty() and sac_n==0: sac_n=1; if saque<.5: fora_n=mexe # a que está sendo guardada assenta por cima da outra
	if mexe=="": sac_n=0
	if lg.size()==1 and mexe=="": fora_n=""
	for n in LUGAR: # a de fora abre passagem quando a de baixo sai
		var al:=1. if n==fora_n else 0.; if mexe!="" and n!=mexe and n==fora_n: al=1.+2.4*sin(clampf(saque,0.,1.)*PI*.5)*float(saque>.3)
		camada[n]=lerpf(float(camada.get(n,al)),al,1.-exp(-(7. if n!=mexe else 40.)*dt))
	bando.visible=visto and (not lg.is_empty() or arma_n in LUGAR)
	for n in costas.keys(): if not n in L: costas[n].queue_free(); costas.erase(n)
	for n in L:
		if costas.has(n) or not ResourceLoader.exists("res://a/arma/%s.glb"%n): continue
		var g:Node3D=load("res://a/arma/%s.glb"%n).instantiate(); add_child(g); g.top_level=true; costas[n]=g
		for m:MeshInstance3D in g.find_children("*","MeshInstance3D",true,false):
			m.cast_shadow=0; m.extra_cull_margin=2.
			for i in m.mesh.get_surface_count(): m.set_surface_override_material(i,G.mat(m.mesh.surface_get_material(i).resource_name,"pele"))
func perna(s:String,alvo_:Vector3,incl:Quaternion,joelho:=Vector3.ZERO): # dois ossos: leva o pé ao chão sem mudar o jeito do joelho
	var a:=gb("thigh_"+s); var c:=gb("calf_"+s); var f:=gb("foot_"+s); var L1:=a.origin.distance_to(c.origin); var L2:=c.origin.distance_to(f.origin); var d:=alvo_-a.origin; var l:=clampf(d.length(),.15,(L1+L2)*.998); var dn:=d.normalized(); var x:=(L1*L1-L2*L2+l*l)/(2.*l); var hh:=sqrt(maxf(L1*L1-x*x,.00001))
	var pole:=c.origin-a.origin; pole-=dn*pole.dot(dn); if pole.length()<.012: pole=sk.global_transform.basis.orthonormalized().inverse()*(-global_basis.z); pole-=dn*pole.dot(dn)
	if joelho!=Vector3.ZERO: pole=joelho-dn*joelho.dot(dn) # na escada o joelho aponta sempre para o mesmo lado
	var j:=a.origin+dn*x+pole.normalized()*hh; gira("thigh_"+s,Quaternion((c.origin-a.origin).normalized(),(j-a.origin).normalized())); c=gb("calf_"+s); var f2:=gb("foot_"+s); gira("calf_"+s,Quaternion((f2.origin-c.origin).normalized(),(a.origin+dn*l-c.origin).normalized())); sb("foot_"+s,Transform3D((Basis(incl)*f.basis).orthonormalized(),gb("foot_"+s).origin))
var passa:=false; var passa_k:=0.; var topo:=0.; var face:=Vector3.ZERO; var rumo:=Vector3.ZERO; var apoio_k:=0. # transposição: topo e face da cerca, peso da mão apoiada
func pes_cerca(): # recolhe a perna que cruza a cerca
	var inv:=sk.global_transform.affine_inverse(); var up:=(inv.basis*Vector3.UP).normalized(); var es:=inv.basis.get_scale().x
	for s in ["l","r"]:
		var f:=mundo("foot_"+s).origin; var x:=(f-face).dot(rumo)-.07; var k:=1.-smoothstep(.12,.55,absf(x)); var falta:=minf(topo+.13,mundo("thigh_"+s).origin.y-.22)-f.y
		if k>0. and falta>0.: perna(s,gb("foot_"+s).origin+up*falta*k*passa_k*es,Quaternion.IDENTITY)
func apoia(s:String,p:Vector3,k:float): # mão no topo da cerca
	var inv:=sk.global_transform.affine_inverse(); var a:=gb("upperarm_"+s); var c:=gb("lowerarm_"+s); var f:=gb("hand_"+s); var L1:=a.origin.distance_to(c.origin); var L2:=c.origin.distance_to(f.origin); var t:=inv*p; var es:=inv.basis.get_scale().x
	k*=1.-smoothstep(1.02,1.35,t.distance_to(a.origin)/(L1+L2)); if k<=.001: return
	var Q:={}; for b in BR: if ix.has(b+s): Q[b]=sk.get_bone_pose_rotation(ix[b+s])
	var kk:=k; k=1.; var d:=t-a.origin; var l:=clampf(d.length(),.12*es,(L1+L2)*.995); var dn:=d.normalized(); var x:=(L1*L1-L2*L2+l*l)/(2.*l); var hh:=sqrt(maxf(L1*L1-x*x,.00001)); var lado:=1. if s=="r" else -1.
	var pole:=(inv.basis*(global_basis.orthonormalized()*Vector3(.75*lado,-.35,.6))).normalized(); pole=(pole-dn*pole.dot(dn)).normalized(); var j:=a.origin+dn*x+pole*hh
	gira("upperarm_"+s,Quaternion((c.origin-a.origin).normalized(),(j-a.origin).normalized())); c=gb("lowerarm_"+s); f=gb("hand_"+s); gira("lowerarm_"+s,Quaternion((f.origin-c.origin).normalized(),(a.origin+dn*l-c.origin).normalized()))
	f=gb("hand_"+s); var q:Basis=quadro[s]; var fr:=(inv.basis*(rumo+Vector3.DOWN*.25)).normalized(); var nz:=(inv.basis*Vector3.DOWN).normalized(); nz=(nz-fr*nz.dot(fr)).normalized(); var R:=Basis(fr,nz.cross(fr) if s=="l" else fr.cross(nz),nz)*q.inverse(); var hb:=R*(rest["hand_"+s] as Transform3D).basis
	if hb.determinant()>0.: sb("hand_"+s,Transform3D(Basis(f.basis.orthonormalized().get_rotation_quaternion().slerp(hb.orthonormalized().get_rotation_quaternion(),k)),f.origin))
	for b in Q: var i:int=ix[b+s]; sk.set_bone_pose_rotation(i,(Q[b] as Quaternion).slerp(sk.get_bone_pose_rotation(i),kk)) # mistura junta a junta
var tv_p:={"l":Vector3.ZERO,"r":Vector3.ZERO}; var tv_o:={"l":Vector3.ZERO,"r":Vector3.ZERO}; var tv_a:={"l":Vector3.ZERO,"r":Vector3.ZERO}; var tv:={"l":false,"r":false}; var trava_pe:bool=G.args.get("trava","1")=="1"
func trava(s:String,dt:float)->Vector3: # pé de apoio fica preso no ponto do chão onde pisou; ao sair do chão a diferença some aos poucos
	var b:=mundo("ball_"+s).origin; var ant:Vector3=tv_a[s]; tv_a[s]=b; var al:float=b.y-chao-pe_o[s]; var mv:=Vector2(b.x-ant.x,b.z-ant.z).length()/maxf(dt,.001); var o:Vector3=tv_o[s]
	if not trava_pe or no_chao<.9 or mv>20.: tv[s]=false; tv_o[s]=Vector3.ZERO; return Vector3.ZERO
	var fol:=clampf(vsu-1.2,0.,3.5); var pisa:bool=al<(.085 if tv[s] else .058)+fol*.004 and mv<(1.9 if tv[s] else 1.2)+fol*.42 # correndo o pé chega mais rápido ao chão
	if pisa:
		if not tv[s]: tv_p[s]=b+o
		var q:Vector3=tv_p[s]-b; q.y=0.; var mx:=.17+fol*.022
		if q.length()>mx: q=q.normalized()*mx; tv_p[s]=b+q
		o=q
	else: o*=exp(-11.*dt)
	tv[s]=pisa; o.y=0.; tv_o[s]=o; return o
func pes(dt:float): # pés acompanham degrau e ladeira
	if not viva or not is_inside_tree(): return
	if mov_n!="" and not mov_n.begins_with("parede") and mov_n!="espera" or degrau: tv={"l":false,"r":false}; tv_o={"l":Vector3.ZERO,"r":Vector3.ZERO}; pe_o={"l":0.,"r":0.}; quad=0.; return
	if passa: pes_cerca(); tv_o={"l":Vector3.ZERO,"r":Vector3.ZERO}; return
	var ss:=get_world_3d().direct_space_state; var inv:=sk.global_transform.affine_inverse(); var up:=(inv.basis*Vector3.UP).normalized(); var baixo:=0.; var N:={}
	for s in ["l","r"]:
		var p:=mundo("foot_"+s).origin; var q:=PhysicsRayQueryParameters3D.create(Vector3(p.x,chao+.55,p.z),Vector3(p.x,chao-.55,p.z),1); var h:=ss.intersect_ray(q) if no_chao>.02 else {}
		var o:=clampf(h.position.y-chao,-.30,.38) if h and h.normal.y>.6 else 0.; pe_o[s]=lerpf(pe_o[s],o*no_chao,1.-exp(-16.*dt)); N[s]=h.normal if h and h.normal.y>.6 else Vector3.UP; baixo=minf(baixo,pe_o[s])
	quad=lerpf(quad,baixo,1.-exp(-12.*dt)); var es:=inv.basis.get_scale().x; var dif:=(chao-global_position.y)
	var tl:=trava("l",dt); var tt:=trava("r",dt); var O:={"l":tl,"r":tt}
	for s in ["l","r"]: O[s].y+=maxf(.012-(mundo("ball_"+s).origin.y-chao),0.)*no_chao # a ponta nunca entra no chão
	if absf(quad)+absf(pe_o.l)+absf(pe_o.r)<.004 and absf(dif)<.004 and O.l.length()+O.r.length()<.002: return
	var F:={"l":gb("foot_l").origin,"r":gb("foot_r").origin}; var pv:=gb("pelvis"); pv.origin+=up*quad*es; sb("pelvis",pv)
	for s in ["l","r"]:
		var n:Vector3=(inv.basis*(N[s] as Vector3)).normalized(); perna(s,F[s]+up*(pe_o[s]+dif*no_chao)*es+inv.basis*(O[s] as Vector3),Quaternion.IDENTITY.slerp(Quaternion(up,n),.75*no_chao))

func pose(): # depois de passo(): ajusta coluna, cabeça e braços
	if saque>0. and arma: var g_:=sin(saque*PI); tronco-=.30*g_; pende+=.10*g_ # o ombro abre para a mão passar
	var inv:=sk.global_transform.affine_inverse(); var cb:=inv.basis.orthonormalized(); var dir:=(cb*global_basis.x).normalized(); var up:=(cb*Vector3.UP).normalized()
	var fr:=up.cross(dir).normalized()
	for s in ["l","r"]: var k:=-1. if s=="l" else 1.; gira("clavicle_"+s,Quaternion(fr,OMB*k)); gira("upperarm_"+s,Quaternion(fr,(OMB2-OMB)*k))
	if absf(pitch)>.001 or absf(tronco)>.001:
		for b in [["spine_01",.18],["spine_02",.22],["spine_03",.22]]: gira(b[0],Quaternion(up,tronco*b[1]*1.6*(1.-bru))*Quaternion(dir,pitch*b[1]*(1.-bru*.6)))
		gira("neck_01",Quaternion(dir,pitch*.18)); gira("head",Quaternion(dir,pitch*.2))
	if absf(pende)>.003: # inclina o tronco para espiar, a cabeça fica mais na vertical
		for b in [["spine_01",.16],["spine_02",.16],["spine_03",.12]]: gira(b[0],Quaternion(fr,pende*b[1]))
		gira("head",Quaternion(fr,-pende*.18))
	if absf(coice)>.001: gira("spine_02",Quaternion(dir,coice*.35)); gira("spine_03",Quaternion(dir,coice*.6)*Quaternion(up,-coice*.5)); gira("neck_01",Quaternion(dir,-coice*.5))
	if impacto.length()>.002: gira("spine_02",Quaternion(dir,impacto.y)*Quaternion(up,impacto.x)); gira("head",Quaternion(dir,impacto.y*.8))
	if olhar!=Vector2.ZERO:
		gira("neck_01",Quaternion(up,olhar.x*.45)*Quaternion(dir,olhar.y*.4)); gira("head",Quaternion(up,olhar.x*.55)*Quaternion(dir,olhar.y*.6))
	if arma:
		if saque>0.: alvo=trajeto(alvo,arma_n,saque); ik=minf(ik,saque_k)
		arma.global_transform=alvo
		if ik>.001:
			var P:Dictionary=PEG[arma_n]; braco("r",palma(P.d),mao_d,mix_d,ik,inv); var so:=maxf(maxf(maxf(solta_e,smoothstep(.03,.22,saque)),apoio_k),maxf(porta_k,1.-ik)); if so<.999: braco("l",palma(P.e),mao_e,mix_e,ik*(1.-so),inv)
			fecha("r",(dedos_d*(1.-.75*mix_d)+.45*mix_d)*lerpf(1.,lerpf(.45,1.,smoothstep(.80,1.,saque_k)),smoothstep(.3,.6,saque)),true); fecha("l",lerpf(dedos_e*(1.28 if arma_n=="mosin" else 1.),.55,mix_e),false)
		if esc_k>.01: fecha("r",lerpf(dedos_d,1.05,esc_k),false); fecha("l",lerpf(dedos_e,1.05,esc_k),false)
	else: var kd:=lerpf(.32,1.05,esc_k); fecha("r",kd,false); fecha("l",kd,false)
	for n in costas: costas[n].global_transform=guardada(n)
	if mov_n=="nada_peito": # a pernada fica embaixo da água
		for s in ["l","r"]: var fo:=mundo("foot_"+s).origin; var so2:=smoothstep(-.26,.10,fo.y)*(fo.y+.26)*.85; if so2>.002: perna(s,inv*(fo+Vector3.DOWN*so2),Quaternion.IDENTITY,inv.basis*(Vector3.DOWN-global_basis.z*.3))
	if esc_k>.001: na_escada()
	if porta_k>.001: var m_:="l" if arma else "r"; var fd:=-global_basis.z; fd.y=0.; fd=fd.normalized(); var fre:=smoothstep(.05,.35,(porta_p-global_position).dot(fd)); porta_k*=fre; leva(m_,porta_p-fd*.04,porta_k,Vector3.UP*.55+fd*.8,fd); fecha(m_,.25,false)
	if apoio_k>.001: var ld:=rumo.cross(Vector3.UP); for s in (["l"] if arma else ["l","r"]): apoia(s,Vector3(face.x,topo+.07,face.z)+rumo*.03+ld*(.24 if s=="r" else -.24),apoio_k)
static func palma(a:Array)->Transform3D: var f:Vector3=a[1].normalized(); var t:Vector3=a[2]; t=(t-f*t.dot(f)).normalized(); return Transform3D(Basis(f,t,f.cross(t)),a[0])
var f_ant:={}; var q_ant:={}; var q_arma:={}; var giro_c:={"l":0.,"r":0.} # giro do cotovelo em volta da linha ombro-mão
func custo_b(dn:Vector3,x:float,hh:float,pole:Vector3,w:float,d:Vector3,F0:Basis,hq:Basis,f0:Vector3,s:String)->float: # desconforto: torção do antebraço + dobra do punho + cotovelo fora do natural
	var e:=dn*x+pole.rotated(dn,w)*hh; var u1:=e.normalized(); var f1:=(d-e).normalized(); var ax:=u1.cross(f1).normalized(); var q:=(hq*(Basis(f1,ax,f1.cross(ax))*F0).inverse()).get_rotation_quaternion(); var ta:float=torc[s]; var tw:float=wrapf(2.*atan2(Vector3(q.x,q.y,q.z).dot(f1),q.w)-ta,-PI,PI)+ta; var db:=(hq*f0).angle_to(f1)
	return tw*tw/1.7+db*db/1.0+w*w/1.1
var torc:={"l":0.,"r":0.} # torção do punho pedida à mão (rad), para os testes
var via:=1. # 0: mão na frente do ombro; 1: mão na arma
const BR:=["clavicle_","upperarm_","lowerarm_","lowerarm_twist_01_","lowerarm_twist_02_","hand_"]
func braco(s:String,pal:Transform3D,alt,mx:float,k:float,inv:Transform3D): # entre o clipe e a arma a mistura é junta a junta: o braço faz arco, não atravessa o corpo nem vira de repente
	var lg:=s=="r" and saque>.5 and arma_n!="revolver"; via=smoothstep(.38,1.,k) if lg else 1.
	if k>.999: braco_(s,pal,alt,mx,1.,inv); if atras.get(s,false) or saque>.02: segura_giro(s); return
	if lg: k=smoothstep(0.,.55,k)
	var Q:={}; for b in BR: if ix.has(b+s): Q[b]=[sk.get_bone_pose_rotation(ix[b+s]),sk.get_bone_pose_position(ix[b+s])]
	braco_(s,pal,alt,mx,1.,inv)
	for b in Q: var i:int=ix[b+s]; sk.set_bone_pose_rotation(i,(Q[b][0] as Quaternion).slerp(sk.get_bone_pose_rotation(i),k)); sk.set_bone_pose_position(i,(Q[b][1] as Vector3).lerp(sk.get_bone_pose_position(i),k))
	segura_giro(s)
var gant:={}; var atras:={} # giro de cada junta no quadro anterior, para a mistura nunca dar tranco
func segura_giro(s:String):
	var fr:=Engine.get_process_frames(); var mx:=(11. if saque<=.02 else 15.)*minf(get_process_delta_time(),.05); var at:=false; var presa:bool=saque>.02 and saque_k>.999 and not atras.get(s,false) # mão fechada na arma: só acompanha
	for b in BR:
		if not ix.has(b+s): continue
		var i:int=ix[b+s]; var q:=sk.get_bone_pose_rotation(i); var a:Array=gant.get(b+s,[q,fr])
		if fr-int(a[1])<=1: var an:=(a[0] as Quaternion).angle_to(q); if an>mx and not presa: q=(a[0] as Quaternion).slerp(q,mx/an); sk.set_bone_pose_rotation(i,q); at=true
		gant[b+s]=[q,fr]
	atras[s]=at
func braco_(s:String,pal:Transform3D,alt,mx:float,k:float,inv:Transform3D):
	var q:=pal
	if alt!=null and mx>0.: q=Transform3D(Basis(pal.basis.get_rotation_quaternion().slerp(alt.basis.get_rotation_quaternion(),mx)),pal.origin.lerp(alt.origin,mx))
	var dt:=minf(get_process_delta_time(),.05); var qa:Transform3D=q_ant.get(s,q) if q_arma.get(s,"")==arma_n else q # a mão desliza até o novo ponto da arma, nunca salta
	if qa!=q: var an:=qa.basis.get_rotation_quaternion().angle_to(q.basis.get_rotation_quaternion()); var ds:=qa.origin.distance_to(q.origin); var kp:=minf(minf(1.,2.6*dt/maxf(ds,.0001)),12.*dt/maxf(an,.0001)); q=Transform3D(Basis(qa.basis.get_rotation_quaternion().slerp(q.basis.get_rotation_quaternion(),kp)),qa.origin.lerp(q.origin,kp))
	q_ant[s]=q; q_arma[s]=arma_n
	var Wq:=alvo*q
	if s=="r" and via<.999: # buscando ou largando a arma nas costas: a mão passa pela frente do ombro
		var Wm:=tronco_b()*palma([Vector3(.075,-.09,-.24),Vector3(-.12,.95,.25),Vector3(.75,.10,-.65)]); var pm:=Wm.origin.lerp(Wq.origin,via)+tronco_b().basis*Vector3(.05,.10,0)*sin(via*PI); Wq=Transform3D(Basis(Wm.basis.orthonormalized().get_rotation_quaternion().slerp(Wq.basis.orthonormalized().get_rotation_quaternion(),via)),pm)
	var g:=inv*Wq; var gb_:=g.basis.orthonormalized(); var qs:Basis=quadro[s]; var tgt:=Basis(gb_.x,gb_.y,gb_.z if s=="l" else -gb_.z) # normal da palma
	var hr:Transform3D=rest["hand_"+s]; var R:=tgt*qs.inverse(); var hb:=R*hr.basis; var hp:=g.origin-R*(qs.x*.078+qs.z*.022)
	var fa:Vector3=f_ant.get(s,Vector3.ZERO)
	if fa!=Vector3.ZERO:
		var fm:=(R*(hr.origin-(rest["lowerarm_"+s] as Transform3D).origin).normalized()).normalized(); var exc:=minf(fm.angle_to(fa)-1.08,.62); var ei:=fm.cross(fa)
		if exc>0. and ei.length()>.05: R=Basis(ei.normalized(),exc*.7)*R; hb=R*hr.basis; hp=g.origin-R*(qs.x*.078+qs.z*.022)
	var cur_h:=gb("hand_"+s); if k<.999: hp=cur_h.origin.lerp(hp,k); hb=Basis(cur_h.basis.get_rotation_quaternion().slerp(hb.get_rotation_quaternion(),k))
	var a:=gb("upperarm_"+s).origin; var L:Vector2=len_[s]; var d:=hp-a; var l:=d.length(); var alc:=(L.x+L.y)*.995
	if l>alc: # estica a clavícula quando falta braço
		var falta:=d.normalized()*minf(l-alc,.09); var c:=gb("clavicle_"+s); c.origin+=falta; sb("clavicle_"+s,c); a+=falta; d=hp-a; l=minf(d.length(),alc)
	var dn:=d.normalized(); var x:=(L.x*L.x-L.y*L.y+l*l)/(2.*l); var hh:=sqrt(maxf(L.x*L.x-x*x,.0004)); var cb:=inv.basis.orthonormalized(); var lado:=1. if s=="r" else -1.
	var pole:Vector3=cb*(global_basis.orthonormalized()*Vector3(.62*lado,-1.,.30).lerp(Vector3(.75,.55,-.75) if arma_n!="revolver" else Vector3(.35,-1.,.55),smoothstep(.35,.8,saque)*via if s=="r" else 0.)); pole=(pole-dn*pole.dot(dn)).normalized()
	var u0:Vector3=(rest["lowerarm_"+s].origin-rest["upperarm_"+s].origin).normalized(); var f0:Vector3=(hr.origin-rest["lowerarm_"+s].origin).normalized(); var ax0:=u0.cross(f0).normalized(); var F0:=Basis(f0,ax0,f0.cross(ax0)).inverse(); var hq:=Basis(hb*hr.basis.inverse())
	var w:float=giro_c[s]; var h_:=.14; var c0:=custo_b(dn,x,hh,pole,w-h_,hp-a,F0,hq,f0,s); var c1:=custo_b(dn,x,hh,pole,w,hp-a,F0,hq,f0,s); var c2:=custo_b(dn,x,hh,pole,w+h_,hp-a,F0,hq,f0,s)
	var g1:=(c2-c0)/(2.*h_); var g2:=maxf(absf((c2-2.*c1+c0)/(h_*h_)),.6); var lw:=.35 if s=="r" and saque>.02 and arma_n=="revolver" else 1.15; w=clampf(w-clampf(g1/g2,-3.5*dt,3.5*dt),-lw,lw); giro_c[s]=w
	pole=pole.rotated(dn,w); var e:=a+dn*x+pole*hh; var u1:=(e-a).normalized(); var f1:=(hp-e).normalized(); var ax1:=u1.cross(f1).normalized(); f_ant[s]=f1
	var Fu:=Basis(u1,ax1,u1.cross(ax1))*Basis(u0,ax0,u0.cross(ax0)).inverse(); sb("upperarm_"+s,Transform3D(Fu*rest["upperarm_"+s].basis,a))
	var Fl:=Basis(f1,ax1,f1.cross(ax1))*Basis(f0,ax0,f0.cross(ax0)).inverse()
	var dq:=(Basis(hb*hr.basis.inverse())*Fl.inverse()).get_rotation_quaternion(); var tw:=2.*atan2(Vector3(dq.x,dq.y,dq.z).dot(f1),dq.w); tw=wrapf(tw-torc[s],-PI,PI)+torc[s]; tw=tw if absf(tw)<3.6 else wrapf(tw,-PI,PI); torc[s]=tw # metade da torção do punho vai para o antebraço
	var Fb:=Fl; Fl=Basis(f1,tw*(.12 if ix.has("lowerarm_twist_01_"+s) else .55))*Fl; sb("lowerarm_"+s,Transform3D(Fl*rest["lowerarm_"+s].basis,e)); sb("hand_"+s,Transform3D(hb,hp))
	for z in [["lowerarm_twist_02_",.42],["lowerarm_twist_01_",.78]]:
		var nn:String=z[0]+s; if ix.has(nn): var r0:Transform3D=rest[nn]; sb(nn,Transform3D(Basis(f1,tw*z[1])*Fb*r0.basis,e+Fb*(r0.origin-rest["lowerarm_"+s].origin)))
func fecha(s:String,k:float,gatilho:bool):
	k+=.035*sin(G.tm*1.15+(1.7 if s=="l" else 0.))+.02*sin(G.tm*2.9) # a mão nunca fica congelada
	for f in ["index","middle","ring","pinky"]:
		var A:Array=[.95,1.25,.8]; if f=="index" and gatilho: A=[lerpf(.24,.40,gat),lerpf(.55,1.0,gat),.4]
		for j in 3:
			var n:="%s_0%d_%s"%[f,j+1,s]; var r:=sk.get_bone_rest(ix[n]).basis.get_rotation_quaternion(); var eixo:Vector3=(rest[n].basis.inverse()*curl[s]).normalized(); sk.set_bone_pose_rotation(ix[n],r*Quaternion(eixo,A[j]*(k if not(f=="index" and gatilho) else 1.)))
	for j in 3:
		var n:="thumb_0%d_%s"%[j+1,s]; var r:=sk.get_bone_rest(ix[n]).basis.get_rotation_quaternion(); var eixo:Vector3=(rest[n].basis.inverse()*(curl[s]*.45-quadro[s].x*(1. if s=="r" else -1.)*.6)).normalized(); sk.set_bone_pose_rotation(ix[n],r*Quaternion(eixo,[.22,.30,.35][j]*k))
func peca(n:String,desl:=Vector3.ZERO,rot:=Vector3.ZERO):
	if pecas.has(n): var b:Transform3D=base[n]; pecas[n].transform=Transform3D(b.basis*Basis.from_euler(rot),b.origin+desl)
