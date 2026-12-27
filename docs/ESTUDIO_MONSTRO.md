# Estúdio do monstro (ferrão, 4 m)
Abrir: `Estudio do monstro.bat` (projeto Godot separado em `estudio/`, sempre noite).
Refazer movimentos: `python tools/anima_ferrao.py escultor/ferrao/modelo/tam4.glb estudio/m/ferrao.glb` (tamanho vem de `tools/esc_escala.py ... 4`).
Conferir chão e patinação: `python tools/confere_mov.py estudio/m/ferrao.glb [clipes]`. Filmar: `bash tools/estudio.sh importa fps=25 filme=clipe:giro:altura:distância,...` e `tools/folha_mov.sh`.
`ferrao.json` traz duração, laço, velocidade (m/s) e deslocamento de cada clipe, para o jogo usar.
A escalada é gravada para o perfil da c_fazenda. No jogo, para subir em qualquer casa, a mesma conta (corpo segue a parede, pata procura apoio) precisa rodar ao vivo.
Não publicar `estudio/m` nem `estudio/casa`: têm textura do Fab.

## No jogo
Cérebro e corpo em `game/src/monstro.gd`, bando em `bando.gd`, sangue e pedaços em `gore.gd`, fogo do disparo em `fx.gd`. Quanto cada parte aguenta: `corte_de`.
Sons: `tools/som_monstro.py` (rosnado = `batidas`: pancadas graves separadas). Testes: `shots/monstro/duelo.sh` (luta em texto), `volta.sh` (volta ao portão), `filme.sh` (vídeo com som).
