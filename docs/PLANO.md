# DAYONE 2.0 — plano de produção (fonte da verdade; 1 linha por fato)
> Personagem por concept: ver docs/ESCULTOR.md (ferramenta do amigo do dono, 26/12/2026).
## Hardware medido (tests/fill.gd)
i7-3770 · GT 730 (GF108/Fermi, SEM Vulkan → só OpenGL 3.3) · 1600x900. Tela vazia 2,6 ms · PBR completo 6,4 ms · com sombra em tempo real 8,3 ms · orçamento 16,6 ms.
## Decisões
- Engine: Godot 4.7.1 Compatibility (Unity exige login/licença; Unreal não roda; Forward+/Mobile exigem Vulkan).
- Direção: fim de tarde enevoado, litoral brasileiro abandonado. Fotogrametria CC0 (Poly Haven) em vez de low poly.
- Luz: **assada no Blender/Cycles** (R=sol direto, G=céu, B=rebote do sol) + shader próprio de 1 passe. Sem luz dinâmica da engine. Lanterna/clarão = uniforms globais.
- Texturas: 2 amostras por material. `X_a`=albedo+alfa; `X_n`= R rugosidade, G normal.y, B metal, A normal.x.
- Vegetação: cartões renderizados das árvores reais + impostores de 8 vistas; tudo MultiMesh por célula.
- Mundo: `tools/world.py` gera `world.json` (fonte única) → Blender assa → Godot carrega.
## Pipeline
`fetch.py` → `bl_props.py`/`bl_veg.py`/`bl_houses.py` → `world.py` → `bl_bake.py` → Godot `--import` → `tools/shot.sh`
## Economia de tokens
1. Folha de contato (1 imagem) em vez de N prints. 2. Scripts com saída de 1 linha por item. 3. Dados em JSON, nunca lidos inteiros. 4. Medir antes de otimizar. 5. Estado neste arquivo, não na conversa. 6. Processos pesados em lote e em segundo plano.
## Garimpo GitHub (o que foi adotado)
- sunarya-thito/game-3d-modelling-skill (MIT): portões de qualidade (silhueta, contato, bisel, retorno em folha de contato).
- majidmanzarpour/blender-game-skills (MIT): técnica por peça — loft por estações p/ carroceria e casco, torno p/ rodas, extrusão p/ molduras.
- cuppacodes/blender-skill (GPL, só leitura): bisel por camada + Weighted Normal; hierarquia primário>secundário>terciário.
- elithril/blender-kiln (MIT): retarget por giro em espaço de mundo a partir da pose T (igual ao acerto da v1).
- htdt/godogen: menos regras e mais ferramentas; captura automática como verificação. gamedev-skills (Apache): checagem estática do projeto.
- Descartados: Terrain3D (GDExtension, sem ganho em mapa de 768 m), Infinigen (pesado demais para CPU de 4 núcleos).
## Referências do dono (2026-12-23) — ALVO VISUAL
Miscreated / survival em floresta temperada: coníferas altas, árvores de outono amarelas, capim alto com flores, cercas de madeira, posto de gasolina, tendas militares, calçadas quebradas, montanhas nevadas ao fundo, névoa azulada, luz diurna baixa. HUD: ícones discretos no canto. Arma+luva grandes em 1ª pessoa, mira com luneta.
→ palmeiras saíram; entraram abeto (`fir`), tinta de outono por instância, cordilheira de fundo, posto, tendas, cercas, calçadas.
**Portão visual (obrigatório em toda volta):** `tools/shot.sh` captura as 6 câmeras casadas com `docs/refs/` → `python tools/compare.py` põe lado a lado e mede luz/contraste/saturação/detalhe. Nenhuma volta fecha se a distância subir. 1ª e 3ª pessoa (tecla V) são alvo.

## Direção (dono, voz, 23/12/2026)
- Linha Bohemia / Arma Reforger / Squad: realismo, imersão, simulação militar. Câmera com leve balanço, personagem lento, tiro recebido é punitivo, arma com peso, som de disparo pesado.
- PROIBIDO usar assets do projeto antigo (armas, braços, personagens, animações, sons) e assets genéricos "que toda IA acha".
- Identidade própria: litoral de serra brasileiro. Fuzil de batalha 7,62 e revólver .38 modelados aqui; personagem e infectados a partir de malha humana CC0 com roupa e equipamento modelados aqui; mocap público; sons de gravações CC0 reais misturadas aqui.
- Personagem principal MODULAR: corpo + slots (cabeça/cabelo, camiseta, calça, calçado, luvas, jaqueta, colete, mochila, máscara, chapéu), todos no mesmo esqueleto; braços em 1ª pessoa usam as mesmas peças. Nasce com camiseta rasgada e suja, calça e sapato. Traços singulares.
- Destino: multiplayer, 100 pessoas por servidor, Steam. Agora: partida local; manter estado do jogador/infectado separado do visual (dicionários serializáveis) para o servidor autoritativo entrar depois.

## Prioridade atual (dono, voz, 23/12/2026)
1. Mapa inspirado na estrutura de Chernarus (menor, com layout próprio): costa, cidades do interior, base militar no meio da floresta, bunkers secretos, lugares intercalados. Manter o visual atual, aprovado.
2. Personagem principal modular e movimentação imersiva.
PAUSADO até o dono pedir: loot, infectados, missão. O código fica, desligado.
- Armas: usar assets gratuitos do Fab com licença que permita Godot (CC BY ou Fab Standard; nunca "UE-Only"). Armas de tools/bl_gun.py ficam só como reserva.
- Unidade visual: todo asset passa pelo mesmo tratamento (paleta, faixa de rugosidade, sujeira, densidade de textura, mesmo shader e mesma curva de tom).

## Teaser cinematográfico (dono, voz, 23/12/2026) — depois das armas, do personagem e da luz
- Dentro do próprio mundo do jogo. Vários takes; enquadramento esconde o que exigiria animação complexa.
- Música: country melancólico de fim de mundo, voz cantada em inglês, licença aberta.
- Roteiro: anda pela floresta (takes variados) → ouve um tiro → close virando o rosto rápido → pássaros voando e fumaça → vai até lá → chega; visão de binóculo sobre a base, procurando gente → pega um rifle de precisão de ferrolho (Mosin ou parecido) → puxa o ferrolho, mira, respiração, visão da luneta → acha um homem agachado comendo → dispara → corte seco para o preto → "DAYONE".
- Queixa do dono: a iluminação da versão que ele viu está ruim. Melhorar antes de gravar.
- Referências novas do dono: galeria do European Forest (Dokyo, bioma/luz) e do Battle Royale Island Pack (FreshCan, organização do mapa). Inspirar, não copiar o traçado.
- Curadoria Fab: ver todas as imagens, conferir licença, "Allows usage with AI", formatos (modelo + texturas) e tamanho; anotar em docs/CREDITOS.md.

## O que as galerias ensinam (olhadas inteiras em 2026-12-23; 10 + 25 imagens)
Só princípios. As duas páginas marcam uso com IA = não: nada de arquivo, textura ou traçado delas no jogo. Prints da galeria em docs/refs/fab, só para consulta: nunca dentro de game/, nunca publicar.
**Bioma (European Forest):** coníferas altas em grupos + poucas folhosas claras na borda; troncos limpos embaixo, dá para ver longe; clareiras irregulares; capim baixo verde vivo no sol e quase preto na sombra; manchas de capim seco cor de ferrugem; troncos caídos e pedras com musgo; estrada de terra clara em curva com cerca de madeira.
**Luz:** sol baixo e lateral, contraste forte chão claro/sombra, contraluz nas folhas, névoa fria azul-violeta separando as camadas de árvores, céu azul limpo.
**Mapa (ilha FreshCan):** vila encostada na água com píeres; floresta entrando na cidade; lavoura em retalhos com cerca viva; estrada com postes e fios até o horizonte; torres de alta tensão; base com torres de vigia e sacos de areia; igreja com cemitério; silos e galpões; cata-vento.
**Tarefas:** (1) névoa por camadas e sombra mais fria; (2) folhosa clara na borda das clareiras; (3) capim ferrugem; (4) conferir postes/fios, lavoura, cata-vento, cemitério e sacos de areia no mapa e pôr o que faltar.

## Ordem de trabalho (dono, voz)
1. Deixar o jogo pronto para ele entrar e testar (personagem novo andando e atirando no mapa).
2. Seguir no jogo: mecânicas, aprimoramento do mapa, armas e movimentação.
3. Teaser de lado por enquanto (game/src/teaser.gd guardado, fora do menu).

## Noite de 2026-12-23 (dono dormindo; pediu entrega com modelos bons da Fab ao acordar)
REGRA: testar só jogando (play.sh com "joga"); teaser removido.
Ordem: 1) sombras: ver se tools/luz_terreno.sh terminou, conferir; 2) aplainar ruas/calçadas (Porto Tauá, Barra Funda); 3) Fab pelo Chrome: casas de madeira escura, barracas/galpões de lona, posto, torre de vigia, bunker (candidatos: Simple Old Shed, Wooden Watchtower, Overgrown Bunker, Post soviet house, Locomotive Storage Building); conferir isAiForbidden, licença grátis e galeria inteira; 4) c_esquina de 57 para ~15, casas de madeira no lugar; 5) quartel com lona em fila, tirar hangar bege; 6) mato/tralha em beiras e quintais; 7) montanhas largas; 8) LOD com tools/bl_lod.py, medir FPS, comparar com docs/refs, prints e relatório honesto. Atualizar CREDITOS.md e CRITERIO.md.

## Estado em 2026-12-23, manhã
Feito: 8 modelos novos da Fab no mapa; ruas niveladas (tools/ruas.py + delta.py); mato e árvores nas ruas e quintais (troca.py); serra em camadas (serra.py); LOD de longe refeito (bl_lod.py red2: paredes grandes ficam inteiras); resolução dinâmica em g.gd (0,58 a 0,80).
Ordem para refazer: ruas.py; troca.py; split_town.py; pack_w.py; importa.sh.
Falta: luz do chão com o mapa novo (tools/luz_terreno.sh); jogar tudo de novo depois dela; casa autoral escura em Porto Tauá (-250,474); rachadura/lateral lisa do prédio c_sorvete; árvore em cima da calçada em Barra Funda (514,66); posto de gasolina da Fab; copa dos pinheiros; peças do personagem.

## Estado em 2026-12-23, 08:40
Feito: posto do Fab com pátio (2 no mapa), mochila do Fab como peça do personagem (`tools/bl_mochila.py`, peças `mochila` e `alca`), janelas nas paredes cegas do sobrado (`tools/bl_sorvete.py`), lateral nas calçadas, barracas sem pedestal, costura do céu, asfalto mais escuro no sol.
Rodando: `tools/luz_terreno.sh` com o relevo novo. Quando terminar: `tools/importa.sh` e jogar tudo de novo.
Falta: colete/luvas/chapéu do Fab (colete CC-BY: 7f8dfc3f-4915-462b-90d6-d28d75eed5a1, sem trava de IA); tranco de 33-50 ms às vezes; sub-bosque mais visível; travas do jogador em (514,68) e (-330,290).

## Estado em 2026-12-23, 09:10
- Luz refeita com o relevo final e importada. Colete (Fab) vestido, recolorido por `tools/pecas_tex.py` (originais em src_assets/tex_antes); em 1ª pessoa colete/alça/mochila somem.
- DESCOBERTA: a GT 730 estava presa em TRIÂNGULOS, não em pixels (resolução .3 x .6 quase não muda o tempo). Orçamento: ~260 mil tri na tela. Medir com `bash tools/med.sh`; `conta=1`/`tipos=1` em shots.tscn dizem quem gasta.
- Feito: atlas único nas casas de longe (`bl_lod` -> `bl_junta` -> `junta_fundo`; ao refazer um _l, apagar a cópia em src_assets/lod_antes), LODs mais leves, fios e serra em fatias, árvore de meia distância (`bl_arv_media.py`), alcance das árvores automático (23–40 m).
- Samambaias Megascans (Fab): `samambaia_tex.py` + `bl_samambaia.py`, plantadas em world.gd/trees.
- Ordem depois de mexer no mapa ganha um último passo após pack_w: `python tools/capim_calcada.py`.
- Jogado com teclado: rua, vila, sul, posto, mata, porto = 60,0 FPS, pior quadro 17 ms; base 59,6 (33 ms) e vale 59,7 (43 ms) ainda medidos antes do último ajuste.
- Falta: resolução na mata e no porto ainda cai a .58 (borra); samambaia aparece pouco; árvore troca de modelo a 23 m; luvas/chapéu do Fab.

## Estado 09:20 (23/12)
- Pisca-pisca correndo: era a interpolação de física nos MultiMesh das árvores (vaga reaproveitada = árvore atravessando a tela). Desligada em todo o cenário (world.gd). Teste: `pisca nome yaw` no auto.gd + tools/pisca.py.
- Passos e respiração: gravações reais (tools/som_passos.py), 6 variações por piso; respiração no compasso do peito. Teste: `grava`/`salva nome` + tools/espectro.py.
- Falta: tranco de ~43 ms quando a resolução dinâmica troca de degrau (vale, mata); árvore trocando de modelo a 23 m; nitidez em mata/porto.
## Pedidos do dono em 2026-12-23, 10:10 (ordem de trabalho)
1. **Movimentação é crucial**: animação fluida; andar, correr e virar em 360 graus, agachar, pular, passar por cima de cerca; tudo funcionando muito bem. Trabalhar nisso em loop.
2. Continuar melhorando o mapa e a composição como um todo (casas que abrem, relevo sempre verificado com `tools/mapa.sh`).
3. **Serrilhado**: a imagem tem muito dente nas bordas; tem que parecer lisa. Ele disse que vem DEPOIS das outras etapas. Caminhos: MSAA/FXAA/SMAA, escala interna maior (hoje 58-79%), alfa suave em cerca e folha, LOD que não cintila.

## Estado em 2026-12-23, 11:50
- Movimento: 17 clipes misturados, giro no lugar, pulo, passagem por cerca. Parado com braços soltos e agachado ereto (`bl_q_anim.py`: `parada`, `ergue`, `braco`). Testes: `tools/mov.sh`, `cercas.sh`, `giros.sh`, `pulos.sh`.
- Casas abertas (8 modelos): `portas.sh` abre e faz os cômodos (medidas em `bl_porta_dados.py`), `mobilia.py` mobilia, gira ou retira casa com porta presa e limpa a frente da porta, `alicerces.py` põe o alicerce no contorno da parede. Teste: `tools/casas.sh 3 f [c-vila-verde]` entra de verdade. `mapa.sh` já chama tudo.
- Tela: o mundo 3D é desenhado num SubViewport menor (`g.gd` monta_tela, um por degrau de resolução) e `suave.gdshader` amplia e alisa no mesmo passe (0,7 ms). `aa=off|fxaa|msaa2`, comandos `aa`, `gpu`, `custo` (triângulos por família), `some`.
- Triângulos: terceira malha das casas (`c_*_l_l`), serra e poste refeitos (`bl_poste.py`), fio com largura mínima de um pixel (`fio.gdshader`).
- Falta: c_escombro (-427,160) e c_tijolo (-25,-193) com barranco até a rua; c_escombro (-58,313) e c_celeiro (70,-263) sem acesso; abrir tijolo, esquina, fábrica, igreja; resolução ainda cai a .58 em rua e mata; um quadro de 33 ms na mata; mata escura junto do tronco; folha de árvore ainda com dente; árvore troca de modelo a 23 m.

## 2026-12-23, volta seguinte
- `split_town.py`: calhas, telhas e madeira pintada que sobraram dos prédios antigos saem do mapa (flutuavam em -420,165 e -312,400).
- `entradas.py`: a rota até a porta agora também vale dando a volta (16 direções a 9 m da porta). Jogo: 252 construções, 0 sem acesso. Reprovadas só por barranco direto até a rua: c_escombro (-427,160) e c_tijolo (-25,-193).
- `leaf.gdshader`: mais luz dentro da copa e no tronco. Folha e cartão com corte quase sem pontilhado; a troca árvore/cartão se dissolve em 1,5 m. Cópia anterior em `src_assets/antes_folha/`.
- FPS: mata, vale, rua, vila, posto, serra e porto a 60,0, pior quadro 17 ms, resolução .58 a .79.
- Estante de aço (`steelshelf`) estava 10 vezes maior (21 m) e furava o teto dos 3 abrigos enterrados: corrigida no glb e na meta (original em `src_assets/steelshelf_antes.glb`).
- Próximo: abrir tijolo, esquina, fábrica e igreja; os dois barrancos; gramado liso e chapado no aeródromo; escorregão do pé na corrida e de lado; torre de controle autoral.

## 2026-12-23, pé preso no chão e rampas
- `corpo.gd` `trava()`: o pé de apoio fica preso no ponto onde pisou (até 17 cm de correção) e a ponta não entra no chão. `trava=0` desliga para comparar. Escorregão mediano (m/s), antes e depois: andar .18/.00, correr .62/.19, direita .93/.34, esquerda 1.35/.00 (poucas amostras nos lados e na corrida). Agachado de lado ainda tem picos (p80 1.7). Cópia anterior em `src_assets/antes_pe/`.
- `tools/rampas.py` (novo, no `mapa.sh` depois do patamar): talha rampa onde a entrada tinha barranco; o escombro (-427,160) virou a frente para a rua. `entradas.py`: 314 construções, 0 reprovadas. Cópia anterior em `src_assets/antes_rampa/`. A luz do terreno nesses dois pontos ainda é a antiga: refazer na próxima `luz_terreno.sh`.
- Próximo: abrir tijolo, esquina, fábrica e igreja; correr e lado direito ainda escorregam um pouco; chão liso do aeródromo.

## 2026-12-23, mais três modelos abertos
- `c_tijolo` (3 cômodos, 3 portas), `c_esquina` (2 cômodos) e `c_fabrica` (hangar com portão e carga dentro) agora abrem. Medidas em `bl_porta_dados.py`, tiradas com `bl_planta.py` + `planta.py` (vistas com grade em metros). A fábrica foi virada 180° (`gira180.py`) para o portão dar para a rua. Cópias anteriores em `src_assets/antes_abrir2/`.
- `c_esquina` estava 34 cm enterrada: `nivel.json` e `troca.py` corrigidos.
- `mobilia.py`: carga dos hangares vai para world.json com 8º campo; tira tralha de rua presa em parede.
- `prop.gdshaderinc`: parede clara no sol não estoura mais para branco.
- Testes: entradas 314/0, objetos 3893/0, acessos 252/0, `casas.sh` 3/3 nos três novos e 1/1 nos outros oito.
- Falta abrir: igreja (2) e farol (1). c_escombro, c_celeiro, c_serraria e c_posto não têm porta para abrir pelo bl_porta.
- `pack_w.py`: árvore a menos de 2,8 m de parede sai (a copa atravessava o hangar). 122 plantas a menos. Luz do terreno sendo refeita depois disso (`T=6 bash tools/luz_terreno.sh`, saída em `shots/luz.log`); depois dela rodar `importa.sh`, conferir sombras e FPS.

## 2026-12-23, mata e serra perto das referências
- `leaf.gdshader` `fino`: pinheiro de 5 a 30 m mostra galho e agulha em vez de placa (o alfa não engorda mais com a distância); árvores de folha usam .55. `fino=0` compara.
- Serra: normais estavam invertidas (tudo cinza, sem neve nem sol). Corrigido no `mount.gdshader`, com menos névoa. `serra.py`: maciço largo no lugar de picos de barraca. Cópias em `src_assets/antes_serra/`.
- Casca e copa das árvores claras escurecidas; sombra do capim menos preta.
- A medir depois da luz nova: FPS com `fino` (mata, vale, vila, rua).
- Luz nova importada (12:46). Mata caiu para 59.6 com `fino`; `g.gd` mínimo da árvore inteira 23 -> 20 m e `set_lod` encolhe o anel de capim de fundo (45 -> 31 m) só quando a placa aperta: mata 60.0, pior 17 ms. Cópias em `src_assets/antes_meia/`.
- Conferido: rua, vila, posto, porto, serra, base, farol 60.0; vale 60.0 (1 quadro de 33 ms); hangar 59.8 (3 quadros logo após o teleporte). Entradas 314/0, acessos 252/0, casas 11/11.
- Aberto: parado com a cara dentro de um pinheiro = 56 fps (GPU 15.5 ms). MEIA não ajuda; é sobreposição de folha.
- PRÓXIMO: beira de estrada e quintais (mato, folha seca, cerca, tralha, carro largado), depois bairro de madeira escura.

## 2026-12-23, quintais e beira de estrada
- `tools/quintal.py` (entra no `mapa.sh`; repetível, guarda o que pôs em `src_assets/quintal.json`): capim em 4,4 ha antes pelados, ~2100 moitas, 51 pinheirinhos, 179 objetos (15 carros largados), sempre longe de porta e trilha. Capim parte de `src_assets/antes_quintal/grass.pngb`: se o capim-base mudar, atualizar essa cópia.
- `grass.gdshader`: a altura segue o terreno em cada vértice; acabaram as listras de capim em ladeira.
- `prop.gdshaderinc` (casa): cada casa desbota diferente, com sujeira escorrida e madeira mais escura.
- FPS 60 em rua, vila, porto, mata, vale, posto, sul, hangar; tijolo 59.8 (1 quadro, logo após teleporte). Entradas 314/0, objetos 4077/0, acessos 252/0, casas 11/11.
- PRÓXIMO: folha seca e galho no chão da mata; hera flutuando no teto da van; calçada clara demais; árvores de rua; peças do personagem (mochila, luva, colete, chapéu); luz do chão com os pinheirinhos novos.

## 2026-12-23, chão da mata e peças do personagem
- `tools/folhico.py` -> `g_forest_a.png` (humo, agulha, folha, graveto). `terrain.gdshader`: mata cobre mais e com 1 leitura só (a 2ª leitura derrubava o vale). FPS antes da luz nova: mata 60.0, rua 60.0, vale 59.8 a 60.0.
- Calçada `walk_a.png` mais escura. Hera da van: vista de perto está presa, não era defeito.
- Personagem: `game/a/char/pecas.glb` (mochila, alça, colete; `bl_mochila.py -- veste pecas`) entra no mesmo esqueleto (`corpo.pecas_extra`); luva de lã sem dedos por `tools/luva.py` (troca de material). `corpo.veste(i)`, tecla B, arg `traje=`. Nasce no básico.
- Roupa guarda a cor no sol (`pele.gdshaderinc`) e ficou mais escura. Cópias: `src_assets/antes_pecas/`, `antes_folhico/`.
- FALTA MEDIR (a luz estava calculando): FPS em 3ª pessoa com traje completo.
- PRÓXIMO: importar luz, FPS, entradas; torre de controle; pista do aeródromo lisa; deslize do pé correndo.

## 2026-12-23, aeródromo e interiores
- `corpo.gd trava()`: os limites do pé plantado afrouxam com a velocidade; correndo, o escorregão mediano foi de .25 para .00.
- Modelos novos do Fab: armazém (`c_armazem`, dois, atravessáveis: portão da frente e de trás), helicóptero caído, contêineres, tanque, cargas militares. `bl_aero_prep.py` limpa, `bl_fab.py` converte, `bl_porta.py` abre (novos: `clar` = telha translúcida; pilar não mancha a parede; soleira clara; casa escura ganha até 1.8x; `SAIDA=` grava em outra pasta).
- `tools/aerodromo.py` (no `mapa.sh`, depois do quintal): pátio de asfalto, trilhas, capim, objetos. ctrl parte de `src_assets/antes_aero/ctrl.pngb`. Pintura da pista em `terrain.gdshader` (`pista()`).
- `prop.gdshaderinc`: sujeira nas paredes e no piso dos interiores. Cópias em `src_assets/antes_aero/`.
- Medido com a luz de 13:42, antes de refazer os interiores das 12 casas: base, pista, armazém, rua, mata, sul 60.0; vale 59.8; 3ª pessoa com traje completo: rua 59.9, vale 59.7 (pior quadro 33 ms). Robô ficou preso 3 vezes na rota sul: ver.
- Entradas 304/0, objetos 4144/0, acessos 242/0, casas 12/12, saltos 13/13 (pulos.sh + cercas.sh). Trote de lado ainda escorrega (.47, p80 1.87).
- Luz do terreno sendo refeita (`shots/luz.log`). DEPOIS: importa.sh, sombras do aeródromo, FPS (inclui vila e tijolo, por causa dos interiores), giros.
- Aberto: torre de controle e caixa d'água autorais; trote de lado; fps dentro do pinheiro.

## Menus de teste (opções e administrador)
- `src/painel.gd` desenha os dois painéis; `src/luz.gd` guarda os 12 tipos de luz; ajustes em `G.cfg` (aplicados por `G.aplica`), funções de teste em `G.adm`.
- F1 administrador (armas, voo, lugares, itens), F2 opções, F3 voo livre. Os testes automáticos salvam em `cfg_teste.ini` e não tocam no progresso salvo.
- A direção da sombra é assada: o tipo de luz muda cor, força, céu, névoa e chuva, mas não o lado da sombra. Escolhida a luz do jogo, refazer a luz do terreno e das casas com o sol naquela altura.
- Movimento: subir guia na diagonal corrigido (degrau usa a direção pedida). Pé no passo lateral: melhor na maioria dos casos, ainda escorrega em parte do passo.
- Pendente: FPS caiu para 52–55 na rota tijolo e 58 na terceira pessoa; investigar antes de mexer em mais coisa.

## 2.1 (2026-12-23)
- Ordem para refazer o mundo pós-apocalíptico: `bl_vida.py` (hera, pichação, tábuas por casa) → `apocalipse.py` (+ `quarentena.py`; parte de src_assets/w21) → `luz_noite.py` (sempre que world.json mudar) → `importa.sh`.
- Fauna: `bl_fauna.py` → `game/src/fauna.gd`. Teste: `bichos.sh`, comando `chama corvo`.
- Medição lado a lado no mesmo minuto, PC com Chrome ocupando 7 a 13 % da placa, Alta com resolução .58 (ms de placa 2.0 / 2.1): mata 17,6/18,1 · rua 16,0/17,4 · Sítio 21,7/21,9. Tela vazia estava em 5 a 6 ms (era 2,6): refazer com o PC livre. A meta de 60 FPS NÃO foi confirmada nesta medição.
- Testes: entradas 307/0, casas 12 modelos, saltos todos, giros ok. Falta: passo de lado devagar (p80 2,9 a 3,2 m/s), c_pescador (502,166) o robô não sobe a escada, igreja e casas de madeira ainda sem hera.

## 2.2 (2026-12-23)
- Davi só de camisa é o padrão. Mãos: manga poupada do corte perto da câmera (peso do braço em UV2, `corpo.gd/marca_manga`), cotovelo escolhe o plano que menos torce punho e antebraço (`custo_b`), ponto da mão com velocidade limitada. Teste: `maos.sh ak|mosin|revolver|nada`. Pele: `pele_viva.py` (parte de src_assets/pele_21) e depois `luva.py`.
- Luz, névoa, céu e passe final refeitos (`dl.gdshaderinc`, `sky`, `mount`, `suave`, `brilho`); `g_ar` = bruma baixa, céu fechado, altura, nível da baixada; quarentena muda o ar aos poucos.
- Partículas: `ar.gd` + `ar_*.gdshader`; opção "Partículas"; comando `ar`.
- Cenário: `enfeite.py` (chamado por `apocalipse.py`), `bl_enfeite.py`, `enfeite_tex.py`: 33 cenas, 526 props.
- `trava.sh`: fila para um Godot por vez. Texturas de antes das correções de cor em src_assets/tex_21.
- Meta de FPS mudou (usuário): média de 30 em 1600x900 está boa, prioridade gráfico. Medido em 12 pontos, resolução cheia, ms de placa: Ultra 34 a 47 (21 a 27 FPS), Alta 24 a 35 (26 a 37 FPS), Baixa 21 a 31; em 1024x576: Ultra 34 a 41 FPS, Alta 47 a 58 FPS.
- Testes: entradas 307/0, objetos 4755/2 (de propósito), casas 12 modelos, mãos com as três armas. Um salto andando na cerca de madeira falhou uma vez e passou na outra. Falta: passo de lado, moscas e poeira de interior quase invisíveis, estrelas fracas, terra dos montes estica de perto.

## 2.3 (2026-12-24)
- Muralha: `tools/muro.py` (malha, pele, detalhe, numero, pecas, mundo; `publico` gera a pele só com CC-BY). Lê sempre src_assets/w22. Depois de `mundo`: `luz_noite.py` e `entradas.py`.
- História: 1ª versão era um anel de 1 km × 200 m com nervuras; o dono reprovou (cara de coisa gerada, colunas demais, textura esticada, mapa cortado). Guardada em src_assets/muro_redondo. A atual segue a foto de referência: quadrada, uns 150 m, 257 placas desiguais, sem colunas.
- O mapa não muda de tamanho: a face de dentro fica em ±760 m.
- Cor única por placa (5,4 px/m) + concreto escaneado de perto; a lateral continua o desenho da frente em vez de esticar.
- Sombra da muralha no terreno encurtada (x1,8) para não cair sobre casas de luz já assada.
- Medido em 8 pontos, 1600x900, resolução cheia: Ultra 19 a 30 FPS (média 24), Alta 23 a 36 (média 31).
- Testes: entradas 307/0, acessos 245/0, 3 objetos com ressalva. Do lado de fora ainda não há nada: o corredor do portão termina lacrado.

## Sons refeitos depois da 2.3 (24/12/2026, entra na próxima versão)
- Reprovado pelo dono: passo com chiado, disparo abafado. Causas: areia Fantozzi (62 a 83% acima de 2 kHz) como camada principal de terra e mato; senoide grave somada ao tiro em `tools/som.py`; AK cortada de uma rajada.
- Novos em `tools/som_passos2.py` e `tools/som_tiros2.py` (saída em `src_assets/som_novo`, antigos em `src_assets/som_antes_24`). `tiro_longe` baixou 3 dB em `player.gd`.
- Medido no jogo com `grava`/`salva`: pico 0,89, nada estourado, tiro uns 20 dB acima do ambiente. Falta: grama e terra com bota (gravação CC0) e uma terceira variação de revólver melhor.

## 2.4 (25/12/2026) — movimento e personagem
- Clipes em `game/w/mov_<pers>_{livre,fab}.bin` (feitos por `tools/mov_clips.py`), escolhidos em `clipes.gd`; ações em `movimento.gd`; portas em `moveis.gd`. Sem os `_fab.bin` o jogo usa os livres.
- Elias (Fab, CC-BY) é o principal; davi e jaqueta fora do menu.
- Arma guardada: presa ao tronco (`spine_03`), folga medida na roupa de cada personagem (`mede_costas`). Conferir com `tools/costas.sh` e `tools/saque.sh`.
- `tools/interior.py` é o único que grava `interior.json` (o 8º valor de cada vão é obrigatório).
- Tecla lida só com `is_physical_key_pressed` perde toque rápido a 20 FPS: usar também o evento.

## 2.4.1 (25/12/2026) — personagem único
- `vigia` é o único personagem (`ORDEM` em `corpo.gd`). Refazer: `bl_pers.py` → `bl_q_anim.py` → `mov_clips.py` → `pers_tex.py` → `importa_rapido.sh`.
- Roupa com trama escaneada repetida por cima do atlas (`PANO` em `g.gd`, `td/det/det_n` em `pele.gdshaderinc`).
- Sombra do corpo: malhas achatadas no plano do chão (`sombra_sol`, `sombra.gdshader`, estêncil para não somar). Custa cerca de 1 ms.
- A luz do chão era zero embaixo das calçadas e o personagem ficava preto ao sol: `tools/lm_calcada.py`, rodar depois de `lm_merge.py`.
- Coldre de couro feito por código (`faz_coldre`).
- Conferir: `giros.sh` (pernas), `revista.sh` (parado, degrau), `quadros.sh` (roteiro livre).

## Troca de texturas por escaneadas do Fab (pedido por voz, 25/12/2026; depois da 2.4.1)
1. Chão (1024 hoje, `g_*`): asfalto, terra, mata, grama, rocha, areia.
2. Paredes e pisos repetidos (512 a 1024): `brick conc plaster plaster_crk plaster_in plaster_old pwood floor_c floor_t floor_w metal metal_blue shutter`.
3. Troncos (512): `fir_bark palm_bark`, `isl*_bark`.
4. Objetos de 512 com desenho próprio (`barrel crate sofa bed desk` e outros): não dá para trocar só a textura; somar trama escaneada (`td/det`) ou trocar a peça inteira.
Regras: medir FPS e memória antes e depois; conferir repetição de longe; a versão pública fica com a textura livre atual.

## 2.4.1 — onde parou (25/12/2026)
Feito em game/ (compila; fotos conferidas pelo operador, falta o revisor):
- braços fora do colete: `mede_perfil`/`fura`/`fura_braco` em corpo.gd medem o tronco vestido; `custo_b` desvia o cotovelo e `empurra` leva a arma para a frente.
- ombro no saque: ossos `upperarm_twist_01/02` em bl_pers.py + `reparte()` em corpo.gd.
- deitado: pernas mais baixas em `prono()` (bl_q_anim.py), cotovelo no chão em `custo_b`, arma mais baixa em `arma_fora`.
- sombra: folga de 5 cm na profundidade (sombra.gdshader) e stencil em pele/pelecut (não pinta o corpo).
- olhar para baixo: corte da gola menor quando a câmera aponta para o chão (pele.gdshaderinc).
Provas: tools/bracos.sh, ombro.sh, deitado.sh, baixo.sh.
Conhecido, leve: de costas para a escada (-335.42 461.3) o calcanhar fica no ar.
Falta: 1) revisor separado; 2) rótulo "2.4.1 beta" em hud.gd:111, fotos novas, leiame.py, cópia pública sem Fab Standard (dt_*, mov_vigia_fab.bin), testar e enviar no ramo v2.4.1; 3) texturas do Fab: tools/tiles_troca.py fab, comparar e medir FPS.

## 2.5 (25/12/2026) — movimento, mãos e personagem refeitos (absorve a 2.4.1, que não foi publicada)
- Dobras: `relevo_tecido.py` (altura a partir da normal) → `bl_pers.py` (malha) e `pers_tex.py` (sombra da dobra). Rodar o Blender antes da textura, nunca ao mesmo tempo: os dois usam `vig.npz`.
- Principal: Quantum (`ORDEM` em corpo.gd, `CFG0.pers` em g.gd). Quem já tinha configuração salva recebe a troca uma vez (`pv` no cfg.ini). Sem o arquivo do Quantum, entra o vigia.
- Revólver com uma mão: poses Pistol 1H do ALS; a esquerda só entra na recarga.
- Testes: sempre 11 h, sem chuva e no Ultra (`novo` em auto.gd); a janela de teste não recebe o mouse nem o teclado do dono.
- Quantum: `bl_quantum.py` → `bl_q_anim.py -- quantum` → `mov_clips.py` → `als_clips.py` → `pega.py` → `q_tex.py`.
- Depois: texturas do Fab no mapa (`tiles_troca.py fab`), criatura, labirinto.

## Otimização (30/12/2026), entra na 2.8
- Personagem: `su_jogo.gd` grava dois níveis (até 1,5 m e além), manga separada do tronco; pelos olhos o tronco só é desenhado quando aparece. Cabelo em `fiodenso.gdshader`. Menu "Personagem de perto" devolve o modelo inteiro.
- `tools/su_borda.py`: tira o fundo preto das costuras das texturas (roda sozinho no `su_pele.py -t`).
- Descarte do que está escondido: `oclusao()` e `tapa_fora()` em world.gd. Mexeu em casa, terreno ou muralha: rodar com `grava_ocl=1`. Conferir com `ocl 230` no roteiro (compara com e sem).
- Abertura: `G.adianta()` abre modelos e texturas em paralelo pela lista `w/carga.json` (refazer com `grava_carga=1`); sons entram na abertura.
- Medidores em auto.gd: `par familia`, `ab pasta`, `cfg chave valor`, `pecas`, `ritmo`.
- Reprovado por medição: desligar o passe de profundidade, variante do prop sem opções, textureLod no terreno.
