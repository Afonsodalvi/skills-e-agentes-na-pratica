# SK.05 · A estratégia que ganhava demais

Um teste que tenta derrubar uma regra de câmbio.

Abra `laboratorio.html` no navegador.

## Rode

```bash
npx skills add wshobson/agents --skill backtesting-frameworks -a claude-code --copy
pip install pandas pytest
python3 testar_regra.py sgs-1.json
python3 -m pytest -q test_regra.py
```

## O que esperar

Espiando o preço do dia, +20,60%. Com a regra honesta, −9,26%. Com custo de 0,10% por troca, −12,29%. Exercício: tire o `.shift(2)` de `testar_regra.py`, rode `python3 -m pytest -q exercicio_teste_fraco.py` e depois `python3 -m pytest -q test_regra.py`. Qual dos dois percebe?

## Cuidado

Dados públicos do Banco Central. Não é recomendação, não envia ordem e não fala com corretora.
