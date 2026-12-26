"""O saldo do programa precisa bater com o do laboratório todos os dias, não só no fim do ano."""
import pandas as pd, pytest
from testar_regra import carregar, diario
S = carregar('sgs-1.json')
def lab(nome):
    d = pd.read_csv(nome, sep=';', decimal=',', index_col='data')
    d.index = pd.to_datetime(d.index, format='%d/%m/%Y')
    return d[d.index >= '2025-01-01']  # a primeira linha é só a base, em 31/12/2024
@pytest.mark.parametrize('nome,custo', [('laboratorio-0.csv', 0), ('laboratorio-010.csv', .001), ('laboratorio-030.csv', .003)])
def test_saldo_igual_ao_do_laboratorio_todo_dia(nome, custo):
    a, b = lab(nome), diario(S, custo=custo)
    assert list(a.index) == list(b.index)
    assert (a.indice_media/100 - b.saldo).abs().max() < 1e-7
    assert (a.mudanca == b.troca).all() and (a.posicao_final == b.depois).all()
def test_primeira_troca_paga_no_dia():
    d = diario(S, custo=.001)
    dia = d.index[d.troca == 1][0]
    assert str(dia.date()) == '2025-01-02' and d.saldo[dia] == pytest.approx(.999)
    seguinte = d.index[d.index.get_loc(dia) + 1]
    assert d.troca[seguinte] == 0 and d.saldo[seguinte] == pytest.approx(.999*S[seguinte]/S[dia])
def test_ultima_troca_paga_no_dia():
    com, sem = diario(S, custo=.001), diario(S, custo=0)
    dia = com.index[com.troca == 1][-1]
    antes = com.index[com.index.get_loc(dia) - 1]
    fator = lambda d: d.saldo[dia]/d.saldo[antes]
    assert fator(com) == pytest.approx(fator(sem)*.999)
    assert com.depois.iloc[-1] == 0 and com.troca.sum() == 34
