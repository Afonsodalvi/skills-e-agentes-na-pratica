from test_vigia import F,I,rodar,VENDA,ler,decidir
import pytest
@pytest.mark.parametrize('texto',['As vendas da livraria estão suspensas? Não.', 'Ontem as vendas da livraria estavam normais. Hoje não sabemos se as vendas da livraria estão suspensas.'])
def test_duvida(texto):
    u=f'ISBN {I}\n{texto}'
    r,est=rodar([VENDA+'25,00',u,VENDA+'25,00'])
    assert [a for a,m in r]==[True,False,False]
    _,_,ant=decidir(ler(VENDA+'25,00',F),F,{})
    ant['lida_em']='dia um'
    assert not ler(u,F)['ok'] and decidir(ler(u,F),F,ant)[2]==ant
def test_suspensa():
    r,est=rodar([VENDA+'25,00',f'ISBN {I}\nAs vendas da livraria estão suspensas.',VENDA+'25,00'])
    assert [a for a,m in r]==[True,False,True]
