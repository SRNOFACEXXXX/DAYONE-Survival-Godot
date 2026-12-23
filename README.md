<div align="center">

<img src="docs/img/barreira.jpg" alt="Barreira militar na entrada da Base Aérea 14" width="100%">

# DAYONE 2.1

![Godot](https://img.shields.io/badge/Godot-4.7.1-478CBF?logo=godotengine&logoColor=white)
![Renderer](https://img.shields.io/badge/renderer-Compatibility%20(OpenGL%203.3)-lightgrey)
![Meta](https://img.shields.io/badge/meta-60%20FPS%20em%20GT%20730-brightgreen)
![Status](https://img.shields.io/badge/status-2.1.0--beta-orange)

**Sobrevivência em mundo aberto, refeita do zero.**<br>
Floresta fria, vilas abandonadas, uma base militar e um aeródromo. Feito para rodar em PC fraco.

[O jogo](#o-jogo) · [Novidades da 2.1](#novidades-da-21) · [O que mudou da 1.0](#o-que-mudou-da-10-para-a-20) · [Engenharia](#engenharia) · [Medições](#medições) · [Problemas conhecidos](#problemas-conhecidos) · [Rodar](#como-rodar)

</div>

> **TL;DR (EN)** — DAYONE 2.0 is a ground-up rebuild of the open-world survival game in **Godot 4.7.1**. Photoscanned and CC-BY models, lighting baked in Blender Cycles, custom one-pass shaders and a 1.5 km map, targeting **60 FPS at 1600×900 on a GeForce GT 730**. This branch holds the source and every asset whose licence allows redistribution; [ASSETS_FALTANTES.md](docs/ASSETS_FALTANTES.md) lists the rest.

## Linha do tempo

| Versão | Onde está | O que é |
|---|---|---|
| 1.0 (pré-alfa 0.1.1) | ramo [`main`](https://github.com/SRNOFACEXXXX/DAYONE-Survival-Godot/tree/main) | Ilha low poly, zumbis, craft, veículos |
| 2.0.0-beta (23/12/2026) | ramo `v2.0` | Mundo, luz, personagem e movimento refeitos |
| **2.1.0-beta** (23/12/2026) | este ramo, `v2.1` | Personagens e animações novos, visual pós-apocalíptico, luz noturna, fauna |

A 1.0 e a 2.x têm históricos separados. Nada da 1.0 foi alterado.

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

Máquina: i7-3770, 16 GB, GeForce GT 730, 1600 × 900, qualidade Alta com resolução automática. As duas versões foram medidas em sequência, com outros programas usando a placa.

| Lugar | 2.0 | 2.1 |
|---|---|---|
| Mata | 17,6 ms | 18,1 ms |
| Rua de Porto Tauá | 16,0 ms | 17,4 ms |
| Sítio do Ipê | 21,7 ms | 21,9 ms |

A 2.1 custa até 1,4 ms a mais por quadro. Nesta medição **nenhuma das duas manteve 60 FPS** (seriam 16,6 ms); com a máquina livre, a 2.0 havia chegado a 60 na maioria dos lugares. A 2.1 ainda precisa ser medida nessa condição.

| Teste | Resultado |
|---|---|
| Entradas verificadas | 307, nenhuma reprovada |
| Casas em que o teste entrou de verdade | 12 de 12 modelos |
| Saltos sobre cercas e barreiras | todos passaram |

---

## Problemas conhecidos

- 60 FPS ainda não confirmados na 2.1.
- Andando devagar de lado, o pé ainda escorrega.
- Numa casa de Barra Funda o teste automático não conseguiu subir a escada da porta.
- Igreja e casas de madeira ainda sem hera. Igreja e farol não abrem.
- Bordas serrilhadas em folhas quando a resolução automática baixa.
- Os animais têm textura simples de perto.

---

## Como rodar

```bash
git clone --single-branch --branch v2.1 https://github.com/SRNOFACEXXXX/DAYONE-Survival-Godot.git
```

1. Instale o **Godot 4.7.1**.
2. Complete os itens de [`docs/ASSETS_FALTANTES.md`](docs/ASSETS_FALTANTES.md). **Sem eles o jogo não abre completo:** o personagem, três armas e alguns modelos têm licença que proíbe redistribuir o arquivo.
3. Abra `game/project.godot` e espere a importação.

| Tecla | Ação |
|---|---|
| W A S D, Shift, Ctrl, Espaço | andar, correr, agachar, pular ou passar por cerca |
| Mouse | olhar, atirar, mirar |
| V / B | trocar de câmera / trocar as peças de roupa |
| F1 / F2 / F3 | administrador / opções / voo livre |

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
