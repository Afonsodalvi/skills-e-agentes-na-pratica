"""Refaz os totais por dois caminhos e avisa se o arquivo não serve. Uso: python3 conferir.py arquivo.csv"""
import csv,sqlite3,sys
from decimal import Decimal
V=['VL_PagadorPF','VL_PagadorPJ','VL_RecebedorPF','VL_RecebedorPJ']
def br(c): return f'{Decimal(c)/100:,.2f}'.replace(',','_').replace('.',',').replace('_','.')
def conferir(arq):
    L=list(csv.DictReader(open(arq,encoding='utf-8'),delimiter=';')); meses=sorted({l['AnoMes'] for l in L})
    cent=lambda s:int(Decimal(s)*100)
    pago=sum(cent(l[V[0]])+cent(l[V[1]]) for l in L); rec=sum(cent(l[V[2]])+cent(l[V[3]]) for l in L)
    b=sqlite3.connect(':memory:'); b.execute('create table p(m,n,a int,b int,c int,d int)')
    b.executemany('insert into p values(?,?,?,?,?,?)',[(l['AnoMes'],l['Municipio'],*(cent(l[v]) for v in V)) for l in L])
    sql=b.execute('select sum(a+b),sum(c+d) from p').fetchone(); rep=b.execute('select count(*)-count(distinct m||n) from p').fetchone()[0]
    return dict(meses=meses,linhas=len(L),repetidas=rep,pago=pago,recebido=rec,bate=sql==(pago,rec),serve=len(meses)==1 and len(L)==78 and not rep)
if __name__=='__main__':
    r=conferir(sys.argv[1]); print('meses     ',', '.join(r['meses'])); print('linhas    ',r['linhas'])
    print('pago      ',br(r['pago'])); print('recebido  ',br(r['recebido'])); print('dois caminhos batem:','sim' if r['bate'] else 'NÃO')
    print('SERVE' if r['serve'] else 'PARE: esperado 1 mês e 78 linhas'); sys.exit(not r['serve'])
