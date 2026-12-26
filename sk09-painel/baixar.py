"""Baixa um mês do Pix por município do Espírito Santo, direto do Banco Central.

  python3 baixar.py 202611              cria pix-es-202611.csv
  python3 baixar.py 202611 --comparar   confere o arquivo que já está na pasta com a fonte

O parâmetro DataBase da API devolve do mês pedido em diante. Por isso existe o filtro AnoMes.
"""
import csv,json,sys,urllib.parse,urllib.request
from conferir import conferir
from decimal import Decimal
C=['AnoMes','Municipio','VL_PagadorPF','VL_PagadorPJ','VL_RecebedorPF','VL_RecebedorPJ']
def endereco(mes):
    q={'@DataBase':f"'{mes}'",'$filter':f"Estado eq 'ESPÍRITO SANTO' and AnoMes eq {mes}",'$orderby':'Municipio_Ibge','$top':'100','$format':'json','$select':','.join(C)}
    return ('https://olinda.bcb.gov.br/olinda/servico/Pix_DadosAbertos/versao/v1/odata/TransacoesPixPorMunicipio(DataBase=@DataBase)?'
            +urllib.parse.urlencode(q,quote_via=urllib.parse.quote,safe="$@,'"))
def linhas(texto): return [[str(l[c]) if c in C[:2] else f'{l[c]:.2f}' for c in C] for l in json.loads(texto,parse_float=Decimal,parse_int=lambda x:int(x))['value']]
def main():
    if len(sys.argv)<2 or not (sys.argv[1].isdigit() and len(sys.argv[1])==6): sys.exit(__doc__)
    mes=sys.argv[1]
    with urllib.request.urlopen(endereco(mes),timeout=60) as r: L=linhas(r.read().decode('utf-8'))
    arq=f'pix-es-{mes}.csv'
    if '--comparar' in sys.argv:
        try: conferir(arq)
        except (OSError,ValueError) as erro: sys.exit(f'PARE. {erro}')
        if len(L)!=78: sys.exit('PARE. A fonte não devolveu 78 registros.')
        A=[l for l in csv.reader(open(arq,encoding='utf-8'),delimiter=';')][1:]; num=lambda l:l[:2]+[f'{Decimal(x):.2f}' for x in l[2:]]
        a,b={tuple(num(l)) for l in A},{tuple(num(l)) for l in L}
        print('igual à fonte' if a==b else f'DIFERENTE: {len(a-b)} linhas só no arquivo, {len(b-a)} só na fonte'); [print(' arquivo',x) for x in sorted(a-b)[:5]]; [print(' fonte  ',x) for x in sorted(b-a)[:5]]; sys.exit(a!=b)
    with open(arq,'w',encoding='utf-8',newline='') as f: w=csv.writer(f,delimiter=';',lineterminator='\n'); w.writerow(C); w.writerows(L)
    print(arq,len(L),'linhas')
if __name__=='__main__': main()
