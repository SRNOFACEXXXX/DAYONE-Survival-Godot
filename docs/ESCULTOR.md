# Escultor 3D no DAYONE (fonte da verdade; 1 linha por fato)
Ferramenta de FelisbertoJPG (MIT), cópia em `.tools/escultor-3d`, versão 961bbbb de 26/12/2026. Desenho -> receita em JavaScript -> .glb. KIT = `.tools/escultor-3d/plugins/escultor-3d/kit`. Nunca escrever dentro dela.
Lido o código das ferramentas: serve páginas só em 127.0.0.1, abre o Chrome sem janela e chama o ffmpeg; nada vai para fora.
Programas prontos (portáteis, em `.tools/dl_node` e `.tools/dl_ffmpeg`): `source tools/esc_env.sh` dá $NODE, $KIT e FFMPEG.
Rodado em 26/12: frasco 5 s, cogumelo com esqueleto 37 s (PNG 42 s), fotos 4 s, a grade acusou o erro plantado de 14%, `conferir.mjs` "Tudo certo" em 100 s.
**Godot 4.7.1 recusa o .glb padrão (WebP): falta KHR_mesh_quantization. Entregar sempre com `--textura png`** (sem extensões; ainda não confirmado no Godot).
Dono, 26/12: nenhum teste no Godot nem de modelo até ele mandar as artes.

## O que já combina com o nosso método
Quem faz não julga; medir antes de achar; forma antes da tinta; no máximo 3 consertos por volta; caderno de erros e acertos.

## Economia de tokens (nosso método aplicado a ele)
1. **Um escultor só por peça**, continuado por mensagem. Os cadernos do kit (17,5 KB) são lidos uma vez, não a cada volta.
2. **Juiz lê só** o texto dele, JURI.md, o desenho e a folha. Nunca a receita.
3. **Uma imagem por volta:** a folha com desenho | modelo nas 3 vistas. Recorte ampliado só da parte reprovada.
4. **Saída curta:** da grade, só as linhas acima da tolerância; registro completo vai para arquivo.
5. **Números antes de juiz:** grade e simetria fecham primeiro; juiz não é chamado para o que a conta já acusa.
6. **Leve no caminho, completo no portão:** um juiz (olho do dono) nas voltas; os três só para travar a forma e na entrega.
7. **Refazer só a parte mexida:** `--guarda` + `--refaz`; malha com `passo` grosso (x2) até a proporção fechar, fina só no fim.
8. **Contas pesadas em segundo plano**, uma de cada vez com o jogo (`tools/trava.sh`).
9. **Técnica pronta primeiro** (mao, rosto, cabelo, pano, capuz, pesos); ler só o alto do arquivo.
10. **Estado em arquivo:** CAMINHO.md, recados.md e placar.json; nunca na conversa.
11. Uma volta inteira sem subir a nota: parar e mostrar ao dono.

## O caminho de um personagem
1. Concept em `escultor/<nome>/desenho/`; separar vistas, achar a escala, listar o que faz ele ser ele.
2. Barro do corpo -> dono vê -> trava. Barro da roupa e equipamento -> trava.
3. Tinta base no kit; tecido do Fab por cima no nosso processo (q_tex.py é o modelo).
4. Esqueleto com os nossos nomes -> animações da ALS pelo mesmo caminho do Quantum -> importa_rapido.sh.
5. Revisão no jogo (refino-dayone): andar, girar, agachar, armas, punho de perto.

## Limites conhecidos
- O autor dá nota 8 para gente vestida, mão e rosto; corpo nu e rosto em close são o ponto fraco. Godot ele não testou.
- Sai um material só; as peças do nosso personagem têm vários. Resolver na conversão.
- `pesos.js` traz 24 ossos: faltam dedos e torções, que são nossos.

## Versão 0.5.0 e a sobrevivente
Kit novo em `.tools/escultor-3d-novo/plugins/escultor-3d/kit` (antes de usar: `source tools/esc_env.sh`). Peça em `escultor/sobrevivente/rosto`: `CORPO=1 [RAPIDO=1] [SO=peças] node monta.mjs saida.glb v6.glb` (sem CORPO sai o busto); barro com `prova_corpo.mjs`. Entrega em `escultor/sobrevivente/entrega`. Não publicar: leva tecido do Fab e a cor do rosto vem da concept.
