"""Teste histórico didático. Sem corretora, sem ordens, sem recomendação.

Segue os cuidados da skill backtesting-frameworks (wshobson/agents, 6bd8827):
o sinal só vale depois (shift), o custo entra em cada troca e o período é fixado antes.
Dados: Banco Central, SGS série 1, 2024 e 2025. Taxa de referência, não é oferta de compra."""
import argparse, hashlib, json
import pandas as pd
def carregar(caminho):
    d = pd.DataFrame(json.load(open(caminho)))
    s = pd.Series(d.valor.astype(float).values, index=pd.to_datetime(d.data, format='%d/%m/%Y'))
    assert s.index.is_monotonic_increasing and s.index.is_unique
    return s
def posicoes(preco, dias=20, espiar=False):
    sinal = (preco > preco.rolling(dias).mean()).astype(int)
    # Decide com a cotação de hoje, troca no próximo registro e rende a partir do seguinte.
    # Espiar é aplicar no próprio dia. Está aqui só para mostrar o erro.
    return sinal if espiar else sinal.shift(2)
def rodar(preco, dias=20, custo=0.001, espiar=False, inicio='2025-01-01'):
    posicao = posicoes(preco, dias, espiar)
    ret = preco.pct_change()
    ano = preco.index >= inicio
    p, r = posicao[ano].fillna(0).copy(), ret[ano]
    if not espiar: p.iloc[0] = 0  # começa o ano sem posição
    troca = p.diff().abs(); troca.iloc[0] = p.iloc[0]
    q = (1 + p*r) * (1 - custo*troca)
    if p.iloc[-1] == 1: q.iloc[-1] *= 1 - custo; n = int(troca.sum()) + 1
    else: n = int(troca.sum())
    idx = q.cumprod()
    return idx.iloc[-1] - 1, n, (idx/idx.cummax().clip(lower=1) - 1).min()
def referencia(preco, custo=0.001, inicio='2025-01-01'):
    base = preco[preco.index < inicio].iloc[-1]
    return preco.iloc[-1]/base*(1-custo)**2 - 1
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('dados'); a = a.parse_args()
    s = carregar(a.dados)
    print('arquivo', hashlib.sha256(open(a.dados,'rb').read()).hexdigest()[:16], '|', len(s), 'cotações |', s.index[0].date(), 'a', s.index[-1].date())
    print(f"{'':34}{'resultado':>10}{'trocas':>8}{'maior queda':>13}")
    for nome, k in [('Espiando o preço do dia', dict(espiar=True, custo=0)), ('Regra honesta, sem custo', dict(custo=0)), ('Regra honesta, custo de 0,10%', dict(custo=0.001))]:
        r, n, dd = rodar(s, **k); print(f'{nome:34}{r*100:>9.2f}%{n:>8}{dd*100:>12.2f}%')
    for nome, c in [('Dólar o ano todo, sem custo', 0), ('Dólar o ano todo, custo de 0,10%', .001)]:
        print(f'{nome:34}{referencia(s,c)*100:>9.2f}%{2:>8}')
