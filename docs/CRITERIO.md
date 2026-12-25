# Critério de entrada (vale para tudo que entra no jogo)
Reprovou em um item: corrige ou não entra. "Melhor que antes" não é aprovação.
1. **Referência ao lado:** comparar a captura do jogo com a imagem de `docs/refs` mais próxima. Parece do mesmo mundo?
2. **Perto, médio e longe:** 1,5 m, 10 m e 50 m, no sol e na sombra. Sem preto chapado, plástico, textura borrada ou malha quebrada.
3. **Padrão das armas:** tem a mesma qualidade das armas do Fab? Se fui eu que modelei e não tem, procurar no Fab.
4. **Encaixe:** não flutua, não afunda, escala certa ao lado do personagem, combina com lugar e época.
5. **Repetição:** o mesmo modelo não aparece várias vezes na mesma vista sem variação.
6. **Custo:** medir FPS depois de pôr; meta 60.
7. **Dono:** mostrar o defeito junto com o acerto; nunca chamar de pronto o que tem defeito conhecido.

8. **Massinha:** depois de converter, rodar `python tools/massinha.py nome` (acima de ~12% em peça reta = normal torta, refazer com `tools/bl_normais.py`) e `bash tools/curadoria.sh` (foto de todos os tipos na altura do olho) e OLHAR.
9. **Gerado por IA disfarçado:** abrir o arquivo; objeto/material com nome tripo, meshy, rodin etc. = fora, mesmo sem aviso na loja.

10. **Entradas e relevo:** mudou mapa, casa ou terreno? `bash tools/mapa.sh` (assenta tudo e roda `tools/entradas.py` + o comando `acessos` no jogo). Reprova: porta enterrada, degrau acima de 38 cm, barranco até a rua, objeto no ar, enterrado ou tampando a porta.

## Curadoria de 2026-12-23, 09:45
- [x] Casas, ônibus e carros com sombra torta (normais herdadas): 23 modelos refeitos.
- [x] Alambrado preto opaco; esportivo; barco, sacos de areia e cruzes modelados por mim.
- [x] Objetos pequenos quase pretos (sombra de contato pesada demais); banco repetido em toda casa.
- [x] Prédios meus trocados pelo Fab: 16 casas, 5 alojamentos, 2 igrejas, 2 serrarias, bar e farol.
- [ ] Torre de controle: nada aproveitável no Fab grátis em 10 buscas (2026-12-23); continua a minha.
- [ ] Faixa preta no pé das paredes desses prédios; picape escura; pedra saindo da encosta; barraca aberta torta.

## Reprovados (revisão de 2026-12-23)
- [x] Hangar bege: saiu; no lugar, barracas de lona em fila.
- [x] Fachada antiga: de 57 para 12 cópias, com pelo menos 42 m entre elas.
- [x] Ruas e calçadas onduladas (tools/ruas.py) em Porto Tauá e Barra Funda.
- [ ] Casa de tijolo com vão escuro embaixo.
- [ ] Posto de gasolina modelado por código: buscar no Fab.
- [x] Pinheiros escurecidos (falta fechar a copa).
- [ ] Barraca do quartel quase preta.

## Distância até as referências (comparado em 2026-12-23)
- [x] Pinheiro: nas refs é verde-escuro quase preto, copa fechada e irregular. O nosso é claro e ralo.
- [x] Beira de estrada e quintal: nas refs há mato, folha seca, cerca, tralha e carro largado. O nosso está vazio e limpo.
- [ ] Vizinhança: casas de madeira escura com quintal e árvores entre elas (cidade_casa). A nossa é um corredor de fachadas claras coladas.
- [x] Montanhas: serra larga, com neve/rocha e névoa em camadas (fp_vale, fp_serraria). As nossas são picos pontudos e chapados.
- [x] (tecla B troca o conjunto) Personagem: nas refs tem mochila, luva, colete, chapéu. O nosso só tem roupa básica (nascer básico está certo; faltam as peças).
- [x] Quartel: barracas (faltam galpões) de lona verde-escura em fila (tp_base), no lugar do hangar bege.

## Movimento (2.4)
- [ ] Mudou corpo, roupa, arma ou clipe? `costas.sh` nos quatro, `saque.sh` nas três armas, `cercas.sh`, `pulos.sh`, `mov.sh`, `maos.sh`.
- Reprova: arma dentro do corpo, junta que gira mais de ~60° num quadro ao guardar ou sacar, pé fora do chão, câmera dentro do corpo.
