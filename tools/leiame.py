import re,sys
p=sys.argv[1]; s=open(p,encoding='utf8').read()
def t(a,b):
    global s
    assert a in s,a[:60]; s=s.replace(a,b)
t('# DAYONE 2.4\n','# DAYONE 2.5\n'); t('status-2.4.0--beta-orange','status-2.5.0--beta-orange')
t('[Novidades da 2.4](#novidades-da-24)','[Novidades da 2.5](#novidades-da-25) · [Novidades da 2.4](#novidades-da-24)')
t('| **2.4.0-beta** (25/12/2026) | este ramo, `v2.4` | Movimento refeito, armas nas costas e personagem principal novo |','| 2.4.0-beta (25/12/2026) | ramo `v2.4` | Movimento refeito, armas nas costas |\n| **2.5.0-beta** (26/12/2026) | este ramo, `v2.5` | Movimento e mãos nas armas refeitos, personagem novo com sombra no chão |')
t('| **Personagem** | Elias é o novo principal: casaco de lã, gorro, barba por fazer. Os dois de jaqueta saíram do menu. |\n','')
i=s.index('<table>\n<tr><td width="50%"><img src="docs/img/elias.jpg"'); j=s.index('</table>',i)+9
s=s[:i]+'''<table>
<tr><td width="50%"><img src="docs/img/saque.jpg" alt="Sequência sacando uma arma longa das costas"></td><td width="50%"><img src="docs/img/saltos.jpg" alt="Sequência passando por cima de cerca"></td></tr>
</table>
'''+s[j:]
t('## Novidades da 2.4\n','''## Novidades da 2.5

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
''')
t('- Mirando quase para o céu, a axila do casaco do Elias mostra uma emenda.\n','')
t('- Este repositório não traz o modelo do Elias nem as animações Fab Standard: usa outro personagem e movimentos livres no lugar.','- Este repositório não traz as animações nem os tecidos escaneados Fab Standard: usa movimentos livres e mais simples no lugar, a roupa aparece sem a trama fina e o Quantum fica de fora.')
t('--branch v2.4 ','--branch v2.5 '); t(', com o Seu Abel no lugar do Elias, mas incompleto: quase todos os personagens, três armas',', mas incompleto: três armas')
t('- Andando devagar de lado,','- Recarregando o AK em 3ª pessoa, a mão esquerda encosta no carregador mas não o envolve. Correndo com o Mosin, o cotovelo ainda dá pequenos saltos.\n- Andando devagar de lado,')
open(p,'w',encoding='utf8',newline='\n').write(s)
