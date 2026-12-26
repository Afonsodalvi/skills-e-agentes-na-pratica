"""Vigia de preço. Lê uma página, compara com a ficha e só avisa quando a oferta serve.

  python3 vigia.py                      lê a página de verdade (internet)
  python3 vigia.py --pagina arquivo.txt usa um texto salvo
  python3 vigia.py --ver                mostra a última leitura boa
"""
import argparse,datetime,html,json,re,sys,urllib.request
from pathlib import Path
AQUI=Path(__file__).parent
def baixar(url):
    r=urllib.request.Request(url,headers={'User-Agent':'vigia-de-preco-do-curso/1.0 (uma leitura por dia)'})
    with urllib.request.urlopen(r,timeout=20) as f: b=f.read(3_000_000).decode('utf-8','replace')
    b=re.sub(r'(?is)<(script|style|noscript).*?</\1>',' ',b); b=re.sub(r'(?i)</(p|div|h\d|li|tr|strong)>|<br[^>]*>','\n',b)
    b=html.unescape(re.sub(r'<[^>]+>',' ',b)); i=b.find('Produtos Relacionados'); return b[:i] if i>0 else b
def ler(texto,ficha):
    """Formato de treino. Uma ficha por página, com edição e preço no mesmo trecho."""
    incerto=lambda motivo: dict(ok=False,motivo=motivo)
    ids=set(re.findall(r'(?<!\d)\d{13}(?!\d)',texto))
    if ids != {str(ficha['isbn'])}:
        return incerto('identificação ausente ou ambígua')
    v=ficha['versao'].strip()
    if v.casefold()!='impressa':
        return incerto('esta atividade só reconhece a edição impressa')
    fora=dict(ok=True,versao=v,disponivel=False,preco=None)
    # Uma suspensão só da edição digital não encerra a oferta do impresso.
    sem_id=re.sub(r'\b(?:ISBN\s*:?\s*)?'+re.escape(str(ficha['isbn']))+r'\b','',texto,flags=re.I)
    geral=re.fullmatch(r'(?:as\s+)?vendas\s+da\s+livraria\s+est[ãa]o\s+suspensas[.!]?',sem_id.strip(),re.I)
    trechos=re.split(r'[\n|;]|\s+(?=(?:edi[çc][ãa]o|vers[ãa]o)\s+)',texto,flags=re.I)
    partes=[u.strip() for u in trechos if re.match(r'^(edi[çc][ãa]o|vers[ãa]o)\s+impressa\b',u.strip(),re.I)]
    # A página também pode perguntar se o aluno quer um aviso de reposição.
    partes=[u for u in partes if not re.match(r'^(edi[çc][ãa]o|vers[ãa]o)\s+impressa(?:\?|\s+voltar ao estoque\b)',u,re.I) or 'R$' in u]
    if geral:
        return fora
    # “Não está esgotada” não diz o preço e não encerra a última oferta.
    # Não confunda "esgotada" com uma ressalva ou uma pergunta em outra linha.
    aviso=r'(?:a )?(?:edição|versão) impressa está esgotada[.!]?'
    if re.fullmatch(aviso,' '.join(sem_id.split()),re.I):
        return fora
    if len(partes)==1 and re.fullmatch(aviso+r' Baixe o arquivo abaixo[.]',' '.join(partes[0].split()),re.I):
        # A loja usa um bloco específico entre o título e o botão do PDF.
        linhas=[' '.join(x.split()) for x in texto.splitlines() if x.strip()]
        titulo=ficha['produto'].strip()
        fim='Deixe seu e-mail e avisamos se a versão impressa voltar ao estoque.'
        if titulo in linhas and fim in linhas:
            bloco=linhas[max(0,linhas.index(fim)-6):linhas.index(fim)+1]
            esperado=['Versão digital gratuita','A edição impressa está esgotada. Baixe o arquivo abaixo.',
                      'Baixar PDF','Prefere a edição impressa? Avise-me quando chegar',fim]
            if (len(bloco)==7 and bloco[0]==titulo and bloco[2:]==esperado
                    and re.fullmatch(r'(?:\( \d+ avaliaç(?:ões|ão) )?Vendidos: [0-9.]+',bloco[1])
                    and not re.search(r'\b(?:incert[ao]|dúvida|confirmad[ao]|confirmar|talvez|possível|possivelmente|ressalva)\b',texto,re.I)):
                return fora
        return incerto('aviso de esgotamento diferente do recorte da loja')
    if len(partes)!=1:
        return incerto('edição impressa não localizada sem ambiguidade')
    alvo=partes[0]
    p=re.fullmatch(r'(?:edi[çc][ãa]o|vers[ãa]o)\s+impressa\s*:?\s*R\$\s*((?:\d{1,3}(?:\.\d{3})+|\d+),\d{2})',alvo,re.I)
    if not p:
        return incerto('preço ausente ou formato desconhecido')
    valor=float(p[1].replace('.','').replace(',','.'))
    if valor<=0:
        return incerto('preço zero. Confira a página da edição impressa')
    # Um preço antigo pode continuar na página quando as vendas param.
    # Só confirme uma oferta no formato de treino. Uma frase nova exige revisão.
    conhecido=(
        r'vendidos: *(?:\d+|\d{1,3}(?:\.\d{3})+)',
        r'ano \d{4}',
        r'baixar PDF',
        r'página de treino, inventada para testar o vigia',
        r'(?:as )?vendas da livraria não estão suspensas[.]?',
        r'(?:as )?vendas da edição digital estão suspensas[.]?',
        r'(?:edição|versão) digital (?:está esgotada|indisponível|gratuita|R\$ *\d+,\d{2})[.]?',
        r'prefere a edição impressa\? avise-me quando chegar[.]?',
        r'(?:deixe seu e-mail e )?avisamos se a versão impressa voltar ao estoque[.]?',
    )
    for linha in re.split(r'[\n|;]',sem_id):
        linha=' '.join(linha.split())
        if not linha or linha in (' '.join(alvo.split()),ficha['produto'].strip()):
            continue
        if not any(re.fullmatch(formato,linha,re.I) for formato in conhecido):
            return incerto('texto adicional na página. Confira a disponibilidade e o preço na loja')
    return dict(ok=True,versao=v,disponivel=True,preco=valor)
def decidir(obs,ficha,estado):
    """Devolve (mensagem, avisar, novo estado). Não usa relógio nem internet, então dá para testar."""
    if not obs['ok']:
        return f"NÃO CONSEGUI VER: {obs['motivo']}. Mantive a última leitura boa.",False,estado
    por_livro=dict(estado.get('por_isbn',{}))
    isbn=str(ficha['isbn'])
    e=dict(por_livro.get(isbn,{}))
    mensagem,avisar=_comparar(obs,ficha,e)
    por_livro[isbn]=e
    # O resumo se refere à última leitura válida. Não atribua um aviso antigo sem ISBN ao livro atual.
    resumo=dict(e,isbn=isbn,por_isbn=por_livro)
    return mensagem,avisar,resumo

def _comparar(obs,ficha,e):
    e['ultima_boa']={k:obs[k] for k in ('versao','disponivel','preco')}
    if not obs['disponivel']: e['ultimo_aviso']=None; return f"silêncio: versão {obs['versao']} fora de venda",False
    if ficha.get('frete') is None: return 'silêncio: falta anotar o frete na ficha',False
    total=round(obs['preco']+ficha['frete'],2); marca=f"{obs['versao']}|{total:.2f}"; br=lambda x:f'R$ {x:.2f}'.replace('.',',')
    if total>ficha['limite_total']: e['ultimo_aviso']=None; return f"silêncio: {br(total)} com frete, acima do limite",False
    if e.get('ultimo_aviso')==marca: return 'silêncio: já avisei desta oferta',False
    e['ultimo_aviso']=marca; return f"AVISO: versão {obs['versao']}, {br(total)} com frete, limite {br(ficha['limite_total'])}",True
def main():
    a=argparse.ArgumentParser(); a.add_argument('--pagina'); a.add_argument('--ver',action='store_true'); a.add_argument('--estado',default=str(AQUI/'estado.json')); o=a.parse_args()
    ficha=json.loads((AQUI/'ficha.json').read_text(encoding='utf-8')); arq=Path(o.estado); est=json.loads(arq.read_text()) if arq.exists() else {}
    if o.ver: print(json.dumps(est,ensure_ascii=False,indent=1)); return
    try: obs=ler(Path(o.pagina).read_text(encoding='utf-8') if o.pagina else baixar(ficha['endereco']),ficha)
    except Exception as x: obs=dict(ok=False,motivo=f'{type(x).__name__}')
    m,_,est=decidir(obs,ficha,est)
    if obs['ok']: est['lida_em']=datetime.datetime.now().isoformat(timespec='minutes')
    arq.write_text(json.dumps(est,ensure_ascii=False,indent=1))
    # Na tela, só a resposta. Quando a saída vai para um arquivo, cada linha leva data e hora.
    quando='' if sys.stdout.isatty() else datetime.datetime.now().strftime('%d/%m/%Y %H:%M ')
    print(quando+m); print(quando+'origem:',o.pagina or ficha['endereco'])
if __name__=='__main__': main()
