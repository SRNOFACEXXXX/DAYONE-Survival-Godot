extends SceneTree
# Sobrevivente inteira -> a/char/sobrevivente_jogo.scn: em cada peça ficam só os pontos que mudam a imagem na distância de jogo.
# Os pontos que ficam são os do próprio modelo (mesma posição, normal, textura e peso); o desvio máximo de cada peça está em ERRO, em metros.
const ERRO:={"su_cabeca":.0010,"su_colo":.0016,"su_olho":.0005,"su_bracoD":.0009,"su_bracoE":.0009,"su_luvaD":.0008,"su_luvaE":.0010,"su_bracadeira":.0012,"su_jaquetaE":.0015,"su_jaquetaD":.0015,"su_joelheiras":.0012,"su_lenco":.0011,"su_faca":.0013,"su_coldre":.0020,"su_alca":.0018,"su_metal":.0006,"su_pano":.0010,"su_cinta":.0035,"su_couro":.0025}
const BASE:=.0025
const LONGE:={"su_cabeca":.0015,"su_olho":.0007,"su_lenco":.0020,"su_joelheiras":.0041,"su_metal":.0017,"su_cinta":.0060,"su_mochila":.0032,"su_rolo":.0061,"su_coldre":.0029}
func _init():
	var pr:int=ProjectSettings.get_setting("x",0); var r:Node=load("res://a/char/sobrevivente.glb").instantiate(); var tv:=0; var tt:=0; var vb:=0; var tb:=0
	for m:MeshInstance3D in r.find_children("*","MeshInstance3D",true,false):
		var n:=String(m.name); if n=="su_cabelo": m.free(); continue # em jogo: su_cabelo_a de perto, su_cabelo_b de longe
		if n.begins_with("su_medida"): continue
		if n.begins_with("su_cabelo_"): m.mesh=limpa(m.mesh); tt+=m.mesh.surface_get_array_index_len(0)/3; continue
		var orig:Mesh=m.mesh; var x:Array=corta(orig,ERRO.get(n,BASE),true); m.mesh=x[0]; tv+=x[1]; tt+=x[2]; var y:Array=corta(orig,LONGE.get(n,.0031),false)
		if y[2]<x[2]*.8: # nível para câmera a mais de 1,5 m: o desvio continua menor que um ponto da tela
			var b:=MeshInstance3D.new(); b.name=n+"__b"; b.mesh=y[0]; b.skin=m.skin; m.add_child(b); b.owner=r; vb+=y[1]; tb+=y[2]
		else: vb+=x[1]; tb+=x[2]; y[2]=0
		if n.begins_with("su_jaqueta"): # manga e tronco em malhas separadas: pelos olhos, olhando para a frente, o tronco nem entra na conta
			for q:MeshInstance3D in [m]+m.get_children():
				var z:=manga(q.mesh); q.mesh=z[0]; var t:=MeshInstance3D.new(); t.name=("su_tronco"+n.right(1))+("__b" if q!=m else ""); t.mesh=z[1]; t.skin=m.skin; q.set_meta("t",t)
			var ta:MeshInstance3D=m.get_meta("t"); m.get_parent().add_child(ta); ta.owner=r; ta.skeleton=m.skeleton; var tb_:MeshInstance3D=m.get_child(0).get_meta("t"); ta.add_child(tb_); tb_.owner=r; m.remove_meta("t"); m.get_child(0).remove_meta("t")
		print("%s perto %dk (%.2f mm)  longe %dk (%.2f mm)"%[n,x[2]/1000,x[3]*1000.,y[2]/1000,y[3]*1000.])
	var ps:=PackedScene.new(); ps.pack(r); print("salvou ",ResourceSaver.save(ps,"res://a/char/sobrevivente_jogo.scn",ResourceSaver.FLAG_COMPRESS)," pontos ",tv," triângulos ",tt," | longe ",vb," ",tb); quit()
func corta(me:Mesh,lim:float,niv:bool)->Array:
	var d:=RenderingServer.mesh_get_surface(me.get_rid(),0); var A:=me.surface_get_arrays(0); var nv:int=d.vertex_count; var W:Array=[]; var ix:PackedInt32Array=A[Mesh.ARRAY_INDEX]; var er:=0.
	for l in d.get("lods",[]):
		var q:=conv(l.index_data,nv)
		if l.edge_length<=lim: ix=q; er=l.edge_length; W.clear()
		else: W.append([l.edge_length,q])
	var mapa:=PackedInt32Array(); mapa.resize(nv); mapa.fill(-1); var ord:=PackedInt32Array(); var ni:=PackedInt32Array(); ni.resize(ix.size())
	for i in ix.size():
		var v:=ix[i]
		if mapa[v]<0: mapa[v]=ord.size(); ord.append(v)
		ni[i]=mapa[v]
	var B:=[]; B.resize(Mesh.ARRAY_MAX); B[Mesh.ARRAY_INDEX]=ni
	for t in Mesh.ARRAY_INDEX:
		if A[t]!=null: B[t]=pega(A[t],ord,A[t].size()/nv)
	var L:={}
	for w in W:
		if niv or w[1].size()<600: break
		var ok:=true; var qi:PackedInt32Array=w[1]
		for i in qi.size():
			qi[i]=mapa[qi[i]]
			if qi[i]<0: ok=false; break
		if ok: L[w[0]]=qi
	var am:=ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,B,[],L); return [am,ord.size(),ni.size()/3,er]
func manga(me:ArrayMesh)->Array: # reparte pelo peso do braço; os pontos da divisa se repetem iguais nas duas, sem fresta
	var A:=me.surface_get_arrays(0); var U:PackedVector2Array=A[Mesh.ARRAY_TEX_UV2]; var I:PackedInt32Array=A[Mesh.ARRAY_INDEX]; var P:=[PackedInt32Array(),PackedInt32Array()]
	for i in range(0,I.size(),3): var k:=0 if maxf(U[I[i]].x,maxf(U[I[i+1]].x,U[I[i+2]].x))>.03 else 1; P[k].append(I[i]); P[k].append(I[i+1]); P[k].append(I[i+2])
	var o:=[]
	for k in 2:
		var mapa:=PackedInt32Array(); mapa.resize(U.size()); mapa.fill(-1); var ord:=PackedInt32Array(); var ni:PackedInt32Array=P[k]
		for i in ni.size():
			var v:=ni[i]
			if mapa[v]<0: mapa[v]=ord.size(); ord.append(v)
			ni[i]=mapa[v]
		var B:=[]; B.resize(Mesh.ARRAY_MAX); B[Mesh.ARRAY_INDEX]=ni
		for t in Mesh.ARRAY_INDEX:
			if A[t]!=null: B[t]=pega(A[t],ord,A[t].size()/U.size())
		var am:=ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,B); o.append(am)
	return o
func limpa(a:Mesh)->ArrayMesh: # sem os níveis automáticos: eles arrancavam fios
	var am:=ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a.surface_get_arrays(0)); return am
func conv(b:PackedByteArray,nv:int)->PackedInt32Array:
	if nv>65536: return b.to_int32_array()
	var o:=PackedInt32Array(); o.resize(b.size()/2); for i in o.size(): o[i]=b.decode_u16(i*2)
	return o
func pega(a,ord:PackedInt32Array,k:int):
	var o=a.duplicate(); o.resize(ord.size()*k); var c:=0
	for v in ord:
		for j in k: o[c]=a[v*k+j]; c+=1
	return o
