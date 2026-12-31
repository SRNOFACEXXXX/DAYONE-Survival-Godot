# Histórico das versões

## Novidades da 2.8

| Área | O que mudou |
|---|---|
| **Personagem** | A Sobrevivente, modelada para o jogo: mochila, coldre na coxa e fuzil nas costas. |
| **Criatura** | Três tamanhos (3, 5 e 7,5 m). Em bando eles se revezam no ataque, cercam, ficam tontos e saltam para longe. |
| **Noites** | Ciclo de 30 noites, cada uma mais dura. Saem pelos portões depois das 21 h; quem não volta fica preso. |
| **Desempenho** | Na cidade, em Ultra a 1600 × 900, cerca de 30 FPS parado e 37 correndo. A abertura caiu de 24 para 14 segundos. |
| **Imagem** | Riscos pretos nas costuras da roupa corrigidos; cartazes sempre por cima das manchas. |

<table>
<tr><td width="50%"><img src="img/v28_rosto.jpg" alt="A Sobrevivente de perto"></td><td width="50%"><img src="img/v28_monstro.jpg" alt="Monstro do ferrão à noite"></td></tr>
</table>

---

## Novidades da 2.7

| Área | O que mudou |
|---|---|
| **Sangue** | Cada ferida esguicha no ritmo do coração, escorre pelo corpo e pinga. O monstro ferido deixa rastro e pegada, e parado forma poça. |
| **Balas traçantes** | Todas as armas. No Mosin o risco fica aceso mais tempo e mostra a queda da bala. |
| **Mira em terceira pessoa** | Abre com movimento e coice, fecha ao mirar. Um X vermelho avisa quando há algo na frente do cano. |
| **F4, congelar** | Tudo para, menos a câmera, que voa pela cena. Dá para avançar um instante ou soltar em câmera lenta. |
| **F5, criar** | Armas, itens, 44 objetos, animais e monstros no ponto do centro da tela. |
| **Horda** | 15 monstros saem do portão mais perto do jogador, de dia ou de noite. |
| **Equilíbrio** | Monstro 15% mais resistente, fôlego 30% maior. |

<table>
<tr><td width="50%"><img src="img/sangue27.jpg" alt="Monstro ferido esguichando sangue"></td><td width="50%"><img src="img/horda27.jpg" alt="Vários monstros cercando o jogador à noite"></td></tr>
</table>

---

## Novidades da 2.6

| Área | O que mudou |
|---|---|
| **Monstro do ferrão** | 4 metros, cabeça que abre em pétalas, cauda com lâmina. Sai pelos portões à noite, fareja, espreita, ataca vilas e jogador, e volta ao amanhecer. Nada roteirizado: fome, medo, raiva e coragem decidem. |
| **Escalada** | Sobe parede e telhado e salta sobre o alvo. |
| **Dano** | Tiro abre ferida e arranca perna, braço, presa, pétala, cauda ou ferrão. Sem ferrão ele não ferroa; sem pernas, manca. |
| **Disparo** | Clarão, faíscas, fumaça, poeira no chão e luz próprios de cada arma. |
| **Som** | Rosnado grave em batidas, passos metálicos, carne e osso. Neste repositório público os sons e a pele do monstro não vêm, pela licença. |
| **Movimento** | Joelho e tornozelo só dobram no próprio eixo, parado sem meio agachamento, bota não entra no chão. |

<table>
<tr><td width="50%"><img src="img/ferrao.jpg" alt="Monstro do ferrão à noite na pista"></td><td width="50%"><img src="img/ferrao_luta.jpg" alt="Monstro ferido, com a cabeça aberta, atacando"></td></tr>
</table>

---

## Novidades da 2.5

| Área | O que mudou |
|---|---|
| **Movimento** | Todo o movimento usa o pacote Advanced Locomotion System V4: andar, correr, disparada, parar, agachar, girar, pular, cair, rolar, subir, levantar, mirar e segurar arma. O ombro não sai mais do lugar e a cabeça acompanha o tronco. |
| **Mãos nas armas** | A pegada de cada arma é calculada: os dedos fecham até encostar na peça, com o indicador no gatilho. O punho não dobra além do natural, e as mãos não tremem mais com a arma parada ou mirando. |
| **Personagem** | O principal agora é o Quantum: camisa jeans, colete e boné. A segunda opção é o vigia de balaclava e jaqueta de campo, com dobras modeladas na malha e tecido escaneado. Neste repositório público só vem o vigia, por causa da licença do Quantum. |
| **Pés no chão** | Sola plana no piso, acompanhando ladeira e degrau. O corpo projeta sombra na direção do sol. |
| **Parado e girando** | Peso numa perna, ombros soltos, olhar que passeia. Ao girar no lugar os pés dão passos e as pernas não se cruzam. |
| **Revólver** | Atira com uma mão só. A esquerda fica livre e só ajuda na recarga. Coldre de couro no cinto. |
| **Luz** | Quem pisava na calçada ficava escuro mesmo ao sol. Corrigido. |

<table>
<tr><td width="50%"><img src="img/sobrevivente.jpg" alt="Quantum, o personagem principal, na rua com o AK e sombra no chão"></td><td width="50%"><img src="img/armas_costas.jpg" alt="Armas longas guardadas nas costas"></td></tr>
<tr><td><img src="img/sobrevivente_perto.jpg" alt="Quantum de perto: mãos fechadas no AK"></td><td><img src="img/sobrevivente_corre.jpg" alt="Sobrevivente correndo com o revólver"></td></tr>
</table>

---

## Novidades da 2.4

| Área | O que mudou |
|---|---|
| **Armas nas costas** | As armas guardadas ficam visíveis, com bandoleira de couro, na distância certa para a roupa de cada personagem. Guardar e sacar passa por cima do ombro; o revólver sai do quadril. |
| **Movimento** | Rolamento em oito direções, nado de peito e crawl, escada de parede, saída da água, inclinar na quina, olhar em volta sem virar o corpo e descanso quando parado. |
| **Obstáculos** | Correndo, o salto de cerca mantém o embalo. Apertar Espaço cedo demais não derruba mais o jogador na cerca, e toque rápido na tecla não se perde quando o FPS cai. |
| **Portas** | Portas de madeira que abrem com a mão e batem com o corpo. |
| **Mortes** | Quedas diferentes conforme a posição; em primeira pessoa a câmera sai do corpo sem atravessá-lo. |
| **Som** | Tiros e passos refeitos com gravações reais. |

<table>
<tr><td width="50%"><img src="img/saque.jpg" alt="Sequência sacando uma arma longa das costas"></td><td width="50%"><img src="img/saltos.jpg" alt="Sequência passando por cima de cerca"></td></tr>
</table>

---

## Novidades da 2.3

| Área | O que mudou |
|---|---|
| **Muralha** | O vale está cercado por muros de concreto de uns 150 m de altura e 60 m de espessura. São 257 placas desiguais, com quinas lascadas, topo quebrado, manchas, musgo e hera. |
| **Portões** | Dois, ao norte e a oeste. Ao anoitecer toca a sirene e as folhas correm em 30 segundos; de manhã fecham. O corredor ainda termina lacrado: o lado de fora vem nas próximas versões. |
| **Noite** | Holofotes na crista varrem o vale e clareiam o chão onde passam. |
| **Som** | De tempos em tempos o metal da muralha geme em algum ponto do vale, e às vezes outro lado responde. |
| **Mapa** | Mesmo tamanho e mesmas cidades. Trilha nova até o portão oeste e um posto abandonado diante de cada portão. |
| **Menu** | A tela inicial agora mostra a muralha à noite. |

<table>
<tr><td width="50%"><img src="img/portao_01.jpg" alt="Portão 01 fechado, visto da estrada"></td><td width="50%"><img src="img/portao_noite.jpg" alt="Portão 01 abrindo à noite"></td></tr>
<tr><td><img src="img/muralha_porto.jpg" alt="Muralha sul vista da orla de Porto Tauá"></td><td><img src="img/muralha_leste.jpg" alt="Muralha leste no mar, vista de Barra Funda"></td></tr>
</table>

---

## Novidades da 2.2

| Área | O que mudou |
|---|---|
| **Personagem** | Davi só de camisa é o principal. A manga não some mais perto da câmera, punho e cotovelo torcem menos e a recarga da Mosin não dá saltos. Pele com poros, dobras e sujeira. |
| **Luz e atmosfera** | Céu, névoa e cor refeitos nas 12 luzes. Bruma baixa nas baixadas, lua à noite, céu fechado de verdade em neblina e tempestade. Na base em quarentena o ar muda aos poucos. |
| **Partículas** | Folhas secas, papéis, cinza, poeira, moscas, mariposas nos postes, fumaça e brasa em tambores, colunas de fumaça no horizonte. Há um ajuste em Gráficos. |
| **Cenário** | 33 cenas e 526 objetos novos: barricadas, posto médico, mural de desaparecidos, casas seladas, acampamentos, covas, carros batidos e cartazes de aviso. |
| **Correções** | Escada da casa de pescador, hera na igreja e nas cabanas, pintura gritante das picapes. |

<table>
<tr><td width="50%"><img src="img/davi_22.jpg" alt="Davi de camisa jeans e boné, com a Mosin"></td><td width="50%"><img src="img/batida.jpg" alt="Picape enferrujada batida num poste"></td></tr>
<tr><td><img src="img/rastro.jpg" alt="Rastro de sangue até a porta de uma cabana"></td><td><img src="img/fogueira.jpg" alt="Fogueira e malas em frente à igreja, à noite"></td></tr>
</table>

Mais prints na [galeria da 2.2](galeria/README.md).

---

## Novidades da 2.1

| Área | O que mudou |
|---|---|
| **Personagem** | Davi, o novo principal, e mais quatro opções no menu. |
| **Movimento** | Animações novas, posição deitada (tecla Z), arma fora do corpo ao correr e fim do tremor em primeira pessoa. |
| **Noite** | 34 postes e 69 casas acendem. A luz das lâmpadas alcança rua, parede e personagem. |
| **Casas** | Hera em paredes e telhados, pichações, sangue, reboco caído e tábuas nas janelas, em cerca de três quartos das construções. Interiores sem textura esticada. |
| **Carros** | Seis modelos novos, com poeira, barro e ferrugem de anos parados. |
| **Base Aérea 14** | Barreira militar na estrada, triagem cercada, corpos ensacados e a última defesa junto da pista. |
| **Fauna** | Corço, coelho, raposa, corvos e gavião. Poucos, e fogem do jogador. |
| **Som** | Ruído da antena removido, volumes refeitos e ambientes novos. |

<table>
<tr><td width="50%"><img src="img/triagem.jpg" alt="Triagem com corpos ensacados"></td><td width="50%"><img src="img/noite.jpg" alt="Rua de Porto Tauá à noite"></td></tr>
<tr><td><img src="img/casa_hera.jpg" alt="Casa tomada por hera"></td><td><img src="img/fauna.jpg" alt="Corço, raposa e coelho"></td></tr>
</table>

---

## O que mudou da 1.0 para a 2.0

| | 1.0 | 2.0 |
|---|---|---|
| Visual | Low poly | Modelos realistas e fotogrametria, unificados por um mesmo tratamento de cor e sujeira |
| Luz | Tempo real | Assada no Blender Cycles e recolorida em tempo real |
| Mapa | 1,2 × 1,2 km | 1,5 × 1,5 km, com cidades no interior e base na floresta |
| Personagem | Pescador, modelo único | Sobrevivente comum em peças |
| Código do jogo | ~53 mil linhas | 2.119 linhas de GDScript e 245 de shader |
| Foco | Muitos sistemas | Base visual e movimento primeiro |

Mundo, personagem, armas e código do jogo são novos. Da 1.0 restam só os infectados provisórios, que estão desligados.
