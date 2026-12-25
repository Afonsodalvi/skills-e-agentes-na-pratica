"""Junta o modelo, a biblioteca de gráficos e um CSV numa página só. Uso: python3 montar_painel.py arquivo.csv painel.html"""
import json,sys
from pathlib import Path
aqui=Path(__file__).parent; csv,saida=Path(sys.argv[1]),Path(sys.argv[2])
p=(aqui/'modelo.html').read_text(encoding='utf-8')
p=p.replace('/*CHART*/',(aqui/'chart.umd.min.js').read_text(encoding='utf-8').replace('</script','<\\/script'))
p=p.replace('/*DADOS*/',json.dumps(dict(nome=csv.name,csv=csv.read_text(encoding='utf-8')),ensure_ascii=False))
saida.write_text(p,encoding='utf-8'); print(f'{saida.name} pronto, {saida.stat().st_size//1024} KB, um arquivo só')
