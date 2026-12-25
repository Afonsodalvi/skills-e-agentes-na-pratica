"""O vigia apressado: viu "gratuita", gritou."""
import re,sys
t=open(sys.argv[1],encoding='utf-8').read()
p=re.search(r'R\$\s*([\d.,]+)',t)
preco=0.0 if re.search('gratuit',t,re.I) else float(p[1].replace('.','').replace(',','.')) if p else None
print('AVISO! O livro está por R$ 0,00. Corra!' if preco==0 else f'preço: {preco}')
