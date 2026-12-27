import sys
p=sys.argv[1]; s=open(p,encoding='utf8').read()
def t(a,b):
    global s
    assert a in s,a[:60]; s=s.replace(a,b)
t('# DAYONE 2.5\n','# DAYONE 2.6\n'); t('status-2.5.0--beta-orange','status-2.6.0--beta-orange'); t('--branch v2.5 ','--branch v2.6 ')
t('| **2.5.0-beta** (26/12/2026) | este ramo, `v2.5` | Movimento e mãos nas armas refeitos, personagem novo com sombra no chão |','| 2.5.0-beta (26/12/2026) | ramo `v2.5` | Movimento e mãos nas armas refeitos, personagem novo com sombra no chão |\n| **2.6.0-beta** (27/12/2026) | este ramo, `v2.6` | O monstro do ferrão: sai do portão à noite, caça como bicho e perde pedaços no tiro |')
t('[Novidades da 2.5](#novidades-da-25)','[Novidades da 2.6](#novidades-da-26) · [Novidades da 2.5](#novidades-da-25)')
t('## Novidades da 2.5\n','''## Novidades da 2.6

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
''')
open(p,'w',encoding='utf8',newline='\n').write(s)
