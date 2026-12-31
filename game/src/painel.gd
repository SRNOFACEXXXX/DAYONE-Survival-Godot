class_name Painel extends RefCounted
# Painel de abas do jogo: opções gráficas, luz e controles (F2) e administrador (F1). Tudo muda na hora, com o jogo atrás.
# linha: [tipo, chave, nome, explicação, ...]  tipos: s barra(min,max,formato,passo) t liga/desliga o lista(nomes) c botão curto h título b botão de linha
var h:HUD; var aba:=0; var qual:="opc"; var L:=[]; var R:=[]; var sel:=-1; var hov:={}; var pega:=-1; var ult:={"opc":0,"adm":0,"cria":0}; var qtd:=1
const X0:=72.; const BX:=400.; const BW:=230.; const LG:=690.
const AB:={"opc":["Gráficos","Luz e clima","Controles e som"],"adm":["Armas","Voo e mapa","Personagem"],"cria":["Itens","Objetos","Monstros"]}
func _init(o:HUD): h=o
func monta(q:String): qual=q; aba=ult[q]; sel=-1; pega=-1; linhas()
func linhas():
	L=[]; hov={}; ult[qual]=aba
	if qual=="opc":
		match aba:
			0: L=[["h","","Qualidade"]]+["Baixa","Média","Alta","Ultra"].map(func(n): var i:int=["Baixa","Média","Alta","Ultra"].find(n); return ["c","q:%d"%i,n,["Para sobrar desempenho","Equilíbrio","Recomendada para este PC","Tudo no máximo, para quem prefere imagem a velocidade"][i]])+[
				["s","escala","Resolução interna","Nitidez geral. É o que mais pesa na placa",.5,1.,"%",.05],["t","auto","Resolução automática","Baixa a resolução e a distância das árvores sozinha para segurar 60 FPS"],
				["o","aa","Antisserrilhado","FXAA é leve; MSAA alisa melhor as bordas e pesa mais",["desligado","FXAA","MSAA 2x","MSAA 2x + FXAA","MSAA 4x + FXAA"]],["s","nit","Nitidez extra","Realça o detalhe depois do antisserrilhado",0.,1.,"%",.05],
				["s","arvores","Árvores completas até","Além dessa distância a árvore vira imagem",15.,60.,"m",5.],["s","capim","Capim até","Distância do capim em volta de você",0.,45.,"m",5.],["s","capd","Densidade do capim","Quanto capim nasce",.2,1.6,"%",.1],
				["s","dist","Distância dos objetos","Até onde cercas, carros e casas aparecem",.5,1.6,"%",.1],["s","det","Detalhe dos modelos","Distância em que o modelo completo troca pelo leve",.5,2.,"%",.1],["o","pdet","Personagem de perto","Automático usa a versão ajustada pela distância, com a mesma aparência. Completo desenha os 6 milhões de triângulos do estúdio e derruba o FPS",["automático","completo"]],["s","part","Partículas","Poeira, folhas ao vento, insetos, fumaça, cinza e bruma. Zero desliga",0.,1.6,"%",.1],["s","fov","Campo de visão","Abertura da câmera",60.,100.,"°",1.],
				["o","fps","Limite de FPS","",["livre","30","60","75","120","144"]],["t","vsync","Sincronia vertical","Evita a imagem rasgada"],["t","tela","Tela cheia",""],["t","mfps","Mostrar FPS no jogo",""]]
			1: L=[["h","","Tipo de luz"]]; for i in Luz.L.size(): L.append(["c","l:%d"%i,Luz.L[i].n,Luz.L[i].d])
			2: L=[["h","","Controles e som"],["s","sens","Sensibilidade do mouse","",.05,.8,"%",.05],["s","vol","Volume geral","",0.,1.,"%",.05],["s","vamb","Ambiente","Vento, pássaros, grilos e chuva",0.,1.,"%",.05],["s","vpas","Passos e respiração","",0.,1.,"%",.05],["s","varm","Armas e impactos","",0.,1.,"%",.05],["h","","Teclas"]]+[["W A S D","andar"],["Shift","correr"],["Ctrl ou C","agachar"],["Z","deitar e rastejar"],["Espaço","pular, passar por cima"],["1 2 3","Mosin, AK, revólver"],["R","recarregar"],["H","guardar arma"],["F","lanterna"],["V","terceira pessoa"],["B","trocar equipamento"],["M","mapa"],["F1","administrador"],["F2","opções"],["F3","voo livre"],["F4","congelar tudo"],["F5","criar"]].map(func(k): return ["i","",k[0],k[1]])
		if aba==1: L+=[["s","hora","Hora do dia","Vale para o Relógio do jogo; mexer aqui volta para ele",0.,23.9,"h",.5],["t","hora_para","Parar o relógio","A hora fica onde está"],["s","nevoa","Névoa","Multiplica a névoa da luz escolhida",0.,3.,"%",.1],["s","vento","Vento nas plantas","",0.,3.,"%",.1],["s","bri","Brilho","",.5,1.6,"%",.05],["s","cont","Contraste","",.7,1.4,"%",.05],["s","sat","Saturação","Zero é preto e branco",0.,1.6,"%",.05],["s","temp","Temperatura","Para a esquerda frio, para a direita quente",-1.,1.,"±",.1],["s","vin","Bordas escuras","",0.,.8,"%",.05],["s","grao","Grão de filme","",0.,1.,"%",.1],["b","zera","Voltar os ajustes de imagem ao normal","Mantém o tipo de luz escolhido"]]
	elif qual=="cria":
		match aba:
			0:
				L=[["t","mochila","Direto na mochila","Desligado, a peça cai no chão, no ponto do centro da tela; E pega"],["h","","Armas"]]; for n in Player.ORDEM: L.append(["c","ca:"+n,Player.GUN[n].nome,"Vem carregada e com munição de reserva"])
				L.append(["h","","Quantidade de cada clique"]); for n in [1,5,30]: L.append(["c","cn:%d"%n,str(n),""])
				for g in [["Munição",["m762r","m762","m357"]],["Comida e remédio",["lata","racao","agua","faixa","kit","pano","comprimido"]],["Ferramentas",["lanterna","faca","machadinha","corda","fita","isqueiro","fosforo","bussola"]],["Peças",["gasolina","bateria","ferram"]]]: L.append(["h","",g[0]]); for k in g[1]: L.append(["c","ci:"+k,{"m762r":"Mosin 7,62×54","m762":"AK 7,62×39","m357":"Revólver .357","ferram":"Velas e chaves"}.get(k,G.ITEMS[k][0]),G.ITEMS[k][0]+": "+G.ITEMS[k][3]])
			1:
				L=[["c","cx:apaga","Apagar o último","Tira a última peça criada"],["c","cx:zera","Apagar tudo","Tira tudo que foi criado por este menu"]]
				for g in Cria.O: L.append(["h","",g]); for o in Cria.O[g]: L.append(["c","co:%s:%s"%o,o[1],"Aparece no ponto do centro da tela, de frente para você"])
			2:
				L=[["h","","Horda"],["b","cm:horda","Soltar uma horda de 15 monstros","O portão mais perto de você abre e os 15 vêm atrás de você, de dia ou de noite"],["h","","Monstro no ponto do centro da tela"],["c","cm:t0","3 metros","Já nasce sabendo onde você está"],["c","cm:t1","5 metros",""],["c","cm:t2","7,5 metros",""],["c","cm:3","3 misturados",""],["c","cm:6","6 misturados",""],["b","cm:limpa","Tirar todos os monstros","Vivos e mortos, e cancela a horda"],["h","","Animais"]]
				for k in [["cervo","Corço"],["raposa","Raposa"],["coelho","Coelho"],["corvo","Corvo"],["gaviao","Gavião"]]: L.append(["c","cf:"+k[0],k[1],"Foge se você chegar perto"])
				L+=[["h","","Cena"],["s","dia","Noite do ciclo","De 1 a 30: cada noite os monstros têm 3% a mais de vida",1.,30.,"",1.],["c","ch:22","Noite","Os portões abrem sozinhos"],["c","ch:11","Dia",""],["t","vida","Não morrer",""],["t","mun","Munição de reserva sem fim",""]]
		L=[["h","","Jogar com (troca e volta ao jogo)"],["c","g:sobrevivente","Mulher","Troca na hora, com a mesma arma na mão"],["c","g:homem","Homem","Troca na hora, com a mesma arma na mão"]]+([["h","","Criados"]] if aba==1 else [])+L # nas três abas do F5
	else:
		match aba:
			0: L=[["h","","Pegar arma (vem carregada e já na mão)"]]; for n in Player.ORDEM: L.append(["c","w:"+n,Player.GUN[n].nome,"Tecla %d"%(Player.ORDEM.find(n)+1)])
			1: L=[["t","voo","Voo livre","F3 liga e desliga em qualquer momento. Ao desligar, o personagem fica no chão embaixo da câmera"],["s","vel","Velocidade do voo","Shift multiplica por quatro; a roda do mouse também muda",2.,120.,"m/s",5.],["h","","Ir para"]]; for i in h.m.w.W.places.size(): L.append(["c","p:%d"%i,h.m.w.W.places[i][0],"Voando, leva a câmera; a pé, leva o personagem"])
			2: L=[["h","","Vida"],["t","vida","Não morrer","Sem dano, fome ou sede"],["t","folego","Fôlego sem fim","Corre sem cansar"],["t","monstros","Monstros à noite","Entram pelos portões quando escurece"],["b","cura","Curar tudo","Vida, fome, sede e fôlego cheios"],["h","","Itens (cada clique dá um)"]]; for k in ["faixa","kit","lata","racao","agua"]: L.append(["c","i:"+k,G.ITEMS[k][0],G.ITEMS[k][3]])
		if aba==0: L+=[["c","enche","Munição cheia","Enche a arma e a reserva de todas"],["c","guarda","Guardar arma","Mãos livres (H)"],["t","mun","Munição de reserva sem fim","Ainda precisa recarregar, para testar a recarga"],["t","vida","Não morrer",""]]
func alvo(k:String)->Dictionary: return G.adm if G.adm.has(k) else G.cfg
func val(k:String): 
	if k=="hora": return h.m.hour
	if k=="dia": return h.m.dia
	if k=="voo": return G.player!=null and G.player.voo
	return alvo(k)[k]
func poe(l:Array,v:float):
	var k:String=l[1]; var p:float=l[7]; v=clampf(snappedf(v,p) if p<5. or k!="vel" else roundf(v),l[4],l[5]); if is_equal_approx(v,float(val(k))): return
	if k=="hora": h.m.hour=v; G.cfg.luz=0; return
	if k=="dia": h.m.dia=int(v); return
	alvo(k)[k]=v; mudou(k)
func mudou(k:String):
	if G.QUAL[0].has(k): G.cfg.qual=-1
	G.aplica(k)
func ligado(k:String)->bool: # botão curto que está valendo
	if k.begins_with("q:"): return int(G.cfg.qual)==int(k.substr(2))
	if k.begins_with("l:"): return int(G.cfg.luz)==int(k.substr(2))
	if k.begins_with("g:"): return String(G.cfg.pers)==k.substr(2)
	if k.begins_with("cn:"): return qtd==int(k.substr(3))
	if k.begins_with("w:"): return G.player!=null and (G.player.quer if G.player.quer!="" else G.player.cur)==k.substr(2)
	return false
func aciona(i:int,dir:=1):
	var l:Array=L[i]; var k:String=l[1]; var p:Player=G.player; if l[0] in ["h","i","s"]: return
	h.blip("ui_click")
	match l[0]:
		"t":
			if k=="voo": p.voa_liga(not p.voo)
			else: alvo(k)[k]=not alvo(k)[k]; mudou(k)
		"o": G.cfg[k]=posmod(int(G.cfg[k])+dir,l[4].size()); mudou(k)
		"b","c":
			var a:=k.split(":")
			match a[0]:
				"q": G.qualidade(int(a[1]))
				"l": G.cfg.luz=int(a[1])
				"g": # fecha o menu para a troca aparecer na hora (com o jogo parado o corpo novo ficava sem pose)
					G.cfg.pers=a[1]; h.fecha(); if h.mode=="gelo": h.open("jogo")
					mudou("pers"); h.toast(Corpo.PERS[a[1]].nome)
				"zera": for q in ["nevoa","vento","bri","cont","sat","temp","vin","grao"]: G.cfg[q]=G.CFG0[q]
				"w": pousa(); p.ganha(a[1])
				"enche": for n in Player.ORDEM: p.guns[n]=Player.GUN[n].mag; p.inv[Player.GUN[n].ammo]=maxi(p.inv.get(Player.GUN[n].ammo,0),120)
				"guarda": p.quer=""; p.equip("")
				"cn": qtd=int(a[1])
				"ca": G.cria.arma(a[1])
				"ci": G.cria.item(a[1],qtd)
				"co": G.cria.objeto(a[1],a[2])
				"cx": G.cria.call(a[1]); h.toast("Apagado")
				"cf": G.cria.bicho(a[1])
				"ch": h.m.hour=float(a[1]); G.cfg.luz=0; G.world.muro.forca=-1.; h.toast("Noite" if a[1]=="22" else "Dia")
				"cm":
					if a[1]=="horda": h.fecha(); if h.mode=="gelo": h.open("jogo")
					if a[1]=="horda": G.bando.horda(15)
					elif a[1][0]=="t": G.cria.monstro(1,int(a[1].substr(1)))
					elif a[1]=="limpa": G.bando.limpa(); h.toast("Sem monstros")
					else: G.cria.monstro(int(a[1]))
				"p": h.m.vai(int(a[1]))
				"i": p.add(a[1],1); h.toast(G.ITEMS[a[1]][0]+" ×%d"%p.inv[a[1]])
				"cura": p.hp=100.; p.food=100.; p.agua=100.; p.folego=100.; p.bleed=0.
func pousa(): if G.player.voo: G.player.voa_liga(false)
func troca(a:int): aba=posmod(a,AB[qual].size()); sel=-1; pega=-1; linhas(); h.blip("ui_hover")
func arrasta(x:float): var l:Array=L[pega]; poe(l,lerpf(l[4],l[5],clampf((x-X0-BX)/BW,0.,1.)))
func entrada(e:InputEvent):
	if e is InputEventMouseMotion:
		if pega>=0: arrasta(e.position.x); return
		var n:=-1; for i in R.size(): if R[i].has_point(e.position) and not L[i][0] in ["h","i"]: n=i
		if n!=sel and n>=0: h.blip("ui_hover")
		if n>=0: sel=n
	elif e is InputEventMouseButton and e.button_index==1:
		if not e.pressed: pega=-1; return
		for i in 3: if raba(i).has_point(e.position) and i!=aba: troca(i); return
		if Rect2(X0+LG-130,40,150,50).has_point(e.position): h.fecha(); return
		for i in R.size(): if R[i].has_point(e.position) and not L[i][0] in ["h","i"]:
			sel=i
			if L[i][0]=="s": pega=i; arrasta(e.position.x)
			else: aciona(i)
			return
	elif e is InputEventKey and e.pressed:
		var k:int=e.physical_keycode; h.get_viewport().set_input_as_handled()
		match k:
			KEY_ESCAPE: if not e.echo: h.fecha()
			KEY_TAB,KEY_E: if not e.echo: troca(aba+1)
			KEY_Q: if not e.echo: troca(aba-1)
			KEY_UP,KEY_W: anda(-1)
			KEY_DOWN,KEY_S: anda(1)
			KEY_ENTER,KEY_KP_ENTER,KEY_SPACE: if sel>=0 and not e.echo: aciona(sel)
			KEY_LEFT,KEY_RIGHT,KEY_A,KEY_D:
				var d:=1 if k in [KEY_RIGHT,KEY_D] else -1
				if sel<0: return
				if L[sel][0]=="s": poe(L[sel],float(val(L[sel][1]))+d*float(L[sel][7]))
				elif L[sel][0]=="c": anda(d)
				else: aciona(sel,d)
			KEY_1,KEY_2,KEY_3: if qual=="adm" and not e.echo: pousa(); G.player.ganha(Player.ORDEM[k-KEY_1])
func anda(d:int):
	for i in L.size():
		sel=posmod(sel+d,L.size()) if sel>=0 or d>0 else L.size()-1
		if not L[sel][0] in ["h","i"]: return
func raba(i:int)->Rect2: return Rect2(X0+i*190,112,180,38)
func texto(l:Array)->String:
	var v:float=val(l[1])
	match l[6]:
		"%": return "%d%%"%roundi(v*100.)
		"h": return "%02d:%02d"%[int(v),int(fmod(v,1.)*60.)]
		"±": return "%+d"%roundi(v*100.) if absf(v)>.004 else "0"
		"m": return "%d m"%roundi(v)
	return "%d%s"%[roundi(v),l[6] if l[6]=="°" else " "+str(l[6])]
func medidor(p:Vector2):
	var f:=Engine.get_frames_per_second(); h.draw_rect(Rect2(p.x-232,p.y-21,242,30),Color(.015,.018,.02,.6)); h.tx(h.f2,p-Vector2(300,0),"%d FPS   placa %.1f ms   %d%%"%[f,G.rgpu,roundi(G.res*100.)],18,HUD.INK if f>=57 else HUD.AMB,HORIZONTAL_ALIGNMENT_RIGHT,300)
func desenha(W:float,H:float):
	var I:=HUD.INK; var D:=HUD.DIM; h.draw_rect(Rect2(0,0,X0+LG+30,H),Color(.015,.018,.02,.80)); h.shade(X0+LG+30,X0+LG+170,.80,0.)
	h.tx(h.f3,Vector2(X0,84),{"opc":"Opções","adm":"Administrador","cria":"Criar"}[qual],52,I); h.tx(h.f1,Vector2(X0+LG-190,76),"Fechar  Esc",20,D,HORIZONTAL_ALIGNMENT_RIGHT,190); medidor(Vector2(W-40,34))
	for i in 3:
		var r:=raba(i); h.tx(h.f2,Vector2(r.position.x,r.position.y+26),AB[qual][i],23,I if i==aba else D)
		if i==aba: h.draw_rect(Rect2(r.position.x,r.end.y-2,h.f2.get_string_size(AB[qual][i],0,-1,23).x,2),I)
	h.draw_rect(Rect2(X0,151,LG,1),Color(1,1,1,.12)); R=[]; var y:=166.; var cx:=0; var ic:=0; var q:=4 if (qual=="opc" and aba==0) or (qual=="cria" and aba==1) else 3; var cw:=(LG-(q-1)*8.)/q
	for i in L.size():
		var l:Array=L[i]; var s:=i==sel; var c:=I if s else Color(I,.78)
		if l[0]=="c":
			var r:=Rect2(X0+cx*(cw+8.),y,cw,38); R.append(r); var on:=ligado(l[1]); h.draw_rect(r,Color(I,.92) if on else Color(1,1,1,.16 if s else .07)); var co:=Color(.05,.06,.06) if on else c
			h.draw_string(h.f2,r.position+Vector2(8,26),l[2],HORIZONTAL_ALIGNMENT_CENTER,cw-16,20,co); cx+=1
			if cx==q or i+1>=L.size() or L[i+1][0]!="c": cx=0; y+=45.; if i+1<L.size() and L[i+1][0]!="c": y+=6.
			continue
		var r:=Rect2(X0-12,y,LG+24,34); R.append(r); if s: h.draw_rect(r,Color(1,1,1,.07))
		match l[0]:
			"h": h.tx(h.f1,Vector2(X0,y+24),l[2],19,D); y+=36.; continue
			"i": # teclas em duas colunas
				h.tx(h.f2,Vector2(X0+ic*350,y+24),l[2],20,c); h.tx(h.f1,Vector2(X0+ic*350+(104 if ic==0 else 96),y+24),l[3],19,D); ic=1-ic
				if ic==0 or i+1>=L.size() or L[i+1][0]!="i": y+=33.; ic=0
				continue
		h.tx(h.f2,Vector2(X0,y+24),l[2],21,c)
		match l[0]:
			"s":
				var v:=clampf(inverse_lerp(l[4],l[5],float(val(l[1]))),0.,1.); var x:=X0+BX; h.draw_rect(Rect2(x,y+16,BW,2),Color(1,1,1,.22)); h.draw_rect(Rect2(x,y+16,BW*v,2),c); h.draw_rect(Rect2(x+BW*v-2,y+8,4,18),c); h.tx(h.f1,Vector2(x+BW,y+24),texto(l),19,c,HORIZONTAL_ALIGNMENT_RIGHT,LG-BX-BW)
			"t":
				var on:bool=val(l[1]); var x:=X0+BX; h.draw_rect(Rect2(x,y+9,34,16),Color(I,.85) if on else Color(1,1,1,.16)); h.draw_rect(Rect2(x+(20 if on else 2),y+11,12,12),Color(.05,.06,.06) if on else Color(I,.6)); h.tx(h.f1,Vector2(x+46,y+24),"ligado" if on else "desligado",19,c)
			"o": h.tx(h.f1,Vector2(X0+BX,y+24),l[4][clampi(int(val(l[1])),0,l[4].size()-1)],20,c); h.pl(Vector2(X0+LG-8,y+17),[-4,-6,3,0,-4,6],c)
		y+=36.
	if sel>=0 and sel<L.size() and str(L[sel][3])!="": h.tx(h.f1,Vector2(X0,H-26),L[sel][3],19,D)
