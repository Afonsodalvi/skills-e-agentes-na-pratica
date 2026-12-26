"""Planilha de correção pelo IPCA, criada seguindo a skill xlsx da Anthropic (commit 719bc4d)."""
import json,sys
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.worksheet.datavalidation import DataValidation
from datetime import date
serie=json.load(open(sys.argv[1])); saida=sys.argv[2]
A='Arial'; azul=Font(name=A,size=12,color='0000FF',bold=True); normal=Font(name=A,size=11); forte=Font(name=A,size=12,bold=True)
wb=Workbook(); c=wb.active; c.title='Correcao'; s=wb.create_sheet('IPCA')
s.append(['Mês','IPCA do mês (%)','Fator do mês','Entra na conta?','Fator usado'])
n=len(serie)+1
for i,r in enumerate(serie,2):
    d,m,a=map(int,r['data'].split('/'))
    s.cell(i,1,date(a,m,1)).number_format='mm/yyyy'
    s.cell(i,2,float(r['valor'])).number_format='0.00'
    s.cell(i,3,f'=1+B{i}/100').number_format='0.0000'
    # Compare pelo mês que o aluno vê. O formato mm/aaaa esconde o dia digitado.
    s.cell(i,4,f'=IF(COUNT(Correcao!$B$5:$B$6)=2,IF(AND(A{i}>=INT(Correcao!$B$5)-DAY(Correcao!$B$5)+1,A{i}<=Correcao!$B$6),1,0),0)')
    s.cell(i,5,f'=IF(D{i}=1,C{i},1)').number_format='0.0000'
s['G1']='Fonte'; s['G2']='Banco Central, SGS série 433 (IPCA, variação mensal). Consulta em 25/12/2026.'
s['G3']='https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados?formato=json'
c['A1']='Correção de um valor pelo IPCA'; c['A2']='Preencha só as células azuis. O resto se calcula sozinho.'
dados=[('Valor original (R$)',1000,'#,##0.00'),('Primeiro mês (inclui a inflação dele)',date(2020,1,1),'mm/yyyy'),('Último mês',date(2026,11,1),'mm/yyyy')]
for i,(t,v,f) in enumerate(dados,4):
    c.cell(i,1,t); x=c.cell(i,2,v); x.number_format=f
c['A8']='Meses usados'; c['B8']=f'=SUM(IPCA!D2:D{n})'
c['A9']='Fator acumulado'; c['B9']=f'=PRODUCT(IPCA!E2:E{n})'; c['B9'].number_format='0.00000000'
c['A10']='Valor corrigido (R$)'; c['B10']='=ROUND(B4*B9,2)'; c['B10'].number_format='#,##0.00'
c['A12']='Se alguém só somasse os percentuais (errado)'; c['B12']=f'=ROUND(B4*(1+SUMPRODUCT(IPCA!B2:B{n},IPCA!D2:D{n})/100),2)'; c['B12'].number_format='#,##0.00'
c['A13']='Diferença entre os dois (R$)'; c['B13']='=B10-B12'; c['B13'].number_format='#,##0.00'
c['A15']='Aviso'; c['B15']=f'=IF(NOT(ISNUMBER(B4)),"Digite um valor em B4",IF(COUNT(B5:B6)<>2,"Use datas como 2025-01-01",IF(OR(INT(B5)-DAY(B5)+1<IPCA!A2,INT(B6)-DAY(B6)+1>IPCA!A{n}),"Período fora da tabela",IF(INT(B5)-DAY(B5)+1>INT(B6)-DAY(B6)+1,"O primeiro mês vem depois do último","Período coberto pela tabela"))))'
# As datas aparecem como mês/ano. Na entrada, peça a data completa e o valor sem símbolos.
for ref,form,ajuda in [('B4','ISNUMBER(B4)','Digite um número sem símbolo de moeda, como 2500.'),
                       ('B5','ISNUMBER(B5)','Digite uma data completa, como 2025-01-01.'),
                       ('B6','ISNUMBER(B6)','Digite uma data completa, como 2025-12-01.')]:
    regra=DataValidation(type='custom',formula1=form,showErrorMessage=True,showInputMessage=True)
    regra.errorTitle='Confira a entrada'
    regra.error=regra.prompt=ajuda
    regra.promptTitle='Valor em reais' if ref=='B4' else 'Ano, mês e dia'
    regra.errorStyle='stop'
    c.add_data_validation(regra)
    regra.add(ref)
for w in (c,s):
    for row in w.iter_rows():
        for x in row: x.font=normal
c['A1'].font=Font(name=A,size=16,bold=True)
for k in ('B4','B5','B6'): c[k].font=azul; c[k].fill=PatternFill('solid',fgColor='EAF1FF')
for k in ('A10','B10'): c[k].font=forte; c[k].fill=PatternFill('solid',fgColor='D5EE84')
for x in s[1][:5]: x.font=Font(name=A,size=11,bold=True)
c.column_dimensions['A'].width=46; c.column_dimensions['B'].width=30
for k,w in zip('ABCDE',(12,17,14,17,13)): s.column_dimensions[k].width=w
s.column_dimensions['G'].width=80; s.freeze_panes='A2'
wb.save(saida); print('planilha gravada,',len(serie),'meses')
