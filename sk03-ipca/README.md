# SK.03 · A inflação não se soma

A planilha corrige um valor pelo IPCA. A tabela cobre janeiro de 2020 a novembro de 2026.

## Use

1. Abra `correcao-ipca.xlsx` no LibreOffice.

2. Preencha as três células azuis. Para fazer o desafio da aula, digite `2500` em B4, sem ponto nem símbolo de moeda. Use ano, mês e dia nas datas. Digite `2025-01-01` em B5 e `2025-12-01` em B6. Assim o mês fica claro mesmo se o programa estiver em inglês.

3. Confira se B5 mostra janeiro de 2025 e B6, dezembro de 2025. B8 deve indicar 12 meses. Leia o aviso em B15. Só use o resultado de B10 se os dados estiverem certos e B15 disser “Período coberto pela tabela”.

Não precisa instalar a skill nem programar.

## O que esperar

R$ 1.000 de 01/2020 a 11/2026 viram R$ 1.453,75. A [Calculadora do Cidadão](https://www3.bcb.gov.br/CALCIDADAO/publico/corrigirPorIndice.do?method=corrigirPorIndice) deu o mesmo valor nesse período, em 25/12/2026.

## Cuidado

Multiplique os fatores dos meses. Somar os percentuais dá R$ 1.375,70, errado.

Confira B4 e digite as datas por inteiro. A planilha mostra mês e ano, mas escrever só `12/2025` pode criar texto. Se B15 pedir uma correção ou avisar que as datas estão invertidas ou fora da tabela, ignore B10 até corrigir a entrada. Ele ainda pode mostrar um número.

O cálculo inclui os dois meses por inteiro, independentemente do dia e da hora. De março de 2022 a agosto de 2024 são 30 meses. Com R$ 1.000 em B4, tanto `2022-03-01` quanto `2022-03-15` em B5 dão R$ 1.120,87. Confira o mês inicial previsto no seu contrato.

## Se quiser recriar a planilha

Se quiser ver como as fórmulas foram criadas, abra o terminal na pasta `sk03-ipca`. Estes comandos usam Python 3 no Mac ou no Linux. A instalação do openpyxl requer internet.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install openpyxl
.venv/bin/python criar_planilha.py ipca-433.json nova.xlsx
```

`criar_planilha.py` grava as fórmulas sem os resultados. Eles aparecem quando você abre `nova.xlsx` no LibreOffice.

## Qual foi o papel da skill

A skill xlsx, da Anthropic, orienta o agente a usar fórmulas e a recalcular antes de entregar. Neste projeto, quem grava o arquivo é o programa em Python, com fórmulas. Quem recalcula é o LibreOffice.

O SkillSpector 2.14.0 deu 42 de 100 à revisão `719bc4d`, com cautela e 90,6% de cobertura. Ele apontou leitura de variáveis de ambiente, permissões não declaradas e chamadas a outros programas. No ZIP, abra a pasta `laudos` e leia `xlsx.txt`. A análise foi parcial. Faça o exercício sem instalar a skill.

O arquivo `testar.py` registra um teste adicional do autor que depende de um script externo, `recalc.py`. Para conferir o resultado com o material do ZIP, abra a planilha no LibreOffice e compare os valores acima.
