class_name Clipes extends RefCounted
# Banco de movimentos convertidos por tools/mov_clips.py. Dois arquivos por personagem: _livre (licença aberta) e _fab (só na versão local).
const ALT:={"sprint":"sprint_l","corre_panico":"sprint_l","porta":"porta_l","morre_tiro":"morre_costas","morre_joelho":"morre_costas","morre_chao":"","sobe_beira":"sobe_1m","parede":"","parede_e":"","rola_f":"rola_l","rola_fe":"rola_l","rola_fd":"rola_l","rola_e":"rola_l","rola_d":"rola_l","rola_t":"rola_l","rola_te":"rola_l","rola_td":"rola_l"} # quem entra no lugar quando o clipe do Fab não está presente
static var BANCO:={}
var ossos:PackedStringArray; var C:={}
static func de(p:String)->Clipes:
	if BANCO.has(p): return BANCO[p]
	var c:=Clipes.new(); BANCO[p]=c
	for lic in ["livre","fab"]:
		var arq:="res://w/mov_%s_%s.bin"%[p,lic]; if not FileAccess.file_exists(arq): continue
		var f:=FileAccess.open(arq,FileAccess.READ); var n:=f.get_32(); var h:Dictionary=JSON.parse_string(f.get_buffer(n).get_string_from_utf8()); c.ossos=PackedStringArray(h.ossos); var no:=c.ossos.size()
		for k in h.clipes:
			var d:Dictionary=h.clipes[k]; var m:=int(d.n); f.seek(4+n+int(d.o)); d.q=f.get_buffer(m*no*16).to_float32_array(); d.p=f.get_buffer(m*12).to_float32_array(); d.c=f.get_buffer(m*12).to_float32_array(); d.n=m; d.nome=k; c.C[k]=d
	return c
func nome(n:String)->String:
	if C.has(n): return n
	var a:String=ALT.get(n,""); return a if C.has(a) else ""
func dur(n:String)->float: return C[n].dur if C.has(n) else 1.
static func v3(a:PackedFloat32Array,i:int)->Vector3: return Vector3(a[i*3],a[i*3+1],a[i*3+2])
func onde(d:Dictionary,t:float)->Vector3: # quadro anterior, seguinte e a fração entre eles
	var m:int=d.n; var x:float=(fposmod(t,d.dur) if d.laco else clampf(t,0.,d.dur))*30.; var i:=mini(int(x),m-2); return Vector3(i,i+1,x-i)
func caminho(n:String,t:float)->Vector3: # deslocamento do clipe até o instante t, com -Z para a frente
	var d:Dictionary=C[n]; var o:=onde(d,t); var v:=v3(d.c,int(o.x)).lerp(v3(d.c,int(o.y)),o.z); return Vector3(-v.x,v.y,-v.z)
func veloc(n:String,t:float)->Vector3: return (caminho(n,t+.04)-caminho(n,t-.04))/.08
