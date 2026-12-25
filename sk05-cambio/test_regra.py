import pytest
from testar_regra import carregar, posicoes, rodar, referencia
S = carregar('sgs-1.json')
def test_futuro_nao_muda_o_passado():
    """Chama o motor de verdade. Uma cotação nova não pode mexer na posição do próprio dia."""
    for corte in (100, 250, 400, 504):
        t = S.copy(); t.iloc[corte:] *= 1.5; t.iloc[corte] *= .5
        assert posicoes(S).iloc[:corte + 2].equals(posicoes(t).iloc[:corte + 2])
def test_sempre_comprado_sem_custo_e_comprar_e_manter():
    r = S.pct_change()[S.index >= '2025-01-01']
    assert (1 + r).prod() - 1 == pytest.approx(referencia(S, 0))
def test_custo_nunca_melhora():
    assert rodar(S, custo=.003)[0] < rodar(S, custo=.001)[0] < rodar(S, custo=0)[0]
def test_numeros_da_aula():
    assert round(rodar(S, espiar=True, custo=0)[0]*100, 2) == 20.60
    assert round(rodar(S, custo=0)[0]*100, 2) == -9.26
    assert round(rodar(S, custo=.001)[0]*100, 2) == -12.29
