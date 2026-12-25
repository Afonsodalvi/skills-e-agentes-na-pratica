# SK.03 · A inflação não se soma

Uma planilha que corrige um valor pelo IPCA.

## Rode

```bash
npx skills add anthropics/skills --skill xlsx -a claude-code --copy
pip install openpyxl
python3 criar_planilha.py ipca-433.json correcao-ipca.xlsx
```

## O que esperar

R$ 1.000 de 01/2020 a 11/2026 viram R$ 1.453,75. A [Calculadora do Cidadão](https://www3.bcb.gov.br/CALCIDADAO/publico/corrigirPorIndice.do?method=corrigirPorIndice) deu o mesmo valor nesse período, em 25/12/2026. `testar.py` usa o script de recálculo que vem na skill: `python3 testar.py .claude/skills/xlsx/scripts/recalc.py`.

## Cuidado

Multiplique os fatores dos meses. Somar os percentuais dá R$ 1.375,70, errado.
