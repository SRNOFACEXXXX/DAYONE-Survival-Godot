<div align="center">

<img src="docs/img/capa28.jpg" alt="DAYONE: sobrevivente atirando à noite, com a lanterna ligada, no monstro do ferrão" width="100%">

![Godot](https://img.shields.io/badge/Godot-4.7.1-478CBF?logo=godotengine&logoColor=white)
![Renderer](https://img.shields.io/badge/renderer-Compatibility%20(OpenGL%203.3)-lightgrey)
![Meta](https://img.shields.io/badge/alvo-30%20FPS%20em%20GT%20730-brightgreen)
![Status](https://img.shields.io/badge/status-2.9.0--beta-orange)

**Sobrevivência em mundo aberto, num vale cercado por uma muralha.**<br>
De dia você anda pela mata e pelas vilas. À noite os portões abrem.

[Novidades](#novidades-da-29) · [O sobrevivente](#o-sobrevivente-homem) · [O inventário](#o-inventário) · [A sobrevivente](#a-sobrevivente) · [A criatura](#a-criatura) · [O vale](#o-vale) · [Engenharia](#engenharia) · [Rodar](#como-rodar) · [Versões anteriores](docs/HISTORICO.md)

</div>

> **TL;DR (EN)** — DAYONE 2 is an open-world survival game in **Godot 4.7.1**, built to run on weak hardware (30+ FPS at 1600×900 on a GeForce GT 730). Screenshots show the full build; this repository holds the source and every asset whose licence allows redistribution. See [ASSETS_FALTANTES.md](docs/ASSETS_FALTANTES.md).

## Novidades da 2.9

| Área | O que mudou |
|---|---|
| **Novo personagem** | O Sobrevivente (homem), modelado para o jogo: boné, camiseta, calça cargo, coldre na perna e mochila de trilha. Dá para alternar entre ele e a Sobrevivente no menu F5. |
| **Inventário** | Tela nova no Tab, em quadradinhos: cada item ocupa seu tamanho, gira com Espaço e tem peso. O chão perto do jogador usa a mesma grade. |
| **Aba Personagem** | O personagem ao vivo, com o estado do corpo e cada peça de roupa como um botão. |
| **Estado do corpo** | Vida, água, comida, energia e temperatura no canto inferior esquerdo; munição no direito. |
| **Itens** | Machadinha, faca, corda, fita, isqueiro, fósforo, bússola, lanterna, pano e comprimidos. |

---

## O sobrevivente (homem)

<table>
<tr>
<td width="50%"><img src="docs/img/v29_homem_frente.jpg" alt="De dia, com o AK"><br><sub>De dia, com o AK</sub></td>
<td width="50%"><img src="docs/img/v29_homem_perto.jpg" alt="De perto"><br><sub>De perto</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/img/v29_homem_costas.jpg" alt="Mochila e fuzil nas costas"><br><sub>Mochila e fuzil nas costas</sub></td>
<td width="50%"><img src="docs/img/v29_homem_revolver.jpg" alt="Revólver com uma mão"><br><sub>Revólver com uma mão</sub></td>
</tr>
</table>

---

## O inventário

<img src="docs/img/v29_inventario.jpg" alt="Tela do inventário, com o chão à esquerda, o personagem no meio e os recipientes à direita" width="100%">

<table>
<tr>
<td width="50%"><img src="docs/img/v29_girando.jpg" alt="Espaço gira o item na mão"><br><sub>Espaço gira o item na mão</sub></td>
<td width="50%"><img src="docs/img/v29_mapa.jpg" alt="Aba do mapa"><br><sub>Aba do mapa</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/img/v29_personagem_homem.jpg" alt="Aba Personagem, com o homem"><br><sub>Aba Personagem, com o homem</sub></td>
<td width="50%"><img src="docs/img/v29_personagem_mulher.jpg" alt="Aba Personagem, com a Sobrevivente"><br><sub>Aba Personagem, com a Sobrevivente</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/img/v29_mochila.jpg" alt="Clicar em uma peça aproxima a câmera"><br><sub>Clicar em uma peça aproxima a câmera</sub></td>
<td width="50%"><img src="docs/img/v29_jogo.jpg" alt="Estado à esquerda, munição à direita"><br><sub>Estado à esquerda, munição à direita</sub></td>
</tr>
</table>

Botão direito pega do chão ou joga fora. Dois cliques usam o item ou põem a arma na mão. As teclas 4 a 8 são do jogador. Acima de 40 kg ele não corre.

---

## A sobrevivente

<table>
<tr>
<td width="50%"><img src="docs/img/v28_frente.jpg" alt="De dia, com o AK"><br><sub>De dia, com o AK</sub></td>
<td width="50%"><img src="docs/img/v28_rosto.jpg" alt="De perto"><br><sub>De perto</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/img/v28_costas.jpg" alt="Armas guardadas nas costas"><br><sub>Armas guardadas nas costas</sub></td>
<td width="50%"><img src="docs/img/v28_corre.jpg" alt="Correndo"><br><sub>Correndo</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/img/v28_mira.jpg" alt="Mirando"><br><sub>Mirando</sub></td>
<td width="50%"><img src="docs/img/v28_deitada.jpg" alt="Deitada"><br><sub>Deitada</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/img/v28_revolver.jpg" alt="Revólver com uma mão"><br><sub>Revólver com uma mão</sub></td>
<td width="50%"><img src="docs/img/v28_tarde.jpg" alt="Fim de tarde na vila"><br><sub>Fim de tarde na vila</sub></td>
</tr>
</table>

---

## A criatura

<img src="docs/img/v28_monstro.jpg" alt="Monstro do ferrão encarando a sobrevivente sob a lanterna" width="100%">

<table>
<tr>
<td width="50%"><img src="docs/img/v28_tiro.jpg" alt="Tiro à distância, sob a lanterna"><br><sub>Tiro à distância, sob a lanterna</sub></td>
<td width="50%"><img src="docs/img/ferrao_luta.jpg" alt="Cabeça aberta, atacando"><br><sub>Cabeça aberta, atacando</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/img/sangue27.jpg" alt="O sangue esguicha e deixa rastro"><br><sub>O sangue esguicha e deixa rastro</sub></td>
<td width="50%"><img src="docs/img/horda27.jpg" alt="Horda saindo do portão"><br><sub>Horda saindo do portão</sub></td>
</tr>
</table>

Sai pelos portões à noite, fareja, espreita e sobe em paredes. Tiro abre ferida e arranca perna, presa, pétala ou ferrão, e isso muda como ele luta.

---

## O vale

<table>
<tr>
<td width="50%"><img src="docs/img/v28_cidade.jpg" alt="A vila e a muralha"><br><sub>A vila e a muralha</sub></td>
<td width="50%"><img src="docs/img/v28_vale.jpg" alt="O vale cercado"><br><sub>O vale cercado</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/img/v28_mata.jpg" alt="Mata fechada"><br><sub>Mata fechada</sub></td>
<td width="50%"><img src="docs/img/muralha_norte.jpg" alt="A muralha coberta de hera"><br><sub>A muralha coberta de hera</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/img/barra_funda.jpg" alt="Barra Funda"><br><sub>Barra Funda</sub></td>
<td width="50%"><img src="docs/img/farol.jpg" alt="Farol das Almas"><br><sub>Farol das Almas</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/img/aerodromo.jpg" alt="Aeródromo"><br><sub>Aeródromo</sub></td>
<td width="50%"><img src="docs/img/armazem.jpg" alt="Interior de armazém"><br><sub>Interior de armazém</sub></td>
</tr>
</table>

### O mapa

<div align="center"><img src="docs/img/mapa.jpg" alt="Mapa do DAYONE 2.0" width="620"></div>

---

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
| 2.7.0-beta (27/12/2026) | ramo `v2.7` | Mais sangue, balas traçantes, mira em terceira pessoa, congelar o mundo, criar peças e horda de 15 |
| 2.8.0-beta (30/12/2026) | ramo `v2.8` | A Sobrevivente, três tamanhos de monstro em bando, ciclo de 30 noites e otimização |
| **2.9.0-beta** (30/12/2026) | este ramo, `v2.9` | Novo personagem masculino e inventário em quadradinhos |

A 1.0 e a 2.x têm históricos separados. Nada da 1.0 foi alterado.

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

### 7. Não desenhar o que está escondido (2.8)

Casas, morros e a muralha viram uma malha simples de oclusão. O que fica atrás deles nem chega à placa. Comparando a imagem com e sem o corte em cerca de 190 pontos perto das casas, só uns 3 mostraram diferença, em frestas pequenas.

### 8. Personagem com dois níveis de detalhe (2.8)

Até 1,5 m entra a malha de perto; além disso, uma com pouco mais da metade dos vértices. Pelos olhos, o tronco só é desenhado quando aparece. A opção "Personagem de perto" devolve o modelo inteiro.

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

- Na mata fechada em Ultra, 1600 × 900, a GT 730 fica perto de 26 a 30 FPS.
- Não há nada do lado de fora da muralha.
- A sombra da muralha no chão é mais curta do que seria de verdade, para não cobrir casas com luz já calculada.
- A muralha deste repositório usa só texturas CC-BY; a da versão completa usa também materiais Megascans e fica um pouco diferente dos prints.
- Recarregando o AK em 3ª pessoa, a mão esquerda encosta no carregador mas não o envolve. Correndo com o Mosin, o cotovelo ainda dá pequenos saltos.
- Andando devagar de lado, o pé ainda escorrega.
- Dirigir ainda não existe.
- Criação, Baú e Tarefas ainda são abas vazias. Trocar de roupa pelo inventário ainda não existe, e várias ferramentas ainda não têm uso.
- A temperatura do corpo muda com a noite e a chuva, mas ainda não causa dano.
- No homem, o punho direito dobra um pouco demais segurando o AK, e a barba fica pontilhada bem de perto.
- Este repositório não traz a Sobrevivente, o Sobrevivente (homem), o Quantum, as animações nem os tecidos escaneados: o personagem que abre é o vigia, com movimentos livres mais simples. As fotos desta página são da versão completa.
- O combate em bando ainda está em ajuste: os monstros morrem rápido com o AK, e mordida, pontos fracos e os tamanhos de 5 e 7,5 m ainda não passaram por teste completo.
- A escalada falha em parte das construções.
- Moscas e poeira dentro das casas quase não se notam; estrelas fracas.
- A terra dos montes estica a textura de perto.
- Igreja e farol não abrem. Os animais têm textura simples de perto.

---

## Como rodar

```bash
git clone --single-branch --branch v2.9 https://github.com/SRNOFACEXXXX/DAYONE-Survival-Godot.git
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
| F | lanterna |
| Tab / M | inventário / mapa |
| 4 a 8 | acesso rápido (você escolhe os itens) |
| Espaço, botão direito, dois cliques (no inventário) | girar / pegar ou largar / usar |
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
