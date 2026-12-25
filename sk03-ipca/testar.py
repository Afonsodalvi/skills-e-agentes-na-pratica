"""Troca valor e período, recalcula e compara com uma conta independente."""
import json,shutil,subprocess,sys
from decimal import Decimal as D
from datetime import date
from openpyxl import load_workbook
s=[(date(int(r['data'][6:]),int(r['data'][3:5]),1),D(r['valor'])) for r in json.load(open('ipca-433.json'))]
casos=[(1000,(2020,1),(2026,11)),(1000,(2022,3),(2024,8)),(2500,(2025,1),(2025,12))]
for v,i,j in casos:
    wb=load_workbook('correcao-ipca.xlsx'); c=wb['Correcao']; c['B4']=v; c['B5']=date(*i,1); c['B6']=date(*j,1); wb.save('t.xlsx')
    subprocess.run([sys.executable,sys.argv[1],'t.xlsx','60'],capture_output=True,check=True)
    r=load_workbook('t.xlsx',data_only=True)['Correcao']; p=D(1)
    for d,x in s:
        if date(*i,1)<=d<=date(*j,1): p*=1+x/100
    e=round(D(v)*p,2); print(f'{i[1]:02d}/{i[0]} a {j[1]:02d}/{j[0]}  planilha {r["B10"].value:.2f}  conferência {e}  ', 'OK' if abs(D(str(r["B10"].value))-e)<D('0.005') else 'ERRO', '| somando', r['B12'].value)
