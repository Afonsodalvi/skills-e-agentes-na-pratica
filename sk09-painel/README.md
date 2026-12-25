# SK.09 · Do arquivo público ao painel

Um painel dos Pix por município do Espírito Santo.

Abra `painel.html` no navegador.

## Rode

```bash
npx skills add anthropics/knowledge-work-plugins --skill build-dashboard -a claude-code --copy
python3 baixar.py 202611 --comparar
python3 conferir.py pix-es-202611.csv
python3 montar_painel.py pix-es-202611.csv painel.html
```

## O que esperar

78 linhas, R$ 54.234.751.204,54 pagos e R$ 56.190.678.662,42 recebidos em novembro de 2026. Em 25/12/2026 os totais dos dois meses bateram com a fonte. O painel abre sem internet e recusa arquivo com meses misturados.

## Cuidado

Pago e recebido são os dois lados do mesmo Pix. Nunca some os dois. O Banco Central pode revisar os dados. A consulta que `baixar.py` faz foi testada no navegador; o programa em si ainda não foi rodado contra o site.
