import sys
p=sys.argv[1]; s=open(p,encoding='utf8').read()
def t(a,b):
    global s
    assert a in s,a[:60]; s=s.replace(a,b)
t('# DAYONE 2.6\n','# DAYONE 2.7\n'); t('status-2.6.0--beta-orange','status-2.7.0--beta-orange'); t('--branch v2.6 ','--branch v2.7 ')
t('| **2.6.0-beta** (27/12/2026) | este ramo, `v2.6` | O monstro do ferrão: sai do portão à noite, caça como bicho e perde pedaços no tiro |','| 2.6.0-beta (27/12/2026) | ramo `v2.6` | O monstro do ferrão: sai do portão à noite, caça como bicho e perde pedaços no tiro |\n| **2.7.0-beta** (27/12/2026) | este ramo, `v2.7` | Mais sangue, balas traçantes, mira em terceira pessoa, congelar o mundo, criar peças e horda de 15 |')
t('[Novidades da 2.6](#novidades-da-26)','[Novidades da 2.7](#novidades-da-27) · [Novidades da 2.6](#novidades-da-26)')
t('| F1 / F2 / F3 | administrador / opções / voo livre |','| F1 / F2 / F3 | administrador / opções / voo livre |\n| F4 / F5 | congelar o mundo / criar itens, objetos e monstros |')
t('## Novidades da 2.6\n','''## Novidades da 2.7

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
''')
open(p,'w',encoding='utf8',newline='\n').write(s)
