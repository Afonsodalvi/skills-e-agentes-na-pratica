# SK.05 · Quem espia sempre ganha

Um teste que tenta derrubar uma regra de câmbio.

## Abra o laboratório

1. Na pasta `sk05-cambio`, abra `laboratorio.html` no navegador. Ele funciona sem internet.

2. No campo de custo, escolha **Sem custo**, **0,10%** e **0,30%**. A cada escolha, compare a média móvel com a exposição contínua, que é o resultado de quem só segurou o dólar.

3. Para ver a conta dia por dia, clique em **Baixar os cálculos em CSV**.

Não precisa instalar a skill nem usar Python.

## O que esperar

Espiando o preço do dia, a regra ganha 20,60%. Sem espiar, perde 9,26%. Com custo de 0,10% por troca, perde 12,29%, em 34 trocas.

Quem só segurou o dólar fez duas trocas, a compra e a venda. Sem custo, a queda foi de 11,14%, que aparece como 11,1% na abertura da aula. Com os dois custos, a perda foi de 11,32%.

O custo é uma hipótese da aula, não o preço de uma corretora.

## Testes em Python, se quiser

Esta parte é opcional e usa Python 3. No Mac ou Linux, abra o terminal na pasta `sk05-cambio` e execute os comandos abaixo. Os dois primeiros criam e ativam um ambiente separado para o exercício.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install pandas pytest
python3 testar_regra.py sgs-1.json
python3 -m pytest -q test_regra.py test_dias.py
```

`test_dias.py` compara o programa com o laboratório em cada dia do ano. Os arquivos `laboratorio-0.csv`, `laboratorio-010.csv` e `laboratorio-030.csv` são a planilha que o botão da página baixa, sem custo, com 0,10% e com 0,30%. O custo entra na data da troca.

Exercício, em uma cópia da pasta: tire o `.shift(2)` de `testar_regra.py`, rode `python3 -m pytest -q exercicio_teste_fraco.py` e depois `python3 -m pytest -q test_regra.py`. Qual dos dois percebe?

## Cuidado

É uma simulação histórica com dados públicos do Banco Central. Não é recomendação, não envia ordem e não fala com corretora. O resultado de 2025 não prevê o próximo ano.

## O exame da skill

Examinamos a revisão `6bd8827` da backtesting-frameworks com o SkillSpector 2.14.0, em 25/12/2026. O risco deu 0 de 100, sem alerta. São dois arquivos de texto, com 85 e 577 linhas, lidos inteiros.

O exame tem limite. A análise por IA ficou desligada, e o resultado vale só para essa revisão. Ele também não cobre o agente quant-analyst, da mesma coleção, que aparece na cena 12. O instalador baixa a versão mais nova, que pode ser outra. Por isso, faça o exercício sem instalar a skill.

No ZIP, abra a pasta `laudos` e leia `backtesting-frameworks.txt`. O arquivo `VERSOES.md` lista as revisões examinadas.
