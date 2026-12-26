import pytest
from vigia import ler,decidir
from test_vigia import F,I,VENDA,rodar

@pytest.mark.parametrize('ofertas',[
 "Edição digital R$ 5,00\nEdição impressa R$ 35,00",
 "Edição impressa R$ 35,00\nEdição digital R$ 5,00",
 "Edição digital R$ 5,00 | Edição impressa R$ 35,00"])
def test_independente_da_ordem(ofertas):
 obs=ler(f"ISBN {I}\n{ofertas}",F)
 assert obs["ok"] and obs["preco"]==35
 msg,aviso,_=decidir(obs,F,{})
 assert not aviso and "47,00" in msg

@pytest.mark.parametrize("trecho",["edição digital R$ 5,00","edição impressa","edição impressa R$ 11,00 R$ 25,00","edição impressa R$ 25,00\nISBN 1234567890123","edição impressa R$ 25,000"])
def test_inconclusivo_mantem_leitura_e_data(trecho):
 _,_,est=decidir(ler(VENDA+"25,00",F),F,{})
 est["lida_em"]="dia um"
 obs=ler(f"ISBN {I} {trecho}",F)
 assert not obs["ok"]
 _,aviso,novo=decidir(obs,F,est)
 assert not aviso and novo==est
 assert not decidir(ler(VENDA+"25,00",F),F,novo)[1]

def test_ausente_nao_e_esgotado():
 r,_=rodar([VENDA+"25,00",f"ISBN {I} edição impressa",VENDA+"25,00"])
 assert [v for v,m in r]==[True,False,False]

def test_teto():
 assert [a for a,m in rodar([VENDA+"28,00",VENDA+"29,00"])[0]]==[True,False]
