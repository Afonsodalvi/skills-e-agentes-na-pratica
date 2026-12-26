# SK.09 · Do arquivo público ao painel

Um painel dos Pix por município do Espírito Santo.

Abra `painel.html` no navegador.

## Rode

```bash
python3 baixar.py 202611 --comparar
python3 conferir.py pix-es-202611.csv
python3 montar_painel.py pix-es-202611.csv painel.html
```

## O que esperar

78 linhas, R$ 54.234.751.204,54 pagos e R$ 56.190.678.662,42 recebidos em novembro de 2026. Em 25/12/2026 os totais dos dois meses bateram com a fonte. Use o CSV do exercício, com seis colunas separadas por ponto e vírgula, o mês no formato AAAAMM e os valores em reais com ponto e duas casas decimais. O arquivo municipios.txt traz os 78 nomes do Espírito Santo presentes nos dois meses da aula. A conferência da estrutura permite detectar campos ausentes e nomes trocados. Só a comparação com a fonte confirma os valores. O painel abre sem internet e recusa arquivo com meses misturados.

## Cuidado

A prática usa apenas o painel e os programas do ZIP. A consulta ao Banco Central precisa de internet, mas o painel já montado funciona offline. O exame da skill build-dashboard em cda82fc foi incompleto. A cobertura do exame foi zero. Deixe esta versão sem instalar e use o painel local da aula. Pago e recebido são os dois lados do mesmo Pix. Nunca some os dois. O Banco Central pode revisar os dados. Em 25/12/2026, rodamos `baixar.py` no Mac contra o Banco Central. As 78 linhas de outubro e as 78 de novembro coincidiram com os arquivos da aula.
