class_name Corpo extends Node3D
# Corpo do sobrevivente: animação capturada + coluna que acompanha o olhar + braços por IK na arma. Serve ao jogador.
# Cada personagem: malha + capturas próprias (tools/bl_pers.py, bl_q_anim.py), peças->textura, o que some em primeira pessoa e o que é recortado perto da câmera
const PERS:={
"sobrevivente":{"nome":"Sobrevivente","desc":"Sobrevivente da muralha: jaqueta gasta, camisa xadrez, bandana, mochila e joelheiras. Modelo próprio, esculpido no estúdio","partes":{"su_cabeca":"su_cabeca","su_colo":"su_cabeca","su_olho":"su_olho","su_jaquetaE":"su_jaquetaE","su_jaquetaD":"su_jaquetaD","su_troncoE":"su_jaquetaE","su_troncoD":"su_jaquetaD","su_calcaD":"su_calcaD","su_calcaE":"su_calcaE","su_regata":"su_regata","su_camisa":"su_camisa","su_capuz":"su_capuz","su_lenco":"su_lenco","su_mochila":"su_mochila","su_botaD":"su_botaD","su_botaE":"su_botaE","su_joelheiras":"su_joelheiras","su_coldre":"su_coldre","su_faca":"su_faca","su_bracoD":"su_bracoD","su_bracoE":"su_bracoE","su_luvaD":"su_luvaD","su_luvaE":"su_luvaE","su_bracadeira":"su_bracadeira","su_rolo":"su_rolo","su_cantil":"su_cantil","su_alca":"su_alca","su_metal":"su_metal","su_pano":"su_pano","su_pano_gola":"su_pano","su_cinta":"su_cinta","su_couro":"su_couro","su_cabelo":"su_cabelo","su_cabelo_a":"su_cabelo","su_cabelo_b":"su_cabelo","su_medida_t":"","su_medida_c":"","su_medida_s":""},"some":["su_cabeca","su_olho","su_cabelo","su_cabelo_a","su_cabelo_b","su_lenco","su_capuz","su_pano_gola"],"tronco":["su_troncoE","su_troncoD","su_camisa","su_regata","su_colo","su_alca","su_pano","su_metal","su_mochila","su_rolo","su_cantil","su_cinta","su_couro","su_calcaE","su_calcaD"],"corta":["su_jaquetaE","su_jaquetaD","su_troncoE","su_troncoD","su_camisa","su_regata","su_colo","su_alca","su_pano","su_metal"],"folha":["su_pano","su_pano_gola","su_alca","su_cinta","su_couro","su_cabelo","su_cabelo_a","su_cabelo_b"],"rigida":{"su_cabelo":"head","su_cabelo_a":"head","su_cabelo_b":"head","su_olho":"head","su_pano_gola":"head","su_mochila":"spine_03","su_rolo":"spine_03","su_cantil":"spine_03","su_coldre":"thigh_r"},"sombra":["su_medida_s"],"medida":["su_medida_t","su_medida_c"],"fita":["su_medida_t"]},
"homem":{"nome":"Sobrevivente (homem)","desc":"Veterano da muralha: boné, camiseta, calça cargo, coldre na perna e mochila de trilha. Modelo próprio, esculpido no estúdio","partes":{"ho_cabeca":"ho_cabeca","ho_olho":"ho_olho","ho_camisa":"ho_camisa","ho_mangaD":"ho_mangaD","ho_mangaE":"ho_mangaE","ho_calcaD":"ho_calcaD","ho_calcaE":"ho_calcaE","ho_botaD":"ho_botaD","ho_botaE":"ho_botaE","ho_bracoD":"ho_bracoD","ho_bracoE":"ho_bracoE","ho_luvaD":"ho_luvaD","ho_luvaE":"ho_luvaE","ho_bolsasD":"ho_bolsasD","ho_bolsasE":"ho_bolsasE","ho_coldre":"ho_coldre","ho_coronha":"ho_coronha","ho_mochila":"ho_mochila","ho_garrafa":"ho_garrafa","ho_bone":"ho_bone","ho_fita":"ho_fita","ho_liso":"ho_liso","ho_metal":"ho_metal","ho_cabelo":"ho_cabelo","ho_cabelo_a":"ho_cabelo","ho_cabelo_b":"ho_cabelo","ho_medida_t":"","ho_medida_c":"","ho_medida_s":""},"some":["ho_cabeca","ho_olho","ho_cabelo","ho_cabelo_a","ho_cabelo_b","ho_bone"],"tronco":["ho_camisa","ho_fita","ho_liso","ho_metal","ho_mochila","ho_garrafa","ho_bolsasD","ho_bolsasE","ho_calcaD","ho_calcaE"],"corta":["ho_camisa","ho_fita","ho_liso","ho_metal"],"folha":["ho_fita","ho_liso","ho_cabelo","ho_cabelo_a","ho_cabelo_b"],"rigida":{"ho_cabelo":"head","ho_cabelo_a":"head","ho_cabelo_b":"head","ho_olho":"head","ho_bone":"head","ho_mochila":"spine_03","ho_garrafa":"spine_03","ho_coldre":"thigh_r","ho_coronha":"thigh_r"},"sombra":["ho_medida_s"],"medida":["ho_medida_t","ho_medida_c"],"fita":["ho_medida_t"]},
"vigia":{"nome":"Vigia","desc":"Sobrevivente da muralha: rosto coberto, jaqueta gasta, colete remendado e botas de couro","partes":{"vig_bone":"vig_bone","vig_rosto":"vig_rosto","vig_olho":"vig_olho","vig_jaqueta":"vig_jaqueta","vig_calca":"vig_calca","vig_bota":"vig_bota","vig_colete":"vig_colete","vig_luva":"vig_luva","vig_touca":"vig_touca","vig_joelho":"vig_joelho","vig_bolsa":"vig_bolsa","vig_cinto":"vig_cinto","vig_pochete":"vig_pochete"},"some":["vig_bone","vig_rosto","vig_olho","vig_touca"],"corta":["vig_jaqueta","vig_colete","vig_bolsa"],"folha":[]},
"elias":{"nome":"Elias","desc":"Vigia da serra: casaco de lã grossa, polainas de lona, gorro e barba por fazer","partes":{"eli_casaco":"eli_casaco","eli_cinto":"eli_cinto","eli_calca":"eli_calca","eli_bota":"eli_bota","eli_mao":"eli_mao","eli_cabeca":"eli_cabeca","eli_peito":"eli_peito","eli_cilio":"eli_cilio","eli_olho":"eli_olho","eli_gorro":"eli_gorro"},"some":["eli_cabeca","eli_peito","eli_cilio","eli_olho","eli_gorro"],"corta":["eli_casaco"],"folha":["eli_cilio"]},
"quantum":{"nome":"Quantum","desc":"Quantum Modular Character (Fab): camisa jeans de manga dobrada, colete, boné e calça tática","partes":{"corpo":"q_corpo","cabeca":"q_cabeca","camisa":"q_camisa","calca":"q_calca","placa":"q_placa","equip":"q_equip","olho":"q_olho","cilio":"q_cilio","bone_":"q_bone_"},"some":["cabeca","olho","cilio","bone_"],"corta":["camisa","calca","placa","equip"],"folha":["cilio"]},
"davi":{"glb":"jaqueta","nome":"Davi","desc":"Mecânico de Porto Tauá: jaqueta de couro gasta, jeans e coturno","partes":{"dv_cabeca":"q_cabeca","dv_olho":"q_olho","dv_cilio":"q_cilio","dv_bone_":"q_bone_","jaq_jaqueta":"jaq_jaqueta","jaq_camisa":"jaq_camisa","jaq_calca":"jaq_calca","jaq_cinto":"jaq_cinto","jaq_bota":"jaq_bota","jaq_luva":"q_luva"},"some":["dv_cabeca","dv_olho","dv_cilio","dv_bone_"],"corta":["jaq_jaqueta","jaq_camisa"],"folha":["dv_cilio"]},
"jaqueta":{"nome":"Tomé","desc":"Caminhoneiro parado na estrada: jaqueta de couro gasta, jeans e coturno","partes":{"jaq_cabeca":"jaq_cabeca","jaq_jaqueta":"jaq_jaqueta","jaq_camisa":"jaq_camisa","jaq_calca":"jaq_calca","jaq_cinto":"jaq_cinto","jaq_bota":"jaq_bota","jaq_luva":"q_luva"},"some":["jaq_cabeca"],"corta":["jaq_jaqueta","jaq_camisa"],"folha":[]},
"moca":{"nome":"Lia","desc":"Socorrista: regata, jeans escuro e botas","partes":{"moca_roupa":"moca_roupa","moca_pele":"moca_pele","moca_cabeca":"moca_cabeca","moca_cabelo":"moca_cabelo","moca_cilio":"moca_cilio"},"some":["moca_cabeca","moca_cabelo","moca_cilio"],"corta":["moca_roupa","moca_pele"],"folha":["moca_cabelo","moca_cilio"]},
"fazendeiro":{"nome":"Seu Abel","desc":"Fazendeiro do vale: chapéu de palha, camisa azul e calça remendada","partes":{"faz_pele":"faz_pele","faz_cabeca":"faz_pele","faz_olho":"faz_olho","faz_bigode":"faz_bigode","faz_chapeu":"faz_chapeu","faz_sapato":"faz_sapato","faz_camisa":"faz_camisa","faz_calca":"faz_calca"},"some":["faz_cabeca","faz_olho","faz_bigode","faz_chapeu"],"corta":["faz_camisa","faz_pele"],"folha":["faz_bigode"]}}
const ORDEM:=["sobrevivente","homem","quantum","vigia"] # a Sobrevivente é a principal (pedido do dono, 30/12/2026)
const EXTRA:=["mochila","alca","colete"]
const LONGE:=1.5; var inteira:=false; var quem:="sobrevivente"; var P_:Dictionary; var raiz:Node3D
var J:Dictionary # duração/velocidade de cada captura (tools/bl_q_anim.py)
var tr:AnimationTree; var viva:=false; var fz:=0.; var pisou:=0; var pw:={"w":0.,"m1":0.,"lr":0.,"m2":0.,"c1":0.,"clr":0.,"c2":0.,"agi":0.,"agl":0.,"pi":0.,"pr":0.,"esp":0.}; var vsu:=0.; var chao:=0.; var no_chao:=1.; var pe_o:={"l":0.,"r":0.}; var pe_n:={"l":Vector3.UP,"r":Vector3.UP}; var quad:=0.; var esp_n:=""; var bru:=0. # bru: 1 deitado de bruços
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
var als:Als; var banco:Clipes; var OMB:=float(G.args.get('omb','0')); var OMB2:=float(G.args.get('omb2','0'))
func _init(): name="Corpo"
static func tem_pers(n:String)->bool: return PERS.has(n) and ResourceLoader.exists("res://a/char/%s.glb"%PERS[n].get("glb",n))
func montar(n_:=""):
	if n_=="": n_=String(G.cfg.get("pers",ORDEM[0])); if not PERS.has(n_): n_=ORDEM[0] # a escolha do menu; pers= na linha de comando entra em G.cfg
	quem=n_
	if not tem_pers(n_): # cópia pública vem sem parte dos modelos: usa o primeiro que existir
		quem="quantum"
		for o in ORDEM: if tem_pers(o): quem=o; break
	P_=PERS[quem]
	if raiz: remove_child(raiz); raiz.queue_free(); tr_p=[]; tr_v=true; pc={}; ix={}; rest={}; dob_={}; len_={}; quadro={}; curl={}; clipe=""; viva=false; esp_n=""; visto=true
	var cena:String="res://a/char/%s.glb"%P_.get("glb",quem); var jg:="res://a/char/%s_jogo.scn"%P_.get("glb",quem); inteira=int(G.cfg.get("pdet",0))==1 or G.args.has("inteira") # versão de jogo: ferr/su_jogo.gd; modelo inteiro: menu de vídeo
	if not inteira and ResourceLoader.exists(jg): cena=jg
	var r:Node3D=load(cena).instantiate(); add_child(r); raiz=r; r.rotation.y=PI # o modelo olha para +Z
	sk=r.find_children("*","Skeleton3D",true,false)[0]; ap=r.find_children("*","AnimationPlayer",true,false)[0]
	for m:MeshInstance3D in r.find_children("*","MeshInstance3D",true,false):
		var n:=String(m.name); if n.ends_with("__b"): continue # nível de longe: ligado abaixo, filho da própria peça
		if not P_.partes.has(n): m.queue_free(); continue
		if P_.partes[n]=="": pc[n]=m; m.visible=false; continue # malha de medir: nunca aparece
		pc[n]=m; m.set_surface_override_material(0,G.mat(P_.partes[n],"peledenso" if P_.has("rigida") else "pele",n in P_.folha)); m.cast_shadow=0; m.extra_cull_margin=4.
		if n in P_.corta: marca_manga(m)
	for n in P_.get("rigida",{}): # peça que não dobra anda presa ao osso: mesmo desenho, sem a conta de dobrar cada ponto
		if not pc.has(n): continue
		var m:MeshInstance3D=pc[n]; var o:String=P_.rigida[n]; var bi:=Transform3D(); for q in m.skin.get_bind_count(): if nome_liga(m,q)==o: bi=m.skin.get_bind_pose(q)
		var ba:=BoneAttachment3D.new(); sk.add_child(ba); ba.bone_name=o; m.get_parent().remove_child(m); m.owner=null; m.skin=null; m.skeleton=NodePath(); ba.add_child(m); m.transform=bi
	for n in pc:
		var b:MeshInstance3D=pc[n].get_node_or_null(n+"__b")
		if b: b.material_override=pc[n].get_surface_override_material(0); b.cast_shadow=0; b.extra_cull_margin=.12; pc[n].visibility_range_end=LONGE; b.visibility_range_begin=LONGE; b.skin=pc[n].skin; b.skeleton=b.get_path_to(sk) if pc[n].skin else NodePath()
	for h in ["su_cabelo","ho_cabelo"]: # o cabelo inteiro só quando não há os dois níveis
		if pc.has(h) and pc.has(h+"_a"): for n in [h+"_a",h+"_b"]: pc[n].queue_free(); pc.erase(n)
		if pc.has(h+"_b"): pc[h+"_a"].visibility_range_end=1.15; pc[h+"_b"].visibility_range_begin=1.15
	if P_.has("rigida"): for n in pc: pc[n].extra_cull_margin=.12 # o que está fora da tela não gasta placa (pelos olhos, mochila e botas somem da conta)
	for n in ap.get_animation_list(): if n!="levanta": ap.get_animation(n).loop_mode=Animation.LOOP_LINEAR
	for n in ["levanta","deita","pulo","pulo_corre","salta"]: if ap.has_animation(n): ap.get_animation(n).loop_mode=Animation.LOOP_NONE
	if quem=="quantum": veste(0)
	ap.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; J=JSON.parse_string(FileAccess.get_file_as_string("res://w/anim_%s.json"%P_.get("glb",quem))); arvore(); banco=Clipes.de(P_.get("glb",quem)); als=Als.de(P_.get("glb",quem)) if not G.args.has("semals") else null; if als: als.liga(sk); als.no_banco(banco)
	mov_n=""; so_ant=[]; so_t=9.
	for i in sk.get_bone_count(): ix[sk.get_bone_name(i)]=i; rest[sk.get_bone_name(i)]=sk.get_bone_global_rest(i)
	for s in ["l","r"]:
		len_[s]=Vector2(rest["upperarm_"+s].origin.distance_to(rest["lowerarm_"+s].origin),rest["lowerarm_"+s].origin.distance_to(rest["hand_"+s].origin))
		var h:Vector3=rest["hand_"+s].origin; var f:Vector3=(rest["middle_01_"+s].origin-h).normalized(); var a:Vector3=rest["index_01_"+s].origin-rest["pinky_01_"+s].origin; a=(a-f*a.dot(f)).normalized(); var n:Vector3=a.cross(f) if s=="r" else f.cross(a); quadro[s]=Basis(f,a,n); curl[s]=f.cross(n)
	le_pega(); mede_costas(); toca("parado",0.)
static var MANGA:={} # malha original -> malha com o peso do braço em UV2
func marca_manga(m:MeshInstance3D): # o corte de roupa perto da câmera vale para gola e peito; manga cortada mostrava o braço oco
	if m.mesh.surface_get_format(0)&Mesh.ARRAY_FORMAT_TEX_UV2: return # já veio com o peso do braço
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
const TRAJES:=[[],["luva"]]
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
	if als: anda_als(vb,agac,giro,dt); return
	var v:=Vector2(vb.x,vb.z).length(); vsu=lerpf(vsu,v,1.-exp(-14.*dt)); var k:=1.-exp(-9.*dt); var ax:=absf(vb.x); var az:=absf(vb.z); var tot:=maxf(ax+az,.001); var par:=smoothstep(.12,.65,v); giro_v=giro; var vira:=clampf(absf(giro)/2.4,0.,1.)*(1.-par)*(1.-pl_k)*(1. if bru>.01 or not viva else 0.)
	var pf:float=lerpf(lerpf(passada(vsu),J.tras.vel*J.tras.dur,pw.m1),lerpf(J.ag_frente.vel*J.ag_frente.dur,J.ag_tras.vel*J.ag_tras.dur,pw.m1),agac); var pl:float=lerpf(J.lado_d.vel*J.lado_d.dur,J.ag_lado_d.vel*J.ag_lado_d.dur,agac)
	var lado:float=smoothstep(.03,.97,ax/pl/maxf(ax/pl+az/pf,.001)); lado=lerpf(lado,ax/pl/maxf(ax/pl+az/pf,.001),.8); lado=lerpf(lado,smoothstep(.12,.88,ax/tot),smoothstep(1.7,2.4,vsu)); if v>.15: # mistura na proporção do passo de cada captura: o pé anda na direção em que o corpo vai
		pw.m1=lerpf(pw.m1,float(vb.z>.05),k); pw.c1=pw.m1; pw.lr=lerpf(pw.lr,float(vb.x>0.),k); pw.clr=pw.lr; pw.m2=lerpf(pw.m2,lado,k); pw.c2=pw.m2
	pw.w=lerpf(pw.w,maxf(par,vira*.55),1.-exp(-11.*dt)); pw.agi=agac; pw.agl=agac
	var st:=lerpf(lerpf(passada(vsu),J.tras.vel*J.tras.dur,pw.m1),J.lado_d.vel*J.lado_d.dur,pw.m2); var sc:=lerpf(lerpf(J.ag_frente.vel*J.ag_frente.dur,J.ag_tras.vel*J.ag_tras.dur,pw.m1),J.ag_lado_d.vel*J.ag_lado_d.dur,pw.m2)
	var junta:=sqrt(pw.m2*pw.m2+(1.-pw.m2)*(1.-pw.m2)); var cad:=clampf(vsu/maxf(lerpf(st,sc,agac)*junta,.3),0.,2.3); # frente e lado são perpendiculares: o passo misturado é mais curto
	cad=maxf(cad,vira*.95); var f0:=fz; fz=fposmod(fz+cad*dt,1.); vel_v=Vector2(vb.x,vb.z).length()
	if als and pl_h>0. and vel_v>.04 and vel_v>vsu and absf(vb.x)>.6*vel_v: fz=.27 if vb.x<0. else .77 # saindo de lado, quem abre o passo é a perna do lado para onde vai: elas não se cruzam
	
	if cad>.05 and (floorf(f0*2.-.46)!=floorf(fz*2.-.46)): pisou+=1
	pw.pr=bru; pw.pi=lerpf(pw.pi,clampf(v/.3,0.,1.),1.-exp(-7.*dt)); tr.set("parameters/tr_/scale",vsu/J.rasteja.vel*(-1. if vb.z>.1 else 1.)*bru)
	tr.set("parameters/fr/blend_position",clampf(vsu,J.devagar.vel,J.correr.vel)); tr.set("parameters/ts/scale",cad)
	for n in pw: tr.set("parameters/%s/blend_amount"%n,pw[n])
func anda_als(vb:Vector3,agac:float,giro:float,dt:float):
	als.fzp=fz; als.pesos(vb,agac,false,dt); vsu=als.vs; giro_v=giro; als.gira(giro*dt if no_chao>.9 and bru<.01 and mov_n=="" else 0.,dt,als.mi>.4 or not visto,absf(tronco)+absf(giro*dt)); var S:=als.ciclo()*als.passada(); var cad:=clampf(vsu/maxf(S,.25),0.,2.1)*smoothstep(0.,.25,als.anda_k); var f0:=fz; fz=fposmod(fz+cad*dt,1.); vel_v=Vector2(vb.x,vb.z).length()
	if als and pl_h>0. and vel_v>.04 and vel_v>vsu and absf(vb.x)>.6*vel_v: fz=.27 if vb.x<0. else .77 # saindo de lado, quem abre o passo é a perna do lado para onde vai: elas não se cruzam
	
	if cad>.05 and (floorf(f0*2.-.46)!=floorf(fz*2.-.46)): pisou+=1
	for n in ["m1","lr","m2","c1","clr","c2","agi"]: pw[n]=0.
	pw.w=als.anda_k; pw.agl=agac; pw.pr=bru; pw.pi=lerpf(pw.pi,clampf(Vector2(vb.x,vb.z).length()/.3,0.,1.),1.-exp(-7.*dt)); tr.set("parameters/tr_/scale",vsu/J.rasteja.vel*(-1. if vb.z>.1 else 1.)*bru)
	tr.set("parameters/fr/blend_position",clampf(vsu,J.devagar.vel,J.correr.vel)); tr.set("parameters/ts/scale",cad)
	for n in pw: tr.set("parameters/%s/blend_amount"%n,0. if n=="agl" or n=="esp" and als.ac_n!="" else pw[n])
func veste_als(): # pose do ALS por cima da árvore antiga (que fica só com o trote, o pulo e o chão)
	als.corpo_(fz); if als.W<.002: return
	var es_:float=0. if als.ac_n!="" else pw.esp; var k:float=clampf(als.W,0.,1.)*(1.-es_)*(1.-bru); if k<.003: return
	for i in Als.NC: sk.set_bone_pose_rotation(als.ii[i],als.q_de(i) if k>.997 else sk.get_bone_pose_rotation(als.ii[i]).slerp(als.q_de(i),k))
	sk.set_bone_pose_position(als.ii[0],sk.get_bone_pose_position(als.ii[0]).lerp(als.P/als.W,k)+Vector3(0,.05*als.agac*k,0))
func especial(n:String,t:float,peso:float): # quadro exato de uma captura por cima do andar
	pw.esp=peso; if als: als.ac_n=""
	if peso<=0.: return
	if esp_n!=n: esp_n=n; (tr.tree_root.get_node("a_esp") as AnimationNodeAnimation).animation=n
	tr.set("parameters/seek/seek_request",t)
func acao_als(n:String,t:float,peso:float,b:="",bt:=0.,m:=0.): # clipe do ALS por cima do andar; a troca de clipe entra amortecida
	if als.ac_n!=n and pw.esp>.02 and mov_n=="": so_d=.20; so_t=-1.
	pw.esp=peso; als.acao(n,t,b,bt,m)
static var PG:={}
var pg:Dictionary={}; var pegs:={} # pegada resolvida por tools/pega.py: junta por junta, com a luva encostada na peça
func le_pega():
	pg={}; pegs={}; var arq:="res://w/pega_%s.json"%P_.get("glb",quem); if not PG.has(arq): PG[arq]=JSON.parse_string(FileAccess.get_file_as_string(arq)) if FileAccess.file_exists(arq) else {}
	for n in PG[arq]:
		pg[n]={}; pegs[n]={}
		for s in ["r","l"]:
			var d:Dictionary=PG[arq][n][s]; var D:={}; for b in d.loc: D[b]=Quaternion(d.loc[b][0],d.loc[b][1],d.loc[b][2],d.loc[b][3])
			var H:=Transform3D(Basis(Quaternion(d.mao[1][0],d.mao[1][1],d.mao[1][2],d.mao[1][3])),Vector3(d.mao[0][0],d.mao[0][1],d.mao[0][2])); pg[n][s]={"loc":D,"mao":H}
			var q:Basis=quadro[s]; var R:=H.basis*(rest["hand_"+s] as Transform3D).basis.orthonormalized().inverse(); var T:=R*q; pegs[n]["d" if s=="r" else "e"]=Transform3D(Basis(T.x,T.y,T.z if s=="l" else -T.z),H.origin+R*(q.x*.078+q.z*.022))
func peg(n:String,m:String)->Transform3D: return pegs[n][m] if pegs.has(n) else palma(PEG[n][m])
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
	if als and viva and mov_n=="": veste_als(); als.poe_acao(sk,pw.esp)
	if banco.ossos.is_empty(): return
	if ii.size()!=banco.ossos.size() or so_ant.is_empty(): ii.resize(0); for o in banco.ossos: ii.append(sk.find_bone(o))
	var no:=ii.size(); var ws:float=smoothstep(3.9,5.1,vsu)*(1.-pw.agl)*(1.-pw.m2)*(1.-pw.m1)*(1.-pw.esp)*(1.-bru) if viva and mov_n=="" and not als else 0.; var ns:=banco.nome("sprint")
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
				var f:=gb("foot_"+s); var al:=inv*(esc_p+ld*float(z[2])*.66+up*(y+.10+ar_*.03)+esc_n*(.115+.09*ar_)); perna(s,f.origin.lerp(al,esc_k),Quaternion.IDENTITY,joelho(s).lerp((inv.basis*(ld*signf(float(z[2]))*.55-esc_n*.45+up*.5)).normalized(),esc_k)); torce(s)
func arma_na_mao()->Transform3D: # onde a arma está se quem manda é a mão direita do clipe
	var s:="r"; var h:=gb("hand_r"); var hr:Transform3D=rest["hand_r"]; var qs:Basis=quadro[s]; var R:=h.basis.orthonormalized()*hr.basis.orthonormalized().inverse(); var T:=R*qs; var g:=Transform3D(Basis(T.x,T.y,-T.z),h.origin+R*(qs.x*.078+qs.z*.022)); return (sk.global_transform.orthonormalized()*g*peg(arma_n,"d").affine_inverse()).orthonormalized()
var ergue_a:=float(G.args.get("ergue","0")); const RETO:={"mosin":1.,"ak":1.}; var reto:=float(G.args.get("reto","-1"))
func punho_ang(s:String)->float: # dobra do punho em graus (0 = mão reta no antebraço)
	var c:=gb("lowerarm_"+s).origin; var h:=gb("hand_"+s).origin; var m:=gb("middle_01_"+s).origin; return rad_to_deg((h-c).angle_to(m-h))
func ante(s:String)->Vector3: return (alvo.basis.orthonormalized().inverse()*(mundo("hand_"+s).origin-mundo("lowerarm_"+s).origin).normalized()).snapped(Vector3.ONE*.01) # rumo do antebraço no espaço da arma
func arma_als()->Transform3D: # a mão direita da pose leva a arma
	var c:=arma_n=="revolver"; var h:=gb("hand_r"); var b:=(sk.global_transform.basis.orthonormalized()*h.basis.orthonormalized()*als.prende(c)).orthonormalized(); var g:Vector3=pg[arma_n].r.mao.origin if pg.has(arma_n) else Vector3(PEG[arma_n].d[0])+Vector3(.02,0,.075)
	if pg.has(arma_n) and RETO.get(arma_n,0.)>0.: # sem cabo de pistola a mão pega mais virada: quem gira é a arma, o punho fica como na pose
		var bg:Basis=(sk.global_transform.basis.orthonormalized()*h.basis.orthonormalized()*(pg[arma_n].r.mao as Transform3D).basis.orthonormalized().inverse()).orthonormalized(); b=Basis(b.get_rotation_quaternion().slerp(bg.get_rotation_quaternion(),(reto if reto>=0. else RETO[arma_n])*(1.-corre_a if arma_n=="ak" else 1.)))
	if not c and corre_a>.01: b=b*Basis(Vector3.BACK,-(.78 if arma_n=="mosin" else .30)*corre_a) # correndo a arma rola com o ventre para baixo: a mão de apoio fica por baixo dela, punho reto
	if arma_n=="ak" and ergue_a>.01: b=Basis(b.x.normalized(),ergue_a*(1.-corre_a))*b
	return Transform3D(b,sk.global_transform*h.origin-b*g)
# ---- arma guardada: longa cruzada nas costas (coronha acima do ombro direito), revólver no quadril. A mão leva por cima do ombro, por fora do corpo
var junto:=0.; var saque:=0.; var saque_k:=1.; var costas:={}; var sac_n:=0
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
		for n in P_.get("medida",pc.keys()):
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
		A["perf"]=mede_perfil(inv*X,larg); A["fita"]=fita(inv*X,larg,qd.y+(.27 if quem=="quantum" else .34)); AJ[quem]=A; if G.args.has("auto"): print("COSTAS %s mosin %s ak %s cintura %.3f"%[quem,A.mosin,A.ak,A.cint])
	aj=AJ[quem]; bando=MeshInstance3D.new(); var dono:MeshInstance3D=pc[P_.get("fita",P_.corta)[0]]; bando.mesh=aj.fita; bando.skin=dono.skin; dono.get_parent().add_child(bando); bando.transform=dono.transform; bando.skeleton=dono.skeleton; bando.set_surface_override_material(0,G.mat("bandoleira","pele",false)); bando.cast_shadow=0; bando.extra_cull_margin=4.; bando.visible=false
var bando:MeshInstance3D
var coldre:MeshInstance3D
static var coldre_m:={}
static func faz_coldre(tira:bool)->ArrayMesh: # coldre de couro no feitio do revólver: boca com beirada, bico fechado e passador para o cinto
	if coldre_m.has(tira): return coldre_m[tira]
	var P:=[[.012,.058,.0350,.0540],[.016,.058,.0375,.0565],[.004,.058,.0375,.0565],[-.004,.058,.0345,.0535],[-.06,.060,.0335,.0500],[-.100,.066,.0290,.0410],[-.150,.072,.0215,.0310],[-.190,.074,.0185,.0265],[-.199,.074,.0120,.0180],[-.201,.074,.0,.0]] # z, centro y, meia largura, meia altura
	var st:=SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); const N:=18; var ps:=[]
	for r in P:
		var L:=[]
		for i in N+1: var a:=TAU*i/N; L.append(Vector3(signf(cos(a))*pow(absf(cos(a)),.72)*r[2],r[1]+signf(sin(a))*pow(absf(sin(a)),.72)*r[3],r[0]))
		ps.append(L)
	st.set_smooth_group(0)
	for j in ps.size()-1: for i in N: for q in [[j,i],[j,i+1],[j+1,i],[j,i+1],[j+1,i+1],[j+1,i]]: st.set_uv(Vector2(float(q[1])/N*.5,ps[q[0]][q[1]].z*2.2+.5)); st.add_vertex(ps[q[0]][q[1]])
	st.set_smooth_group(-1)
	for f in ([[-.036,-.041]] if tira else []): # passador: tira grossa do lado do corpo, subindo até o cinto
		var c:=[Vector3(f[0],.032,-.06),Vector3(f[0],.086,-.06),Vector3(f[0],.086,.085),Vector3(f[0],.032,.085)]; var d:=c.map(func(v): return Vector3(f[1],v.y,v.z))
		for q in [[c[0],c[3],c[2],c[1]],[d[0],d[1],d[2],d[3]],[c[0],c[1],d[1],d[0]],[c[1],c[2],d[2],d[1]],[c[2],c[3],d[3],d[2]],[c[3],c[0],d[0],d[3]]]: for i in [0,2,1,0,3,2]: st.set_uv(Vector2(q[i].y*3.,q[i].z*2.2+.5)); st.add_vertex(q[i])
	st.generate_normals(); st.generate_tangents(); coldre_m[tira]=st.commit(); return coldre_m[tira]
func poe_coldre():
	if coldre==null: coldre=MeshInstance3D.new(); coldre.mesh=faz_coldre(quem!="quantum"); coldre.set_surface_override_material(0,G.mat("bandoleira","pele")); coldre.cast_shadow=0; coldre.extra_cull_margin=2.; coldre.top_level=true; add_child(coldre)
	coldre.visible=not pc.has("su_coldre") and not pc.has("ho_coldre") and visto and (costas.has("revolver") or arma_n=="revolver"); if coldre.visible: coldre.global_transform=guardada("revolver")
	if pc.has("ho_coronha"): pc.ho_coronha.visible=not (costas.has("revolver") or arma_n=="revolver") # a arma de verdade ocupa o coldre
func mede_perfil(I:Transform3D,larg:float)->Dictionary: # contorno do tronco vestido (colete e bolsos juntos): raio por altura e direção
	var P:=[]; var z0:=9.; var z1:=-9.
	for n in P_.get("fita",pc.keys()):
		if n in P_.some or n.ends_with("luva") or n.ends_with("bota") or n.ends_with("joelho") or n.ends_with("calca"): continue
		var m:MeshInstance3D=pc[n]; var A:=m.mesh.surface_get_arrays(0); var V:PackedVector3Array=A[Mesh.ARRAY_VERTEX]; var U=A[Mesh.ARRAY_TEX_UV2]; var b0:=m.skin.get_bind_bone(0); if b0<0: b0=sk.find_bone(m.skin.get_bind_name(0))
		var M:=I*sk.get_bone_global_rest(b0)*m.skin.get_bind_pose(0)
		for i in V.size():
			if U!=null and U.size()>i and U[i].x>.35: continue
			var p:=M*V[i]; if p.y>.04 or p.y<-.64 or p.x>.06 or p.x<-larg-.06: continue
			P.append(p); if absf(p.x+larg*.5)<.08 and p.y<-.1 and p.y>-.5: z0=minf(z0,p.z); z1=maxf(z1,p.z)
	var c:=Vector2(-larg*.5,(z0+z1)*.5); var R:=PackedFloat32Array(); R.resize(18*24)
	for p:Vector3 in P: var d:=Vector2(p.x,p.z)-c; var j:=clampi(int(round((p.y+.66)/.04)),0,17); var k:=posmod(int(round(d.angle()/TAU*24.)),24); R[j*24+k]=maxf(R[j*24+k],d.length())
	for v in 2: # buraco entre pontos medidos recebe a média dos vizinhos
		for j in 18: for k in 24: if R[j*24+k]<=0.: R[j*24+k]=(R[j*24+(k+1)%24]+R[j*24+posmod(k-1,24)]+R[maxi(j-1,0)*24+k]+R[mini(j+1,17)*24+k])*.33
	return {"c":c,"r":R}
var tvt:=Transform3D(); var tch:=Transform3D(); var om_a:=Vector3.ZERO; var empurra:=0.; var folga:={"l":.2,"r":.2}
func fura(p:Vector3,g:float)->float: # quanto um ponto (no quadro do tronco) está dentro da roupa; negativo: folga
	var F:Dictionary=aj.perf; var d:=Vector2(p.x,p.z)-(F.c as Vector2); var y:=(p.y+.66)/.04; if y<0. or y>17.: return -.2
	var a:=fposmod(d.angle()/TAU*24.,24.); var j:=mini(int(y),16); var k:=int(a)%24; var k2:=(k+1)%24; var fy:=y-j; var fa:=a-floorf(a); var R:PackedFloat32Array=F.r
	return lerpf(lerpf(R[j*24+k],R[j*24+k2],fa),lerpf(R[j*24+24+k],R[j*24+24+k2],fa),fy)*(1.-smoothstep(15.,17.,y))+g-d.length()
func fura_braco(e:Vector3,h:Vector3)->Vector4: # cotovelo, dois pontos do antebraço e punho, no espaço do esqueleto
	return Vector4(fura(tvt*e,.052),fura(tvt*e.lerp(h,.38),.050),fura(tvt*e.lerp(h,.72),.045),fura(tvt*h,.045))
func reparte(s:String): # ombro sem torção, meio do braço com metade: a manga gira aos poucos
	if not ix.has("upperarm_twist_01_"+s): return
	var c:=gb("clavicle_"+s); var u:=gb("upperarm_"+s); var rc:Transform3D=rest["clavicle_"+s]; var ru:Transform3D=rest["upperarm_"+s]; var ax:Vector3=(ru.basis.orthonormalized().inverse()*(rest["lowerarm_"+s].origin-ru.origin)).normalized()
	var Rr:=rc.basis.orthonormalized().inverse()*ru.basis.orthonormalized(); var Rc:=c.basis.orthonormalized().inverse()*u.basis.orthonormalized(); var S:=Basis(Quaternion((Rr*ax).normalized(),(Rc*ax).normalized()))*Rr
	var q:=(Rc.inverse()*S).get_rotation_quaternion(); var w:float=2.*atan2(Vector3(q.x,q.y,q.z).dot(ax),q.w); var w0:float=tor_o.get(s,0.); w=wrapf(w-w0,-PI,PI)+w0; if absf(w)>4.2: w=wrapf(w,-PI,PI)
	tor_o[s]=w
	for z in [["upperarm_twist_01_",1.],["upperarm_twist_02_",.5]]: var r0:Transform3D=ru.affine_inverse()*(rest[z[0]+s] as Transform3D); sb(z[0]+s,u*Transform3D(Basis(ax,w*z[1]),Vector3.ZERO)*r0)
var tor_o:={}
func nome_liga(m:MeshInstance3D,q:int)->String: var b:=m.skin.get_bind_bone(q); return String(m.skin.get_bind_name(q)) if b<0 else sk.get_bone_name(b)
func fita(I:Transform3D,larg:float,baixo:float)->ArrayMesh: # tira de couro esticada do ombro direito ao quadril esquerdo, com os pesos do tecido que está embaixo
	var a:=Vector2(-larg*.17,.06); var b:=Vector2(-larg+.02,baixo); var e:=Vector3((b-a).normalized().x,(b-a).normalized().y,0); var nrm:=Vector3(-e.y,e.x,0); var cen:=Vector3((a.x+b.x)*.5,(a.y+b.y)*.5,0.); const N:=56
	var cola:String="placa" if pc.has("placa") else "vig_colete" if pc.has("vig_colete") else P_.get("fita",P_.corta)[0]; var VZ:=[] # a tira anda presa ao colete, a peça dura do tronco: dobrar a barriga não a solta
	var S:=[]; var z0:=9.; var z1:=-9.; var M:=Transform3D(); var peso:=[]; var nb:=4; var nomes:={}; var rr:=[]; rr.resize(N); rr.fill(0.); var vi:=[]; vi.resize(N); vi.fill(null)
	for c in P_.get("fita",P_.corta): # corta cada peça do tronco pelo plano da tira: contorno exato, sem buraco
		if not pc.has(c): continue
		var m:MeshInstance3D=pc[c]; var A:=m.mesh.surface_get_arrays(0); var V:PackedVector3Array=A[Mesh.ARRAY_VERTEX]; var U=A[Mesh.ARRAY_TEX_UV2]; var ID:PackedInt32Array=A[Mesh.ARRAY_INDEX]; var b0:=m.skin.get_bind_bone(0); if b0<0: b0=sk.find_bone(m.skin.get_bind_name(0))
		var Mc:=I*sk.get_bone_global_rest(b0)*m.skin.get_bind_pose(0); var mapa:=[]; var B1:PackedInt32Array=A[Mesh.ARRAY_BONES]
		if c==P_.get("fita",P_.corta)[0]: M=Mc; nb=B1.size()/V.size(); for q in m.skin.get_bind_count(): nomes[nome_liga(m,q)]=q
		for q in m.skin.get_bind_count(): mapa.append(nomes.get(nome_liga(m,q),0))
		var n1:=B1.size()/V.size(); peso.append([B1,A[Mesh.ARRAY_WEIGHTS],mapa,n1]); var Q:=PackedVector3Array(); Q.resize(V.size()); var D:=PackedFloat32Array(); D.resize(V.size())
		for t in V.size():
			var p:=Mc*V[t]-cen; Q[t]=Vector3(p.dot(e),0,p.z); var fora_:bool=(U!=null and U.size()>t and U[t].x>.35) or p.y+cen.y>.13 or absf(Q[t].x)>.5 or absf(p.z)>.4; D[t]=99. if fora_ else p.dot(nrm); if c==cola and absf(D[t])<.07: VZ.append([Vector3(Q[t].x,D[t],p.z),peso.size()-1,t])
		for of:float in [-.015,0.,.015]:
			for t in range(0,ID.size(),3):
				var a0:=ID[t]; var a1:=ID[t+1]; var a2:=ID[t+2]; var d0:=D[a0]-of; var d1:=D[a1]-of; var d2:=D[a2]-of
				if (d0>0.)==(d1>0.) and (d1>0.)==(d2>0.) or d0>50. or d1>50. or d2>50.: continue
				var pt:=[]
				for h in [[a0,a1,d0,d1],[a1,a2,d1,d2],[a2,a0,d2,d0]]: if (h[2]>0.)!=(h[3]>0.): pt.append(Q[h[0]].lerp(Q[h[1]],h[2]/(h[2]-h[3])))
				S.append([pt[0],pt[1],peso.size()-1,a0]); z0=minf(z0,pt[0].z); z1=maxf(z1,pt[0].z)
	cen.z=(z0+z1)*.5
	for q in S:
		var pa:Vector3=q[0]; var pb:Vector3=q[1]; var np:=int(pa.distance_to(pb)/.006)+1
		for h in np+1: var p:=pa.lerp(pb,float(h)/np); var z:=p.z-cen.z; var k:=posmod(int(floorf(atan2(z,p.x)/TAU*N)),N); var l:=Vector2(p.x,z).length(); if l>rr[k]: rr[k]=l; vi[k]=[q[2],q[3]]
	if G.args.has("auto"): print("FITA ",quem," pontos ",S.size()," raios ",rr.map(func(x): return snappedf(x,.01)))
	for v in 3: # couro esticado: nunca afunda entre dois pontos altos, e cobre os vãos onde não há tecido
		var c:=rr.duplicate()
		for k in N:
			for j in range(1,int(G.args.get("casco","4"))):
				var r1:float=c[posmod(k-j,N)]; var r2_:float=c[(k+j)%N]; if r1>0. and r2_>0.: rr[k]=maxf(rr[k],2.*r1*r2_*cos(j*TAU/N)/(r1+r2_))
	var r2:=rr.duplicate()
	for v in 2: var c:=r2.duplicate(); for k in N: r2[k]=maxf((c[k-1]+c[k]*2.+c[(k+1)%N])*.25,rr[k])
	for k in N:
		var an:=(k+.5)/N*TAU; var pt:=Vector3(cos(an)*r2[k],0,sin(an)*r2[k]+cen.z); var md:=1e9
		for q in VZ: var d:=pt.distance_squared_to(q[0]); if d<md: md=d; vi[k]=[q[1],q[2]]
	var liga:=[]
	for k in N: # pesos do vizinho mais próximo, alisados ao longo da tira
		var so:={}
		for h in range(-4,5): var x:Array=vi[posmod(k+h,N)]; var pw:Array=peso[x[0]]; for j in pw[3]: var bn:int=pw[2][pw[0][x[1]*pw[3]+j]]; so[bn]=float(so.get(bn,0.))+pw[1][x[1]*pw[3]+j]*(5.-absf(h))
		var ks:=so.keys(); ks.sort_custom(func(x,y): return so[x]>so[y]); ks=ks.slice(0,nb); var tot:=0.; for x in ks: tot+=so[x]
		liga.append([ks,ks.map(func(x): return so[x]/tot)])
	var W:=[]; W.resize(Mesh.ARRAY_MAX); var vs:=PackedVector3Array(); var ns:=PackedVector3Array(); var uv:=PackedVector2Array(); var ta:=PackedFloat32Array(); var bo:=PackedInt32Array(); var we:=PackedFloat32Array(); var ix_:=PackedInt32Array(); var Mi:=M.affine_inverse()
	for k in N+1:
		var kk:=k%N; var an:=(kk+.5)/N*TAU; var dv:=e*cos(an)+Vector3(0,0,1)*sin(an); var tg:=(-e*sin(an)+Vector3(0,0,1)*cos(an))
		for z in [[-.019,.003],[-.016,.012],[.016,.012],[.019,.003]]:
			vs.append(Mi*(cen+dv*(float(r2[kk])+float(z[1]))+nrm*float(z[0]))); ns.append((Mi.basis*(dv+nrm*float(z[0])*22.)).normalized()); uv.append(Vector2(float(z[0])*25.+.5,k*.4)); var tl:=(Mi.basis*tg).normalized(); ta.append_array([tl.x,tl.y,tl.z,1.])
			for j in nb: bo.append(liga[kk][0][j] if j<liga[kk][0].size() else 0); we.append(liga[kk][1][j] if j<liga[kk][1].size() else 0.)
		if k<N: for q in 3: var o:=k*4+q; ix_.append_array([o,o+4,o+1,o+1,o+4,o+5])
	W[Mesh.ARRAY_VERTEX]=vs; W[Mesh.ARRAY_NORMAL]=ns; W[Mesh.ARRAY_TANGENT]=ta; W[Mesh.ARRAY_TEX_UV]=uv; W[Mesh.ARRAY_BONES]=bo; W[Mesh.ARRAY_WEIGHTS]=we; W[Mesh.ARRAY_INDEX]=ix_
	var am:=ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,W,[],{},Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS if nb==8 else 0); return am
func guardada(n:String)->Transform3D:
	if n=="revolver" and pc.has("ho_coldre"): # coldre dele: eixo da cavidade medido por h_eixo.mjs
		var Bh:=mira_b(Vector3(.012,-.17,-.003),Vector3(0,0,1.)); var Xh:Transform3D=pc.ho_coldre.global_transform.orthonormalized(); return Xh*Transform3D(Bh,Vector3(-.2247,.676,-.0155)-Bh*Vector3(0,.075,-.180))
	if n=="revolver" and pc.has("su_coldre"): # a Sobrevivente já tem coldre esculpido na coxa: cano dentro dele, tambor na boca
		var B:=mira_b(Vector3(-.008,-.17,-.021),Vector3(0,0,1.)); var X:Transform3D=pc.su_coldre.global_transform.orthonormalized(); return X*Transform3D(B,Vector3(-.216,.652,-.056)-B*Vector3(0,.075,-.180))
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
		var al:=1. if n==fora_n else 0.; if mexe!="" and n!=mexe and n==fora_n: al=1.+.7*sin(clampf(saque,0.,1.)*PI*.5)*float(saque>.3)
		camada[n]=lerpf(float(camada.get(n,al)),al,1.-exp(-(7. if n!=mexe else 40.)*dt))
	bando.visible=visto and (not lg.is_empty() or arma_n in LUGAR)
	for n in costas.keys(): if not n in L: costas[n].queue_free(); costas.erase(n)
	for n in L:
		if costas.has(n) or not ResourceLoader.exists("res://a/arma/%s.glb"%n): continue
		var g:Node3D=load("res://a/arma/%s.glb"%n).instantiate(); add_child(g); g.top_level=true; costas[n]=g
		for m:MeshInstance3D in g.find_children("*","MeshInstance3D",true,false):
			m.cast_shadow=0; m.extra_cull_margin=2.
			for i in m.mesh.get_surface_count(): m.set_surface_override_material(i,G.mat(m.mesh.surface_get_material(i).resource_name,"pele"))
var dob_:={} # eixo de dobra do joelho no repouso, guardado no osso da coxa
func eixo(s:String)->Vector3: # eixo da dobradiça do joelho, preso à coxa: é ele, e não o pé, que diz para que lado a perna dobra
	if not dob_.has(s): var a:Vector3=rest["thigh_"+s].origin; var d:Vector3=(rest["calf_"+s].origin-a).normalized(); var fw:Vector3=rest["ball_"+s].origin-rest["foot_"+s].origin; fw.y=0.; dob_[s]=(rest["thigh_"+s] as Transform3D).basis.orthonormalized().inverse()*fw.normalized().cross(d).normalized()
	return gb("thigh_"+s).basis.orthonormalized()*(dob_[s] as Vector3)
func dobra(s:String)->float: # dobra do joelho em radianos; negativa = para trás
	var a:=gb("thigh_"+s).origin; var c:=gb("calf_"+s).origin; var f:=gb("foot_"+s).origin; var u:=(c-a).normalized(); var v:=(f-c).normalized(); return atan2(u.cross(v).dot(eixo(s)),u.dot(v))
func endireita(s:String): # joelho torcido de lado num clipe: coxa e canela giram em volta de si mesmas até dobrarem no mesmo eixo; joelho e pé ficam onde estão
	var a:=gb("thigh_"+s); var c:=gb("calf_"+s); var f:=gb("foot_"+s); var u:=(c.origin-a.origin).normalized(); var v:=(f.origin-c.origin).normalized(); var ht:=eixo(s)
	if not dob_.has("c"+s): dob_["c"+s]=(rest["calf_"+s] as Transform3D).basis.orthonormalized().inverse()*((rest["thigh_"+s] as Transform3D).basis.orthonormalized()*(dob_[s] as Vector3))
	var hc:Vector3=c.basis.orthonormalized()*(dob_["c"+s] as Vector3); var w:=smoothstep(.17,.30,ht.angle_to(hc)); if w<=0.: torce(s); return
	var n:=u.cross(v); var k:=smoothstep(.12,.75,n.length())*smoothstep(0.,.4,n.normalized().dot(ht)); n=(ht*(1.-k)+n.normalized()*k).normalized()
	var r:=func(h:Vector3,e:Vector3)->Quaternion: var x:=(h-e*h.dot(e)).normalized(); var y:=(n-e*n.dot(e)).normalized(); return Quaternion(e,x.signed_angle_to(y,e)*w)
	var qa:Quaternion=r.call(ht,u); var qc:Quaternion=r.call(hc,v); sb("thigh_"+s,Transform3D(Basis(qa)*a.basis,a.origin)); sb("calf_"+s,Transform3D(Basis(qc)*c.basis,c.origin)); sb("foot_"+s,f)
	torce(s)
func torce(s:String): # o tornozelo aguenta uns 28 graus de torção; o que passar disso sai do pé
	var R:=func(b:String)->Basis: return gb(b).basis.orthonormalized()*(rest[b] as Transform3D).basis.orthonormalized().inverse()
	var dc:Vector3=(rest["foot_"+s].origin-rest["calf_"+s].origin).normalized(); var C:Basis=R.call("calf_"+s); var q:Quaternion=(C.inverse()*(R.call("foot_"+s) as Basis)).get_rotation_quaternion(); var t:=wrapf(2.*atan2(Vector3(q.x,q.y,q.z).dot(dc),q.w),-PI,PI); var x:=t-clampf(t,-.49,.49); if absf(x)>.005: gira("foot_"+s,Quaternion((C*dc).normalized(),-x))
	q=(C.inverse()*(R.call("foot_"+s) as Basis)).get_rotation_quaternion(); if q.w<0.: q=-q
	if q.get_angle()>1.02: var e:=(C*q.get_axis()).normalized(); gira("foot_"+s,Quaternion(e,1.02-q.get_angle())) # nem dobra além de 58
func sola(): # última conferência: a ponta da bota nunca fica dentro do chão, nem na ladeira, nem rolando, nem de bruços
	if no_chao<.5 and mov_n=="" and bru<.5: return
	var ss:=get_world_3d().direct_space_state; var iv:=sk.global_transform.affine_inverse()
	for s in ["l","r"]:
		var b:=mundo("ball_"+s).origin; var q:=PhysicsRayQueryParameters3D.create(b+Vector3.UP*.30,b+Vector3.DOWN*.05,1); var h:=ss.intersect_ray(q); if not h or h.normal.y<.6: continue
		var fd:float=h.position.y+.012-b.y; if fd>.003: perna(s,gb("foot_"+s).origin+iv.basis*(Vector3.UP*fd),Quaternion.IDENTITY)
func quadro_p(u:Vector3,n:Vector3)->Basis: var z:=(n-u*n.dot(u)).normalized(); return Basis(z,u,z.cross(u))
func perna(s:String,alvo_:Vector3,incl:Quaternion,polo:=Vector3.ZERO): # dois ossos: leva o pé ao alvo; coxa e canela giram juntas e o joelho só dobra no próprio eixo
	var a:=gb("thigh_"+s); var c:=gb("calf_"+s); var f:=gb("foot_"+s); var L1:=a.origin.distance_to(c.origin); var L2:=c.origin.distance_to(f.origin); var d:=alvo_-a.origin; var l:=clampf(d.length(),(L1+L2)*.36,(L1+L2)*.998); var dn:=d.normalized(); var x:=(L1*L1-L2*L2+l*l)/(2.*l); var hh:=sqrt(maxf(L1*L1-x*x,.00001))
	var d0:=(f.origin-a.origin).normalized(); var p0:=joelho(s); var u0:=(c.origin-a.origin).normalized(); var pole:=(polo if polo!=Vector3.ZERO else Quaternion(d0,dn)*p0); pole-=dn*pole.dot(dn)
	if pole.length()<.001: pole=Quaternion(d0,dn)*p0
	pole=pole.normalized(); var j:=a.origin+dn*x+pole*hh; var u1:=(j-a.origin).normalized()
	var R:=quadro_p(u1,pole.cross(dn))*quadro_p(u0,p0.cross(d0)).inverse(); gira("thigh_"+s,R.get_rotation_quaternion()); c=gb("calf_"+s); var f2:=gb("foot_"+s)
	gira("calf_"+s,Quaternion((f2.origin-c.origin).normalized(),(a.origin+dn*l-c.origin).normalized())); sb("foot_"+s,Transform3D((Basis(incl)*f.basis).orthonormalized(),gb("foot_"+s).origin))
var passa:=false; var passa_k:=0.; var topo:=0.; var face:=Vector3.ZERO; var rumo:=Vector3.ZERO; var apoio_k:=0. # transposição: topo e face da cerca, peso da mão apoiada
func pes_cerca(): # recolhe a perna que cruza a cerca; em cerca alta o quadril sobe um pouco mais e o pé espera atrás dela até ter altura para passar
	var inv:=sk.global_transform.affine_inverse(); var up:=(inv.basis*Vector3.UP).normalized(); var es:=inv.basis.get_scale().x; var dt:=minf(get_process_delta_time(),.05)
	var hq:=mundo("pelvis").origin; var sb_:=clampf(topo+.20-mundo("thigh_l").origin.y,0.,.17)*passa_k*(1.-smoothstep(.22,.55,absf((hq-face).dot(rumo)-clampf((hq-face).dot(rumo),0.,grossa)))); var pv:=gb("pelvis"); pv.origin+=up*sb_*es; sb("pelvis",pv)
	for s in ["l","r"]:
		var f:=mundo("foot_"+s).origin; var t:=mundo("thigh_"+s).origin; var x0:=(f-face).dot(rumo); var hx:=(t-face).dot(rumo); var esp_:=1. if hx<.02 and x0>-.24 and t.y<topo+.10 and x0<.45 and grossa<.2 else 0.
		pe_esp[s]=move_toward(pe_esp[s],esp_,dt*(9. if esp_>0. else 7.)); var rec:=-rumo*maxf(x0+.24,0.)*smoothstep(0.,1.,pe_esp[s]); f+=rec
		var x:=(f-face).dot(rumo)-.07; x-=clampf(x,0.,grossa); var k:=1.-smoothstep(.16,.55,absf(x)); var falta:=maxf(minf(topo+.11,t.y-.16)-f.y,0.)
		if k*falta>.001 or rec.length()>.001: perna(s,gb("foot_"+s).origin+up*falta*k*passa_k*es+inv.basis*rec,Quaternion.IDENTITY); torce(s)
var sobe_:=false; var beira_x:=0.
func pes_beira(dt:float): # subindo em laje ou bloco: enquanto uma bota está abaixo do topo ela fica do lado de fora da parede, e o corpo recua junto
	var ne:=0.
	for s in ["l","r"]:
		for p:Vector3 in [mundo("ball_"+s).origin+rumo*.08,mundo("foot_"+s).origin]: if p.y<topo-.01: ne=maxf(ne,(p-face).dot(rumo)+.05)
	beira_x=lerpf(beira_x,clampf(ne,0.,.65),1.-exp(-(26. if ne>beira_x else 9.)*dt)); var pv:=gb("pelvis"); pv.origin-=sk.global_transform.affine_inverse().basis*(rumo*beira_x); sb("pelvis",pv)
	for s in ["l","r"]: # sobrou ponta de bota na quina: levanta o pé
		var b:=mundo("ball_"+s).origin; var fd:=topo+.015-b.y; if (b-face).dot(rumo)>-.02 and fd>0. and fd<.22: perna(s,gb("foot_"+s).origin+sk.global_transform.affine_inverse().basis*(Vector3.UP*fd),Quaternion.IDENTITY)
		torce(s)
var pe_esp:={"l":0.,"r":0.}; var grossa:=0. # espessura do obstáculo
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
func perna_l(s:String)->float: var c:=mundo("calf_"+s).origin; return mundo("thigh_"+s).origin.distance_to(c)+c.distance_to(mundo("foot_"+s).origin)
func trava(s:String,dt:float)->Vector3: # pé de apoio fica preso no ponto do chão onde pisou; ao sair do chão a diferença some aos poucos
	var b:=mundo("ball_"+s).origin; var ant:Vector3=tv_a[s]; tv_a[s]=b; var al:float=b.y-chao-pe_o[s]; var mv:=Vector2(b.x-ant.x,b.z-ant.z).length()/maxf(dt,.001); var o:Vector3=tv_o[s]
	if not trava_pe or no_chao<.9 or mv>20.: tv[s]=false; tv_o[s]=Vector3.ZERO; return Vector3.ZERO
	var fol:=clampf(vsu-1.2,0.,3.5); var pisa:bool=al<(.085 if tv[s] else .058)+fol*.004 and mv<(1.9 if tv[s] else 1.2)+fol*.42 # correndo o pé chega mais rápido ao chão
	if pisa and tv[s] and Vector2(tv_p[s].x-b.x,tv_p[s].z-b.z).length()>.12 and mundo("thigh_"+s).origin.distance_to(mundo("foot_"+s).origin+tv_p[s]-b)>perna_l(s)*1.02: pisa=false # ficou longe demais para trás: solta e dá o passo
	if pisa:
		if not tv[s]: tv_p[s]=b+o
		var q:Vector3=tv_p[s]-b; q.y=0.; tv_m[s]=move_toward(tv_m[s],0.,dt*1.3); var mx:=maxf(.17+fol*.022,tv_m[s])
		if q.length()>mx: q=q.normalized()*mx; tv_p[s]=b+q
		o=q
	else: o*=exp(-11.*dt)
	tv[s]=pisa; o.y=0.; tv_o[s]=o
	var sob:=0. if pisa or bru>.01 else .045*smoothstep(.7,1.8,mv)*(1.-smoothstep(.030,.065,al)); tv_l[s]=move_toward(tv_l[s],sob,dt*(.75 if sob>tv_l[s] else .55)) # pé que viaja sai do chão, mesmo quando a mistura de clipes o deixa rente
	return o+Vector3.UP*float(tv_l[s])
var tv_l:={"l":0.,"r":0.}
# ---- parado: cada pé fica plantado no chão; quando o corpo gira ou o peso muda, um pé de cada vez dá um passo
var beira:=false; var beira_t:=0.; var assenta:=0.; var ergue_q:=0.; var pl:={}; var pl_h:=0.; var vel_v:=0.; var tv_m:={"l":0.,"r":0.}; var pl_k:=0.; var pl_t:=0.; var pl_var:=1.; var pl_prox:=9.; var pl_so:=0.; var pl_b:=Vector3.ZERO; var giro_v:=0.
func planta(dt:float,ok:bool,W:Dictionary): # W: posição do tornozelo no clipe, no mundo
	if not ok:
		if pl_h>0. and pl.size()==2: # saiu andando: o pé continua preso onde estava até o clipe tirá-lo do chão
			for s in ["l","r"]: var of_:Vector3=pl[s].p-W[s]; of_.y=0.; tv_o[s]=of_; tv[s]=pl[s].t>=1.; tv_p[s]=mundo("ball_"+s).origin+of_; tv_m[s]=of_.length()
		pl_h=0.; pl_k=move_toward(pl_k,0.,dt*7.); pl_b=pl_b.lerp(Vector3.ZERO,1.-exp(-9.*dt)); if pl_k<=0.: pl={}
		return
	if pl_h<=0.: pl={} # parou agora: trava os dois pés onde estão e fecha a passada com passos de verdade, sem escorregar
	pl_h=1.; pl_k=move_toward(pl_k,1.,dt*7.); pl_t+=dt; var by:=global_rotation.y; var R:=Basis(Vector3.UP,by).x; var fw:=-Basis(Vector3.UP,by).z; var st:float=1.-pw.agl; var o0:=global_position; var D:={}
	pl_so=0. if absf(giro_v)>.15 else pl_so+dt
	if pl_so>pl_prox: pl_var=-pl_var; pl_so=.9; pl_prox=pl_so+randf_range(7.,14.) # de tempos em tempos troca a perna que carrega o peso
	for s in ["l","r"]:
		var k:=-1. if s=="l" else 1.; var q:Vector3=W[s]-o0; var la:=q.dot(R); var fr:=q.dot(fw); la=k*clampf(absf(la),lerpf(.13,.125,st),lerpf(.24,.17,st)); fr+=st*k*pl_var*.055
		D[s]=[o0+R*la+fw*fr,by-k*(.20 if k*pl_var<0. else .10)*st]
		if not pl.has(s): pl[s]={"p":W[s]+(tv_o[s] as Vector3),"y":by,"t":1.,"p0":W[s],"y0":by,"d":.3,"h":.05}
		var g:Dictionary=pl[s]; if Vector2(g.p.x-W[s].x,g.p.z-W[s].z).length()>.85: g.p=W[s]; g.y=by; g.t=1.
	var lim:=1. if vel_v<=vsu+.05 or vel_v<.05 else 9.; var muda:bool=pw.agl>.02 and pw.agl<.97; var livre:bool=pl.r.t>=1. and (pl.l.t>=1. or muda and pl.l.t>.3) # muda: ajoelhando ou levantando; quem anda é a perna do joelho no chão (a direita), a outra fica
	if livre:
		var me:="";var mv_:=lim
		for s in ["l","r"]:
			var g:Dictionary=pl[s]; var e:=maxf(absf(wrapf(D[s][1]-g.y,-PI,PI))/.42,Vector2(g.p.x-D[s][0].x,g.p.z-D[s][0].z).length()/.11)
			if (s=="l" and giro_v>.3) or (s=="r" and giro_v<-.3): e*=1.25 # abre primeiro o pé do lado do giro: as pernas não se cruzam
			var fo_:float=(g.p-o0).dot(R)*(-1. if s=="l" else 1.); if fo_<.10 and absf(giro_v)>.3: e=maxf(e,1.+(.10-fo_)*12.) # o corpo girou por cima deste pé: é ele que anda
			if muda: e*=2.5 if s=="r" else .3
			if e>mv_: mv_=e; me=s
		if me!="": var g:Dictionary=pl[me]; g.t=0.; g.p0=g.p; g.y0=g.y; var ds:=Vector2(g.p.x-D[me][0].x,g.p.z-D[me][0].z).length(); g.h=lerpf(.022,.055,smoothstep(.08,.30,ds)); g.d=lerpf(.32 if muda else lerpf(.38,.30,smoothstep(.15,.35,ds)),.17,clampf(absf(giro_v)/4.,0.,1.)) # passo curto levanta pouco o pé
	var ap_:=0.
	for s in ["l","r"]:
		var g:Dictionary=pl[s]
		if g.t<1.:
			g.t=minf(g.t+dt/g.d,1.); var u:=smoothstep(0.,1.,g.t); var pv:float=giro_v*float(g.d)*.55; var al:Vector3=D[s][0]-o0; al=o0+al.rotated(Vector3.UP,pv); var a0:Vector3=g.p0-o0; var a1:=al-o0; var r_:=lerpf(Vector2(a0.x,a0.z).length(),Vector2(a1.x,a1.z).length(),u); var an:=lerp_angle(atan2(a0.x,a0.z),atan2(a1.x,a1.z),u)
			g.p=o0+Vector3(sin(an)*r_,0.,cos(an)*r_); var ou:Vector3=pl["r" if s=="l" else "l"].p; var af:=Vector3(g.p.x-ou.x,0,g.p.z-ou.z); if af.length()<.19: g.p=Vector3(ou.x,g.p.y,ou.z)+(af.normalized() if af.length()>.01 else a1.normalized())*lerpf(maxf(af.length(),.01),.19,u) # um pé não passa por cima do outro
			g.y=lerp_angle(g.y0,D[s][1]+pv,u); ap_=(1. if s=="l" else -1.)*sin(g.t*PI)
			if g.t>=1.: pisou+=1
		var ey:=wrapf(g.y-by,-PI,PI); var le:=lerpf(.62,.78,st); if absf(ey)>le: # mouse muito rápido: o pé gira junto com o corpo, no lugar e no rumo, em vez de torcer a perna
			var ex:=le*signf(ey)-ey; g.y+=ex; g.p=o0+(g.p-o0).rotated(Vector3.UP,ex); g.p0=o0+(g.p0-o0).rotated(Vector3.UP,ex); g.y0+=ex
		var la2:float=(g.p-o0).dot(R)*(-1. if s=="l" else 1.); if la2<(.125 if g.t<1. else .05) and (g.t<1. or absf(giro_v)>.3): g.p+=R*(-1. if s=="l" else 1.)*((.125 if g.t<1. else .05)-la2)*(smoothstep(0.,.8,g.t) if g.t<1. else minf(dt*12.,1.)) # cada pé no seu lado: canela nunca cruza canela
	var lat:float=(.012*sin(pl_t*.62)-pl_var*.016)*st+.026*ap_; var bx:Vector3=R*lat+fw*.006*sin(pl_t*.41+1.)*st+Vector3.DOWN*((.004+.003*sin(pl_t*1.3))*st+.010*absf(ap_)); pl_b=pl_b.lerp(bx,1.-exp(-7.*dt))
func joelho(s:String,extra:=0.)->Vector3: # para onde o joelho aponta: a frente da própria coxa; com a perna dobrada, o lado em que ela já está
	var a:=gb("thigh_"+s).origin; var c:=gb("calf_"+s).origin; var f:=gb("foot_"+s).origin; var d:=(f-a).normalized(); var p:=c-a; p-=d*p.dot(d); var ff:=d.cross(eixo(s)).normalized(); var k:=smoothstep(.03,.10,p.length()/maxf(a.distance_to(f),.001))*smoothstep(0.,.35,p.normalized().dot(ff)); p=(ff*(1.-k)+p.normalized()*k).normalized()
	if extra<=0.: return p
	var fr:=gb("ball_"+s).origin-f; fr-=d*fr.dot(d); return p if fr.length()<.02*a.distance_to(f) else (p*(1.-extra)+fr.normalized()*extra).normalized()
var som:={}
var som_m:ShaderMaterial; var som_l:=[]
func luz_px(u:Vector2)->Vector3: # luz assada no ponto do mapa, misturando os quatro pontos vizinhos como a placa faz
	var im:=G.ltimg; var p:=u*Vector2(im.get_size())-Vector2(.5,.5); var a:=p.floor(); var f:=p-a; var w:=im.get_width()-1; var h:=im.get_height()-1; var x0:=clampi(int(a.x),0,w); var y0:=clampi(int(a.y),0,h); var x1:=mini(x0+1,w); var y1:=mini(y0+1,h)
	var c:=im.get_pixel(x0,y0).lerp(im.get_pixel(x1,y0),f.x).lerp(im.get_pixel(x0,y1).lerp(im.get_pixel(x1,y1),f.x),f.y); return Vector3(c.r,c.g,c.b)
var tr_p:=[]; var tr_v:=true
func ve_tronco(): # pelos olhos, a roupa do tronco só é desenhada quando algum ponto dela pode aparecer na tela
	if not P_.has("tronco") or not pc.has(P_.medida[0]): return
	if tr_p.is_empty(): # uns 90 pontos espalhados pela roupa, cada um preso ao osso que mais o puxa
		for n in P_.medida:
			var m:MeshInstance3D=pc[n]; var A:=m.mesh.surface_get_arrays(0); var V:PackedVector3Array=A[Mesh.ARRAY_VERTEX]; var U:PackedVector2Array=A[Mesh.ARRAY_TEX_UV2]; var B:PackedInt32Array=A[Mesh.ARRAY_BONES]; var W:PackedFloat32Array=A[Mesh.ARRAY_WEIGHTS]; var nb:=B.size()/V.size(); var visto_:={}
			for t in V.size():
				var c:=Vector3i((V[t]/.085).floor())
				if U[t].x>.25 or visto_.has(c): continue
				visto_[c]=true; var me:=0
				for j in nb: if W[t*nb+j]>W[t*nb+me]: me=j
				var q:=B[t*nb+me]; tr_p.append([sk.find_bone(nome_liga(m,q)),m.skin.get_bind_pose(q)*V[t]])
	var ve:=visto; var cam:=get_viewport().get_camera_3d()
	if not ve and cam:
		var f:=cam.get_frustum(); var g:={}; var X:=sk.global_transform
		for p in tr_p:
			if not g.has(p[0]): g[p[0]]=X*sk.get_bone_global_pose(p[0])
			var w:Vector3=g[p[0]]*p[1]; var dentro:=true
			for i in [2,3,4,5]: if (f[i] as Plane).distance_to(w)>.07: dentro=false; break
			if dentro: ve=true; break
	if ve!=tr_v or G.args.has("tr1"):
		tr_v=ve
		for n in P_.tronco: if pc.has(n) and not (n in P_.some): pc[n].visible=ve
var vlu_:=Vector3(-1,0,0)
func luz_corpo(): # a mesma conta que o programa da pele fazia em cada ponto do corpo
	if G.ltimg==null or not P_.has("rigida"): return
	var o:=global_position; var u:=Vector2(o.x,o.z)/World.S+Vector2(.5,.5); var d:=Vector2(.0006,.00022); var l:=(luz_px(u)*2.+luz_px(u+d)+luz_px(u-d)+luz_px(u+Vector2(-d.y,d.x))+luz_px(u+Vector2(d.y,-d.x)))/6.
	var r:=l*l*1.3; r.y=r.y*.72+l.y*.27; var v:=Vector3(clampf(r.x/.46,0.,1.),maxf(r.y*1.75,.34),r.z*1.4+.05)
	if v.distance_squared_to(vlu_)<1e-6: return
	vlu_=v
	for n in pc: var mt=pc[n].get_surface_override_material(0); if mt: mt.set_shader_parameter("vlu",v)
func sombra_sol(): # sombra do corpo inteiro no chão, na direção do sol (as malhas são as mesmas, achatadas no plano do chão)
	if som_m==null: som_m=ShaderMaterial.new(); som_m.shader=G.shader("sombra"); som_m.render_priority=4; som_m.set_shader_parameter("lt",G.lt)
	for x in som_l.duplicate(): if not is_instance_valid(x[0]) or not is_instance_valid(x[1]): som_l.erase(x); if is_instance_valid(x[1]): x[1].queue_free()
	var L:=[]; for n in P_.get("sombra",pc.keys()): if pc.has(n) and (P_.has("sombra") or not n in ["vig_olho","vig_rosto","vig_cinto","su_olho","su_colo","su_regata"]): L.append(pc[n])
	for g in [arma]+costas.values(): if g: L.append_array(g.find_children("*","MeshInstance3D",true,false).filter(func(m): return not m.has_meta("sombra")))
	for m:MeshInstance3D in L:
		if m.has_meta("tem_s"): continue
		m.set_meta("tem_s",true); var q:=MeshInstance3D.new(); q.set_meta("sombra",true); q.mesh=m.mesh; q.cast_shadow=0; q.extra_cull_margin=6.; q.material_override=som_m
		if m.skin: m.get_parent().add_child(q); q.transform=m.transform; q.skin=m.skin; q.skeleton=m.skeleton
		else: m.add_child(q)
		som_l.append([m,q])
	som_m.set_shader_parameter("p0",Vector3(global_position.x,chao,global_position.z)); som_m.set_shader_parameter("pn",((pe_n.l as Vector3)+(pe_n.r as Vector3)).normalized()); som_k=move_toward(som_k,1. if G.cfg.qual!=0 and not G.args.has("semsombra") and mov_n.begins_with("nada")==false else 0.,.1); som_m.set_shader_parameter("k",som_k)
	for x in som_l: x[1].visible=som_k>0.
var som_k:=1.
func sombra_pes(): # mancha de contato debaixo de cada sola: sem ela o pé parece solto no ar
	if som.is_empty():
		for s in ["l","r"]:
			var m:=MeshInstance3D.new(); var q:=PlaneMesh.new(); q.size=Vector2(.30,.52); m.mesh=q; var t:=ShaderMaterial.new(); t.shader=G.shader("contato"); t.render_priority=6; m.material_override=t; m.cast_shadow=0; m.top_level=true; add_child(m); som[s]=m
	for s in ["l","r"]:
		var a:=mundo("foot_"+s).origin; var b:=mundo("ball_"+s).origin; var y:float=chao+pe_o[s]; var h:=maxf(minf(b.y-.03,a.y-.10)-y,0.); var m:MeshInstance3D=som[s]; var f:=Vector3(b.x-a.x,0,b.z-a.z); var k:=clampf(1.-h/.20,0.,1.)*(1. if no_chao>.3 else 0.); m.visible=k>.02 and f.length()>.02
		if m.visible: var ce:=(a+b)*.5+f*.12; var pn:Vector3=pe_n[s]; f=f.normalized(); f=(f-pn*f.dot(pn)).normalized(); var ds_:=Vector2(ce.x-a.x,ce.z-a.z); y-=(pn.x*ds_.x+pn.z*ds_.y)/pn.y+.11*(1./pn.y-1.); m.global_transform=Transform3D(Basis(pn.cross(-f).normalized()*(1.+h*3.),pn,-f*(1.+h*2.)),Vector3(ce.x,y,ce.z)+pn*.014); m.material_override.set_shader_parameter("k",k)
func pes(dt:float): # pés acompanham degrau e ladeira
	if not viva or not is_inside_tree(): pl_k=0.; pl_h=0.; pl={}; return
	endireita("l"); endireita("r")
	beira_t=.5 if beira else maxf(beira_t-dt,0.)
	if beira_t>0.: # subindo na laje: assim que os dois pés passam da beira o corpo assenta nela, em vez de pairar
		var me:=9.; for s in ["l","r"]: var b:=mundo("ball_"+s).origin; var hb:=get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(b+Vector3.UP*.3,b+Vector3.DOWN*.75,1)); me=minf(me,b.y-hb.position.y-.012 if hb else -1.)
		assenta=lerpf(assenta,maxf(me,0.),1.-exp(-10.*dt)); var pa:=gb("pelvis"); var iw:=sk.global_transform.affine_inverse(); pa.origin+=iw.basis*(Vector3.DOWN*assenta); sb("pelvis",pa)
	else: assenta=0.
	if mov_n!="" and not mov_n.begins_with("parede") and mov_n!="espera" or degrau:
		tv={"l":false,"r":false}; tv_o={"l":Vector3.ZERO,"r":Vector3.ZERO}; pe_o={"l":0.,"r":0.}; quad=0.; pl_k=0.; pl_h=0.; pl={}
		if mov_n.begins_with("als_"): sola()
		return
	if sobe_: pl_k=0.; pl_h=0.; pl={}; pes_beira(dt); tv_o={"l":Vector3.ZERO,"r":Vector3.ZERO}; return
	beira_x=0.
	if passa: pl_k=0.; pl_h=0.; pl={}; pes_cerca(); tv_o={"l":Vector3.ZERO,"r":Vector3.ZERO}; return
	var ss:=get_world_3d().direct_space_state; var inv:=sk.global_transform.affine_inverse(); var up:=(inv.basis*Vector3.UP).normalized(); var baixo:=0.; var N:={}; var W:={"l":mundo("foot_l").origin,"r":mundo("foot_r").origin}
	planta(dt,mov_n=="" and no_chao>.95 and (vsu<.22 or (vel_v<.8 and vel_v<vsu-.05) or (pl_h>0. and vel_v<.45)) and bru<.01 and pw.esp<.02,W)
	for s in ["l","r"]:
		var p:Vector3=W[s]; if pl_k>0.: p=p.lerp(Vector3(pl[s].p.x,p.y,pl[s].p.z),pl_k)
		var q:=PhysicsRayQueryParameters3D.create(Vector3(p.x,chao+.55,p.z),Vector3(p.x,chao-.55,p.z),1); var h:=ss.intersect_ray(q) if no_chao>.02 else {}
		var o:=clampf(h.position.y-chao,-.30,.38) if h and h.normal.y>.6 else 0.
		if h and pl_k>.3 and h.normal.y>.965: # plano, mas a ponta da bota pode estar em cima de um degrau: sobe o pé inteiro
			var fp:=mundo("ball_"+s).origin-mundo("foot_"+s).origin; fp.y=0.; fp=fp.normalized()*.20; var q2:=PhysicsRayQueryParameters3D.create(q.from+fp,q.to+fp,1); var h2:=ss.intersect_ray(q2); if h2 and h2.normal.y>.9 and h2.position.y-h.position.y>.05: o=clampf(h2.position.y-chao,-.30,.38)
		if h and h.normal.y>.6: o+=.11*(1./h.normal.y-1.) # na ladeira o tornozelo fica mais alto para a sola inteira encostar
		pe_o[s]=lerpf(pe_o[s],o*no_chao,1.-exp(-16.*dt)); N[s]=h.normal if h and h.normal.y>.6 else Vector3.UP; pe_n[s]=(pe_n[s] as Vector3).lerp(N[s],1.-exp(-14.*dt)).normalized(); baixo=minf(baixo,pe_o[s])
	quad=lerpf(quad,baixo,1.-exp(-12.*dt)); var es:=inv.basis.get_scale().x; var dif:=(chao-global_position.y)
	var tl:=trava("l",dt); var tt:=trava("r",dt); var O:={"l":tl,"r":tt}
	for s in ["l","r"]: O[s].y+=maxf(.012-(mundo("ball_"+s).origin.y-chao),0.)*no_chao # a ponta nunca entra no chão
	if pl_k>0.: # parado: pés plantados, joelho solto, peso numa perna
		for s in ["l","r"]: var g:Dictionary=pl[s]; var ho:=Vector3(g.p.x-W[s].x,0,g.p.z-W[s].z); O[s]=(O[s] as Vector3).lerp(ho+Vector3.UP*(sin(g.t*PI)*float(g.h) if g.t<1. else 0.),pl_h)
		var pb:=gb("pelvis"); var F2:={"l":gb("foot_l"),"r":gb("foot_r")}; 
		var ch_:float=pl_k*(1.-pw.agl)
		for s in ["l","r"]: # sola chapada no chão: orientação e altura de quem está em pé, só o rumo vem do corpo
			var rf:Transform3D=rest["foot_"+s]; var vr:Vector3=rest["ball_"+s].origin-rf.origin; var fk:=F2[s] as Transform3D; fk.basis=Basis(fk.basis.get_rotation_quaternion().slerp(rf.basis.get_rotation_quaternion(),ch_)).scaled(fk.basis.get_scale()); var vb:=fk.basis.orthonormalized()*rf.basis.orthonormalized().inverse()*vr; fk.origin.y-=minf(fk.origin.y-rf.origin.y,fk.origin.y+vb.y-(rest["ball_"+s] as Transform3D).origin.y)*pl_k; F2[s]=fk
		pb.origin+=inv.basis*pl_b*pl_k+up*quad*es; sb("pelvis",pb)
		var fa:=.12*es; for s in ["l","r"]: var q_:=gb("thigh_"+s).origin; var ce:=gb("calf_"+s).origin; var L_:=q_.distance_to(ce)+ce.distance_to(gb("foot_"+s).origin); fa=minf(fa,L_*.978-q_.distance_to(F2[s].origin+up*(pe_o[s]+dif*no_chao)*es+inv.basis*Vector3(O[s].x,0.,O[s].z))) # quanto o quadril pode subir até a perna mais esticada ficar quase reta
		ergue_q=lerpf(ergue_q,clampf(fa,-.08*es,.12*es)*ch_,1.-exp(-9.*dt)) if visto else 0.; pb=gb("pelvis"); pb.origin+=up*ergue_q; sb("pelvis",pb) # em pé e parado ninguém fica de joelho dobrado
		for s in ["l","r"]:
			var g:Dictionary=pl[s]; var n2:Vector3=(inv.basis*(pe_n[s] as Vector3)).normalized(); var gi:=Quaternion(up,wrapf(g.y-global_rotation.y,-PI,PI)*pl_k); sb("foot_"+s,Transform3D(F2[s].basis,gb("foot_"+s).origin)); var jo:=gi.slerp(Quaternion.IDENTITY,.32)*joelho(s); var fh:Vector3=rest["ball_"+s].origin-rest["foot_"+s].origin; fh.y=0.; jo=jo.lerp(gi*fh.normalized()*.65+inv.basis.orthonormalized()*(-global_basis.z)*.35,ch_) # em pé, o joelho olha entre a ponta do pé plantado e a frente do corpo
			perna(s,F2[s].origin+up*(pe_o[s]+dif*no_chao)*es+inv.basis*(O[s] as Vector3),Quaternion.IDENTITY.slerp(Quaternion(up,n2),no_chao)*gi,jo); torce(s)
		return
	for s in ["l","r"]: if no_chao>.5 and bru<.01 and dobra(s)<.06: perna(s,gb("foot_"+s).origin,Quaternion.IDENTITY)
	var ced:=0.
	if visto and no_chao>.5 and bru<.01 and vsu<3.6: # andando: se o pé preso ficou longe, o quadril baixa um pouco em vez de a perna travar reta
		for s in ["l","r"]: if tv[s]: ced=minf(ced,perna_l(s)*.975-mundo("thigh_"+s).origin.distance_to(mundo("foot_"+s).origin+(O[s] as Vector3)))
	ergue_q=lerpf(ergue_q,maxf(ced,-.07)*es,1.-exp(-13.*dt))
	if absf(ergue_q)<.002*es and absf(quad)+absf(pe_o.l)+absf(pe_o.r)<.004 and absf(dif)<.004 and O.l.length()+O.r.length()<.002: sola(); return
	var F:={"l":gb("foot_l").origin,"r":gb("foot_r").origin}; var pv:=gb("pelvis"); pv.origin+=up*(quad*es+ergue_q); sb("pelvis",pv)
	for s in ["l","r"]:
		var n:Vector3=(inv.basis*(N[s] as Vector3)).normalized(); perna(s,F[s]+up*(pe_o[s]+dif*no_chao)*es+inv.basis*(O[s] as Vector3),Quaternion.IDENTITY.slerp(Quaternion(up,n),.75*no_chao))
	sola()

var recar:=0. # recarregando o revólver: a arma vem para o peito e o braço dobra
var pr_q:=0.; var mi_q:=0.; var corre_a:=0. # pedidos do jogador: arma pronta, mirando, correndo com ela no peito
func tronco_(): # depois de passo(): coluna, cabeça e, com o ALS, os braços na pose da arma
	var dtt:=minf(get_process_delta_time(),.05)
	if als:
		als.pr=move_toward(als.pr,pr_q,dtt*3.6); als.mi=mi_q*(1.-recar); var q_:=1. if arma and mov_n=="" and bru<.3 and saque<.5 else 0.; als.ov=move_toward(als.ov,q_*(1.-pw.esp*.5),dtt*4.); if arma: als.ov_n=arma_n
	if saque>0. and arma: var g_:=sin(saque*PI); tronco-=.30*g_; pende+=.10*g_ # o ombro abre para a mão passar
	var inv:=sk.global_transform.affine_inverse(); var cb:=inv.basis.orthonormalized(); var dir:=(cb*global_basis.x).normalized(); var up:=(cb*Vector3.UP).normalized()
	var fr:=up.cross(dir).normalized()
	for s in ["l","r"]: var k:=-1. if s=="l" else 1.; gira("clavicle_"+s,Quaternion(fr,OMB*k)); gira("upperarm_"+s,Quaternion(fr,(OMB2-OMB)*k))
	if als:
		var ko:=smoothstep(0.,1.,als.ov); als.tronco(sk,als.ov_n=="revolver",pitch,ko,lerpf(.85,.35,als.mi)); olha_livre(dir,up); var pt:=pitch*(1.-als.mi*ko)
		var er:float=als.agac*(1.-bru)*(1.-pw.esp)*(1. if visto else .5) if mov_n=="" else 0.
		if er>.01: # agachado: tronco um pouco mais em pé, a coxa não entra no colete
			for b in [["spine_01",.13],["spine_02",.12],["neck_01",-.10],["head",-.12]]: gira(b[0],Quaternion(dir,er*b[1]))
		if absf(pitch)>.001 or absf(tronco)>.001: # olhar: pouco na cintura, o resto dividido entre peito, pescoço e cabeça
			for b in [["spine_01",.10],["spine_02",.16],["spine_03",.22]]: gira(b[0],Quaternion(up,tronco*b[1]*1.7*(1.-bru))*Quaternion(dir,pt*b[1]*(1.-bru*.6)))
			gira("neck_01",Quaternion(up,tronco*.08*(1.-bru))*Quaternion(dir,pt*.20)); gira("head",Quaternion(up,tronco*.10*(1.-bru))*Quaternion(dir,pt*.26))
	else: vida(dir,up,fr)
	if not als and (absf(pitch)>.001 or absf(tronco)>.001):
		for b in [["spine_01",.18],["spine_02",.22],["spine_03",.22]]: gira(b[0],Quaternion(up,tronco*b[1]*1.6*(1.-bru))*Quaternion(dir,pitch*b[1]*(1.-bru*.6)))
		gira("neck_01",Quaternion(dir,pitch*.18)); gira("head",Quaternion(dir,pitch*.2))
	if absf(pende)>.003: # inclina o tronco para espiar, a cabeça fica mais na vertical
		for b in [["spine_01",.16],["spine_02",.16],["spine_03",.12]]: gira(b[0],Quaternion(fr,pende*b[1]))
		gira("head",Quaternion(fr,-pende*.18))
	if absf(coice)>.001: gira("spine_02",Quaternion(dir,coice*.35)); gira("spine_03",Quaternion(dir,coice*.6)*Quaternion(up,-coice*.5)); gira("neck_01",Quaternion(dir,-coice*.5))
	if impacto.length()>.002: gira("spine_02",Quaternion(dir,impacto.y)*Quaternion(up,impacto.x)); gira("head",Quaternion(dir,impacto.y*.8))
	if olhar!=Vector2.ZERO:
		gira("neck_01",Quaternion(up,olhar.x*.45)*Quaternion(dir,olhar.y*.4)); gira("head",Quaternion(up,olhar.x*.55)*Quaternion(dir,olhar.y*.6))
func pose(): # braços na arma, depois de corpo.alvo decidido
	var inv:=sk.global_transform.affine_inverse()
	if arma:
		tch=global_transform.affine_inverse()*sk.global_transform; tvt=tronco_b().affine_inverse()*sk.global_transform
		if visto: # colete e bolsos empurram a arma para a frente até o braço caber
			var dt_:=minf(get_process_delta_time(),.05); var pe:=maxf(folga.r,folga.l if solta_e<.5 and mix_e<.5 and junto<.5 else -.2)+.006; pe=pe if pe>.0 else minf(pe+.012,0.); empurra=clampf(empurra+clampf(pe*5.*dt_,-.12*dt_,.6*dt_),0.,.20) if saque<.02 and ik>.9 and bru<.3 else move_toward(empurra,0.,dt_*.5)
			alvo.origin-=global_basis.z.normalized()*empurra
		if puxa>.001: alvo.origin+=(tronco_b().origin-alvo.origin).normalized()*puxa*(1. if visto else .0)
		if visto and als and arma_n=="revolver" and als.mi>.001 and saque<=.0 and bru<.5: # mirando com uma mão só: braço esticado na linha do ombro, sem V no cotovelo
			var om:=mundo("upperarm_r").origin; var fm_:=-alvo.basis.z.normalized(); var pu:=alvo*(peg(arma_n,"d") as Transform3D).origin-fm_*.085; pu=pu.lerp(alvo*pul_r,smoothstep(.5,1.,als.mi) if quem=="homem" and pul_r!=Vector3.ZERO else 0.); var v_:=pu-om; var pf:=v_-fm_*v_.dot(fm_); var la:=global_basis.x.normalized(); pf-=la*pf.dot(la)*.72
			if quem=="homem" and als.mi>.9: mais=clampf(mais+(.9965-est_l)*4.*minf(get_process_delta_time(),.05),-.03,.12)
			var br:float=(len_.r.x+len_.r.y)/inv.basis.get_scale().x*(.9975 if quem=="homem" else .972); pf=pf.limit_length(br*.42); alvo.origin+=(om+pf+fm_*sqrt(br*br-pf.length_squared())+fm_*mais-pu)*smoothstep(0.,1.,als.mi)*(1.-recar)
		if saque>0.: alvo=trajeto(alvo,arma_n,saque); ik=minf(ik,saque_k)
		arma.global_transform=alvo
		if ik>.001:
			braco("r",peg(arma_n,"d"),mao_d,mix_d,ik,inv); var so:=maxf(maxf(maxf(solta_e,smoothstep(.03,.22,saque)),apoio_k),maxf(maxf(porta_k,junto),1.-ik)); if so<.999: var pe_:=peg(arma_n,"e"); pe_.origin.z+=desliza; braco("l",pe_,mao_e,mix_e,ik*(1.-so),inv)
			fecha("r",(dedos_d*(1.-.75*mix_d)+.55*mix_d)*lerpf(1.,lerpf(.45,1.,smoothstep(.80,1.,saque_k)),smoothstep(.3,.6,saque)),1.-mix_d); fecha("l",lerpf(dedos_e*(1.28 if arma_n=="mosin" else 1.),.92 if arma_n=="ak" else .55,mix_e),0.)
			if als and so>.98 and esc_k<.01 and porta_k<.01: solta("l")
			agarra("r",(1.-mix_d)*smoothstep(.55,1.,saque_k)*smoothstep(.5,1.,ik)); agarra("l",(1.-mix_e)*(1.-so)*smoothstep(.5,1.,ik))
		if esc_k>.01: fecha("r",lerpf(dedos_d,1.05,esc_k),0.); fecha("l",lerpf(dedos_e,1.05,esc_k),0.)
	else: var kd:=lerpf(.32,1.05,esc_k); fecha("r",kd,0.); fecha("l",kd,0.); if als and esc_k<.01: solta("r"); solta("l")
	for s in ["l","r"]: reparte(s)
	for n in costas: costas[n].global_transform=guardada(n)
	poe_coldre()
	sombra_pes(); sombra_sol(); luz_corpo(); ve_tronco()
	if mov_n=="nada_peito": # a pernada fica embaixo da água
		for s in ["l","r"]: var fo:=mundo("foot_"+s).origin; var so2:=smoothstep(-.26,.10,fo.y)*(fo.y+.26)*.85; if so2>.002: perna(s,inv*(fo+Vector3.DOWN*so2),Quaternion.IDENTITY,inv.basis*(Vector3.DOWN-global_basis.z*.3))
	if visto and mov_n=="" and (bru>.01 or deitando): mao_chao(inv)
	if esc_k>.001: na_escada()
	if porta_k>.001: var m_:="l" if arma else "r"; var fd:=-global_basis.z; fd.y=0.; fd=fd.normalized(); var fre:=smoothstep(.05,.35,(porta_p-global_position).dot(fd)); porta_k*=fre; leva(m_,porta_p-fd*.04,porta_k,Vector3.UP*.55+fd*.8,fd); fecha(m_,.25,0.)
	if apoio_k>.001: var ld:=rumo.cross(Vector3.UP); for s in (["l"] if arma else ["l","r"]): apoia(s,Vector3(face.x,topo+.07,face.z)+rumo*.03+ld*(.24 if s=="r" else -.24),apoio_k)
var deitando:=false # deitando ou levantando
func mao_chao(inv:Transform3D): # a palma apoia no chão, nunca entra nele
	var ss:=get_world_3d().direct_space_state; var up:=(inv.basis*Vector3.UP).normalized()
	for s in ["l","r"]:
		if arma and (s=="r" or ik>.5): continue
		var h:=mundo("hand_"+s).origin; var m:=mundo("middle_01_"+s).origin; var e:=mundo("lowerarm_"+s).origin; var q:=PhysicsRayQueryParameters3D.create(Vector3(h.x,maxf(h.y,chao)+.6,h.z),Vector3(h.x,chao-.6,h.z),1); var r:=ss.intersect_ray(q); if not r: continue
		var y:float=r.position.y; var fe:=y+.055-e.y; var a:=gb("upperarm_"+s).origin
		if fe>0.: var ce:=gb("lowerarm_"+s).origin; gira("upperarm_"+s,Quaternion((ce-a).normalized(),(ce+up*fe*inv.basis.get_scale().x-a).normalized()))
		h=mundo("hand_"+s).origin; var fh:=y+.045-h.y
		if fh>0.: var el:=gb("lowerarm_"+s).origin; var ho:=gb("hand_"+s).origin; gira("lowerarm_"+s,Quaternion((ho-el).normalized(),(ho+up*fh*inv.basis.get_scale().x-el).normalized()))
		h=mundo("hand_"+s).origin; m=mundo("middle_01_"+s).origin; var fm:=y+.022-m.y
		if fm>0.: gira("hand_"+s,Quaternion((inv.basis*(m-h)).normalized(),(inv.basis*(m+Vector3.UP*fm-h)).normalized()))
		var pd:=mundo("middle_03_"+s).origin; m=mundo("middle_01_"+s).origin
		if pd.y<y+.012: # dedos abertos sobre o chão
			var qd:=Quaternion((inv.basis*(pd-m)).normalized(),(inv.basis*(Vector3(pd.x,y+.014,pd.z)-m)).normalized())
			for n in ["index_01_","middle_01_","ring_01_","pinky_01_"]: gira(n+s,qd)
func olha_livre(dir:Vector3,up:Vector3): # parado e sem arma apontada, a cabeça passeia devagar
	var dt:=minf(get_process_delta_time(),.05); vd_k=lerpf(vd_k,pl_k if mov_n=="" else 0.,1.-exp(-4.*dt)); if vd_k<.004: return
	vd_t-=dt; if vd_t<0.: vd_t=randf_range(2.6,7.); vd_o=Vector2(randf_range(-.55,.55),randf_range(-.08,.05)) if randf()<.65 else Vector2.ZERO
	vd_a=vd_a.lerp(vd_o*(1.-als.mi)*(1.-smoothstep(.02,.2,absf(pitch)*.4))*smoothstep(.8,3.,pl_so),1.-exp(-1.9*dt)); gira("spine_03",Quaternion(up,vd_a.x*.20*vd_k)); gira("neck_01",Quaternion(up,vd_a.x*.32*vd_k)); gira("head",Quaternion(up,vd_a.x*.48*vd_k)*Quaternion(dir,vd_a.y*vd_k))
var vd_k:=0.; var vd_s:=0.; var vd_t:=2.; var vd_o:=Vector2.ZERO; var vd_a:=Vector2.ZERO
func vida(dir:Vector3,up:Vector3,fr:Vector3): # parado de verdade: peso numa perna, ombro caído, um braço mais solto que o outro, olhar que passeia
	var dt:=minf(get_process_delta_time(),.05); vd_k=lerpf(vd_k,pl_k*(1.-pw.agl) if mov_n=="" else 0.,1.-exp(-4.*dt)); if vd_k<.004: return
	vd_s=lerpf(vd_s,pl_var,1.-exp(-1.6*dt)); var livre:=clampf(1.-maxf(ik,saque),0.,1.); var k:=vd_k; var re:=sin(G.tm*1.35)
	vd_t-=dt; if vd_t<0.: vd_t=randf_range(2.2,6.); vd_o=Vector2(randf_range(-.62,.62),randf_range(-.10,.07)) if randf()<.7 else Vector2.ZERO
	vd_a=vd_a.lerp(vd_o*livre*smoothstep(.6,2.5,pl_so),1.-exp(-2.2*dt))
	gira("spine_01",Quaternion(fr,.050*vd_s*k)*Quaternion(dir,-.035*k)); gira("spine_03",Quaternion(fr,-.085*vd_s*k)*Quaternion(dir,-(.075+.010*re)*k)*Quaternion(up,vd_a.x*.22*k)); gira("neck_01",Quaternion(dir,.05*k)*Quaternion(up,vd_a.x*.33*k)); gira("head",Quaternion(fr,.045*vd_s*k)*Quaternion(dir,(.05+vd_a.y)*k)*Quaternion(up,vd_a.x*.45*k))
	for s in ["l","r"]:
		var q:=-1. if s=="l" else 1.; var w:=livre if s=="r" else clampf(1.-ik*(1.-maxf(junto,porta_k)),0.,1.); w*=k; if w<.01: continue
		var so:=.5+.5*vd_s*q # 1: lado do peso, braço cai reto; 0: lado solto, braço dobrado à frente
		gira("clavicle_"+s,Quaternion(fr,(.05+.03*so+.012*re)*q*w)); gira("upperarm_"+s,Quaternion(fr,-(.13+.05*(1.-so)+(.07 if s=="r" else 0.))*q*w)*Quaternion(dir,lerpf(.16,-.03,so)*w)); gira("lowerarm_"+s,Quaternion(dir,lerpf(.42,.16,so)*w)*Quaternion(fr,.10*q*w)); gira("hand_"+s,Quaternion(dir,-.10*w))
static func palma(a:Array)->Transform3D: var f:Vector3=a[1].normalized(); var t:Vector3=a[2]; t=(t-f*t.dot(f)).normalized(); return Transform3D(Basis(f,t,f.cross(t)),a[0])
var f_ant:={}; var q_ant:={}; var q_arma:={}; var giro_c:={"l":0.,"r":0.} # giro do cotovelo em volta da linha ombro-mão
func custo_b(dn:Vector3,x:float,hh:float,pole:Vector3,w:float,d:Vector3,F0:Basis,hq:Basis,f0:Vector3,s:String)->float: # desconforto: torção do antebraço + dobra do punho + cotovelo fora do natural
	var e:=dn*x+pole.rotated(dn,w)*hh; var u1:=e.normalized(); var f1:=(d-e).normalized(); var ax:=u1.cross(f1).normalized(); var q:=(hq*(Basis(f1,ax,f1.cross(ax))*F0).inverse()).get_rotation_quaternion(); var ta:float=torc[s]; var tw:float=wrapf(2.*atan2(Vector3(q.x,q.y,q.z).dot(f1),q.w)-ta,-PI,PI)+ta; var db:=(hq*f0).angle_to(f1)
	var cu:=tw*tw/1.7+db*db/1.0+w*w/1.1
	if visto and bru<.5: var f:=fura_braco(om_a+e,om_a+d); for i in 3: var z:=maxf(f[i]+.01,0.); cu+=z*z*4500.
	if visto and bru>=.5: var hc:=(tch*(om_a+e)).y-.060; cu+=hc*hc*(45. if hc>0. else 900.) # deitado, o cotovelo apoia no chão
	if visto and bru<.5: var z2:=maxf(fura(tvt*(om_a+e*.74),.050),0.); cu+=z2*z2*4500.
	return cu
var est_l:=1.; var mais:=0. # quanto o braço direito está esticado (1 = reto) e o avanço que falta para ele ficar reto
var pul_r:=Vector3.ZERO # punho direito visto da arma, medido no quadro anterior
var rola:=-1.7 # giro do cotovelo com o braço esticado
var torc:={"l":0.,"r":0.} # torção do punho pedida à mão (rad), para os testes
var via:=1. # 0: mão na frente do ombro; 1: mão na arma
const BR:=["clavicle_","upperarm_","lowerarm_","lowerarm_twist_01_","lowerarm_twist_02_","hand_"]
func braco(s:String,pal:Transform3D,alt,mx:float,k:float,inv:Transform3D): # entre o clipe e a arma a mistura é junta a junta: o braço faz arco, não atravessa o corpo nem vira de repente
	var lg:=s=="r" and saque>.5 and arma_n!="revolver"; via=smoothstep(.38,1.,k) if lg else 1.
	if k>.999: # numa linha só, o "return" caía dentro do segundo if e o braço era resolvido duas vezes em quadros alternados: era essa a tremida da mão
		braco_(s,pal,alt,mx,1.,inv)
		if atras.get(s,false) or saque>.02: segura_giro(s)
		return
	if lg: k=smoothstep(0.,.55,k)
	if s=="l" and saque>.0: desv=.17*sin(clampf(k,0.,1.)*PI); braco_(s,pal,alt,mx,k,inv); desv=0.; segura_giro(s); return
	var Q:={}; for b in BR: if ix.has(b+s): Q[b]=[sk.get_bone_pose_rotation(ix[b+s]),sk.get_bone_pose_position(ix[b+s])]
	braco_(s,pal,alt,mx,1.,inv)
	for b in Q: var i:int=ix[b+s]; sk.set_bone_pose_rotation(i,(Q[b][0] as Quaternion).slerp(sk.get_bone_pose_rotation(i),k)); sk.set_bone_pose_position(i,(Q[b][1] as Vector3).lerp(sk.get_bone_pose_position(i),k))
	segura_giro(s)
var desliza:=0.; var puxa:=0. # mão esquerda recua pelo guarda-mão; arma chega mais perto do ombro
var desv:=0.; var gant:={}; var atras:={} # giro de cada junta no quadro anterior, para a mistura nunca dar tranco
func segura_giro(s:String):
	var fr:=Engine.get_process_frames(); var mx:=(11. if saque<=.02 else 15.)*minf(get_process_delta_time(),.05); var at:=false; var presa:bool=saque>.02 and saque_k>.999 and not atras.get(s,false) # mão fechada na arma: só acompanha
	for b in BR:
		if not ix.has(b+s): continue
		var i:int=ix[b+s]; var q:=sk.get_bone_pose_rotation(i); var a:Array=gant.get(b+s,[q,fr])
		if fr-int(a[1])<=1: var an:=(a[0] as Quaternion).angle_to(q); if an>mx and not presa: q=(a[0] as Quaternion).slerp(q,mx/an); sk.set_bone_pose_rotation(i,q); at=true
		gant[b+s]=[q,fr]
	atras[s]=at
var sua:={} # valores do quadro anterior: toda correção do braço entra amortecida; sem isso uma puxava a outra e a mão tremia
func suave(k:String,v:float,rz:float,dt:float)->float: var x:float=lerpf(float(sua.get(k,v)),v,1.-exp(-rz*dt)); sua[k]=x; return x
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
		var fm:=(R*(hr.origin-(rest["lowerarm_"+s] as Transform3D).origin).normalized()).normalized(); var exc:=suave("exc"+s,clampf(fm.angle_to(fa)-lerpf(.90,.50,mx),0.,lerpf(.62,1.2,mx)),lerpf(5.,9.,mx),dt); var ei:=fm.cross(fa)
		if exc>.001 and ei.length()>.05: R=Basis(ei.normalized(),exc*lerpf(.75,1.,mx))*R; hb=R*hr.basis; hp=g.origin-R*(qs.x*.078+qs.z*.022)
	var cur_h:=gb("hand_"+s); if k<.999: hp=cur_h.origin.lerp(hp,k)+inv.basis.orthonormalized()*(-global_basis.z.normalized())*desv*inv.basis.get_scale().x; hb=Basis(cur_h.basis.get_rotation_quaternion().slerp(hb.get_rotation_quaternion(),k))
	var a:=gb("upperarm_"+s).origin; var L:Vector2=len_[s]; var d:=hp-a; var l:=d.length(); var alc:=(L.x+L.y)*(.995 if quem!="homem" else .999); if s=="r" and arma_n=="revolver": pul_r=alvo.affine_inverse()*(sk.global_transform*hp)
	var ergue:=smoothstep(.0,.9,d.normalized().dot((tvt.basis.inverse()*Vector3.UP).normalized()))*.42 if s=="r" and visto else 0.
	if ergue>.002: var cl:=gb("clavicle_"+s); var dc:=(a-cl.origin).normalized(); var ei_:=dc.cross((tvt.basis.inverse()*Vector3.UP).normalized()); if ei_.length()>.01: gira("clavicle_"+s,Quaternion(ei_.normalized(),ergue)); a=gb("upperarm_"+s).origin; d=hp-a; l=d.length()
	var falta:=0.
	var cl:=gb("clavicle_"+s); var dc:=a-cl.origin; var ucl:=(tvt.basis.inverse()*Vector3.UP).normalized(); var dh:=d-ucl*minf(d.dot(ucl),0.); var ei_:=dc.normalized().cross(dh.normalized()); var cg:=suave("cl"+s,clampf((l-alc*(.95 if quem!="homem" or s=="l" or arma_n!="revolver" or not als else lerpf(.95,1.,als.mi)))/maxf(dc.length()*ei_.length(),.05),0.,.33),7.,dt)
	if cg>.002 and ei_.length()>.05: gira("clavicle_"+s,Quaternion(ei_.normalized(),cg)); a=gb("upperarm_"+s).origin; d=hp-a; l=d.length() # braço curto: a clavícula gira para a frente (até uns 19 graus) e nunca para baixo; o ombro não sai do lugar
	falta=maxf(l-alc,0.); l=minf(l,alc); if s=="r": est_l=l/(L.x+L.y)
	if s=="l": desliza=clampf(desliza+(minf(falta*7.,.5) if falta>0. else -.05*smoothstep(.96,.90,d.length()/alc))*dt,0.,.12)
	else: puxa=clampf(puxa+(minf(falta*7.,.5) if falta>0. else -.06*smoothstep(.96,.90,d.length()/alc))*dt,0.,.12)
	var dn:=d.normalized(); var x:=(L.x*L.x-L.y*L.y+l*l)/(2.*l); var hh:=sqrt(maxf(L.x*L.x-x*x,.0004)); var cb:=inv.basis.orthonormalized(); var lado:=1. if s=="r" else -1.
	var pole:Vector3=cb*(global_basis.orthonormalized()*Vector3(.62*lado,-1.,.30).lerp(Vector3(.75,.55,-.75) if arma_n!="revolver" else Vector3(.35,-1.,.55),smoothstep(.35,.8,saque)*via if s=="r" else 0.)); if als and als.ov>.02 and saque<.02: var ca:=gb("lowerarm_"+s).origin-a; ca-=dn*ca.dot(dn); if ca.length()>.02: pole=pole.normalized().lerp(ca.normalized(),als.ov*(1.-corre_a*.5)*(1. if visto else .6)) # cotovelo onde a pose do ALS põe
	if visto and s=="r" and als and als.mi>.01 and arma_n!="revolver" and saque<.02 and bru<.5: pole=pole.normalized().lerp(cb*(global_basis.orthonormalized()*Vector3(1.,.12 if arma_n=="mosin" else 0.,.12)),float(G.args.get("cotov",".95" if arma_n=="mosin" else ".70"))*als.mi) # mirando com arma longa o cotovelo direito abre: punho mais reto
	if visto and s=="r" and als and als.ov>.02 and arma_n!="revolver" and saque<.02 and bru<.5: pole=pole.normalized().lerp(cb*(global_basis.orthonormalized()*Vector3(.45,-1.,.25)).normalized(),float(G.args.get("cotb",".35" if quem=="quantum" else ".75"))*als.ov*(1.-als.mi)*(1.-corre_a)) # calmo, cotovelo mais baixo: a coronha passa por cima da manga
	if not visto and s=="r" and saque<.02: pole=pole.lerp(cb*(global_basis.orthonormalized()*Vector3(.10,-.45,1.)),smoothstep(.08,.55,-pitch)) # olhando para baixo o cotovelo vai para trás e sai da frente dos olhos
	pole=(pole-dn*pole.dot(dn)).normalized();
	var est:float=als.mi if quem=="homem" and visto and s=="r" and als and arma_n=="revolver" and saque<.02 and bru<.5 else 0. # braço esticado: o cotovelo quase não aparece, então ele roda até dividir a torção entre ombro e antebraço (sem isso o ombro torcia 170 graus e o braço afinava)
	if est>.3: var to_:=wrapf(float(tor_o.get("r",0.))+1.4,-PI,PI)-1.4; var qr:=.72*(wrapf(to_-float(torc.r)+1.4,-PI,PI)-1.4); rola=clampf(rola-clampf((qr-to_)*7.*dt,-5.*dt,5.*dt),-3.2,.6)
	if est>.0: pole=pole.rotated(dn,rola*est)
	om_a=a
	var u0:Vector3=(rest["lowerarm_"+s].origin-rest["upperarm_"+s].origin).normalized(); var f0:Vector3=(hr.origin-rest["lowerarm_"+s].origin).normalized(); var ax0:=u0.cross(f0).normalized(); var F0:=Basis(f0,ax0,f0.cross(ax0)).inverse(); var hq:=Basis(hb*hr.basis.inverse())
	var w:float=giro_c[s]; var h_:=.14; var c0:=custo_b(dn,x,hh,pole,w-h_,hp-a,F0,hq,f0,s); var c1:=custo_b(dn,x,hh,pole,w,hp-a,F0,hq,f0,s); var c2:=custo_b(dn,x,hh,pole,w+h_,hp-a,F0,hq,f0,s)
	var g1:=(c2-c0)/(2.*h_); var g2:=maxf(absf((c2-2.*c1+c0)/(h_*h_)),.6); var lw:=.35 if s=="r" and saque>.02 and arma_n=="revolver" else 1.15; if not visto and s=="r" and saque<.02: lw=lerpf(1.15,.25,smoothstep(.08,.55,-pitch))
	lw*=1.-est
	var pw_:=clampf(g1/g2,-.5,.5)*(1.-exp(-6.*dt)); w=clampf(w-clampf(pw_,-2.4*dt,2.4*dt),-lw,lw); giro_c[s]=w
	pole=pole.rotated(dn,w); var e:=a+dn*x+pole*hh; if visto: var fz_:=fura_braco(e,hp); folga[s]=maxf(maxf(fz_.y,fz_.z),maxf(fz_.w,fz_.x-.004))
	var u1:=(e-a).normalized(); var f1:=(hp-e).normalized(); var ax1:=u1.cross(f1).normalized(); f_ant[s]=f1
	var Fu:=Basis(u1,ax1,u1.cross(ax1))*Basis(u0,ax0,u0.cross(ax0)).inverse(); sb("upperarm_"+s,Transform3D(Fu*rest["upperarm_"+s].basis,a))
	var Fl:=Basis(f1,ax1,f1.cross(ax1))*Basis(f0,ax0,f0.cross(ax0)).inverse()
	var dq:=(Basis(hb*hr.basis.inverse())*Fl.inverse()).get_rotation_quaternion(); var tw:=2.*atan2(Vector3(dq.x,dq.y,dq.z).dot(f1),dq.w); tw=wrapf(tw-torc[s],-PI,PI)+torc[s]; tw=tw if absf(tw)<3.6 else wrapf(tw,-PI,PI); torc[s]=tw # metade da torção do punho vai para o antebraço
	var Fb:=Fl; Fl=Basis(f1,tw*(.12 if ix.has("lowerarm_twist_01_"+s) else .55))*Fl; sb("lowerarm_"+s,Transform3D(Fl*rest["lowerarm_"+s].basis,e)); sb("hand_"+s,Transform3D(hb,hp))
	for z in [["lowerarm_twist_02_",.42],["lowerarm_twist_01_",.78]]:
		var nn:String=z[0]+s; if ix.has(nn): var r0:Transform3D=rest[nn]; sb(nn,Transform3D(Basis(f1,tw*z[1])*Fb*r0.basis,e+Fb*(r0.origin-rest["lowerarm_"+s].origin)))
func agarra(s:String,w:float): # dedos na pegada resolvida para esta arma
	if w<.002 or not pg.has(arma_n): return
	var D:Dictionary=pg[arma_n][s].loc; var ap_:=.010*sin(G.tm*1.15+(1.7 if s=="l" else 0.))
	for b in D:
		var q:Quaternion=D[b]; var i:int=ix[b]
		if s=="r" and gat>.01 and b.begins_with("index") and not b.begins_with("index_03"): q=q*Quaternion((rest[b].basis.inverse()*curl[s]).normalized(),gat*(.42 if b.begins_with("index_02") else .10))
		elif ap_!=0. and b.contains("_02_"): q=q*Quaternion((rest[b].basis.inverse()*curl[s]).normalized(),ap_)
		sk.set_bone_pose_rotation(i,sk.get_bone_pose_rotation(i).slerp(q,w))
func solta(s:String): # mão livre: dedos meio dobrados da pose de descanso do ALS
	var o:=22 if s=="l" else 37
	for i in range(o,o+15): sk.set_bone_pose_rotation(als.ii[i],als.lq("n_pose",0.,i))
func fecha(s:String,k:float,gatilho:float): # gatilho 1: indicador esticado; 0: acompanha os outros
	k+=.035*sin(G.tm*1.15+(1.7 if s=="l" else 0.))+.02*sin(G.tm*2.9) # a mão nunca fica congelada
	for f in ["index","middle","ring","pinky"]:
		var A:Array=[.95,1.25,.8]; var g_:=gatilho if f=="index" else 0.; A=[lerpf(.95*k,lerpf(.24,.40,gat),g_),lerpf(1.25*k,lerpf(.55,1.0,gat),g_),lerpf(.8*k,.4,g_)]
		for j in 3:
			var n:="%s_0%d_%s"%[f,j+1,s]; var r:=sk.get_bone_rest(ix[n]).basis.get_rotation_quaternion(); var eixo:Vector3=(rest[n].basis.inverse()*curl[s]).normalized(); sk.set_bone_pose_rotation(ix[n],r*Quaternion(eixo,A[j]))
	for j in 3:
		var n:="thumb_0%d_%s"%[j+1,s]; var r:=sk.get_bone_rest(ix[n]).basis.get_rotation_quaternion(); var eixo:Vector3=(rest[n].basis.inverse()*(curl[s]*.45-quadro[s].x*(1. if s=="r" else -1.)*.6)).normalized(); sk.set_bone_pose_rotation(ix[n],r*Quaternion(eixo,[.22,.30,.35][j]*k))
func peca(n:String,desl:=Vector3.ZERO,rot:=Vector3.ZERO):
	if pecas.has(n): var b:Transform3D=base[n]; pecas[n].transform=Transform3D(b.basis*Basis.from_euler(rot),b.origin+desl)
