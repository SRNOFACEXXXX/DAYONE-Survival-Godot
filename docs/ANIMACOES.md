# Sistema de movimento do DAYONE

## Como o jogo escolhe a animação
Código: `game/src/movimento.gd` (decisão e ações), `corpo.gd` (pose, mãos, amortecimento), `clipes.gd` (leitura dos clipes).

| Tecla | Situação | O que acontece | Clipe |
|---|---|---|---|
| W A S D | chão | anda para onde pede | mistura de 8 direções (100STYLE, Quaternius) |
| Shift + direção | chão | trota e, em frente, dispara até 5,4 m/s | `sprint` por cima do trote, mesmo passo |
| Shift + direção + Espaço | sem obstáculo | rola nessa direção e sai correndo | `rola_f fe e te t td d fd` |
| Espaço (ou Shift + W + Espaço) | cerca, mureta, janela na frente | transpõe sem perder a velocidade | transposição com mão apoiada |
| Espaço | parado ou andando | pula | `pulo` |
| E | escada de parede | agarra; W sobe, S desce, Shift acelera, Espaço solta | `escada`, `sobe_beira` |
| E | porta | empurra com a mão; a folha abre para o outro lado | mão levada ao puxador |
| água funda | parado / W / Shift + W | boia / nado de peito / crawl | `boia`, `nada_peito`, `nada_f` |
| Alt (segurar) + mouse | qualquer | câmera gira em volta, corpo segue o rumo | cabeça acompanha até o limite |
| Q (segurar) | perto da ponta da parede | encosta de costas e espia pelo lado livre | `parede`, `parede_e` |
| Q + botão direito | encostado | sai um passo, mira; soltar volta | postura de mira |
| 1 2 3 | com arma | guarda uma e saca a outra | trajeto por cima do ombro / cintura |
| Ctrl, Z | chão | agacha, deita | 100STYLE, Quaternius |
| morte | deitado / agachado ou ferimento leve / tiro forte / resto | corpo cai, arma escapa da mão | `morre_chao`, `morre_joelho`, `morre_tiro`, `morre_costas` |

**Sem corte seco:** toda troca guarda a diferença entre a pose antiga e a nova, e a velocidade de cada osso, e dissolve isso em 0,16 a 0,5 s.
**Embalo:** rolar, saltar cerca e cair saem com a velocidade que tinham.
**Verificação:** `fluidez NOME SEG` no roteiro de teste mede o tranco de cada osso; `folha` tira os quadros.

## Clipes no jogo
`w/mov_<personagem>_livre.bin` (licença aberta, vai ao público) e `_fab.bin` (Fab Standard, só na versão completa; sem ele entra o substituto da tabela `ALT`).

| Clipe | Origem |
|---|---|
| rola_* (8) | Dynamic Falling & Rolling, DZTFIX (Fab 68aca290) |
| sprint, morre_tiro, morre_joelho, morre_chao, dirige | clipes avulsos do Fab c37f0fd7, a62ff902, 6fb7ce04, 34d75ecb, d1194908 |
| parede, porta, sobe_beira, levanta_chao, pega_chao | Motifect (Fab 021d0450 e bea29cd8). **Movimento gerado por IA**, segundo a própria loja |
| espera (parado de mãos livres) | 59 Crowd Idle Motion Capture, Vernac Studios, CC-BY (Fab 420af4f1) |
| freia, arranca, vira180 | Movement & Mobility, 10 clipes (Fab c0716f87) |
| nada_f, nada_peito, escada | CMU Mocap |
| rola_l, sprint_l, morre_costas, sobe_1m, boia, porta_l, apanha | Universal Animation Library 1 e 2, Quaternius, CC0 |

Convertidos e ainda sem uso no jogo: `dirige` (não há carro dirigível), `freia`, `arranca`, `vira180`, `levanta_chao`, `pega_chao`, `apanha`, `apanha_cab`.

## Prateleira (convertidos em src_assets, prontos para virar clipe)
Agachado andando nas 8 direções e sentado com arma (Modern Gun Shooting, aec2f77f), recarga e tiro de AK em primeira pessoa (b22749a4, 38da8f1e), rastejar, escada de degrau, sentar, beber, comer, acenar, carregar caixa, tropeçar, varrer (Motifect); cortar lenha, plantar, regar, lampião, soco, faca (Quaternius).

## Garimpo no Fab (25/12/2026): 153 anúncios gratuitos lidos
**Melhores avaliados que não dá para usar aqui**
- Dono não permite uso com IA: MoCap Online (64c53af0), Free Animation Library (481ef75b), Game Animation Sample da Epic (880e319a) e cópias (259f8545), Lyra (ada3c1dd), uma cópia do Advanced Locomotion System (d366bdfa; o original, ef9651a4, permite), 7bf0a63b, e6de87b1.
- Só em formato do Unreal: ActorCore (4776b9fa), RamsterZ (9319491d), First Person Rifle (ceee0b8a), AKS74U (75e66639), escada (b195889b), portas (db51ee37), poses de dedo (270419de), MC Sample (fba58a40), mortes (5aab4fdc).
- Origem duvidosa: 1700 animações (509f8c0a, tem material do projeto da Epic dentro) e 29247b68.
**Guardar arma nas costas:** nenhum pacote gratuito com fbx tem esse movimento. Foi feito aqui, por trajeto e braço calculado.

**Segunda rodada, todos os movimentos:** 45 buscas, 127 anúncios, 63 liberados e com fbx ou glb. Entrou `espera`. O Run like hell chegou a entrar como corrida de ferido, mas saiu: o tronco ficava torto. O `sprint` atual ganhou do Run like hell na comparação (tronco e braços mais firmes).

**Elenco (25/12/2026, 2.4.1):** um personagem só, `vigia` (Sketchfab, CC-BY). Elias e os outros foram reprovados pelo dono e saíram do menu. Refazer um personagem: `tools/refaz_pers.sh nome`. Conferir armas nas costas: `tools/costas.sh nome`.

## Base de movimento da 2.5: Advanced Locomotion System V4
- Fonte: Advanced Locomotion System V4, Longmire Locomotion (Fab ef9651a4, na biblioteca do dono, uso com IA permitido). Arquivos lidos sem o Unreal: `tools/uasset.py` → `tools/als_npz.py` → `tools/als_clips.py <personagem>` → `game/w/als_<personagem>.bin`. Não vai para o repositório público; sem ele o jogo usa a mistura antiga.
- `game/src/als.gd`: mistura de seis direções, agachado, poses de arma calma/pronta/mira e varredura de mira por ângulo. O pacote inteiro está em uso (pedido do dono, 25/12/2026): trote e disparada, braços da corrida com fuzil, paradas pelo pé de apoio, girar no lugar em pé, pulo andando e correndo pelo pé de apoio, queda, chegada leve e pesada, rolamento, subir 1 m e 2 m, levantar, fuzil M4A1 e pistola com uma mão.
- O ALS não tem: pular cerca fina, deitar e rastejar, nadar, escada de mão. Esses seguem com os clipes do Fab já citados acima.
- Girar: o corpo segue o clipe do ALS e os pés seguem `planta()`; só com o clipe as canelas chegavam a 4 cm uma da outra. Agachado, só `planta()`.
- `tools/pega.py <personagem> [arma] -f folha.jpg`: fecha os dedos na arma até encostar → `game/w/pega_<personagem>.json`.
- Provas: `tools/armas.sh`, `vibra.sh` (tremida), `pesc.sh` (ombro e pescoço), `ombros.sh`, `perto.sh`; `P=quantum` troca o personagem.
- Lição: `if a: x; if b: y; return` numa linha só em GDScript põe o `return` dentro do segundo `if`. Isso resolvia o braço duas vezes em quadros alternados e fazia a mão tremer.
