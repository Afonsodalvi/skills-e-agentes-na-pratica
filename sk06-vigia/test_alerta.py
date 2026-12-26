from test_vigia import F,I,rodar,VENDA,ler
import pytest
@pytest.mark.parametrize("extra",["As vendas da edição digital estão suspensas.\nEdição impressa R$ 25,00","A edição impressa não está esgotada."])
def test_oferta(extra):
    t=f"ISBN {I}\n{extra}"
    avisos=[a for a,m in rodar([VENDA+'25,00',t,VENDA+'25,00'])[0]]
    assert avisos==[True,False,False]
    assert rodar([VENDA+'25,00',t])[1]['ultima_boa']['preco']==25
    obs=ler(t,F)
    if extra.startswith('As vendas'):assert obs['ok'] and obs['preco']==25
    else:assert not obs['ok']
