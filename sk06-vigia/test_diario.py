"""O que fica no arquivo quando o vigia roda pela agenda."""
import re,subprocess,sys
from pathlib import Path
AQUI=Path(__file__).parent
DATA=r'\d{2}/\d{2}/\d{4} \d{2}:\d{2} '
def rodar(tmp,texto):
    p=tmp/'pagina.txt'; p.write_text(texto,encoding='utf-8')
    with (tmp/'diario.txt').open('a',encoding='utf-8') as f: subprocess.run([sys.executable,str(AQUI/'vigia.py'),'--pagina',str(p),'--estado',str(tmp/'estado.json')],stdout=f,check=True)
    return (tmp/'diario.txt').read_text(encoding='utf-8').splitlines()
def test_aviso_leva_data(tmp_path):
    linhas=rodar(tmp_path,'ISBN 9786556763545\nEdição impressa R$ 25,00')
    assert re.match(DATA+'AVISO: versão impressa, R\\$ 37,00',linhas[0]) and all(re.match(DATA,l) for l in linhas)
def test_oferta_acabou_e_a_ultima_leitura_mostra(tmp_path):
    rodar(tmp_path,'ISBN 9786556763545\nEdição impressa R$ 25,00'); linhas=rodar(tmp_path,'ISBN 9786556763545\nA edição impressa está esgotada.')
    assert sum('AVISO' in l for l in linhas)==1 and 'fora de venda' in linhas[-2]
def test_pagina_que_mudou_aparece_na_ultima_leitura(tmp_path):
    linhas=rodar(tmp_path,'ISBN 9786556763545\nLivro impresso por apenas R$ 20,00')
    assert 'AVISO' not in linhas[-2] and 'NÃO CONSEGUI VER' in linhas[-2]
