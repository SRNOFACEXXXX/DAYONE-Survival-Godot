<div align="center">

<img src="docs/img/muralha_norte.jpg" alt="Muralha de concreto coberta de hera atrás da mata" width="100%">

# DAYONE 2.7

![Godot](https://img.shields.io/badge/Godot-4.7.1-478CBF?logo=godotengine&logoColor=white)
![Renderer](https://img.shields.io/badge/renderer-Compatibility%20(OpenGL%203.3)-lightgrey)
![Meta](https://img.shields.io/badge/alvo-30%20FPS%20em%20GT%20730-brightgreen)
![Status](https://img.shields.io/badge/status-2.7.0--beta-orange)

**Sobrevivência em mundo aberto, refeita do zero.**<br>
Floresta fria, vilas abandonadas, uma base militar e um aeródromo. Feito para rodar em PC fraco.

[O jogo](#o-jogo) · [Novidades da 2.7](#novidades-da-27) · [Novidades da 2.6](#novidades-da-26) · [Novidades da 2.5](#novidades-da-25) · [Novidades da 2.4](#novidades-da-24) · [Novidades da 2.3](#novidades-da-23) · [Novidades da 2.2](#novidades-da-22) · [Novidades da 2.1](#novidades-da-21) · [O que mudou da 1.0](#o-que-mudou-da-10-para-a-20) · [Engenharia](#engenharia) · [Medições](#medições) · [Problemas conhecidos](#problemas-conhecidos) · [Rodar](#como-rodar)

</div>

> **TL;DR (EN)** — DAYONE 2.0 is a ground-up rebuild of the open-world survival game in **Godot 4.7.1**. Photoscanned and CC-BY models, lighting baked in Blender Cycles, custom one-pass shaders and a 1.5 km map, averaging about **30 FPS at 1600×900 on a GeForce GT 730** (High preset). This branch holds the source and every asset whose licence allows redistribution; [ASSETS_FALTANTES.md](docs/ASSETS_FALTANTES.md) lists the rest.

## Linha do tempo

| Versão | Onde está | O que é |
|---|---|---|
| 1.0 (pré-alfa 0.1.1) | ramo [`main`](https://github.com/SRNOFACEXXXX/DAYONE-Survival-Godot/tree/main) | Ilha low poly, zumbis, craft, veículos |
| 2.0.0-beta (23/12/2026) | ramo `v2.0` | Mundo, luz, personagem e movimento refeitos |
| 2.1.0-beta (23/12/2026) | ramo `v2.1` | Personagens e animações novos, visual pós-apocalíptico, luz noturna, fauna |
| 2.2.0-beta (23/12/2026) | ramo `v2.2` | Acabamento: mãos, luz e atmosfera, partículas e 33 cenas do colapso |
| 2.3.0-beta (24/12/2026) | ramo `v2.3` | A muralha: o vale inteiro cercado, dois portões que abrem à noite |
| 2.4.0-beta (25/12/2026) | ramo `v2.4` | Movimento refeito, armas nas costas |
| 2.5.0-beta (26/12/2026) | ramo `v2.5` | Movimento e mãos nas armas refeitos, personagem novo com sombra no chão |
| 2.6.0-beta (27/12/2026) | ramo `v2.6` | O monstro do ferrão: sai do portão à noite, caça como bicho e perde pedaços no tiro |
| **2.7.0-beta** (27/12/2026) | este ramo, `v2.7` | Mais sangue, balas traçantes, mira em terceira pessoa, congelar o mundo, criar peças e horda de 15 |

A 1.0 e a 2.x têm históricos separados. Nada da 1.0 foi alterado.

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
<tr><td width="50%"><img src="docs/img/sangue27.jpg" alt="Monstro ferido esguichando sangue"></td><td width="50%"><img src="docs/img/horda27.jpg" alt="Vários monstros cercando o jogador à noite"></td></tr>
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
<tr><td width="50%"><img src="docs/img/ferrao.jpg" alt="Monstro do ferrão à noite na pista"></td><td width="50%"><img src="docs/img/ferrao_luta.jpg" alt="Monstro ferido, com a cabeça aberta, atacando"></td></tr>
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
<tr><td width="50%"><img src="docs/img/sobrevivente.jpg" alt="Quantum, o personagem principal, na rua com o AK e sombra no chão"></td><td width="50%"><img src="docs/img/armas_costas.jpg" alt="Armas longas guardadas nas costas"></td></tr>
<tr><td><img src="docs/img/sobrevivente_perto.jpg" alt="Quantum de perto: mãos fechadas no AK"></td><td><img src="docs/img/sobrevivente_corre.jpg" alt="Sobrevivente correndo com o revólver"></td></tr>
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
<tr><td width="50%"><img src="docs/img/saque.jpg" alt="Sequência sacando uma arma longa das costas"></td><td width="50%"><img src="docs/img/saltos.jpg" alt="Sequência passando por cima de cerca"></td></tr>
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
<tr><td width="50%"><img src="docs/img/portao_01.jpg" alt="Portão 01 fechado, visto da estrada"></td><td width="50%"><img src="docs/img/portao_noite.jpg" alt="Portão 01 abrindo à noite"></td></tr>
<tr><td><img src="docs/img/muralha_porto.jpg" alt="Muralha sul vista da orla de Porto Tauá"></td><td><img src="docs/img/muralha_leste.jpg" alt="Muralha leste no mar, vista de Barra Funda"></td></tr>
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
<tr><td width="50%"><img src="docs/img/davi_22.jpg" alt="Davi de camisa jeans e boné, com a Mosin"></td><td width="50%"><img src="docs/img/batida.jpg" alt="Picape enferrujada batida num poste"></td></tr>
<tr><td><img src="docs/img/rastro.jpg" alt="Rastro de sangue até a porta de uma cabana"></td><td><img src="docs/img/fogueira.jpg" alt="Fogueira e malas em frente à igreja, à noite"></td></tr>
</table>

Mais prints na [galeria da 2.2](docs/galeria/README.md).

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
<tr><td width="50%"><img src="docs/img/triagem.jpg" alt="Triagem com corpos ensacados"></td><td width="50%"><img src="docs/img/noite.jpg" alt="Rua de Porto Tauá à noite"></td></tr>
<tr><td><img src="docs/img/casa_hera.jpg" alt="Casa tomada por hera"></td><td><img src="docs/img/fauna.jpg" alt="Corço, raposa e coelho"></td></tr>
</table>

---

## O jogo

O sobrevivente acorda sem nada numa região costeira de floresta temperada, com serra nevada ao fundo. Esta versão se concentra em três coisas: **o mapa, o personagem e a sensação de se mover e atirar**. Coleta, infectados e missão existem no código, mas estão desligados até essa base ficar boa.

<table>
<tr>
<td width="50%"><img src="docs/img/vila.jpg" alt="Vila"><br><sub>Santo Amaro: casas que abrem, com móveis dentro</sub></td>
<td width="50%"><img src="docs/img/mata.jpg" alt="Mata"><br><sub>Mata de abetos com folhosas de outono</sub></td>
</tr>
<tr>
<td><img src="docs/img/barra_funda.jpg" alt="Barra Funda"><br><sub>Barra Funda</sub></td>
<td><img src="docs/img/vale.jpg" alt="Cruz Alta"><br><sub>Cruz Alta</sub></td>
</tr>
<tr>
<td><img src="docs/img/farol.jpg" alt="Farol das Almas"><br><sub>Farol das Almas</sub></td>
<td><img src="docs/img/aerodromo.jpg" alt="Aeródromo"><br><sub>Aeródromo, com armazéns e helicóptero caído</sub></td>
</tr>
<tr>
<td><img src="docs/img/armazem.jpg" alt="Interior de armazém"><br><sub>Interior de armazém</sub></td>
<td><img src="docs/img/terceira_pessoa.jpg" alt="Terceira pessoa"><br><sub>Terceira pessoa (tecla V)</sub></td>
</tr>
</table>

### O que já funciona

| Sistema | Resumo |
|---|---|
| **Mundo** | 1.536 × 1.536 m, 10 lugares com nome, 249 construções, 23 estradas, 3 abrigos enterrados, 28 mil árvores e plantas grandes. |
| **Casas** | 12 modelos abrem e têm cômodos mobiliados. Um teste percorre o caminho até cada porta. |
| **Personagem** | Primeira e terceira pessoa com o mesmo corpo. Peças separadas: camiseta, calça, mochila, colete e luva (tecla B). |
| **Movimento** | Captura de movimento misturada por velocidade e direção, giro no lugar, agachar, pular, passar por cerca, pé preso no chão. |
| **Armas** | AK, Mosin com luneta e revólver: mira real, coice, queda da bala, ferrolho e som em camadas. |
| **Clima** | 12 tipos de luz, chuva, névoa e vento, trocáveis durante o jogo. |
| **Opções (F2)** | 4 níveis de qualidade e ajustes separados de resolução, serrilhado, vegetação, distância, imagem, controles e som. |
| **Administrador (F1)** | Entrega de armas e itens, voo livre (F3), atalhos do mapa e proteções para teste. |

<table>
<tr>
<td width="50%"><img src="docs/img/menu_graficos.jpg" alt="Menu de gráficos"></td>
<td width="50%"><img src="docs/img/luzes.jpg" alt="Seis tipos de luz na mesma casa"></td>
</tr>
</table>

### O mapa

<div align="center"><img src="docs/img/mapa.jpg" alt="Mapa do DAYONE 2.0" width="620"></div>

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

---

## Engenharia

### 1. Luz de estúdio numa placa que não faz luz

Na GT 730, o material padrão da engine com sombra em tempo real gasta 8,3 ms, metade do quadro. A saída foi calcular a luz antes: o Blender separa **sol direto, céu e rebote** em três canais, e um shader próprio de um passe os recombina. Como os canais são separados, cor e força do sol e do céu mudam ao vivo sem recalcular nada. O limite é que **o lado da sombra é fixo**.

### 2. O gargalo eram os triângulos

Baixar a resolução quase não mudava o tempo do quadro. Contando triângulos por família de objeto, o orçamento ficou em cerca de **260 mil na tela**. Daí saíram três níveis de malha para as casas, abetos de meia distância, árvores distantes em cartões de 8 vistas e serra dividida em fatias.

### 3. Resolução que se ajusta sozinha

O mundo é desenhado num quadro menor e ampliado por um shader que alisa as bordas no mesmo passe. A escala varia com a folga da placa. A interface fica sempre em resolução cheia.

### 4. Pé que não patina

O pé de apoio fica preso ao ponto onde pisou, com correção limitada conforme a velocidade. O escorregão mediano caiu de 0,18 para 0,00 m/s ao andar. No passo lateral ainda há picos.

### 5. Mapa feito por scripts, em ordem fixa

`tools/world.py` gera o mundo e uma sequência de scripts nivela ruas, assenta alicerces, abre rampas, mobilia casas e retira objetos que tampam portas. `tools/entradas.py` reprova porta enterrada, degrau acima de 38 cm e barranco até a rua.

### 6. Testes que jogam

`tools/play.sh` abre o jogo real e envia teclado e mouse: anda pelas rotas, entra nas casas, pula cercas, abre menus, fotografa e mede cada quadro.

---

## Medições

Máquina: i7-3770, 16 GB, GeForce GT 730. Oito pontos do mapa, luz de dia, sem redução automática de resolução. A tabela mostra o pior e o melhor ponto.

| Qualidade | 1600 × 900 |
|---|---|
| Ultra | 19 a 30 FPS, média 24 |
| Alta | 23 a 36 FPS, média 31 |

A partir da 2.2 a prioridade é a imagem, com média de 30 FPS neste computador. O pior ponto é a mata fechada.

| Teste | Resultado |
|---|---|
| Entradas verificadas | 307, nenhuma reprovada |
| Construções com acesso a pé | 245 de 245 |
| (2.2) Casas em que o teste entrou de verdade | 12 de 12 modelos |
| (2.2) Mãos em primeira pessoa | três armas e mãos vazias, sem mão do avesso nas fotos |
| (2.2) Saltos sobre cercas e barreiras | um salto falhou uma vez e passou na repetição; os outros passaram |

---

## Problemas conhecidos

- Em Ultra, os pontos com mata fechada ficam perto de 20 FPS em 1600 × 900.
- Não há nada do lado de fora da muralha.
- A sombra da muralha no chão é mais curta do que seria de verdade, para não cobrir casas com luz já calculada.
- A muralha deste repositório usa só texturas CC-BY; a da versão completa usa também materiais Megascans e fica um pouco diferente dos prints.
- Recarregando o AK em 3ª pessoa, a mão esquerda encosta no carregador mas não o envolve. Correndo com o Mosin, o cotovelo ainda dá pequenos saltos.
- Andando devagar de lado, o pé ainda escorrega.
- Dirigir ainda não existe.
- Este repositório não traz as animações nem os tecidos escaneados Fab Standard: usa movimentos livres e mais simples no lugar, a roupa aparece sem a trama fina e o Quantum fica de fora.
- Moscas e poeira dentro das casas quase não se notam; estrelas fracas.
- A terra dos montes estica a textura de perto.
- Igreja e farol não abrem. Os animais têm textura simples de perto.

---

## Como rodar

```bash
git clone --single-branch --branch v2.7 https://github.com/SRNOFACEXXXX/DAYONE-Survival-Godot.git
```

1. Instale o **Godot 4.7.1**.
2. Complete os itens de [`docs/ASSETS_FALTANTES.md`](docs/ASSETS_FALTANTES.md). Sem eles o jogo abre e o mapa funciona, mas incompleto: três armas e alguns modelos têm licença que proíbe redistribuir o arquivo.
3. Abra `game/project.godot` e espere a importação.

| Tecla | Ação |
|---|---|
| W A S D, Shift, Ctrl, Espaço | andar, correr, agachar, pular ou passar por cerca |
| Shift + direção + Espaço | rolar |
| Z / Q / Alt | deitar / inclinar na quina / olhar em volta |
| E | escada, porta e outras interações |
| 1 / 2 / 3 | Mosin / AK / revólver |
| Mouse | olhar, atirar, mirar |
| V / B | trocar de câmera / trocar as peças de roupa |
| F1 / F2 / F3 | administrador / opções / voo livre |
| F4 / F5 | congelar o mundo / criar itens, objetos e monstros |

## Estrutura

| Pasta | O que tem |
|---|---|
| `game/src` | código do jogo |
| `game/s` | shaders |
| `game/a` | modelos, texturas e sons |
| `game/w` | mundo gerado: relevo, luz assada, posições |
| `tools` | geração do mapa, conversão de modelos, luz e testes |

## Créditos e licenças

Autores, licenças e páginas de origem em [`docs/CREDITOS.md`](docs/CREDITOS.md). Cada modelo mantém a licença do seu autor.

Desenvolvido por SRNOFACEXXXX com agentes de IA (Claude) na programação e na conversão de assets.
