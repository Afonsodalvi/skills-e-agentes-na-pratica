"""Refaz os totais por dois caminhos e avisa se o arquivo não serve. Uso: python3 conferir.py arquivo.csv"""
import sqlite3,sys,re
from pathlib import Path
from decimal import Decimal
V=['VL_PagadorPF','VL_PagadorPJ','VL_RecebedorPF','VL_RecebedorPJ']
def br(c): return f'{Decimal(c)/100:,.2f}'.replace(',','_').replace('.',',').replace('_','.')
def conferir(arq):
    nomes = set(Path(__file__).with_name('municipios.txt').read_text(encoding='utf-8').splitlines())
    colunas = ['AnoMes', 'Municipio', *V]
    csv = Path(arq).read_text(encoding='utf-8-sig').rstrip('\r\n').splitlines()
    if not csv or csv[0].split(';') != colunas:
        raise ValueError('O cabeçalho deve ser igual ao dos arquivos do exercício.')
    L = []
    for i,linha in enumerate(csv[1:], 2):
        campos = linha.split(';')
        if len(campos)!=6:
            raise ValueError(f'Linha {i} com número de campos incorreto.')
        mes, cidade, *valores = campos
        if not re.fullmatch(r'20[0-9]{2}(0[1-9]|1[0-2])',mes):
            raise ValueError(f'Confira o mês na linha {i}.')
        if cidade not in nomes:
            raise ValueError(f'Confira o município na linha {i}.')
        if any(not re.fullmatch(r'[0-9]{1,11}[.][0-9]{2}',v) for v in valores):
            raise ValueError(f'Confira o valor na linha {i}. Use ponto e duas casas decimais, como 25.00.')
        L.append(dict(zip(colunas,campos)))
    meses=sorted({l['AnoMes'] for l in L})
    if len(L)!=78 or len(meses)!=1 or {l['Municipio'] for l in L}!=nomes:
        raise ValueError('Use um único mês e os 78 municípios do ES, uma vez cada.')
    cent=lambda s:int(Decimal(s)*100)
    pago=sum(cent(l[V[0]])+cent(l[V[1]]) for l in L); rec=sum(cent(l[V[2]])+cent(l[V[3]]) for l in L)
    b=sqlite3.connect(':memory:'); b.execute('create table p(m,n,a int,b int,c int,d int)')
    b.executemany('insert into p values(?,?,?,?,?,?)',[(l['AnoMes'],l['Municipio'],*(cent(l[v]) for v in V)) for l in L])
    sql=b.execute('select sum(a+b),sum(c+d) from p').fetchone(); rep=b.execute('select count(*)-count(distinct m||n) from p').fetchone()[0]
    return dict(meses=meses,linhas=len(L),repetidas=rep,pago=pago,recebido=rec,bate=sql==(pago,rec),serve=len(meses)==1 and len(L)==78 and not rep)
if __name__=='__main__':
    try: r=conferir(sys.argv[1])
    except (OSError,ValueError) as erro:sys.exit(f'PARE. {erro}')
    print('meses     ',', '.join(r['meses'])); print('linhas    ',r['linhas'])
    print('pago      ',br(r['pago'])); print('recebido  ',br(r['recebido'])); print('dois caminhos batem:','sim' if r['bate'] else 'NÃO')
    print('SERVE' if r['serve'] else 'PARE: esperado 1 mês e 78 linhas'); sys.exit(not r['serve'])
