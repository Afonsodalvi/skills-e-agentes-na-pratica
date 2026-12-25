"""Vigia de preço. Lê uma página, compara com a ficha e só avisa quando a oferta serve.

  python3 vigia.py                      lê a página de verdade (internet)
  python3 vigia.py --pagina arquivo.txt usa um texto salvo
  python3 vigia.py --ver                mostra a última leitura boa
"""
import argparse,datetime,html,json,re,urllib.request
from pathlib import Path
AQUI=Path(__file__).parent
def baixar(url):
    r=urllib.request.Request(url,headers={'User-Agent':'vigia-de-preco-do-curso/1.0 (uma leitura por dia)'})
    with urllib.request.urlopen(r,timeout=20) as f: b=f.read(3_000_000).decode('utf-8','replace')
    b=re.sub(r'(?is)<(script|style|noscript).*?</\1>',' ',b); b=re.sub(r'(?i)</(p|div|h\d|li|tr|strong)>|<br[^>]*>','\n',b)
    b=html.unescape(re.sub(r'<[^>]+>',' ',b)); i=b.find('Produtos Relacionados'); return b[:i] if i>0 else b
def ler(texto,ficha):
    """Transforma a página numa observação. Página sem o ISBN não conta como leitura."""
    if ficha['isbn'] not in texto: return dict(ok=False,motivo='a página não mostrou o produto da ficha')
    v=ficha['versao']; fora=re.search(rf'edi[çc][ãa]o {v} est[áa] esgotada|vendas .{{0,60}}suspensas',texto,re.I|re.S)
    p=re.search(r'R\$\s*([\d.]+,\d\d)',texto); preco=float(p[1].replace('.','').replace(',','.')) if p else None
    return dict(ok=True,versao=v,disponivel=not fora and preco is not None,preco=None if fora else preco)
def decidir(obs,ficha,estado):
    """Devolve (mensagem, avisar, novo estado). Não usa relógio nem internet, então dá para testar."""
    e=dict(estado)
    if not obs['ok']: return f"NÃO CONSEGUI VER: {obs['motivo']}. Mantive a última leitura boa.",False,e
    e['ultima_boa']={k:obs[k] for k in ('versao','disponivel','preco')}
    if not obs['disponivel']: e['ultimo_aviso']=None; return f"silêncio: versão {obs['versao']} fora de venda",False,e
    if ficha.get('frete') is None: return 'silêncio: falta anotar o frete na ficha',False,e
    total=round(obs['preco']+ficha['frete'],2); marca=f"{obs['versao']}|{total:.2f}"; br=lambda x:f'R$ {x:.2f}'.replace('.',',')
    if total>ficha['limite_total']: e['ultimo_aviso']=None; return f"silêncio: {br(total)} com frete, acima do limite",False,e
    if e.get('ultimo_aviso')==marca: return 'silêncio: já avisei desta oferta',False,e
    e['ultimo_aviso']=marca; return f"AVISO: versão {obs['versao']}, {br(total)} com frete, limite {br(ficha['limite_total'])}",True,e
def main():
    a=argparse.ArgumentParser(); a.add_argument('--pagina'); a.add_argument('--ver',action='store_true'); a.add_argument('--estado',default=str(AQUI/'estado.json')); o=a.parse_args()
    ficha=json.loads((AQUI/'ficha.json').read_text(encoding='utf-8')); arq=Path(o.estado); est=json.loads(arq.read_text()) if arq.exists() else {}
    if o.ver: print(json.dumps(est,ensure_ascii=False,indent=1)); return
    try: obs=ler(Path(o.pagina).read_text(encoding='utf-8') if o.pagina else baixar(ficha['endereco']),ficha)
    except Exception as x: obs=dict(ok=False,motivo=f'{type(x).__name__}')
    m,_,est=decidir(obs,ficha,est)
    if obs['ok']: est['lida_em']=datetime.datetime.now().isoformat(timespec='minutes')
    arq.write_text(json.dumps(est,ensure_ascii=False,indent=1)); print(m); print('origem:',o.pagina or ficha['endereco'])
if __name__=='__main__': main()
