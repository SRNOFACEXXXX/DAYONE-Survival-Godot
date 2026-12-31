class_name Bolsa extends RefCounted
# Inventário em quadradinhos: cada recipiente é uma grade; cada peça ocupa largura x altura e pode ser girada.
# p.inv continua sendo a conta por tipo (recarga, uso e salvamento leem dela); casa() acerta a grade com a conta.
const GR:=[["tronco",6,3],["pernas",6,2],["costas",6,6]]
const KG_MAX:=40.
# largura, altura, kg por unidade, quantos empilham, usa, o que faz, giro do modelo na foto (graus)
const D:={
"m762r":[1,1,.022,30,false,"Munição do Mosin. A recarga puxa daqui.",Vector3(-28,32,0)],
"m762":[2,1,.016,60,false,"Munição da AK. A recarga puxa daqui.",Vector3(-28,32,0)],
"m357":[1,1,.015,24,false,"Munição do revólver. A recarga puxa daqui.",Vector3(-28,32,0)],
"lata":[1,1,.45,4,true,"Mata a fome: +38 de comida.",Vector3(-20,30,0)],
"racao":[1,2,.60,2,true,"Refeição completa: +60 de comida, mas dá sede (−6 de água).",Vector3(-20,30,0)],
"agua":[1,2,1.0,1,true,"Mata a sede: +45 de água.",Vector3(-12,20,0)],
"faixa":[1,1,.05,6,true,"Estanca o sangramento e recupera 8 de vida.",Vector3(-35,35,0)],
"pano":[2,1,.05,4,true,"Pano limpo: estanca o sangramento, sem recuperar vida.",Vector3(-35,30,0)],
"comprimido":[1,1,.04,3,true,"Analgésico: recupera 20 de vida. Não estanca sangue.",Vector3(-12,20,0)],
"kit":[2,2,.90,1,true,"Kit completo: estanca o sangue e recupera 60 de vida.",Vector3(-12,25,0)],
"lanterna":[2,1,.25,1,true,"Acende e apaga a lanterna (o mesmo que a tecla F).",Vector3(-20,20,0)],
"faca":[2,1,.30,1,false,"Faca de sobrevivência. Vai servir na criação e no combate, que ainda não existem.",Vector3(0,0,0)],
"machadinha":[2,3,1.5,1,false,"Machadinha. Vai servir para cortar lenha e na criação, que ainda não existem.",Vector3(0,0,0)],
"corda":[2,1,.80,1,false,"Corda de juta. Vai servir na criação.",Vector3(-40,20,0)],
"fita":[1,1,.20,2,false,"Fita adesiva. Vai servir para consertar e na criação.",Vector3(-35,30,0)],
"isqueiro":[1,1,.06,1,false,"Isqueiro. Vai servir para acender fogueira.",Vector3(-10,25,0)],
"fosforo":[1,1,.02,2,false,"Caixa de fósforos. Vai servir para acender fogueira.",Vector3(-25,25,0)],
"bussola":[1,1,.10,1,false,"Bússola. A faixa de direção aparece embaixo desta tela.",Vector3(-60,20,0)],
"gasolina":[2,3,4.0,1,false,"Galão cheio. Vai servir para veículos e gerador.",Vector3(-12,25,0)],
"bateria":[2,2,3.5,1,false,"Bateria pesada, para veículos e gerador.",Vector3(-18,30,0)],
"ferram":[2,2,2.0,1,false,"Velas de ignição e chaves, para conserto.",Vector3(-22,30,0)],
"arma:mosin":[6,1,4.0,1,false,"Fuzil de ferrolho com luneta. 5 tiros de 7,62×54.",Vector3(0,90,0)],
"arma:ak":[5,2,3.6,1,false,"Fuzil automático. 30 tiros de 7,62×39.",Vector3(0,90,0)],
"arma:revolver":[2,2,1.2,1,false,"Revólver de seis tiros .357.",Vector3(0,90,0)]}
const CAL:={"m762r":"×54","m762":"×39","m357":".357"}
var L:=[] # peça: {k,n,c,x,y,r}
var atalho:=["lata","agua","faixa","kit","lanterna"] # teclas 4 a 8
static func nome(k:String)->String: return Player.GUN[k.substr(5)].nome if k.begins_with("arma:") else G.ITEMS[k][0]
static func tam(k:String,r:=false)->Vector2i: var d:Array=D[k]; return Vector2i(d[1],d[0]) if r else Vector2i(d[0],d[1])
static func kg(k:String,n:int)->float: return float(D[k][2])*(1 if k.begins_with("arma:") else n)
func livre(c:int,x:int,y:int,t:Vector2i,menos=null)->bool:
	if x<0 or y<0 or x+t.x>GR[c][1] or y+t.y>GR[c][2]: return false
	for p in L:
		if p.c!=c or is_same(p,menos): continue
		var q:=tam(p.k,p.r); if x<p.x+q.x and p.x<x+t.x and y<p.y+q.y and p.y<y+t.y: return false
	return true
func em(c:int,x:int,y:int)->Variant: # peça que ocupa o quadradinho
	for p in L: var q:=tam(p.k,p.r); if p.c==c and x>=p.x and y>=p.y and x<p.x+q.x and y<p.y+q.y: return p
	return null
func vaga(k:String)->Array: # primeiro lugar livre, de pé ou girado
	for r in ([false,true] if D[k][0]!=D[k][1] else [false]):
		var t:=tam(k,r)
		for c in GR.size():
			for y in GR[c][2]:
				for x in GR[c][1]: if livre(c,x,y,t): return [c,x,y,r]
	return []
func poe(k:String,n:int)->int: # completa as pilhas e abre novas; devolve o que não coube
	if not D.has(k): return n
	var m:int=D[k][3]
	for p in L: if p.k==k and n>0: var a:=mini(m-p.n,n); p.n+=a; n-=a
	while n>0:
		var v:=vaga(k); if v.is_empty(): break
		var a:=mini(m,n); L.append({"k":k,"n":a,"c":v[0],"x":v[1],"y":v[2],"r":v[3]}); n-=a
	return n
func tira(k:String,n:int): # gasta primeiro a pilha menor
	var P:=L.filter(func(p): return p.k==k); P.sort_custom(func(a,b): return a.n<b.n)
	for p in P: var a:=mini(p.n,n); p.n-=a; n-=a
	L=L.filter(func(p): return p.n>0)
func soma()->Dictionary:
	var s:={}
	for p in L: s[p.k]=s.get(p.k,0)+p.n
	return s
func casa(inv:Dictionary)->Dictionary: # acerta a grade com a conta; devolve o que não coube
	var s:=soma(); var sobra:={}
	for k in s: if s[k]>inv.get(k,0): tira(k,s[k]-inv.get(k,0))
	for k in inv.keys():
		if inv[k]>s.get(k,0): var r:=poe(k,inv[k]-s.get(k,0)); if r>0: sobra[k]=r; inv[k]-=r
		if inv[k]<=0: inv.erase(k)
	return sobra
func peso(p:Player)->float:
	var s:=0.
	for q in L: s+=kg(q.k,q.n)
	for g in p.guns: s+=float(D["arma:"+g][2])
	return s
func cheio(c:int)->int:
	var s:=0
	for p in L: if p.c==c: s+=int(D[p.k][0])*int(D[p.k][1])
	return s
func le(a:Array): # do arquivo salvo
	L=[]
	for p in a:
		var q:={"k":String(p.k),"n":int(p.n),"c":int(p.c),"x":int(p.x),"y":int(p.y),"r":bool(p.r)}
		if D.has(q.k) and q.c>=0 and q.c<GR.size() and livre(q.c,q.x,q.y,tam(q.k,q.r)): L.append(q)
