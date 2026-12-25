"""Situações SIMULADAS, para saber o que o vigia faria antes de deixá-lo sozinho."""
import json
from pathlib import Path
from vigia import ler,decidir
F=json.loads((Path(__file__).parent/'ficha.json').read_text(encoding='utf-8')); I=F['isbn']
def rodar(textos,ficha=F):
    e={}; r=[]
    for t in textos: m,a,e=decidir(ler(t,ficha),ficha,e); r.append((a,m))
    return r,e
VENDA=f'ISBN {I} edição impressa R$ '
def test_pagina_real_de_25_12_nao_avisa():
    r,_=rodar([(Path(__file__).parent/'pagina-2026-12-25.txt').read_text(encoding='utf-8')]); assert not r[0][0] and 'fora de venda' in r[0][1]
def test_mesma_oferta_avisa_uma_vez(): assert [a for a,_ in rodar([VENDA+'25,00']*3)[0]]==[True,False,False]
def test_frete_entra_na_conta(): assert not rodar([VENDA+'35,00'])[0][0][0]
def test_pagina_fora_do_ar_guarda_ultima_boa():
    r,e=rodar([VENDA+'35,00','<h1>502 Bad Gateway</h1>']); assert e['ultima_boa']['preco']==35 and 'NÃO CONSEGUI' in r[1][1]
def test_outro_isbn_e_ignorado(): assert not rodar(['ISBN 0000000000000 R$ 5,00'])[0][0][0]
def test_volta_ao_estoque_avisa_de_novo():
    assert [a for a,_ in rodar([VENDA+'25,00',f'ISBN {I} A edição impressa está esgotada.',VENDA+'25,00'])[0]]==[True,False,True]
def test_vendas_suspensas_nao_avisa(): assert not rodar([f'ISBN {I} As vendas da livraria estão suspensas. R$ 25,00'])[0][0][0]
