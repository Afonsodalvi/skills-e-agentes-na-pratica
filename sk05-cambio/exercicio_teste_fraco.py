import pandas as pd, pytest
from testar_regra import carregar, rodar, referencia
S = carregar('sgs-1.json')
def sinais(p, d=20): return (p > p.rolling(d).mean()).astype(int).shift(2)
def test_futuro_nao_muda_o_passado():
    t = S.copy(); corte = 400; t.iloc[corte:] *= 1.5
    assert sinais(S).iloc[:corte].equals(sinais(t).iloc[:corte])
def test_sempre_comprado_sem_custo_e_comprar_e_manter():
    r = S.pct_change()[S.index >= '2025-01-01']
    assert (1+r).prod()-1 == pytest.approx(referencia(S, 0))
def test_custo_nunca_melhora():
    assert rodar(S, custo=.003)[0] < rodar(S, custo=.001)[0] < rodar(S, custo=0)[0]
def test_mesmo_arquivo_mesmo_resultado():
    assert rodar(S) == rodar(S)
