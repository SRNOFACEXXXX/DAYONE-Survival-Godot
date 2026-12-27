class_name Als extends RefCounted
# Locomoção e poses de arma do Advanced Locomotion System V4 (Longmire Locomotion), convertidas por tools/als_npz.py e tools/als_clips.py. Licença do Fab: o arquivo não vai para o GitHub; sem ele o corpo usa os clipes livres.
# A mesma divisão do original: pernas de um lado (velocidade em seis direções), tronco e braços de outro (pose da arma), olhar por cima dos dois.
const NC:=22 # ossos do corpo; os 30 seguintes são dedos
static var BANCO:={}
var ossos:PackedStringArray; var C:={}; var pega:={}; var ii:=PackedInt32Array(); var pai:=PackedInt32Array()
var Q:=PackedFloat32Array(); var P:=Vector3.ZERO; var W:=0. # pose somada das pernas/corpo
var dir:=Vector4(1,0,0,0); var tras_k:=0.; var tras:=0.; var anda_k:=0.; var corre_k:=0.; var agac:=0.; var resp:=0.; var vs:=0.; var trote:=0. # dir: frente, trás, esquerda, direita; trote: parte da corrida de frente, que fica com o clipe antigo
var fzp:=0.; var ov:=0.; var ov_n:=""; var pr:=0.; var mi:=0. # camada de tronco: peso, arma, pronta, mira
static func de(p:String)->Als:
	if not BANCO.has(p):
		var a:Als=null; var arq:="res://w/als_%s.bin"%p
		if FileAccess.file_exists(arq):
			a=Als.new(); var f:=FileAccess.open(arq,FileAccess.READ); var n:=f.get_32(); var h:Dictionary=JSON.parse_string(f.get_buffer(n).get_string_from_utf8()); a.ossos=PackedStringArray(h.ossos); a.pega=h.pega; var no:=a.ossos.size()
			for k in h.clipes: var d:Dictionary=h.clipes[k]; var m:=int(d.n); f.seek(4+n+int(d.o)); d.q=f.get_buffer(m*no*16).to_float32_array(); d.p=f.get_buffer(m*12).to_float32_array(); d.y=f.get_buffer(m*4).to_float32_array(); d.n=m; a.C[k]=d
		if a: alinha(a.C,a.ossos.size())
		BANCO[p]=a
	var b:Als=BANCO[p]; if b==null: return null
	var c:=Als.new(); c.ossos=b.ossos; c.C=b.C; c.pega=b.pega; return c
func no_banco(bc:Clipes): # movimentos de corpo inteiro do ALS entram no mesmo banco dos outros: rolar e levantar
	if bc.C.has("als_rola"): return
	var no:=ossos.size()
	for z in [["als_rola","n_landroll_f"],["als_levanta","clf_getup_front"],["als_levanta_c","clf_getup_back"]]:
		if not C.has(z[1]): continue
		var d:Dictionary=C[z[1]]; var m:int=d.n; var q:=PackedFloat32Array(); var p:=PackedFloat32Array(); var c:=PackedFloat32Array(); var z0:float=d.p[2]; var ant:=0.
		for k in m: q.append_array((d.q as PackedFloat32Array).slice(k*no*4,(k*no+NC)*4)); ant=maxf(ant,d.p[k*3+2]-z0) if z[0]=="als_rola" else 0.; p.append_array([d.p[k*3],d.p[k*3+1],d.p[k*3+2]-ant]); c.append_array([0.,0.,ant])
		bc.C[z[0]]={"q":q,"p":p,"c":c,"n":m,"dur":(m-1)/30.,"laco":false,"nome":z[0],"vel":0.,"fase":0.}
# ---------- ações por cima do andar: pulo, queda, chegada ao chão e subida (Mantle) ----------
var ac_n:=""; var ac_t:=0.; var ac_b:=""; var ac_bt:=0.; var ac_m:=0. # clipe, tempo 0..1; segundo clipe e quanto dele entra
func acao(n:String,t:float,b:="",bt:=0.,m:=0.): ac_n=n; ac_t=t; ac_b=b; ac_bt=bt; ac_m=m
func quadril(n:String,t:float)->Vector3:
	var d:Dictionary=C[n]; var m:int=d.n; var x:=clampf(t,0.,1.)*(m-1); var a:=mini(int(x),maxi(m-2,0)); var p:PackedFloat32Array=d.p; return Vector3(p[a*3],p[a*3+1],p[a*3+2]).lerp(Vector3(p[a*3+3],p[a*3+4],p[a*3+5]),x-a)
func subida(n:String,t:float)->Vector2: # quanto do caminho a subida já fez: frente e altura, 0..1
	var a:=quadril(n,0.); var b:=quadril(n,1.); var p:=quadril(n,t); return Vector2(clampf((p.z-a.z)/(b.z-a.z),0.,1.),clampf((p.y-a.y)/(b.y-a.y),0.,1.))
func poe_acao(sk:Skeleton3D,w:float):
	if w<.003 or ac_n=="": return
	for i in NC:
		var q:=lq(ac_n,ac_t,i)
		if ac_m>.003: q=q.slerp(lq(ac_b,ac_bt,i),ac_m)
		sk.set_bone_pose_rotation(ii[i],q if w>.997 else sk.get_bone_pose_rotation(ii[i]).slerp(q,w))
	var p:=quadril(ac_n,ac_t); if ac_m>.003: p=p.lerp(quadril(ac_b,ac_bt),ac_m)
	if ac_n.contains("mantle"): var a:=quadril(ac_n,0.); p=Vector3(p.x,minf(p.y,a.y),a.z) # quem sobe é o jogador; aqui fica só o agachar do impulso
	sk.set_bone_pose_position(ii[0],sk.get_bone_pose_position(ii[0]).lerp(p,w))
# ---------- girar parado: o clipe anda junto com o ângulo que o corpo virou, então o pé não patina ----------
var vk:=0.; var vk_t:=9. # agachado e virando: sai do joelho no chão e fica sobre os dois pés
var gi_n:=""; var gi_t:=0.; var gi_w:=0.; var gi_a:=0.; var pa_n:=""; var pa_t:=1.; var pa_w:=0.; var movia:=false
func gira(da:float,dt:float,mirando:bool,falta:float): # da: quanto o corpo virou neste quadro; falta: quanto ainda vai virar
	vk_t=0. if absf(da)>.0004 else vk_t+dt; vk=move_toward(vk,1. if vk_t<.45 and anda_k<.25 else 0.,dt*(7. if vk_t<.45 else 2.6))
	var virando:=absf(da)>.0004 and anda_k<.25 and agac<=.12 # agachado quem gira são os pés plantados
	if virando:
		var l:="l" if da>0. else "r"; var x:=("clf_" if agac>.5 else "n_")
		if gi_n=="" or gi_t>=1. or not gi_n.contains("_"+l): gi_n=x+(("rotate_%s90"%l) if mirando else ("turnip_%s%d"%[l,180 if falta>2.2 else 90])); gi_t=0.; gi_a=0.
		var tot:=PI if gi_n.ends_with("180") else PI*.5; gi_a+=absf(da); var u:=clampf(gi_a/tot,0.,1.); gi_t=maxf(gi_t,inv_yaw(gi_n,u))
		if u>=1.: gi_a=0.; gi_t=1. if not mirando else 1.
	elif gi_n!="": gi_t+=dt*(1.6 if mirando else 1.1)/float(C[gi_n].dur)*1.6 # parou de virar: termina o passo
	gi_w=move_toward(gi_w,1. if gi_n!="" and gi_t<1. and anda_k<.4 and agac<=.12 else 0.,dt*(8. if gi_t<1. else 4.)) # o clipe só sai de cena depois que o peso dele chega a zero: sair antes dava um tranco nas pernas
	if gi_w<=0. and (gi_t>=1. or agac>.12): gi_n=""
func inv_yaw(n:String,u:float)->float: # em que ponto do clipe a raiz já virou a fração u
	var y:PackedFloat32Array=C[n].y; var m:=y.size(); var tot:=absf(y[m-1]-y[0])
	if tot<.5: return u # alguns clipes de girar não trazem a raiz virando
	for k in range(1,m): if absf(y[k]-y[0])>=u*tot: var a:=absf(y[k-1]-y[0]); return (k-1+(u*tot-a)/maxf(absf(y[k]-y[0])-a,.0001))/(m-1)
	return 1.
func liga(sk:Skeleton3D):
	ii.resize(0); for o in ossos: ii.append(sk.find_bone(o))
	Q.resize(ossos.size()*4)
func zera(): Q.fill(0.); P=Vector3.ZERO; W=0.
func soma(n:String,t:float,w:float,ate:=NC): # acrescenta um clipe à pose, com peso; t em 0..1
	if w<.002: return
	var d:Dictionary=C[n]; var m:int=d.n; var x:=clampf(t,0.,1.)*(m-1); var a:=mini(int(x),maxi(m-2,0)); var b:=mini(a+1,m-1); var f:=x-a; var q:PackedFloat32Array=d.q; var no:=ossos.size(); var u:=a*no*4; var v:=b*no*4; var w0:=w*(1.-f); var w1:=w*f
	for i in ate*4: Q[i]+=q[u+i]*w0+q[v+i]*w1
	var p:PackedFloat32Array=d.p; P+=Vector3(p[a*3],p[a*3+1],p[a*3+2])*w0+Vector3(p[b*3],p[b*3+1],p[b*3+2])*w1; W+=w
static func alinha(C_:Dictionary,no:int): # todos os clipes com o mesmo sinal de quaternião: a soma direta vira mistura
	if C_.is_empty() or C_.values()[0].has("ok"): return
	var r:PackedFloat32Array=C_["n_pose"].q
	for k in C_:
		var q:PackedFloat32Array=C_[k].q
		for i in q.size()/4:
			var j:=(i%no)*4; var o:=i*4
			if q[o]*r[j]+q[o+1]*r[j+1]+q[o+2]*r[j+2]+q[o+3]*r[j+3]<0.: q[o]=-q[o]; q[o+1]=-q[o+1]; q[o+2]=-q[o+2]; q[o+3]=-q[o+3]
		C_[k].q=q; C_[k]["ok"]=true
func q_de(i:int)->Quaternion: return Quaternion(Q[i*4],Q[i*4+1],Q[i*4+2],Q[i*4+3]).normalized()
func lq(n:String,t:float,i:int)->Quaternion: # rotação local de um osso num clipe
	var d:Dictionary=C[n]; var m:int=d.n; var x:=clampf(t,0.,1.)*(m-1); var a:=mini(int(x),maxi(m-2,0)); var b:=mini(a+1,m-1); var q:PackedFloat32Array=d.q; var no:=ossos.size(); var u:=(a*no+i)*4; var v:=(b*no+i)*4
	return Quaternion(q[u],q[u+1],q[u+2],q[u+3]).slerp(Quaternion(q[v],q[v+1],q[v+2],q[v+3]),x-a).normalized()
func fr(n:String,t:float)->float: return fposmod(t+float(C[n].fase),1.)
func pesos(vb:Vector3,ag:float,parado:bool,dt:float): # decide a mistura do quadro
	var v:=Vector2(vb.x,vb.z).length(); vs=lerpf(vs,v,1.-exp(-14.*dt)); agac=ag
	if v>.15:
		var x:=vb.x; var z:=-vb.z; var s:=maxf(absf(x)+absf(z),.001); var al:=Vector4(maxf(z,0.),maxf(-z,0.),maxf(-x,0.),maxf(x,0.))/s; dir=dir.lerp(al,1.-exp(-11.*dt)); dir/=maxf(dir.x+dir.y+dir.z+dir.w,.001)
		if z>.12*v: tras=0.
		elif z<-.12*v: tras=1.
	tras_k=move_toward(tras_k,tras,dt*4.5); anda_k=lerpf(anda_k,smoothstep(.10,.55,v),1.-exp(-10.*dt)); corre_k=smoothstep(1.95,2.85,vs)*(1.-ag); disp=smoothstep(3.7,5.1,vs)*smoothstep(.5,.9,dir.x)*(1.-ag); trote=0.; if v>.6: movia=true
	elif v<.2 and movia: movia=false; pa_n="" if ag>.4 else ("n_stop_l_down" if fposmod(fzp+.25,1.)<.5 else "n_stop_r_down"); pa_t=.06; pa_w=1.
	if pa_n!="": pa_t+=dt/2.3333; pa_w=minf(1.-smoothstep(.30,.50,pa_t),pa_w-dt*7. if v>.35 or ag>.2 else 1.); if pa_w<=0.: pa_n=""
	if pa_n=="": pa_w=0. # sem isto o peso ficava preso em 1 depois de parar agachado, e os pés nunca mais eram plantados
	resp=fposmod(resp+dt/5.4,1.)
func ciclo()->float: # metros por volta completa do passo, na mistura atual
	var f:=lerpf(lerpf(1.695,lerpf(2.75,3.55,disp),corre_k),1.62,agac); var j:=sqrt((dir.x-dir.y)*(dir.x-dir.y)+(dir.z-dir.w)*(dir.z-dir.w)); return maxf(f*maxf(j,.45),.3)
func passada()->float: # passo mais curto quando anda devagar, em vez de câmera lenta
	var vn:=lerpf(lerpf(1.5,lerpf(3.1,5.1,disp),corre_k),1.43,agac); return clampf(pow(vs/vn,.62),.35,1.)
var fz_:=0.; var disp:=0. # disp: disparada
func corpo_(fz:float): # soma pernas e corpo, tudo do ALS
	fz_=fz; zera(); var a:=anda_k; var q:=1.-a; var s:=passada(); var g:=corre_k; var pe:=1.-agac
	if q>.002: # parado, respirando
		var m:=mi*ov; var g_:=gi_w*(1.-agac) if gi_n!="" else 0.; var p_:=pa_w*(1.-g_)*pe*(1.-m) if pa_n!="" else 0.
		if g_>.002: soma(gi_n,gi_t,q*g_); q*=1.-g_
		if p_>.002: soma(pa_n,pa_t,q*p_); q*=1.-p_
		soma("n_secondarymotion",resp,q*pe*(1.-m)); soma("clf_pose",0.,q*agac*(1.-vk)); soma("clf_walkpose",0.,q*agac*vk); if m>.002: soma("props_pistol_1h_poses" if ov_n=="revolver" else "props_m4a1_poses",4./9. if ov_n=="revolver" else 4./12.,q*pe*m)
	if a<.002: return
	var F:=dir.x; var B:=dir.y; var L:=dir.z; var R:=dir.w; var t:=tras_k; var w:=a*pe*(1.-g); var r:=a*pe*g; var c:=a*agac
	if w>.002: # andar: seis direções + pose de passo curto
		var k:=w*s; soma("n_walk_f",fr("n_walk_f",fz),k*F); soma("n_walk_b",fr("n_walk_b",fz),k*B); soma("n_walk_lf",fr("n_walk_lf",fz),k*L*(1.-t)); soma("n_walk_lb",fr("n_walk_lb",fz),k*L*t); soma("n_walk_rf",fr("n_walk_rf",fz),k*R*(1.-t)); soma("n_walk_rb",fr("n_walk_rb",fz),k*R*t); soma("n_secondarymotion",resp,w-k)
	if r>.002: # correr em seis direções; de frente, trote e disparada
		var o:=maxf(B+L+R,.001); var ff:=r*F; var k:=r-ff; soma("n_run_f",fr("n_run_f",fz),ff*(1.-disp)); soma("n_sprint_f",fr("n_sprint_f",fz),ff*disp); soma("n_run_b",fr("n_run_b",fz),k*B/o); soma("n_run_lf",fr("n_run_lf",fz),k*L/o*(1.-t)); soma("n_run_lb",fr("n_run_lb",fz),k*L/o*t); soma("n_run_rf",fr("n_run_rf",fz),k*R/o*(1.-t)); soma("n_run_rb",fr("n_run_rb",fz),k*R/o*t)
	if c>.002:
		var k:=c*s; soma("clf_walk_f",fr("clf_walk_f",fz),k*F); soma("clf_walk_b",fr("clf_walk_b",fz),k*B); soma("clf_walk_l",fr("clf_walk_l",fz),k*L); soma("clf_walk_r",fr("clf_walk_r",fz),k*R); soma("clf_walkpose",0.,c-k)
# ---------- tronco e braços: pose da arma por cima do andar ----------
const TR:=[1,2,3,4,5] # coluna, pescoço, cabeça
const BE:=[6,7,8,9]; const BD:=[14,15,16,17] # clavícula, braço, antebraço, mão
func arma_l(i:int,curta:bool,pit:float)->Quaternion: # rotação local do osso i na pose da arma: calma -> pronta -> mira, em pé e agachado
	var s:=clampf(.5-pit/PI,0.,1.); var a:Quaternion; var b:Quaternion
	if curta:
		var P_:="props_pistol_1h_poses"; a=lq(P_,0.,i).slerp(lq(P_,2./9.,i),maxf(pr,corre_k*anda_k)); if mi>.001: a=a.slerp(lq("props_pistol_1h_aim_sweep",s,i),mi)
		if agac>.01: b=lq(P_,6./9.,i).slerp(lq(P_,7./9.,i),pr); if mi>.001: b=b.slerp(lq("props_pistol_1h_aim_sweep_crouched",s,i),mi)
	else:
		var P_:="props_m4a1_poses"; a=lq(P_,0.,i).slerp(lq(P_,2./12.,i),pr); var co:=corre_k*anda_k*(1.-mi)*(1.-agac)
		if co>.002 and i>5: a=a.slerp(lq("props_m4a1_run_f_arms",fr("n_run_f",fz_),i).slerp(lq("props_m4a1_sprint_f_arms",fr("n_sprint_f",fz_),i),disp),co) # correndo, os braços são os da corrida com fuzil do ALS
		if mi>.001: a=a.slerp(lq("props_m4a1_aim_sweep",s,i),mi)
		if agac>.01: b=lq(P_,6./12.,i).slerp(lq(P_,7./12.,i).slerp(lq(P_,8./12.,i),.4),pr); if mi>.001: b=b.slerp(lq("props_m4a1_aim_sweep_crouched",s,i),mi)
	return a if agac<=.01 else a.slerp(b,agac)
func tronco(sk:Skeleton3D,curta:bool,pit:float,k:float,solto:float): # k: peso da pose; solto: quanto do balanço do andar passa para o tronco
	if k<.004: return
	var gc:=sk.get_bone_pose_rotation(ii[0]); var go:=arma_l(0,curta,pit); var gr:=lq("n_pose",0.,0); var gp:=gc
	for i in TR:
		var l:=sk.get_bone_pose_rotation(ii[i]); gc=gc*l; go=go*arma_l(i,curta,pit); gr=gr*lq("n_pose",0.,i)
		var dl:=(gc*gr.inverse()).normalized(); var g:=(Quaternion.IDENTITY.slerp(dl,solto*(1. if i<4 else .35))*go).normalized(); g=gc.slerp(g,k); sk.set_bone_pose_rotation(ii[i],(gp.inverse()*g).normalized()); gp=g
	var kd:=k if not curta else k*maxf(lerpf(1.,lerpf(.72,.55,corre_k),anda_k),mi); var ke:=k if not curta else k*mi*(1.-anda_k*.6) # arma curta fica na mão direita; o braço esquerdo balança livre
	for i in BD: sk.set_bone_pose_rotation(ii[i],sk.get_bone_pose_rotation(ii[i]).slerp(arma_l(i,curta,pit),kd))
	if ke>.003: for i in BE: sk.set_bone_pose_rotation(ii[i],sk.get_bone_pose_rotation(ii[i]).slerp(arma_l(i,curta,pit),ke))
func global_(n:String,t:float,L:Array)->Quaternion: # rotação de um osso no espaço do esqueleto, seguindo a corrente L
	var q:=Quaternion.IDENTITY
	for i in L: q=q*lq(n,t,i)
	return q.normalized()
var punho:={} # como a arma fica presa à mão direita em cada família
func prende(curta:bool)->Basis:
	if not punho.has(curta): punho[curta]=Basis(global_("props_pistol_1h_poses" if curta else "props_m4a1_poses",4./9. if curta else 4./12.,[0,1,2,3]+BD).inverse())*Basis(Vector3(-1,0,0),Vector3(0,1,0),Vector3(0,0,-1))
	return punho[curta]
