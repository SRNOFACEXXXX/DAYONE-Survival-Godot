"""Lista os arquivos do jogo que ficam fora do repositório publico: lista_falta.py completo publico saida.md"""
import os,sys,re
a,b,o=sys.argv[1:]
def L(r): return {os.path.relpath(os.path.join(d,f),r).replace('\\','/') for d,_,fs in os.walk(r) for f in fs if not f.endswith('.import') and '.godot' not in d}
F=sorted(x for x in L(a)-L(b) if x.startswith('game/')); U='https://www.fab.com/listings/'
G=[('Cantil, corda e pano (Megascans)','',r'props/i_|tex/f_i_'),('Sobrevivente homem (modelo próprio com tecidos Megascans)','',r'char/(homem|als_homem)|tex/ho_|pega_homem|mov_homem'),('Sobrevivente (modelo próprio com tecidos Megascans)','',r'char/sobrevivente|tex/su_|pega_sobrev|ocl\.bin'),('WWII British Soldier (base do Elias)','fcb951be-af2e-402f-96d7-2e190e27121b',r'elias|/eli_'),('Escada de metal (Megascans)','',r'escada_p'),('Porta antiga de madeira (Megascans)','',r'/folha|f_folha'),('Animações do Fab (lista em docs/CREDITOS.md)','',r'mov_.*_fab'),('Modern Female Character (Alpen wolf)','',r'moca'),('English Ivy (Megascans)','',r'hera_p'),('Davi e Tomé (corpo modular CC-BY com cabeça do Quantum)','8e200050-3158-4762-b297-f785b5b1533d',r'jaqueta'),('Quantum Modular Character (Free Sample)','8e200050-3158-4762-b297-f785b5b1533d',r'quantum|/q_'),('Soviet Assault Rifle','d14e05e8-553a-409a-8df0-7c9a8d2c69f4',r'arma/ak|arma_ak'),
('Advanced Locomotion System V4 (movimento da 2.5)','ef9651a4-fb55-4866-a2d9-1b38b028f9c7',r'/als_'),('Texturas do monstro, carne e sangue escaneados (Megascans)','',r'tex/ferrao_|tex/gore_'),('Sons do monstro (300 SFX Sampler, Willosuna, e outros)','d1b36087-7ae3-4551-a53d-2202c588c9b5',r'som/fer_'),('Quantum Modular Character (personagem principal da 2.5)','8e200050-3158-4762-b297-f785b5b1533d',r'quantum|/q_'),('Tecidos escaneados da roupa (Megascans)','',r'/dt_'),
('Mosin Nagant M91','4aeb2e44-19e6-47a7-ab20-5a6a26221544',r'mosin'),('Realistic revolver','f5ffedb9-d788-47d2-9322-dc964a9a886c',r'revolver'),('Farm House','26102c62-91fe-4384-8bc1-85e8920a2cfa',r'fazenda'),
('Warehouse 11 (PieEntertainment)','',r'armazem'),('Bracken Fern e Lady Fern (Megascans)','b4bf4ef7-f341-48ee-b851-c3297909485d',r'fern'),('Sandbag Canvas 01 (Megascans)','b6989eea-8b04-409a-b008-52c90dbc1a48',r'sacos'),
('Mossy Gravestone (Megascans)','e3487d59-29f5-4b8e-a664-00dfa191c3c9',r'cruz|lapide'),('Vehicle Metal Rusty (Megascans)','614d49ee-df24-4492-b422-266d242ab70a',r'caminhao'),('Fuel Tank Metal Rusty 01 (Megascans)','',r'tanque'),
('Peças de concreto e aço ao pé da muralha (Megascans)','',r'muro_p'),('Infectados provisórios (vieram da 1.0, animações Mixamo)','',r'civil|soldado'),('Personagem de reserva, com Worn-out shoes','e4620cf3-a382-461d-95a5-929b57f0af99',r'sobrev|/sv_'),('Arquivos do projeto 1.0, sem uso obrigatório na 2.0','',r'audio/|/fp')]
t=['# Arquivos que não estão neste repositório','','A licença Fab Standard permite usar o item dentro do jogo, mas não redistribuir o arquivo. Por isso os itens abaixo ficam de fora. São gratuitos na loja: baixe pela página, converta com os scripts de `tools/` e grave nos caminhos indicados.','']
r=set(F)
for n,u,k in G:
    m=[f for f in F if f in r and re.search(k,f)]; r-=set(m)
    if m: t+=['## '+n,('Página: '+U+u) if u else '','','`'+'` · `'.join(m)+'`','']
assert not r,r
open(o,'w',encoding='utf-8').write('\n'.join(t)); print(len(F))
